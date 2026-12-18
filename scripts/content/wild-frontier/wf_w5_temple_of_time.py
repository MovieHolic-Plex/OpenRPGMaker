#!/usr/bin/env python3
"""Wild-Frontier Wave 5 — Batch 2: Temple of Time & Sacred Ruins Modular `building-gen` Kit.

Authors 22 reusable 16px-grid 3/4 modular architectural parts
(`tiledata/wild-frontier/buildings/temple-of-time/parts/`) in weathered warm cream Gothic
limestone ashlar, moss-draped blue-slate roofs, trailing emerald ivy, stained-glass rose &
lancet windows, gilded Triforce-inspired solar reliefs, mossy cloister arches, and a suspended
antique bronze sanctuary bell, then composites 4 monumental non-boxy sacred structures
(`tiledata/wild-frontier/buildings/temple-of-time/assembled/` + `manifest.json`) strictly on the
16px tile grid (`unique_tiles_16x16 <= 115`).

100% locked to `harness/object-gen-v2/palettes/fable-city.json` (`pv=0, av=0, #000000=0px`,
binary alpha `0|255`) and verified against `objectgen_v2.palette.verify_sprite`,
`building_gen` gates (`P1~P10` & `C1~C8`), and every Wave 4 VQA invariant:
  - 100% Grounded Bottom Row (`y_bot == H - 1`) across every single column (0 floating piers)
  - Clean Upper-Over-Lower Roof Overlap with 3px SE ramp-preserved cast shadow (`slits == 0`)
  - Zero Canvas Edge Clipping (`[1..W-2, 1..H-1]`)
  - Hero 24x32 Scale (`>= 22x28px` clear dark interior doorway opening + 24x32 Hero on QA sheet)
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from collections import deque
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFont

WORKSPACE = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
OGV2_ROOT = WORKSPACE / "harness" / "object-gen-v2"
BGEN_ROOT = WORKSPACE / "harness" / "building-gen"
for p in (OGV2_ROOT, BGEN_ROOT):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from objectgen_v2.palette import load_palette as load_ogv2_palette, verify_sprite  # noqa: E402
from building_gen.palette import load_palette as load_bgen_palette, luminance_map  # noqa: E402
from building_gen.gates import verify_parts_collection  # noqa: E402
from building_gen.assemble import assemble_compound, _expand_macro  # noqa: E402

PALETTE_PATH = OGV2_ROOT / "palettes" / "fable-city.json"
CHARSET_PATH = WORKSPACE / "public" / "assets" / "generated" / "charsets" / "FantasyPeople1.png"
TERRAIN_DIR = WORKSPACE / "tiledata" / "wild-frontier" / "terrain"
MASTERS_DIR = WORKSPACE / "tiledata" / "wild-frontier" / "masters64"

KIT_DIR = WORKSPACE / "tiledata" / "wild-frontier" / "buildings" / "temple-of-time"
PARTS_DIR = KIT_DIR / "parts"
ASSEMBLED_DIR = KIT_DIR / "assembled"
MANIFEST_PATH = KIT_DIR / "manifest.json"

QA_SHEET_PATH = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "404f29b3a6136bda535a7d3105eccd57b210560a9a3ef0697abf9fa54f228d5a/"
    "antigravity-acp/brain/a0cc1e82-2945-48d4-9da3-6687ce538a38/"
    "scratch/wild_frontier_w5_vqa/w5_b2_temple_of_time_4x.png"
)

RGBA = tuple[int, int, int, int]
Ramps = dict[str, list[RGBA]]
CLEAR: RGBA = (0, 0, 0, 0)
T = 16


def load_ramps(path: Path = PALETTE_PATH) -> Ramps:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: Ramps = {}
    for name, hexes in raw.items():
        cols: list[RGBA] = []
        for hx in hexes:
            s = hx.lstrip("#")
            rgb = (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))
            if rgb == (0, 0, 0):
                raise ValueError(f"Pure black forbidden in ramp {name}")
            cols.append((*rgb, 255))
        ramps[name] = cols
    return ramps


class PixCanvas:
    """Strict palette-locked binary-alpha pixel canvas."""

    def __init__(self, w: int, h: int, ramps: Ramps) -> None:
        self.w = w
        self.h = h
        self.R = ramps
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.R[ramp]
        return arr[max(0, min(len(arr) - 1, idx))]

    def put(self, x: int, y: int, col: RGBA | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = CLEAR if col is None else col

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.put(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.put(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.put(x, y, col)


def _hash2d(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


# ===========================================================================
# SHARED TEMPLE OF TIME GOTHIC LIMESTONE, SLATE, MOSS & SOLAR RELIEF PAINTERS
# ===========================================================================


def _paint_limestone_ashlar(
    cv: PixCanvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    seed: int = 0,
    shade_bias: int = 0,
    moss_density: int = 38,
) -> None:
    """Weathered warm cream-ivory & grey Gothic limestone ashlar (zero dark0 ink grid!)."""
    patterns = [
        (0, [7, 9, 6, 10]),
        (4, [9, 7, 10, 6]),
        (2, [6, 10, 8, 8]),
        (5, [10, 6, 9, 7]),
    ]
    cy = y0
    c_idx = 0
    while cy <= y1:
        ch = 5 if (c_idx % 2 == 0) else 4
        ry_end = min(y1, cy + ch - 1)
        off, widths = patterns[(c_idx + seed) % len(patterns)]
        for y in range(cy, ry_end + 1):
            is_top = (y == cy)
            is_mortar_h = (y == ry_end and y < y1)
            for x in range(x0, x1 + 1):
                # Compute irregular block seam without fixed ink lines
                pos = (x + off) % 32
                acc = 0
                b_id = 0
                is_mortar_v = False
                for wi, bw in enumerate(widths):
                    if pos < acc + bw:
                        b_id = wi
                        is_mortar_v = (pos == acc + bw - 1)
                        break
                    acc += bw

                bh = _hash2d(b_id + (x + off) // 32 * 5, c_idx, 17 + seed)
                ph = _hash2d(x, y, 73 + seed)
                use_cream = (bh % 3 != 0)

                if is_mortar_h or is_mortar_v:
                    # Weathered stone joint or creeping olive moss in mortar crevice
                    if ph < moss_density:
                        col = cv.c("moss", 2 if is_mortar_h else 3)
                    else:
                        lv = max(1, min(5, 2 + shade_bias))
                        col = cv.c("stone", lv) if use_cream else cv.c("flagstone", lv)
                elif is_top:
                    lv = max(2, min(6, (5 if (bh & 1) else 4) + shade_bias))
                    col = cv.c("cream", lv) if use_cream else cv.c("stone", lv)
                else:
                    base_lv = 4 if (bh % 4 != 0) else 3
                    if ph > 224:
                        base_lv += 1
                    elif ph < 22:
                        base_lv -= 1
                    lv = max(1, min(6, base_lv + shade_bias))
                    if ph < (moss_density // 3) and y > y0 + 3:
                        col = cv.c("moss", 3 if (ph & 1) else 2)
                    else:
                        col = cv.c("cream", lv) if use_cream else cv.c("stone", lv)
                cv.put(x, y, col)
        cy += ch
        c_idx += 1


def _paint_emerald_ivy(
    cv: PixCanvas,
    cx: int,
    y_top: int,
    y_bot: int,
    *,
    spread: int = 3,
    seed: int = 0,
) -> None:
    """Trailing emerald ivy & olive moss vine cascading down weathered gothic stonework."""
    for y in range(y_top, y_bot + 1):
        sway = int(round(math.sin((y + seed) * 0.45) * 1.4))
        vx = cx + sway
        progress = (y - y_top) / max(1, y_bot - y_top)
        half_w = max(1, int(round(spread * (1.0 - 0.55 * progress))))
        for dx in range(-half_w, half_w + 1):
            x = vx + dx
            h = _hash2d(x, y, 131 + seed)
            if abs(dx) == half_w and (h & 1) == 0:
                continue
            if dx < 0 or (dx == 0 and y % 3 == 0):
                col = cv.c("foliage", 5 if h > 150 else 4)
            elif dx == 0:
                col = cv.c("foliage", 3) if (h & 1) else cv.c("moss", 3)
            else:
                col = cv.c("foliage", 2 if h > 90 else 1)
            cv.put(x, y, col)


def _paint_plinth_molding_2px(cv: PixCanvas, x0: int, x1: int, y_bot: int) -> None:
    """Dark weathered mossy granite P8 plinth base (`botLum <= 70 <= 95`)."""
    for x in range(x0, x1 + 1):
        h = _hash2d(x, y_bot, 99)
        if h < 54:
            cv.put(x, y_bot - 1, cv.c("moss", 1))
        else:
            cv.put(x, y_bot - 1, cv.c("pavement", 1 if (x % 6 != 0) else 2))
        cv.put(x, y_bot, cv.c("stone", 0) if (x % 5 != 0) else cv.c("pavement", 0))


def _gothic_slate_pixel(
    cv: PixCanvas,
    gx: int,
    y: int,
    *,
    variant: int = 0,
    shade_bias: int = 0,
) -> RGBA:
    """Moss-draped weathered blue-slate gothic roof tile (`y=7..26`, zero dark0 grid!)."""
    rel_y = y - 7
    course = rel_y // 5
    ry = rel_y % 5
    # 4px staggered pointed-slate rhythm (divides 16px cleanly for P3 seamless horizontal tiling!)
    shift = (course * 2) % 4
    rx = (gx + shift) % 4
    h = _hash2d(gx % 16, course, 53 + variant * 37)

    # Variant B features a carved cream-limestone gothic roof rib down gx=7..8 + lush moss cluster
    if variant == 1 and (gx % 16) in (7, 8):
        is_left = ((gx % 16) == 7)
        if rel_y in (4, 11, 17):
            return cv.c("moss", 4 if is_left else 2)
        return cv.c("cream", 5) if is_left else cv.c("stone", 3)

    # Organic weathered moss & lichen patches draped across upper/lower slate courses
    moss_hit = (
        (variant == 0 and ((course == 0 and (gx % 16) in (2, 3, 4)) or (course == 3 and (gx % 16) in (11, 12, 13))))
        or (variant == 1 and ((course in (1, 2) and (gx % 16) in (1, 2, 3, 12, 13)) or (course == 3 and (gx % 16) in (4, 5, 10, 11))))
    )
    if moss_hit and (ry in (1, 2, 3) or h > 110):
        mlv = 4 if (ry <= 1 and rx in (0, 1)) else (3 if ry <= 2 else 2)
        mlv = max(1, min(5, mlv + shade_bias))
        return cv.c("moss", mlv) if (h & 1) else cv.c("foliage", max(2, min(5, mlv)))

    upper_sun = 1 if rel_y < 8 else 0
    if ry == 0:
        # Soft slate course overlap shadow (kawara[2]/tile[2], NEVER dark0!)
        lv = max(1, min(6, 2 + shade_bias))
        return cv.c("kawara", lv) if (course & 1) == 0 else cv.c("tile", lv)
    if ry == 1:
        lv = max(2, min(6, (5 if rx in (1, 2) else 4) + upper_sun + shade_bias))
        return cv.c("kawara", lv) if rx != 0 else cv.c("tile", max(1, lv - 1))
    if ry in (2, 3):
        if rx == 0:
            return cv.c("ibushi", max(1, min(6, 2 + shade_bias)))
        base = 4 if (ry == 2 or h > 165) else 3
        lv = max(1, min(6, base + upper_sun + shade_bias))
        return cv.c("kawara", lv) if (h % 3 != 0) else cv.c("tile", min(5, lv))
    # ry == 4: Weathered chamfered slate tip
    lv = max(1, min(6, (4 if rx in (1, 2) else 2) + shade_bias))
    return cv.c("kawara", lv)


def _paint_gothic_ridge(cv: PixCanvas, x0: int, x1: int, y_top: int = 2, variant: int = 0) -> None:
    """Weathered warm cream-limestone gothic crocket ridge cresting (`y=2..6`) with mossy joints."""
    for x in range(x0, x1 + 1):
        lx = (x + variant * 2) % 4
        is_crocket = lx in (1, 2)
        mossy = (_hash2d(x % 16, variant, 211) < 55)
        if is_crocket:
            cv.put(x, y_top, cv.c("moss", 4) if mossy else cv.c("cream", 6))
            cv.put(x, y_top + 1, cv.c("cream", 5))
        else:
            cv.put(x, y_top, Clear_or := cv.c("stone", 4))
            cv.put(x, y_top + 1, cv.c("moss", 3) if mossy else cv.c("cream", 4))
        cv.put(x, y_top + 2, cv.c("cream", 4) if is_crocket else cv.c("stone", 3))
        cv.put(x, y_top + 3, cv.c("yellow", 4) if (x % 8 in (3, 4)) else cv.c("stone", 3))
        cv.put(x, y_top + 4, cv.c("kawara", 2))


def _paint_gothic_eave_cornice(cv: PixCanvas, x0: int, x1: int, y_fascia: int = 27, ivy_seed: int = -1) -> None:
    """Carved warm cream-limestone gothic dentil eave cornice (`y=27..30`) + solid dark beam (`y=31`)."""
    for x in range(x0, x1 + 1):
        dentil = (x % 4 in (1, 2))
        cv.put(x, y_fascia, cv.c("cream", 6) if dentil else cv.c("cream", 5))
        cv.put(x, y_fascia + 1, cv.c("cream", 4) if dentil else cv.c("stone", 4))
        cv.put(x, y_fascia + 2, cv.c("cream", 5) if dentil else cv.c("stone", 2))
        cv.put(x, y_fascia + 3, cv.c("stone", 3) if dentil else cv.c("pavement", 1))
        # Continuous 100% opaque under-eave shadow molding on y=31
        cv.put(x, y_fascia + 4, cv.c("pavement", 1) if dentil else cv.c("stone", 1))
    if ivy_seed >= 0:
        for ix in (3, 12):
            if x0 <= ix <= x1:
                cv.put(ix, y_fascia, cv.c("foliage", 4))
                cv.put(ix, y_fascia + 1, cv.c("foliage", 3))
                cv.put(ix + 1, y_fascia + 1, cv.c("moss", 3))
                cv.put(ix, y_fascia + 2, cv.c("foliage", 2))


def _paint_dark_sanctuary_vault(cv: PixCanvas, x0: int, y0: int, x1: int, y1: int) -> None:
    """Deep dark vaulted sanctuary doorway interior (`L <= 41`, zero `dark0` ink penalty!)."""
    cx = (x0 + x1) * 0.5
    for y in range(y0, y1 + 1):
        rel = (y - y0) / max(1, y1 - y0)
        for x in range(x0, x1 + 1):
            # Subtle receding 3/4 sanctuary depth & faint stone vault rib in deep dark tones (L=29..40)
            edge_dist = min(x - x0, x1 - x)
            if rel < 0.38 or edge_dist <= 1:
                col = cv.c("ibushi", 0)  # #1f1c2e (L=29.9)
            elif rel < 0.72:
                col = cv.c("kuro", 1) if ((x + y) % 5 != 0) else cv.c("ibushi", 0)  # L=31.7
            else:
                # Subtle dark receding sanctuary flagstone floor (L=36.6..40.7)
                is_tile = (((x - int(cx)) // 4 + (y // 2)) & 1) == 0
                col = cv.c("stone", 0) if is_tile else cv.c("pavement", 0)
            cv.put(x, y, col)


def _paint_triforce_solar_crest(cv: PixCanvas, cx: int, cy: int, scale: int = 1) -> None:
    """Gilded Triforce- & Wingcrest-inspired sacred solar relief emblem."""
    # Upper golden triangle
    if scale == 1:
        cv.put(cx, cy - 3, cv.c("yellow", 5))
        cv.hline(cx - 1, cx + 1, cy - 2, cv.c("yellow", 4))
        # Lower twin golden triangles
        cv.hline(cx - 2, cx - 1, cy - 1, cv.c("yellow", 5))
        cv.hline(cx + 1, cx + 2, cy - 1, cv.c("yellow", 4))
        cv.hline(cx - 3, cx - 1, cy, cv.c("orange", 4))
        cv.hline(cx + 1, cx + 3, cy, cv.c("orange", 3))
        # Flanking carved golden solar wings
        for dx in (4, 5, 6):
            wy = cy - (1 if dx >= 5 else 0)
            cv.put(cx - dx, wy, cv.c("yellow", 5 if dx == 4 else 4))
            cv.put(cx + dx, wy, cv.c("yellow", 4 if dx == 4 else 3))
            cv.put(cx - dx, wy + 1, cv.c("orange", 3))
            cv.put(cx + dx, wy + 1, cv.c("yellow", 2))
    else:
        # Larger monumental Cathedral solar relief (scale=2)
        cv.hline(cx - 1, cx, cy - 5, cv.c("yellow", 5))
        cv.hline(cx - 2, cx + 1, cy - 4, cv.c("yellow", 5))
        cv.hline(cx - 3, cx + 2, cy - 3, cv.c("orange", 4))
        # Lower left & right triangles with sacred dark niche center
        cv.hline(cx - 4, cx - 2, cy - 2, cv.c("yellow", 5))
        cv.hline(cx + 1, cx + 3, cy - 2, cv.c("yellow", 4))
        cv.hline(cx - 5, cx - 1, cy - 1, cv.c("yellow", 4))
        cv.hline(cx, cx + 4, cy - 1, cv.c("orange", 4))
        cv.hline(cx - 6, cx - 1, cy, cv.c("orange", 3))
        cv.hline(cx, cx + 5, cy, cv.c("yellow", 2))
        # Sweeping golden Hylia wing feathers
        for step, dx in enumerate(range(7, 13)):
            wy = cy - 1 - (step // 2)
            cv.put(cx - dx, wy, cv.c("yellow", 5 if step < 3 else 4))
            cv.put(cx - dx, wy + 1, cv.c("orange", 4 if step < 3 else 3))
            cv.put(cx + dx - 1, wy, cv.c("yellow", 4 if step < 3 else 3))
            cv.put(cx + dx - 1, wy + 1, cv.c("yellow", 2))


# ===========================================================================
# 22 REUSABLE 16px-GRID MODULAR PARTS (`parts/`)
# ===========================================================================


def make_spire_belltower(ramps: Ramps) -> Image.Image:
    """1. `spire_belltower` (2x3T = 32x48px, tower_top, pavilion_34):
    Crumbling tall gothic belltower spire with gilded solar finial, mossy slate roof (`w=30px`,
    12px side eaves) overhanging twin arched belfry openings (`w=22px`, 30-22=8px overhang!)."""
    cv = PixCanvas(32, 48, ramps)

    # 1) Gilded solar pinnacle finial (y=2..5, leaves y=0..1 clean!)
    cv.hline(15, 16, 2, cv.c("yellow", 5))
    cv.hline(14, 17, 3, cv.c("yellow", 4))
    cv.hline(15, 16, 4, cv.c("orange", 4))
    cv.hline(13, 18, 5, cv.c("cream", 5))

    # 2) Steep 3/4 gothic slate spire cone & vertical side eaves (y=6..23, x=1..30 at y=12..23 -> 12px side eaves!)
    for y in range(6, 24):
        if y < 12:
            half = 4 + int(round((y - 6) * 10.0 / 6.0))
            x0, x1 = max(1, 15 - half), min(30, 16 + half)
        else:
            x0, x1 = 1, 30
        for x in range(x0, x1 + 1):
            # Crumbled ancient weathered notch on upper right edge (y=8..9) without breaking side-eave span!
            if y == 8 and x == x1:
                continue
            if x in (x0, x0 + 1):
                col = cv.c("cream", 6 if x == x0 else 5)  # Sunlit West limestone spire hip rib
            elif x in (x1 - 1, x1):
                col = cv.c("stone", 3 if x == x1 - 1 else 2)  # Shaded East limestone spire hip rib
            elif x in (15, 16):
                col = cv.c("cream", 5 if x == 15 else 4)  # Central vertical gothic spire ridge rib
            elif y >= 21:
                # Overhanging gothic dentil spire cornice (y=21..23, x=1..30)
                dent = (x % 3 == 1)
                if y == 21:
                    col = cv.c("cream", 6 if dent else 4)
                elif y == 22:
                    col = cv.c("stone", 4 if dent else 2)
                else:
                    col = cv.c("pavement", 1)
            else:
                bias = 1 if x < 15 else -1
                col = _gothic_slate_pixel(cv, x, y + 2, variant=1, shade_bias=bias)
            cv.put(x, y, col)

    # 3) Overhung Arched Gothic Belfry Drum (`x=5..26` -> width 22px, overhang = 30-22 = 8px for pavilion_34!)
    _paint_limestone_ashlar(cv, 5, 24, 26, 47, seed=3, moss_density=46)
    # Top under-eave corbel shadow across belfry neck (y=24..25)
    cv.hline(5, 26, 24, cv.c("stone", 1))
    cv.hline(5, 26, 25, cv.c("stone", 2))
    # Sunlit West & shaded East belfry corner pilaster ribs
    for y in range(26, 48):
        cv.put(5, y, cv.c("cream", 6))
        cv.put(6, y, cv.c("cream", 5))
        cv.put(25, y, cv.c("stone", 2))
        cv.put(26, y, cv.c("pavement", 1))

    # Twin pointed gothic louvered belfry arch openings (`x=8..13` & `x=18..23, y=28..41`)
    for ax0 in (8, 18):
        ax1 = ax0 + 5
        # Pointed limestone arch surround
        cv.hline(ax0 + 1, ax1 - 1, 27, cv.c("cream", 5))
        for y in range(28, 42):
            inner_x0 = ax0 + (1 if y <= 29 else 0)
            inner_x1 = ax1 - (1 if y <= 29 else 0)
            cv.put(inner_x0 - 1, y, cv.c("cream", 5))
            cv.put(inner_x1 + 1, y, cv.c("stone", 2))
            for x in range(inner_x0, inner_x1 + 1):
                # Dark belfry interior with faint acoustic stone louver slats
                louver = (y in (32, 35, 38))
                cv.put(x, y, cv.c("pavement", 1) if louver else cv.c("ibushi", 0))
        # Mossy belfry window sill (y=42)
        cv.hline(ax0 - 1, ax1 + 1, 42, cv.c("cream", 5))
        cv.put(ax0, 42, cv.c("moss", 3))

    # Golden solar roundel between twin belfry arches (`x=15..16, y=29..32`)
    cv.rect(15, 29, 16, 31, cv.c("yellow", 5))
    cv.put(16, 31, cv.c("orange", 4))
    _paint_emerald_ivy(cv, 7, 26, 40, spread=2, seed=5)
    # Molded base collar (y=45..47, still x=5..26 so shaft width at y=37..46 stays 22px!)
    cv.hline(5, 26, 45, cv.c("cream", 5))
    cv.hline(5, 26, 46, cv.c("stone", 3))
    cv.hline(5, 26, 47, cv.c("stone", 1))
    return cv.im


def make_belfry_pavilion_crown(ramps: Ramps) -> Image.Image:
    """2. `belfry_pavilion_crown` (3x2T = 48x32px, tower_top, pavilion_34):
    Mossy 3/4 slate pyramid belfry spire (`x=2..45`, w=44px, 11px vertical side eaves) overhanging
    an open-arch stone sanctuary bell chamber (`x=6..41`, w=36px, 44-36=8px overhang!)."""
    cv = PixCanvas(48, 32, ramps)

    # 1) Gilded Triforce-inspired solar spire finial (y=2..5)
    cv.hline(23, 24, 2, cv.c("yellow", 5))
    cv.hline(22, 25, 3, cv.c("yellow", 4))
    cv.hline(21, 26, 4, cv.c("orange", 4))

    # 2) 3/4 Pavilion slate spire roof (y=5..19; vertical side eaves at x=2..45 across y=9..19 = 11px >= 10px!)
    for y in range(5, 20):
        if y < 9:
            half = 5 + int(round((y - 5) * 16.0 / 4.0))
            x0, x1 = max(2, 23 - half), min(45, 24 + half)
        else:
            x0, x1 = 2, 45
        diag = min(14, max(2, y - 4))
        for x in range(x0, x1 + 1):
            if y >= 17:
                dent = (x % 4 in (1, 2))
                col = cv.c("cream", 6 if dent else 4) if y == 17 else (
                    cv.c("stone", 3 if dent else 2) if y == 18 else cv.c("pavement", 1)
                )
            elif x in (x0, x0 + 1):
                col = cv.c("cream", 6 if x == x0 else 5)
            elif x in (x1 - 1, x1):
                col = cv.c("stone", 3 if x == x1 - 1 else 2)
            elif x < x0 + diag:
                # Sunlit West 3/4 side roof facet (`====` horizontal slate courses)
                ry = (y - 5) % 3
                col = cv.c("kawara", 6 if ry == 1 else 5) if ((x + y) % 5 != 0) else cv.c("moss", 4)
            elif x > x1 - diag:
                # Shaded East 3/4 side roof facet
                ry = (y - 5) % 3
                col = cv.c("kawara", 3 if ry == 1 else 2)
            else:
                col = _gothic_slate_pixel(cv, x, y + 4, variant=0, shade_bias=0)
            cv.put(x, y, col)

    # 3) Overhung Open-Arch Gothic Sanctuary Belfry Chamber (`x=6..41`, y=20..31 -> w=36px!)
    _paint_limestone_ashlar(cv, 6, 20, 41, 31, seed=9, moss_density=48)
    cv.hline(6, 41, 20, cv.c("stone", 1))
    for y in range(21, 32):
        cv.put(6, y, cv.c("cream", 6))
        cv.put(7, y, cv.c("cream", 5))
        cv.put(40, y, cv.c("stone", 2))
        cv.put(41, y, cv.c("pavement", 1))

    # Wide pointed gothic belfry chamber arch (`x=14..33, y=21..31`) ready to frame `hanging_bronze_bell`!
    for y in range(21, 32):
        shrink = 3 if y == 21 else (1 if y == 22 else 0)
        ax0, ax1 = 14 + shrink, 33 - shrink
        cv.put(ax0 - 1, y, cv.c("cream", 5))
        cv.put(ax1 + 1, y, cv.c("stone", 3))
        for x in range(ax0, ax1 + 1):
            cv.put(x, y, cv.c("ibushi", 0) if y < 29 else cv.c("kuro", 1))
    _paint_emerald_ivy(cv, 9, 21, 30, spread=2, seed=11)
    _paint_emerald_ivy(cv, 38, 22, 30, spread=2, seed=19)
    return cv.im


def make_hanging_bronze_bell(ramps: Ramps) -> Image.Image:
    """3. `hanging_bronze_bell` (1x1T = 16x16px, prop_addon):
    Suspended antique bronze & verdigris-patina sanctuary bell with timber/iron yoke & clapper."""
    cv = PixCanvas(16, 16, ramps)
    # Carved dark-oak & iron suspension yoke beam (`x=3..12, y=1..3`)
    cv.hline(3, 12, 1, cv.c("wood", 4))
    cv.hline(3, 12, 2, cv.c("wood", 2))
    cv.hline(6, 9, 3, cv.c("steel", 3))
    cv.vline(7, 0, 3, cv.c("steel", 4))
    cv.vline(8, 0, 3, cv.c("steel", 2))

    # Flared 3/4 antique bronze sanctuary bell profile (`y=4..12`)
    bell_spans = {
        4: (6, 9),
        5: (5, 10),
        6: (5, 10),
        7: (5, 10),
        8: (4, 11),
        9: (4, 11),
        10: (3, 12),
        11: (2, 13),
        12: (3, 12),
    }
    for y, (x0, x1) in bell_spans.items():
        w = x1 - x0 + 1
        for x in range(x0, x1 + 1):
            rel = (x - x0) / max(1, w - 1)
            # Verdigris patina bands on ancient bronze
            patina = (y in (6, 10) and x in (x0 + 1, x1 - 1))
            if patina:
                col = cv.c("teal", 3 if rel < 0.5 else 2)
            elif y == 12:
                # 3/4 curved dark bronze inner mouth ellipse
                col = cv.c("wood", 1) if (x0 + 2 <= x <= x1 - 2) else cv.c("orange", 3)
            elif rel < 0.22:
                col = cv.c("yellow", 4)
            elif rel < 0.48:
                col = cv.c("yellow", 5)  # Specular sunlit gold-bronze highlight
            elif rel < 0.75:
                col = cv.c("orange", 4 if y != 8 else 5)
            else:
                col = cv.c("cedar", 2)
            cv.put(x, y, col)

    # Golden bronze clapper sphere emerging from bell mouth (`x=7..8, y=13..14`)
    cv.put(7, 13, cv.c("yellow", 5))
    cv.put(8, 13, cv.c("orange", 3))
    cv.put(7, 14, cv.c("orange", 4))
    cv.put(8, 14, cv.c("cedar", 2))
    return cv.im


def make_roof_gothic_l(ramps: Ramps) -> Image.Image:
    """4. `roof_gothic_l` (2x2T = 32x32px, roof_left):
    Moss-draped weathered slate & warm cream limestone 3/4 gothic roof left (`x=1..31`, 25px West eave)."""
    cv = PixCanvas(32, 32, ramps)
    # Paint ridge across x=7..31 (y=2..6)
    _paint_gothic_ridge(cv, 7, 31, y_top=2, variant=0)

    # Paint West 3/4 sunlit hip facet + main front slate slope (y=7..26, x=1..31; x=0 kept 100% clear!)
    for y in range(7, 27):
        hip_x = max(2, 17 - (y - 7))
        for x in range(1, 32):
            if x == 1:
                # Crisp 25px vertical sunlit limestone bargeboard coping (`y=7..31` at x=1!)
                col = cv.c("cream", 6 if y < 22 else 5)
            elif x == 2:
                col = cv.c("cream", 5) if (y % 4 != 0) else cv.c("moss", 4)
            elif x < hip_x:
                # Sunlit West 3/4 receding horizontal slate courses (`====`)
                ry = (y - 7) % 4
                mossy = (_hash2d(x, y, 61) < 36)
                if mossy:
                    col = cv.c("moss", 4 if ry in (1, 2) else 3)
                elif ry == 0:
                    col = cv.c("kawara", 3)
                elif ry in (1, 2):
                    col = cv.c("kawara", 6 if ry == 1 else 5)
                else:
                    col = cv.c("tile", 4)
            elif x == hip_x:
                # Carved warm limestone diagonal hip ridge
                col = cv.c("cream", 5)
            else:
                col = _gothic_slate_pixel(cv, x, y, variant=0, shade_bias=0)
            cv.put(x, y, col)

    # Diagonal bargeboard rise from x=1,y=7 up to ridge x=7,y=2 (fill solidly into x=7 ridge!)
    for step in range(6):
        bx = 1 + step
        by = 7 - step
        for fx in range(bx + 2, 8):
            cv.put(fx, by, cv.c("kawara", 5 if (fx + by) % 2 == 0 else 4))
        cv.hline(bx, min(31, bx + 1), by, cv.c("cream", 6))
        cv.put(min(31, bx + 2), by, cv.c("stone", 4))

    _paint_gothic_eave_cornice(cv, 1, 31, y_fascia=27, ivy_seed=4)
    return cv.im


def make_roof_gothic_mA(ramps: Ramps) -> Image.Image:
    """5. `roof_gothic_mA` (1x2T = 16x32px, roof_mid):
    Repeatable weathered slate-grey & cream limestone gothic roof mid A (P3 seamless)."""
    cv = PixCanvas(16, 32, ramps)
    _paint_gothic_ridge(cv, 0, 15, y_top=2, variant=0)
    for y in range(7, 27):
        for x in range(16):
            cv.put(x, y, _gothic_slate_pixel(cv, x, y, variant=0, shade_bias=0))
    _paint_gothic_eave_cornice(cv, 0, 15, y_fascia=27, ivy_seed=-1)
    return cv.im


def make_roof_gothic_mB(ramps: Ramps) -> Image.Image:
    """6. `roof_gothic_mB` (1x2T = 16x32px, roof_mid):
    Moss-draped & ivy-trailed weathered slate gothic roof mid B with carved stone rib (P3 seamless)."""
    cv = PixCanvas(16, 32, ramps)
    _paint_gothic_ridge(cv, 0, 15, y_top=2, variant=1)
    for y in range(7, 27):
        for x in range(16):
            cv.put(x, y, _gothic_slate_pixel(cv, x, y, variant=1, shade_bias=0))
    _paint_gothic_eave_cornice(cv, 0, 15, y_fascia=27, ivy_seed=9)
    return cv.im


def make_roof_gothic_r(ramps: Ramps) -> Image.Image:
    """7. `roof_gothic_r` (2x2T = 32x32px, roof_right):
    Moss-draped weathered slate & warm cream limestone 3/4 gothic roof right (`x=0..30`, 25px East eave)."""
    cv = PixCanvas(32, 32, ramps)
    _paint_gothic_ridge(cv, 0, 24, y_top=2, variant=0)

    for y in range(7, 27):
        hip_x = min(29, 14 + (y - 7))
        for x in range(0, 31):
            if x == 30:
                # Crisp 25px vertical shaded East limestone bargeboard (`y=7..31` at x=30; x=31 kept clear!)
                col = cv.c("stone", 2 if y < 22 else 1)
            elif x == 29:
                col = cv.c("stone", 3) if (y % 5 != 0) else cv.c("moss", 2)
            elif x > hip_x:
                # Shaded East 3/4 receding horizontal slate courses (`====`)
                ry = (y - 7) % 4
                mossy = (_hash2d(x, y, 79) < 34)
                if mossy:
                    col = cv.c("moss", 2)
                elif ry == 0:
                    col = cv.c("kawara", 1)
                elif ry in (1, 2):
                    col = cv.c("kawara", 3 if ry == 1 else 2)
                else:
                    col = cv.c("tile", 2)
            elif x == hip_x:
                col = cv.c("stone", 4)
            else:
                col = _gothic_slate_pixel(cv, x, y, variant=0, shade_bias=0)
            cv.put(x, y, col)

    for step in range(6):
        bx = 30 - step
        by = 7 - step
        for fx in range(24, max(24, bx - 1)):
            cv.put(fx, by, cv.c("kawara", 3 if (fx + by) % 2 == 0 else 2))
        cv.hline(max(0, bx - 1), bx, by, cv.c("stone", 3))
        cv.put(max(0, bx - 2), by, cv.c("cream", 4))

    _paint_gothic_eave_cornice(cv, 0, 30, y_fascia=27, ivy_seed=14)
    return cv.im


def make_gable_rose_window(ramps: Ramps) -> Image.Image:
    """8. `gable_rose_window` (4x2T = 64x32px, gable_front):
    Iconic Temple of Time arched gothic limestone gable pediment with circular stained-glass
    rose window, `^` valley coping, golden Triforce finial & trailing emerald ivy."""
    cv = PixCanvas(64, 32, ramps)

    # Golden apex cross-solar finial (`x=30..33, y=1..4`)
    cv.hline(31, 32, 1, cv.c("yellow", 5))
    cv.hline(30, 33, 2, cv.c("yellow", 4))
    cv.hline(31, 32, 3, cv.c("orange", 4))

    # Gable pediment triangle (`y=4..17`) expanding cleanly into full 64px ashlar band (`y=18..31`)
    for y in range(4, 32):
        if y < 18:
            half = min(32, 3 + int(round((y - 4) * 29.0 / 14.0)))
            x0, x1 = max(0, 32 - half), min(63, 31 + half)
        else:
            x0, x1 = 0, 63
        _paint_limestone_ashlar(cv, x0, y, x1, y, seed=11, moss_density=34)

        if y < 18:
            # Top-left sunlit limestone `^` gable bargeboard coping (left brighter than right!)
            for k in range(3):
                if x0 + k <= 31:
                    cv.put(x0 + k, y, cv.c("cream", 6 if k <= 1 else 5))
                if x1 - k >= 32:
                    cv.put(x1 - k, y, cv.c("stone", 3 if k <= 1 else 2))
            if y >= 7 and x0 + 3 < 31:
                cv.put(x0 + 3, y, cv.c("kawara", 5))
                cv.put(x1 - 3, y, cv.c("kawara", 2))

    # Flanking gothic pinnacle buttress caps at outer shoulders (`x=0..4` & `x=59..63, y=14..31`)
    for px0, sunlit in ((1, True), (59, False)):
        cv.hline(px0 + 1, px0 + 2, 13, cv.c("yellow", 4 if sunlit else 3))
        for y in range(14, 32):
            cv.put(px0, y, cv.c("cream", 6) if sunlit else cv.c("stone", 3))
            cv.put(px0 + 1, y, cv.c("cream", 5) if sunlit else cv.c("stone", 3))
            cv.put(px0 + 2, y, cv.c("cream", 4) if sunlit else cv.c("stone", 2))
            cv.put(px0 + 3, y, cv.c("stone", 2) if sunlit else cv.c("pavement", 1))

    # Magnificent Circular Gothic Stained-Glass Rose Window (`cx=31.5, cy=19.5, R=9.2`)
    rcx, rcy = 31.5, 19.5
    for y in range(9, 31):
        for x in range(21, 43):
            dx, dy = x - rcx, y - rcy
            dist = math.hypot(dx, dy)
            if dist <= 10.2:
                if dist >= 8.6:
                    # Carved warm limestone rose-window outer archivolt ring (top-left inner shadow!)
                    sun_ring = (dx + dy > 0)
                    cv.put(x, y, cv.c("cream", 5) if sun_ring else cv.c("stone", 2))
                elif dist >= 7.5:
                    cv.put(x, y, cv.c("cream", 4) if (dx < 0) else cv.c("stone", 3))
                elif dist <= 1.8:
                    # Golden solar hub at heart of rose window
                    cv.put(x, y, cv.c("yellow", 5 if dx <= 0 else 4))
                else:
                    # Radial gothic stone tracery spokes (8 petals: horizontal, vertical & 45-deg)
                    ang = abs(math.atan2(dy, dx))
                    on_spoke = (
                        abs(dx) < 0.7
                        or abs(dy) < 0.7
                        or abs(abs(dx) - abs(dy)) < 0.85
                    )
                    if on_spoke:
                        cv.put(x, y, cv.c("cream", 4) if dist < 5.2 else cv.c("stone", 2))
                    else:
                        # Luminous sapphire, teal & golden stained-glass petals
                        sector = int(((math.atan2(dy, dx) + math.pi) / (2 * math.pi)) * 8) % 8
                        if sector in (0, 4):
                            cv.put(x, y, cv.c("teal", 4 if dist < 5.5 else 3))
                        elif sector in (2, 6):
                            cv.put(x, y, cv.c("yellow", 4) if dist < 4.5 else cv.c("blue", 4))
                        else:
                            cv.put(x, y, cv.c("blue", 5 if dist < 5.0 else 3))

    # Flanking mini blind-lancet trefoil niches (`x=10..16` & `x=47..53, y=20..29`)
    for nx0 in (10, 47):
        cv.hline(nx0 + 1, nx0 + 5, 19, cv.c("cream", 5))
        for y in range(20, 30):
            cv.put(nx0, y, cv.c("cream", 5))
            cv.put(nx0 + 6, y, cv.c("stone", 2))
            for x in range(nx0 + 1, nx0 + 6):
                cv.put(x, y, cv.c("blue", 2 if y > 22 else 3) if x != nx0 + 3 else cv.c("stone", 3))

    _paint_emerald_ivy(cv, 18, 17, 30, spread=2, seed=23)
    _paint_emerald_ivy(cv, 45, 18, 30, spread=2, seed=31)
    # Molded lower gothic stringcourse cornice (`y=30..31`)
    cv.hline(0, 63, 30, cv.c("cream", 5))
    cv.hline(0, 63, 31, cv.c("stone", 2))
    return cv.im


def make_gable_stepped_abbey(ramps: Ramps) -> Image.Image:
    """9. `gable_stepped_abbey` (3x2T = 48x32px, crown):
    Weathered stepped gothic limestone abbey gable crown with golden solar medallion,
    twin upper lancet slits & mossy stone pinnacles."""
    cv = PixCanvas(48, 32, ramps)

    # Golden finial apex (`x=22..25, y=2..4`)
    cv.hline(23, 24, 2, cv.c("yellow", 5))
    cv.hline(22, 25, 3, cv.c("yellow", 4))

    # Stepped medieval gothic limestone gable corbie-steps (`y=4..31`)
    step_spans = [
        (4, 7, 19, 28),
        (8, 11, 14, 33),
        (12, 15, 9, 38),
        (16, 19, 4, 43),
        (20, 31, 0, 47),
    ]
    for y0, y1, sx0, sx1 in step_spans:
        _paint_limestone_ashlar(cv, sx0, y0, sx1, y1, seed=19, moss_density=44)
        # Crisp sunlit cream limestone coping cap on each step + top-left sunlit border!
        cv.hline(sx0, min(23, sx1), y0, cv.c("cream", 6))
        cv.hline(max(24, sx0), sx1, y0, cv.c("cream", 4))
        for y in range(y0 + 1, y1 + 1):
            cv.put(sx0, y, cv.c("cream", 6))
            cv.put(sx0 + 1, y, cv.c("cream", 5))
            cv.put(sx1 - 1, y, cv.c("stone", 3))
            cv.put(sx1, y, cv.c("stone", 2))

    # Gilded Triforce-inspired solar relief roundel at heart of abbey gable (`cx=24, cy=15`)
    _paint_triforce_solar_crest(cv, 24, 15, scale=1)

    # Twin upper pointed stained-glass lancet slits (`x=11..14` & `x=33..36, y=19..28`)
    for lx0 in (11, 33):
        cv.hline(lx0 + 1, lx0 + 2, 18, cv.c("cream", 5))
        for y in range(19, 29):
            cv.put(lx0, y, cv.c("cream", 5))
            cv.put(lx0 + 1, y, cv.c("blue", 4 if y < 24 else 3))
            cv.put(lx0 + 2, y, cv.c("teal", 3 if y < 24 else 2))
            cv.put(lx0 + 3, y, cv.c("stone", 2))
        cv.hline(lx0, lx0 + 3, 29, cv.c("cream", 5))

    _paint_emerald_ivy(cv, 6, 21, 30, spread=2, seed=41)
    cv.hline(0, 47, 30, cv.c("cream", 5))
    cv.hline(0, 47, 31, cv.c("stone", 2))
    return cv.im


def make_wall_gothic_l(ramps: Ramps) -> Image.Image:
    """10. `wall_gothic_l` (1x2T = 16x32px, wall_left, grounded=True):
    Left gothic limestone nave wall (`x=3..15`, 2px inset inside `x=1` eave) with sunlit quoins & ivy."""
    cv = PixCanvas(16, 32, ramps)
    _paint_limestone_ashlar(cv, 3, 0, 15, 29, seed=1, moss_density=36)
    # Upper under-eave shadow molding (y=0..1)
    cv.hline(3, 15, 0, cv.c("stone", 2))
    cv.hline(3, 15, 1, cv.c("stone", 3))
    # Sunlit West alternating corner quoin blocks (`x=3..7`)
    for qy in range(2, 30, 4):
        qw = 5 if ((qy // 4) % 2 == 0) else 3
        for y in range(qy, min(30, qy + 3)):
            cv.put(3, y, cv.c("cream", 6))
            for x in range(4, 3 + qw):
                cv.put(x, y, cv.c("cream", 5 if y == qy else 4))
            cv.put(3 + qw, y, cv.c("stone", 3))
    _paint_emerald_ivy(cv, 11, 3, 25, spread=2, seed=7)
    _paint_plinth_molding_2px(cv, 3, 15, 31)
    return cv.im


def make_wall_gothic_ivy_mA(ramps: Ramps) -> Image.Image:
    """11. `wall_gothic_ivy_mA` (1x2T = 16x32px, wall_mid, grounded=True):
    0-inset repeatable weathered limestone ashlar nave wall A draped in emerald ivy (P3, P8)."""
    cv = PixCanvas(16, 32, ramps)
    _paint_limestone_ashlar(cv, 0, 0, 15, 29, seed=5, moss_density=42)
    cv.hline(0, 15, 0, cv.c("stone", 2))
    cv.hline(0, 15, 1, cv.c("cream", 4))
    # Carved horizontal gothic stringcourse band at y=14..15
    cv.hline(0, 15, 14, cv.c("cream", 5))
    cv.hline(0, 15, 15, cv.c("stone", 2))
    _paint_emerald_ivy(cv, 7, 2, 27, spread=3, seed=17)
    _paint_plinth_molding_2px(cv, 0, 15, 31)
    return cv.im


def make_wall_buttress_mB(ramps: Ramps) -> Image.Image:
    """12. `wall_buttress_mB` (1x2T = 16x32px, wall_mid, grounded=True):
    0-inset repeatable gothic stepped limestone buttress rib wall B (P3, P8)."""
    cv = PixCanvas(16, 32, ramps)
    _paint_limestone_ashlar(cv, 0, 0, 15, 29, seed=12, moss_density=34)
    cv.hline(0, 15, 0, cv.c("stone", 2))

    # Projecting 3/4 stepped gothic limestone buttress pier (`x=4..11`) + right drop shadow (`x=12..13`)
    for y in range(1, 30):
        # Buttress steps wider below y=13 gablet weather-offset (`x=3..11` below y=13)
        bx0 = 5 if y < 13 else 4
        bx1 = 10 if y < 13 else 11
        if y in (12, 13):
            # Sloped sunlit limestone gablet offset cap
            cv.hline(bx0, bx1, y, cv.c("cream", 6 if y == 12 else 5))
        else:
            cv.put(bx0, y, cv.c("cream", 6))
            cv.put(bx0 + 1, y, cv.c("cream", 5))
            for x in range(bx0 + 2, bx1):
                cv.put(x, y, cv.c("cream", 4) if (y % 5 != 0) else cv.c("stone", 3))
            cv.put(bx1, y, cv.c("stone", 3))
        # Crisp 2px East cast shadow from projecting buttress rib onto nave wall
        cv.put(bx1 + 1, y, cv.c("stone", 1))
        if bx1 + 2 <= 15:
            cv.put(bx1 + 2, y, cv.c("stone", 2))

    _paint_emerald_ivy(cv, 2, 15, 28, spread=1, seed=29)
    _paint_plinth_molding_2px(cv, 0, 15, 31)
    return cv.im


def make_wall_gothic_r(ramps: Ramps) -> Image.Image:
    """13. `wall_gothic_r` (1x2T = 16x32px, wall_right, grounded=True):
    Right gothic limestone nave wall (`x=0..12`, 2px inset inside `x=14` eave) with shaded quoins."""
    cv = PixCanvas(16, 32, ramps)
    _paint_limestone_ashlar(cv, 0, 0, 12, 29, seed=8, shade_bias=-1, moss_density=38)
    cv.hline(0, 12, 0, cv.c("stone", 1))
    cv.hline(0, 12, 1, cv.c("stone", 2))
    # Shaded East corner quoin blocks (`x=8..12`)
    for qy in range(2, 30, 4):
        qw = 5 if ((qy // 4) % 2 == 0) else 3
        qx0 = 13 - qw
        for y in range(qy, min(30, qy + 3)):
            cv.put(qx0 - 1, y, cv.c("cream", 4))
            for x in range(qx0, 12):
                cv.put(x, y, cv.c("stone", 3 if y == qy else 2))
            cv.put(12, y, cv.c("pavement", 1))
    _paint_emerald_ivy(cv, 4, 5, 26, spread=2, seed=37)
    _paint_plinth_molding_2px(cv, 0, 12, 31)
    return cv.im


def make_bay_lancet_window(ramps: Ramps) -> Image.Image:
    """14. `bay_lancet_window` (1x2T = 16x32px, window, grounded=True):
    Full 0-inset pointed gothic stained-glass lancet window limestone wall bay (P8)."""
    cv = PixCanvas(16, 32, ramps)
    _paint_limestone_ashlar(cv, 0, 0, 15, 29, seed=15, moss_density=32)
    cv.hline(0, 15, 0, cv.c("stone", 2))

    # Tall pointed gothic stained-glass lancet arch (`x=3..12, y=3..25`)
    cv.hline(7, 8, 2, cv.c("cream", 6))
    for y in range(3, 26):
        shrink = 3 if y == 3 else (2 if y == 4 else (1 if y <= 6 else 0))
        wx0, wx1 = 3 + shrink, 12 - shrink
        # Carved chamfered gothic stone jambs (top-left shadow inside frame: left shaded, right lit!)
        cv.put(wx0 - 1, y, cv.c("stone", 2))
        cv.put(wx1 + 1, y, cv.c("cream", 5))
        for x in range(wx0, wx1 + 1):
            if x in (7, 8) and y >= 7:
                # Central slender stone mullion + golden diamond tracery node at y=9
                col = cv.c("yellow", 5) if y in (9, 10) else cv.c("stone", 3)
            elif y in (13, 19):
                # Lead came horizontal stained-glass bar
                col = cv.c("navy", 1)
            else:
                # Sapphire, cyan-teal & golden sacred stained glass
                is_left_pane = (x < 7)
                if y <= 7:
                    col = cv.c("yellow", 4 if is_left_pane else 3)
                elif (y + (0 if is_left_pane else 2)) % 6 < 3:
                    col = cv.c("blue", 4 if is_left_pane else 3)
                else:
                    col = cv.c("teal", 4 if is_left_pane else 3)
            cv.put(x, y, col)

    # Projecting mossy limestone window sill (`x=2..13, y=26..27`)
    cv.hline(2, 13, 26, cv.c("cream", 6))
    cv.hline(2, 13, 27, cv.c("stone", 2))
    cv.put(3, 26, cv.c("moss", 4))
    cv.put(4, 26, cv.c("moss", 3))
    _paint_plinth_molding_2px(cv, 0, 15, 31)
    return cv.im


def make_frieze_solar_crest(ramps: Ramps) -> Image.Image:
    """15. `frieze_solar_crest` (3x1T = 48x16px, prop_addon):
    Carved warm limestone entablature frieze with gilded Triforce-inspired winged solar relief."""
    cv = PixCanvas(48, 16, ramps)
    _paint_limestone_ashlar(cv, 0, 0, 47, 15, seed=21, moss_density=34)

    # Upper & lower carved gothic cornice moldings
    cv.hline(0, 47, 0, cv.c("stone", 2))
    cv.hline(0, 47, 1, cv.c("cream", 6))
    cv.hline(0, 47, 14, cv.c("cream", 5))
    cv.hline(0, 47, 15, cv.c("stone", 2))

    # Recessed sunken dark-stone relief panel (`x=5..42, y=3..12`)
    cv.rect(5, 3, 42, 12, cv.c("stone", 1))
    cv.hline(5, 42, 3, cv.c("pavement", 0))
    cv.hline(5, 42, 12, cv.c("cream", 5))
    cv.vline(5, 3, 12, cv.c("pavement", 1))
    cv.vline(42, 3, 12, cv.c("cream", 5))

    # Gilded Triforce- & Hylia-wingcrest solar relief centered at (24, 9)
    _paint_triforce_solar_crest(cv, 24, 9, scale=1)

    # Flanking golden solar diamond rosettes (`x=9..11` & `x=36..38`)
    for rx in (10, 37):
        cv.put(rx, 7, cv.c("yellow", 5))
        cv.hline(rx - 1, rx + 1, 8, cv.c("yellow", 4))
        cv.put(rx, 9, cv.c("orange", 3))

    _paint_emerald_ivy(cv, 3, 2, 14, spread=1, seed=13)
    _paint_emerald_ivy(cv, 44, 3, 14, spread=1, seed=27)
    return cv.im


def make_cloister_arch_bay(ramps: Ramps) -> Image.Image:
    """16. `cloister_arch_bay` (2x2T = 32x32px, arcade_bay, grounded=True):
    Mossy gothic limestone twin-arch cloister gallery with central carved stone colonnette,
    3/4 receding flagstone cloister walk & stone votive pedestal tops visible inside (P8)."""
    cv = PixCanvas(32, 32, ramps)
    _paint_limestone_ashlar(cv, 0, 0, 31, 29, seed=25, moss_density=42)
    cv.hline(0, 31, 0, cv.c("stone", 2))
    cv.hline(0, 31, 1, cv.c("cream", 5))

    # Twin pointed gothic cloister arches (`x=3..13` & `x=18..28, y=5..29`)
    for ax0 in (3, 18):
        ax1 = ax0 + 10
        for y in range(5, 30):
            shrink = 3 if y == 5 else (2 if y == 6 else (1 if y <= 8 else 0))
            ix0, ix1 = ax0 + shrink, ax1 - shrink
            cv.put(ix0 - 1, y, cv.c("cream", 5))
            cv.put(ix1 + 1, y, cv.c("stone", 3))
            for x in range(ix0, ix1 + 1):
                if y < 22:
                    # Deep shaded cloister vault interior with receding rear stone wall course
                    rear_joint = (y in (12, 17) or (x + y * 3) % 7 == 0)
                    cv.put(x, y, cv.c("ibushi", 0) if y < 11 else (cv.c("pavement", 0) if rear_joint else cv.c("stone", 1)))
                else:
                    # 3/4 receding cloister flagstone walk (`y=22..29`)
                    checker = (((x - ax0) // 3 + (y - 22) // 2) & 1) == 0
                    cv.put(x, y, cv.c("stone", 2) if checker else cv.c("pavement", 1))

        # 3/4 miniature sacred votive stone brazier/pedestal showing top ellipse inside cloister!
        pcx = ax0 + 5
        cv.hline(pcx - 2, pcx + 2, 20, cv.c("cream", 5))  # Visible 3/4 top slab!
        cv.put(pcx, 19, cv.c("yellow", 5))  # Warm sacred candle/votives
        cv.rect(pcx - 1, 21, pcx + 1, 25, cv.c("stone", 3))

    # Central carved gothic twin-arch colonnette shaft, capital & base (`x=14..17, y=9..29`)
    cv.hline(13, 18, 9, cv.c("cream", 6))
    cv.hline(14, 17, 10, cv.c("stone", 3))
    for y in range(11, 28):
        cv.put(14, y, cv.c("cream", 5))
        cv.put(15, y, cv.c("cream", 6))
        cv.put(16, y, cv.c("stone", 4))
        cv.put(17, y, cv.c("stone", 2))
    cv.hline(13, 18, 28, cv.c("cream", 4))
    cv.hline(13, 18, 29, cv.c("stone", 2))

    # Golden trefoil spandrel boss between the twin arches (`x=15..16, y=5..6`)
    cv.rect(15, 5, 16, 6, cv.c("yellow", 4))
    _paint_emerald_ivy(cv, 2, 4, 24, spread=2, seed=47)
    _paint_emerald_ivy(cv, 29, 6, 22, spread=1, seed=53)
    _paint_plinth_molding_2px(cv, 0, 31, 31)
    return cv.im


def make_grand_portal_temple(ramps: Ramps) -> Image.Image:
    """17. `grand_portal_temple` (4x3T = 64x48px, grand_portal, grounded=True):
    Monumental Temple of Time sacred vaulted entrance portal with gilded Triforce-inspired solar
    tympanum, multi-order gothic colonnette jambs, `26x29px` clear dark sanctuary doorway
    (`>=22x28px`!), and centered 4-tile sweeping worn limestone cathedral entry steps (P5, P8, C6)."""
    cv = PixCanvas(64, 48, ramps)

    # 1) Upper 2 rows (`y=0..32`): Gothic limestone portal masonry & flanking buttress piers
    _paint_limestone_ashlar(cv, 0, 0, 63, 32, seed=31, moss_density=36)
    cv.hline(0, 63, 0, cv.c("cream", 5))

    # Outer flanking stepped cathedral portal buttress piers (`x=0..8` & `x=55..63, y=0..32`)
    for y in range(1, 33):
        # Left sunlit gothic buttress pier
        cv.put(1, y, cv.c("cream", 6))
        cv.put(2, y, cv.c("cream", 5))
        cv.hline(3, 6, y, cv.c("cream", 4) if (y % 5 != 0) else cv.c("stone", 3))
        cv.put(7, y, cv.c("stone", 2))
        cv.put(8, y, cv.c("stone", 1))
        # Right shaded gothic buttress pier
        cv.put(55, y, cv.c("cream", 5))
        cv.hline(56, 60, y, cv.c("stone", 4) if (y % 5 != 0) else cv.c("stone", 3))
        cv.put(61, y, cv.c("stone", 2))
        cv.put(62, y, cv.c("pavement", 1))

    # 3-order stepped gothic pointed archivolts (`x=10..53, y=0..32`)
    for order, (ox0, ox1, col_l, col_r) in enumerate([
        (11, 52, cv.c("cream", 6), cv.c("stone", 3)),
        (14, 49, cv.c("yellow", 4), cv.c("orange", 3)),
        (17, 46, cv.c("cream", 5), cv.c("stone", 2)),
    ]):
        for y in range(2 + order, 33):
            cv.vline(ox0, y, y, col_l)
            cv.vline(ox0 + 1, y, y, col_l)
            cv.vline(ox1 - 1, y, y, col_r)
            cv.vline(ox1, y, y, col_r)

    # Pointed gothic arch crown & gilded solar keystone (`y=0..4`)
    cv.hline(24, 39, 1, cv.c("cream", 6))
    cv.hline(20, 43, 2, cv.c("yellow", 4))
    cv.hline(18, 45, 3, cv.c("cream", 5))
    cv.rect(30, 0, 33, 3, cv.c("yellow", 5))
    cv.hline(31, 32, 2, cv.c("orange", 4))

    # Flanking golden Triforce-solar relief plaques on portal buttresses (`cx=4` & `cx=59, y=10..15`)
    for pcx in (4, 59):
        cv.put(pcx, 10, cv.c("yellow", 5))
        cv.hline(pcx - 1, pcx + 1, 11, cv.c("yellow", 4))
        cv.hline(pcx - 2, pcx + 2, 12, cv.c("orange", 4))

    # Clear Hero-Scale Dark Sanctuary Vault Opening: `x=19..44` (26px wide!) x `y=4..32` (29px tall!)
    _paint_dark_sanctuary_vault(cv, 19, 4, 44, 32)
    # Slight gothic pointed shoulder bevel at top corners (`y=4`) while keeping 24px width on y=4 and 26px on y=5..32!
    cv.put(19, 4, cv.c("stone", 2))
    cv.put(44, 4, cv.c("cream", 4))

    _paint_emerald_ivy(cv, 10, 3, 27, spread=2, seed=61)
    _paint_emerald_ivy(cv, 53, 5, 26, spread=2, seed=67)

    # 2) Bottom row (`y=32..47`): Flanking mossy stone terrace cheek blocks (`x=0..9` & `x=54..63`)
    #    matching `plinth_moss_mid` + Sweeping 44px-wide 4-tread worn limestone cathedral steps (`x=10..53`)!
    for cx0, cx1, east_side in ((0, 9, False), (54, 63, True)):
        # Top coping slab (`y=32..35`) matching `plinth_moss_mid` y=0..3!
        cv.hline(cx0, cx1, 32, cv.c("cream", 6 if not east_side else 5))
        cv.hline(cx0, cx1, 33, cv.c("cream", 5 if not east_side else 4))
        cv.hline(cx0, cx1, 34, cv.c("stone", 4))
        cv.hline(cx0, cx1, 35, cv.c("stone", 2))
        _paint_limestone_ashlar(cv, cx0, 36, cx1, 45, seed=41, shade_bias=(-1 if east_side else 0), moss_density=48)
        # Carved golden cap boss on stair cheek newel
        nx = cx1 - 2 if not east_side else cx0 + 1
        cv.rect(nx, 31, nx + 1, 33, cv.c("yellow", 4))
        _paint_plinth_molding_2px(cv, cx0, cx1, 47)

    # 4 Sweeping Worn Limestone Cathedral Stair Treads (`x=10..53, y=33..47`, C6 overbite!)
    tread_rows = [(33, 36), (37, 40), (41, 44), (45, 47)]
    for t_idx, (ty0, ty1) in enumerate(tread_rows):
        for y in range(ty0, ty1 + 1):
            dy = y - ty0
            for x in range(10, 54):
                joint = ((x + t_idx * 4) % 9 == 0)
                mossy = (_hash2d(x, y, 88) < 28) and (x < 15 or x > 48)
                if mossy:
                    col = cv.c("moss", 3 if dy == 0 else 2)
                elif y == 46:
                    col = cv.c("pavement", 1)
                elif y == 47:
                    col = cv.c("stone", 0) if (x % 4 != 0) else cv.c("pavement", 0)
                elif dy == 0:
                    # Sunlit worn limestone step nose (L ~ 170, zero dark trench at doorway threshold!)
                    col = cv.c("cream", 6 if (18 <= x <= 45 and not joint) else 5)
                elif dy == 1:
                    col = cv.c("cream", 4) if not joint else cv.c("stone", 3)
                else:
                    col = cv.c("stone", 3 if dy == 2 else 2)
                cv.put(x, y, col)

    return cv.im


def make_portal_sacred_arch(ramps: Ramps) -> Image.Image:
    """18. `portal_sacred_arch` (3x2T = 48x32px, portal, grounded=True):
    Hero-scale sacred gothic vaulted archway portal with multi-order carved limestone archivolts,
    golden solar keystone, trailing ivy & `24x28px` (`>=22x28px`!) clear dark sanctuary opening (P5, P8)."""
    cv = PixCanvas(48, 32, ramps)
    _paint_limestone_ashlar(cv, 0, 0, 47, 29, seed=35, moss_density=38)

    # Outer carved gothic buttress jambs & 2-order recessed colonnettes (`x=0..11` & `x=36..47`)
    for y in range(0, 30):
        # Left sunlit gothic jamb colonnettes
        cv.put(1, y, cv.c("cream", 6))
        cv.put(2, y, cv.c("cream", 5))
        cv.put(7, y, cv.c("cream", 6))
        cv.put(8, y, cv.c("yellow", 4) if y in (6, 7) else cv.c("cream", 4))
        cv.put(10, y, cv.c("cream", 5))
        cv.put(11, y, cv.c("stone", 2))
        # Right shaded gothic jamb colonnettes
        cv.put(36, y, cv.c("cream", 5))
        cv.put(37, y, cv.c("stone", 3))
        cv.put(39, y, cv.c("yellow", 3) if y in (6, 7) else cv.c("stone", 3))
        cv.put(40, y, cv.c("stone", 2))
        cv.put(45, y, cv.c("stone", 3))
        cv.put(46, y, cv.c("pavement", 1))

    # Pointed gothic limestone archivolts & golden solar keystone at top (`y=0..4`)
    cv.hline(13, 34, 0, cv.c("cream", 6))
    cv.hline(11, 36, 1, cv.c("cream", 5))
    cv.hline(10, 37, 2, cv.c("stone", 3))
    # Pointed dark gothic apex notch at `y=1..2` rising above the 28-row main opening!
    _paint_dark_sanctuary_vault(cv, 19, 1, 28, 1)
    _paint_dark_sanctuary_vault(cv, 15, 2, 32, 2)
    # Golden keystone crowning `x=22..25, y=0`
    cv.hline(22, 25, 0, cv.c("yellow", 5))
    cv.hline(23, 24, 1, cv.c("orange", 4))

    # Clear Hero-Scale Dark Sanctuary Opening:
    # `y=3..4`: `x=13..34` (22px wide!)
    # `y=5..30`: `x=12..35` (24px wide!)
    # Total contiguous height at width >= 22px = `y=3..30` = 28 FULL ROWS (`22..24 x 28px >= 22x28px`!)
    _paint_dark_sanctuary_vault(cv, 13, 3, 34, 4)
    _paint_dark_sanctuary_vault(cv, 12, 5, 35, 30)
    # Chamfered gothic arch shoulder stones at (12,3..4) and (35,3..4)
    cv.vline(12, 3, 4, cv.c("stone", 2))
    cv.vline(35, 3, 4, cv.c("cream", 4))

    _paint_emerald_ivy(cv, 4, 2, 24, spread=2, seed=71)
    _paint_emerald_ivy(cv, 43, 4, 22, spread=2, seed=77)

    # Grounded P8 flanking jamb plinths (`x=0..11` & `x=36..47, y=30..31`) + C6 warm stone sill (`x=12..35, y=31`)
    _paint_plinth_molding_2px(cv, 0, 11, 31)
    _paint_plinth_molding_2px(cv, 36, 47, 31)
    for x in range(12, 36):
        cv.put(x, 31, cv.c("stone", 3 if (x % 6 != 0) else 2))
    return cv.im


def _paint_mossy_terrace_plinth_span(
    cv: PixCanvas,
    x0: int,
    x1: int,
    *,
    left_cap: bool = False,
    right_cap: bool = False,
) -> None:
    """Shared 1x1 (`16px` tall) 3/4 weathered mossy limestone terrace plinth painter (`y=0..15`, P8)."""
    # 3/4 Top walkable terrace coping slab (`y=0..3`)
    for x in range(x0, x1 + 1):
        joint = (x % 8 == 0)
        mossy = (_hash2d(x, 1, 91) < 42)
        cv.put(x, 0, cv.c("moss", 4) if mossy else cv.c("cream", 6 if not joint else 4))
        cv.put(x, 1, cv.c("cream", 5 if not joint else 4))
        cv.put(x, 2, cv.c("stone", 4))
        cv.put(x, 3, cv.c("stone", 2))

    # Battered heavy weathered limestone retaining masonry (`y=4..13`)
    _paint_limestone_ashlar(cv, x0, 4, x1, 13, seed=44, shade_bias=-1, moss_density=58)

    if left_cap:
        for y in range(0, 14):
            cv.put(x0, y, cv.c("cream", 6 if y <= 2 else 5))
            cv.put(x0 + 1, y, cv.c("cream", 5 if y <= 2 else 4))
    if right_cap:
        for y in range(0, 14):
            cv.put(x1 - 1, y, cv.c("stone", 3 if y <= 2 else 2))
            cv.put(x1, y, cv.c("pavement", 1))

    # Lush creeping base moss tufts + P8 dark granite ground-contact shadow (`y=14..15`, botLum <= 62 <= 95!)
    _paint_plinth_molding_2px(cv, x0, x1, 15)


def make_plinth_moss_l(ramps: Ramps) -> Image.Image:
    """19. `plinth_moss_l` (1x1T = 16x16px, porch_left, grounded=True):
    Left 3/4 weathered mossy stone terrace plinth (`x=3..15`, 2px eave inset, grounded to y=15, P8)."""
    cv = PixCanvas(16, 16, ramps)
    _paint_mossy_terrace_plinth_span(cv, 3, 15, left_cap=True, right_cap=False)
    return cv.im


def make_plinth_moss_mid(ramps: Ramps) -> Image.Image:
    """20. `plinth_moss_mid` (1x1T = 16x16px, porch_mid, grounded=True):
    0-inset repeatable 3/4 weathered mossy stone terrace plinth (`x=0..15`, P3 seamless, P8)."""
    cv = PixCanvas(16, 16, ramps)
    _paint_mossy_terrace_plinth_span(cv, 0, 15, left_cap=False, right_cap=False)
    return cv.im


def make_plinth_moss_r(ramps: Ramps) -> Image.Image:
    """21. `plinth_moss_r` (1x1T = 16x16px, porch_right, grounded=True):
    Right 3/4 weathered mossy stone terrace plinth (`x=0..12`, 2px eave inset, grounded to y=15, P8)."""
    cv = PixCanvas(16, 16, ramps)
    _paint_mossy_terrace_plinth_span(cv, 0, 12, left_cap=False, right_cap=True)
    return cv.im


def make_stair_temple_steps(ramps: Ramps) -> Image.Image:
    """22. `stair_temple_steps` (3x1T = 48x16px, terrace_stair, grounded=True):
    Broad worn mossy limestone sanctuary steps (`x=6..41` = 36px treads) with carved stone
    cheek-blocks (`x=0..5` & `x=42..47`) and C6 overbite top landing (`y=0..15`, P8, C6)."""
    cv = PixCanvas(48, 16, ramps)

    # Flanking mossy stone balustrade cheek-blocks matching `plinth_moss_mid` at outer seams!
    _paint_mossy_terrace_plinth_span(cv, 0, 5, left_cap=False, right_cap=True)
    _paint_mossy_terrace_plinth_span(cv, 42, 47, left_cap=True, right_cap=False)
    # Golden solar stud cap on each cheek newel
    cv.rect(3, 0, 4, 1, cv.c("yellow", 4))
    cv.rect(43, 0, 44, 1, cv.c("yellow", 4))

    # 4 Broad Worn Limestone Sanctuary Stair Treads (`x=6..41, y=0..15`)
    treads = [(0, 3), (4, 7), (8, 11), (12, 15)]
    for s_idx, (ty0, ty1) in enumerate(treads):
        for y in range(ty0, ty1 + 1):
            dy = y - ty0
            for x in range(6, 42):
                seam = ((x + s_idx * 3) % 8 == 0)
                mossy = (_hash2d(x, y, 107) < 32) and (x < 10 or x > 37)
                if y == 14:
                    col = cv.c("pavement", 1)
                elif y == 15:
                    col = cv.c("stone", 0) if (x % 4 != 0) else cv.c("pavement", 0)
                elif mossy:
                    col = cv.c("moss", 3 if dy == 0 else 2)
                elif dy == 0:
                    # Bright sunlit step nose (L ~ 170, direct C6 threshold overbite!)
                    col = cv.c("cream", 6 if (12 <= x <= 35 and not seam) else 5)
                elif dy == 1:
                    col = cv.c("cream", 4) if not seam else cv.c("stone", 3)
                else:
                    col = cv.c("stone", 3 if dy == 2 else 2)
                cv.put(x, y, col)
    return cv.im


# ===========================================================================
# 22-PART REGISTRY & 4 MONUMENTAL NON-BOXY SACRED STRUCTURE BLUEPRINTS
# ===========================================================================

PART_SPECS: list[dict[str, Any]] = [
    {
        "id": "spire_belltower",
        "role": "tower_top",
        "w": 2,
        "h": 3,
        "projection": "pavilion_34",
        "minSideEavePx": 10,
        "fn": make_spire_belltower,
        "desc": "풍화된 고딕 석조·이끼 슬레이트 대성당 종루 첨탑과 쌍아치 종각 개구부 (2x3, pavilion_34)",
    },
    {
        "id": "belfry_pavilion_crown",
        "role": "tower_top",
        "w": 3,
        "h": 2,
        "projection": "pavilion_34",
        "minSideEavePx": 10,
        "fn": make_belfry_pavilion_crown,
        "desc": "이끼 덮인 슬레이트 사모 첨탑과 개방형 고딕 석조 종각 챔버 (3x2, pavilion_34)",
    },
    {
        "id": "hanging_bronze_bell",
        "role": "prop_addon",
        "w": 1,
        "h": 1,
        "fn": make_hanging_bronze_bell,
        "desc": "청록 파티나가 어린 고대 청동 성소 대종 (1x1)",
    },
    {
        "id": "roof_gothic_l",
        "role": "roof_left",
        "w": 2,
        "h": 2,
        "fn": make_roof_gothic_l,
        "desc": "이끼 덮인 풍화 슬레이트·크림 석회암 3/4 고딕 지붕 좌측 (25px 서측 옆처마)",
    },
    {
        "id": "roof_gothic_mA",
        "role": "roof_mid",
        "w": 1,
        "h": 2,
        "fn": make_roof_gothic_mA,
        "desc": "풍화된 슬레이트·크림 석회암 용마루 고딕 지붕 중앙 A (P3)",
    },
    {
        "id": "roof_gothic_mB",
        "role": "roof_mid",
        "w": 1,
        "h": 2,
        "fn": make_roof_gothic_mB,
        "desc": "덩굴·이끼와 석조 리브가 더해진 고딕 슬레이트 지붕 중앙 B (P3)",
    },
    {
        "id": "roof_gothic_r",
        "role": "roof_right",
        "w": 2,
        "h": 2,
        "fn": make_roof_gothic_r,
        "desc": "이끼 덮인 풍화 슬레이트·크림 석회암 3/4 고딕 지붕 우측 (25px 동측 옆처마)",
    },
    {
        "id": "gable_rose_window",
        "role": "gable_front",
        "w": 4,
        "h": 2,
        "fn": make_gable_rose_window,
        "desc": "시간의 신전 원형 스테인드글라스 장미창 고딕 박공 페디먼트 (4x2)",
    },
    {
        "id": "gable_stepped_abbey",
        "role": "crown",
        "w": 3,
        "h": 2,
        "fn": make_gable_stepped_abbey,
        "desc": "황금 태양 문장과 쌍란셋창을 갖춘 계단식 고딕 수도원 박공 크라운 (3x2)",
    },
    {
        "id": "wall_gothic_l",
        "role": "wall_left",
        "w": 1,
        "h": 2,
        "grounded": True,
        "fn": make_wall_gothic_l,
        "desc": "모서리 다듬돌과 덩굴이 드리운 고딕 석회암 좌측 외벽 (2px 처마 인셋, P8)",
    },
    {
        "id": "wall_gothic_ivy_mA",
        "role": "wall_mid",
        "w": 1,
        "h": 2,
        "grounded": True,
        "fn": make_wall_gothic_ivy_mA,
        "desc": "에메랄드 담쟁이덩굴이 타고 내리는 무인셋 고딕 석회암 본당 외벽 A (P3, P8)",
    },
    {
        "id": "wall_buttress_mB",
        "role": "wall_mid",
        "w": 1,
        "h": 2,
        "grounded": True,
        "fn": make_wall_buttress_mB,
        "desc": "계단식 3/4 돌출 부벽 리브가 새겨진 무인셋 고딕 석회암 외벽 B (P3, P8)",
    },
    {
        "id": "wall_gothic_r",
        "role": "wall_right",
        "w": 1,
        "h": 2,
        "grounded": True,
        "fn": make_wall_gothic_r,
        "desc": "음영 모서리 다듬돌과 이끼 줄눈의 고딕 석회암 우측 외벽 (2px 처마 인셋, P8)",
    },
    {
        "id": "bay_lancet_window",
        "role": "window",
        "w": 1,
        "h": 2,
        "grounded": True,
        "fn": make_bay_lancet_window,
        "desc": "첨두아치 스테인드글라스 고딕 란셋창 석회암 외벽 베이 (1x2, P8)",
    },
    {
        "id": "frieze_solar_crest",
        "role": "prop_addon",
        "w": 3,
        "h": 1,
        "fn": make_frieze_solar_crest,
        "desc": "트라이포스풍 황금 날개 태양 부조가 새겨진 석회암 엔타블러처 프리즈 (3x1)",
    },
    {
        "id": "cloister_arch_bay",
        "role": "arcade_bay",
        "w": 2,
        "h": 2,
        "grounded": True,
        "fn": make_cloister_arch_bay,
        "desc": "중앙 석조 소기둥과 3/4 회랑 바닥·봉헌대가 보이는 이끼 낀 고딕 쌍아치 회랑 (2x2, P8)",
    },
    {
        "id": "grand_portal_temple",
        "role": "grand_portal",
        "w": 4,
        "h": 3,
        "grounded": True,
        "fn": make_grand_portal_temple,
        "desc": "시간의 신전 황금 태양 문장 다중 아키볼트 대성문 (26x29px 암실 개구부 + 4칸 대계단, P5/P8/C6)",
    },
    {
        "id": "portal_sacred_arch",
        "role": "portal",
        "w": 3,
        "h": 2,
        "grounded": True,
        "fn": make_portal_sacred_arch,
        "desc": "영웅 스케일(24x28px 암실 개구부) 황금 쐐기돌 성소 고딕 아치문 (3x2, P5/P8)",
    },
    {
        "id": "plinth_moss_l",
        "role": "porch_left",
        "w": 1,
        "h": 1,
        "grounded": True,
        "fn": make_plinth_moss_l,
        "desc": "풍화된 이끼 석회암 테라스 기단 좌측 마감 (1x1, 2px 인셋, P8)",
    },
    {
        "id": "plinth_moss_mid",
        "role": "porch_mid",
        "w": 1,
        "h": 1,
        "grounded": True,
        "fn": make_plinth_moss_mid,
        "desc": "풍화된 이끼 석회암 테라스 기단 중앙 반복 블록 (1x1, 0-인셋, P3/P8)",
    },
    {
        "id": "plinth_moss_r",
        "role": "porch_right",
        "w": 1,
        "h": 1,
        "grounded": True,
        "fn": make_plinth_moss_r,
        "desc": "풍화된 이끼 석회암 테라스 기단 우측 마감 (1x1, 2px 인셋, P8)",
    },
    {
        "id": "stair_temple_steps",
        "role": "terrace_stair",
        "w": 3,
        "h": 1,
        "grounded": True,
        "fn": make_stair_temple_steps,
        "desc": "닳고 이끼 낀 광폭 석회암 성소 돌계단과 조각 소맷돌 (3x1, P8/C6 오버바이트)",
    },
]


BUILDING_SPECS: list[dict[str, Any]] = [
    {
        "id": "temple-of-time-cathedral",
        "slug": "temple-of-time-cathedral",
        "name": "Great Plateau Temple of Time Cathedral",
        "label": "시작의 대지 시간의 신전 대성당 (10×9)",
        "topology": "cruciform_portico",
        "tier": "large",  # 10 * 9 = 90 (72..149)
        "w": 10,
        "h": 9,
        "door": {"dx": 4, "dy": 7, "w": 1, "h": 1},
        "passableCells": [[4, 8], [5, 8]],
        "tags": ["temple-of-time", "cathedral", "sacred-ruins", "gothic", "landmark", "building-gen"],
        "description": "높이 솟은 중앙 고딕 종루 첨탑과 원형 스테인드글라스 장미창 박공, 좌우 부벽 회랑 날개, 전 열 완전 접지된 이끼 석축 기단과 대계단을 갖춘 시간의 신전 대성당.",
        "stamps": [
            # 1) Lower Flanking Buttressed Cloister Wing Walls & Roofs (cols 0..2 & 7..9, rows 4..7)
            {"part": "wall_gothic_l", "x": 0, "y": 6},
            {"part": "cloister_arch_bay", "x": 1, "y": 6},
            {"part": "cloister_arch_bay", "x": 7, "y": 6},
            {"part": "wall_gothic_r", "x": 9, "y": 6},
            {"part": "roof_gothic_l", "x": 0, "y": 4},
            {"part": "roof_gothic_r", "x": 8, "y": 4},
            # 2) Upper Main Nave Clerestory Lancet Windows & Buttress Triforium Backing (cols 2..7, rows 4..5)
            {"part": "bay_lancet_window", "x": 2, "y": 4},
            {"part": "wall_buttress_mB", "x": 3, "y": 4},
            {"part": "wall_gothic_ivy_mA", "x": 4, "y": 4},
            {"part": "wall_gothic_ivy_mA", "x": 5, "y": 4},
            {"part": "wall_buttress_mB", "x": 6, "y": 4},
            {"part": "bay_lancet_window", "x": 7, "y": 4},
            # 3) Upper Mossy Gothic Nave Roof (cols 2..7, rows 2..3) — overlaps lower tiers with cast shadow!
            {"part": "roof_gothic_l", "x": 2, "y": 2},
            {"part": "roof_gothic_mA", "x": 4, "y": 2},
            {"part": "roof_gothic_mB", "x": 5, "y": 2},
            {"part": "roof_gothic_r", "x": 6, "y": 2},
            # 4) Soaring Central Crumbling Belltower Spire & Arched Rose-Window Gothic Gable
            {"part": "spire_belltower", "x": 4, "y": 0},
            {"part": "gable_rose_window", "x": 3, "y": 3},
            # 5) COMPLETE Mossy Stone Terrace Plinths across cols 0..2 & 7..9 + Monumental 4x3 Portal & Steps (cols 3..6, rows 6..8)!
            {"part": "plinth_moss_l", "x": 0, "y": 8},
            {"part": "plinth_moss_mid", "x": 1, "y": 8},
            {"part": "plinth_moss_mid", "x": 2, "y": 8},
            {"part": "grand_portal_temple", "x": 3, "y": 6},
            {"part": "plinth_moss_mid", "x": 7, "y": 8},
            {"part": "plinth_moss_mid", "x": 8, "y": 8},
            {"part": "plinth_moss_r", "x": 9, "y": 8},
        ],
    },
    {
        "id": "temple-ruin-sanctuary",
        "slug": "temple-ruin-sanctuary",
        "name": "Sacred Goddess Sanctuary & Apse Ruin",
        "label": "여신의 성소 예배당과 비대칭 후진 회랑 (7×6)",
        "topology": "asymmetric_tower_l",
        "tier": "medium",  # 7 * 6 = 42 (40..71)
        "w": 7,
        "h": 6,
        "door": {"dx": 2, "dy": 4, "w": 1, "h": 1},
        "tags": ["temple-of-time", "sanctuary", "goddess", "apse", "ruins", "building-gen"],
        "description": "비대칭 아치형 후진 회랑 날개와 황금 태양 문장 프리즈, 담쟁이 부벽과 완전 접지 석축 기단을 갖춘 여신의 성소 예배당.",
        "stamps": [
            # 1) Lower East Asymmetrical Arched Apse Wing (cols 4..6, rows 1..4; (5,0) & (6,0) open sky!)
            {"part": "roof_gothic_mB", "x": 4, "y": 1},
            {"part": "roof_gothic_r", "x": 5, "y": 1},
            {"part": "wall_buttress_mB", "x": 4, "y": 2},
            {"part": "cloister_arch_bay", "x": 4, "y": 3},
            {"part": "wall_gothic_r", "x": 6, "y": 3},
            # 2) Upper West Main Goddess Sanctuary Hall Roof (cols 0..4, rows 0..1) — overlaps lower East roof with cast shadow!
            {"part": "roof_gothic_l", "x": 0, "y": 0},
            {"part": "roof_gothic_mA", "x": 2, "y": 0},
            {"part": "roof_gothic_r", "x": 3, "y": 0},
            # 3) West Buttressed Walls, Gilded Solar Crest Frieze & Hero-Scale Sacred Archway Portal
            {"part": "wall_gothic_l", "x": 0, "y": 2},
            {"part": "wall_gothic_l", "x": 0, "y": 3},
            {"part": "frieze_solar_crest", "x": 1, "y": 2},
            {"part": "portal_sacred_arch", "x": 1, "y": 3},
            # 4) COMPLETE Grounded Mossy Stone Terrace Plinths & Broad Worn Steps across all 7 columns (row 5 -> y=95!)
            {"part": "plinth_moss_l", "x": 0, "y": 5},
            {"part": "stair_temple_steps", "x": 1, "y": 5},
            {"part": "plinth_moss_mid", "x": 4, "y": 5},
            {"part": "plinth_moss_mid", "x": 5, "y": 5},
            {"part": "plinth_moss_r", "x": 6, "y": 5},
        ],
    },
    {
        "id": "royal-guard-chapel",
        "slug": "royal-guard-chapel",
        "name": "Royal Guard's Limestone Abbey Chapel",
        "label": "왕실 근위대 고딕 석조 수도원 예배당 (6×6)",
        "topology": "terrace_acropolis",
        "tier": "small",  # 6 * 6 = 36 (<40)
        "w": 6,
        "h": 6,
        "door": {"dx": 2, "dy": 4, "w": 1, "h": 1},
        "tags": ["temple-of-time", "chapel", "abbey", "royal-guard", "castle-town", "building-gen"],
        "description": "계단식 고딕 석회암 박공과 스테인드글라스 란셋창, 넓은 아치 출입구와 전 열 접지 석축 기단을 갖춘 근위대 수도원 예배당.",
        "stamps": [
            # 1) Full 6-tile Weathered Mossy Gothic Slate Abbey Roof (cols 0..5, rows 1..2; (0,0),(4,0),(5,0) open sky!)
            {"part": "roof_gothic_l", "x": 0, "y": 1},
            {"part": "roof_gothic_mA", "x": 2, "y": 1},
            {"part": "roof_gothic_mB", "x": 3, "y": 1},
            {"part": "roof_gothic_r", "x": 4, "y": 1},
            # 2) Soaring Stepped Gothic Abbey Gable Crown (cols 1..3, rows 0..1)
            {"part": "gable_stepped_abbey", "x": 1, "y": 0},
            # 3) Knight's Hall Limestone Nave Walls, Stained-Glass Lancet Window & Wide Sacred Arch Portal (rows 3..4)
            {"part": "wall_gothic_l", "x": 0, "y": 3},
            {"part": "portal_sacred_arch", "x": 1, "y": 3},
            {"part": "bay_lancet_window", "x": 4, "y": 3},
            {"part": "wall_gothic_r", "x": 5, "y": 3},
            # 4) COMPLETE Grounded Mossy Stone Terrace Plinths & Broad Worn Steps across all 6 columns (row 5 -> y=95!)
            {"part": "plinth_moss_l", "x": 0, "y": 5},
            {"part": "stair_temple_steps", "x": 1, "y": 5},
            {"part": "plinth_moss_mid", "x": 4, "y": 5},
            {"part": "plinth_moss_r", "x": 5, "y": 5},
        ],
    },
    {
        "id": "sacred-bell-pavilion",
        "slug": "sacred-bell-pavilion",
        "name": "Sacred Sanctuary Bell Pavilion Tower",
        "label": "고대 청동 대종 성소 종각 파빌리온 (5×6)",
        "topology": "arcade_hall",
        "tier": "small",  # 5 * 6 = 30 (<40)
        "w": 5,
        "h": 6,
        "door": {"dx": 2, "dy": 4, "w": 1, "h": 1},
        "tags": ["temple-of-time", "belfry", "bell-tower", "pavilion", "shrine", "building-gen"],
        "description": "개방형 고딕 석조 종각 안에 매달린 청동 대종과 황금 태양 프리즈, 접지된 성소 아치와 돌계단을 갖춘 종각 파빌리온.",
        "stamps": [
            # 1) Lower Flanking Mossy Gothic Eave Skirt (cols 0..4, rows 1..2; (0,0) & (4,0) open sky!)
            {"part": "roof_gothic_l", "x": 0, "y": 1},
            {"part": "roof_gothic_mA", "x": 2, "y": 1},
            {"part": "roof_gothic_r", "x": 3, "y": 1},
            # 2) Central Gilded Solar Frieze + Open-Arch Belfry Spire Crown + Suspended Bronze Sanctuary Bell
            {"part": "frieze_solar_crest", "x": 1, "y": 2},
            {"part": "belfry_pavilion_crown", "x": 1, "y": 0},
            {"part": "hanging_bronze_bell", "x": 2, "y": 1},
            # 3) Grounded Buttressed Side Piers & Hero-Scale Stepped Sanctuary Archway (rows 3..4)
            {"part": "wall_gothic_l", "x": 0, "y": 3},
            {"part": "portal_sacred_arch", "x": 1, "y": 3},
            {"part": "wall_gothic_r", "x": 4, "y": 3},
            # 4) COMPLETE Grounded Mossy Stone Terrace Plinths & Worn Steps across all 5 columns (row 5 -> y=95!)
            {"part": "plinth_moss_l", "x": 0, "y": 5},
            {"part": "stair_temple_steps", "x": 1, "y": 5},
            {"part": "plinth_moss_r", "x": 4, "y": 5},
        ],
    },
]


# ===========================================================================
# RAMP-PRESERVED ROOF OVERLAP CAST SHADOW, DEDUPLICATION & VQA INVARIANTS
# ===========================================================================


def build_ramp_shadow_lut(ramps: Ramps) -> dict[tuple[RGBA, int], RGBA]:
    """Deterministic ramp-preserving drop-shadow LUT (`step in {1, 2}`, never pure black or alpha<255)."""
    priority_ramps = [
        "kawara",
        "tile",
        "ibushi",
        "cream",
        "stone",
        "flagstone",
        "pavement",
        "moss",
        "foliage",
        "yellow",
        "orange",
        "blue",
        "teal",
        "wood",
        "cedar",
    ]
    ordered = [r for r in priority_ramps if r in ramps] + [r for r in ramps if r not in priority_ramps]
    owner: dict[RGBA, tuple[str, int]] = {}
    for rname in ordered:
        for idx, col in enumerate(ramps[rname]):
            if col not in owner:
                owner[col] = (rname, idx)

    lut: dict[tuple[RGBA, int], RGBA] = {}
    for col, (rname, idx) in owner.items():
        arr = ramps[rname]
        for step in (1, 2):
            # Clamp to index >= 1 so cast shadows never inflate dark0 ink ratios!
            n_idx = max(1 if len(arr) > 2 else 0, idx - step)
            lut[(col, step)] = arr[n_idx]
    return lut


def composite_upper_over_lower_roof_shadows(
    bspec: dict[str, Any],
    part_defs_map: dict[str, dict[str, Any]],
    part_images: dict[str, Image.Image],
    shadow_lut: dict[tuple[RGBA, int], RGBA],
) -> Image.Image:
    """Composite building stamps while casting a crisp 2-3px SE ramp-preserved shadow wherever
    an upper roof/tower/gable overlaps a lower wing roof (ZERO guillotine cuts, ZERO slits!)."""
    tw, th = int(bspec["w"]), int(bspec["h"])
    W, H = tw * T, th * T
    canvas = Image.new("RGBA", (W, H), CLEAR)

    expanded: list[dict[str, Any]] = []
    for op in bspec["stamps"]:
        expanded.extend(_expand_macro(op))

    upper_caster_roles = {"roof_left", "roof_mid", "roof_right", "tower_top", "gable_front", "crown"}
    roof_ys = sorted({
        int(st["y"])
        for st in expanded
        if str(part_defs_map[str(st["part"])].get("role", "")) in {"roof_left", "roof_mid", "roof_right"}
    })
    min_roof_y = roof_ys[0] if roof_ys else 0

    for st in expanded:
        pid = str(st["part"])
        pim = part_images[pid]
        sx, sy = int(st["x"]) * T, int(st["y"]) * T
        role = str(part_defs_map[pid].get("role", ""))
        casts_shadow = (
            role in {"tower_top", "gable_front", "crown"}
            or (role in {"roof_left", "roof_mid", "roof_right"} and len(roof_ys) >= 2 and int(st["y"]) == min_roof_y)
        )

        if casts_shadow:
            layer = Image.new("RGBA", (W, H), CLEAR)
            layer.alpha_composite(pim, (sx, sy))
            u_a = np.asarray(layer)[:, :, 3] > 0
            c_px = canvas.load()
            y0_s = max(0, sy)
            y1_s = min(H, sy + pim.height + 3)
            x0_s = max(0, sx)
            x1_s = min(W, sx + pim.width + 3)
            for yy in range(y0_s, y1_s):
                for xx in range(x0_s, x1_s):
                    if u_a[yy, xx]:
                        continue
                    cur = c_px[xx, yy]
                    if cur[3] == 0:
                        continue
                    near1 = (
                        (xx > 0 and u_a[yy, xx - 1])
                        or (yy > 0 and u_a[yy - 1, xx])
                        or (xx > 0 and yy > 0 and u_a[yy - 1, xx - 1])
                    )
                    near2 = (
                        (xx > 1 and u_a[yy, xx - 2])
                        or (yy > 1 and u_a[yy - 2, xx])
                        or (xx > 1 and yy > 1 and u_a[yy - 2, xx - 2])
                    )
                    step = 2 if near1 else (1 if near2 else 0)
                    if step > 0:
                        c_px[xx, yy] = shadow_lut.get((cur, step), cur)
            canvas.alpha_composite(layer, (0, 0))
        else:
            canvas.alpha_composite(pim, (sx, sy))

    return canvas


def compute_tile_dedup_stats(images: dict[str, Image.Image]) -> dict[str, Any]:
    """Count active 16x16 cells vs unique 16x16 pixel-hash tiles across all 4 structures."""
    total_cells = 0
    non_empty_cells = 0
    unique_hashes: set[str] = set()
    per_building: dict[str, dict[str, int]] = {}

    for bid, im in images.items():
        tw, th = im.width // T, im.height // T
        b_non_empty = 0
        b_unique: set[str] = set()
        arr = np.asarray(im)
        for ty in range(th):
            for tx in range(tw):
                total_cells += 1
                cell = arr[ty * T : (ty + 1) * T, tx * T : (tx + 1) * T]
                if not (cell[:, :, 3] > 0).any():
                    continue
                non_empty_cells += 1
                b_non_empty += 1
                digest = hashlib.sha256(cell.tobytes()).hexdigest()
                unique_hashes.add(digest)
                b_unique.add(digest)
        per_building[bid] = {
            "gridCells": tw * th,
            "nonEmptyCells": b_non_empty,
            "uniqueCellsWithinBuilding": len(b_unique),
        }

    saved = non_empty_cells - len(unique_hashes)
    pct = (100.0 * saved / non_empty_cells) if non_empty_cells else 0.0
    return {
        "totalGridCells": total_cells,
        "nonEmpty16x16Cells": non_empty_cells,
        "unique16x16Tiles": len(unique_hashes),
        "unique_tiles_16x16": len(unique_hashes),
        "dedupSavedCells": saved,
        "dedupSavingsPct": round(pct, 1),
        "perBuilding": per_building,
    }


def verify_wave5_vqa_invariants(
    assembled_images: dict[str, Image.Image],
    dedup_stats: dict[str, Any],
) -> dict[str, dict[str, Any]]:
    """Enforce EVERY Wave 4/5 VQA invariant up-front (Zero Redo Target!):
      1. `unique_tiles_16x16 <= 115` across all 4 structures
      2. 100% Grounded Bottom Row (`y_bot == H - 1`) across every single column & continuous `x=3..W-4`
      3. Zero Canvas Edge Clipping (`[1..W-2, 1..H-1]`: `x=0`, `x=W-1`, and `y=0` 100% transparent)
      4. Zero Enclosed Holes & Zero Vertical Background Slits (`holes == 0`, `slits == 0`)
      5. Hero 24x32 Scale (`>= 22x28px` clear contiguous dark sanctuary doorway opening!)
    """
    uniq = dedup_stats["unique_tiles_16x16"]
    if uniq > 115:
        raise RuntimeError(f"Tile deduplication budget exceeded: unique_tiles_16x16={uniq} > 115")

    metrics: dict[str, dict[str, Any]] = {}

    for bspec in BUILDING_SPECS:
        bid = bspec["id"]
        im = assembled_images[bid]
        arr = np.asarray(im)
        alpha = arr[:, :, 3] > 0
        lum = luminance_map(arr)
        H, W = alpha.shape
        tw = W // T

        # 1) Zero Canvas Edge Clipping: closed strictly inside `[1..W-2, 1..H-1]`
        if alpha[0, :].any():
            raise RuntimeError(f"VQA edge-clipping FAILED ({bid}): opaque pixel on top edge y=0!")
        if alpha[:, 0].any():
            raise RuntimeError(f"VQA edge-clipping FAILED ({bid}): opaque pixel on left edge x=0!")
        if alpha[:, W - 1].any():
            raise RuntimeError(f"VQA edge-clipping FAILED ({bid}): opaque pixel on right edge x={W - 1}!")

        # 2) 100% Grounded Bottom Row (`y_bot == H - 1`) across every tile column & continuous `x=3..W-4`
        for tx in range(tw):
            col_a = alpha[:, tx * T : (tx + 1) * T]
            if not col_a.any():
                raise RuntimeError(f"VQA grounding FAILED ({bid}): tile column {tx} is completely empty!")
            ys_col = np.where(col_a.any(axis=1))[0]
            y_bot_col = int(ys_col[-1])
            if y_bot_col != H - 1:
                raise RuntimeError(
                    f"VQA grounding FAILED ({bid}): column {tx} floats at y_bot={y_bot_col} != {H - 1}!"
                )
        ungrounded_xs = [x for x in range(3, W - 3) if not alpha[H - 1, x]]
        if ungrounded_xs:
            raise RuntimeError(
                f"VQA grounding FAILED ({bid}): bottom row y={H - 1} has gaps at x={ungrounded_xs[:10]}!"
            )

        # 3) Zero Enclosed Transparent Holes
        padded = np.pad(~alpha, 1, constant_values=True)
        vis = np.zeros_like(padded, dtype=bool)
        q = deque([(0, 0)])
        vis[0, 0] = True
        while q:
            yy, xx = q.popleft()
            for dy_n, dx_n in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                ny, nx = yy + dy_n, xx + dx_n
                if 0 <= ny < H + 2 and 0 <= nx < W + 2 and padded[ny, nx] and not vis[ny, nx]:
                    vis[ny, nx] = True
                    q.append((ny, nx))
        holes = int(((~alpha) & (~vis[1:-1, 1:-1])).sum())
        if holes != 0:
            raise RuntimeError(f"VQA holes FAILED ({bid}): {holes}px enclosed transparent hole(s)!")

        # 4) Zero Vertical Slits (`slits == 0`): forbid any internal vertical transparent slit/crack
        #    trapped under an upper roof/eave AND flanked on both left and right by building mass!
        slits = 0
        for xx in range(W):
            ys = np.where(alpha[:, xx])[0]
            if ys.size > 0:
                y0_c, y1_c = int(ys[0]), int(ys[-1])
                for yy in range(y0_c + 1, y1_c):
                    if not alpha[yy, xx] and bool(alpha[yy, :xx].any()) and bool(alpha[yy, xx + 1 :].any()):
                        slits += 1
                        break
        if slits != 0:
            raise RuntimeError(f"VQA vertical slit FAILED ({bid}): slits={slits} columns have vertical slits!")

        # 5) Hero 24x32 Doorway Scale: clear contiguous dark rectangle >= 22px wide x >= 28px tall!
        dx, dy = bspec["door"]["dx"], bspec["door"]["dy"]
        px0 = max(0, (dx - 1) * T)
        px1 = min(W, (dx + 3) * T)
        py0 = max(0, (dy - 2) * T)
        py1 = min(H, (dy + 1) * T + 4)
        sub_dark = alpha[py0:py1, px0:px1] & (lum[py0:py1, px0:px1] <= 48.0)

        best_w, best_h = 0, 0
        sh, sw = sub_dark.shape
        for cand_w in range(22, min(32, sw + 1)):
            for xl in range(0, sw - cand_w + 1):
                row_ok = sub_dark[:, xl : xl + cand_w].all(axis=1)
                run = 0
                max_run = 0
                for ok in row_ok:
                    run = (run + 1) if ok else 0
                    if run > max_run:
                        max_run = run
                if max_run >= 28 and (cand_w * max_run > best_w * best_h):
                    best_w, best_h = cand_w, max_run

        if best_w < 22 or best_h < 28:
            raise RuntimeError(
                f"VQA Hero doorway scale FAILED ({bid}): clear dark opening is <22x28px "
                f"(best={best_w}x{best_h}px around door_tile={[dx, dy]})!"
            )

        ys_all, xs_all = np.where(alpha)
        metrics[bid] = {
            "bbox": [int(xs_all.min()), int(ys_all.min()), int(xs_all.max()), int(ys_all.max())],
            "y_bot": int(ys_all.max()),
            "H_minus_1": H - 1,
            "holes": holes,
            "slits": slits,
            "dark_door_px": [best_w, best_h],
        }

    return metrics


# ===========================================================================
# 4x VISUAL QA SHEET RENDERER (MOSSY GRASS + COBBLE PLAZA + 24x32 HERO)
# ===========================================================================


def extract_hero_24x32() -> Image.Image:
    """Extract front-facing idle 24x32 Hero sprite from FantasyPeople1.png."""
    sheet = Image.open(CHARSET_PATH).convert("RGBA")
    hero = sheet.crop((24, 64, 48, 96))
    if not np.asarray(hero)[:, :, 3].any():
        hero = sheet.crop((24, 0, 48, 32))
    return hero


def load_sacred_ruins_terrain(ramps: Ramps) -> tuple[list[Image.Image], list[Image.Image], Image.Image]:
    """Load real Wild-Frontier meadow grass (`hyrule-steppe`) & mossy ancient stone road (`village-cobble-road`)."""
    grass_tiles: list[Image.Image] = []
    grass_m64 = MASTERS_DIR / "hyrule-steppe_master64.png"
    grass_single = TERRAIN_DIR / "grass-meadow" / "m_255.png"
    if grass_single.is_file():
        gt = Image.open(grass_single).convert("RGBA")
        grass_tiles = [gt] * 16
    elif grass_m64.is_file():
        m64 = Image.open(grass_m64).convert("RGBA")
        for by in range(4):
            for bx in range(4):
                grass_tiles.append(m64.crop((bx * T, by * T, (bx + 1) * T, (by + 1) * T)))
    else:
        cv = PixCanvas(16, 16, ramps)
        cv.rect(0, 0, 15, 15, cv.c("lawn", 2))
        grass_tiles = [cv.im] * 16

    cobble_tiles: list[Image.Image] = []
    cobble_m64 = MASTERS_DIR / "village-cobble-road_master64.png"
    cobble_single = TERRAIN_DIR / "village-cobble-road" / "m_255.png"
    if cobble_m64.is_file():
        m64 = Image.open(cobble_m64).convert("RGBA")
        for by in range(4):
            for bx in range(4):
                cobble_tiles.append(m64.crop((bx * T, by * T, (bx + 1) * T, (by + 1) * T)))
    elif cobble_single.is_file():
        ct = Image.open(cobble_single).convert("RGBA")
        cobble_tiles = [ct] * 16
    else:
        cv = PixCanvas(16, 16, ramps)
        cv.rect(0, 0, 15, 15, cv.c("stone", 3))
        cobble_tiles = [cv.im] * 16

    ruin_p = TERRAIN_DIR / "limestone-cave-floor" / "m_255.png"
    if ruin_p.is_file():
        ruin_tile = Image.open(ruin_p).convert("RGBA")
    else:
        ruin_tile = cobble_tiles[0]

    return grass_tiles, cobble_tiles, ruin_tile


def render_4x_vqa_sheet(
    part_images: dict[str, Image.Image],
    assembled_images: dict[str, Image.Image],
    dedup_stats: dict[str, Any],
    vqa_metrics: dict[str, dict[str, Any]],
    ramps: Ramps,
) -> None:
    """Render crisp 4x Visual QA Sheet: all 22 labeled parts @ 4x + all 4 assembled sacred
    structures @ 4x on mossy grass/cobble terrain with 24x32 Hero right beside EVERY doorway."""
    QA_SHEET_PATH.parent.mkdir(parents=True, exist_ok=True)
    font = ImageFont.load_default()
    hero = extract_hero_24x32()
    grass_tiles, cobble_tiles, ruin_tile = load_sacred_ruins_terrain(ramps)

    SCALE = 4
    COLS = 6
    CELL_W, CELL_H = 276, 236
    GAP = 12
    PAD = 24
    SHEET_W = PAD * 2 + COLS * CELL_W + (COLS - 1) * GAP  # 1764px

    rows_parts = math.ceil(len(PART_SPECS) / COLS)  # 4 rows x 6 cols (22 parts)
    top_sec_h = 84 + rows_parts * (CELL_H + GAP)

    # Build 2x2 grid of crisp 4x In-World Great Plateau Sacred Ruins Diorama Cards (each 12x11T = 192x176 -> 768x704 @ 4x)
    dioramas_4x: list[tuple[dict[str, Any], Image.Image]] = []
    for bspec in BUILDING_SPECS:
        bid = bspec["id"]
        bim = assembled_images[bid]
        bw, bh = bspec["w"], bspec["h"]
        map_tw, map_th = 12, 11
        native = Image.new("RGBA", (map_tw * T, map_th * T), (0, 0, 0, 255))

        bx0 = (map_tw - bw) // 2
        by0 = 1 if bh <= 7 else 0
        door_gx = bx0 + bspec["door"]["dx"]
        # For 10x9 Cathedral (4-tile portal at x=3..6), center of portal steps is between door_gx and door_gx+1
        portal_center_px = (
            (bx0 + 5) * T if bid == "temple-of-time-cathedral" else (door_gx * T + 8)
        )

        for ty in range(map_th):
            for tx in range(map_tw):
                native.paste(grass_tiles[(ty % 4) * 4 + (tx % 4)], (tx * T, ty * T))
                # Ancient worn cobblestone sacred avenue & forecourt leading to temple steps
                in_forecourt = (
                    (by0 + bh - 1 <= ty <= by0 + bh and bx0 <= tx < bx0 + bw)
                    or (ty >= by0 + bh - 1 and abs((tx * T + 8) - portal_center_px) <= 24)
                )
                in_ruin_verge = (
                    ty == by0 + bh and (tx == bx0 - 1 or tx == bx0 + bw)
                )
                if in_forecourt:
                    native.paste(cobble_tiles[(ty % 4) * 4 + (tx % 4)], (tx * T, ty * T))
                elif in_ruin_verge:
                    native.paste(ruin_tile, (tx * T, ty * T))

        native.alpha_composite(bim, (bx0 * T, by0 * T))

        # Place 24x32 Hero standing right beside EVERY doorway & entry stair (zero doorway occlusion!)
        hx = portal_center_px + 14
        hy = (by0 + bh) * T - 26
        native.alpha_composite(hero, (hx, hy))

        d4 = native.resize((native.width * SCALE, native.height * SCALE), Image.NEAREST)
        dioramas_4x.append((bspec, d4))

    dio_card_w = (SHEET_W - PAD * 2 - 20) // 2  # 848px
    dio_card_h = 704 + 62
    bot_sec_h = 44 + 2 * (dio_card_h + 16)
    SHEET_H = top_sec_h + bot_sec_h + 20

    bg_col = (19, 22, 32, 255)
    card_col = (29, 34, 48, 255)
    border_col = (96, 108, 128, 255)
    chk_a = (38, 44, 60, 255)
    chk_b = (48, 55, 74, 255)
    txt_gold = (246, 226, 164, 255)
    txt_main = (240, 242, 246, 255)
    txt_green = (158, 228, 178, 255)
    txt_muted = (176, 186, 204, 255)

    sheet = Image.new("RGBA", (SHEET_W, SHEET_H), bg_col)
    dr = ImageDraw.Draw(sheet)

    # Header & Deduplication Banner
    dr.text(
        (PAD, 16),
        "WILD-FRONTIER W5-B2: TEMPLE OF TIME & SACRED RUINS MODULAR ARCHITECTURE KIT (4x VQA SHEET)",
        fill=txt_gold,
        font=font,
    )
    dr.text(
        (PAD, 36),
        f"Palette: fable-city.json LOCKED (pv=0, av=0, #000000=0px) | Gates: P1~P10 & C1~C8 100% PASS | "
        f"y_bot == H-1 (100% Grounded) | slits=0 | holes=0 | Edge Safety [1..W-2, 1..H-1]",
        fill=txt_green,
        font=font,
    )
    dr.text(
        (PAD, 54),
        f"22 Modular 16px-Grid Parts @ 4x + 4 Sacred Structures @ 4x | 16x16 Tile Dedup: "
        f"{dedup_stats['nonEmpty16x16Cells']} active cells -> {dedup_stats['unique_tiles_16x16']} unique tiles "
        f"(<=115 budget, -{dedup_stats['dedupSavingsPct']}% saved!)",
        fill=txt_main,
        font=font,
    )

    # Top Panel: 22 Labeled Modular Parts @ 4x
    for idx, pspec in enumerate(PART_SPECS):
        pid = pspec["id"]
        pim = part_images[pid]
        r_i, c_i = divmod(idx, COLS)
        cx0 = PAD + c_i * (CELL_W + GAP)
        cy0 = 78 + r_i * (CELL_H + GAP)
        dr.rectangle([cx0, cy0, cx0 + CELL_W, cy0 + CELL_H], fill=card_col, outline=border_col)

        p4 = pim.resize((pim.width * SCALE, pim.height * SCALE), Image.NEAREST)
        bx = cx0 + (CELL_W - p4.width) // 2
        by = cy0 + 24 + (CELL_H - 46 - p4.height) // 2

        for ty in range(0, p4.height, 16):
            for tx in range(0, p4.width, 16):
                cc = chk_a if ((tx // 16 + ty // 16) % 2 == 0) else chk_b
                dr.rectangle(
                    [bx + tx, by + ty, bx + min(p4.width, tx + 16) - 1, by + min(p4.height, ty + 16) - 1],
                    fill=cc,
                )

        sheet.alpha_composite(p4, (bx, by))
        for gx in range(0, p4.width + 1, T * SCALE):
            dr.line([(bx + gx, by), (bx + gx, by + p4.height)], fill=(255, 255, 255, 34))
        for gy in range(0, p4.height + 1, T * SCALE):
            dr.line([(bx, by + gy), (bx + p4.width, by + gy)], fill=(255, 255, 255, 34))

        dr.text((cx0 + 8, cy0 + 6), f"{idx + 1:02d}. {pid}", fill=txt_gold, font=font)
        dr.text(
            (cx0 + 8, cy0 + CELL_H - 18),
            f"{pim.width}x{pim.height}px ({pspec['w']}x{pspec['h']}T) [{pspec['role']}]",
            fill=txt_muted,
            font=font,
        )

    # Bottom Panel: 4 Assembled Non-Boxy Sacred Structures @ 4x on Mossy Grass & Cobble Plaza + 24x32 Hero
    sec2_y = top_sec_h + 10
    dr.text(
        (PAD, sec2_y),
        "4x ASSEMBLED SACRED STRUCTURES ON MOSSY GRASS & COBBLE PLAZA (24x32 Hero Standing Beside Every >=22x28px Doorway)",
        fill=txt_gold,
        font=font,
    )

    for bi, (bspec, d4) in enumerate(dioramas_4x):
        bid = bspec["id"]
        st = dedup_stats["perBuilding"][bid]
        vm = vqa_metrics[bid]
        d = bspec["door"]
        r_i, c_i = divmod(bi, 2)
        dx0 = PAD + c_i * (dio_card_w + 20)
        dy0 = sec2_y + 26 + r_i * (dio_card_h + 16)
        dr.rectangle([dx0, dy0, dx0 + dio_card_w, dy0 + dio_card_h], fill=card_col, outline=border_col)
        dr.text(
            (dx0 + 12, dy0 + 7),
            f"{bid}.png - {bspec['name']} ({bspec['w']}x{bspec['h']}T = {bspec['w']*16}x{bspec['h']*16}px)",
            fill=txt_main,
            font=font,
        )
        dr.text(
            (dx0 + 12, dy0 + 24),
            f"topology={bspec['topology']} | door_tile={[d['dx'], d['dy']]} | dark_door={vm['dark_door_px'][0]}x{vm['dark_door_px'][1]}px | "
            f"y_bot={vm['y_bot']}/{vm['H_minus_1']} | slits={vm['slits']} | uniq_16x16={st['uniqueCellsWithinBuilding']}",
            fill=txt_green,
            font=font,
        )
        ix = dx0 + (dio_card_w - d4.width) // 2
        iy = dy0 + 46
        sheet.alpha_composite(d4, (ix, iy))
        dr.rectangle([ix - 1, iy - 1, ix + d4.width, iy + d4.height], outline=border_col)

    sheet.save(QA_SHEET_PATH)


# ===========================================================================
# MAIN PIPELINE: AUTHOR -> VERIFY GATES -> ASSEMBLE -> MANIFEST -> 4x QA
# ===========================================================================


def main() -> int:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    ASSEMBLED_DIR.mkdir(parents=True, exist_ok=True)

    ramps = load_ramps(PALETTE_PATH)
    shadow_lut = build_ramp_shadow_lut(ramps)
    ogv2_pal = load_ogv2_palette(PALETTE_PATH)
    bgen_pal = load_bgen_palette(PALETTE_PATH)

    part_images: dict[str, Image.Image] = {}
    part_defs_map: dict[str, dict[str, Any]] = {}
    manifest_parts: list[dict[str, Any]] = []

    print(f"=== [1/4] Authoring & Verifying {len(PART_SPECS)} Modular Temple of Time Parts ===")
    for pspec in PART_SPECS:
        pid = pspec["id"]
        im = pspec["fn"](ramps)
        exp_size = (int(pspec["w"]) * T, int(pspec["h"]) * T)
        if im.size != exp_size:
            raise RuntimeError(f"Part {pid} size mismatch: got {im.size}, expected {exp_size}")

        out_p = PARTS_DIR / f"{pid}.png"
        im.save(out_p)
        part_images[pid] = im

        res = verify_sprite(out_p, ogv2_pal, forbid_pure_black=True)
        if not res.ok or res.palette_violations or res.alpha_violations or res.pure_black_pixels:
            raise RuntimeError(
                f"verify_sprite FAILED on part {pid}: pv={res.palette_violations} "
                f"av={res.alpha_violations} blk={res.pure_black_pixels} errors={res.errors}"
            )

        pdef = {k: v for k, v in pspec.items() if k not in ("fn", "desc")}
        pdef["file"] = f"{pid}.png"
        part_defs_map[pid] = pdef

        manifest_parts.append({
            "id": pid,
            "file": f"parts/{pid}.png",
            "role": pspec["role"],
            "width": pspec["w"],
            "height": pspec["h"],
            "width_tiles": pspec["w"],
            "height_tiles": pspec["h"],
            "widthPx": im.width,
            "heightPx": im.height,
            "description": pspec["desc"],
        })
        print(
            f"  [PASS] parts/{pid}.png ({im.width}x{im.height}px, {pspec['w']}x{pspec['h']}T, "
            f"role={pspec['role']}) pv=0 av=0 blk=0"
        )

    p_errs, p_warns = verify_parts_collection(list(part_defs_map.values()), PARTS_DIR, bgen_pal)
    if p_errs:
        raise RuntimeError("building-gen P1~P10 part gates FAILED:\n  - " + "\n  - ".join(p_errs))
    for w in p_warns:
        print(f"  [WARN] {w}")
    print(f"  [PASS] All {len(PART_SPECS)} parts passed building-gen P1~P10 gates (0 errors)")

    print(f"\n=== [2/4] Assembling & Verifying {len(BUILDING_SPECS)} Non-Boxy Sacred Structures ===")
    assembled_images: dict[str, Image.Image] = {}
    compounds_by_id: dict[str, Any] = {}
    parts_used_by_id: dict[str, list[str]] = {}
    used_topologies: set[str] = set()

    for bspec in BUILDING_SPECS:
        bid = bspec["id"]
        comp, c_errs = assemble_compound(bspec, part_defs_map, part_images)
        if c_errs:
            raise RuntimeError(f"building-gen C1~C8 compound gates FAILED on {bid}:\n  - " + "\n  - ".join(c_errs))

        # Apply clean upper-over-lower ramp-preserved roof overlap cast shadow
        final_im = composite_upper_over_lower_roof_shadows(bspec, part_defs_map, part_images, shadow_lut)
        out_b = ASSEMBLED_DIR / f"{bid}.png"
        final_im.save(out_b)
        assembled_images[bid] = final_im
        compounds_by_id[bid] = comp
        used_topologies.add(comp.topology)

        res = verify_sprite(out_b, ogv2_pal, forbid_pure_black=True)
        if not res.ok or res.palette_violations or res.alpha_violations or res.pure_black_pixels:
            raise RuntimeError(
                f"verify_sprite FAILED on assembled building {bid}: pv={res.palette_violations} "
                f"av={res.alpha_violations} blk={res.pure_black_pixels} errors={res.errors}"
            )

        expanded_ops: list[dict[str, Any]] = []
        for op in bspec["stamps"]:
            expanded_ops.extend(_expand_macro(op))
        parts_used_by_id[bid] = list(dict.fromkeys(str(st["part"]) for st in expanded_ops))

    if len(used_topologies) < 3:
        raise RuntimeError(f"C4 topology diversity FAILED: {sorted(used_topologies)}")

    print("\n=== [3/4] 16x16 Tile-Hash Deduplication & Wave 5 VQA Invariants ===")
    dedup = compute_tile_dedup_stats(assembled_images)
    vqa_metrics = verify_wave5_vqa_invariants(assembled_images, dedup)

    manifest_buildings: list[dict[str, Any]] = []
    for bspec in BUILDING_SPECS:
        bid = bspec["id"]
        im = assembled_images[bid]
        comp = compounds_by_id[bid]
        d = bspec["door"]
        b_stat = dedup["perBuilding"][bid]
        vm = vqa_metrics[bid]
        manifest_buildings.append({
            "id": bid,
            "slug": bid,
            "name": bspec["name"],
            "label": bspec["label"],
            "width": bspec["w"],
            "height": bspec["h"],
            "width_tiles": bspec["w"],
            "height_tiles": bspec["h"],
            "widthPx": im.width,
            "heightPx": im.height,
            "door_tile": [d["dx"], d["dy"]],
            "door": [d["dx"], d["dy"], d["w"]],
            "file": f"assembled/{bid}.png",
            "parts_used": parts_used_by_id[bid],
            "unique_tiles_16x16": b_stat["uniqueCellsWithinBuilding"],
            "topology": comp.topology,
            "openCellRatio": round(comp.open_cell_ratio, 3),
            "tags": bspec["tags"],
            "description": bspec["description"],
        })
        print(
            f"  [PASS] assembled/{bid}.png ({im.width}x{im.height}px, {bspec['w']}x{bspec['h']}T, "
            f"topology={comp.topology}, openRatio={comp.open_cell_ratio:.2f}) | "
            f"door_tile={[d['dx'], d['dy']]} | dark_door={vm['dark_door_px'][0]}x{vm['dark_door_px'][1]}px | "
            f"y_bot={vm['y_bot']}/{vm['H_minus_1']} | slits={vm['slits']} | holes={vm['holes']} | "
            f"uniq16={b_stat['uniqueCellsWithinBuilding']}"
        )

    manifest_doc = {
        "kit": "temple-of-time",
        "theme": "wild_frontier",
        "palette": "fable-city.json",
        "tileSize": T,
        "unique_tiles_16x16": dedup["unique_tiles_16x16"],
        "parts": manifest_parts,
        "buildings": manifest_buildings,
        "deduplication": dedup,
    }
    MANIFEST_PATH.write_text(json.dumps(manifest_doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(
        f"  [DEDUP] {dedup['nonEmpty16x16Cells']} active 16x16 cells -> "
        f"{dedup['unique_tiles_16x16']} unique 16x16 tiles (<= 115 budget, -{dedup['dedupSavingsPct']}% saved!)"
    )
    print(f"  [WROTE] {MANIFEST_PATH.relative_to(WORKSPACE)}")

    print("\n=== [4/4] Rendering 4x Visual QA Sheet ===")
    render_4x_vqa_sheet(part_images, assembled_images, dedup, vqa_metrics, ramps)
    print(f"  [WROTE] {QA_SHEET_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
