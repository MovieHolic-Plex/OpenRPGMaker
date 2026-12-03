#!/usr/bin/env python3
"""Worker B2 — Beodeul (`버들항`) Royal, Sacred & Fortress Indigo-Slate / Limestone Kit (`sl_*`) + 4 XL Compounds.

Strictly locked 100% to `harness/building-gen/palettes/beodeul-city.json`.
Visual DNA anchored directly to:
  - `tiledata/beodeul-massing/sources/manor.png` (indigo-violet slate scales, golden-ochre ridge, shutter+flowerbox windows, corner quoins)
  - `tiledata/beodeul-massing/sources/gatehouse.png` (conical blue-slate spire + weathervane, cylindrical ashlar bastion drums, portcullis gate, banners)
  - `tiledata/beodeul-massing/sources/great-hall.png` (cream-lavender ashlar masonry, fluted stone pilasters, gothic stained-glass lancets)

Verifies 0 errors on all `building_gen` gates (`P1~P6`, `C1~C4`) and renders 4 1:1 in-world Beodeul scenes (`b2_5..8.png`).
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
sys.path.insert(0, str(ROOT / "harness" / "building-gen"))

from building_gen.assemble import assemble_compound  # noqa: E402
from building_gen.gates import verify_parts_collection  # noqa: E402
from building_gen.palette import luminance_map, load_palette, verify_part_image  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "building-gen" / "palettes" / "beodeul-city.json"
CHIPSET_PATH = ROOT / "public" / "assets" / "beodeul-city" / "beodeul-city-chipset.png"
ACTOR_PATH = ROOT / "public" / "assets" / "easyrpg" / "charset" / "Actor1.png"

OUT_DIR = ROOT / "tiledata" / "beodeul-city" / "bgen-v1"
PARTS_DIR = OUT_DIR / "parts"
ASSEMBLED_DIR = OUT_DIR / "assembled"
SCENES_DIR = OUT_DIR / "scenes"
META_PATH = OUT_DIR / "meta_b2.json"

TILE = 16
CLEAR = (0, 0, 0, 0)


def _load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    out: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        out[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return out


R = _load_ramps()
BL = R["blue"]        # 0..8 (#071528 .. #ccc7e6); note BL[0] is dark0, BL[1..8] are non-dark0!
GD = R["gold"]        # 0..1 (#fbc10d, #f0df97)
GR = R["green"]       # 0..6 (#3f723e .. #8bb14e)
GY = R["grey"]        # 0..25 (#262729 .. #f7fdff)
PL = R["plaster"]     # 0..12 (#867972 .. #f4ddcc)
RD = R["red"]         # 0..14 (#341826 .. #923b3a)
TL = R["teal"]        # 0..1 (#374243, #3fa2ae)
TC = R["terracotta"]  # 0..23 (#130d06 .. #c69250); note TC[0] is dark0, TC[1..23] are non-dark0!
BR = R["brick"]       # 0 (#703f57)


def new_canvas(tw: int, th: int) -> Image.Image:
    return Image.new("RGBA", (tw * TILE, th * TILE), CLEAR)


def put(px: Any, w: int, h: int, x: int, y: int, c: tuple[int, int, int, int]) -> None:
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = c


def rect(px: Any, w: int, h: int, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
    for y in range(max(0, y0), min(h, y1 + 1)):
        for x in range(max(0, x0), min(w, x1 + 1)):
            px[x, y] = c


def hline(px: Any, w: int, h: int, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
    if 0 <= y < h:
        for x in range(max(0, x0), min(w, x1 + 1)):
            px[x, y] = c


def vline(px: Any, w: int, h: int, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
    if 0 <= x < w:
        for y in range(max(0, y0), min(h, y1 + 1)):
            px[x, y] = c


def _h2(x: int, y: int, seed: int = 1) -> int:
    v = (x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)
    return (v ^ (v >> 13)) & 0xFFFF


# ===========================================================================
# Shared Beodeul Material Shaders (Indigo-Slate Scales & Cream-Lavender Ashlar)
# ===========================================================================

def slate_scale_pixel(
    x: int,
    y: int,
    *,
    tone: int = 0,
    seed: int = 7,
    course_h: int = 4,
) -> tuple[int, int, int, int]:
    """Authentic `manor.png` / `great-hall.png` staggered indigo-violet slate shingle shader (v3 zero polka-dots!).

    Exact pixel tone ratios matched to `manor.png`:
      - Front (`tone = 0`): `BL[1]`/`BL[4]`/`BL[5]`/`BL[6]` scalloped scales, with rare (`~5%`) `BL[7]` glint ONLY on select tiles.
      - Sunlit West (`tone = +1`): `BL[5]`/`BL[6]`/`BL[4]` with restrained `BL[7]` catchlights near upper/left shingle edges.
      - Shaded East (`tone = -1`): `BL[1]`/`BL[2]`/`BL[3]`/`BL[4]` calm shaded slate scales.
    """
    row_idx = y // course_h
    cy = y % course_h
    stagger = (row_idx % 2) * 2
    sx = (x + stagger) % 4  # 4px shingle width -> 16px horizontal seamless!
    hv = _h2((x + stagger) // 4, row_idx, seed)

    if tone >= 1:
        # Sunlit left slope (calm indigo-violet, restrained BL[7], zero BL[8] polka dots)
        if sx == 3:
            return BL[1] if cy >= course_h - 2 else BL[4]
        if cy == course_h - 1:
            return BL[1] if sx == 2 else BL[4]
        if cy == 0:
            if sx in (0, 1) and hv % 9 == 0:
                return BL[7]
            return BL[6] if sx in (0, 1) else BL[5]
        if cy == 1:
            if sx == 0 and hv % 11 == 0:
                return BL[7]
            return BL[6] if sx == 0 else BL[5]
        return BL[5] if sx == 0 else BL[4]

    if tone <= -1:
        # Shaded right slope
        if sx == 3:
            return BL[1]
        if cy == course_h - 1:
            return BL[1] if sx >= 1 else BL[2]
        if cy == 0:
            if sx == 0 and hv % 11 == 0:
                return BL[5]
            return BL[4] if sx in (0, 1) else BL[3]
        if cy == 1:
            return BL[4] if sx == 0 else (BL[3] if sx == 1 else BL[2])
        return BL[2] if (sx == 0 and hv % 2 == 0) else BL[1]

    # Front main slope — exact `manor.png` 4x4 shingle formula (cohesive `BL[6]/BL[5]/BL[4]/BL[1]`, zero white pinpricks!)
    if sx == 3:
        return BL[1]
    if cy == course_h - 1:
        return BL[1] if sx == 2 else BL[4]
    glint_tile = (hv % 29 == 0)
    dark_tile = (hv % 6 == 0)
    if cy == 0:
        if glint_tile and sx in (0, 1):
            return BL[7]
        if dark_tile:
            return BL[5] if sx in (0, 1) else BL[4]
        return BL[6] if sx in (0, 1) else BL[5]
    if cy == 1:
        if glint_tile and sx == 0:
            return BL[7]
        if dark_tile:
            return BL[5] if sx == 0 else BL[4]
        return BL[6] if sx == 0 else (BL[5] if sx == 1 else BL[4])
    # cy == 2
    if dark_tile:
        return BL[4]
    return BL[5] if sx == 0 else BL[4]


def draw_gold_ridge_band(px: Any, w: int, h: int, x0: int, x1: int, y_top: int, seed: int = 3) -> None:
    """3px warm terracotta-bronze ridge roll (`manor.png` & `great-hall.png` signature — NO neon yellow bar!)."""
    for x in range(max(0, x0), min(w, x1 + 1)):
        hv = _h2(x, y_top, seed)
        joint = (x % 8 == 3)
        put(px, w, h, x, y_top, TC[14] if joint else (TC[21] if hv % 5 == 0 else TC[18]))
        put(px, w, h, x, y_top + 1, TC[11] if joint else (TC[15] if x % 2 == 0 else TC[13]))
        put(px, w, h, x, y_top + 2, TC[8] if joint else TC[11])


def draw_limestone_eave_cornice(px: Any, w: int, h: int, x0: int, x1: int, y0: int) -> None:
    """5px classical white-limestone eave cornice at bottom of roof (`y0 .. y0+4`, bottom 2 rows 100% opaque)."""
    for x in range(max(0, x0), min(w, x1 + 1)):
        put(px, w, h, x, y0, GY[25] if x % 8 != 5 else GY[24])
        put(px, w, h, x, y0 + 1, PL[10] if (x // 4) % 2 == 0 else GY[22])
        # Dentil row
        is_tooth = (x % 4) in (0, 1, 2)
        put(px, w, h, x, y0 + 2, GY[24] if is_tooth else GY[12])
        put(px, w, h, x, y0 + 3, PL[7] if is_tooth else GY[11])
        put(px, w, h, x, y0 + 4, PL[4] if x % 2 == 0 else GY[12])


# Course pattern for 32px-tall ashlar wall: 6 courses of heights [5, 6, 5, 5, 6, 5] = 32px
_ASHLAR_COURSES = [
    (0, 5, [0, 8]),           # lengths 8, 8 (16px seamless!)
    (5, 11, [4, 12]),         # staggered: 8, 8 across 16px boundary
    (11, 16, [2, 10]),        # lengths 8, 8
    (16, 21, [6, 14]),        # lengths 8, 8 across 16px boundary
    (21, 27, [1, 9]),         # lengths 8, 8
    (27, 32, [5, 13]),        # lengths 8, 8
]


def ashlar_wall_pixel(x: int, y: int, *, shade: int = 0, seed: int = 11) -> tuple[int, int, int, int]:
    """Calm, low-contrast cream-lavender dressed ashlar limestone (`manor.png` & `great-hall.png` v3).

    Cohesive uniform stone blocks (`PL[10]`, `PL[7]`, `GY[22]`, `PL[6]`) with soft warm-taupe mortar (`PL[4]`/`PL[5]`/`GY[18]`)
    instead of busy high-contrast grid lines, letting windows, columns, and stepped buttresses read cleanly.
    """
    ym = y % 32
    xm = x % 16
    c_idx = 0
    y0, y1, joints = 0, 5, [0, 8]
    for idx, (cy0, cy1, cj) in enumerate(_ASHLAR_COURSES):
        if cy0 <= ym < cy1:
            c_idx = idx
            y0, y1, joints = cy0, cy1, cj
            break

    j0, j1 = joints[0], joints[1]
    is_vjoint = (xm == j0) or (xm == j1)
    if j0 <= xm < j1:
        blk_id = 0
        bx = xm - j0
    else:
        blk_id = 1
        bx = (xm - j1) % 16

    hv = _h2(blk_id + (x // 16) * 3, c_idx + (y // 32) * 7, seed)

    # Soft broken horizontal mortar joint (`PL[5]` / `GY[18]` with gentle `PL[4]` ticks)
    if ym == y1 - 1:
        if shade < 0:
            return GY[15] if (xm + c_idx) % 3 == 0 else GY[18]
        return PL[5] if (xm + hv) % 3 != 0 else PL[4]

    if is_vjoint:
        if shade < 0:
            return GY[15] if ym > y0 else GY[18]
        return PL[5] if ym == y0 else (PL[4] if hv % 2 == 0 else GY[18])

    # Cohesive calm block faces (80%+ warm cream-lavender `PL[10]`/`PL[7]`/`GY[22]`)
    face_tones_lit = [PL[10], PL[10], PL[7], GY[22], PL[11], PL[10]]
    face_tones_mid = [PL[10], PL[7], GY[22], PL[7], PL[6], PL[10]]
    face_tones_shd = [GY[22], PL[6], GY[18], PL[7], GY[20], PL[6]]

    if shade > 0:
        base = face_tones_lit[hv % len(face_tones_lit)]
    elif shade < 0:
        base = face_tones_shd[hv % len(face_tones_shd)]
    else:
        base = face_tones_mid[hv % len(face_tones_mid)]

    # Subtle top-edge catchlight on ~25% of blocks only (zero horizontal stripe wallpaper!)
    if ym == y0 and 1 <= bx <= 5 and (hv % 4 == 0):
        return PL[12] if shade >= 0 else GY[24]
    if ym == y1 - 2 and bx >= 5 and (hv % 5 == 0):
        return PL[6] if shade >= 0 else PL[5]
    return base


# ===========================================================================
# 1. Noble Indigo-Slate Hip Roofs (`sl_roof_hip_l`, `mA`, `mB`, `r`)
# ===========================================================================

def build_sl_roof_hip_mid(variant: str) -> Image.Image:
    im = new_canvas(1, 3)  # 16x48
    w, h = im.size
    px = im.load()
    seed = 19 if variant == "A" else 43

    draw_gold_ridge_band(px, w, h, 0, w - 1, 4, seed=seed)

    for y in range(7, 41):
        for x in range(w):
            put(px, w, h, x, y, slate_scale_pixel(x, y - 7, tone=0, seed=seed))

    # Smooth indigo-violet slate eave drip lip (`y=41` lit slate lip + `y=42` deep slate drip shadow — zero white zipper dots!)
    for x in range(w):
        put(px, w, h, x, 41, BL[6] if x % 4 != 3 else BL[5])
        put(px, w, h, x, 42, BL[2] if x % 6 == 0 else BL[1])

    if variant == "B":
        # Subtle bronze ridge crest finial at x=7..8, y=2..3
        put(px, w, h, 7, 2, GD[1])
        put(px, w, h, 8, 2, TC[21])
        put(px, w, h, 6, 3, TC[21])
        put(px, w, h, 7, 3, TC[18])
        put(px, w, h, 8, 3, TC[15])
        put(px, w, h, 9, 3, TC[12])
        # Aristocratic copper-and-limestone roof dormer lucarne at x=4..11, y=19..31
        for x in range(4, 12):
            d = abs(x - 7.5)
            top_y = 19 + int(d * 0.9)
            put(px, w, h, x, top_y, TC[21] if x < 8 else TC[14])
            put(px, w, h, x, top_y + 1, GY[25] if x < 8 else GY[20])
        rect(px, w, h, 5, 23, 10, 29, PL[10])
        vline(px, w, h, 5, 23, 29, GY[25])
        vline(px, w, h, 10, 23, 29, GY[14])
        rect(px, w, h, 6, 24, 9, 28, BL[3])
        put(px, w, h, 6, 24, BL[7])
        put(px, w, h, 7, 25, BL[5])
        hline(px, w, h, 4, 11, 30, GY[24])
        hline(px, w, h, 5, 10, 31, BL[1])

    draw_limestone_eave_cornice(px, w, h, 0, w - 1, 43)
    return im


def build_sl_roof_hip_end(side: str) -> Image.Image:
    """`2x3` (`32x48`, `hip_34`) True Beodeul 3/4 Hip Roof End (`manor.png` slate & bronze hip rib)."""
    im = new_canvas(2, 3)  # 32x48
    w, h = im.size
    px = im.load()
    is_left = side == "l"

    for y in range(4, 43):
        if y < 20:
            outer_edge = int(round((1.0 - (y - 4) / 16.0) * 25))  # 25 at y=4 -> 0 at y=20
        else:
            outer_edge = 0  # Straight vertical side eave y=20..42 (+ cornice 43..47 = 28px >= 20px!)
        t_rib = (y - 4) / 38.0
        hip_rib = int(round(26 * (1.0 - t_rib) + 1 * t_rib))  # 26 at y=4 -> 1 at y=42

        if is_left:
            x_start = outer_edge
            for x in range(x_start, w):
                if y <= 6 and x >= hip_rib:
                    if y == 4:
                        c = TC[14] if x % 8 == 3 else TC[18]
                    elif y == 5:
                        c = TC[15] if x % 2 == 0 else TC[13]
                    else:
                        c = TC[11]
                elif x in (hip_rib - 1, hip_rib):
                    # Warm bronze diagonal front-west hip roll (`／`) like `manor.png`!
                    c = TC[21] if x == hip_rib - 1 else TC[13]
                elif x < hip_rib - 1:
                    # Sunlit West 3/4 side roof facet — calm foreshortened indigo-slate courses
                    if x == x_start:
                        c = BL[1] if y >= 20 else BL[6]
                    elif x == x_start + 1 and y >= 20:
                        c = BL[6] if y % 4 != 3 else BL[4]
                    else:
                        h_band = (y - 4) % 4
                        v_tick = ((x + (y // 4) * 2) % 4) == 3
                        glint = (x >= hip_rib - 4) and (h_band == 0) and ((x + y) % 5 == 0)
                        if h_band == 3 or v_tick:
                            c = BL[4] if x < hip_rib - 2 else BL[1]
                        elif glint:
                            c = BL[7]
                        elif h_band in (0, 1):
                            c = BL[6] if (h_band == 0 or x % 2 == 0) else BL[5]
                        else:
                            c = BL[5]
                else:
                    if y == 41:
                        c = BL[6] if x % 4 != 3 else BL[5]
                    elif y == 42:
                        c = BL[2] if x % 6 == 0 else BL[1]
                    else:
                        c = slate_scale_pixel(x, y - 7, tone=0, seed=19)
                put(px, w, h, x, y, c)
        else:
            x_end = (w - 1) - outer_edge
            rib_r = (w - 1) - hip_rib
            for x in range(0, x_end + 1):
                if y <= 6 and x <= rib_r:
                    if y == 4:
                        c = TC[14] if x % 8 == 3 else TC[18]
                    elif y == 5:
                        c = TC[15] if x % 2 == 0 else TC[13]
                    else:
                        c = TC[11]
                elif x in (rib_r, rib_r + 1):
                    # Warm bronze diagonal front-east hip roll (`＼`)!
                    c = TC[18] if x == rib_r else TC[11]
                elif x > rib_r + 1:
                    # Shaded East 3/4 side roof facet — calm dark indigo slate courses
                    if x == x_end:
                        c = BL[1]
                    else:
                        h_band = (y - 4) % 4
                        v_tick = ((x + (y // 4) * 2) % 4) == 3
                        if h_band == 3 or v_tick:
                            c = BL[1]
                        elif h_band == 0:
                            c = BL[4]
                        elif h_band == 1:
                            c = BL[3] if x % 2 == 0 else BL[4]
                        else:
                            c = BL[2]
                else:
                    if y == 41:
                        c = BL[6] if x % 4 != 3 else BL[5]
                    elif y == 42:
                        c = BL[2] if x % 6 == 0 else BL[1]
                    else:
                        c = slate_scale_pixel(x, y - 7, tone=0, seed=19)
                put(px, w, h, x, y, c)

    draw_limestone_eave_cornice(px, w, h, 0, w - 1, 43)
    if not is_left:
        vline(px, w, h, w - 1, 43, 47, GY[11])
    return im


# ===========================================================================
# 2. Classical Limestone Pediment & Seamless `╱╲` Receding Gable Trio (`4w` = 64px)
# ===========================================================================

def _gable_receding_pixel(x: int, y: int) -> tuple[int, int, int, int]:
    """16px-periodic (`ym = y % 16`) diagonal (`╱ ╲`) scalloped indigo-slate courses!

    Guarantees ZERO 16px horizontal seam across `sl_gable_valley_4w` -> `sl_gable_slope_4w` -> `sl_gable_front_4w`,
    with warm bronze central ridge roll (`x=31..32`) and clear top-left lighting (`left_L > right_L + 6`).
    """
    ym = y % 16
    if x == 0:
        return BL[1]  # crisp slate West sel-out
    if x == 63:
        return BL[1]  # crisp slate East sel-out
    if x == 1:
        return BL[6] if ym % 4 != 3 else BL[4]
    # Center 2px bevelled bronze ridge roll (`x=31..32`) + 1px East ridge cast shadow (`x=33`)
    if x == 31:
        return TC[21] if ym % 8 != 0 else TC[15]
    if x == 32:
        return TC[14] if ym % 8 != 0 else TC[10]
    if x == 33:
        return BL[1]

    if x < 31:
        # Sunlit West `╱` diagonal slate courses (`ym = y % 16` periodic, velvety indigo-violet with zero 1px white specks!)
        u = (ym + ((31 - x) * 3) // 4) % 16
        course = u // 4
        ru = u % 4
        shingle = (x + (course % 2) * 2) // 4
        sx = (x + (course % 2) * 2) % 4
        hv = _h2(shingle, course, 83)
        if ru == 0:
            return BL[4] if sx in (0, 3) else BL[5]
        if ru == 1:
            if sx == 0:
                return BL[4]
            return BL[6] if sx in (1, 2) else BL[5]
        if ru == 2:
            if sx == 0:
                return BL[4]
            return BL[6] if (sx in (1, 2) and hv % 4 != 0) else BL[5]
        # ru == 3: rounded scallop belly
        return BL[5] if sx in (1, 2) else BL[4]

    # Shaded East `╲` diagonal slate courses (`ym = y % 16` periodic!)
    u = (ym + ((x - 32) * 3) // 4) % 16
    course = u // 4
    ru = u % 4
    shingle = (x + (course % 2) * 2) // 4
    sx = (x + (course % 2) * 2) % 4
    hv = _h2(shingle, course, 97)
    if ru == 0:
        return BL[1]
    if ru == 1:
        return BL[1] if sx == 0 else (BL[4] if (sx == 1 and hv % 4 == 0) else BL[3])
    if ru == 2:
        return BL[4] if (sx in (1, 2) and hv % 3 == 0) else (BL[3] if sx in (1, 2) else BL[2])
    return BL[2] if sx in (1, 2) else BL[1]


def build_sl_gable_slope_4w() -> Image.Image:
    im = new_canvas(4, 1)  # 64x16
    w, h = im.size
    px = im.load()
    for y in range(h):
        for x in range(w):
            put(px, w, h, x, y, _gable_receding_pixel(x, y))
    return im


def build_sl_gable_valley_4w() -> Image.Image:
    """`4x2` (`64x32`) `^` valley join: 100% transparent above `^` seam, seamless `y % 16` into `sl_gable_slope_4w`."""
    im = new_canvas(4, 2)  # 64x32
    w, h = im.size
    px = im.load()
    for x in range(w):
        d = abs(x + 0.5 - 32.0) / 32.0
        e = int(round(d * 28))  # e(31)=0, e(0)=28 -> top 6x6 corners 100% transparent, bottom 4 rows 100% opaque!
        for y in range(e, h):
            put(px, w, h, x, y, _gable_receding_pixel(x, y))
        # Crisp valley lead/bronze flashing along `^` seam
        if x in (31, 32):
            put(px, w, h, x, 0, TC[21] if x == 31 else TC[14])
            put(px, w, h, x, 1, TC[18] if x == 31 else TC[11])
        elif x < 31:
            put(px, w, h, x, e, BL[1])
            if e + 1 < h:
                put(px, w, h, x, e + 1, BL[6] if x % 2 == 0 else BL[5])
        else:
            put(px, w, h, x, e, BL[1])
            if e + 1 < h:
                put(px, w, h, x, e + 1, BL[2])
    return im


def build_sl_gable_front_4w() -> Image.Image:
    """`4x2` (`64x32`) Classical Beodeul Limestone Pediment + Seamless `╱╲` Indigo-Slate Roof + Carved Rosette."""
    im = new_canvas(4, 2)  # 64x32
    w, h = im.size
    px = im.load()

    for x in range(w):
        d = abs(x + 0.5 - 32.0) / 32.0
        e_front = 2 + int(round(d * 22))  # Apex y=2 at center -> eaves y=24 at outer edges

        # 1. Receding `╱╲` slate roof slopes above classical pediment cornice
        for y in range(0, min(h, e_front)):
            put(px, w, h, x, y, _gable_receding_pixel(x, y))

        # 2. Raking white-limestone pediment cornice (`4px` deep + soft under-rake shadow)
        if e_front < h:
            put(px, w, h, x, e_front, BL[1] if x in (0, 63) else (GY[25] if x < 32 else GY[24]))
        if e_front + 1 < h:
            put(px, w, h, x, e_front + 1, GY[15] if x in (0, 63) else (PL[12] if x < 32 else PL[10]))
        if e_front + 2 < h:
            is_dentil = (x % 3) != 0
            put(px, w, h, x, e_front + 2, GY[12] if x in (0, 63) else (GY[22] if is_dentil else PL[5]))
        if e_front + 3 < h and 2 <= x <= 61:
            put(px, w, h, x, e_front + 3, PL[3] if x < 32 else GY[12])

        # 3. Calm limestone tympanum + horizontal entablature base (`inset=2`, `x=2..61`)
        for y in range(e_front + 4, h):
            if x < 2 or x > 61:
                continue
            if y == 28:
                put(px, w, h, x, y, GY[25] if x < 48 else GY[24])
            elif y == 29:
                put(px, w, h, x, y, PL[10] if (x % 4) != 3 else GY[20])
            elif y == 30:
                put(px, w, h, x, y, GY[22] if (x % 4) != 2 else PL[4])
            elif y == 31:
                put(px, w, h, x, y, GY[12] if x >= 32 else PL[4])
            else:
                if x in (2, 3):
                    put(px, w, h, x, y, GY[25] if x == 2 else PL[12])
                elif x in (60, 61):
                    put(px, w, h, x, y, GY[18] if x == 60 else GY[12])
                elif y == e_front + 4:
                    put(px, w, h, x, y, PL[5] if x < 32 else GY[15])
                else:
                    put(px, w, h, x, y, ashlar_wall_pixel(x, y, shade=(1 if x < 32 else 0), seed=51))

    # Restrained bronze-gold acroterion finial at pediment apex (31..32, 0..2)
    for dx, dy, col in [
        (31, 0, GD[1]), (32, 0, TC[21]),
        (30, 1, TC[21]), (31, 1, GD[0]), (32, 1, TC[18]), (33, 1, TC[13]),
        (31, 2, TC[21]), (32, 2, TC[15]),
    ]:
        put(px, w, h, dx, dy, col)

    # Carved circular limestone & royal-blue/gold rosette oculus centered at (31.5, 17.5), r=5.5
    cx, cy = 31.5, 17.5
    for y in range(11, 25):
        for x in range(25, 39):
            dist = math.hypot(x - cx, y - cy)
            if 4.6 <= dist <= 5.8:
                put(px, w, h, x, y, GY[25] if (x + y < cx + cy) else PL[4])
            elif 3.5 <= dist < 4.6:
                put(px, w, h, x, y, PL[12] if x < cx else GY[20])
            elif dist < 3.5:
                if dist < 1.3:
                    put(px, w, h, x, y, GD[1] if x <= 31 else TC[21])
                elif abs(x - cx) < 0.8 or abs(y - cy) < 0.8:
                    put(px, w, h, x, y, PL[12] if x <= 32 else GY[20])
                else:
                    put(px, w, h, x, y, BL[6] if (x + y < cx + cy) else BL[1])

    return im


# ===========================================================================
# 3. Cream-Lavender Ashlar Walls (`1x2`) & Full-Height 2-Tier Buttress (`1x4`)
# ===========================================================================

def build_sl_wall_ashlar_l() -> Image.Image:
    im = new_canvas(1, 2)  # 16x32
    w, h = im.size
    px = im.load()
    for y in range(h):
        # inset=2: x=0..1 transparent
        quoin_long = ((y // 5) % 2) == 0
        q_end = 7 if quoin_long else 5
        for x in range(2, w):
            if x <= q_end:
                if y % 5 == 4:
                    c = PL[4]
                elif x == 2:
                    c = GY[25]
                elif y % 5 == 0:
                    c = GY[25] if x < q_end else GY[22]
                elif x == q_end:
                    c = GY[20]
                else:
                    c = GY[24] if quoin_long else PL[12]
            elif x == q_end + 1:
                c = PL[6]  # 1px soft quoin relief transition onto ashlar
            else:
                c = ashlar_wall_pixel(x, y, shade=1, seed=11)
            put(px, w, h, x, y, c)
    return im


def build_sl_wall_ashlar_mA() -> Image.Image:
    im = new_canvas(1, 2)  # 16x32, 100% opaque
    w, h = im.size
    px = im.load()
    for y in range(h):
        for x in range(w):
            put(px, w, h, x, y, ashlar_wall_pixel(x, y, shade=0, seed=11))
    return im


def build_sl_wall_ashlar_mB() -> Image.Image:
    """`1x2` (`16x32`, `wall_mid`) Calm Cream-Lavender Ashlar B-Variation (v3: ZERO floating stubby column!).

    Natural stone-bond and subtle warm-tone variation (`manor.png` & `great-hall.png` style) with zero box frames
    so repeated ashlar bays never look mechanical or clip awkwardly against arched windows.
    """
    im = new_canvas(1, 2)  # 16x32, 100% opaque
    w, h = im.size
    px = im.load()
    for y in range(h):
        for x in range(w):
            put(px, w, h, x, y, ashlar_wall_pixel(x, y + 16, shade=0, seed=37))

    # Subtle weathered header stone & soft mortar patina on one internal block (`x=3..9, y=11..14`)
    for y in range(11, 15):
        for x in range(3, 10):
            put(px, w, h, x, y, PL[6] if y < 14 else PL[5])
    put(px, w, h, 4, 11, PL[10])
    put(px, w, h, 5, 11, PL[10])
    for y in range(22, 26):
        for x in range(9, 15):
            put(px, w, h, x, y, GY[22] if y < 25 else PL[5])
    return im


def build_sl_pilaster_buttress_4h() -> Image.Image:
    """`1x4` (`16x64`, `porch_column`, `minShaftPx=54`) Full-Height 2-Tier Stepped Stone Buttress (`great-hall.png`!).

    Spans continuously from roof eave/cornice (`gy_top - 1` opaque) down to 1F plinth/terrace (`gy_bot + 1` opaque):
      - `y=0..3`: `┬` moulded classical limestone capital (`x=3..12`)
      - `y=4..27`: Slender `6px` upper fluted/dressed stone pilaster (`x=5..10`) + `2px` cast shadow (`x=11..12`)
      - `y=28..32`: Sloped Gothic stone weathering set-off (`중앙 경사 빗물받이 단차`, flaring `6px -> 8px`)
      - `y=33..57`: Wider `8px` lower structural ashlar buttress pier (`x=4..11`) + `2px` cast shadow (`x=12..13`)
      - `y=58..62`: Flared `┴` moulded torus + dark dressed-granite socle (`x=2..13`), `y=63` transparent onto `GY[2]` contact shadow!
    """
    im = new_canvas(1, 4)  # 16x64
    w, h = im.size
    px = im.load()

    # 1. `┬` Classical Moulded Capital (`y=0..3`) directly kissing roof cornice above (`y=0` opaque across `x=3..12`!)
    for x in range(3, 13):
        put(px, w, h, x, 0, GY[25] if x <= 6 else (PL[12] if x <= 9 else (GY[18] if x <= 11 else GY[12])))
        put(px, w, h, x, 1, PL[12] if x <= 5 else (PL[10] if x <= 8 else (GY[20] if x <= 10 else GY[12])))
    put(px, w, h, 13, 1, PL[3])
    for x in range(4, 12):
        put(px, w, h, x, 2, GY[24] if x <= 5 else (PL[7] if x <= 8 else (GY[18] if x <= 10 else GY[12])))
        put(px, w, h, x, 3, PL[5] if x <= 9 else GY[12])
    put(px, w, h, 12, 2, PL[3])
    put(px, w, h, 12, 3, PL[3])

    # 2. Slender Upper Stone Pilaster (`y=4..27`, `x=5..10` = 6px wide + `x=11..12` soft cast shadow — exact `great-hall.png`!)
    upper_profile = [PL[12], PL[10], PL[7], GY[22], PL[6], GY[12]]
    for y in range(4, 28):
        if y in (11, 19):
            # Subtle horizontal stone drum joint (`great-hall.png` y=76, 90!)
            for dx, col in enumerate([PL[10], PL[5], PL[5], PL[5], PL[5], GY[12]]):
                put(px, w, h, 5 + dx, y, col)
        else:
            for dx, col in enumerate(upper_profile):
                put(px, w, h, 5 + dx, y, col)
        put(px, w, h, 11, y, PL[3])
        put(px, w, h, 12, y, PL[4])

    # 3. Sloped Stone Weathering Set-Off (`y=28..32` — `중앙 경사 빗물받이 단차` flaring from `x=5..10` to `x=4..11`)
    for x in range(4, 12):
        put(px, w, h, x, 28, GY[25] if x <= 7 else (PL[12] if x <= 9 else GY[18]))
    for x in range(3, 13):
        put(px, w, h, x, 29, GY[25] if x <= 5 else (PL[12] if x <= 8 else (GY[22] if x <= 10 else GY[15])))
        put(px, w, h, x, 30, PL[12] if x <= 5 else (PL[10] if x <= 8 else (PL[6] if x <= 10 else GY[12])))
    for x in range(4, 13):
        put(px, w, h, x, 31, PL[5] if x <= 10 else GY[11])
    for x in range(4, 12):
        put(px, w, h, x, 32, PL[12] if x == 4 else (PL[7] if x <= 8 else (GY[18] if x <= 10 else GY[12])))
    put(px, w, h, 12, 32, PL[3])

    # 4. Wider Lower Ashlar Buttress Pier (`y=33..57`, `x=4..11` = 8px wide + `x=12..13` cast shadow — exact `great-hall.png`!)
    lower_profile = [GY[25], PL[12], PL[10], PL[7], GY[22], PL[6], GY[18], GY[12]]
    for y in range(33, 58):
        if y in (40, 48, 55):
            for dx, col in enumerate([PL[12], PL[5], PL[5], PL[5], PL[5], PL[5], PL[4], GY[12]]):
                put(px, w, h, 4 + dx, y, col)
        else:
            for dx, col in enumerate(lower_profile):
                put(px, w, h, 4 + dx, y, col)
        put(px, w, h, 12, y, PL[3])
        put(px, w, h, 13, y, PL[4])

    # 5. Flared `┴` Moulded Limestone Torus & Dark Dressed-Granite Socle (`y=58..62`, `63px` continuous opaque shaft!)
    for x in range(3, 13):
        put(px, w, h, x, 58, GY[25] if x <= 5 else (PL[12] if x <= 8 else (GY[20] if x <= 10 else GY[12])))
        put(px, w, h, x, 59, PL[10] if x <= 6 else (GY[20] if x <= 9 else GY[11]))
    for x in range(2, 14):
        put(px, w, h, x, 60, GY[18] if x <= 6 else (GY[15] if x <= 10 else GY[8]))
        put(px, w, h, x, 61, GY[11] if x <= 6 else (GY[8] if x <= 10 else GY[5]))
        put(px, w, h, x, 62, GY[6] if x <= 6 else (GY[4] if x <= 10 else GY[3]))
    # y=63 stays transparent so `gy_bot + 1` (`y_local=63`) lands directly on the 1F wall's opaque `GY[2]` contact line!
    return im


def build_sl_wall_ashlar_r() -> Image.Image:
    im = new_canvas(1, 2)  # 16x32
    w, h = im.size
    px = im.load()
    for y in range(h):
        quoin_long = ((y // 5) % 2) == 0
        q_start = 8 if quoin_long else 10
        for x in range(0, 14):
            if x >= q_start:
                if y % 5 == 4:
                    c = GY[11]
                elif x == 13:
                    c = GY[11]
                elif y % 5 == 0:
                    c = GY[24] if x < 12 else GY[17]
                elif x == q_start:
                    c = GY[24]
                else:
                    c = GY[19] if quoin_long else PL[6]
            elif x == q_start - 1:
                c = PL[5]
            else:
                c = ashlar_wall_pixel(x, y, shade=-1, seed=17)
            put(px, w, h, x, y, c)
    return im


def _paint_dark_ground_plinth(px: Any, w: int, h: int, x0: int, x1: int) -> None:
    """Canonical Beodeul (`r2-09`/`r3-05`) dark dressed-granite ground plinth (`y=h-4..h-1`, `botLum <= 56`)!"""
    for xx in range(max(0, x0), min(w - 1, x1) + 1):
        joint = (xx % 7 == 0) and (x0 < xx < x1)
        put(px, w, h, xx, h - 4, GY[16] if not joint else GY[8])
        put(px, w, h, xx, h - 3, GY[9] if not joint else GY[5])
        put(px, w, h, xx, h - 2, GY[6] if not joint else GY[3])
        put(px, w, h, xx, h - 1, GY[2])


def build_sl_wall_plinth(kind: str) -> Image.Image:
    """`1x2` (`16x32`) Ground-Floor 1F Ashlar Wall with Heavy Dark Stone Plinth & Contact Shadow (`l`, `m`, `r`)."""
    if kind == "l":
        im = build_sl_wall_ashlar_l()
        _paint_dark_ground_plinth(im.load(), 16, 32, 2, 15)
    elif kind == "r":
        im = build_sl_wall_ashlar_r()
        _paint_dark_ground_plinth(im.load(), 16, 32, 0, 13)
    else:
        im = build_sl_wall_ashlar_mA()
        _paint_dark_ground_plinth(im.load(), 16, 32, 0, 15)
    return im


# ===========================================================================
# 4. Floor-Dividing Cornice Bands (`sl_band_cornice_l`, `m`, `r`, + cloister eave)
# ===========================================================================

def build_sl_band_cornice(kind: str) -> Image.Image:
    im = new_canvas(1, 1)  # 16x16
    w, h = im.size
    px = im.load()
    x0 = 1 if kind == "l" else 0
    x1 = 14 if kind == "r" else 15
    wx0 = 2 if kind == "l" else 0
    wx1 = 13 if kind == "r" else 15

    # Projecting classical limestone cornice y=0..6
    for x in range(x0, x1 + 1):
        put(px, w, h, x, 0, GY[25])
        put(px, w, h, x, 1, PL[12] if kind != "r" or x < 12 else GY[20])
        put(px, w, h, x, 2, GY[22] if x % 2 == 0 else PL[10])
        tooth = (x % 4) in (0, 1, 2)
        put(px, w, h, x, 3, GY[24] if tooth else GY[11])
        put(px, w, h, x, 4, PL[7] if tooth else GY[9])
        put(px, w, h, x, 5, GY[18])
        put(px, w, h, x, 6, GY[11])

    # Lower wall frieze y=7..15 (inset=2 on l/r)
    for y in range(7, 16):
        for x in range(wx0, wx1 + 1):
            if y == 7:
                c = PL[4] if x % 2 == 0 else GY[12]
            elif kind == "l" and x <= 5:
                c = GY[25] if x == 2 else GY[24]
            elif kind == "r" and x >= 10:
                c = GY[11] if x == 13 else GY[19]
            else:
                c = ashlar_wall_pixel(x, y + 4, shade=(1 if kind == "l" else (-1 if kind == "r" else 0)), seed=11)
            put(px, w, h, x, y, c)
    return im


def build_sl_band_cloister_eave() -> Image.Image:
    """`1x1` (`16x16`, `band_mid`) Sleek Indigo-Slate Cloister Lean-To Upper Ridge & Slope.

    Fuses seamlessly into `sl_piloti_cloister_walk` (`y=0..5` lower slate eave) with ZERO double-cornice stripe,
    while keeping `y=0..4` transparent (`P3` left==right 0 mismatch) to open up the inner courtyard view!
    """
    im = new_canvas(1, 1)  # 16x16
    w, h = im.size
    px = im.load()
    # y=0..4: transparent sky/courtyard view above low cloister ridge
    draw_gold_ridge_band(px, w, h, 0, w - 1, 5, seed=61)
    # y=8..15: 8px (= 2 exact 4px courses) indigo-slate lean-to slope continuing into `sl_piloti_cloister_walk` y=0..3!
    for y in range(8, 16):
        for x in range(w):
            put(px, w, h, x, y, slate_scale_pixel(x, y - 8, tone=0, seed=61))
    return im


# ===========================================================================
# 5. Beodeul Noble & Sacred Windows (`2x2` = 32x32)
# ===========================================================================

def build_sl_win_lancet_stained() -> Image.Image:
    """`2x2` (`32x32`) Pointed Gothic Double-Lancet Stained-Glass Window (`great-hall.png` signature)."""
    im = new_canvas(2, 2)  # 32x32
    w, h = im.size
    px = im.load()

    # Pointed outer limestone hood-mold & arch surround: x=4..27, y=2..29 (fits cleanly inside inset=2 walls!)
    cx = 15.5
    for y in range(2, 28):
        if y < 12:
            t = (y - 2) / 10.0
            half_w = 2.0 + (t ** 0.72) * 10.0
        else:
            half_w = 12.0
        xl = max(4, int(round(cx - half_w)))
        xr = min(27, int(round(cx + half_w)))
        for x in range(xl, xr + 1):
            if x in (xl, xl + 1):
                c = GY[25] if x == xl else PL[12]
            elif x in (xr - 1, xr):
                c = GY[18] if x == xr - 1 else GY[11]
            elif y <= 4:
                c = GY[24] if x < 16 else GY[19]
            else:
                # Interior stone tracery / tympanum background
                c = PL[5] if x < 16 else GY[12]
            put(px, w, h, x, y, c)

    # Circular gold-and-ruby quatrefoil tracery rose in the pointed arch apex (center 15.5, 8.5)
    for y in range(5, 13):
        for x in range(12, 20):
            d = math.hypot(x - 15.5, y - 8.5)
            if d <= 1.3:
                put(px, w, h, x, y, GD[1])
            elif d <= 2.6:
                put(px, w, h, x, y, RD[2] if (x + y) % 2 == 0 else GD[0])
            elif d <= 3.5:
                put(px, w, h, x, y, BL[3])

    # Twin pointed stained-glass lancet lights: left x=7..14, right x=17..24, y=11..26
    for lx0, lx1 in [(7, 14), (17, 24)]:
        lcx = (lx0 + lx1) / 2.0
        for y in range(11, 27):
            if y < 15:
                hw = 1.2 + ((y - 11) / 4.0) * 2.8
            else:
                hw = 4.0
            for x in range(lx0, lx1 + 1):
                if abs(x - lcx) > hw:
                    continue
                # Lead came crossbars every 4px vertically
                if y in (16, 21):
                    c = GY[9]
                elif y <= 14:
                    c = GD[0] if abs(x - lcx) < 1.2 else TL[1]
                elif y <= 20:
                    if (x + y) % 5 == 0:
                        c = TL[1]
                    elif x == lx0 + 1 and y in (17, 18):
                        c = BL[7]  # stained glass sky glint
                    else:
                        c = BL[6] if x < lcx else BL[5]
                else:
                    if (x + y) % 6 == 0:
                        c = RD[14]
                    else:
                        c = BL[4] if x < lcx else BL[1]
                put(px, w, h, x, y, c)

    # Central slender limestone mullion x=15..16, y=12..26
    for y in range(12, 27):
        put(px, w, h, 15, y, GY[24])
        put(px, w, h, 16, y, PL[4])

    # Projecting sloped limestone sill + twin corbels y=27..30
    hline(px, w, h, 3, 28, 27, GY[25])
    hline(px, w, h, 3, 28, 28, PL[10])
    hline(px, w, h, 4, 27, 29, GY[12])
    for cx0 in (6, 24):
        rect(px, w, h, cx0, 29, cx0 + 1, 30, GY[20])
        put(px, w, h, cx0 + 1, 30, GY[9])
    return im


def build_sl_win_noble_shutter() -> Image.Image:
    """`2x2` (`32x32`) Beodeul Manor Tall Window + Carved Oak Louvered Shutters + Blooming Flowerbox (`manor.png`)."""
    im = new_canvas(2, 2)  # 32x32
    w, h = im.size
    px = im.load()

    # Projecting stone lintel hood y=2..4, x=7..24
    hline(px, w, h, 7, 24, 2, GY[25])
    hline(px, w, h, 7, 24, 3, PL[12])
    hline(px, w, h, 8, 23, 4, GY[12])

    # White-limestone window frame x=9..22, y=5..24
    rect(px, w, h, 9, 5, 22, 24, GY[25])
    vline(px, w, h, 22, 5, 24, GY[19])
    # Dark slate-blue glass panes x=11..20, y=6..23
    for y in range(6, 24):
        for x in range(11, 21):
            if x in (15, 16) or y in (11, 17):
                # Crisp white muntin bars (`manor.png`!)
                c = GY[25] if x == 15 or y in (11, 17) else GY[20]
            elif x in (11, 12) and y in (7, 8, 13):
                c = BL[7] if (x + y) % 2 == 0 else TL[1]  # crisp upper-left sky glint
            elif y < 14:
                c = BL[3] if x < 16 else BL[4]
            else:
                c = BL[1] if x >= 16 else BL[2]
            put(px, w, h, x, y, c)

    # Carved dark-oak louvered shutters: left x=4..8, right x=23..27, y=5..24
    for sx0, sx1, is_left in [(4, 8, True), (23, 27, False)]:
        for y in range(5, 25):
            for x in range(sx0, sx1 + 1):
                if x == sx0:
                    c = TC[18] if is_left else TC[13]
                elif x == sx1:
                    c = TC[6] if is_left else TC[4]
                elif y in (5, 24):
                    c = TC[15]
                elif y in (9, 20) and x in (sx0 + 1, sx1 - 1):
                    c = GD[0]  # brass shutter strap hinge
                else:
                    # Horizontal wood louvers every 2px
                    c = (TC[16] if is_left else TC[13]) if (y % 2 == 0) else TC[7]
                put(px, w, h, x, y, c)

    # Stone sill + overflowing timber flowerbox (`manor.png`!) y=25..30, x=6..25
    hline(px, w, h, 6, 25, 25, GY[24])
    # Foliage & blossoms y=23..26
    blossom_pts = {
        (8, 24): RD[2], (9, 23): RD[14], (12, 24): GD[0], (13, 23): GD[1],
        (16, 24): RD[2], (19, 23): BL[7], (20, 24): GD[0], (23, 24): RD[14],
    }
    for y in range(23, 27):
        for x in range(7, 25):
            if (x, y) in blossom_pts:
                put(px, w, h, x, y, blossom_pts[(x, y)])
            elif y >= 24 or (x % 3 != 0):
                put(px, w, h, x, y, GR[5] if (x + y) % 2 == 0 else (GR[2] if y == 26 else GR[3]))

    # Carved timber planter box y=27..29 + shadow y=30
    hline(px, w, h, 7, 24, 27, TC[18])
    hline(px, w, h, 7, 24, 28, TC[12])
    hline(px, w, h, 8, 23, 29, TC[6])
    hline(px, w, h, 8, 23, 30, GY[11])
    return im


# ===========================================================================
# 6. Monumental 2-Storey Portals & Special Connectors
# ===========================================================================

def _draw_cylindrical_column(px: Any, w: int, h: int, x0: int, y0: int, y1: int) -> None:
    """Smooth 3D Cylindrical White-Limestone Column (`6px` un-split round shaft + `┬` capital + `┴` base + `1px` cast shadow).

    Modeled on `manor.png` & `parts_mansard_manor.py` v3:
      - ZERO central grey split stripe (eliminates the 'two-noodle' column artifact!).
      - Smooth NW->SE cylinder shading `[GY[25], PL[12], PL[10], GY[22], GY[18], GY[12]]` + `x0+6` `PL[3]` cast shadow.
    """
    # 1. `┬` Classical Corinthian/Doric Capital (`y0 .. y0+3`, `8px` abacus `x0-1 .. x0+6`)
    abacus_shd = [GY[20], GY[22], PL[10], GY[20], GY[18], GY[15], GY[12], GY[9]]
    abacus_lit = [GY[25], GY[25], PL[12], PL[10], GY[22], GY[18], GY[14], GY[11]]
    volutes = [GY[24], GD[1], PL[12], PL[10], GY[20], TC[21], GY[12], PL[3]]
    necking = [GY[25], PL[12], PL[10], GY[20], GY[16], GY[12]]
    for dx in range(8):
        put(px, w, h, x0 - 1 + dx, y0, abacus_shd[dx])
        put(px, w, h, x0 - 1 + dx, y0 + 1, abacus_lit[dx])
        put(px, w, h, x0 - 1 + dx, y0 + 2, volutes[dx])
    put(px, w, h, x0 + 7, y0 + 1, PL[3])
    for dx in range(6):
        put(px, w, h, x0 + dx, y0 + 3, necking[dx])
    put(px, w, h, x0 + 6, y0 + 3, PL[3])

    # 2. Smooth Unbroken 3D Cylindrical Shaft (`y0+4 .. y1-4`, `x0 .. x0+5`) + `1px` right cast shadow (`x0+6`)
    shaft_cols = [GY[25], PL[12], PL[10], GY[22], GY[18], GY[12]]
    drum_cols = [GY[24], PL[10], PL[7], GY[19], GY[15], GY[11]]
    y_mid = (y0 + 4 + y1 - 4) // 2
    for y in range(y0 + 4, y1 - 3):
        prof = drum_cols if y == y_mid else shaft_cols
        for dx in range(6):
            put(px, w, h, x0 + dx, y, prof[dx])
        put(px, w, h, x0 + 6, y, PL[3] if y < y1 - 5 else GY[11])

    # 3. `┴` Moulded Attic Torus & Plinth Base (`y1-3 .. y1`, `8px` wide `x0-1 .. x0+6`)
    torus_top = [GY[25], GY[25], PL[12], PL[10], GY[19], GY[12]]
    for dx in range(6):
        put(px, w, h, x0 + dx, y1 - 3, torus_top[dx])
    put(px, w, h, x0 + 6, y1 - 3, PL[3])
    torus_bot = [GY[25], PL[12], PL[10], PL[7], GY[20], GY[16], GY[12], GY[9]]
    plinth_top = [GY[24], PL[10], GY[22], GY[19], GY[16], GY[12], GY[9], GY[6]]
    plinth_bot = [GY[18], GY[16], GY[15], GY[12], GY[11], GY[9], GY[6], GY[4]]
    for dx in range(8):
        put(px, w, h, x0 - 1 + dx, y1 - 2, torus_bot[dx])
        put(px, w, h, x0 - 1 + dx, y1 - 1, plinth_top[dx])
        put(px, w, h, x0 - 1 + dx, y1, plinth_bot[dx])
    put(px, w, h, x0 + 7, y1 - 1, PL[3])


def _draw_heraldic_shield(px: Any, w: int, h: int, cx: int, cy: int) -> None:
    """Blue-and-Gold Beodeul Royal Heraldic Shield (`gatehouse.png` crest elevated to palace scale)."""
    for dy in range(-5, 6):
        half = 5 if dy < 1 else max(0, 5 - (dy - 0))
        for dx in range(-half, half + 1):
            x, y = cx + dx, cy + dy
            if abs(dx) == half or dy == -5:
                c = GD[1] if dx <= 0 else TC[21]
            elif (dx == 0 and -3 <= dy <= 3) or (dy == -1 and abs(dx) <= 2):
                c = GD[1] if dx <= 0 else GD[0]
            else:
                c = BL[6] if (dx < 0 and dy < 0) else (BL[5] if dx <= 0 else BL[1])
            put(px, w, h, x, y, c)


def build_sl_portal_royal_triple_arch() -> Image.Image:
    """`6x3` (`96x48`, `grand_portal`) Royal Portico with `manor.png` 3/4 Indigo-Slate Canopy & 4 Cylindrical Columns!

    v3 Remaster:
      - Projecting `manor.png`-style 3/4 pitched indigo-slate porch canopy (`y=0..9`, flaring `x=8..87 -> x=1..94`
        with warm bronze ridge & diagonal hip rolls) + moulded white-limestone entablature (`y=10..12`) +
        deep 2px under-canopy cast shadow (`y=13..14`)!
      - 4 smooth, unbroken 3D cylindrical white-limestone columns (`col_xs = [3, 21, 69, 87]`, `6px` round shafts
        aligned directly over `sl_portal_stair_4w` cheek piers!).
      - Deeply recessed stained-glass radial fanlight + coffered gilded-oak palace double doors (`x=28..67`).
    """
    im = new_canvas(6, 3)  # 96x48, 100% opaque
    w, h = im.size
    px = im.load()

    # 1. Calm cream-lavender ashlar backing
    for y in range(h):
        for x in range(w):
            put(px, w, h, x, y, ashlar_wall_pixel(x, y, shade=0, seed=73))

    # 2. Projecting `manor.png` 3/4 Indigo-Slate Portico Canopy (`y=0..9`, flaring `x=8..87 -> x=1..94`)
    draw_gold_ridge_band(px, w, h, 8, 87, 0, seed=77)
    for y in range(2, 10):
        xl = max(1, 8 - (y - 1))   # flares 7 -> 1
        xr = min(94, 87 + (y - 1)) # flares 88 -> 94
        for x in range(xl, xr + 1):
            if x == xl:
                c = BL[1]
            elif x == xr:
                c = BL[1]
            elif x in (xl + 1, xl + 2):
                # Warm bronze West hip roll (`／`) like `manor.png` porch!
                c = TC[21] if x == xl + 1 else TC[14]
            elif x in (xr - 2, xr - 1):
                # Warm bronze East hip roll (`＼`)!
                c = TC[18] if x == xr - 2 else TC[11]
            elif y == 8:
                c = BL[6] if x % 4 != 3 else BL[5]
            elif y == 9:
                c = BL[2] if x % 6 == 0 else BL[1]
            else:
                c = slate_scale_pixel(x, y - 2, tone=0, seed=79)
            put(px, w, h, x, y, c)
        # Soft side cast shadow of projecting canopy onto ashlar wall (`x = xr + 1`)
        if xr + 1 < w:
            put(px, w, h, xr + 1, y, PL[3])

    # Moulded white-limestone portico entablature (`y=10..12`, `x=1..94`) + 2px deep canopy shadow (`y=13..14`)
    for x in range(1, 95):
        dentil = (x % 4) in (0, 1, 2)
        put(px, w, h, x, 10, GY[15] if x in (1, 94) else (GY[25] if x < 72 else GY[24]))
        put(px, w, h, x, 11, GY[12] if x in (1, 94) else (PL[12] if dentil else GY[16]))
        put(px, w, h, x, 12, GY[11] if x in (1, 94) else GY[18])
    hline(px, w, h, 2, 94, 13, GY[9])
    hline(px, w, h, 2, 94, 14, PL[3])

    # 3. Flanking Romanesque arched side bays (`x=11..18` left, `x=77..84` right, `y=16..42`)
    for bx0, bx1 in [(11, 18), (77, 84)]:
        bcx = (bx0 + bx1) / 2.0
        for y in range(15, 43):
            if y < 20:
                ry = (20 - y) / 5.0
                hw = math.sqrt(max(0.0, 1.0 - ry * ry)) * 4.0
            else:
                hw = 4.0
            for x in range(bx0 - 1, bx1 + 2):
                dist_x = abs(x - bcx)
                if hw < dist_x <= hw + 1.4:
                    put(px, w, h, x, y, GY[25] if x < bcx else GY[18])
                elif dist_x <= hw:
                    if y <= 17:
                        put(px, w, h, x, y, BL[1])  # recessed arch top shadow
                    elif 23 <= y <= 26 and abs(x - bcx) <= 1.2:
                        put(px, w, h, x, y, GD[1] if y <= 24 else GD[0])
                    elif y in (22, 29, 35) or abs(x - bcx) < 0.6:
                        put(px, w, h, x, y, GY[20] if y == 22 else GY[9])
                    else:
                        put(px, w, h, x, y, BL[5] if (y < 28 and x < bcx) else (BL[4] if x < bcx else BL[1]))
        # Carved stone sill balustrade at bottom of side bays (`y=39..43`)
        hline(px, w, h, bx0 - 1, bx1 + 1, 39, GY[25])
        hline(px, w, h, bx0 - 1, bx1 + 1, 40, PL[10])
        for x in range(bx0, bx1 + 1):
            put(px, w, h, x, 41, GY[24] if x % 2 == 0 else GY[12])
            put(px, w, h, x, 42, PL[7] if x % 2 == 0 else GY[9])
        hline(px, w, h, bx0 - 1, bx1 + 1, 43, GY[18])

    # 4. Deeply Recessed Central Royal Arch & Gilded-Oak Palace Double Doors (`x=28..67, y=14..47`)
    acx = 47.5
    for y in range(14, 48):
        if y < 25:
            ry = (25 - y) / 11.0
            hw = math.sqrt(max(0.0, 1.0 - ry * ry)) * 19.5
            hw_outer = math.sqrt(max(0.0, 1.0 - ((25 - y) / 13.0) ** 2)) * 21.8 if y >= 13 else 0.0
        else:
            hw = 19.5
            hw_outer = 21.8

        for x in range(26, 70):
            dx = abs(x - acx)
            if y < 25 and hw < dx <= hw_outer:
                ang = int(math.atan2(25 - y, x - acx) * 8.0)
                c = (GY[25] if x < acx else GY[22]) if ang % 2 == 0 else (PL[10] if x < acx else GY[16])
                put(px, w, h, x, y, c)
            elif dx <= hw:
                if y < 23:
                    # Recessed 2px dark stone arch soffit + gilded radial stained-glass fanlight!
                    r_fan = math.hypot(x - acx, (23 - y) * 1.45)
                    ang_deg = math.degrees(math.atan2(23 - y, x - acx))
                    if r_fan >= 17.5:
                        c = GY[7] if x < acx else GY[4]  # 3/4 arch reveal soffit shadow!
                    elif r_fan < 4.0:
                        c = GD[1] if r_fan < 2.2 else GD[0]
                    elif any(abs(ang_deg - a) < 5.5 for a in (30, 60, 90, 120, 150)) or abs(r_fan - 11.0) < 0.9:
                        c = GD[0] if x < acx else TC[21]
                    else:
                        c = TL[1] if r_fan < 8.8 else (BL[6] if x < acx else BL[4])
                    put(px, w, h, x, y, c)
                elif y in (23, 24):
                    put(px, w, h, x, y, GY[24] if y == 23 else GY[11])
                elif y >= 44:
                    # Seamless sunlit white-limestone landing tread (`y=44..47`) — ZERO dark shadow cut above stairs!
                    put(px, w, h, x, y, GY[25] if y == 44 else (PL[12] if y == 45 else (PL[10] if y == 46 else PL[4])))
                else:
                    # Deep recessed door jamb shadow (`x=28..29`, `66..67`, `y=25`) + carved walnut/oak palace doors
                    if y == 25 or x in (28, 67):
                        c = TC[3]
                    elif x in (29, 66):
                        c = TC[6]
                    elif x in (47, 48):
                        c = TC[4] if x == 47 else TC[20]  # crisp center split + sunlit astragal lip
                    else:
                        lx = (x - 30) if x < 47 else (x - 49)  # 0..16
                        in_coffer_x = 2 <= lx <= 14
                        in_coffer_y = (27 <= y <= 33) or (36 <= y <= 42)
                        if in_coffer_x and in_coffer_y:
                            if lx == 2 or y in (27, 36):
                                c = TC[6]
                            elif lx == 14 or y in (33, 42):
                                c = TC[19] if x < 48 else TC[15]
                            elif (lx in (7, 8, 9)) and (y in (30, 31)):
                                c = GD[1] if y == 30 else TC[21]  # brass lion-ring knocker
                            else:
                                c = TC[13] if x < 48 else TC[10]
                        else:
                            c = TC[16] if x < 48 else TC[12]
                    put(px, w, h, x, y, c)

    # 5. Four Smooth Un-Split 3D Cylindrical White-Limestone Columns (`col_xs = [3, 21, 69, 87]`)
    for col_x in (3, 21, 69, 87):
        _draw_cylindrical_column(px, w, h, col_x, 13, 44)
    # Outer 1-tile bays (`x=0..15` & `x=80..95`) get grounded plinths to match flanking `sl_wall_plinth_*`,
    # while central 4-tile stair approach (`x=16..79`) keeps continuous white-limestone pedestals & landing!
    _paint_dark_ground_plinth(px, w, h, 0, 15)
    _paint_dark_ground_plinth(px, w, h, 80, w - 1)
    hline(px, w, h, 0, 15, h - 1, GY[2])
    hline(px, w, h, 80, w - 1, h - 1, GY[2])
    for y_ped in range(45, 48):
        # Inner-left column pedestal continuation (`x=19..27` -> aligns with `sl_portal_stair_4w` `x=3..11`)
        put(px, w, h, 19, y_ped, GY[15])
        for xx in range(20, 27):
            put(px, w, h, xx, y_ped, GY[25] if (y_ped == 45 and xx <= 23) else (PL[12] if xx <= 23 else PL[10]))
        put(px, w, h, 27, y_ped, GY[15])
        # Inner-right column pedestal continuation (`x=68..76` -> aligns with `sl_portal_stair_4w` `x=52..60`)
        put(px, w, h, 68, y_ped, GY[24])
        for xx in range(69, 76):
            put(px, w, h, xx, y_ped, PL[10] if xx <= 72 else GY[19])
        put(px, w, h, 76, y_ped, GY[11])
        # Smooth marble landing outer wings (`x=16..18` & `x=77..79`)
        for xx in (16, 17, 18):
            put(px, w, h, xx, y_ped, GY[24] if y_ped < 47 else PL[4])
        for xx in (77, 78, 79):
            put(px, w, h, xx, y_ped, GY[20] if y_ped < 47 else GY[14])

    # 6. Royal Beodeul Blue-Gold Heraldic Escutcheon crowning the canopy entablature (`cx=47, cy=9`)
    _draw_heraldic_shield(px, w, h, 47, 9)
    return im


def build_sl_portal_rose_cathedral() -> Image.Image:
    """`4x4` (`64x64`, `grand_portal`) 3/4 Cathedral Rose-Window Portico + 3-Tier Stepped Gothic Buttresses + Stone Steps!

    v3 Remaster:
      - Replaces the flat unshaded pink/grey side rectangles with authentic **3-Tier Stepped Gothic Limestone Buttresses**
        (`상단 뾰족 피나클 소첨탑 -> 중단 경사 빗물받이 단차 -> 하단 확장 부벽 기단 + 석재 줄눈`) in the SAME unified cream-lavender
        limestone family (`GY[25]/PL[12]/PL[10]/GY[22]/GY[18]/GY[12]`) with true NW 3D lighting on both piers!
      - Adds 3 sculpted white-limestone cathedral steps + flanking cheek blocks (`y=57..63`, `grounded=True`).
    """
    im = new_canvas(4, 4)  # 64x64
    w, h = im.size
    px = im.load()

    # 1. Central ashlar portal wall (`x=2..61` at upper tiers matching `sl_gable_front_4w` inset=2, widening to `0..63` at base)
    for y in range(h):
        x_l_wall = 2 if y < 43 else 0
        x_r_wall = 61 if y < 43 else 63
        for x in range(x_l_wall, x_r_wall + 1):
            put(px, w, h, x, y, ashlar_wall_pixel(x, y, shade=0, seed=83))

    # 2. Foreshortened 3/4 Stained-Glass Rose Window (`rx=12.5, ry=10.5`, `cx=31.5, cy=15.0`)
    rcx, rcy = 31.5, 15.0
    for y in range(3, 28):
        for x in range(18, 46):
            dx, dy = x - rcx, (y - rcy) * 1.18
            dist = math.hypot(dx, dy)
            if 10.8 <= dist <= 12.8:
                # Deeply moulded circular stone hood & inner reveal shadow
                put(px, w, h, x, y, GY[11] if (dx < 0 and dy < 0 and dist < 11.7) else (GY[25] if dx + dy < 0 else (PL[10] if dx < 4 else GY[16])))
            elif dist < 10.8:
                ang = (math.degrees(math.atan2(dy, dx)) + 360.0) % 360.0
                spoke_dist = min(abs((ang % 45.0)), abs(45.0 - (ang % 45.0)))
                if dist < 2.1:
                    c = GD[1] if dist < 1.2 else GD[0]
                elif 2.1 <= dist < 3.1:
                    c = PL[12] if dx < 0 else GY[20]
                elif spoke_dist < (7.5 if dist < 6.2 else 4.8):
                    c = PL[10] if dx < 0 else GY[16]
                elif dist < 6.2:
                    sec = int(ang // 45.0)
                    c = RD[2] if sec % 2 == 0 else TL[1]
                elif 6.2 <= dist < 7.3:
                    c = GD[0] if int(ang // 22.5) % 2 == 0 else GY[18]
                else:
                    sec = int(ang // 22.5)
                    if sec % 4 == 0:
                        c = BL[7] if dist < 9.2 else BL[6]
                    elif sec % 4 == 1:
                        c = TL[1]
                    elif sec % 4 == 2:
                        c = RD[14] if dist > 9.2 else GD[0]
                    else:
                        c = BL[5] if dx < 0 else BL[4]
                put(px, w, h, x, y, c)

    # Moulded Gothic stringcourse & trefoil frieze between Rose Window & Pointed Portal (`y=28..30`)
    hline(px, w, h, 10, 53, 28, GY[25])
    for x in range(10, 54):
        put(px, w, h, x, 29, PL[10] if x % 3 != 2 else GY[15])
    hline(px, w, h, 10, 53, 30, GY[12])

    # 3. Deeply Recessed Triple-Order Pointed Gothic Archivolt, Tympanum & Cathedral Doors (`y=31..56`)
    pcx = 31.5
    for y in range(31, 58):
        if y < 45:
            t = (y - 31) / 14.0
            hw_out = 2.5 + (t ** 0.74) * 17.5  # 2.5 -> 20.0 (x=11..51)
            hw_mid = max(0.0, hw_out - 2.6)
            hw_in = max(0.0, hw_out - 5.2)
        else:
            hw_out, hw_mid, hw_in = 20.0, 17.4, 14.8

        for x in range(11, 53):
            adx = abs(x - pcx)
            if hw_mid < adx <= hw_out:
                j = (y % 4 == 0)
                put(px, w, h, x, y, (PL[10] if j else GY[25]) if x < pcx else (GY[14] if j else GY[20]))
            elif hw_in < adx <= hw_mid:
                put(px, w, h, x, y, (GY[22] if (x + y) % 2 == 0 else PL[6]) if x < pcx else (GY[16] if (x + y) % 2 == 0 else GY[11]))
            elif adx <= hw_in:
                if y < 43:
                    # Recessed tympanum with golden sacred rose medallion
                    if adx >= hw_in - 1.2:
                        c = GY[7]  # deep Gothic arch soffit shadow
                    else:
                        td = math.hypot(x - pcx, y - 38.5)
                        if td < 2.2:
                            c = GD[1] if x <= 31 else GD[0]
                        elif td < 3.9:
                            c = GD[0] if (x + y) % 2 == 0 else BL[6]
                        else:
                            c = BL[4] if x < pcx else BL[1]
                    put(px, w, h, x, y, c)
                elif y in (43, 44):
                    put(px, w, h, x, y, GY[24] if y == 43 else GY[9])
                else:
                    # Double Gothic Oak Cathedral Doors with wrought-iron strap hinges (`y=45..56`)
                    if x in (17, 46) or y == 45:
                        c = TC[3]
                    elif x in (31, 32):
                        c = TC[4] if x == 31 else TC[18]
                    elif y in (48, 53) and 19 <= x <= 44:
                        c = GD[0] if x in (20, 27, 36, 43) else GY[18]
                    elif x in (28, 35) and y == 50:
                        c = GD[1]
                    else:
                        c = TC[15] if (x % 3 == 0 and x < 31) else (TC[12] if x < 31 else (TC[10] if x % 3 == 0 else TC[7]))
                    put(px, w, h, x, y, c)

    # 4. Left (`is_l=True`) & Right (`is_l=False`) 3-Tier Stepped Gothic Limestone Buttresses (`y=0..63`)
    #    Unified cream-lavender stone palette (`GY[25], PL[12], PL[10], GY[22], GY[18], GY[12]`) + ashlar joints!
    for is_l in (True, False):
        # Tier 0 (`y=0..9`): Pointed Carved Limestone Gothic Pinnacle Finial (`cx_p = 6` left, `57` right)
        cx_p = 6 if is_l else 57
        put(px, w, h, cx_p, 0, GD[1] if is_l else TC[21])
        put(px, w, h, cx_p, 1, GY[25] if is_l else GY[24])
        for y in range(2, 10):
            hw_p = min(3, (y - 1) // 2)  # 0 -> 3 (`x=3..9` left, `x=54..60` right)
            for dx in range(-hw_p, hw_p + 1):
                xx = cx_p + dx
                if dx == -hw_p:
                    c = GY[25] if is_l else GY[24]
                elif dx == hw_p:
                    c = GY[15] if is_l else GY[11]
                elif dx < 0:
                    c = PL[12] if is_l else PL[10]
                else:
                    c = PL[10] if is_l else GY[20]
                put(px, w, h, xx, y, c)
            if y >= 5:
                put(px, w, h, cx_p + hw_p + 1, y, PL[3] if is_l else GY[11])
        hline(px, w, h, cx_p - 3, cx_p + 3, 9, GY[25] if is_l else GY[22])
        hline(px, w, h, cx_p - 3, cx_p + 3, 10, PL[5] if is_l else GY[14])

        # Tier 1 (`y=11..21`): Slender `7px` Upper Buttress Shaft (`x=3..9` left, `x=54..60` right) + blind lancet niche
        bx1 = 3 if is_l else 54
        t1_prof = [GY[25], PL[12], PL[10], PL[7], GY[22], GY[18], GY[12]] if is_l else [GY[24], PL[10], PL[7], GY[22], GY[19], GY[15], GY[11]]
        for y in range(11, 22):
            joint = y in (15, 19)
            for dx in range(7):
                xx = bx1 + dx
                if joint:
                    c = PL[10] if dx == 0 else (PL[5] if is_l else GY[15])
                elif 13 <= y <= 18 and dx in (2, 3, 4):
                    # Subtle recessed Gothic blind panel inside upper buttress
                    c = PL[5] if (y == 13 or dx == 2) else (GY[20] if is_l else GY[17])
                else:
                    c = t1_prof[dx]
                put(px, w, h, xx, y, c)
            if is_l:
                put(px, w, h, bx1 + 7, y, PL[3])
            else:
                put(px, w, h, bx1 - 1, y, PL[4])

        # Sloped Weathering Step 1 (`y=22..25`, stepping outward to `9px`: `x=2..10` left, `x=53..61` right)
        wx1_l, wx1_r = (2, 10) if is_l else (53, 61)
        for x in range(wx1_l, wx1_r + 1):
            u_b = (x - wx1_l) / 8.0
            put(px, w, h, x, 22, GY[25] if u_b < 0.45 else (PL[12] if u_b < 0.78 else GY[16]))
            put(px, w, h, x, 23, PL[12] if u_b < 0.40 else (PL[10] if u_b < 0.75 else GY[15]))
            put(px, w, h, x, 24, PL[10] if u_b < 0.50 else (GY[20] if u_b < 0.80 else GY[12]))
            put(px, w, h, x, 25, PL[5] if u_b < 0.65 else GY[11])

        # Tier 2 (`y=26..42`): Wider `9px` Mid Buttress Pier (`x=2..10` left, `x=53..61` right) with staggered ashlar joints
        bx2 = 2 if is_l else 53
        t2_prof = (
            [GY[25], PL[12], PL[10], PL[10], PL[7], GY[22], PL[6], GY[18], GY[12]]
            if is_l
            else [GY[24], PL[12], PL[10], PL[7], GY[22], PL[6], GY[18], GY[14], GY[9]]
        )
        for y in range(26, 43):
            joint = y in (30, 35, 40)
            vj_x = 4 if ((y // 5) % 2 == 0) else 6
            for dx in range(9):
                xx = bx2 + dx
                if joint:
                    c = PL[10] if dx == 0 else (PL[5] if dx < 7 else GY[12])
                elif dx == vj_x:
                    c = PL[5] if is_l else GY[15]
                else:
                    c = t2_prof[dx]
                put(px, w, h, xx, y, c)
            if is_l:
                put(px, w, h, bx2 + 9, y, PL[3])
            else:
                put(px, w, h, bx2 - 1, y, PL[4])

        # Sloped Weathering Step 2 (`y=43..46`, stepping outward to full `11px`: `x=0..10` left, `x=53..63` right)
        wx2_l, wx2_r = (0, 10) if is_l else (53, 63)
        for x in range(wx2_l, wx2_r + 1):
            u_b = (x - wx2_l) / 10.0
            put(px, w, h, x, 43, GY[25] if u_b < 0.45 else (PL[12] if u_b < 0.78 else GY[16]))
            put(px, w, h, x, 44, PL[12] if u_b < 0.40 else (PL[10] if u_b < 0.75 else GY[15]))
            put(px, w, h, x, 45, PL[10] if u_b < 0.50 else (GY[20] if u_b < 0.80 else GY[12]))
            put(px, w, h, x, 46, PL[5] if u_b < 0.65 else GY[11])

        # Tier 3 (`y=47..58`): Heavy `11px` Lower Flared Buttress Pier (`x=0..10` left, `x=53..63` right)
        bx3 = 0 if is_l else 53
        t3_prof = (
            [GY[25], PL[12], PL[12], PL[10], PL[10], PL[7], GY[22], PL[6], GY[18], GY[15], GY[11]]
            if is_l
            else [GY[24], PL[12], PL[10], PL[10], PL[7], GY[22], PL[6], GY[18], GY[15], GY[11], GY[8]]
        )
        for y in range(47, 59):
            joint = y in (51, 55)
            vj_x = 5 if ((y // 4) % 2 == 0) else 7
            for dx in range(11):
                xx = bx3 + dx
                if joint:
                    c = PL[10] if dx == 0 else (PL[5] if dx < 8 else GY[11])
                elif dx == vj_x:
                    c = PL[5] if is_l else GY[15]
                else:
                    c = t3_prof[dx]
                put(px, w, h, xx, y, c)
            if is_l:
                put(px, w, h, bx3 + 11, y, PL[3])
            else:
                put(px, w, h, bx3 - 1, y, PL[4])

        # Moulded `┴` Dark Dressed-Granite Buttress Socle (`y=59..63`, `12px` wide `0..11` left, `52..63` right)
        sx0, sx1 = (0, 11) if is_l else (52, 63)
        hline(px, w, h, sx0, sx1, 59, GY[24] if is_l else GY[20])
        _paint_dark_ground_plinth(px, w, h, sx0, sx1)

    # 5. Grand 3-Step Sculpted Cathedral Stone Entrance Stairs & Flanking Cheek Blocks (`y=57..63`, `x=12..51`)
    for y in range(57, 64):
        for x in range(12, 52):
            # Flanking carved stone stair cheek blocks at `x=12..15` and `x=48..51`
            if x <= 15 or x >= 48:
                is_lc = x <= 15
                if y == 57:
                    c = GY[25] if is_lc else GY[22]
                elif y <= 60:
                    c = (PL[12] if x in (12, 13, 48) else PL[10]) if is_lc else (PL[10] if x == 48 else GY[18])
                elif y == 61:
                    c = GY[15] if is_lc else GY[11]
                elif y == 62:
                    c = GY[7] if is_lc else GY[5]
                else:
                    c = GY[2]
                put(px, w, h, x, y, c)
            else:
                # 3 broad sunlit limestone cathedral steps (`x=16..47`)
                if y == 57:
                    c = GY[25]
                elif y == 58:
                    c = GY[14]
                elif y == 59:
                    c = PL[12] if x < 34 else GY[24]
                elif y == 60:
                    c = GY[11]
                elif y == 61:
                    c = PL[10] if x < 34 else GY[22]
                elif y == 62:
                    c = GY[7]
                else:
                    c = GY[2]
                put(px, w, h, x, y, c)

    hline(px, w, h, 0, w - 1, h - 1, GY[2])
    return im


def build_sl_portal_twin_bastion_gate() -> Image.Image:
    """`6x4` (`96x64`, `grand_portal`) Forward-Projecting Twin Bastion Drums + `gatehouse.png` Machicolated Gate!"""
    im = new_canvas(6, 4)  # 96x64
    w, h = im.size
    px = im.load()

    # 1. Recessed Central Curtain Wall (`x=22..73, y=0..51`) with `gatehouse.png` deep machicolation brackets!
    for y in range(0, 52):
        for x in range(22, 74):
            if y < 6:
                bx = (x - 24) % 8
                if bx in (6, 7):
                    continue
                c = GY[25] if (y == 0 or bx == 0) else (GY[15] if bx == 5 else (GY[24] if y < 3 else GY[20]))
                put(px, w, h, x, y, c)
            elif y in (6, 7):
                put(px, w, h, x, y, GY[25] if y == 6 else GY[20])
            elif y in (8, 9, 10, 11):
                # `gatehouse.png` alternating stone machicolation corbels (`2px` tooth / `2px` deep shadow pocket!)
                corb = ((x - 24) % 4) in (0, 1)
                if y == 8:
                    c = GY[24] if corb else GY[7]
                elif y == 9:
                    c = PL[7] if corb else GY[3]
                elif y == 10:
                    c = GY[15] if corb else GY[1]
                else:
                    c = GY[9] if corb else GY[5]
                put(px, w, h, x, y, c)
            else:
                put(px, w, h, x, y, ashlar_wall_pixel(x, y, shade=0, seed=91))
    _paint_dark_ground_plinth(px, w, 52, 22, 73)

    # 2. Recessed Fortress Portcullis & Brass-Studded Double Gate (`x=28..67, y=13..51`)
    gcx = 47.5
    for y in range(12, 52):
        if y < 29:
            ry = (29 - y) / 17.0
            hw = math.sqrt(max(0.0, 1.0 - ry * ry)) * 19.0
            hw_arch = math.sqrt(max(0.0, 1.0 - ((29 - y) / 20.0) ** 2)) * 22.0
        else:
            hw = 19.0
            hw_arch = 22.0

        for x in range(25, 71):
            dx = abs(x - gcx)
            if hw < dx <= hw_arch:
                ang = int(math.atan2(max(0.1, 29 - y), x - gcx) * 8.0)
                c = (GY[25] if x < gcx else GY[20]) if ang % 2 == 0 else (PL[10] if x < gcx else GY[15])
                put(px, w, h, x, y, c)
            elif dx <= hw:
                if y < 30:
                    is_vbar = ((x - 28) % 5) == 0
                    is_hbar = y in (19, 24, 28)
                    is_spike = (y in (28, 29)) and is_vbar
                    if is_spike:
                        c = GY[25]
                    elif is_vbar or is_hbar:
                        c = GY[20] if (is_vbar and is_hbar) else (GY[16] if x < gcx else GY[11])
                    else:
                        c = GY[1] if (x + y) % 2 == 0 else BL[1]
                    put(px, w, h, x, y, c)
                elif y >= 50:
                    put(px, w, h, x, y, GY[9] if y == 50 else GY[2])
                else:
                    if x in (47, 48):
                        c = TC[3] if x == 48 else TC[12]
                    elif y in (34, 41, 47):
                        c = GD[0] if ((x - 30) % 5 == 0) else GY[7]
                    elif y in (35, 42, 48):
                        c = GY[3]
                    elif x in (43, 52) and y in (44, 45):
                        c = GY[24] if y == 44 else GY[15]
                    else:
                        plank = (x - 28) % 4
                        c = TC[6] if plank == 0 else ((TC[16] if x < gcx else TC[13]) if plank == 1 else (TC[13] if x < gcx else TC[10]))
                    put(px, w, h, x, y, c)

    _draw_heraldic_shield(px, w, h, 47, 13)

    # 3. Forward-Projecting Twin Cylindrical Open-Battlement Bastions (`x=0..25` & `x=70..95`, projecting south to `y=63`!)
    for is_left, bx0 in [(True, 0), (False, 70)]:
        bcx = bx0 + 12.5
        abut_x0, abut_x1 = (bx0 + 15, bx0 + 25) if is_left else (bx0, bx0 + 10)
        for y in range(18, 48):
            for x in range(abut_x0, abut_x1 + 1):
                put(px, w, h, x, y, GY[6] if y >= 45 else ashlar_wall_pixel(x, y, shade=-1, seed=91))
        out_x0, out_x1 = (bx0, bx0 + 8) if is_left else (bx0 + 17, bx0 + 25)
        for y in range(16, 48):
            for x in range(out_x0, out_x1 + 1):
                if y >= 44:
                    put(px, w, h, x, y, GY[16] if y == 44 else (GY[9] if y == 45 else (GY[6] if y == 46 else GY[2])))
                else:
                    put(px, w, h, x, y, ashlar_wall_pixel(x, y, shade=(1 if is_left else -1), seed=91))

        _render_3d_open_battlement_unit(
            px,
            w,
            h,
            cx=bcx,
            cy=10.5,
            x_min=bx0,
            x_max=bx0 + 25,
            y_min=1,
            y_max=63,
            alpha_tilt=0.70,
            r_out=12.6,
            r_in=8.4,
            r_shaft=11.0,
            z_merlon=3.4,
            z_floor=-2.2,
            n_merlons=10,
            curved_bottom=True,
            seed=99 + bx0,
        )

        for ax, ay in [(bx0 + 8, 34), (bx0 + 16, 49)]:
            vline(px, w, h, ax, ay - 3, ay + 3, GY[0])
            vline(px, w, h, ax - 1, ay - 3, ay + 3, GY[24])
            hline(px, w, h, ax - 2, ax + 2, ay, GY[0])
            put(px, w, h, ax + 1, ay + 1, GY[11])

        ban_x = bx0 + 21 if is_left else bx0 + 2
        hline(px, w, h, ban_x - 1, ban_x + 3, 27, TC[18])
        for by in range(28, 39):
            for bdx in range(3):
                if by == 38 and bdx == 1:
                    continue
                c = (GD[1] if by == 31 else GD[0]) if (by in (31, 32) and bdx == 1) else (BL[6] if bdx == 0 else (BL[5] if bdx == 1 else BL[1]))
                put(px, w, h, ban_x + bdx, by, c)

    return im


# ===========================================================================
# 6b. Seamless Cloister Colonnade (`4x2`), Gatehouse (`2x3`), & Courtyard Stair (`4x1`)
# ===========================================================================

# Shared 6px unified 3D cylindrical/dressed pier profile (`x_left_3px` + `x_right_3px` == `central_6px`!)
_CLOISTER_CAP_8 = [GY[25], GY[25], PL[12], PL[10], GY[22], GY[19], GY[15], GY[11]]
_CLOISTER_NECK_6 = [GY[24], PL[10], PL[7], GY[19], GY[15], GY[11]]
_CLOISTER_SHAFT_6 = [GY[25], PL[12], PL[10], GY[22], GY[18], GY[12]]
_CLOISTER_DRUM_6 = [GY[24], PL[10], PL[7], GY[19], GY[15], GY[11]]
_CLOISTER_TORUS_6 = [GY[25], PL[12], PL[10], GY[20], GY[16], GY[11]]
_CLOISTER_BASE1_8 = [GY[18], GY[16], GY[15], GY[14], GY[11], GY[9], GY[7], GY[5]]
_CLOISTER_BASE2_8 = [GY[9], GY[9], GY[8], GY[7], GY[6], GY[5], GY[4], GY[3]]


def _paint_cloister_pier_full(px: Any, w: int, h: int, x_shaft0: int, y_spring: int) -> None:
    """Paint central unified 6px 3D stone pier (`x_shaft0 .. x_shaft0+5`) from `y_spring` (`15`) to `y_spring+16` (`31`)."""
    for dx in range(8):
        put(px, w, h, x_shaft0 - 1 + dx, y_spring, _CLOISTER_CAP_8[dx])
        put(px, w, h, x_shaft0 - 1 + dx, y_spring + 14, _CLOISTER_BASE1_8[dx])
        put(px, w, h, x_shaft0 - 1 + dx, y_spring + 15, _CLOISTER_BASE2_8[dx])
        put(px, w, h, x_shaft0 - 1 + dx, y_spring + 16, GY[2])
    for dx in range(6):
        put(px, w, h, x_shaft0 + dx, y_spring + 1, _CLOISTER_NECK_6[dx])
        put(px, w, h, x_shaft0 + dx, y_spring + 13, _CLOISTER_TORUS_6[dx])
    for y in range(y_spring + 2, y_spring + 13):
        prof = _CLOISTER_DRUM_6 if y == y_spring + 7 else _CLOISTER_SHAFT_6
        for dx in range(6):
            put(px, w, h, x_shaft0 + dx, y, prof[dx])


def _paint_cloister_half_pier_left_edge(px: Any, w: int, h: int, y_spring: int) -> None:
    """Paint `x=0..2` (`x=0..3` cap/base) as the RIGHT half (`indices 3..5`) of a unified 6px pier!"""
    for dx in range(4):
        put(px, w, h, dx, y_spring, _CLOISTER_CAP_8[4 + dx])
        put(px, w, h, dx, y_spring + 14, _CLOISTER_BASE1_8[4 + dx])
        put(px, w, h, dx, y_spring + 15, _CLOISTER_BASE2_8[4 + dx])
        put(px, w, h, dx, y_spring + 16, GY[2])
    for dx in range(3):
        put(px, w, h, dx, y_spring + 1, _CLOISTER_NECK_6[3 + dx])
        put(px, w, h, dx, y_spring + 13, _CLOISTER_TORUS_6[3 + dx])
    for y in range(y_spring + 2, y_spring + 13):
        prof = _CLOISTER_DRUM_6 if y == y_spring + 7 else _CLOISTER_SHAFT_6
        for dx in range(3):
            put(px, w, h, dx, y, prof[3 + dx])


def _paint_cloister_half_pier_right_edge(px: Any, w: int, h: int, y_spring: int) -> None:
    """Paint `x=w-3..w-1` (`x=w-4..w-1` cap/base) as the LEFT half (`indices 0..2`) of a unified 6px pier!"""
    for dx in range(4):
        put(px, w, h, w - 4 + dx, y_spring, _CLOISTER_CAP_8[dx])
        put(px, w, h, w - 4 + dx, y_spring + 14, _CLOISTER_BASE1_8[dx])
        put(px, w, h, w - 4 + dx, y_spring + 15, _CLOISTER_BASE2_8[dx])
        put(px, w, h, w - 4 + dx, y_spring + 16, GY[2])
    for dx in range(3):
        put(px, w, h, w - 3 + dx, y_spring + 1, _CLOISTER_NECK_6[dx])
        put(px, w, h, w - 3 + dx, y_spring + 13, _CLOISTER_TORUS_6[dx])
    for y in range(y_spring + 2, y_spring + 13):
        prof = _CLOISTER_DRUM_6 if y == y_spring + 7 else _CLOISTER_SHAFT_6
        for dx in range(3):
            put(px, w, h, w - 3 + dx, y, prof[dx])


def _carve_vaulted_cloister_arch(
    px: Any,
    w: int,
    h: int,
    *,
    acx: float,
    y_top_wall: int,
    y_spring: int,
    rx_open: float = 13.0,
    ry_open: float = 5.8,
) -> None:
    """Carve smooth Romanesque arch + radial limestone voussoirs + 3/4 interior dark stone barrel-vault soffit!"""
    x0 = max(0, int(math.floor(acx - rx_open - 2)))
    x1 = min(w - 1, int(math.ceil(acx + rx_open + 2)))
    for y in range(y_top_wall, y_spring + 17):
        for x in range(x0, x1 + 1):
            if y < y_spring:
                nx = (x - acx) / rx_open
                ny = (y_spring - y) / ry_open
                r_ell = math.hypot(nx, ny)
                if 1.00 < r_ell <= 1.20:
                    # Moulded white-limestone archivolt voussoirs
                    ang = int(math.atan2(y_spring - y, x - acx) * 7.0)
                    if ang % 2 == 0:
                        px[x, y] = GY[25] if x < acx else GY[22]
                    else:
                        px[x, y] = PL[10] if x < acx else GY[16]
                elif r_ell <= 1.00:
                    # 3/4 Recessed Stone Barrel-Vault Soffit (`보울트 궁륭 두께면`)!
                    r_back = math.hypot((x - (acx + 0.8)) / (rx_open - 0.8), (y_spring - (y - 2.4)) / (ry_open - 0.3))
                    if r_back > 1.00:
                        ang_v = int(math.atan2(max(0.1, y_spring - y), x - acx) * 6.0)
                        if r_ell > 0.88:
                            px[x, y] = GY[11] if x < acx else GY[8]
                        elif ang_v % 3 == 0:
                            px[x, y] = GY[5]
                        else:
                            px[x, y] = GY[7] if x < acx else GY[4]
                    else:
                        px[x, y] = CLEAR
            else:
                if abs(x - acx) <= rx_open - 0.4:
                    px[x, y] = CLEAR


def build_sl_piloti_cloister_walk() -> Image.Image:
    """`4x2` (`64x32`, `piloti_bay`) Golden-Ratio Vaulted Stone Cloister Colonnade (`1층 아치 열주 회랑` v3).

    v3 Remaster:
      - `y=0..5`: Lower indigo-slate lean-to eave (continuing exact 4px shingle phase from `sl_band_cloister_eave`!).
      - `y=6..8`: Crisp classical white-limestone entablature & dentils (`ZERO` double-cornice layer-cake!).
      - `y=9..14`: Smooth Romanesque arches (`acx = 15.5, 47.5`) with **3/4 interior dark stone barrel-vault soffit**!
      - `y=15..31` (`17px` tall sturdy piers!): `x=0..2` right-half + `x=61..63` left-half fuse with adjacent modules
        into a **single unbroken `6px` 3D column** matching central pier `x=29..34`!
      - Bottom row `y=31` has `48px >= 24px` transparent openings!
    """
    im = new_canvas(4, 2)  # 64x32
    w, h = im.size
    px = im.load()

    # 1. `y=0..5`: Indigo-slate lean-to roof eave + smooth slate drip lip & shadow
    for y in range(0, 4):
        for x in range(w):
            put(px, w, h, x, y, slate_scale_pixel(x, y + 8, tone=0, seed=61))
    for x in range(w):
        put(px, w, h, x, 4, BL[6] if x % 4 != 3 else BL[5])
        put(px, w, h, x, 5, BL[2] if x % 6 == 0 else BL[1])

    # 2. `y=6..8`: Single classical white-limestone entablature
    for x in range(w):
        put(px, w, h, x, 6, GY[25] if x % 8 != 5 else GY[24])
        put(px, w, h, x, 7, PL[10] if (x % 4) in (0, 1, 2) else GY[14])
        put(px, w, h, x, 8, GY[12])

    # 3. `y=9..14`: Calm ashlar spandrel backing + twin vaulted arches (`acx = 15.5, 47.5`, springline `y=15`)
    for y in range(9, 16):
        for x in range(w):
            put(px, w, h, x, y, ashlar_wall_pixel(x, y, shade=0, seed=107))

    _carve_vaulted_cloister_arch(px, w, h, acx=15.5, y_top_wall=9, y_spring=15)
    _carve_vaulted_cloister_arch(px, w, h, acx=47.5, y_top_wall=9, y_spring=15)

    # Carved blue-gold spandrel rosette above central pier (`cx=31.5, cy=11.5`)
    for y in range(10, 14):
        for x in range(30, 34):
            d = math.hypot(x - 31.5, y - 11.5)
            if d <= 0.9:
                put(px, w, h, x, y, GD[1])
            elif d <= 1.9:
                put(px, w, h, x, y, BL[6] if x <= 31 else BL[4])

    # 4. `y=15..31`: Sturdy 17px stone piers (`0..2` right-half, `29..34` full 6px, `61..63` left-half)
    _paint_cloister_half_pier_left_edge(px, w, h, y_spring=15)
    _paint_cloister_pier_full(px, w, h, x_shaft0=29, y_spring=15)
    _paint_cloister_half_pier_right_edge(px, w, h, y_spring=15)
    return im


def build_sl_arch_cloister_gate() -> Image.Image:
    """`2x3` (`32x48`, `arcade_bay`) Vaulted Indigo-Slate Pediment & Open Academy Cloister Gatehouse (`x=8..9`).

    v3 Remaster (0px step compatibility with `sl_band_cloister_eave` + `sl_piloti_cloister_walk`):
      - `y=22..24` (`= y_walk 6..8`) matches the cloister limestone entablature to the exact 1px!
      - `y=31..47` (`= y_walk 15..31`) uses the exact same half-piers (`x=0..2` & `x=29..31`) so the gate piers fuse
        into seamless `6px` 3D columns with both flanking `sl_piloti_cloister_walk` wings!
      - `y=25..30` (`= y_walk 9..14`) features the matching 3/4 barrel-vault soffit + gilded wrought-iron fanlight!
    """
    im = new_canvas(2, 3)  # 32x48
    w, h = im.size
    px = im.load()

    # 1. Cross-gable indigo-slate roof (`╱╲`) + classical limestone pediment landing at `y=21` (`x=0, 31`)
    for x in range(w):
        d = abs(x + 0.5 - 16.0) / 16.0
        e = 4 + int(round(d * 16))  # apex y=4 -> eaves y=20 right above horizontal entablature y=22..24!
        r_top = max(1, e - 5)
        for y in range(r_top, e):
            if x in (15, 16) and y <= r_top + 1:
                c = TC[21] if x == 15 else TC[14]
            else:
                c = slate_scale_pixel(x, y, tone=(1 if x < 16 else -1), seed=67)
            put(px, w, h, x, y, c)
        # Raking white-limestone pediment cornice (`e .. e+2`) + tympanum fill down to `y=21`
        for y in range(e, 22):
            if y == e:
                c = GY[25] if x < 16 else GY[24]
            elif y == e + 1:
                c = PL[12] if x < 16 else PL[10]
            elif y == e + 2:
                c = PL[4] if x < 16 else GY[12]
            else:
                c = ashlar_wall_pixel(x, y, shade=(1 if x < 16 else 0), seed=67)
            put(px, w, h, x, y, c)

    # Bronze-gold acroterion finial (`y=0..3`)
    put(px, w, h, 15, 0, GD[1])
    put(px, w, h, 16, 0, TC[21])
    for x in range(14, 18):
        put(px, w, h, x, 1, GD[0] if x in (15, 16) else TC[18])
    put(px, w, h, 15, 2, TC[21])
    put(px, w, h, 16, 2, TC[14])

    # 2. Horizontal entablature (`y=22..24` == `y_walk 6..8` — 0px step!) + spandrel backing (`y=25..30`)
    for x in range(w):
        put(px, w, h, x, 22, GY[25] if x % 8 != 5 else GY[24])
        put(px, w, h, x, 23, PL[10] if (x % 4) in (0, 1, 2) else GY[14])
        put(px, w, h, x, 24, GY[12])
    for y in range(25, 32):
        for x in range(w):
            put(px, w, h, x, y, ashlar_wall_pixel(x, y, shade=0, seed=67))

    # Royal Academy Blue-Gold Heraldic Shield crowning the pediment tympanum (`cx=15, cy=16`)
    _draw_heraldic_shield(px, w, h, 15, 16)

    # 3. Vaulted gate archway (`acx=15.5`, springline `y=31 == y_walk 15`) + matching half-piers (`x=0..2`, `x=29..31`)
    _carve_vaulted_cloister_arch(px, w, h, acx=15.5, y_top_wall=25, y_spring=31)
    _paint_cloister_half_pier_left_edge(px, w, h, y_spring=31)
    _paint_cloister_half_pier_right_edge(px, w, h, y_spring=31)

    # Delicate gilded wrought-iron arch transom scroll (`y=28..30`) & folded open side gates (`x=4..6`, `x=25..27`)
    for y in range(27, 31):
        for x in range(5, 27):
            if px[x, y][3] == 0:
                dist = math.hypot(x - 15.5, (31 - y) * 1.6)
                if abs(dist - 6.8) < 0.75 or (y == 30 and x % 3 == 0):
                    px[x, y] = GD[0] if (y <= 29 and x in (14, 15, 16, 17)) else GY[7]
    for y in range(32, 48):
        for gx0, gx1 in [(4, 6), (25, 27)]:
            for x in range(gx0, gx1 + 1):
                if y == 47:
                    px[x, y] = GY[2]
                elif y == 46:
                    px[x, y] = GY[5]
                elif x in (gx0, gx1) or y in (33, 39, 45):
                    px[x, y] = GD[1] if (y == 32 and x in (4, 27)) else (GD[0] if y == 33 else GY[7])
    return im


def build_sl_portal_stair_4w() -> Image.Image:
    """`4x1` (`64x16`, `terrace_stair`, `grounded=True`) Royal Courtyard 4-Step Limestone Grand Stair + Cheek Piers!

    Grounds `sl_portal_royal_triple_arch` (`x=6..11, y=5..7`) onto the Academy Cloister Courtyard (`x=7..10, y=8`):
      - Sculpted limestone `소매돌` (`cheek piers` at `x=3..11` & `x=52..60`) sit directly beneath the portal's
        inner pair of cylindrical columns (`col_xs = 21, 69 -> ox=16 + 5, 53`)!
      - 4 broad sunlit white-limestone & cream-marble steps (`x=12..51`) with royal-indigo/bronze center runner
        descend onto the courtyard stone walkway (`P8 botLum <= 55`).
    """
    im = new_canvas(4, 1)  # 64x16
    w, h = im.size
    px = im.load()

    for y in range(h):
        s_idx = y // 4  # 4 broad steps (`4px` each)
        ry = y % 4
        # Slight outward step flare from `x=3..60` at top to `x=1..62` at bottom
        flare = y // 6
        xl_c = 3 - flare
        xr_c = 60 + flare
        for x in range(xl_c, xr_c + 1):
            # Flanking carved limestone `소매돌` cheek piers (`x <= 11` left, `x >= 52` right)
            if x <= 11 or x >= 52:
                is_l = x <= 11
                if y in (0, 1):
                    # Moulded stone cheek cap directly under inner portal column base
                    c = GY[15] if x in (xl_c, xr_c) else ((GY[25] if x <= 7 else PL[12]) if y == 0 else PL[10])
                elif y <= 10:
                    if x == xl_c:
                        c = GY[24] if is_l else GY[18]
                    elif x == xr_c:
                        c = GY[11]
                    elif x in (11, 52):
                        c = GY[15] if is_l else GY[24]
                    elif y == 6:
                        c = PL[5] if is_l else GY[15]  # ashlar cheek joint
                    else:
                        c = (PL[12] if x <= 6 else PL[10]) if is_l else (PL[10] if x <= 56 else GY[19])
                elif y == 11:
                    c = GY[18] if is_l else GY[15]
                elif y == 12:
                    c = GY[12] if is_l else GY[9]
                elif y == 13:
                    c = GY[8] if is_l else GY[6]
                elif y == 14:
                    c = GY[5] if is_l else GY[4]
                else:
                    c = GY[2]
                put(px, w, h, x, y, c)
                continue

            # Central `40px` (`x=12..51`) 4-Step White-Limestone Courtyard Steps
            if y == 15:
                c = GY[2]
            elif y == 14:
                c = GY[7] if x % 4 != 0 else GY[5]
            elif ry == 0:
                c = GY[20] if x in (12, 51) else GY[25]
            elif ry == 1:
                c = PL[12] if x < 34 else GY[24]
            elif ry == 2:
                c = PL[10] if (x + s_idx) % 6 != 0 else GY[22]
            else:
                c = GY[14] if x >= 32 else PL[4]
            put(px, w, h, x, y, c)

    # Carved golden-bronze newel finials on lower cheek piers (`x=5..6` & `x=57..58`, `y=8..9`)
    for nx in (5, 57):
        put(px, w, h, nx, 8, GD[1])
        put(px, w, h, nx + 1, 8, TC[21])
        put(px, w, h, nx, 9, TC[18])
        put(px, w, h, nx + 1, 9, TC[12])
    return im


def _draw_terrace_retaining_section(px: Any, w: int, h: int, x0: int, x1: int) -> None:
    """3D Vase-Baluster White-Limestone Balustrade (`y=0..10`) + Calm Ashlar Retaining Wall + Dark Plinth (`y=28..31`)."""
    hline(px, w, h, x0, x1, 0, GY[25])
    hline(px, w, h, x0, x1, 1, PL[12])
    hline(px, w, h, x0, x1, 2, GY[16])
    # 3D turned stone vase balusters (`parts_mansard_manor.py` grammar) against deep shadow `GY[6]`/`GY[4]`
    for y in range(3, 9):
        for x in range(x0, x1 + 1):
            m = x % 4
            if m == 1:
                c = GY[25] if y in (5, 6) else PL[12]
            elif m == 2:
                c = PL[10] if y in (5, 6) else GY[19]
            elif m == 0 and y in (5, 6):
                c = GY[20]  # 3D vase belly swell!
            else:
                c = GY[6] if y < 6 else GY[4]
            put(px, w, h, x, y, c)
    hline(px, w, h, x0, x1, 9, GY[25])
    hline(px, w, h, x0, x1, 10, PL[10])
    hline(px, w, h, x0, x1, 11, PL[4])
    for y in range(12, 28):
        for x in range(x0, x1 + 1):
            put(px, w, h, x, y, ashlar_wall_pixel(x, y, shade=0, seed=113))
    _paint_dark_ground_plinth(px, w, h, x0, x1)


def build_sl_terrace_balustrade_2w() -> Image.Image:
    """`2x2` (`32x32`, `wall_fence`) Balustraded White-Limestone Retaining Terrace Wall matching `sl_terrace_imperial_stair`."""
    im = new_canvas(2, 2)  # 32x32
    w, h = im.size
    px = im.load()
    _draw_terrace_retaining_section(px, w, h, 0, w - 1)
    # Carved stone pedestal pier at x=0..3 for classical architectural rhythm
    for y in range(0, 11):
        put(px, w, h, 0, y, GY[25])
        put(px, w, h, 1, y, PL[12])
        put(px, w, h, 2, y, PL[10])
        put(px, w, h, 3, y, GY[16])
    return im


def build_sl_terrace_imperial_stair() -> Image.Image:
    """`6x2` (`96x32`, `terrace_stair`) Balustraded White-Limestone Retaining Wall + Wide 4-Tile Central Grand Steps."""
    im = new_canvas(6, 2)  # 96x32
    w, h = im.size
    px = im.load()

    # 1. Flanking retaining balustrade walls: x=0..15 and x=80..95
    _draw_terrace_retaining_section(px, w, h, 0, 15)
    _draw_terrace_retaining_section(px, w, h, 80, 95)

    # 2. Wide 4-Tile (`64px`, `x=16..79`) Imperial Marble Steps + Royal Indigo-Bronze Runner Carpet
    for y in range(h):
        step_idx = y // 4  # 8 broad steps (4px each)
        sy = y % 4
        for x in range(16, 80):
            if x <= 20:
                if x == 16:
                    c = GY[25]
                elif x == 20:
                    c = GY[15]
                else:
                    c = PL[12] if sy == 0 else PL[10]
            elif x >= 75:
                if x == 75:
                    c = GY[25]
                elif x == 79:
                    c = GY[11]
                else:
                    c = GY[22] if sy == 0 else GY[19]
            elif 42 <= x <= 53:
                # Ceremonial royal indigo-and-bronze stair carpet runner (restrained gold trim!)
                if x in (42, 53):
                    c = GD[0] if sy == 0 else TC[20]
                elif x in (43, 52):
                    c = TC[18] if sy < 3 else TC[11]
                else:
                    if sy == 0:
                        c = BL[6]
                    elif sy in (1, 2):
                        c = BL[5] if x < 48 else BL[4]
                    else:
                        c = BL[4]
            else:
                if sy == 0:
                    c = GY[25]
                elif sy == 1:
                    c = PL[12] if x < 48 else GY[24]
                elif sy == 2:
                    c = PL[10] if (x + step_idx) % 5 != 0 else GY[22]
                else:
                    c = GY[15] if x >= 48 else PL[4]
            put(px, w, h, x, y, c)

    # Ornate carved stone newel pedestals + bronze-gold finial orbs + dark bottom step shadow
    for nx in (16, 75):
        rect(px, w, h, nx, 0, nx + 4, 5, GY[24])
        put(px, w, h, nx + 1, 0, GD[1])
        put(px, w, h, nx + 2, 0, TC[21])
        put(px, w, h, nx + 2, 1, TC[18])
        rect(px, w, h, nx, 25, nx + 4, 29, GY[22])
        _paint_dark_ground_plinth(px, w, h, nx, nx + 4)
        put(px, w, h, nx + 1, 23, GD[1])
        put(px, w, h, nx + 2, 23, TC[21])
        rect(px, w, h, nx + 1, 24, nx + 3, 24, TC[18])
    hline(px, w, h, 21, 74, 30, GY[8])
    hline(px, w, h, 0, w - 1, 31, GY[2])

    return im


def _render_3d_open_battlement_unit(
    px: Any,
    w: int,
    h: int,
    *,
    cx: float,
    cy: float,
    x_min: int,
    x_max: int,
    y_min: int,
    y_max: int,
    alpha_tilt: float = 0.72,
    r_out: float = 30.2,
    r_in: float = 21.0,
    r_shaft: float = 24.5,
    z_merlon: float = 5.2,
    z_floor: float = -3.6,
    n_merlons: int = 12,
    curved_bottom: bool = False,
    seed: int = 171,
) -> None:
    """Analytic 3D-to-3/4 Oblique Ray-Marcher for Reference-1 Open Cylindrical Stone Battlement!

    Projects 3D coordinates `(X, Y, Z)` via `u = cx + X`, `v = cy + alpha_tilt * Y - Z`:
      - `n_merlons` radial keystone-wedge merlons around 360 deg (`r_in..r_out`, `Z=0..z_merlon`)
      - Recessed horizontal-course stone brick deck at `Z = z_floor` (`r < r_in`) with true 3D NW rim cast shadow
      - Continuous parapet collar (`Z = z_floor..0`), overhang shadow, stepped corbel brackets (`Z = z_floor-4.2..z_floor`),
        and narrower cylindrical ashlar tower shaft (`r <= r_shaft`) with deep `alpha_tilt` elliptical courses!
    """
    period = (2.0 * math.pi) / float(n_merlons)
    half_p = period * 0.5
    corb_period = (2.0 * math.pi) / float(max(12, int(round(n_merlons * 1.5))))
    z_corb_top = z_floor - 1.2
    z_corb_bot = z_floor - 4.2
    brick_h = 3.8 if r_out >= 20.0 else 2.8
    brick_w = 8.4 if r_out >= 20.0 else 5.4

    def in_merlon_wedge(theta: float) -> tuple[bool, float]:
        ang_u = ((theta + half_p) % period) / period
        return (0.115 <= ang_u <= 0.885), ang_u

    for y in range(max(0, y_min), min(h, y_max + 1)):
        for x in range(max(0, x_min), min(w, x_max + 1)):
            dx = x - cx
            if abs(dx) > r_out + 0.5:
                continue

            # March Z from top of merlons downward (`0.35px` step) for crisp discrete architectural planes
            z = z_merlon + 0.2
            hit_col = None
            while z >= -72.0:
                Y = (y - cy + z) / alpha_tilt
                r = math.hypot(dx, Y)
                if z >= 0.0:
                    # Merlon crown zone (`0 <= z <= z_merlon`)
                    if r_in <= r <= r_out and z <= z_merlon:
                        theta = math.atan2(Y, dx)
                        ok_m, ang_u = in_merlon_wedge(theta)
                        if ok_m:
                            u_lr = (dx / r_out + 1.0) * 0.5
                            # Classify which 3D face of the keystone wedge was struck first!
                            if z >= z_merlon - 0.42:
                                # Flat top face of radial stone merlon (`밝은 사다리꼴 성가퀴 윗면`)!
                                edge_rim = (
                                    (r >= r_out - 1.1)
                                    or (r <= r_in + 1.0)
                                    or (ang_u <= 0.17)
                                    or (ang_u >= 0.83)
                                )
                                hv = _h2(int(dx + 40), int(Y + 40), seed)
                                if edge_rim:
                                    hit_col = GY[25] if (Y < r_out * 0.45 and dx < r_out * 0.55) else GY[22]
                                else:
                                    hit_col = (PL[12] if hv % 3 == 0 else PL[10]) if u_lr < 0.62 else (GY[22] if hv % 2 == 0 else GY[19])
                            elif Y < 0.0 and r <= r_in + 0.85:
                                # Inner south-facing vertical wall of rear merlons (`북쪽 성가퀴 어두운 남향 안벽`)!
                                hit_col = GY[7] if dx < -r_in * 0.15 else (GY[11] if dx < r_in * 0.45 else GY[15])
                            elif ang_u < 0.165 or ang_u > 0.835:
                                # Radial embrasure side wall thickness!
                                hit_col = GY[9] if ang_u < 0.5 else GY[15]
                            else:
                                # Outer cylindrical face of front/side merlons!
                                hit_col = (
                                    GY[25] if u_lr < 0.24 else (PL[10] if u_lr < 0.58 else (GY[19] if u_lr < 0.82 else GY[11]))
                                )
                            break
                elif z >= z_floor:
                    # Continuous parapet ring (`z_floor <= z < 0`) + embrasure floor at `z == 0`
                    if r_in <= r <= r_out:
                        u_lr = (dx / r_out + 1.0) * 0.5
                        if z >= -0.42:
                            # Embrasure crenel sill floor!
                            hit_col = GY[18] if u_lr < 0.55 else GY[12]
                        elif Y < 0.0 and r <= r_in + 0.85:
                            hit_col = GY[6] if dx < 0 else GY[11]
                        else:
                            # Continuous outer parapet masonry band under merlons
                            theta = math.atan2(Y, dx)
                            vj = abs(((theta + math.pi) / period * 2.0) % 1.0 - 0.5) < 0.08
                            if z <= z_floor + 0.55 or vj:
                                hit_col = GY[11] if u_lr < 0.6 else GY[7]
                            else:
                                hit_col = GY[24] if u_lr < 0.26 else (PL[10] if u_lr < 0.60 else (GY[18] if u_lr < 0.84 else GY[11]))
                        break
                    elif r < r_in and abs(z - z_floor) <= 0.42:
                        # Deeply recessed flat horizontal-course stone brick deck (`가로 줄눈 벽돌 옥상 바닥`)!
                        by_f = (Y + r_in + 4.0) / brick_h
                        by_i = int(math.floor(by_f))
                        by_rem = by_f - by_i
                        bx_f = (dx + r_in + 8.0 + (brick_w * 0.5 if (by_i % 2) else 0.0)) / brick_w
                        bx_i = int(math.floor(bx_f))
                        bx_rem = bx_f - bx_i
                        is_mortar = (by_rem < 0.22) or (bx_rem < 0.14)

                        # True 3D directional cast rim shadow from upper-left (`NW`, light `(-0.62, -0.58, +0.53)`)!
                        in_rim_shadow = False
                        for st in (3.0, 6.0, 9.5, 13.0):
                            sx = dx - 0.62 * st
                            sy = Y - 0.58 * st
                            sz = z_floor + 0.55 * st
                            sr = math.hypot(sx, sy)
                            if sr >= r_in:
                                if sz <= 0.0:
                                    in_rim_shadow = True
                                    break
                                elif sz <= z_merlon:
                                    ok_s, _ = in_merlon_wedge(math.atan2(sy, sx))
                                    if ok_s:
                                        in_rim_shadow = True
                                        break

                        hv = _h2(bx_i, by_i, seed + 13)
                        if in_rim_shadow:
                            hit_col = GY[6] if is_mortar else (GY[9] if hv % 2 == 0 else GY[11])
                        else:
                            if is_mortar:
                                hit_col = GY[12] if dx < r_in * 0.35 else GY[9]
                            elif by_rem < 0.46:
                                hit_col = GY[24] if hv % 3 == 0 else PL[10]
                            else:
                                hit_col = GY[20] if hv % 2 == 0 else GY[18]
                        break
                elif z >= z_corb_bot:
                    # Overhang shadow collar + stepped radial corbel machicolation brackets (`gatehouse.png` deep pockets!)
                    if Y >= -r_shaft * 0.25:
                        theta = math.atan2(Y, dx)
                        is_corb = (((theta + math.pi) % corb_period) / corb_period) < 0.56
                        r_lim = (r_shaft + 3.4) if z >= z_corb_top else ((r_shaft + 2.6) if is_corb else (r_shaft + 0.5))
                        if r <= r_lim and abs(dx) <= r_lim:
                            u_lr = (dx / max(1.0, r_lim) + 1.0) * 0.5
                            if z >= z_corb_top:
                                hit_col = GY[5] if u_lr > 0.45 else GY[9]
                            elif is_corb:
                                if z >= z_corb_top - 1.1:
                                    hit_col = GY[24] if u_lr < 0.48 else GY[18]
                                else:
                                    hit_col = PL[10] if u_lr < 0.42 else (GY[15] if u_lr < 0.78 else GY[8])
                            else:
                                # Deep recessed machicolation shadow pocket (`gatehouse.png`!)
                                hit_col = GY[2] if u_lr > 0.42 else GY[5]
                            break
                else:
                    # Narrower Cylindrical Ashlar Tower Shaft (`abs(dx) <= r_shaft`, front surface `Y = +sqrt(r_shaft^2 - dx^2)`)!
                    if abs(dx) <= r_shaft:
                        Yf = math.sqrt(max(0.0, r_shaft * r_shaft - dx * dx))
                        z_cyl = cy + alpha_tilt * Yf - y
                        if z_cyl <= z_corb_bot + 0.35:
                            if curved_bottom:
                                # Curved `◡` plinth bottom following exact `alpha_tilt * Yf`!
                                y_bot_lim = (y_max - alpha_tilt * r_shaft * 0.55) + alpha_tilt * Yf * 0.55
                                if y > y_bot_lim:
                                    break
                            u_lr = (dx / r_shaft + 1.0) * 0.5
                            # Cast 2.8px deep overhang shadow directly below corbel ring (`gatehouse.png`)!
                            y_bot_i = int(round((y_max - alpha_tilt * r_shaft * 0.55) + alpha_tilt * Yf * 0.55))
                            if z_cyl >= z_corb_bot - 1.4:
                                hit_col = GY[6] if u_lr < 0.55 else GY[4]
                            elif z_cyl >= z_corb_bot - 2.6:
                                hit_col = GY[11] if u_lr < 0.55 else GY[7]
                            elif curved_bottom and y >= y_bot_i - 3:
                                # Dark dressed-granite circular ground plinth & 1px dark contact shadow (`r6-05`!)
                                d_bot = y_bot_i - y
                                if d_bot == 3:
                                    hit_col = GY[15] if u_lr < 0.5 else GY[9]
                                elif d_bot == 2:
                                    hit_col = GY[8] if u_lr < 0.55 else GY[5]
                                elif d_bot == 1:
                                    hit_col = GY[5] if u_lr < 0.55 else GY[3]
                                else:
                                    hit_col = GY[1]
                            else:
                                depth_down = -(z_cyl - z_corb_bot)
                                row_i = int(depth_down // 4.8)
                                cy_mod = depth_down % 4.8
                                phi = math.acos(max(-0.99, min(0.99, -dx / r_shaft)))
                                ang_f = (phi / math.pi) * (10.0 if r_shaft >= 18.0 else 6.0)
                                vjoint = abs((ang_f + (0.5 if row_i % 2 else 0.0)) % 1.0 - 0.5) < 0.075
                                hv = _h2(int(ang_f), row_i, seed + 31)
                                if abs(dx) >= r_shaft - 0.9:
                                    hit_col = GY[24] if dx < 0 else GY[9]
                                elif cy_mod < 0.80 or vjoint:
                                    hit_col = PL[5] if u_lr < 0.45 else (GY[15] if u_lr < 0.78 else GY[9])
                                elif u_lr < 0.24:
                                    hit_col = GY[24] if (cy_mod < 1.8 and hv % 3 == 0) else PL[10]
                                elif u_lr < 0.58:
                                    hit_col = PL[10] if hv % 3 != 0 else GY[22]
                                elif u_lr < 0.80:
                                    hit_col = GY[19] if hv % 2 == 0 else PL[6]
                                else:
                                    hit_col = GY[15] if u_lr < 0.91 else GY[9]
                        break
                z -= 0.35

            if hit_col is not None:
                put(px, w, h, x, y, hit_col)


def build_sl_crown_royal_dome() -> Image.Image:
    """`4x3` (`64x48`, `crown`, `radial_34`) True 3/4 Elliptical Ribbed Indigo-Slate Cupola Dome & Cylindrical Lantern.

    Upgraded to true 3/4 foreshortening (`B = 11.5px` on `R = 25.5px`, `ry/rx = 0.45`)!
    """
    im = new_canvas(4, 3)  # 64x48
    w, h = im.size
    px = im.load()
    cx = 31.5

    # 1. Cylindrical Stone Clerestory Lantern Drum + Deep `◡` Roof Saddle (`x=5..58`)
    R_lan = 24.5
    B_lan = 11.0
    for x in range(5, 59):
        nx = max(-1.0, min(1.0, (x - cx) / R_lan))
        sag = B_lan * math.sqrt(max(0.0, 1.0 - nx * nx))  # 0 at rims -> +11.0px at front center!
        u = (x - 5) / 53.0
        y_top = int(round(22.5 + sag))
        y_bot = min(47, int(round(35.5 + sag)))
        for y in range(y_top, y_bot + 1):
            dy = y - y_top
            if dy == 0:
                c = GY[25] if u < 0.65 else GY[22]
            elif dy == 1:
                c = PL[12] if u < 0.55 else GY[19]
            elif dy == 2:
                c = GY[11] if u < 0.65 else GY[7]
            elif y >= y_bot - 2:
                if y == y_bot - 2:
                    c = GY[25] if u < 0.55 else GY[20]
                elif y == y_bot - 1:
                    c = GD[0] if u < 0.4 else TC[21]
                else:
                    c = TC[15] if u < 0.5 else TC[10]
            else:
                if u < 0.24:
                    c = GY[25] if dy % 4 != 0 else PL[12]
                elif u < 0.68:
                    c = PL[10] if ((x + dy) % 3 != 0) else GY[22]
                else:
                    c = GY[18] if u < 0.86 else GY[12]
            put(px, w, h, x, y, c)

    # 4 foreshortened arched lantern clerestory windows following the `+11px` `◡` drum curve!
    for wx_c, whw in [(14.5, 2.0), (25.0, 2.6), (38.0, 2.6), (48.5, 2.0)]:
        for x in range(int(wx_c - whw - 1), int(wx_c + whw + 2)):
            adx = abs(x - wx_c)
            if adx > whw + 0.6:
                continue
            sag_w = B_lan * math.sqrt(max(0.0, 1.0 - ((x - cx) / R_lan) ** 2))
            wy0 = int(round(26.0 + sag_w))
            wy1 = int(round(32.0 + sag_w))
            for y in range(wy0, min(46, wy1 + 1)):
                if y == wy0 and adx > whw - 0.8:
                    continue
                if adx >= whw - 0.3:
                    c = GY[25] if x < wx_c else GY[12]
                elif y == wy0 + 1 and abs(x - wx_c) < 0.9:
                    c = GD[1]
                else:
                    c = BL[6] if y < wy0 + 3 else (BL[4] if x < wx_c else BL[1])
                put(px, w, h, x, y, c)

    # 2. Overhanging 3/4 Oblique Ribbed Indigo-Slate Cupola Hemisphere (`R_dome=26.5 > R_lan=24.5`, `B=11.5px`)
    R_dome = 26.5
    B_dome = 11.5
    for y in range(7, 36):
        for x in range(4, 60):
            dx = x - cx
            nx = dx / R_dome
            if abs(nx) > 1.0:
                continue
            y_eave = 22.5 + B_dome * math.sqrt(max(0.0, 1.0 - nx * nx))
            y_cap = 22.5 - 15.0 * math.sqrt(max(0.0, 1.0 - nx * nx))
            if not (y_cap <= y <= y_eave):
                continue
            t_lat = (y - y_cap) / max(1.0, y_eave - y_cap)
            u = (nx + 1.0) * 0.5
            lon = math.asin(max(-1.0, min(1.0, nx)))
            is_rib = any(abs(lon - rl) < (0.068 if t_lat > 0.25 else 0.11) for rl in (-1.15, -0.55, 0.0, 0.55, 1.15))
            if y >= y_eave - 1.1:
                c = TC[21] if u < 0.42 else (TC[18] if u < 0.72 else TC[12])
            elif abs(nx) > 0.94:
                c = TC[21] if u < 0.45 else BL[1]
            elif is_rib:
                c = TC[21] if u < 0.38 else (TC[18] if u < 0.68 else TC[12])
            else:
                ring_y = int(round(t_lat * 18.0))
                tone = 1 if u < 0.38 else (0 if u < 0.70 else -1)
                c = slate_scale_pixel(x, ring_y, tone=tone, seed=127)
            put(px, w, h, x, y, c)

    # 3. Golden Spire Finial & Orb (`y=0..8`)
    vline(px, w, h, 31, 0, 8, GD[1])
    vline(px, w, h, 32, 1, 8, TC[21])
    hline(px, w, h, 29, 34, 2, GD[1])
    hline(px, w, h, 30, 33, 3, GD[0])
    for y in range(5, 9):
        for x in range(29, 35):
            if math.hypot(x - cx, y - 6.5) <= 2.2:
                put(px, w, h, x, y, GD[1] if x <= 31 else (GD[0] if x == 32 else TC[20]))
    hline(px, w, h, 28, 35, 8, GD[0])
    hline(px, w, h, 29, 34, 9, GD[1])
    return im


def _draw_cylinder_drum_segment(
    px: Any,
    w: int,
    h: int,
    *,
    y_start: int,
    y_end: int,
    cx: float = 31.5,
    R: float = 24.5,
    B_sag: float = 13.5,
    curved_bottom: bool = False,
    top_cornice: bool = False,
    battered_flare: float = 0.0,
    seed: int = 149,
) -> None:
    """Shared True-3/4 Cylindrical Ashlar Drum Renderer (`R=24.5` narrower shaft + deep `B_sag=13.5px` 3/4 ellipse!)."""
    for y in range(max(0, y_start), min(h, y_end + 1)):
        t_v = (y - y_start) / max(1.0, float(y_end - y_start))
        R_row = R + battered_flare * max(0.0, t_v - 0.35) / 0.65
        for x in range(w):
            dx = x - cx
            if abs(dx) > R_row:
                continue
            nx = max(-1.0, min(1.0, dx / R_row))
            sag = B_sag * math.sqrt(max(0.0, 1.0 - nx * nx))
            u = (nx + 1.0) * 0.5  # 0.0 sunlit left -> 1.0 shaded right

            if curved_bottom:
                y_bot_lim = int(round((y_end - B_sag) + sag))
                if y > y_bot_lim:
                    continue
            else:
                y_bot_lim = y_end

            yl = y - sag
            ring_d = yl - y_start
            if top_cornice and (0.0 <= ring_d < 3.6):
                dyc = int(ring_d)
                corb = (int(round(math.acos(max(-0.99, min(0.99, -nx))) * 14.0)) % 3) != 2
                if dyc == 0:
                    c = GY[25] if u < 0.6 else GY[20]
                elif dyc == 1:
                    c = (PL[12] if u < 0.5 else GY[18]) if corb else GY[6]
                else:
                    c = GY[9] if u < 0.62 else GY[5]
            elif curved_bottom and y >= y_bot_lim - 4:
                # Canonical `r6-05` dark-granite flared ground plinth & contact shadow (`botLum <= 48`!)
                d_bot = y_bot_lim - y
                if d_bot == 4:
                    c = GY[18] if u < 0.45 else (GY[14] if u < 0.78 else GY[9])
                elif d_bot == 3:
                    c = GY[11] if u < 0.50 else (GY[8] if u < 0.80 else GY[5])
                elif d_bot == 2:
                    c = GY[7] if u < 0.52 else GY[4]
                elif d_bot == 1:
                    c = GY[4] if u < 0.52 else GY[2]
                else:
                    c = GY[1]
            else:
                cy_mod = int(round(yl)) % 5
                row_i = int(round(yl)) // 5
                ang_pos = (math.acos(max(-0.99, min(0.99, -nx))) / math.pi) * 10.0
                ang_idx = int(round(ang_pos))
                vjoint = abs(ang_pos - round(ang_pos) - (0.5 if row_i % 2 else 0.0)) < 0.070
                hv = _h2(ang_idx, row_i, seed)
                if abs(nx) > 0.94:
                    c = GY[24] if nx < 0 else GY[9]
                elif cy_mod == 4 or vjoint:
                    c = PL[5] if u < 0.45 else (GY[15] if u < 0.78 else GY[9])
                elif u < 0.24:
                    c = GY[24] if (cy_mod == 0 and hv % 3 == 0) else PL[10]
                elif u < 0.58:
                    c = PL[10] if hv % 3 != 0 else GY[22]
                elif u < 0.80:
                    c = GY[19] if hv % 2 == 0 else PL[6]
                else:
                    c = GY[15] if u < 0.91 else GY[9]
            put(px, w, h, x, y, c)


def build_sl_wall_cylinder_4w(win_kind: str) -> Image.Image:
    """`4x2` (`64x32`) True-3/4 Narrower Cylindrical Shaft (`R=24.5`, `x=7..56`) with True Curved Cylinder Windows!

    No flat rectangular window/flowerbox stamps — every lintel, muntin, shutter, and sill curves along `sag(x)`!
    """
    im = new_canvas(4, 2)  # 64x32
    w, h = im.size
    px = im.load()
    cx, R, B_sag = 31.5, 24.5, 11.5
    _draw_cylinder_drum_segment(px, w, h, y_start=0, y_end=31, cx=cx, R=R, B_sag=B_sag, top_cornice=True, seed=157)

    if win_kind == "lancet":
        # Twin foreshortened curved Gothic stained-glass lancets following cylinder meridian (`wcxs = 25.5, 37.5`)
        for wcx in (25.5, 37.5):
            for x in range(int(wcx - 4), int(wcx + 5)):
                adx = abs(x - wcx)
                if adx > 4.0:
                    continue
                sag_x = B_sag * math.sqrt(max(0.0, 1.0 - ((x - cx) / R) ** 2))
                wy_top = 5.5 + sag_x
                wy_bot = 16.5 + sag_x
                for y in range(max(3, int(wy_top - 3)), min(h - 1, int(wy_bot + 2))):
                    if y < wy_top:
                        d_a = math.hypot((x - wcx) * 1.15, wy_top - y)
                        if d_a <= 2.8:
                            put(px, w, h, x, y, GD[1] if d_a <= 1.2 else BL[6])
                        elif d_a <= 4.0:
                            put(px, w, h, x, y, GY[25] if x < wcx else GY[14])
                    elif y <= wy_bot:
                        if adx > 2.8:
                            put(px, w, h, x, y, GY[25] if x < wcx else GY[14])
                        elif int(round(y - sag_x)) in (9, 13):
                            put(px, w, h, x, y, GY[7])
                        else:
                            put(px, w, h, x, y, BL[7] if (x < wcx and y < wy_top + 4) else (BL[5] if x < cx else BL[2]))
                    else:
                        put(px, w, h, x, y, GY[24] if y <= wy_bot + 0.8 else GY[9])
    else:
        # True Cylinder-Curved Noble Shutter Window + Curved `◡` Planter Sill (`x=21..42`, curving with `sag_x`!)
        for x in range(20, 44):
            dx_w = x - cx
            sag_x = B_sag * math.sqrt(max(0.0, 1.0 - (dx_w / R) ** 2))
            u_c = (dx_w / R + 1.0) * 0.5
            y_hood = int(round(4.5 + sag_x))
            y_sill = int(round(16.5 + sag_x))
            # Curved stone hood lintel
            put(px, w, h, x, max(0, y_hood - 1), GY[25] if u_c < 0.55 else GY[18])
            put(px, w, h, x, max(0, y_hood), PL[10] if u_c < 0.55 else GY[12])
            for y in range(max(1, y_hood + 1), min(h - 3, y_sill)):
                yl_w = y - int(round(sag_x))
                if abs(dx_w) >= 8.0:
                    # Foreshortened curved oak louvered shutters (`x=20..23` & `40..43`)!
                    is_l_sh = dx_w < 0
                    c = (TC[16] if is_l_sh else TC[11]) if (yl_w % 2 == 0) else (TC[9] if is_l_sh else TC[5])
                    if yl_w in (8, 14):
                        c = GD[0] if is_l_sh else TC[18]
                    put(px, w, h, x, y, c)
                elif abs(dx_w) >= 6.5:
                    put(px, w, h, x, y, GY[25] if dx_w < 0 else GY[15])
                else:
                    # Curved glass panes + curved muntin crossbars!
                    if abs(dx_w) < 0.9 or yl_w == 11:
                        c = GY[24] if dx_w <= 0 else GY[16]
                    elif dx_w < -2.5 and yl_w in (7, 8):
                        c = BL[7]
                    else:
                        c = BL[4] if dx_w < 0 else BL[1]
                    put(px, w, h, x, y, c)
            # Curved `◡` stone sill + curved flowerbox following cylinder surface!
            if abs(dx_w) <= 9.5 and y_sill + 2 < h:
                put(px, w, h, x, y_sill, RD[2] if int(x) % 5 == 0 else (GD[0] if int(x) % 5 == 2 else GR[3]))
                put(px, w, h, x, y_sill + 1, TC[16] if dx_w < 0 else TC[10])
                put(px, w, h, x, y_sill + 2, GY[9] if dx_w < 0 else GY[6])
    return im


def build_sl_base_cylinder_4w() -> Image.Image:
    """`4x2` (`64x32`, `radial_34`, `grounded`) Canonical `r6-05` Flared Dark-Stone Cylindrical Plinth (`B_sag=7.5px`)!

    Hugs the ground across `x=5..58` (`54px` wide flared base) with a 5px dark granite plinth & shadow (`botLum <= 48`),
    eliminating excessive side-lifting and white floating edges!
    """
    im = new_canvas(4, 2)  # 64x32
    w, h = im.size
    px = im.load()
    cx, R, B_sag = 31.5, 24.5, 8.5
    _draw_cylinder_drum_segment(
        px,
        w,
        h,
        y_start=0,
        y_end=31,
        cx=cx,
        R=R,
        B_sag=B_sag,
        curved_bottom=True,
        top_cornice=True,
        battered_flare=2.2,
        seed=163,
    )
    vline(px, w, h, 31, 10, 19, GY[0])
    vline(px, w, h, 30, 10, 19, GY[24])
    hline(px, w, h, 29, 33, 14, GY[0])
    put(px, w, h, 32, 15, GY[11])
    return im


def build_sl_tower_open_battlement() -> Image.Image:
    """`4x4` (`64x64`, `tower_top`, `radial_34`) Reference-1 True 3/4 Open Cylindrical Stone Battlement Crown!

    Features:
      - `62px`-wide (`R_out=30.2`) radial keystone-wedge 12-merlon crown overhanging `50px` (`R_shaft=24.5`) shaft by `+12px`!
      - True `3:4` (`alpha=0.72`, `B=21.7px`) circular top opening exposing flat horizontal-brick recessed deck + NW rim shadow!
      - Stepped stone corbel machicolation brackets + twin defensive crosslet arrow loops on the lower drum!
    """
    im = new_canvas(4, 4)  # 64x64
    w, h = im.size
    px = im.load()
    _render_3d_open_battlement_unit(
        px,
        w,
        h,
        cx=31.5,
        cy=23.0,
        x_min=0,
        x_max=63,
        y_min=0,
        y_max=63,
        alpha_tilt=0.72,
        r_out=30.2,
        r_in=21.0,
        r_shaft=24.5,
        z_merlon=5.2,
        z_floor=-3.6,
        n_merlons=12,
        curved_bottom=False,
        seed=181,
    )
    # Twin foreshortened crosslet arrow-slit loops on the lower cylindrical guard drum!
    for ax, ay in [(21, 52), (42, 52)]:
        vline(px, w, h, ax, ay - 4, ay + 4, GY[0])
        vline(px, w, h, ax - 1, ay - 4, ay + 4, GY[24])
        hline(px, w, h, ax - 2, ax + 2, ay, GY[0])
        put(px, w, h, ax + 1, ay + 1, GY[11])
    return im


def build_sl_tower_conical_spire() -> Image.Image:
    """`4x4` (`64x64`, `tower_top`, `radial_34`) Overhanging True-3/4 Oblique Conical Spire & Cylindrical Belfry!

    Combines BOTH Reference 1 (`ry/rx = 0.61`, `B = 18.5px` deep 3/4 circular skirt) AND
    Reference 2 (`62px` wide roof overhanging `50px` wide stone shaft by `+6px/side` + deep cast eave shadow + corbels)!
    """
    im = new_canvas(4, 4)  # 64x64
    w, h = im.size
    px = im.load()
    cx = 31.5

    # 1. Narrower Cylindrical Ashlar Belfry Shaft (`R_drum=24.5 -> x=7..56`, `B_drum=13.5px`)
    R_drum = 24.5
    B_drum = 13.5
    _draw_cylinder_drum_segment(px, w, h, y_start=24, y_end=63, cx=cx, R=R_drum, B_sag=B_drum, top_cornice=False, seed=149)

    # Projecting radial stone corbel collar + deep overhang shadow right under the overhanging cone skirt!
    for x in range(5, 59):
        dx = x - cx
        if abs(dx) > R_drum + 2.2:
            continue
        nx_d = max(-1.0, min(1.0, dx / (R_drum + 2.0)))
        # Match cone eave (`cy=30.5, B=14.5` on `R=30.0`) evaluated across the inner shaft!
        nx_c = max(-1.0, min(1.0, dx / 30.0))
        ye = int(round(30.5 + 14.5 * math.sqrt(max(0.0, 1.0 - nx_c * nx_c))))
        u = (nx_d + 1.0) * 0.5
        corb = (int(round(math.acos(max(-0.99, min(0.99, -nx_d))) * 14.0)) % 3) != 2
        put(px, w, h, x, min(63, ye + 1), GY[4] if u > 0.4 else GY[7])
        if abs(dx) <= R_drum + 1.4:
            put(px, w, h, x, min(63, ye + 2), (GY[22] if u < 0.45 else GY[16]) if corb else GY[6])
            put(px, w, h, x, min(63, ye + 3), (PL[10] if u < 0.48 else GY[14]) if corb else GY[7])
        if abs(dx) <= R_drum:
            put(px, w, h, x, min(63, ye + 4), GY[9] if u > 0.5 else GY[11])

    # Twin foreshortened arched belfry openings warped along the `+13.5px` cylinder curve (`bcx = 21.0` & `42.0`)
    for bcx in (21.0, 42.0):
        for x in range(int(bcx - 4), int(bcx + 5)):
            adx = abs(x - bcx)
            if adx > 4.2 or abs(x - cx) > R_drum - 2.0:
                continue
            sag_b = B_drum * math.sqrt(max(0.0, 1.0 - ((x - cx) / R_drum) ** 2))
            by_arch = 41.0 + sag_b
            by_sill = 49.0 + sag_b
            for y in range(int(by_arch - 4), min(63, int(by_sill + 2))):
                if y < by_arch:
                    dist = math.hypot((x - bcx) * 1.15, by_arch - y)
                    if dist <= 3.2:
                        px[x, y] = GY[0]
                    elif dist <= 4.3:
                        px[x, y] = GY[25] if x < bcx else GY[16]
                elif y <= by_sill:
                    if adx <= 3.2:
                        ry_bell = y - by_arch
                        bell_w = 1.2 if ry_bell < 2.5 else (2.1 if ry_bell < 5.0 else 2.8)
                        if ry_bell <= 6.2 and adx <= bell_w:
                            px[x, y] = GD[1] if x < bcx else (GD[0] if adx < 1.0 else TC[18])
                        elif 6.2 < ry_bell <= 7.2 and adx < 1.0:
                            px[x, y] = GD[1]
                        else:
                            px[x, y] = GY[0] if (y % 2 == 0) else BL[1]
                    else:
                        px[x, y] = GY[25] if x < bcx else GY[15]
                else:
                    px[x, y] = GY[25] if y <= by_sill + 0.8 else GY[12]

    # 2. Pointed Overhanging True-3/4 Analytic Conical Spire (`y_a=3.5, cy=30.5 -> H=27.0, R=30.0, B=14.5`, `H/B = 1.86`!)
    #    Matches Reference 2's noble pointed pitch (`H/B ≈ 1.9`) while keeping `B/R = 0.48` deep 3/4 ellipse skirt
    #    and `+6px/side` roof overhang (`61px` roof over `50px` cylindrical stone shaft)!
    y_a = 3.5
    H = 27.0
    R = 30.0
    B = 14.5
    H2_B2 = H * H - B * B

    for y in range(3, 46):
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
            if y > y_max_eave + 0.35:
                continue

            nx_c = max(-1.0, min(1.0, dx / max(1.2, s * R)))
            u = (nx_c + 1.0) * 0.5

            ring_f = s * 9.5
            row_i = int(ring_f)
            cy_frac = ring_f - row_i
            ang_f = (math.acos(max(-0.99, min(0.99, -nx_c))) / math.pi) * max(3.0, round(s * 16.0))
            sx_frac = (ang_f + (0.5 if row_i % 2 else 0.0)) % 1.0
            hv = _h2(int(ang_f), row_i, 137)

            if y >= y_max_eave - 1.1 or s >= 0.96:
                # Crisp `gatehouse.png` slate eave drip molding (`BL[6]` sunlit left -> `BL[5]` mid -> `BL[1]` shadow right)
                c = BL[7] if u < 0.24 else (BL[5] if u < 0.62 else BL[1])
            elif disc < 2.8 and y < 25:
                c = BL[6] if dx < 0 else BL[1]
            else:
                is_seam = (cy_frac > 0.75) or (sx_frac > 0.80)
                if u < 0.34:
                    if is_seam:
                        c = BL[4] if cy_frac <= 0.82 else BL[1]
                    elif cy_frac < 0.34 and sx_frac < 0.42 and hv % 7 == 0:
                        c = BL[7]  # restrained `gatehouse.png` sunlit glint (zero white polka dots!)
                    else:
                        c = BL[6] if cy_frac < 0.58 else BL[5]
                elif u < 0.64:
                    if is_seam:
                        c = BL[1]
                    elif cy_frac < 0.32 and sx_frac < 0.38 and hv % 13 == 0:
                        c = BL[7]
                    else:
                        c = BL[6] if cy_frac < 0.32 else (BL[5] if cy_frac < 0.58 else BL[4])
                elif u < 0.86:
                    if is_seam:
                        c = BL[1]
                    elif cy_frac < 0.45:
                        c = BL[4] if hv % 2 == 0 else BL[3]
                    else:
                        c = BL[2]
                else:
                    c = BL[1] if (is_seam or cy_frac > 0.5) else BL[2]
            put(px, w, h, x, y, c)

    # 3. Golden Weathervane & Swallowtail Pennon (`y=0..5`)
    vline(px, w, h, 31, 0, 5, GD[1])
    vline(px, w, h, 32, 1, 5, TC[21])
    hline(px, w, h, 33, 38, 1, GD[1])
    hline(px, w, h, 33, 36, 2, GD[0])
    hline(px, w, h, 33, 37, 3, TC[21])
    put(px, w, h, 30, 4, GD[1])
    put(px, w, h, 33, 4, TC[18])
    return im


# ===========================================================================
# Stamp Expansion Helpers for 4 Multi-Topology Compounds
# ===========================================================================

def ridge_stamps(x0: int, y0: int, w: int, *, plain_xs: set[int] | None = None) -> list[dict[str, Any]]:
    st: list[dict[str, Any]] = [{"part": "sl_roof_hip_l", "x": x0, "y": y0}]
    plain = plain_xs or set()
    for i, x in enumerate(range(x0 + 2, x0 + w - 2)):
        use_b = (i % 2 == 1) and (x not in plain)
        st.append({"part": "sl_roof_hip_mB" if use_b else "sl_roof_hip_mA", "x": x, "y": y0})
    st.append({"part": "sl_roof_hip_r", "x": x0 + w - 2, "y": y0})
    return st


def wall_stamps(
    x0: int,
    y0: int,
    w: int,
    *,
    pilaster_xs: set[int] | None = None,
    left_outer: bool = True,
    right_outer: bool = True,
) -> list[dict[str, Any]]:
    """Place upper-floor walls; `sl_wall_ashlar_mB` pilasters ONLY appear at `pilaster_xs` (zero chopped columns!)."""
    pils = pilaster_xs or set()
    st: list[dict[str, Any]] = [{"part": "sl_wall_ashlar_l" if left_outer else "sl_wall_ashlar_mA", "x": x0, "y": y0}]
    for x in range(x0 + 1, x0 + w - 1):
        st.append({"part": "sl_wall_ashlar_mB" if x in pils else "sl_wall_ashlar_mA", "x": x, "y": y0})
    if w > 1:
        st.append({"part": "sl_wall_ashlar_r" if right_outer else "sl_wall_ashlar_mA", "x": x0 + w - 1, "y": y0})
    return st


def plinth_stamps(
    x0: int,
    y0: int,
    w: int,
    *,
    left_outer: bool = True,
    right_outer: bool = True,
) -> list[dict[str, Any]]:
    """Place 1F ground-touching walls with dark dressed-granite plinths (`botLum <= 56`) & seam-aware corners!"""
    st: list[dict[str, Any]] = [{"part": "sl_wall_plinth_l" if left_outer else "sl_wall_plinth_m", "x": x0, "y": y0}]
    for x in range(x0 + 1, x0 + w - 1):
        st.append({"part": "sl_wall_plinth_m", "x": x, "y": y0})
    if w > 1:
        st.append({"part": "sl_wall_plinth_r" if right_outer else "sl_wall_plinth_m", "x": x0 + w - 1, "y": y0})
    return st


def band_stamps(
    x0: int,
    y0: int,
    w: int,
    *,
    left_outer: bool = True,
    right_outer: bool = True,
) -> list[dict[str, Any]]:
    st: list[dict[str, Any]] = [{"part": "sl_band_cornice_l" if left_outer else "sl_band_cornice_m", "x": x0, "y": y0}]
    for x in range(x0 + 1, x0 + w - 1):
        st.append({"part": "sl_band_cornice_m", "x": x, "y": y0})
    if w > 1:
        st.append({"part": "sl_band_cornice_r" if right_outer else "sl_band_cornice_m", "x": x0 + w - 1, "y": y0})
    return st


def gable_wing_stamps(x0: int, y_valley: int, slope_rows: int) -> list[dict[str, Any]]:
    st: list[dict[str, Any]] = [{"part": "sl_gable_valley_4w", "x": x0, "y": y_valley}]
    cy = y_valley + 2
    for _ in range(slope_rows):
        st.append({"part": "sl_gable_slope_4w", "x": x0, "y": cy})
        cy += 1
    st.append({"part": "sl_gable_front_4w", "x": x0, "y": cy})
    return st


def build_compounds_specs() -> list[dict[str, Any]]:
    # -----------------------------------------------------------------------
    # 1. bd-bgen-royal-terrace-palace (18x13, xlarge, terrace_acropolis)
    #    VQA Fixes:
    #      - Full 18-tile Balustraded Terrace (`x=0..17, y=11..12`) -> ZERO floating side wings!
    #      - Roof backing behind `sl_gable_valley_4w` -> ZERO triangular grass pinholes!
    #      - Pilasters ONLY on unobstructed piers (`x=3, 14` on 2F/1F) -> ZERO chopped column heads!
    # -----------------------------------------------------------------------
    c1_stamps: list[dict[str, Any]] = []
    c1_stamps.extend(ridge_stamps(0, 3, 18, plain_xs={2, 3, 14, 15}))
    # Solid ashlar backing ONLY at x=3, 14, y=4..5 (below ridge y=3!) so valley join never exposes grass and never pokes above ridge!
    for bx in (3, 14):
        c1_stamps.append({"part": "sl_wall_ashlar_mA", "x": bx, "y": 4})
    c1_stamps.extend(ridge_stamps(3, 1, 12, plain_xs={7, 8, 9, 10}))
    c1_stamps.append({"part": "sl_crown_royal_dome", "x": 7, "y": 0})
    # Central 3F clerestory wall (x=3..14, y=4..5) + cornice (y=6) BEFORE side gable pediments so cornice never cuts pediments!
    c1_stamps.extend(wall_stamps(3, 4, 12, pilaster_xs=set()))
    for wx in (4, 6, 10, 12):
        c1_stamps.append({"part": "sl_win_noble_shutter", "x": wx, "y": 4})
    c1_stamps.append({"part": "sl_win_lancet_stained", "x": 8, "y": 4})
    c1_stamps.extend(band_stamps(3, 6, 12))
    # Projecting gable pavilions on left (x=0..3) & right (x=14..17) wings stamped OVER 3F cornice edge!
    c1_stamps.extend(gable_wing_stamps(0, 3, slope_rows=0))
    c1_stamps.extend(gable_wing_stamps(14, 3, slope_rows=0))
    # Full 18w 2F & 1F walls (y=7..8, y=9..10) + Full-Height `great-hall.png` Stepped Buttresses (`x=3, 14`, `y=7..10`)!
    c1_stamps.extend(wall_stamps(0, 7, 18, pilaster_xs={5, 11}))
    c1_stamps.extend(plinth_stamps(0, 9, 18))
    for wx in (1, 15):
        c1_stamps.append({"part": "sl_win_noble_shutter", "x": wx, "y": 7})
        c1_stamps.append({"part": "sl_win_noble_shutter", "x": wx, "y": 9})
    c1_stamps.append({"part": "sl_win_lancet_stained", "x": 4, "y": 8})
    c1_stamps.append({"part": "sl_win_lancet_stained", "x": 12, "y": 8})
    c1_stamps.append({"part": "sl_portal_royal_triple_arch", "x": 6, "y": 8})
    for bx_col in (3, 14):
        c1_stamps.append({"part": "sl_pilaster_buttress_4h", "x": bx_col, "y": 7})
    # FULL 18-Tile Elevated Acropolis Terrace Podium (`x=0..17, y=11..12`) + Central 6x2 Imperial Grand Stair (`x=6..11`)!
    for tx in (0, 2, 4, 12, 14, 16):
        c1_stamps.append({"part": "sl_terrace_balustrade_2w", "x": tx, "y": 11})
    c1_stamps.append({"part": "sl_terrace_imperial_stair", "x": 6, "y": 11})

    # -----------------------------------------------------------------------
    # 2. bd-bgen-twin-spire-cathedral (16x14, xlarge, cruciform_portico)
    # -----------------------------------------------------------------------
    c2_stamps: list[dict[str, Any]] = []
    c2_stamps.extend(ridge_stamps(0, 3, 16, plain_xs=set(range(2, 14))))
    c2_stamps.extend(wall_stamps(0, 6, 16, pilaster_xs=set()))
    c2_stamps.extend(band_stamps(0, 8, 16))
    c2_stamps.extend(plinth_stamps(0, 9, 16))
    for wx in (0, 14):
        c2_stamps.append({"part": "sl_win_lancet_stained", "x": wx, "y": 6})
        c2_stamps.append({"part": "sl_win_lancet_stained", "x": wx, "y": 9})

    # Full-height Grounded Twin 5-Storey Cylindrical Bell Towers (`x=2..5` & `x=10..13`, `y=1..12` -> +1 tile south of aisles!)
    for tx in (2, 10):
        c2_stamps.append({"part": "sl_base_cylinder_4w", "x": tx, "y": 11})
        c2_stamps.append({"part": "sl_wall_cylinder_lancet_4w", "x": tx, "y": 9})
        c2_stamps.append({"part": "sl_wall_cylinder_lancet_4w", "x": tx, "y": 7})
        c2_stamps.append({"part": "sl_wall_cylinder_lancet_4w", "x": tx, "y": 5})
        c2_stamps.append({"part": "sl_tower_conical_spire", "x": tx, "y": 1})

    # Central Forward-Projecting 4-Tile Rose-Window Portico (`x=6..9`, projecting to `y=13` -> 3-tier `계단식 凸`!)
    c2_stamps.extend(gable_wing_stamps(6, 4, slope_rows=2))
    c2_stamps.append({"part": "sl_portal_rose_cathedral", "x": 6, "y": 10})

    # -----------------------------------------------------------------------
    # 3. bd-bgen-harbour-bastion-citadel (16x12, xlarge, asymmetric_tower_l)
    # -----------------------------------------------------------------------
    c3_stamps: list[dict[str, Any]] = []
    # Main Keep Roof (`x=0..13, y=2..4`) + Keep Walls (`x=4..12, y=5..9`, ZERO floating 2F column!)
    c3_stamps.extend(ridge_stamps(0, 2, 14, plain_xs={2, 3, 11, 12}))
    c3_stamps.extend(wall_stamps(4, 5, 9, pilaster_xs={7}, left_outer=False, right_outer=False))
    c3_stamps.extend(wall_stamps(4, 7, 9, pilaster_xs=set(), left_outer=False, right_outer=False))
    c3_stamps.extend(plinth_stamps(4, 8, 9, left_outer=False, right_outer=False))
    c3_stamps.append({"part": "sl_win_lancet_stained", "x": 5, "y": 5})
    c3_stamps.append({"part": "sl_win_lancet_stained", "x": 9, "y": 5})
    c3_stamps.append({"part": "sl_portal_twin_bastion_gate", "x": 5, "y": 7})

    # Left Forward-Stepped Gable Barracks Wing (`x=0..3`, stepping forward to `y=11`, `right_outer=False` flush with keep!)
    c3_stamps.extend(gable_wing_stamps(0, 3, slope_rows=0))  # valley y=3..4, gable_front y=5..6
    c3_stamps.extend(wall_stamps(0, 7, 4, pilaster_xs=set(), left_outer=True, right_outer=False))
    c3_stamps.append({"part": "sl_win_noble_shutter", "x": 1, "y": 7})
    c3_stamps.extend(band_stamps(0, 9, 4, left_outer=True, right_outer=False))
    c3_stamps.extend(plinth_stamps(0, 10, 4, left_outer=True, right_outer=False))
    c3_stamps.append({"part": "sl_win_noble_shutter", "x": 1, "y": 10})

    # Right Forward-Protruding 5-Storey Cylindrical Coastal Battlement Watchtower (`x=12..15, y=0..11` -> +2 tiles ahead of keep!)
    c3_stamps.append({"part": "sl_base_cylinder_4w", "x": 12, "y": 10})
    c3_stamps.append({"part": "sl_wall_cylinder_shutter_4w", "x": 12, "y": 8})
    c3_stamps.append({"part": "sl_wall_cylinder_shutter_4w", "x": 12, "y": 6})
    c3_stamps.append({"part": "sl_wall_cylinder_lancet_4w", "x": 12, "y": 4})
    c3_stamps.append({"part": "sl_tower_open_battlement", "x": 12, "y": 0})

    # -----------------------------------------------------------------------
    # 4. bd-bgen-royal-academy-cloister (18x14, xlarge, cloister_quad)
    # -----------------------------------------------------------------------
    c4_stamps: list[dict[str, Any]] = []
    c4_stamps.extend(ridge_stamps(0, 1, 18, plain_xs={2, 3, 6, 7, 8, 9, 10, 11, 14, 15}))
    c4_stamps.append({"part": "sl_crown_royal_dome", "x": 7, "y": 0})
    c4_stamps.extend(wall_stamps(0, 4, 18, pilaster_xs=set()))
    c4_stamps.extend(plinth_stamps(0, 6, 18))
    for wx in (4, 12):
        c4_stamps.append({"part": "sl_win_lancet_stained", "x": wx, "y": 4})
        c4_stamps.append({"part": "sl_win_noble_shutter", "x": wx, "y": 6})
    c4_stamps.append({"part": "sl_portal_royal_triple_arch", "x": 6, "y": 5})
    # Grounded 4-Step Courtyard Grand Stair (`x=7..10, y=8`) descending from Library Portal into the Open Quad!
    c4_stamps.append({"part": "sl_portal_stair_4w", "x": 7, "y": 8})

    # West (`x=0..3`, `right_outer=False`) & East (`x=14..17`, `left_outer=False`) Lecture Wings + Full-Height Buttresses!
    # (`manor.png` wing grammar: full un-chopped 2F & 1F shutter+flowerbox windows!)
    for wx, is_west in [(0, True), (14, False)]:
        c4_stamps.extend(gable_wing_stamps(wx, 2, slope_rows=4))  # valley y=2..3, slopes y=4..7, gable_front y=8..9
        c4_stamps.extend(wall_stamps(wx, 10, 4, pilaster_xs=set(), left_outer=is_west, right_outer=not is_west))
        c4_stamps.extend(plinth_stamps(wx, 12, 4, left_outer=is_west, right_outer=not is_west))
        c4_stamps.append({"part": "sl_win_noble_shutter", "x": wx + 1, "y": 10})
        c4_stamps.append({"part": "sl_win_noble_shutter", "x": wx + 1, "y": 12})
    for bx_col in (3, 14):
        c4_stamps.append({"part": "sl_pilaster_buttress_4h", "x": bx_col, "y": 10})

    # South Cloister Screen (`x=4..13, y=11..13`) — continuous `sl_band_cloister_eave` across ALL `x=4..13` (no V-hole!)
    for cx_i in range(4, 14):
        c4_stamps.append({"part": "sl_band_cloister_eave", "x": cx_i, "y": 11})
    c4_stamps.append({"part": "sl_piloti_cloister_walk", "x": 4, "y": 12})
    c4_stamps.append({"part": "sl_piloti_cloister_walk", "x": 10, "y": 12})
    c4_stamps.append({"part": "sl_arch_cloister_gate", "x": 8, "y": 11})

    quad_passable = (
        [[qx, qy] for qy in range(8, 11) for qx in range(4, 14) if not (qy == 8 and qx in (7, 10))]
        + [[8, 12], [9, 12]]
    )

    return [
        {
            "id": "bd-bgen-royal-terrace-palace",
            "name": "버들항 총독·왕실 대계단 테라스 청기와 궁전",
            "topology": "terrace_acropolis",
            "tier": "xlarge",
            "w": 18,
            "h": 13,
            "door": {"dx": 8, "dy": 10, "w": 2, "h": 1},
            "tags": ["beodeul-city", "palace", "royal", "terrace", "slate-roof"],
            "description": "18칸 전폭 난간 석축 테라스 기단과 6×2 황실 대계단 위에 6×3 삼중 아치 대문과 청기와 돔 지붕 본관·좌우 박공 익랑을 얹은 버들항 총독·왕실 대궁전",
            "stamps": c1_stamps,
        },
        {
            "id": "bd-bgen-twin-spire-cathedral",
            "name": "버들항 장미창 돌출 대현관·쌍첨탑 대성당",
            "topology": "cruciform_portico",
            "tier": "xlarge",
            "w": 16,
            "h": 14,
            "door": {"dx": 7, "dy": 13, "w": 2, "h": 1},
            "tags": ["beodeul-city", "cathedral", "sacred", "rose-window", "twin-spires"],
            "description": "지면 주초석까지 직결된 5층 원뿔 청기와 쌍첨탑과 2단 전진 돌출 스테인드글라스 장미창 대현관이 계단식 凸자로 교차하는 버들항 대성당",
            "stamps": c2_stamps,
        },
        {
            "id": "bd-bgen-harbour-bastion-citadel",
            "name": "버들항 쌍원통 성문루·고층 망루 해안 성채",
            "topology": "asymmetric_tower_l",
            "tier": "xlarge",
            "w": 16,
            "h": 12,
            "door": {"dx": 7, "dy": 9, "w": 2, "h": 1},
            "tags": ["beodeul-city", "citadel", "fortress", "gatehouse", "watchtower"],
            "description": "옹성형 후퇴 성문과 남향 돌출 쌍원통 보루, 좌측 전진 병영동, 우측 2칸 남향 돌출 5층 원형 성가퀴 해안 망루가 입체적으로 맞물린 해안 성채",
            "stamps": c3_stamps,
        },
        {
            "id": "bd-bgen-royal-academy-cloister",
            "name": "버들항 왕립 학술원 ㅁ자 열주 회랑 중정",
            "topology": "cloister_quad",
            "tier": "xlarge",
            "w": 18,
            "h": 14,
            "door": {"dx": 8, "dy": 13, "w": 2, "h": 1},
            "passableCells": quad_passable,
            "tags": ["beodeul-city", "academy", "cloister", "courtyard", "quadrangle"],
            "description": "삼중 아치 중앙 도서관 포털이 열린 북측 3층 본관과 동·서 2층 강의동, 남측 1층 개방 아치 열주 회랑이 10×3 잔디·판석 중정 안뜰을 ㅁ자로 감싸는 왕립 학술원",
            "stamps": c4_stamps,
        },
    ]


# ===========================================================================
# Real Beodeul Chipset 1:1 In-World Scene Renderer (`scenes/b2_5..8.png`)
# ===========================================================================

def _crop_chipset_tile(chipset: Image.Image, tid: int, cols: int = 128) -> Image.Image:
    cx = (tid % cols) * TILE
    cy = (tid // cols) * TILE
    return chipset.crop((cx, cy, cx + TILE, cy + TILE)).convert("RGBA")


def _load_actor1_hero() -> Image.Image:
    raw = Image.open(ACTOR_PATH).convert("RGBA").crop((24, 0, 48, 32))
    key = raw.getpixel((0, 0))[:3]
    arr = np.asarray(raw).copy()
    mask = (arr[:, :, 0] == key[0]) & (arr[:, :, 1] == key[1]) & (arr[:, :, 2] == key[2])
    arr[mask, 3] = 0
    return Image.fromarray(arr, mode="RGBA")


def render_inworld_scene(
    comp_im: Image.Image,
    comp_spec: dict[str, Any],
    chipset: Image.Image,
    hero_im: Image.Image,
    out_path: Path,
) -> None:
    grass_tile = _crop_chipset_tile(chipset, 737)
    flag_tile = _crop_chipset_tile(chipset, 1509)
    plaza_tiles = [_crop_chipset_tile(chipset, t) for t in (59792, 59793, 59794, 59795)]

    cw, ch = int(comp_spec["w"]), int(comp_spec["h"])
    margin_x, margin_top, margin_bot = 2, 2, 3
    sw, sh = cw + margin_x * 2, ch + margin_top + margin_bot
    scene = Image.new("RGBA", (sw * TILE, sh * TILE), (0, 0, 0, 255))

    door = comp_spec["door"]
    door_cx = margin_x + door["dx"]
    cid = comp_spec["id"]

    for gy in range(sh):
        for gx in range(sw):
            lx = gx - margin_x
            ly = gy - margin_top
            tile_im = grass_tile

            # South Roman plaza & approach avenue in front of every monumental portal
            if gy >= margin_top + ch - 1:
                if abs(gx - door_cx - 0.5) <= 2.5:
                    tile_im = flag_tile
                elif 1 <= gx <= sw - 2:
                    tile_im = plaza_tiles[(gx + gy * 2) % 4]
            elif cid == "bd-bgen-royal-academy-cloister" and (4 <= lx <= 13) and (8 <= ly <= 13):
                # Inside the open quadrangle (`안뜰`) — stone landing pad at stair foot (`ly=8, lx=7..10`) + central walkway, grass lawns flanking!
                if lx in (8, 9) or ly >= 12:
                    tile_im = flag_tile
                elif ly == 8 and lx in (7, 10):
                    tile_im = plaza_tiles[(gx + gy) % 4]
                else:
                    tile_im = grass_tile
            elif cid == "bd-bgen-twin-spire-cathedral" and ((ly == 11 and 3 <= lx <= 12) or (ly >= 12 and 2 <= lx <= 13)):
                tile_im = flag_tile if lx in (7, 8) else plaza_tiles[(gx + gy) % 4]
            elif cid == "bd-bgen-harbour-bastion-citadel":
                # Pave recessed gatehouse forecourt (`4 <= lx <= 11, ly >= 9`) and under round watchtower (`12 <= lx <= 14, ly >= 11`),
                # NEVER extending a square plaza tile to `lx == 15` (`ty=10..11`) outside the round cylinder!
                if (4 <= lx <= 11 and ly >= 9) or (12 <= lx <= 14 and ly >= 11):
                    tile_im = flag_tile if lx in (7, 8) else plaza_tiles[(gx + gy) % 4]
            elif cid == "bd-bgen-royal-terrace-palace" and ly >= 11:
                if 0 <= lx <= 17:
                    tile_im = plaza_tiles[(gx + gy) % 4]

            scene.paste(tile_im, (gx * TILE, gy * TILE))

    # Composite assembled compound sprite at 1:1
    ox, oy = margin_x * TILE, margin_top * TILE
    scene.alpha_composite(comp_im, (ox, oy))

    # Place 24x32 Actor1 hero standing right in front of the monumental portal!
    door_south_y = door["dy"] + 1
    if cid == "bd-bgen-royal-terrace-palace":
        # Stand right at the foot of the imperial grand stair (`dy=13`) facing the palace!
        door_south_y = ch
    hx = ox + door["dx"] * TILE + (door["w"] * TILE - hero_im.width) // 2
    hy = oy + (door_south_y + 1) * TILE - hero_im.height - 2
    scene.alpha_composite(hero_im, (hx, hy))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    scene.save(out_path, format="PNG", optimize=True)


# ===========================================================================
# Main Build & Gate Verification Entrypoint
# ===========================================================================

def main() -> int:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    ASSEMBLED_DIR.mkdir(parents=True, exist_ok=True)
    SCENES_DIR.mkdir(parents=True, exist_ok=True)
    palette = load_palette(PALETTE_PATH)

    part_specs_and_builders: list[tuple[str, str, str, int, int, Image.Image]] = [
        ("sl_roof_hip_l", "버들항 청기와 우진각 지붕 좌측", "roof_left", 2, 3, build_sl_roof_hip_end("l")),
        ("sl_roof_hip_mA", "버들항 청기와 우진각 지붕 중앙 A", "roof_mid", 1, 3, build_sl_roof_hip_mid("A")),
        ("sl_roof_hip_mB", "버들항 청기와 지붕 중앙 B (채광창)", "roof_mid", 1, 3, build_sl_roof_hip_mid("B")),
        ("sl_roof_hip_r", "버들항 청기와 우진각 지붕 우측", "roof_right", 2, 3, build_sl_roof_hip_end("r")),
        ("sl_gable_front_4w", "버들항 석조 장미부조 박공 정면 4w", "gable_front", 4, 2, build_sl_gable_front_4w()),
        ("sl_gable_slope_4w", "버들항 청기와 박공 사면 4w", "gable_slope", 4, 1, build_sl_gable_slope_4w()),
        ("sl_gable_valley_4w", "버들항 청기와 박공 골(^) 결합 4w", "gable_valley", 4, 2, build_sl_gable_valley_4w()),
        ("sl_wall_ashlar_l", "버들항 귀틀석 크림석회암 외벽 좌측", "wall_left", 1, 2, build_sl_wall_ashlar_l()),
        ("sl_wall_ashlar_mA", "버들항 크림석회암 마름돌 외벽 중앙 A", "wall_mid", 1, 2, build_sl_wall_ashlar_mA()),
        ("sl_wall_ashlar_mB", "버들항 크림석회암 마름돌 외벽 중앙 B", "wall_mid", 1, 2, build_sl_wall_ashlar_mB()),
        ("sl_wall_ashlar_r", "버들항 귀틀석 크림석회암 외벽 우측", "wall_right", 1, 2, build_sl_wall_ashlar_r()),
        ("sl_pilaster_buttress_4h", "버들항 전고 2단 단차 석조 부벽 4h", "porch_column", 1, 4, build_sl_pilaster_buttress_4h()),
        ("sl_wall_plinth_l", "버들항 암색 주초석 1층 외벽 좌측", "wall_left", 1, 2, build_sl_wall_plinth("l")),
        ("sl_wall_plinth_m", "버들항 암색 주초석 1층 외벽 중앙", "wall_mid", 1, 2, build_sl_wall_plinth("m")),
        ("sl_wall_plinth_r", "버들항 암색 주초석 1층 외벽 우측", "wall_right", 1, 2, build_sl_wall_plinth("r")),
        ("sl_band_cornice_l", "버들항 치아장식 석조 코니스 좌측", "band_left", 1, 1, build_sl_band_cornice("l")),
        ("sl_band_cornice_m", "버들항 치아장식 석조 코니스 중앙", "band_mid", 1, 1, build_sl_band_cornice("m")),
        ("sl_band_cornice_r", "버들항 치아장식 석조 코니스 우측", "band_right", 1, 1, build_sl_band_cornice("r")),
        ("sl_band_cloister_eave", "버들항 회랑 청기와 낮은 처마 띠", "band_mid", 1, 1, build_sl_band_cloister_eave()),
        ("sl_win_lancet_stained", "버들항 고딕 첨두아치 스테인드글라스 쌍창", "window", 2, 2, build_sl_win_lancet_stained()),
        ("sl_win_noble_shutter", "버들항 귀족 저택 원목 덧창·꽃상자 창문", "window", 2, 2, build_sl_win_noble_shutter()),
        ("sl_portal_royal_triple_arch", "버들항 왕실 청석 포치·원통 열주 대문", "grand_portal", 6, 3, build_sl_portal_royal_triple_arch()),
        ("sl_portal_rose_cathedral", "버들항 대성당 장미창·3단 고딕 부벽 대문", "grand_portal", 4, 4, build_sl_portal_rose_cathedral()),
        ("sl_portal_twin_bastion_gate", "버들항 쌍원통 보루·쇠창살 성문루", "grand_portal", 6, 4, build_sl_portal_twin_bastion_gate()),
        ("sl_piloti_cloister_walk", "버들항 1층 개방 로마네스크 궁륭 열주 회랑", "piloti_bay", 4, 2, build_sl_piloti_cloister_walk()),
        ("sl_arch_cloister_gate", "버들항 학술원 중정 회랑 아치문", "arcade_bay", 2, 3, build_sl_arch_cloister_gate()),
        ("sl_portal_stair_4w", "버들항 중정 포털 백회석 4단 대계단 4w", "terrace_stair", 4, 1, build_sl_portal_stair_4w()),
        ("sl_terrace_imperial_stair", "버들항 난간 석축 테라스·황실 광폭 대계단", "terrace_stair", 6, 2, build_sl_terrace_imperial_stair()),
        ("sl_terrace_balustrade_2w", "버들항 난간 석축 테라스 옹벽 2w", "wall_fence", 2, 2, build_sl_terrace_balustrade_2w()),
        ("sl_wall_cylinder_lancet_4w", "버들항 3/4 원통형 색유리 탑신 4w", "tower_shaft", 4, 2, build_sl_wall_cylinder_4w("lancet")),
        ("sl_wall_cylinder_shutter_4w", "버들항 3/4 원통형 덧창 탑신 4w", "tower_shaft", 4, 2, build_sl_wall_cylinder_4w("shutter")),
        ("sl_base_cylinder_4w", "버들항 3/4 원통형 타원(◡) 석축 기단 4w", "tower_base", 4, 2, build_sl_base_cylinder_4w()),
        ("sl_crown_royal_dome", "버들항 황금보주 3/4 타원 리브 돔 크라운", "crown", 4, 3, build_sl_crown_royal_dome()),
        ("sl_tower_conical_spire", "버들항 3/4 오버행 타원(◡) 원뿔 청기와 첨탑·종루", "tower_top", 4, 4, build_sl_tower_conical_spire()),
        ("sl_tower_open_battlement", "버들항 3/4 원형 성가퀴·벽돌옥상 성채 망루", "tower_top", 4, 4, build_sl_tower_open_battlement()),
    ]
    radial_34_ids = {"sl_base_cylinder_4w", "sl_crown_royal_dome", "sl_tower_conical_spire", "sl_tower_open_battlement"}

    parts_meta: list[dict[str, Any]] = []
    part_defs: dict[str, dict[str, Any]] = {}
    part_images: dict[str, Image.Image] = {}

    print(f"=== Authoring {len(part_specs_and_builders)} Beodeul `sl_*` Modular Parts ===")
    for pid, name_ko, role, tw, th, im in part_specs_and_builders:
        png_path = PARTS_DIR / f"{pid}.png"
        im.save(png_path, format="PNG", optimize=True)
        rep = verify_part_image(png_path, palette)
        assert rep.ok and rep.palette_violations == 0 and rep.alpha_violations == 0 and rep.pure_black_pixels == 0, (
            f"{pid} failed verify_part_image: {rep}"
        )
        pdef: dict[str, Any] = {
            "id": pid,
            "name": name_ko,
            "file": f"{pid}.png",
            "role": role,
            "w": tw,
            "h": th,
        }
        if pid == "sl_pilaster_buttress_4h":
            pdef["minShaftPx"] = 54
        if pid in radial_34_ids:
            pdef["projection"] = "radial_34"
            if pid == "sl_base_cylinder_4w":
                pdef["minEllipseSagPx"] = 7
                pdef["minEllipseRatio"] = 0.25
        elif pid in ("sl_roof_hip_l", "sl_roof_hip_r"):
            pdef["projection"] = "hip_34"
        if pid in {
            "sl_wall_plinth_l",
            "sl_wall_plinth_m",
            "sl_wall_plinth_r",
            "sl_portal_rose_cathedral",
            "sl_portal_twin_bastion_gate",
            "sl_piloti_cloister_walk",
            "sl_arch_cloister_gate",
            "sl_portal_stair_4w",
            "sl_terrace_imperial_stair",
            "sl_terrace_balustrade_2w",
            "sl_base_cylinder_4w",
        }:
            pdef["grounded"] = True
        parts_meta.append(pdef)
        part_defs[pid] = pdef
        part_images[pid] = im
        print(
            f"  [PASS] {pid:30s} ({role:13s}) {im.width:2d}x{im.height:2d}px "
            f"cols={rep.unique_colors:2d} dark0={rep.interior_dark0_ratio:.3f}"
        )

    # Extra strict assertions from prompt
    # 1. Roof bottom 2 rows 100% opaque
    for rpid in ("sl_roof_hip_l", "sl_roof_hip_mA", "sl_roof_hip_mB", "sl_roof_hip_r"):
        arr = np.asarray(part_images[rpid])
        assert (arr[-2:, :, 3] == 255).all(), f"{rpid}: bottom 2 rows must be 100% opaque"

    # 2. Gable slope & valley left-vs-right brightness >= 4.0
    for gpid in ("sl_gable_slope_4w", "sl_gable_valley_4w"):
        arr = np.asarray(part_images[gpid])
        lum = luminance_map(arr)
        mid = arr.shape[1] // 2
        lm = float(lum[:, : mid - 2][arr[:, : mid - 2, 3] == 255].mean())
        rm = float(lum[:, mid + 2 :][arr[:, mid + 2 :, 3] == 255].mean())
        assert lm - rm >= 4.0, f"{gpid}: left slope ({lm:.1f}) must exceed right slope ({rm:.1f}) by >= 4.0"
        print(f"  [LIGHT] {gpid}: left_L={lm:.1f} vs right_L={rm:.1f} (delta=+{lm - rm:.1f})")

    # 3. *_mid 0 left-right alpha seam mismatch
    for mpid in ("sl_roof_hip_mA", "sl_roof_hip_mB", "sl_wall_ashlar_mA", "sl_wall_ashlar_mB", "sl_band_cornice_m", "sl_band_cloister_eave"):
        arr = np.asarray(part_images[mpid])
        mismatch = int(((arr[:, 0, 3] == 255) != (arr[:, -1, 3] == 255)).sum())
        assert mismatch == 0, f"{mpid}: expected 0 alpha seam mismatch, got {mismatch}"

    # 4. Piloti cloister bottom row >= 24px transparent
    pil_arr = np.asarray(part_images["sl_piloti_cloister_walk"])
    pil_bot_trans = int((pil_arr[-1, :, 3] == 0).sum())
    assert pil_bot_trans >= 24, f"sl_piloti_cloister_walk bottom row needs >=24px transparent, got {pil_bot_trans}"
    print(f"  [PILOTI] sl_piloti_cloister_walk bottom transparent opening = {pil_bot_trans}px (>= 24px)")

    # 5. Full `verify_parts_collection` gate check (`P1~P10`)
    p_errors, p_warnings = verify_parts_collection(parts_meta, PARTS_DIR, palette)
    assert len(p_errors) == 0, f"verify_parts_collection errors: {p_errors}"

    # Assemble & verify 4 diverse compounds (`C1~C5`)
    comp_specs = build_compounds_specs()
    chipset = Image.open(CHIPSET_PATH).convert("RGBA")
    hero_im = _load_actor1_hero()

    print(f"\n=== Assembling & Verifying {len(comp_specs)} XL Multi-Topology Compounds ===")
    used_topologies: set[str] = set()
    for idx, cspec in enumerate(comp_specs, start=5):
        comp, cerrs = assemble_compound(cspec, part_defs, part_images)
        assert len(cerrs) == 0, f"{cspec['id']} assemble_compound errors: {cerrs}"
        used_topologies.add(comp.topology)

        # Save & verify compound sprite in `assembled/` (locked Beodeul palette & zero #000000)
        tmp_comp_path = ASSEMBLED_DIR / f"{comp.id}.png"
        comp.image.save(tmp_comp_path, format="PNG", optimize=True)
        crep = verify_part_image(tmp_comp_path, palette)
        assert crep.ok, f"Assembled compound {comp.id} failed palette/alpha check: {crep}"

        # Special assertion for Compound 4: 10x2 south courtyard lawn (x=4..13, y=9..10) 100% transparent + grounded stair at (7..10, 8)!
        if comp.id == "bd-bgen-royal-academy-cloister":
            carr = np.asarray(comp.image)
            quad_alpha = int(carr[9 * TILE : 11 * TILE, 4 * TILE : 14 * TILE, 3].sum())
            stair_alpha = int(carr[8 * TILE : 9 * TILE, 7 * TILE : 11 * TILE, 3].sum())
            assert quad_alpha == 0, f"10x2 open quad lawn (y=9..10) must be 100% transparent, got alpha sum {quad_alpha}"
            assert stair_alpha > 0, "Courtyard portal stair (x=7..10, y=8) must be present!"
            print("  [QUAD] bd-bgen-royal-academy-cloister courtyard lawn (y=9..10) = 100% TRANSPARENT + portal stair grounded at (7..10, 8)!")

        scene_path = SCENES_DIR / f"b2_{idx}.png"
        render_inworld_scene(comp.image, cspec, chipset, hero_im, scene_path)
        print(
            f"  [PASS] {comp.id:34s} [{comp.topology:18s}] {comp.width:2d}x{comp.height:2d} "
            f"open={comp.open_cell_ratio * 100:4.1f}% -> {tmp_comp_path.relative_to(ROOT)} & {scene_path.relative_to(ROOT)}"
        )

    assert len(used_topologies) == 4, f"Expected 4 distinct topologies, got {used_topologies}"

    meta_payload = {
        "parts": parts_meta,
        "compounds": comp_specs,
    }
    META_PATH.write_text(json.dumps(meta_payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"\nSaved {META_PATH.relative_to(ROOT)} ({len(parts_meta)} parts, {len(comp_specs)} compounds) with 0 gate errors!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
