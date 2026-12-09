#!/usr/bin/env python3
"""Wild-Frontier Wave 3 — Batch 2: Hateno Village & Ancient Tech Lab Modular Architecture Kit.

Authors 21 reusable 16px-grid 3/4 modular `building-gen` parts (`parts/`) and composites
4 non-boxy Hateno buildings (`assembled/` + `manifest.json`) strictly on the 16px tile grid,
100% locked to `fable-city.json` (`pv=0, av=0, #000000=0px`, binary alpha 0|255):

  Modular Parts (`tiledata/wild-frontier/buildings/hateno/parts/`):
    - roof_terra_l, roof_terra_mA, roof_terra_mB, roof_terra_r   (3/4 hip terracotta roof)
    - roof_slate_l, roof_slate_m, roof_slate_r                   (3/4 hip slate-blue roof)
    - gable_valley, gable_slope, gable_front                     (^ valley & timber gable wing)
    - wall_l, wall_mA, wall_mB, wall_r, cottage_door_bay         (half-timber & stone plinth P8)
    - grand_portal_oak                                           (4x3 monumental arched oak portal)
    - shop_awning_bay                                            (3x2 striped/dyed shopfront bay)
    - chimney_topdown                                            (1x2 hollow flue top chimney P9)
    - lab_sheikah_dome_roof                                      (4x4 3/4 observatory dome + telescope + blue-flame chimney)
    - porch_column                                               (1x3 continuous oak load-bearing post P10/C5)
    - terrace_stair                                              (4x1 overbite limestone entrance steps C6)

  Assembled Non-Boxy Buildings (`tiledata/wild-frontier/buildings/hateno/assembled/`):
    1. hateno-ancient-lab.png  (144x112, 9x7) — Hateno Ancient Tech Lab
    2. hateno-inn-store.png    (128x96,  8x6) — Hateno General Store & Inn
    3. hateno-dye-shop.png     (96x96,   6x6) — Kochi Dye Shop
    4. hateno-house.png        (80x80,   5x5) — Hateno Two-Story House
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
OBJGEN_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
BGEN_ROOT = REPO_ROOT / "harness" / "building-gen"
sys.path.insert(0, str(OBJGEN_ROOT))
sys.path.insert(0, str(BGEN_ROOT))

from objectgen_v2.palette import load_palette as load_ogv2_palette, verify_sprite  # noqa: E402
from building_gen.palette import load_palette as load_bgen_palette  # noqa: E402
from building_gen.gates import verify_parts_collection  # noqa: E402
from building_gen.assemble import assemble_compound  # noqa: E402

PALETTE_PATH = OBJGEN_ROOT / "palettes" / "fable-city.json"
CHARSET_PATH = REPO_ROOT / "public" / "assets" / "generated" / "charsets" / "FantasyPeople1.png"

HATENO_DIR = REPO_ROOT / "tiledata" / "wild-frontier" / "buildings" / "hateno"
PARTS_DIR = HATENO_DIR / "parts"
ASSEMBLED_DIR = HATENO_DIR / "assembled"
MANIFEST_PATH = HATENO_DIR / "manifest.json"

QA_SHEET_PATH = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "404f29b3a6136bda535a7d3105eccd57b210560a9a3ef0697abf9fa54f228d5a/"
    "antigravity-acp/brain/a0cc1e82-2945-48d4-9da3-6687ce538a38/"
    "scratch/wild_frontier_w3_vqa/w3_b2_hateno_buildings_4x.png"
)

TILE = 16
Color = tuple[int, int, int, int]
Ramps = dict[str, list[Color]]


def load_ramps(path: Path) -> Ramps:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: Ramps = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


class PixCanvas:
    def __init__(self, w: int, h: int, ramps: Ramps):
        self.w = w
        self.h = h
        self.R = ramps
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def c(self, ramp: str, idx: int) -> Color:
        arr = self.R[ramp]
        return arr[max(0, min(len(arr) - 1, idx))]

    def put(self, x: int, y: int, col: Color | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = (0, 0, 0, 0) if col is None else col

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, col: Color) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.put(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: Color) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.put(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: Color) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.put(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: Color) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.put(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy


# ---------------------------------------------------------------------------
# Shared Pixel Craft Primitives (Zero Ink Wallpaper, Staggered Ashlar, Plinths)
# ---------------------------------------------------------------------------


def _terra_shingle_color(cv: PixCanvas, gx: int, y: int, variant: int = 0) -> Color:
    """Painterly 3/4 terracotta barrel-tile pixel without dark0 ink grids."""
    # Ridge cap y=4..6, south slope y=7..44, eave fascia y=45..47
    if y == 4:
        return cv.c("rooftile", 5) if (gx + variant) % 4 != 3 else cv.c("rooftile", 6)
    if y == 5:
        return cv.c("rooftile", 4) if (gx % 4 != 0) else cv.c("brick", 4)
    if y == 6:
        return cv.c("brick", 2)
    if y == 45:
        return cv.c("cedar", 3) if (gx % 4 != 0) else cv.c("wood", 3)
    if y == 46:
        # Carved timber eave fascia + rafter tail rhythm
        return cv.c("cedar", 4) if (gx % 4 in (1, 2)) else cv.c("wood", 2)
    if y == 47:
        return cv.c("wood", 1)

    # South slope courses (5px course height, staggered every course)
    rel_y = y - 7
    course = rel_y // 5
    ry = rel_y % 5
    shift = (course * 2 + variant * 3) % 4
    rx = (gx + shift) % 4

    # Depth gradient: brighter near upper sun-catching slope, deeper near lower eaves
    sun_boost = 1 if rel_y < 14 else 0

    # Subtle weathered terracotta clay accent on variant B (never green moss dots!)
    hval = ((gx * 17 + course * 31 + variant * 53) & 0xFF)
    if variant == 1 and ry in (2, 3) and rx in (1, 2) and hval in (19, 87, 141):
        return cv.c("cedar", 4 if ry == 2 else 3)

    if ry == 0:
        # Soft overlap shadow beneath upper tile row (never index 0!)
        return cv.c("brick", 2 if rx in (1, 2) else 1)
    if ry == 1:
        if rx == 0:
            return cv.c("brick", 2)
        if rx == 1:
            return cv.c("rooftile", min(5, 4 + sun_boost))
        if rx == 2:
            return cv.c("brick", min(6, 5 + sun_boost))
        return cv.c("rooftile", 3)
    if ry in (2, 3):
        if rx == 0:
            return cv.c("brick", 2 if ry == 2 else 1)
        if rx == 1:
            if hval % 11 == 0:
                return cv.c("aka", 5)
            return cv.c("rooftile", min(6, 4 + sun_boost))
        if rx == 2:
            return cv.c("brick", 5 if ry == 2 else 4)
        return cv.c("rooftile", 3)
    # ry == 4: curved lower lip of barrel tile
    if rx in (1, 2):
        return cv.c("rooftile", 4 if rx == 1 else 3)
    return cv.c("brick", 1)


def _terra_side_hip_color(cv: PixCanvas, x: int, y: int, sunlit: bool) -> Color:
    """Horizontal tile courses (`====`) on West (sunlit) or East (shaded) 3/4 hip facet."""
    if y == 45:
        return cv.c("cedar", 4 if sunlit else 2)
    if y == 46:
        return cv.c("wood", 3 if sunlit else 2)
    if y == 47:
        return cv.c("wood", 1)
    ry = (y - 6) % 4
    jitter = ((x * 13 + y * 7) % 5 == 0)
    if sunlit:
        # Sunlit West hip facet: warm golden-terracotta horizontal courses
        if ry == 0:
            return cv.c("brick", 3)
        if ry == 1:
            return cv.c("rooftile", 6 if jitter else 5)
        if ry == 2:
            return cv.c("brick", 6 if not jitter else 5)
        return cv.c("rooftile", 4)
    else:
        # Shaded East hip facet: cool deep sienna-terracotta horizontal courses
        if ry == 0:
            return cv.c("brick", 1)
        if ry == 1:
            return cv.c("rooftile", 3 if not jitter else 4)
        if ry == 2:
            return cv.c("brick", 3)
        return cv.c("rooftile", 2)


def _slate_shingle_color(cv: PixCanvas, gx: int, y: int, variant: int = 0) -> Color:
    """Artisan Hateno slate-blue shingle courses without dark0 ink lines."""
    if y == 4:
        return cv.c("tile", 5) if (gx % 4 != 3) else cv.c("tile", 6)
    if y == 5:
        return cv.c("tile", 4)
    if y == 6:
        return cv.c("kawara", 2)
    if y == 45:
        return cv.c("cedar", 3) if (gx % 4 != 0) else cv.c("wood", 3)
    if y == 46:
        return cv.c("cedar", 4) if (gx % 4 in (1, 2)) else cv.c("wood", 2)
    if y == 47:
        return cv.c("wood", 1)

    rel_y = y - 7
    course = rel_y // 5
    ry = rel_y % 5
    shift = (course * 2 + variant * 2) % 4
    rx = (gx + shift) % 4
    sun_boost = 1 if rel_y < 13 else 0
    hval = ((gx * 19 + course * 29 + variant * 11) & 0xFF)

    if ry == 0:
        return cv.c("tile", 1 if rx in (0, 3) else 2)
    if ry == 1:
        if rx == 0:
            return cv.c("kawara", 2)
        if rx == 1:
            return cv.c("tile", min(6, 4 + sun_boost))
        if rx == 2:
            return cv.c("blue", 4 if sun_boost else 3)
        return cv.c("tile", 3)
    if ry in (2, 3):
        if rx == 0:
            return cv.c("tile", 1)
        if rx == 1:
            return cv.c("blue", 4) if (hval % 7 == 0) else cv.c("tile", min(5, 4 + sun_boost))
        if rx == 2:
            return cv.c("tile", 4 if ry == 2 else 3)
        return cv.c("kawara", 3)
    if rx in (1, 2):
        return cv.c("tile", 3)
    return cv.c("kawara", 1)


def _slate_side_hip_color(cv: PixCanvas, x: int, y: int, sunlit: bool) -> Color:
    if y == 45:
        return cv.c("cedar", 4 if sunlit else 2)
    if y == 46:
        return cv.c("wood", 3 if sunlit else 2)
    if y == 47:
        return cv.c("wood", 1)
    ry = (y - 6) % 4
    jitter = ((x * 11 + y * 5) % 5 == 0)
    if sunlit:
        if ry == 0:
            return cv.c("tile", 2)
        if ry == 1:
            return cv.c("tile", 6 if jitter else 5)
        if ry == 2:
            return cv.c("blue", 4 if not jitter else 5)
        return cv.c("tile", 4)
    else:
        if ry == 0:
            return cv.c("tile", 1)
        if ry == 1:
            return cv.c("tile", 3)
        if ry == 2:
            return cv.c("kawara", 3 if not jitter else 2)
        return cv.c("kawara", 2)


def _gable_diag_roof_color(cv: PixCanvas, x: int, y_global: int, w: int = 48) -> Color:
    """4px-periodic diagonal `╱` (left sunlit) & `╲` (right shaded) terracotta tile courses for P3b & P4."""
    mid_l = w // 2 - 1  # 23
    mid_r = w // 2      # 24
    if x in (mid_l, mid_r):
        # Central north-south ridge cap tiles (4px periodic in y_global!)
        ry = y_global % 4
        if x == mid_l:
            return cv.c("rooftile", 6 if ry in (1, 2) else 5)
        return cv.c("rooftile", 5 if ry in (1, 2) else 4)

    if x < mid_l:
        # Left sunlit slope: `╱` warm terracotta barrel-tile courses (period 4 in x and y)
        d = (x + y_global) % 4
        rib = ((y_global - x) % 6 == 0)
        if d == 0:
            return cv.c("brick", 3)
        if d == 1:
            return cv.c("rooftile", 6 if not rib else 5)
        if d == 2:
            return cv.c("rooftile", 5 if not rib else 4)
        return cv.c("brick", 5)
    else:
        # Right shaded slope: `╲` sculpted terracotta barrel-tile courses (zero flat maroon!)
        d = ((w - 1 - x) + y_global) % 4
        rib = ((y_global - (w - 1 - x)) % 6 == 0)
        if d == 0:
            return cv.c("brick", 2)
        if d == 1:
            return cv.c("rooftile", 4 if not rib else 3)
        if d == 2:
            return cv.c("brick", 4 if not rib else 3)
        return cv.c("rooftile", 3)


def _paint_staggered_limestone(
    cv: PixCanvas, x0: int, y0: int, x1: int, y1: int, seed_shift: int = 0
) -> None:
    """Staggered Hateno limestone ashlar without any dark0 grid lines."""
    # Irregular stone course heights (4, 5, 4, 5...) and stone widths (7, 10, 6, 9)
    course_patterns = [
        (0, [7, 9, 6, 10]),
        (4, [9, 6, 10, 7]),
        (2, [6, 10, 8, 8]),
        (6, [10, 7, 9, 6]),
    ]
    cy = y0
    c_idx = 0
    while cy <= y1:
        ch = 4 if (c_idx % 2 == 0) else 5
        ry_end = min(y1, cy + ch - 1)
        off, widths = course_patterns[(c_idx + seed_shift) % len(course_patterns)]
        # Map x into irregular blocks
        for y in range(cy, ry_end + 1):
            is_top = (y == cy)
            is_mortar_h = (y == ry_end and y < y1)
            for x in range(x0, x1 + 1):
                # Determine block index along row
                pos = (x + off + seed_shift * 3) % 32
                acc = 0
                b_idx = 0
                in_block_x = 0
                b_w = widths[0]
                for wi, wv in enumerate(widths):
                    if pos < acc + wv:
                        b_idx = wi
                        in_block_x = pos - acc
                        b_w = wv
                        break
                    acc += wv
                is_mortar_v = (in_block_x == b_w - 1)
                tone_pick = (b_idx + c_idx * 2 + seed_shift) % 3
                if is_mortar_h or is_mortar_v:
                    cv.put(x, y, cv.c("stone", 2))
                elif is_top:
                    cv.put(x, y, cv.c("stone", 5 if tone_pick != 2 else 6))
                else:
                    base_idx = 4 if tone_pick == 0 else (5 if tone_pick == 1 else 3)
                    if in_block_x == 0:
                        base_idx = min(6, base_idx + 1)
                    cv.put(x, y, cv.c("stone", base_idx))
        cy = ry_end + 1
        c_idx += 1


def _paint_grounded_plinth(cv: PixCanvas, x0: int, x1: int, y_bot: int) -> None:
    """P8 dark grey limestone foundation plinth (`botLum <= 55 <= 95`)."""
    # y_bot - 3: chamfered top stone ledge
    # y_bot - 2: dressed dark grey limestone course
    # y_bot - 1: deep foundation base
    # y_bot    : dark contact shadow line (never #000000!)
    for x in range(x0, x1 + 1):
        joint = ((x + 3) % 9 == 0)
        cv.put(x, y_bot - 3, cv.c("pavement", 3 if not joint else 2))
        cv.put(x, y_bot - 2, cv.c("pavement", 2 if not joint else 1))
        cv.put(x, y_bot - 1, cv.c("pavement", 1 if (x % 9 != 0) else 0))
        cv.put(x, y_bot, cv.c("pavement", 0))


def _paint_plaster(cv: PixCanvas, x0: int, y0: int, x1: int, y1: int, seed: int = 0) -> None:
    """Warm Hateno alpine cream plaster with top under-eave shadow & subtle stucco grain."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if y == y0:
                col = cv.c("cream", 2)
            elif y == y0 + 1:
                col = cv.c("cream", 3)
            else:
                hv = ((x * 23 + y * 41 + seed * 17) & 0xFF)
                if hv % 19 == 0:
                    col = cv.c("cream", 4)
                elif hv % 23 == 0:
                    col = cv.c("cream", 6)
                else:
                    col = cv.c("cream", 5)
            cv.put(x, y, col)


def _paint_flowerbox_window(cv: PixCanvas, cx: int, y_top: int, has_flowers: bool = True) -> None:
    """Mullioned Hateno cottage window (`10px` wide centered at `cx`) + shutters + flowerbox."""
    # Wooden shutters x = cx-6..cx-5 and cx+5..cx+6
    for sy in range(y_top + 1, y_top + 10):
        slat = (sy % 2 == 0)
        cv.put(cx - 6, sy, cv.c("cedar", 3 if slat else 2))
        cv.put(cx - 5, sy, cv.c("cedar", 4 if slat else 3))
        cv.put(cx + 5, sy, cv.c("cedar", 3 if slat else 2))
        cv.put(cx + 6, sy, cv.c("cedar", 2 if slat else 1))
    # Oak window frame cx-4..cx+4, y_top..y_top+9
    cv.rect(cx - 4, y_top, cx + 4, y_top + 9, cv.c("wood", 2))
    cv.hline(cx - 4, cx + 4, y_top, cv.c("cedar", 4))
    # 4 glass panes inside cx-3..cx+3, y_top+1..y_top+8 with central cross mullion at cx and y_top+4
    for gy in range(y_top + 1, y_top + 9):
        for gx in range(cx - 3, cx + 4):
            if gx == cx or gy == y_top + 4:
                cv.put(gx, gy, cv.c("cream", 5))
            else:
                dist = (gx - (cx - 3)) + (gy - (y_top + 1))
                if dist in (1, 2):
                    cv.put(gx, gy, cv.c("glass", 5))
                elif dist == 3:
                    cv.put(gx, gy, cv.c("glass", 3))
                else:
                    cv.put(gx, gy, cv.c("glass", 1))
    # Stone sill / cedar flowerbox at y_top + 10..12
    if has_flowers:
        # Lush alpine greenery & red/gold/pink blooms
        flowers = [
            cv.c("foliage", 3), cv.c("red", 4), cv.c("foliage", 5),
            cv.c("yellow", 4), cv.c("foliage", 4), cv.c("pink", 4),
            cv.c("foliage", 5), cv.c("red", 3), cv.c("foliage", 3),
        ]
        for i, fx in enumerate(range(cx - 4, cx + 5)):
            cv.put(fx, y_top + 9, flowers[i])
            cv.put(fx, y_top + 10, cv.c("foliage", 4 if i % 2 == 0 else 2))
        cv.hline(cx - 5, cx + 5, y_top + 11, cv.c("cedar", 3))
        cv.hline(cx - 4, cx + 4, y_top + 12, cv.c("wood", 2))
    else:
        cv.hline(cx - 5, cx + 5, y_top + 10, cv.c("stone", 5))
        cv.hline(cx - 5, cx + 5, y_top + 11, cv.c("stone", 2))


def _paint_lantern(cv: PixCanvas, lx: int, ly: int) -> None:
    """Warm glowing Hateno brass-and-iron wall lantern (3x5px)."""
    cv.hline(lx - 1, lx + 1, ly, cv.c("steel", 2))
    cv.put(lx, ly - 1, cv.c("steel", 1))
    cv.put(lx - 1, ly + 1, cv.c("orange", 4))
    cv.put(lx, ly + 1, cv.c("yellow", 5))
    cv.put(lx + 1, ly + 1, cv.c("yellow", 4))
    cv.put(lx - 1, ly + 2, cv.c("orange", 3))
    cv.put(lx, ly + 2, cv.c("yellow", 4))
    cv.put(lx + 1, ly + 2, cv.c("orange", 4))
    cv.hline(lx - 1, lx + 1, ly + 3, cv.c("steel", 1))


# ---------------------------------------------------------------------------
# 21 Modular 16px-Grid Part Builders
# ---------------------------------------------------------------------------


def build_roof_hip_left(ramps: Ramps, kind: str) -> Image.Image:
    """2x3 (32x48) 3/4 hip roof left end (`P7 hip_34`: outer edge x=0 span = 33px >= 20px)."""
    cv = PixCanvas(32, 48, ramps)
    # Ridge runs x=14..31 at y=4. Outer hip slope descends from (14, 4) to (0, 15) so y>=16 is full width!
    # Inner hip ridge rafter descends from (14, 4) to (3, 45), separating West facet & South slope!
    for y in range(4, 48):
        if y < 15:
            x_min = max(0, int(round(14.0 * (15 - y) / 11.0)))
        else:
            x_min = 0
        x_hip = int(round(14.0 - 11.0 * (y - 4) / 41.0))
        for x in range(x_min, 32):
            if x == x_min and y < 16:
                # Sunlit outer West barge edge
                col = cv.c("rooftile", 5) if kind == "terra" else cv.c("tile", 5)
            elif abs(x - x_hip) <= (1 if y < 45 else 0) and y >= 5 and y < 45:
                # Diagonal hip ridge cap tiles
                if kind == "terra":
                    col = cv.c("rooftile", 5 if x <= x_hip else 3)
                else:
                    col = cv.c("tile", 5 if x <= x_hip else 3)
            elif x < x_hip:
                col = (
                    _terra_side_hip_color(cv, x, y, sunlit=True)
                    if kind == "terra"
                    else _slate_side_hip_color(cv, x, y, sunlit=True)
                )
            else:
                col = (
                    _terra_shingle_color(cv, x, y, variant=0)
                    if kind == "terra"
                    else _slate_shingle_color(cv, x, y, variant=0)
                )
            cv.put(x, y, col)
    return cv.im


def build_roof_mid(ramps: Ramps, kind: str, variant: int = 0) -> Image.Image:
    """1x3 (16x48) seamless repeatable roof middle bay (`P3` left/right mismatch = 0)."""
    cv = PixCanvas(16, 48, ramps)
    for y in range(4, 48):
        for x in range(16):
            col = (
                _terra_shingle_color(cv, x, y, variant=variant)
                if kind == "terra"
                else _slate_shingle_color(cv, x, y, variant=variant)
            )
            cv.put(x, y, col)
    return cv.im


def build_roof_hip_right(ramps: Ramps, kind: str) -> Image.Image:
    """2x3 (32x48) 3/4 hip roof right end (`P7 hip_34`: outer edge x=31 span = 33px >= 20px)."""
    cv = PixCanvas(32, 48, ramps)
    for y in range(4, 48):
        if y < 15:
            x_max = min(31, 31 - int(round(14.0 * (15 - y) / 11.0)))
        else:
            x_max = 31
        x_hip = 31 - int(round(14.0 - 11.0 * (y - 4) / 41.0))
        for x in range(0, x_max + 1):
            if x == x_max and y < 16:
                col = cv.c("brick", 2) if kind == "terra" else cv.c("kawara", 2)
            elif abs(x - x_hip) <= (1 if y < 45 else 0) and y >= 5 and y < 45:
                if kind == "terra":
                    col = cv.c("rooftile", 5 if x <= x_hip else 2)
                else:
                    col = cv.c("tile", 5 if x <= x_hip else 2)
            elif x > x_hip:
                col = (
                    _terra_side_hip_color(cv, x, y, sunlit=False)
                    if kind == "terra"
                    else _slate_side_hip_color(cv, x, y, sunlit=False)
                )
            else:
                col = (
                    _terra_shingle_color(cv, x, y, variant=0)
                    if kind == "terra"
                    else _slate_shingle_color(cv, x, y, variant=0)
                )
            cv.put(x, y, col)
    return cv.im


def build_gable_valley(ramps: Ramps) -> Image.Image:
    """3x1 (48x16) `^` valley roof join (`P4`: top corners transparent, left L > right L + 2.5)."""
    cv = PixCanvas(48, 16, ramps)
    # Valley apex welds seamlessly into main horizontal ridge at y=4 (ZERO dark ridge notch/hole!),
    # then flares out along crisp terracotta valley flashings to full width x=0..47 at y=15.
    for y in range(4, 16):
        t = (y - 4) / 11.0
        half_span = int(round(2.0 + 22.0 * t))
        x0 = max(0, 24 - half_span)
        x1 = min(47, 23 + half_span)
        for x in range(x0, x1 + 1):
            if y == 4:
                cv.put(x, y, cv.c("rooftile", 6 if x < 24 else 5))
            elif y == 5 and x in (x0, x1):
                cv.put(x, y, cv.c("rooftile", 5 if x < 24 else 4))
            elif (x == x0 or x == x0 + 1) and y < 15:
                # Left valley terracotta flashing / sunlit rim
                cv.put(x, y, cv.c("rooftile", 5 if x == x0 + 1 else 4))
            elif (x == x1 or x == x1 - 1) and y < 15:
                # Right valley terracotta trough (warm clay, never near-black maroon!)
                cv.put(x, y, cv.c("brick", 2 if x == x1 else 3))
            else:
                cv.put(x, y, _gable_diag_roof_color(cv, x, y, w=48))
    return cv.im


def build_gable_slope(ramps: Ramps) -> Image.Image:
    """3x1 (48x16) vertically repeatable 4px-periodic diagonal gable slope (`P3b` & `P4`)."""
    cv = PixCanvas(48, 16, ramps)
    for y in range(16):
        for x in range(48):
            cv.put(x, y, _gable_diag_roof_color(cv, x, y + 16, w=48))
    return cv.im


def build_gable_front(ramps: Ramps) -> Image.Image:
    """3x2 (48x32) steep Hateno oak half-timbered gable pediment + attic window."""
    cv = PixCanvas(48, 32, ramps)
    # 1) Fill full background with continuing 4px-periodic diagonal gable roof tiles
    for y in range(32):
        for x in range(48):
            cv.put(x, y, _gable_diag_roof_color(cv, x, y + 32, w=48))

    # 2) Carve `/\` oak bargeboard rafters from apex (23..24, 3) out to eaves (0, 22) & (47, 22)
    def apex_y_for_x(px: int) -> int:
        dist = min(abs(px - 23), abs(px - 24))
        return 3 + int(round(dist * 19.0 / 23.0))

    # Fill plaster & half-timber interior below bargeboard rafters down to y=31
    for x in range(48):
        ya = apex_y_for_x(x)
        # 3px thick carved oak bargeboard + 1px under-eave drop shadow
        for dy_b in range(0, 4):
            yy = ya + dy_b
            if 0 <= yy < 32:
                if dy_b == 0:
                    cv.put(x, yy, cv.c("cedar", 5 if x < 24 else 3))
                elif dy_b == 1:
                    cv.put(x, yy, cv.c("cedar", 3 if x < 24 else 2))
                elif dy_b == 2:
                    cv.put(x, yy, cv.c("wood", 2))
                else:
                    cv.put(x, yy, cv.c("cream", 2))
        # Warm plaster inside triangle down to horizontal tie-beam y=28..31
        for yy in range(ya + 4, 28):
            hv = ((x * 19 + yy * 37) & 0xFF)
            if x in (0, 1):
                # Left vertical corner post
                cv.put(x, yy, cv.c("wood", 3 if x == 1 else 2))
            elif x in (46, 47):
                # Right vertical corner post
                cv.put(x, yy, cv.c("wood", 2 if x == 46 else 1))
            else:
                cv.put(x, yy, cv.c("cream", 4 if hv % 17 == 0 else 5))

    # King-post & diagonal half-timber struts inside pediment
    for yy in range(7, 28):
        if yy < 13 or yy > 23:
            cv.put(23, yy, cv.c("wood", 3))
            cv.put(24, yy, cv.c("wood", 2))
    # Left & right diagonal oak braces inside pediment
    for step in range(11):
        lx, ly = 7 + step, 27 - step
        if ly > apex_y_for_x(lx) + 3:
            cv.put(lx, ly, cv.c("wood", 3))
            cv.put(lx + 1, ly, cv.c("wood", 2))
        rx, ry = 40 - step, 27 - step
        if ry > apex_y_for_x(rx) + 3:
            cv.put(rx, ry, cv.c("wood", 3))
            cv.put(rx - 1, ry, cv.c("wood", 2))

    # Arched mullioned attic window centered at x=20..27, y=14..23
    cv.rect(20, 15, 27, 23, cv.c("wood", 2))
    cv.hline(21, 26, 14, cv.c("cedar", 4))
    for gy in range(16, 23):
        for gx in range(21, 27):
            if gx in (23, 24) and gy == 19:
                cv.put(gx, gy, cv.c("cream", 5))
            elif gx == 23 or gy == 19:
                cv.put(gx, gy, cv.c("cream", 4))
            else:
                cv.put(gx, gy, cv.c("glass", 5 if (gx + gy) % 5 == 0 else 2))
    cv.hline(19, 28, 24, cv.c("stone", 5))

    # Horizontal carved oak tie-beam + corbel brackets across y=28..31
    cv.hline(0, 47, 28, cv.c("cedar", 4))
    cv.hline(0, 47, 29, cv.c("wood", 3))
    cv.hline(0, 47, 30, cv.c("wood", 2))
    for x in range(48):
        cv.put(x, 31, cv.c("wood", 1) if (x % 6 in (1, 2)) else cv.c("cream", 2))
    return cv.im


def build_wall_left(ramps: Ramps) -> Image.Image:
    """1x2 (16x32) exterior left half-timber & limestone wall with 2px eave inset & P8 plinth."""
    cv = PixCanvas(16, 32, ramps)
    # x=0..1 stays transparent (2px exterior eave overhang)
    _paint_plaster(cv, 5, 0, 15, 14, seed=1)
    # Sturdy left dark-oak corner post x=2..4
    for y in range(0, 16):
        cv.put(2, y, cv.c("wood", 2))
        cv.put(3, y, cv.c("cedar", 3))
        cv.put(4, y, cv.c("wood", 3))
    # Diagonal half-timber corner brace from (5, 2) to (14, 14)
    for k in range(10):
        bx = 5 + k
        by = 3 + int(round(k * 11 / 9))
        cv.put(bx, by, cv.c("wood", 3))
        cv.put(bx, min(14, by + 1), cv.c("wood", 2))
    # Mid-story horizontal oak belt beam y=15..16
    cv.hline(2, 15, 15, cv.c("cedar", 3))
    cv.hline(2, 15, 16, cv.c("wood", 2))
    # Lower staggered limestone masonry y=17..27 + left stone quoins x=2..5
    _paint_staggered_limestone(cv, 2, 17, 15, 27, seed_shift=0)
    for qy in (17, 18, 19, 23, 24, 25):
        cv.hline(2, 6, qy, cv.c("stone", 5 if qy in (17, 23) else 4))
    # Grounded dark stone plinth y=28..31 (P8)
    _paint_grounded_plinth(cv, 2, 15, 31)
    return cv.im


def build_wall_mid_window(ramps: Ramps) -> Image.Image:
    """1x2 (16x32) 0-inset wall_mA: half-timber plaster + flowerbox window + limestone + P8 plinth."""
    cv = PixCanvas(16, 32, ramps)
    _paint_plaster(cv, 0, 0, 15, 14, seed=2)
    # Left & right vertical oak studs
    for y in range(0, 15):
        cv.put(0, y, cv.c("wood", 3))
        cv.put(15, y, cv.c("wood", 2))
    # Mid belt beam y=15..16
    cv.hline(0, 15, 15, cv.c("cedar", 3))
    cv.hline(0, 15, 16, cv.c("wood", 2))
    # Lower limestone y=17..27 + P8 plinth y=28..31
    _paint_staggered_limestone(cv, 0, 17, 15, 27, seed_shift=1)
    _paint_grounded_plinth(cv, 0, 15, 31)
    # Flower-boxed mullioned cottage window centered at cx=8, y_top=2
    _paint_flowerbox_window(cv, cx=8, y_top=2, has_flowers=True)
    return cv.im


def build_wall_mid_timber(ramps: Ramps) -> Image.Image:
    """1x2 (16x32) 0-inset wall_mB: half-timber diagonal oak bracing + limestone + P8 plinth."""
    cv = PixCanvas(16, 32, ramps)
    _paint_plaster(cv, 0, 0, 15, 14, seed=5)
    for y in range(0, 15):
        cv.put(0, y, cv.c("wood", 3))
        cv.put(7, y, cv.c("wood", 3))
        cv.put(8, y, cv.c("wood", 2))
        cv.put(15, y, cv.c("wood", 2))
    # Alpine V-chevron timber braces in upper plaster panels
    for k in range(6):
        cv.put(1 + k, 13 - k * 2, cv.c("wood", 3))
        cv.put(1 + k, max(1, 12 - k * 2), cv.c("cedar", 3))
        cv.put(14 - k, 13 - k * 2, cv.c("wood", 2))
        cv.put(14 - k, max(1, 12 - k * 2), cv.c("wood", 3))
    cv.hline(0, 15, 15, cv.c("cedar", 3))
    cv.hline(0, 15, 16, cv.c("wood", 2))
    _paint_staggered_limestone(cv, 0, 17, 15, 27, seed_shift=3)
    _paint_grounded_plinth(cv, 0, 15, 31)
    return cv.im


def build_wall_right(ramps: Ramps) -> Image.Image:
    """1x2 (16x32) exterior right half-timber & limestone wall with 2px eave inset & P8 plinth."""
    cv = PixCanvas(16, 32, ramps)
    # x=14..15 stays transparent (2px exterior eave overhang)
    _paint_plaster(cv, 0, 0, 10, 14, seed=7)
    for y in range(0, 16):
        cv.put(11, y, cv.c("wood", 3))
        cv.put(12, y, cv.c("wood", 2))
        cv.put(13, y, cv.c("wood", 1))
    for k in range(10):
        bx = 10 - k
        by = 3 + int(round(k * 11 / 9))
        cv.put(bx, by, cv.c("wood", 3))
        cv.put(bx, min(14, by + 1), cv.c("wood", 2))
    cv.hline(0, 13, 15, cv.c("cedar", 3))
    cv.hline(0, 13, 16, cv.c("wood", 2))
    _paint_staggered_limestone(cv, 0, 17, 13, 27, seed_shift=2)
    for qy in (17, 18, 19, 23, 24, 25):
        cv.hline(9, 13, qy, cv.c("stone", 4 if qy in (17, 23) else 3))
    _paint_grounded_plinth(cv, 0, 13, 31)
    return cv.im


def build_cottage_door_bay(ramps: Ramps) -> Image.Image:
    """3x2 (48x32) Hateno residential cottage front bay with 18x26px hero-scale arched oak doorway (`P5`, `P8`)."""
    cv = PixCanvas(48, 32, ramps)
    _paint_plaster(cv, 0, 0, 47, 14, seed=9)
    cv.hline(0, 47, 15, cv.c("cedar", 3))
    cv.hline(0, 47, 16, cv.c("wood", 2))
    _paint_staggered_limestone(cv, 0, 17, 47, 27, seed_shift=1)
    _paint_grounded_plinth(cv, 0, 47, 31)

    # Framing vertical dark-oak corner & bay posts
    for bx, col_idx in ((0, 2), (1, 3), (46, 2), (47, 1)):
        for y in range(0, 28):
            cv.put(bx, y, cv.c("wood", col_idx))

    # Left panel (x=2..11): Cozy cottage window + alpine flowerbox
    cv.rect(3, 4, 10, 12, cv.c("wood", 2))
    cv.hline(3, 10, 4, cv.c("cedar", 4))
    for gy in range(5, 12):
        for gx in range(4, 10):
            if gx == 7 or gy == 8:
                cv.put(gx, gy, cv.c("cream", 5))
            else:
                d = (gx - 4) + (gy - 5)
                cv.put(gx, gy, cv.c("glass", 5 if d <= 2 else (3 if d == 3 else 1)))
    bloom_cols = [
        cv.c("foliage", 4), cv.c("red", 4), cv.c("foliage", 5), cv.c("yellow", 4),
        cv.c("foliage", 4), cv.c("pink", 4), cv.c("foliage", 5), cv.c("red", 3),
    ]
    for i, fx in enumerate(range(3, 11)):
        cv.put(fx, 12, bloom_cols[i])
        cv.put(fx, 13, cv.c("foliage", 3 if i % 2 == 0 else 2))
    cv.hline(2, 11, 14, cv.c("cedar", 4))
    cv.hline(3, 10, 15, cv.c("wood", 2))

    # Right panel (x=36..45): Alpine diagonal half-timber oak brace
    for k in range(11):
        bx = 45 - k
        by = 3 + k
        cv.put(bx, by, cv.c("wood", 3))
        cv.put(bx, min(14, by + 1), cv.c("wood", 2))

    # Hero-scale dressed limestone arch voussoirs (x=13..34, y=1..30 -> 22x30px outer arch)
    # enclosing clear 18px wide x 26px tall cedar-oak doorway (x=15..32, y=4..29)!
    cx_door = 23.5
    for y in range(1, 30):
        for x in range(13, 35):
            if y < 9:
                dx = (x - cx_door) / 11.0
                dy = (y - 9.0) / 8.0
                r = math.hypot(dx, dy)
                if r > 1.05:
                    continue
                if r >= 0.78:
                    ang = int(round(math.atan2(dy, dx) * 7))
                    cv.put(x, y, cv.c("stone", 5 if ang % 2 == 0 else 4))
                    continue
            else:
                if x in (13, 14):
                    cv.put(x, y, cv.c("stone", 5 if x == 13 else 3))
                    continue
                if x in (33, 34):
                    cv.put(x, y, cv.c("stone", 3 if x == 33 else 2))
                    continue

            # Clear 18x26px arched cedar-oak plank door (x=15..32, y=4..29)
            plank_mod = (x - 15) % 3
            if y in (12, 24) and 16 <= x <= 31:
                # Wrought-iron strap hinges with rivets
                col = cv.c("steel", 4 if (x % 4 == 0) else 2)
            elif plank_mod == 0:
                col = cv.c("cedar", 4 if x < 24 else 3)
            elif plank_mod == 1:
                col = cv.c("cedar", 3 if x < 24 else 2)
            else:
                col = cv.c("wood", 3 if x < 24 else 2)
            cv.put(x, y, col)

    # Warm glowing 4-pane cottage door peep-window (x=21..26, y=6..10) & brass ring handle
    cv.rect(20, 6, 27, 10, cv.c("wood", 2))
    for gy in range(7, 10):
        for gx in range(21, 27):
            if gx in (23, 24) or gy == 8:
                cv.put(gx, gy, cv.c("cedar", 4))
            else:
                cv.put(gx, gy, cv.c("yellow", 5 if (gx + gy) % 2 == 0 else 4))
    cv.put(29, 18, cv.c("yellow", 5))
    cv.put(29, 19, cv.c("yellow", 3))

    # Grounded limestone doorstep threshold across x=14..33, y=30..31 (overall bottom 2px L ~ 52 <= 95!)
    for x in range(14, 34):
        joint = (x in (20, 27))
        cv.put(x, 30, cv.c("stone", 4 if not joint else 2))
        cv.put(x, 31, cv.c("pavement", 2 if not joint else 1))

    # Warm glowing brass cottage lantern beside left arch jamb
    _paint_lantern(cv, lx=12, ly=14)
    return cv.im


def build_grand_portal_oak(ramps: Ramps) -> Image.Image:
    """4x3 (64x48) monumental Hateno timber-and-stone arched double oak doorway (`P5`, `P8`, `C6`)."""
    cv = PixCanvas(64, 48, ramps)

    # Top row (y=0..15): 3/4 dormer gable hood centered over the portal (x=10..53),
    # with continuous diagonal terracotta tile courses (zero flat maroon caps!) & transparent outer corners!
    for y in range(0, 16):
        half_w = 10 + int(round(y * 12.0 / 15.0))
        x0 = max(2, 32 - half_w)
        x1 = min(61, 31 + half_w)
        for x in range(x0, x1 + 1):
            if x in (x0, x0 + 1):
                cv.put(x, y, cv.c("rooftile", 5 if x == x0 else 4))
            elif x in (x1, x1 - 1):
                cv.put(x, y, cv.c("brick", 3 if x == x1 - 1 else 2))
            else:
                # Inner dormer pediment triangle starts at y=3
                ped_half = max(-1, int(round((y - 3) * 16.0 / 12.0))) if y >= 3 else -1
                if ped_half >= 0 and (32 - ped_half <= x <= 31 + ped_half):
                    if abs(x - (32 - ped_half)) <= 1 or abs(x - (31 + ped_half)) <= 1:
                        cv.put(x, y, cv.c("cedar", 4 if x < 32 else 2))
                    else:
                        cv.put(x, y, cv.c("cream", 5))
                else:
                    cv.put(x, y, _gable_diag_roof_color(cv, min(47, max(0, x - 8)), y + 8, w=48))
    # Arched transom fanlight window inside dormer pediment (x=28..35, y=8..13)
    cv.rect(28, 8, 35, 13, cv.c("wood", 2))
    for gy in range(9, 13):
        for gx in range(29, 35):
            cv.put(gx, gy, cv.c("yellow", 4) if (gx + gy) % 3 == 0 else cv.c("orange", 3))
    cv.hline(4, 59, 15, cv.c("wood", 2))

    # Lower 2 rows (y=16..47): Full 64x32 half-timber + dressed stone monumental portal facade!
    _paint_plaster(cv, 0, 16, 63, 28, seed=11)
    cv.hline(0, 63, 29, cv.c("cedar", 3))
    cv.hline(0, 63, 30, cv.c("wood", 2))
    _paint_staggered_limestone(cv, 0, 31, 63, 43, seed_shift=2)
    _paint_grounded_plinth(cv, 0, 63, 47)

    # Framing vertical oak beams & flanking mullioned flowerbox windows at x=9 and x=54
    for bx in (0, 1, 17, 18, 45, 46, 62, 63):
        for y in range(16, 44):
            cv.put(bx, y, cv.c("wood", 3 if bx % 2 == 0 else 2))
    _paint_flowerbox_window(cv, cx=9, y_top=19, has_flowers=True)
    _paint_flowerbox_window(cv, cx=54, y_top=19, has_flowers=True)

    # Monumental recessed limestone arch around wide double oak doors (x=19..44, y=18..45)
    cx_arch = 31.5
    for y in range(18, 46):
        for x in range(19, 45):
            dx = (x - cx_arch) / 13.0
            dy = (y - 28.0) / 10.5
            if y < 28:
                r = math.hypot(dx, dy)
                if r > 1.04:
                    continue
                if r >= 0.80:
                    # radial dressed arch voussoir stones
                    ang = int(round(math.atan2(dy, dx) * 8))
                    cv.put(x, y, cv.c("stone", 5 if ang % 2 == 0 else 4))
                    continue
            else:
                if x in (19, 20):
                    cv.put(x, y, cv.c("stone", 5 if x == 19 else 3))
                    continue
                if x in (43, 44):
                    cv.put(x, y, cv.c("stone", 3 if x == 43 else 2))
                    continue

            # Inside arched oak double doors (x=21..42, y=20..44)
            if x in (31, 32):
                # Central meeting stile of double doors
                cv.put(x, y, cv.c("wood", 1 if x == 32 else 2))
            elif y in (27, 39) and 22 <= x <= 41:
                # Heavy wrought-iron strap hinges with rivets
                cv.put(x, y, cv.c("steel", 4 if (x % 4 == 0) else 2))
            else:
                plank_mod = (x - 21) % 3
                if plank_mod == 0:
                    cv.put(x, y, cv.c("cedar", 4 if x < 32 else 3))
                elif plank_mod == 1:
                    cv.put(x, y, cv.c("cedar", 3 if x < 32 else 2))
                else:
                    cv.put(x, y, cv.c("wood", 3 if x < 32 else 2))

    # Twin brass ring door knockers
    for kx in (29, 34):
        cv.put(kx, 34, cv.c("yellow", 5))
        cv.put(kx, 35, cv.c("yellow", 3))

    # C6 Stair-Overbite safe threshold flagstone across central doorway x=20..43, y=44..47:
    # Medium-warm limestone threshold (L ~ 105) so stairs below connect without a black L<24 trench,
    # while outer plinth x=0..19 & x=44..63 (L ~ 42) keeps total bottom-2px mean L ~ 66 <= 95 (P8)!
    for x in range(20, 44):
        joint = (x in (27, 36))
        cv.put(x, 44, cv.c("stone", 5 if not joint else 3))
        cv.put(x, 45, cv.c("stone", 4 if not joint else 2))
        cv.put(x, 46, cv.c("stone", 3 if not joint else 2))
        cv.put(x, 47, cv.c("pavement", 2))

    # Warm glowing twin brass entrance lanterns
    _paint_lantern(cv, lx=17, ly=25)
    _paint_lantern(cv, lx=46, ly=25)
    return cv.im


def build_shop_awning_bay(ramps: Ramps) -> Image.Image:
    """3x2 (48x32) Hateno merchant / Kochi Dye Shop vibrant striped awning & 18x26px hero-scale doorway (`P5`, `P8`)."""
    cv = PixCanvas(48, 32, ramps)

    # Background stone-and-timber shop facade
    _paint_plaster(cv, 0, 0, 47, 13, seed=13)
    _paint_staggered_limestone(cv, 0, 14, 47, 27, seed_shift=0)
    _paint_grounded_plinth(cv, 0, 47, 31)
    for bx in (0, 1, 46, 47):
        for y in range(0, 28):
            cv.put(bx, y, cv.c("wood", 3 if bx % 2 == 0 else 2))

    # Projecting 3/4 colorful striped Hateno fabric awning:
    # Deep y=0..9 scalloped canopies over left dye counter (x=1..12) & right display (x=35..46),
    # stepping up cleanly over the central hero-scale shop entrance (x=13..34, y=0..2 canopy + y=3..4 oak lintel)!
    stripe_ramps = ["red", "cream", "blue", "orange", "teal", "cream", "red", "yellow"]
    for x in range(0, 48):
        is_center = (13 <= x <= 34)
        y_awn_end = 2 if is_center else 8
        sx_base = x // 6
        rname_base = stripe_ramps[sx_base % len(stripe_ramps)]
        for y in range(0, y_awn_end + 1):
            inset = 1 if (y < 3 and not is_center) else 0
            if x < inset or x >= 48 - inset:
                continue
            sx = (x + (8 - y) // 3) // 6
            rname = stripe_ramps[sx % len(stripe_ramps)]
            shade = 5 if y in (1, 2, 3) else (4 if y < 7 else 3)
            if rname == "cream":
                shade = min(6, shade + 1)
            cv.put(x, y, cv.c(rname, shade))
        if not is_center:
            in_scallop = (x % 6 in (1, 2, 3, 4))
            cv.put(x, 9, cv.c(rname_base, 3 if in_scallop else 2))
            if in_scallop:
                cv.put(x, 10, cv.c(rname_base, 2))
                cv.put(x, 11, cv.c("stone", 1))
            else:
                cv.put(x, 10, cv.c("stone", 1))

    # Hero-scale shop doorway header lintel (y=3..4, x=13..34) + sturdy 2px oak jambs (x=13..14 & 33..34)
    # enclosing clear 18px wide x 26px tall double-leaf merchant doorway (x=15..32, y=5..30)!
    cv.hline(13, 34, 3, cv.c("cedar", 4))
    cv.hline(13, 34, 4, cv.c("wood", 2))
    for y in range(5, 31):
        cv.put(13, y, cv.c("wood", 3))
        cv.put(14, y, cv.c("wood", 2))
        cv.put(33, y, cv.c("wood", 2))
        cv.put(34, y, cv.c("wood", 1))
        for x in range(15, 33):
            if y == 5:
                col = cv.c("wood", 1)
            elif x in (23, 24):
                # Central double-leaf shop door meeting stile
                col = cv.c("wood", 2 if x == 23 else 1)
            elif y in (16, 26) and 16 <= x <= 31:
                col = cv.c("steel", 3 if (x % 3 == 0) else 2)
            else:
                col = cv.c("cedar", 4 if (x % 2 == 1 and x < 24) else (3 if x % 2 == 1 else 2))
            cv.put(x, y, col)

    # Warm glowing glazed upper shop-door windows (left leaf x=17..21, right leaf x=26..30, y=7..14)
    for lx0, lx1 in ((17, 21), (26, 30)):
        cv.rect(lx0 - 1, 7, lx1 + 1, 14, cv.c("wood", 2))
        for gy in range(8, 14):
            for gx in range(lx0, lx1 + 1):
                if gy == 11:
                    cv.put(gx, gy, cv.c("cedar", 4))
                else:
                    cv.put(gx, gy, cv.c("yellow", 5 if (gx + gy) % 2 == 0 else 4))
    # Twin brass shop door handles + stone threshold y=30..31 across x=15..32
    cv.put(22, 20, cv.c("yellow", 5))
    cv.put(25, 20, cv.c("yellow", 5))
    cv.hline(15, 32, 30, cv.c("stone", 4))
    cv.hline(15, 32, 31, cv.c("pavement", 2))

    # Left bay (x=2..12): 3/4 Open Merchant Counter + Ceramic Dye Vats (showing 3/4 ellipse mouths!)
    cv.rect(2, 12, 12, 20, cv.c("wood", 1))
    cv.rect(2, 20, 12, 22, cv.c("cedar", 5))
    cv.hline(2, 12, 23, cv.c("cedar", 3))
    cv.rect(2, 24, 12, 27, cv.c("wood", 3))
    for jx, jramp in ((3, "blue"), (8, "red")):
        cv.hline(jx + 1, jx + 2, 16, cv.c(jramp, 5))
        cv.put(jx + 1, 16, cv.c(jramp, 1))
        cv.rect(jx, 17, jx + 3, 20, cv.c(jramp, 3))
        cv.vline(jx + 1, 17, 20, cv.c(jramp, 4))

    # Right bay (x=35..45): Lighted display window + hanging Kochi dyed cloth swatches
    cv.rect(35, 12, 45, 21, cv.c("wood", 2))
    for gy in range(13, 21):
        for gx in range(36, 45):
            if gx == 40 or gy == 17:
                cv.put(gx, gy, cv.c("cedar", 4))
            else:
                cv.put(gx, gy, cv.c("yellow", 4 if (gx + gy) % 3 == 0 else 3))
    cv.hline(35, 45, 22, cv.c("cedar", 4))
    for idx, sw_ramp in enumerate(("teal", "pink", "yellow")):
        sx0 = 36 + idx * 3
        cv.rect(sx0, 23, sx0 + 1, 27, cv.c(sw_ramp, 4))
        cv.put(sx0, 23, cv.c(sw_ramp, 5))
    return cv.im


def build_chimney_topdown(ramps: Ramps) -> Image.Image:
    """1x2 (16x32) 3/4 hollow-top stone chimney (`P9`: upper 12px maxL >= 95 & minL <= 50)."""
    cv = PixCanvas(16, 32, ramps)
    # Top 3/4 rectangular stone cap rim (x=2..13, y=2..8) enclosing dark hollow smoke flue (x=5..10, y=4..6)
    cv.rect(2, 2, 13, 8, cv.c("stone", 5))
    cv.hline(2, 13, 2, cv.c("stone", 6))      # bright sunlit top lip (L ~ 214 >= 95!)
    cv.vline(2, 2, 8, cv.c("stone", 6))
    cv.hline(2, 13, 8, cv.c("stone", 3))
    cv.hline(2, 13, 9, cv.c("stone", 2))      # overhanging cap cornice shadow
    # Hollow recessed dark smoke flue hole (`minL <= 25 <= 50`!)
    cv.rect(4, 4, 11, 6, cv.c("stone", 1))
    cv.rect(5, 4, 10, 6, cv.c("ink", 0))      # deep dark flue well (L ~ 21 <= 50!)

    # Cobblestone chimney shaft (x=3..12, y=10..29) with sunlit West face & shaded East face
    _paint_staggered_limestone(cv, 3, 10, 12, 29, seed_shift=2)
    for y in range(10, 30):
        # Shade East side (x=10..12) for strong 3/4 cylindrical/box volume
        cv.put(10, y, cv.c("stone", 3))
        cv.put(11, y, cv.c("stone", 2))
        cv.put(12, y, cv.c("stone", 1))
    # Angled roof-seating mortar flashing skirt at bottom y=28..31
    for y in range(28, 32):
        inset = y - 28
        if 3 + inset <= 12 - inset:
            cv.hline(3 + inset, 12 - inset, y, cv.c("pavement", 2 if y < 30 else 1))
    return cv.im


def build_lab_sheikah_dome_roof(ramps: Ramps) -> Image.Image:
    """4x4 (64x64) Hateno Ancient Tech Lab 3/4 copper-blue observatory dome + telescope + blue-flame chimney (`P7 radial_34`)."""
    cv = PixCanvas(64, 64, ramps)

    # 1) Lower cylindrical limestone observatory drum (`w_shaft = 48px`, x=8..55, y=34..62)
    #    Bottom edge curves along a deep 3/4 ellipse (`y_bot(x) = 49 + 13 * sqrt(1 - dx^2)` -> y=62 at center!)
    #    with a smooth slate-toned lead flashing collar at the bottom so it seats seamlessly onto slate roofs!
    cx = 31.5
    rx_shaft = 24.0
    for x in range(8, 56):
        nx = (x - cx) / rx_shaft
        if abs(nx) > 1.0:
            continue
        ell = math.sqrt(max(0.0, 1.0 - nx * nx))
        y_bot = min(62, int(round(49.0 + 13.0 * ell)))
        for y in range(34, y_bot + 1):
            course = (y - 34) // 4
            is_mortar = ((y - 34) % 4 == 3) or (((x + course * 5) % 9) == 0)
            if y == y_bot:
                col = cv.c("kawara", 2 if nx < 0.1 else 1)
            elif y == y_bot - 1:
                col = cv.c("kawara", 3 if nx < 0.0 else 2)
            elif is_mortar:
                col = cv.c("stone", 2 if nx < 0.2 else 1)
            elif nx < -0.35:
                col = cv.c("stone", 6 if course % 2 == 0 else 5)
            elif nx < 0.25:
                col = cv.c("stone", 5 if course % 2 == 0 else 4)
            elif nx < 0.65:
                col = cv.c("stone", 3)
            else:
                col = cv.c("stone", 2)
            cv.put(x, y, col)

    # Glowing cyan Sheikah slit windows curved along the drum (x=19..22 & x=39..42)
    for wx in (20, 40):
        for wy in range(47, 54):
            cv.put(wx - 1, wy, cv.c("wood", 2))
            cv.put(wx, wy, cv.c("glass", 5 if wy < 51 else 4))
            cv.put(wx + 1, wy, cv.c("teal", 4))
            cv.put(wx + 2, wy, cv.c("wood", 1))

    # 2) Overhanging 3/4 Blue-Copper Observatory Dome & Sheikah Rune Collar (`w_crown = 60px`, x=2..61!)
    #    Overhangs the 48px drum by 60 - 48 = 12px >= 8px (`P7 radial_34`!),
    #    with equator at y_eq = 26 and front elliptical blue eave dipping to y = 44 (`eave_sag = 18px >= 12px`!).
    rx_dome = 29.5
    for y in range(6, 47):
        for x in range(2, 62):
            nx = (x - cx) / rx_dome
            if abs(nx) > 1.0:
                continue
            if y <= 27:
                ny = (27.0 - y) / 21.0
                r2 = nx * nx + ny * ny
                if r2 > 1.0:
                    continue
            else:
                ell_front = math.sqrt(max(0.0, 1.0 - nx * nx))
                y_rim = 27.0 + 17.5 * ell_front
                if y > int(round(y_rim)):
                    continue

            ell_front = math.sqrt(max(0.0, 1.0 - nx * nx))
            y_rim_px = int(round(27.0 + 17.5 * ell_front))

            # Bronze/Sheikah overhanging collar ring at y_rim_px - 2 .. y_rim_px
            dist_from_rim = y_rim_px - y
            if dist_from_rim == 0:
                col = cv.c("wood", 2)
            elif dist_from_rim == 1:
                if (x + 2) % 6 in (1, 2, 3):
                    col = cv.c("glass", 6 if nx < 0 else 5)
                else:
                    col = cv.c("cedar", 3 if nx < 0.2 else 2)
            elif dist_from_rim == 2:
                col = cv.c("cedar", 5 if nx < -0.1 else (4 if nx < 0.4 else 2))
            else:
                lon_scale = max(0.25, math.sqrt(max(0.05, 1.0 - ((27.0 - min(27, y)) / 22.0) ** 2)))
                lon = nx / lon_scale
                is_rib = any(abs(lon - rpos) < 0.055 for rpos in (-0.68, -0.22, 0.28, 0.72))
                is_seam = (y in (14, 21, 28, 35))
                if is_rib:
                    col = cv.c("cedar", 4 if nx < 0.1 else 2)
                elif is_seam:
                    col = cv.c("blue", 2 if nx < 0.2 else 1)
                else:
                    light = -0.65 * nx + 0.55 * ((28.0 - y) / 22.0)
                    if light > 0.48:
                        col = cv.c("blue", 5)
                    elif light > 0.18:
                        col = cv.c("blue", 4)
                    elif light > -0.15:
                        col = cv.c("blue", 3)
                    elif light > -0.42:
                        col = cv.c("blue", 2)
                    else:
                        col = cv.c("blue", 1)
            cv.put(x, y, col)

    # 3) Open Observatory Shutter Slit & Protruding Brass/Sheikah Telescope
    #    Pulled 4px inward & downward (lens center at (12, 10), upper-left rim at x>=9, y>=6 — NEVER clipped near y=0!)
    for t in range(14):
        sx = int(round(30 - t * 0.70))
        sy = int(round(27 - t * 0.70))
        cv.rect(sx - 3, sy - 2, sx + 3, sy + 2, cv.c("navy", 0))
    for t in range(19):
        bx = int(round(29 - t * 0.90))
        by = int(round(26 - t * 0.85))
        rad = 3 if t < 11 else 4
        is_brass_ring = (t in (0, 1, 8, 9, 16, 17, 18))
        for dy in range(-rad, rad + 1):
            for dx in range(-rad, rad + 1):
                if dx * dx + dy * dy <= rad * rad + 1:
                    shade = 5 if (dx + dy < -1) else (4 if (dx + dy <= 1) else 2)
                    ramp = "yellow" if is_brass_ring else "steel"
                    if ramp == "yellow":
                        shade = max(2, min(5, shade))
                    cv.put(bx + dx, by + dy, cv.c(ramp, shade))
    # 3/4 Elliptical Glowing Cyan Sheikah Telescope Objective Lens centered at (12, 10) (y_min = 7, x_min = 9!)
    for dy in range(-4, 5):
        for dx in range(-3, 4):
            r_lens = (dx / 3.35) ** 2 + (dy / 3.85) ** 2
            if r_lens <= 1.0:
                if r_lens >= 0.60:
                    cv.put(12 + dx, 10 + dy, cv.c("yellow", 5 if (dx + dy <= 0) else 3))
                elif dx <= 0 and dy <= 0:
                    cv.put(12 + dx, 10 + dy, cv.c("glass", 6))
                else:
                    cv.put(12 + dx, 10 + dy, cv.c("teal", 4))

    # 4) Iconic Ancient Blue-Flame Furnace Chimney rising on the East shoulder (x=48..58, y=3..30)
    _paint_staggered_limestone(cv, 49, 15, 57, 29, seed_shift=1)
    for y in range(15, 30):
        cv.put(56, y, cv.c("stone", 2))
        cv.put(57, y, cv.c("stone", 1))
    cv.rect(48, 12, 58, 14, cv.c("cedar", 3))
    cv.hline(48, 58, 12, cv.c("yellow", 4))
    cv.rect(50, 13, 56, 13, cv.c("navy", 0))
    flame_pixels = [
        (53, 3, "glass", 6),
        (52, 4, "glass", 6), (53, 4, "coolwhite", 5), (54, 4, "glass", 5),
        (51, 5, "glass", 5), (52, 5, "coolwhite", 5), (53, 5, "glass", 6), (54, 5, "blue", 5),
        (51, 6, "blue", 4), (52, 6, "glass", 6), (53, 6, "coolwhite", 5), (54, 6, "glass", 5), (55, 6, "blue", 4),
        (50, 7, "blue", 4), (51, 7, "glass", 5), (52, 7, "coolwhite", 5), (53, 7, "glass", 6), (54, 7, "teal", 5), (55, 7, "blue", 4),
        (50, 8, "blue", 3), (51, 8, "blue", 5), (52, 8, "glass", 6), (53, 8, "coolwhite", 5), (54, 8, "glass", 5), (55, 8, "blue", 4), (56, 8, "blue", 3),
        (50, 9, "blue", 3), (51, 9, "teal", 4), (52, 9, "glass", 6), (53, 9, "coolwhite", 5), (54, 9, "glass", 6), (55, 9, "teal", 4), (56, 9, "blue", 3),
        (50, 10, "blue", 3), (51, 10, "blue", 4), (52, 10, "glass", 5), (53, 10, "glass", 6), (54, 10, "glass", 5), (55, 10, "blue", 4), (56, 10, "blue", 2),
        (51, 11, "blue", 3), (52, 11, "teal", 4), (53, 11, "glass", 6), (54, 11, "teal", 4), (55, 11, "blue", 3),
        (51, 12, "blue", 4), (52, 12, "glass", 5), (53, 12, "coolwhite", 5), (54, 12, "glass", 5), (55, 12, "blue", 4),
    ]
    for fx, fy, fr, fi in flame_pixels:
        cv.put(fx, fy, cv.c(fr, fi))

    return cv.im


def build_porch_column(ramps: Ramps) -> Image.Image:
    """1x3 (16x48) load-bearing oak porch column (`P10` unbroken 44px shaft y=0..43, `C5` top & plinth contact)."""
    cv = PixCanvas(16, 48, ramps)
    # Top carved oak capital & diagonal corbel knee-braces (y=0..6, flaring x=2..13)
    cv.hline(2, 13, 0, cv.c("cedar", 4))
    cv.hline(2, 13, 1, cv.c("wood", 3))
    cv.hline(3, 12, 2, cv.c("wood", 2))
    for k in range(4):
        cv.put(3 + k, 3 + k, cv.c("cedar", 3))
        cv.put(12 - k, 3 + k, cv.c("wood", 2))

    # Continuous unbroken chamfered oak shaft x=6..9 across y=0..37
    for y in range(0, 38):
        cv.put(5, y, cv.c("wood", 2))
        cv.put(6, y, cv.c("cedar", 4 if y > 2 else 3))
        cv.put(7, y, cv.c("cedar", 3))
        cv.put(8, y, cv.c("wood", 3))
        cv.put(9, y, cv.c("wood", 2))
        cv.put(10, y, cv.c("wood", 1))
    # Iron collar band at y=18
    cv.hline(5, 10, 18, cv.c("steel", 3))

    # 3/4 Flared stone pedestal shoe (y=38..43, x=4..11) — sits directly on y=44..47 plinth/stair!
    cv.hline(5, 10, 38, cv.c("stone", 6))
    cv.hline(4, 11, 39, cv.c("stone", 5))
    cv.rect(4, 40, 11, 42, cv.c("stone", 4))
    cv.vline(4, 40, 42, cv.c("stone", 5))
    cv.vline(11, 40, 42, cv.c("stone", 2))
    cv.hline(4, 11, 43, cv.c("pavement", 2))
    # Note: y=44..47 intentionally transparent so `gy_bot + 1 = sy*16 + 44` lands on solid plinth/stair (`C5`)!
    return cv.im


def build_terrace_stair(ramps: Ramps) -> Image.Image:
    """4x1 (64x16) 3/4 overbite limestone steps symmetrically centered at x=11..52 (`P8` grounded, `C6` overbite)."""
    cv = PixCanvas(64, 16, ramps)
    # Central 30px stair treads (x=17..46, centered at 31.5 directly under grand_portal_oak's x=19..44 double doors!):
    # Top tread y=0..3 is bright sunlit limestone (L ~ 195 >> 62) so C6 threshold seam has ZERO dark trench!
    steps = [
        (0, 3, 6, 4),    # Top landing tread + riser
        (5, 8, 5, 3),    # Middle tread + riser
        (10, 13, 5, 2),  # Lower tread + riser
    ]
    for y_t0, y_t1, tread_idx, riser_idx in steps:
        for y in range(y_t0, y_t1):
            for x in range(17, 47):
                joint = ((x + y_t0 * 3) % 9 == 0)
                cv.put(x, y, cv.c("stone", (tread_idx - 1) if joint else tread_idx))
        for x in range(17, 47):
            cv.put(x, y_t1, cv.c("stone", riser_idx))
            if y_t1 + 1 < 14:
                cv.put(x, y_t1 + 1, cv.c("stone", max(2, riser_idx - 1)))

    # Symmetrical 6px carved stone cheek bollards on left (x=11..16) and right (x=47..52),
    # with crisp inner shadow edge & full y=0..15 vertical grounding (ZERO grass slits at y=13!)
    for is_left, (bx0, bx1) in ((True, (11, 16)), (False, (47, 52))):
        _paint_staggered_limestone(cv, bx0, 3, bx1, 13, seed_shift=1 if is_left else 3)
        # Sloped 3/4 balustrade coping & front newel cap
        cv.rect(bx0, 0, bx1, 2, cv.c("stone", 6 if is_left else 5))
        cv.hline(bx0, bx1, 3, cv.c("stone", 3))
        cv.rect(bx0 + 1, 5, bx1 - 1, 8, cv.c("stone", 5 if is_left else 4))
        cv.hline(bx0 + 1, bx1 - 1, 9, cv.c("stone", 3))
        # Crisp vertical cheek-wall shadow line separating bollards from stair treads
        inner_x = bx1 if is_left else bx0
        outer_x = bx0 if is_left else bx1
        cv.vline(inner_x, 1, 13, cv.c("stone", 2))
        cv.vline(outer_x, 1, 13, cv.c("stone", 4 if is_left else 2))

    # Grounded dark stone base & contact shadow across x=11..52, y=14..15 (`botLum <= 55 <= 95` -> P8!)
    for x in range(11, 53):
        cv.put(x, 14, cv.c("pavement", 2 if (17 <= x <= 46 and x % 8 != 0) else 1))
        cv.put(x, 15, cv.c("pavement", 0))
    return cv.im


# ---------------------------------------------------------------------------
# Catalog Definition: 21 Modular Parts + 4 Non-Boxy Hateno Buildings
# ---------------------------------------------------------------------------


PART_SPECS: list[dict[str, Any]] = [
    {"id": "roof_terra_l", "role": "roof_left", "projection": "hip_34", "w": 2, "h": 3, "fn": lambda R: build_roof_hip_left(R, "terra")},
    {"id": "roof_terra_mA", "role": "roof_mid", "w": 1, "h": 3, "fn": lambda R: build_roof_mid(R, "terra", 0)},
    {"id": "roof_terra_mB", "role": "roof_mid", "w": 1, "h": 3, "fn": lambda R: build_roof_mid(R, "terra", 1)},
    {"id": "roof_terra_r", "role": "roof_right", "projection": "hip_34", "w": 2, "h": 3, "fn": lambda R: build_roof_hip_right(R, "terra")},
    {"id": "roof_slate_l", "role": "roof_left", "projection": "hip_34", "w": 2, "h": 3, "fn": lambda R: build_roof_hip_left(R, "slate")},
    {"id": "roof_slate_m", "role": "roof_mid", "w": 1, "h": 3, "fn": lambda R: build_roof_mid(R, "slate", 0)},
    {"id": "roof_slate_r", "role": "roof_right", "projection": "hip_34", "w": 2, "h": 3, "fn": lambda R: build_roof_hip_right(R, "slate")},
    {"id": "gable_valley", "role": "gable_valley", "w": 3, "h": 1, "fn": build_gable_valley},
    {"id": "gable_slope", "role": "gable_slope", "w": 3, "h": 1, "fn": build_gable_slope},
    {"id": "gable_front", "role": "gable_front", "w": 3, "h": 2, "fn": build_gable_front},
    {"id": "wall_l", "role": "wall_left", "grounded": True, "w": 1, "h": 2, "fn": build_wall_left},
    {"id": "wall_mA", "role": "wall_mid", "grounded": True, "w": 1, "h": 2, "fn": build_wall_mid_window},
    {"id": "wall_mB", "role": "wall_mid", "grounded": True, "w": 1, "h": 2, "fn": build_wall_mid_timber},
    {"id": "wall_r", "role": "wall_right", "grounded": True, "w": 1, "h": 2, "fn": build_wall_right},
    {"id": "cottage_door_bay", "role": "portal", "grounded": True, "w": 3, "h": 2, "fn": build_cottage_door_bay},
    {"id": "grand_portal_oak", "role": "grand_portal", "grounded": True, "w": 4, "h": 3, "fn": build_grand_portal_oak},
    {"id": "shop_awning_bay", "role": "portal", "grounded": True, "w": 3, "h": 2, "fn": build_shop_awning_bay},
    {"id": "chimney_topdown", "role": "chimney_topdown", "w": 1, "h": 2, "fn": build_chimney_topdown},
    {"id": "lab_sheikah_dome_roof", "role": "tower_top", "projection": "radial_34", "w": 4, "h": 4, "fn": build_lab_sheikah_dome_roof},
    {"id": "porch_column", "role": "porch_column", "w": 1, "h": 3, "fn": build_porch_column},
    {"id": "terrace_stair", "role": "terrace_stair", "grounded": True, "w": 4, "h": 1, "fn": build_terrace_stair},
]


BUILDING_SPECS: list[dict[str, Any]] = [
    {
        "id": "hateno-ancient-lab",
        "name": "Hateno Ancient Tech Lab",
        "ko_name": "하테노 고대 연구소 (9×7)",
        "topology": "asymmetric_tower_l",
        "tier": "medium",
        "w": 9,
        "h": 7,
        "door": {"dx": 3, "dy": 5, "w": 2, "h": 1},
        "tags": ["hateno", "ancient-lab", "sheikah", "observatory", "building", "landmark"],
        "stamps": [
            # Left/center main workshop walls (y=4..5, x=0..5)
            {"part": "wall_l", "x": 0, "y": 4},
            {"part": "wall_mA", "x": 1, "y": 4},
            {"part": "wall_mB", "x": 2, "y": 4},
            {"part": "wall_mB", "x": 3, "y": 4},
            {"part": "wall_mB", "x": 4, "y": 4},
            {"part": "wall_mB", "x": 5, "y": 4},
            # Right projecting observatory wing 1F walls (x=6..8, y=5..6 — steps 1 tile south, cleanly clear of terrace_stair!)
            {"part": "wall_mA", "x": 6, "y": 5},
            {"part": "wall_mB", "x": 7, "y": 5},
            {"part": "wall_r", "x": 8, "y": 5},
            # Main workshop terracotta hip roof (x=0..5, y=1..3)
            {"part": "roof_terra_l", "x": 0, "y": 1},
            {"part": "roof_terra_mA", "x": 2, "y": 1},
            {"part": "roof_terra_mB", "x": 3, "y": 1},
            {"part": "roof_terra_mA", "x": 4, "y": 1},
            {"part": "roof_terra_mB", "x": 5, "y": 1},
            # Left workshop hearth chimney + timber gable wing (x=0..2)
            {"part": "chimney_topdown", "x": 1, "y": 0},
            {"part": "gable_valley", "x": 0, "y": 1},
            {"part": "gable_front", "x": 0, "y": 2},
            # Single unified slate-blue roof skirt beneath observatory drum (x=6..8, y=2..4 — ZERO double-stacked col 5 seam!)
            {"part": "roof_slate_m", "x": 6, "y": 2},
            {"part": "roof_slate_r", "x": 7, "y": 2},
            # Monumental arched oak entrance (x=2..5, y=3..5) + centered overbite stone entrance steps (x=2..5, y=6)
            {"part": "grand_portal_oak", "x": 2, "y": 3},
            {"part": "terrace_stair", "x": 2, "y": 6},
            # Iconic 3/4 Sheikah copper-blue observatory dome + telescope + glowing blue-flame chimney
            {"part": "lab_sheikah_dome_roof", "x": 5, "y": 0},
        ],
    },
    {
        "id": "hateno-inn-store",
        "name": "Hateno General Store & Inn",
        "ko_name": "하테노 잡화점·여관 복합관 (8×6)",
        "topology": "asymmetric_tower_l",
        "tier": "medium",
        "w": 8,
        "h": 6,
        "door": {"dx": 5, "dy": 5, "w": 2, "h": 1},
        "tags": ["hateno", "inn", "general-store", "village", "building"],
        "stamps": [
            # Recessed West wing bay (x=0, y=3..4 — leaves (0,5) open courtyard corner!)
            {"part": "wall_l", "x": 0, "y": 3},
            {"part": "wall_mB", "x": 1, "y": 3},
            {"part": "wall_mB", "x": 2, "y": 3},
            {"part": "wall_mB", "x": 3, "y": 3},
            # Continuous main terracotta hip roof across x=0..7, y=1..3 (sits 100% continuously under gable_valley with ZERO orphan tabs!)
            {"part": "roof_terra_l", "x": 0, "y": 1},
            {"part": "roof_terra_mA", "x": 2, "y": 1},
            {"part": "roof_terra_mB", "x": 3, "y": 1},
            {"part": "roof_terra_mA", "x": 4, "y": 1},
            {"part": "roof_terra_mB", "x": 5, "y": 1},
            {"part": "roof_terra_r", "x": 6, "y": 1},
            {"part": "chimney_topdown", "x": 4, "y": 0},
            # Projecting General Store cross-gable wing inset cleanly at x=1..3 (col 1..3)
            {"part": "gable_valley", "x": 1, "y": 1},
            {"part": "gable_front", "x": 1, "y": 2},
            {"part": "shop_awning_bay", "x": 1, "y": 4},
            # Right Inn Manor wing (x=4..7, y=3..5)
            {"part": "grand_portal_oak", "x": 4, "y": 3},
        ],
    },
    {
        "id": "hateno-dye-shop",
        "name": "Kochi Dye Shop",
        "ko_name": "코치 염색 공방 (6×6)",
        "topology": "asymmetric_tower_l",
        "tier": "small",
        "w": 6,
        "h": 6,
        "door": {"dx": 2, "dy": 5, "w": 1, "h": 1},
        "tags": ["hateno", "dye-shop", "craftsman", "slate-roof", "village", "building"],
        "stamps": [
            # Stepped rear-right dye-vat hearth wing (x=2..5, y=0..4, leaving (5,5) open ground!)
            {"part": "wall_mB", "x": 2, "y": 3},
            {"part": "wall_mB", "x": 3, "y": 3},
            {"part": "wall_mA", "x": 4, "y": 3},
            {"part": "wall_r", "x": 5, "y": 3},
            {"part": "roof_slate_l", "x": 2, "y": 0},
            {"part": "roof_slate_r", "x": 4, "y": 0},
            {"part": "chimney_topdown", "x": 4, "y": 0},
            # Front-left main Kochi Dye Shop storefront (x=0..4, y=1..5, leaving (0,0) & (1,0) sky!)
            {"part": "wall_l", "x": 0, "y": 4},
            {"part": "shop_awning_bay", "x": 1, "y": 4},
            {"part": "wall_r", "x": 4, "y": 4},
            {"part": "roof_slate_l", "x": 0, "y": 1},
            {"part": "roof_slate_m", "x": 2, "y": 1},
            {"part": "roof_slate_r", "x": 3, "y": 1},
        ],
    },
    {
        "id": "hateno-house",
        "name": "Hateno Two-Story House",
        "ko_name": "하테노 2층 박공 민가 (5×5)",
        "topology": "cruciform_portico",
        "tier": "small",
        "w": 5,
        "h": 5,
        "door": {"dx": 2, "dy": 4, "w": 1, "h": 1},
        "tags": ["hateno", "house", "cottage", "residence", "village", "building"],
        "stamps": [
            # Recessed side cottage wings (x=0..4, y=2..3, leaving (0,4) & (4,4) open garden corners!)
            {"part": "wall_l", "x": 0, "y": 2},
            {"part": "wall_mB", "x": 1, "y": 2},
            {"part": "wall_mB", "x": 2, "y": 2},
            {"part": "wall_mB", "x": 3, "y": 2},
            {"part": "wall_r", "x": 4, "y": 2},
            # Main 5-tile terracotta hip roof + hollow stone chimney (continuous underneath gable_valley!)
            {"part": "roof_terra_l", "x": 0, "y": 0},
            {"part": "roof_terra_mA", "x": 2, "y": 0},
            {"part": "roof_terra_r", "x": 3, "y": 0},
            {"part": "chimney_topdown", "x": 3, "y": 0},
            # Projecting central 2-story timber gable wing (x=1..3, y=0..4) with 18x26px hero-scale cottage_door_bay
            {"part": "gable_valley", "x": 1, "y": 0},
            {"part": "gable_front", "x": 1, "y": 1},
            {"part": "cottage_door_bay", "x": 1, "y": 3},
        ],
    },
]


# ---------------------------------------------------------------------------
# 16x16 Tile-Hash Deduplication Analyzer & QA Sheet Renderer
# ---------------------------------------------------------------------------


def compute_tile_dedup_stats(assembled_images: dict[str, Image.Image]) -> dict[str, Any]:
    total_grid_cells = 0
    non_empty_cells = 0
    unique_hashes: set[str] = set()
    per_building: dict[str, dict[str, int]] = {}

    for slug, im in assembled_images.items():
        tw, th = im.width // TILE, im.height // TILE
        b_total = tw * th
        b_non_empty = 0
        b_unique: set[str] = set()
        arr = np.asarray(im)
        for ty in range(th):
            for tx in range(tw):
                cell = arr[ty * TILE : (ty + 1) * TILE, tx * TILE : (tx + 1) * TILE]
                total_grid_cells += 1
                if not cell[:, :, 3].any():
                    continue
                non_empty_cells += 1
                b_non_empty += 1
                h = hashlib.sha256(cell.tobytes()).hexdigest()
                unique_hashes.add(h)
                b_unique.add(h)
        per_building[slug] = {
            "grid_cells": b_total,
            "non_empty_cells": b_non_empty,
            "unique_tiles": len(b_unique),
        }

    saved = non_empty_cells - len(unique_hashes)
    pct = (saved / max(1, non_empty_cells)) * 100.0
    return {
        "total_grid_cells": total_grid_cells,
        "non_empty_cells": non_empty_cells,
        "unique_16x16_tiles": len(unique_hashes),
        "dedup_saved_tiles": saved,
        "dedup_ratio_pct": round(pct, 1),
        "per_building": per_building,
    }


def extract_hero_24x32() -> Image.Image:
    """Extract front-facing idle 24x32 hero sprite from FantasyPeople1.png."""
    sheet = Image.open(CHARSET_PATH).convert("RGBA")
    # Standard RM2000 charset: 4x2 characters, each block 3x4 frames of 24x32; middle col (x=24..48), row 2 (down, y=64..96)
    hero = sheet.crop((24, 64, 48, 96))
    if not np.asarray(hero)[:, :, 3].any():
        hero = sheet.crop((24, 0, 48, 32))
    return hero


def _make_meadow_scene_1x(
    ramps: Ramps,
    assembled_images: dict[str, Image.Image],
) -> Image.Image:
    """Compose a rich 1x Hateno Village & Ancient Tech Lab hillside street diorama (464x256px)."""
    W, H = 464, 256
    scene = Image.new("RGBA", (W, H), ramps["lawn"][2])
    px = scene.load()

    # 1) Lush Hateno alpine meadow grass + elevated Ancient Tech Lab stone terrace on upper-right
    for y in range(H):
        for x in range(W):
            n = ((x * 37 + y * 59 + (x // 8) * 13) & 0xFF)
            if n % 11 == 0:
                col = ramps["lawn"][3]
            elif n % 17 == 0:
                col = ramps["lawn"][1]
            elif n % 29 == 0:
                col = ramps["foliage"][4]
            else:
                col = ramps["lawn"][2]
            px[x, y] = col

    # Winding warm cobblestone & earth village street (y=130..162 across village, curving up to lab!)
    def paint_road_rect(x0: int, y0: int, x1: int, y1: int, cobble: bool = False) -> None:
        for yy in range(max(0, y0), min(H, y1)):
            for xx in range(max(0, x0), min(W, x1)):
                edge = (yy in (y0, y1 - 1) or xx in (x0, x1 - 1))
                hv = ((xx * 19 + yy * 31) & 0xFF)
                if edge:
                    px[xx, yy] = ramps["earth"][1]
                elif cobble and ((xx // 4 + yy // 3) % 3 == 0) and hv % 4 != 0:
                    px[xx, yy] = ramps["stone"][4 if hv % 2 == 0 else 3]
                else:
                    px[xx, yy] = ramps["earth"][3 if hv % 5 != 0 else 4]

    # Upper plateau stone terrace under Ancient Tech Lab (x=284..454, y=16..148)
    for yy in range(126, 148):
        for xx in range(284, 454):
            if yy >= 142:
                # Retaining stone cliff lip
                px[xx, yy] = ramps["pavement"][1 if yy == 147 else 2]
            else:
                px[xx, yy] = ramps["lawn"][3 if (xx + yy) % 7 == 0 else 2]
    paint_road_rect(342, 124, 394, 168, cobble=True)  # Approach path centered on lab steps (x=368)
    paint_road_rect(14, 152, 444, 180, cobble=True)   # Main Hateno Village High Street
    paint_road_rect(52, 140, 150, 156, cobble=True)   # Store & Inn courtyard approach
    paint_road_rect(204, 214, 344, 238, cobble=False) # Lower cottage lane

    # Optional real Wild-Frontier Hateno props if present on disk
    prop_placements = [
        (REPO_ROOT / "tiledata/wild-frontier/props/ruins/wooden-windmill-tower.png", 164, 38),
        (REPO_ROOT / "tiledata/wild-frontier/props/nature/hyrule-apple-tree.png", 6, 42),
        (REPO_ROOT / "tiledata/wild-frontier/props/nature/oak-tree-sm.png", 422, 164),
        (REPO_ROOT / "tiledata/wild-frontier/props/sheikah/blue-flame-brazier-lit.png", 296, 108),
        (REPO_ROOT / "tiledata/wild-frontier/props/camp/road-waypost.png", 316, 136),
    ]
    for ppath, px0, py0 in prop_placements:
        if ppath.is_file():
            pim = Image.open(ppath).convert("RGBA")
            scene.alpha_composite(pim, (px0, py0))

    # Stamp all 4 modularly assembled Hateno buildings in depth-sorted Y order!
    placements = [
        ("hateno-ancient-lab", 304, 16),   # 144x112 on upper eastern observatory hill
        ("hateno-inn-store", 28, 56),      # 128x96 on northwest village plaza
        ("hateno-dye-shop", 184, 56),      # 96x96 beside windmill on main street
        ("hateno-house", 224, 142),        # 80x80 on lower south lane
    ]
    placements.sort(key=lambda item: item[2] + assembled_images[item[0]].height)

    hero = extract_hero_24x32()
    sheet = Image.open(CHARSET_PATH).convert("RGBA")
    villager = sheet.crop((24 + 72, 64, 48 + 72, 96))

    # Composite buildings & characters sorted by foot Y
    draw_ables: list[tuple[int, Image.Image, int, int]] = []
    for slug, bx, by in placements:
        bim = assembled_images[slug]
        draw_ables.append((by + bim.height, bim, bx, by))
    draw_ables.append((144 + 32, hero, 198, 144))
    if np.asarray(villager)[:, :, 3].any():
        draw_ables.append((130 + 32, villager, 356, 130))

    draw_ables.sort(key=lambda t: t[0])
    for _, spr, sx, sy in draw_ables:
        scene.alpha_composite(spr, (sx, sy))

    return scene


def render_qa_sheet(
    ramps: Ramps,
    part_images: dict[str, Image.Image],
    assembled_images: dict[str, Image.Image],
    dedup_stats: dict[str, Any],
) -> None:
    """Render 3x Modular Parts Catalog + 2x In-World Hateno Street Scene QA Sheet."""
    QA_SHEET_PATH.parent.mkdir(parents=True, exist_ok=True)
    font = ImageFont.load_default()

    bg_col = (24, 22, 36, 255)
    card_col = (36, 34, 52, 255)
    border_col = (74, 72, 98, 255)
    checker_a = (44, 42, 62, 255)
    checker_b = (54, 52, 74, 255)
    txt_main = (244, 236, 216, 255)
    txt_muted = (172, 176, 198, 255)
    txt_cyan = (134, 216, 232, 255)

    # Top Section: 3x Modular Parts Grid (7 columns x 3 rows = 21 parts)
    COLS = 7
    CELL_W, CELL_H = 220, 232
    PAD = 20
    SHEET_W = PAD * 2 + COLS * CELL_W + (COLS - 1) * 10  # 1640px

    rows_parts = math.ceil(len(PART_SPECS) / COLS)
    parts_sec_h = 74 + rows_parts * (CELL_H + 10)

    # Bottom Section: 2x In-World Hateno Village & Ancient Tech Lab Scene + 2x Individual Building Strip
    scene_1x = _make_meadow_scene_1x(ramps, assembled_images)
    scene_2x = scene_1x.resize((scene_1x.width * 2, scene_1x.height * 2), Image.NEAREST)  # 928 x 512

    SHEET_H = parts_sec_h + 64 + scene_2x.height + 36
    sheet = Image.new("RGBA", (SHEET_W, SHEET_H), bg_col)
    dr = ImageDraw.Draw(sheet)

    # Title Banner
    dr.text(
        (PAD, 16),
        "WILD-FRONTIER W3-B2: HATENO VILLAGE & ANCIENT TECH LAB MODULAR KIT (building-gen)",
        fill=txt_main,
        font=font,
    )
    dr.text(
        (PAD, 36),
        f"Palette: fable-city.json LOCKED (pv=0, av=0, #000000=0px)  |  Parts: {len(PART_SPECS)} (3x Zoom)  |  "
        f"Buildings: 4 Non-Boxy (2x In-World)  |  16x16 Dedup: {dedup_stats['non_empty_cells']} -> "
        f"{dedup_stats['unique_16x16_tiles']} unique tiles (-{dedup_stats['dedup_ratio_pct']}%)",
        fill=txt_cyan,
        font=font,
    )

    # Render 3x Parts Cards
    for idx, pspec in enumerate(PART_SPECS):
        pid = pspec["id"]
        pim = part_images[pid]
        col_i = idx % COLS
        row_i = idx // COLS
        cx0 = PAD + col_i * (CELL_W + 10)
        cy0 = 66 + row_i * (CELL_H + 10)
        dr.rectangle([cx0, cy0, cx0 + CELL_W, cy0 + CELL_H], fill=card_col, outline=border_col)

        # 3x scaled part over 16px-equivalent (48px) checkerboard
        p3 = pim.resize((pim.width * 3, pim.height * 3), Image.NEAREST)
        px_box_x = cx0 + (CELL_W - p3.width) // 2
        px_box_y = cy0 + 28 + (CELL_H - 56 - p3.height) // 2

        for ty in range(0, p3.height, 24):
            for tx in range(0, p3.width, 24):
                cc = checker_a if ((tx // 24 + ty // 24) % 2 == 0) else checker_b
                dr.rectangle(
                    [px_box_x + tx, px_box_y + ty, px_box_x + min(p3.width, tx + 24) - 1, px_box_y + min(p3.height, ty + 24) - 1],
                    fill=cc,
                )
        # Draw subtle 16px modular tile grid lines (every 48px at 3x)
        sheet.alpha_composite(p3, (px_box_x, px_box_y))
        for gx in range(0, p3.width + 1, 48):
            dr.line([(px_box_x + gx, px_box_y), (px_box_x + gx, px_box_y + p3.height)], fill=(255, 255, 255, 38))
        for gy in range(0, p3.height + 1, 48):
            dr.line([(px_box_x, px_box_y + gy), (px_box_x + p3.width, px_box_y + gy)], fill=(255, 255, 255, 38))

        dr.text((cx0 + 8, cy0 + 7), f"{pid}", fill=txt_main, font=font)
        dr.text(
            (cx0 + 8, cy0 + CELL_H - 20),
            f"{pspec['w']}x{pspec['h']} ({pim.width}x{pim.height}px) [{pspec['role']}]",
            fill=txt_muted,
            font=font,
        )

    # Bottom Left: 2x In-World Hateno Street Scene (928x512)
    sec2_y = parts_sec_h + 18
    dr.text(
        (PAD, sec2_y),
        "2x IN-WORLD HATENO VILLAGE & ANCIENT TECH LAB STREET SCENE (with 24x32 Hero FantasyPeople1.png)",
        fill=txt_main,
        font=font,
    )
    scene_x = PAD
    scene_y = sec2_y + 24
    dr.rectangle(
        [scene_x - 2, scene_y - 2, scene_x + scene_2x.width + 2, scene_y + scene_2x.height + 2],
        outline=border_col,
        width=2,
    )
    sheet.alpha_composite(scene_2x, (scene_x, scene_y))

    # Bottom Right: 2x Assembled Spec & Tile-Dedup Summary Panel alongside 2x Hero Scale Reference
    panel_x = scene_x + scene_2x.width + 20
    panel_w = SHEET_W - PAD - panel_x
    dr.rectangle(
        [panel_x, scene_y, panel_x + panel_w, scene_y + scene_2x.height],
        fill=card_col,
        outline=border_col,
    )
    dr.text((panel_x + 14, scene_y + 12), "MODULAR ASSEMBLED BUILDINGS & DEDUP REPORT", fill=txt_cyan, font=font)

    hero_2x = extract_hero_24x32().resize((48, 64), Image.NEAREST)
    sheet.alpha_composite(hero_2x, (panel_x + panel_w - 64, scene_y + 8))
    dr.text((panel_x + panel_w - 86, scene_y + 74), "Hero 24x32 (2x)", fill=txt_muted, font=font)
    dr.text(
        (panel_x + 14, scene_y + 32),
        f"Total cells: {dedup_stats['total_grid_cells']} | Non-empty: {dedup_stats['non_empty_cells']} -> "
        f"Unique 16x16: {dedup_stats['unique_16x16_tiles']} (-{dedup_stats['dedup_ratio_pct']}%)",
        fill=txt_muted,
        font=font,
    )

    # 2x2 grid of 1x assembled building cards inside the summary panel (all 4 buildings shown!)
    sub_w = (panel_w - 36) // 2
    sub_h = 196
    for bi, bspec in enumerate(BUILDING_SPECS):
        slug = bspec["id"]
        bim = assembled_images[slug]
        st = dedup_stats["per_building"][slug]
        d = bspec["door"]
        gx_i = bi % 2
        gy_i = bi // 2
        bx0 = panel_x + 12 + gx_i * (sub_w + 12)
        by0 = scene_y + 94 + gy_i * (sub_h + 12)
        dr.rectangle([bx0, by0, bx0 + sub_w, by0 + sub_h], fill=(28, 26, 42, 255), outline=border_col)
        dr.text((bx0 + 8, by0 + 8), f"{slug}.png", fill=txt_main, font=font)
        dr.text(
            (bx0 + 8, by0 + 24),
            f"{bim.width}x{bim.height} ({bspec['w']}x{bspec['h']}t) door={[d['dx'], d['dy'], d['w']]}",
            fill=txt_cyan,
            font=font,
        )
        dr.text(
            (bx0 + 8, by0 + 40),
            f"occupied={st['non_empty_cells']}/{st['grid_cells']} | uniq16={st['unique_tiles']}",
            fill=txt_muted,
            font=font,
        )
        thumb_x = bx0 + (sub_w - bim.width) // 2
        thumb_y = by0 + 58 + (sub_h - 66 - bim.height) // 2
        dr.rectangle(
            [thumb_x - 2, thumb_y - 2, thumb_x + bim.width + 2, thumb_y + bim.height + 2],
            fill=checker_a,
            outline=border_col,
        )
        sheet.alpha_composite(bim, (thumb_x, thumb_y))

    sheet.save(QA_SHEET_PATH)


# ---------------------------------------------------------------------------
# Main Execution & Strict Gate Verification
# ---------------------------------------------------------------------------


def main() -> int:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    ASSEMBLED_DIR.mkdir(parents=True, exist_ok=True)

    ramps = load_ramps(PALETTE_PATH)
    ogv2_palette = load_ogv2_palette(PALETTE_PATH)
    bgen_palette = load_bgen_palette(PALETTE_PATH)

    part_defs_by_id: dict[str, dict[str, Any]] = {}
    part_defs_list: list[dict[str, Any]] = []
    part_images: dict[str, Image.Image] = {}

    print("=== [1/4] Authoring & Verifying Modular Hateno Parts ===")
    for pspec in PART_SPECS:
        pid = pspec["id"]
        im = pspec["fn"](ramps)
        out_png = PARTS_DIR / f"{pid}.png"
        im.save(out_png)

        # 1) Strict objectgen_v2 palette verification (pv=0, av=0, #000000=0px)
        vrep = verify_sprite(out_png, ogv2_palette)
        if not vrep.ok or vrep.palette_violations or vrep.alpha_violations or vrep.pure_black_pixels:
            raise RuntimeError(
                f"Part {pid} failed objectgen_v2.verify_sprite: "
                f"pv={vrep.palette_violations}, av={vrep.alpha_violations}, "
                f"black={vrep.pure_black_pixels}, errs={vrep.errors}"
            )

        pdef = {k: v for k, v in pspec.items() if k != "fn"}
        pdef["file"] = f"{pid}.png"
        part_defs_by_id[pid] = pdef
        part_defs_list.append(pdef)
        part_images[pid] = im
        print(
            f"  [PASS] parts/{pid}.png ({im.width}x{im.height}px, {pspec['w']}x{pspec['h']}t, "
            f"role={pspec['role']}) pv=0 av=0 black=0"
        )

    # 2) Strict building-gen P1~P10 part role gates
    p_errs, p_warns = verify_parts_collection(part_defs_list, PARTS_DIR, bgen_palette)
    if p_errs:
        for e in p_errs:
            print(f"  [GATE ERROR] {e}", file=sys.stderr)
        raise RuntimeError(f"building-gen part gates failed with {len(p_errs)} error(s)")
    print(f"  [PASS] All {len(PART_SPECS)} parts passed building-gen P1~P10 gates (0 errors, {len(p_warns)} warnings)")

    print("\n=== [2/4] Assembling & Verifying 4 Non-Boxy Hateno Buildings (16px Grid) ===")
    assembled_images: dict[str, Image.Image] = {}
    manifest_entries: list[dict[str, Any]] = []

    for bspec in BUILDING_SPECS:
        slug = bspec["id"]
        comp, c_errs = assemble_compound(bspec, part_defs_by_id, part_images)
        if c_errs:
            for e in c_errs:
                print(f"  [COMPOUND ERROR] {e}", file=sys.stderr)
            raise RuntimeError(f"Compound {slug} failed building-gen C1~C8 gates: {c_errs}")

        out_png = ASSEMBLED_DIR / f"{slug}.png"
        comp.image.save(out_png)

        vrep = verify_sprite(out_png, ogv2_palette)
        if not vrep.ok or vrep.palette_violations or vrep.alpha_violations or vrep.pure_black_pixels:
            raise RuntimeError(
                f"Assembled {slug} failed objectgen_v2.verify_sprite: "
                f"pv={vrep.palette_violations}, av={vrep.alpha_violations}, "
                f"black={vrep.pure_black_pixels}, errs={vrep.errors}"
            )

        assembled_images[slug] = comp.image
        d = bspec["door"]
        manifest_entries.append(
            {
                "slug": slug,
                "name": bspec["name"],
                "width": bspec["w"],
                "height": bspec["h"],
                "door": [d["dx"], d["dy"], d["w"]],
                "tags": bspec["tags"],
            }
        )
        print(
            f"  [PASS] assembled/{slug}.png ({comp.image.width}x{comp.image.height}px, "
            f"{comp.width}x{comp.height}t, open_ratio={comp.open_cell_ratio:.2f}, "
            f"door={[d['dx'], d['dy'], d['w']]}) pv=0 av=0 black=0 C1~C8=OK"
        )

    MANIFEST_PATH.write_text(json.dumps(manifest_entries, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"  [WROTE] {MANIFEST_PATH}")

    print("\n=== [3/4] 16x16 Tile-Hash Deduplication Report ===")
    dedup = compute_tile_dedup_stats(assembled_images)
    print(
        f"  Total grid cells:     {dedup['total_grid_cells']}\n"
        f"  Non-empty 16x16 cells:{dedup['non_empty_cells']}\n"
        f"  Unique 16x16 tiles:   {dedup['unique_16x16_tiles']}\n"
        f"  Deduplicated savings: -{dedup['dedup_saved_tiles']} tiles (-{dedup['dedup_ratio_pct']}%)"
    )

    print("\n=== [4/4] Rendering 3x Parts + 2x In-World Hateno QA Sheet ===")
    render_qa_sheet(ramps, part_images, assembled_images, dedup)
    print(f"  [WROTE] {QA_SHEET_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
