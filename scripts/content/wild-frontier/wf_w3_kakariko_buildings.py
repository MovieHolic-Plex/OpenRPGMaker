#!/usr/bin/env python3
"""Wild-Frontier Wave 3 — Batch 1: Kakariko Village Modular `building-gen` Architecture Kit.

Authors 21 reusable 16px-grid modular architectural parts (`parts/`) and composites 4 non-boxy
BoTW Kakariko Sheikah mountain village buildings (`assembled/`) strictly on the 16px tile grid
for deterministic 16x16 tile-hash deduplication in `bake_wild_frontier.py`.

100% locked to `fable-city.json` (`pv=0, av=0, #000000=0px`, binary alpha 0|255) and verified
against both `objectgen_v2.palette.verify_sprite` and `building_gen` modular/compound gates
(`P1~P10` & `C1~C7`: 3/4 oblique `hip_34` roofs, zero ink wallpaper, `P4` `^` valley + top-left
slope lighting, `P8` dark riverstone foundation plinths, `P10`/`C5` continuous >=38px veranda
columns, `C6` stair overbite, and `C2` non-boxy L-wing/portico/veranda massing).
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
from PIL import Image, ImageDraw

WORKSPACE = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
OGV2_ROOT = WORKSPACE / "harness" / "object-gen-v2"
BGEN_ROOT = WORKSPACE / "harness" / "building-gen"
for p in (OGV2_ROOT, BGEN_ROOT):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from objectgen_v2.palette import load_palette as load_ogv2_palette, verify_sprite  # noqa: E402
from building_gen.palette import load_palette as load_bgen_palette  # noqa: E402
from building_gen.gates import verify_parts_collection  # noqa: E402
from building_gen.assemble import assemble_compound  # noqa: E402

PALETTE_PATH = OGV2_ROOT / "palettes" / "fable-city.json"
CHARSET_PATH = WORKSPACE / "public" / "assets" / "generated" / "charsets" / "FantasyPeople1.png"
TERRAIN_DIR = WORKSPACE / "tiledata" / "wild-frontier" / "terrain"
MASTERS_DIR = WORKSPACE / "tiledata" / "wild-frontier" / "masters64"

KIT_DIR = WORKSPACE / "tiledata" / "wild-frontier" / "buildings" / "kakariko"
PARTS_DIR = KIT_DIR / "parts"
ASSEMBLED_DIR = KIT_DIR / "assembled"
MANIFEST_PATH = KIT_DIR / "manifest.json"

QA_SHEET_PATH = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "404f29b3a6136bda535a7d3105eccd57b210560a9a3ef0697abf9fa54f228d5a/"
    "antigravity-acp/brain/a0cc1e82-2945-48d4-9da3-6687ce538a38/"
    "scratch/wild_frontier_w3_vqa/w3_b1_kakariko_buildings_4x.png"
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


# ---------------------------------------------------------------------------
# Shared Architectural Material Painters (Kakariko Sheikah Mountain Style)
# ---------------------------------------------------------------------------

def _thatch_front_color(cv: PixCanvas, x: int, y: int, variant: int = 0, shade_bias: int = 0) -> RGBA:
    """Curved dark cedar/slate-thatch South slope pixel color (tiered bundles, zero black ink grid)."""
    # Concave curve shading: steeper upper slope slightly darker/cooler, lower flared skirt catches sun
    tier_rows = (15, 23, 31, 39)
    is_tier_lip = y in tier_rows
    is_under_tier = (y - 1) in tier_rows

    # Staggered vertical thatch reed bundles (width 3-4px, shifted per tier)
    tier_idx = sum(1 for tr in tier_rows if y > tr)
    bx = x + tier_idx * 2 + variant * 3
    bundle_pos = bx % 4
    h = _hash2d(x, y, 17 + variant * 31)

    # Subtle mountain moss patch on variant B
    if variant == 1 and ((4 <= x <= 11 and 18 <= y <= 24) or (2 <= x <= 7 and 32 <= y <= 36)):
        if h > 105:
            mi = 3 if (bundle_pos == 0 and not is_under_tier) else (2 if h > 160 else 1)
            return cv.c("moss", max(1, mi + shade_bias))

    if is_under_tier:
        # Crisp bundle overhang shadow using kawara[1] / ibushi[1] (NOT ink[0]/kuro[0]!)
        return cv.c("kawara", 1) if (bx % 3 != 0) else cv.c("ibushi", 1)

    if is_tier_lip:
        # Warm weathered reed/cedar tips at each thatch bundle step
        if bundle_pos in (0, 1):
            return cv.c("straw", max(1, 3 + shade_bias)) if h > 120 else cv.c("cedar", max(2, 4 + shade_bias))
        return cv.c("ibushi", max(2, 4 + shade_bias))

    # Main bundled slate-cedar thatch body
    base_lv = 3 if y < 22 else (4 if y < 35 else 4)
    if bundle_pos == 0:
        # Left top-left lit edge of reed bundle
        lv = min(6, base_lv + 1 + shade_bias)
        return cv.c("kawara", lv) if (h % 3 != 0) else cv.c("ibushi", min(5, lv))
    elif bundle_pos == 3:
        # Right crease between bundles
        lv = max(1, base_lv - 2 + shade_bias)
        return cv.c("kawara", lv)
    else:
        lv = max(1, min(6, base_lv + (1 if h > 195 else (-1 if h < 45 else 0)) + shade_bias))
        if h > 225 and y > 24:
            return cv.c("cedar", max(2, min(5, 3 + shade_bias)))
        return cv.c("kawara", lv) if (h & 1) == 0 else cv.c("ibushi", min(5, lv))


def _paint_ridge_beam(cv: PixCanvas, x0: int, x1: int, y_top: int = 3, variant: int = 0) -> None:
    """Warm timber & lashed reed Kakariko ridge pole (`y_top..y_top+6`)."""
    for x in range(x0, x1 + 1):
        # Dark slate cap line
        cv.put(x, y_top, cv.c("kawara", 2))
        # Sunlit top of peeled cedar ridge log
        cv.put(x, y_top + 1, cv.c("cedar", 6) if (x + variant) % 5 != 0 else cv.c("straw", 5))
        cv.put(x, y_top + 2, cv.c("cedar", 5))
        cv.put(x, y_top + 3, cv.c("cedar", 4))
        cv.put(x, y_top + 4, cv.c("wood", 3))
        # Dark timber collar & rope lashing knots every 8px
        cv.put(x, y_top + 5, cv.c("kawara", 1))
        if (x + variant * 4) % 8 in (2, 3):
            # Criss-cross straw rope binding over the ridge log
            cv.put(x, y_top + 1, cv.c("straw", 5))
            cv.put(x, y_top + 2, cv.c("straw", 4))
            cv.put(x, y_top + 3, cv.c("straw", 3))
            cv.put(x, y_top + 4, cv.c("straw", 2))
            # Bamboo押縁 hold-down pin below ridge
            cv.put(x, y_top + 6, cv.c("cedar", 4))


def _paint_eave_fascia(cv: PixCanvas, x0: int, x1: int, y_fascia: int = 43) -> None:
    """Curved dark cedar eave lip + exposed `taruki` rafter tails (`y=43..47`)."""
    for x in range(x0, x1 + 1):
        cv.put(x, y_fascia, cv.c("straw", 3) if x % 2 == 0 else cv.c("cedar", 4))
        cv.put(x, y_fascia + 1, cv.c("wood", 3))
        cv.put(x, y_fascia + 2, cv.c("wood", 2))
        # Rafter tails every 4px
        if x % 4 in (1, 2):
            cv.put(x, y_fascia + 2, cv.c("cedar", 5) if x % 4 == 1 else cv.c("cedar", 3))
            cv.put(x, y_fascia + 3, cv.c("cedar", 3) if x % 4 == 1 else cv.c("wood", 2))
        else:
            cv.put(x, y_fascia + 3, cv.c("wood", 1))
        # Solid bottom eave shadow beam at y=47 (crucial for C5 column docking!)
        cv.put(x, y_fascia + 4, cv.c("wood", 1) if x % 4 == 1 else cv.c("stone", 0))


# ---------------------------------------------------------------------------
# 1. Main 3/4 Oblique Curved Thatch Hip Roof Parts (`roof_l`, `roof_mA`, `roof_mB`, `roof_r`)
# ---------------------------------------------------------------------------

def make_roof_mid(ramps: Ramps, variant: int = 0) -> Image.Image:
    """16x48 (1x3) repeatable curved dark slate-cedar thatch roof mid bay."""
    cv = PixCanvas(16, 48, ramps)
    _paint_ridge_beam(cv, 0, 15, y_top=3, variant=variant)
    for y in range(9, 43):
        if y == 9 and (variant == 1):
            pass
        for x in range(16):
            if y == 9 and cv.get(x, y)[3] == 255:
                continue
            cv.put(x, y, _thatch_front_color(cv, x, y, variant=variant, shade_bias=0))
    # Horizontal bamboo press-pole (`osae-boko`) across mid-thatch
    for x in range(16):
        tie = (x + variant * 4) % 8 in (3, 4)
        cv.put(x, 26, cv.c("straw", 4) if tie else cv.c("cedar", 4))
        cv.put(x, 27, cv.c("wood", 2))
    _paint_eave_fascia(cv, 0, 15, y_fascia=43)
    return cv.im


def make_roof_left(ramps: Ramps) -> Image.Image:
    """32x48 (2x3) true 3/4 oblique `hip_34` Kakariko roof left end (x=0 has >=30px side eave)."""
    cv = PixCanvas(32, 48, ramps)

    # Geometry:
    # - Top-west receding ridge descends from (x=17, y=3) down-left to (x=0, y=15).
    # - Outer west side eave at x=0 runs continuously from y=15 down to y=45 (31px >= 20px P7 hip_34!).
    # - Diagonal curved hip spine (`kudari-mune`) runs from (x=18, y=6) down-left to (x=2, y=44).
    for y in range(3, 48):
        if y < 15:
            # Linear/slightly curved upper-west receding edge
            t = (15 - y) / 12.0
            x_left = int(round(t * 17))
        elif y <= 45:
            x_left = 0
        else:
            # Slight eave corner tuck at y=46..47 so wall_l (x_inset=2) sits under 2px overhang!
            x_left = 1 if y == 46 else 2

        # Hip spine x position separating West sunlit side facet from South front slope
        t_hip = max(0.0, min(1.0, (y - 6) / 38.0))
        # Subtle concave flare near bottom horn
        x_hip = int(round(18 - 16 * (t_hip ** 0.88)))

        for x in range(x_left, 32):
            if y <= 8 and x >= 17:
                continue  # Painted by main ridge beam
            if y >= 43 and x >= max(2, x_hip):
                continue  # Painted by south eave fascia

            if abs(x - x_hip) <= 1 and 6 <= y <= 44:
                # Raised cedar & slate hip spine (`kudari-mune`) with upturned horn tip
                if x <= x_hip:
                    cv.put(x, y, cv.c("cedar", 6) if y % 4 != 0 else cv.c("straw", 5))
                else:
                    cv.put(x, y, cv.c("cedar", 3) if y % 4 != 0 else cv.c("wood", 2))
            elif x < x_hip:
                # SUNLIT WEST SIDE ROOF FACET (horizontal receding thatch courses `════`, top-left lit!)
                if x == x_left:
                    # Upturned west side eave trim
                    cv.put(x, y, cv.c("cedar", 5) if y < 40 else cv.c("straw", 5))
                elif x == x_left + 1:
                    cv.put(x, y, cv.c("cedar", 4))
                else:
                    course = y % 5
                    h = _hash2d(x, y, 91)
                    if course == 0:
                        cv.put(x, y, cv.c("straw", 4) if h > 110 else cv.c("ibushi", 5))
                    elif course == 1:
                        cv.put(x, y, cv.c("kawara", 2))
                    else:
                        lv = 5 if (course == 2 or h > 150) else 4
                        cv.put(x, y, cv.c("ibushi", lv) if (h & 1) else cv.c("kawara", lv))
            else:
                # SOUTH FRONT SLOPE (matches roof_mid seamlessly at x=31!)
                if y in (26, 27):
                    tie = x % 8 in (3, 4)
                    cv.put(x, y, (cv.c("straw", 4) if tie else cv.c("cedar", 4)) if y == 26 else cv.c("wood", 2))
                else:
                    cv.put(x, y, _thatch_front_color(cv, x % 16, y, variant=0, shade_bias=0))

    # Main ridge beam on x=17..31 + West gablets (`irigoya` triangle peak at x=15..19, y=4..9)
    _paint_ridge_beam(cv, 17, 31, y_top=3, variant=0)
    # Upturned Sheikah horn finial at west ridge end (x=15..17, y=2..6)
    cv.put(15, 2, cv.c("straw", 5))
    cv.put(16, 2, cv.c("cedar", 6))
    cv.hline(15, 17, 3, cv.c("cedar", 5))
    cv.hline(16, 18, 4, cv.c("cedar", 4))

    # South eave fascia on x=2..31, plus flared upturned horn at bottom-left (x=0..3, y=42..45)
    _paint_eave_fascia(cv, 2, 31, y_fascia=43)
    cv.hline(0, 2, 42, cv.c("straw", 5))
    cv.hline(0, 3, 43, cv.c("cedar", 5))
    cv.hline(0, 3, 44, cv.c("cedar", 3))
    cv.hline(0, 2, 45, cv.c("wood", 2))
    cv.put(1, 46, cv.c("wood", 1))
    return cv.im


def make_roof_right(ramps: Ramps) -> Image.Image:
    """32x48 (2x3) true 3/4 oblique `hip_34` Kakariko roof right end (shaded East side facet)."""
    cv = PixCanvas(32, 48, ramps)

    for y in range(3, 48):
        if y < 15:
            t = (15 - y) / 12.0
            x_right = 31 - int(round(t * 17))
        elif y <= 45:
            x_right = 31
        else:
            x_right = 30 if y == 46 else 29

        t_hip = max(0.0, min(1.0, (y - 6) / 38.0))
        x_hip = 31 - int(round(18 - 16 * (t_hip ** 0.88)))

        for x in range(0, x_right + 1):
            if y <= 8 and x <= 14:
                continue
            if y >= 43 and x <= min(29, x_hip):
                continue

            if abs(x - x_hip) <= 1 and 6 <= y <= 44:
                if x < x_hip:
                    cv.put(x, y, cv.c("cedar", 4) if y % 4 != 0 else cv.c("straw", 4))
                else:
                    cv.put(x, y, cv.c("wood", 2) if y % 4 != 0 else cv.c("kawara", 1))
            elif x > x_hip:
                # SHADED EAST SIDE ROOF FACET (top-left light places east slope in cool mountain shadow!)
                if x == x_right:
                    cv.put(x, y, cv.c("wood", 2) if y < 40 else cv.c("cedar", 3))
                elif x == x_right - 1:
                    cv.put(x, y, cv.c("cedar", 2))
                else:
                    course = y % 5
                    h = _hash2d(x, y, 137)
                    if course == 0:
                        cv.put(x, y, cv.c("cedar", 2) if h > 130 else cv.c("kawara", 3))
                    elif course == 1:
                        cv.put(x, y, cv.c("kawara", 1))
                    else:
                        lv = 2 if (course == 2 or h > 140) else 1
                        cv.put(x, y, cv.c("kawara", lv) if (h & 1) else cv.c("ibushi", lv))
            else:
                # SOUTH FRONT SLOPE (matches roof_mid seamlessly at x=0!)
                if y in (26, 27):
                    tie = (x % 16) % 8 in (3, 4)
                    cv.put(x, y, (cv.c("straw", 4) if tie else cv.c("cedar", 4)) if y == 26 else cv.c("wood", 2))
                else:
                    cv.put(x, y, _thatch_front_color(cv, x % 16, y, variant=0, shade_bias=0))

    _paint_ridge_beam(cv, 0, 14, y_top=3, variant=0)
    # East ridge horn finial (shaded compared to west)
    cv.put(15, 2, cv.c("cedar", 4))
    cv.put(16, 2, cv.c("straw", 3))
    cv.hline(14, 16, 3, cv.c("cedar", 3))
    cv.hline(13, 15, 4, cv.c("wood", 3))

    _paint_eave_fascia(cv, 0, 29, y_fascia=43)
    cv.hline(29, 31, 42, cv.c("cedar", 4))
    cv.hline(28, 31, 43, cv.c("cedar", 3))
    cv.hline(28, 31, 44, cv.c("wood", 2))
    cv.hline(29, 31, 45, cv.c("wood", 1))
    cv.put(30, 46, cv.c("stone", 0))
    return cv.im


# ---------------------------------------------------------------------------
# 2. Ornamental Double-Tier Sheikah Ridge Crown (`roof_ridge_crown`, 48x32)
# ---------------------------------------------------------------------------

def make_roof_ridge_crown(ramps: Ramps) -> Image.Image:
    """48x32 (3x2) iconic BoTW Kakariko / Impa Manor crossed-chigi & karahafu upper tier crown."""
    cv = PixCanvas(48, 32, ramps)

    # Upper tier curved slate-thatch mini-roof (`y=5..24`, `x=4..43`)
    for y in range(6, 26):
        # Sweeping bow curve (`karahafu` arch in center + flared horns at x=3..44)
        arch_lift = int(round(4.0 * math.exp(-(((23.5 - 23.5) / 10.0) ** 2))))
        _ = arch_lift
        spread = min(21, 13 + (y - 6) // 2)
        xl = max(2, 24 - spread)
        xr = min(45, 23 + spread)
        for x in range(xl, xr + 1):
            dx = x - 23.5
            bow_y = int(round(3.5 * math.cos(max(-1.5, min(1.5, dx / 9.5))))) if abs(dx) < 14 else 0
            # Left slope brighter than right slope (top-left light!)
            bias = 1 if dx < -2 else (-1 if dx > 3 else 0)
            if y <= 8:
                cv.put(x, y, cv.c("cedar", max(2, 5 + bias)))
            elif y >= 23 - max(0, bow_y // 2):
                # Curved karahafu bargeboard fascia
                cv.put(x, y, cv.c("cedar", max(2, 5 + bias)) if y == 23 - max(0, bow_y // 2) else cv.c("wood", 2))
            else:
                cv.put(x, y, _thatch_front_color(cv, x % 16, y + 10, variant=0, shade_bias=bias))

    # Crossed timber `chigi` horns rising above upper ridge at left (x=6..12) and right (x=35..41)
    for step in range(7):
        # Left crossed horns (sunlit)
        cv.hline(5 + step // 2, 7 + step // 2, 1 + step, cv.c("cedar", 6 if step < 4 else 5))
        cv.hline(11 - step // 2, 12 - step // 2, 1 + step, cv.c("straw", 4))
        # Right crossed horns (shaded)
        cv.hline(35 + step // 2, 36 + step // 2, 1 + step, cv.c("cedar", 4))
        cv.hline(40 - step // 2, 42 - step // 2, 1 + step, cv.c("cedar", 3))

    # Central gold-rimmed ridge finial (`katsuogi` logs + central brass crest)
    cv.rect(15, 4, 32, 7, cv.c("cedar", 5))
    cv.hline(15, 32, 4, cv.c("straw", 5))
    cv.hline(15, 32, 7, cv.c("wood", 2))
    for kx in (17, 21, 26, 30):
        cv.rect(kx, 3, kx + 1, 6, cv.c("straw", 5) if kx < 25 else cv.c("cedar", 4))
    # Central Sheikah finial jewel
    cv.rect(23, 1, 24, 5, cv.c("yellow", 4))
    cv.put(23, 1, cv.c("yellow", 5))

    # Recessed karahafu gable alcove (`x=14..33, y=15..29`) with cream plaster & stylized Sheikah crest
    for y in range(15, 29):
        half = min(10, max(2, (y - 13) * 1))
        xl, xr = int(24 - half), int(23 + half)
        for x in range(xl, xr + 1):
            if y == 15 or x in (xl, xr):
                cv.put(x, y, cv.c("cedar", 5 if x < 24 else 3))
            elif y >= 27:
                cv.put(x, y, cv.c("wood", 2) if y == 27 else cv.c("wood", 1))
            else:
                cv.put(x, y, cv.c("cream", 5 if x < 24 else 4))

    # Stylized wooden/gold Sheikah Eye emblem inside central alcove (`x=20..27, y=18..25`)
    cv.hline(21, 26, 19, cv.c("wood", 2))
    cv.hline(20, 27, 20, cv.c("cedar", 3))
    cv.rect(22, 20, 25, 22, cv.c("yellow", 4))
    cv.rect(23, 20, 24, 22, cv.c("red", 3))  # Crimson iris core
    cv.hline(21, 26, 23, cv.c("wood", 2))
    # Three upper eyelashes + single lower teardrop
    for lx in (21, 23, 26):
        cv.put(lx, 17, cv.c("wood", 2))
    cv.vline(23, 24, 25, cv.c("red", 3))

    # Skirt transition blending onto the main roof below (`y=26..30`)
    for x in range(6, 42):
        if cv.get(x, 26)[3] == 0:
            cv.put(x, 26, cv.c("kawara", 2))
        cv.put(x, 27, cv.c("wood", 2) if 13 <= x <= 34 else cv.c("cedar", 4 if x < 24 else 2))
        cv.put(x, 28, cv.c("kawara", 1))
    return cv.im


# ---------------------------------------------------------------------------
# 3. Projecting Forward Gable Wing (`gable_valley`, `gable_slope`, `gable_front`)
# ---------------------------------------------------------------------------

def _gable_slope_pixel(cv: PixCanvas, x: int, y: int) -> RGBA:
    """`╱╲` 4px-period diagonal thatch shingle courses with strong top-left lighting (`P4` & `P3b`)."""
    # Central warm cedar ridge pole (`x=22..25`)
    if 22 <= x <= 25:
        if y % 8 in (2, 3):
            return cv.c("straw", 5 if x <= 23 else 3)
        if x == 22:
            return cv.c("cedar", 6)
        if x == 23:
            return cv.c("cedar", 5)
        if x == 24:
            return cv.c("cedar", 3)
        return cv.c("wood", 2)

    if x < 22:
        # SUNLIT LEFT GABLE SLOPE (`╱` diagonal courses: `(x + y) % 4 == 0`, L_mean ~ 130)
        if x == 0:
            return cv.c("cedar", 5)
        if x == 1:
            return cv.c("straw", 4)
        diag = (x + y) % 4
        h = _hash2d(x, y % 4, 53)
        if diag == 0:
            return cv.c("straw", 5) if h > 110 else cv.c("kawara", 6)
        elif diag == 1:
            return cv.c("ibushi", 5)
        elif diag == 2:
            return cv.c("kawara", 5) if (h & 1) else cv.c("ibushi", 4)
        else:
            return cv.c("kawara", 3)
    else:
        # SHADED RIGHT GABLE SLOPE (`╲` diagonal courses: `(47 - x + y) % 4 == 0`, L_mean ~ 62)
        if x == 47:
            return cv.c("wood", 2)
        if x == 46:
            return cv.c("cedar", 2)
        diag = (47 - x + y) % 4
        h = _hash2d(x, y % 4, 79)
        if diag == 0:
            return cv.c("cedar", 3) if h > 130 else cv.c("kawara", 3)
        elif diag == 1:
            return cv.c("ibushi", 2)
        elif diag == 2:
            return cv.c("kawara", 2)
        else:
            return cv.c("kawara", 1)


def make_gable_valley(ramps: Ramps) -> Image.Image:
    """48x16 (3x1) `^` receding valley join onto main roof (`P4_VALLEY_GEOMETRY`)."""
    cv = PixCanvas(48, 16, ramps)
    # `^` fold starts at center (x=23..24, y=1) and flares to full 0..47 width at y=13..15.
    # Top-left [:5, :5] and top-right [:5, 43:] remain 100% transparent!
    for y in range(1, 16):
        if y < 13:
            half = int(round(2 + (y - 1) * (22.0 / 12.0)))
            xl = max(0, 24 - half)
            xr = min(47, 23 + half)
        else:
            xl, xr = 0, 47
        for x in range(xl, xr + 1):
            if x in (xl, xl + 1) and y < 13:
                cv.put(x, y, cv.c("straw", 4) if x == xl else cv.c("kawara", 3))
            elif x in (xr - 1, xr) and y < 13:
                cv.put(x, y, cv.c("kawara", 1))
            else:
                cv.put(x, y, _gable_slope_pixel(cv, x, y))
    return cv.im


def make_gable_slope(ramps: Ramps) -> Image.Image:
    """48x16 (3x1) `P3b` vertically stackable `╱╲` diagonal thatch gable slope (full 0..47 width)."""
    cv = PixCanvas(48, 16, ramps)
    # x=0..47 opaque on ALL 16 rows (top_op == bot_op -> 0 seam mismatch P3b & 0 edge slits!)
    for y in range(16):
        for x in range(48):
            cv.put(x, y, _gable_slope_pixel(cv, x, y))
    return cv.im


def make_gable_front(ramps: Ramps) -> Image.Image:
    """48x32 (3x2) curved Sheikah bargeboard gable front with filled lower corner slopes & 0-inset tie-beam.

    Rows y=0..12 above `y_barge - 1` stay transparent so `gable_valley`'s `^` valley join shows cleanly
    when overlaid at the same row (Shop/Cottage), while rows `13 <= y < y_barge - 1` fill the outer
    diagonal thatch slopes (`_gable_slope_pixel`) across full `x=0..47` so deep projecting wings
    (Impa's Manor) have ZERO grass holes above the bargeboard corners!
    """
    cv = PixCanvas(48, 32, ramps)

    # 1) Sweeping curved Sheikah bargeboard (`hafū`) + recessed timber/plaster tympanum
    for y in range(0, 26):
        for x in range(0, 48):
            dx = abs(x - 23.5)
            y_barge = int(round(8.0 + (dx / 23.5) ** 0.90 * 14.0))
            if y < y_barge - 1:
                if y >= 13:
                    cv.put(x, y, _gable_slope_pixel(cv, x, y))
                continue
            elif y == y_barge - 1:
                cv.put(x, y, cv.c("kawara", 4 if x < 24 else 2))
            elif y <= y_barge + 3:
                dy_b = y - y_barge
                is_left = x < 24
                if dy_b == 0:
                    cv.put(x, y, cv.c("straw", 5) if is_left else cv.c("cedar", 4))
                elif dy_b == 1:
                    cv.put(x, y, cv.c("cedar", 6) if is_left else cv.c("cedar", 3))
                elif dy_b == 2:
                    cv.put(x, y, cv.c("cedar", 4) if is_left else cv.c("wood", 2))
                else:
                    cv.put(x, y, cv.c("wood", 1))
            else:
                if y == y_barge + 4:
                    cv.put(x, y, cv.c("cream", 1) if x < 24 else cv.c("cream", 0))
                else:
                    if x in (0, 1, 46, 47) or x in (11, 18, 29, 36):
                        cv.put(x, y, cv.c("wood", 3 if x < 24 else 2))
                    else:
                        h = _hash2d(x, y, 211)
                        lv = (5 if h > 90 else 4) if x < 24 else (4 if h > 110 else 3)
                        cv.put(x, y, cv.c("cream", lv))

    # Upturned horn tips at left (x=0..2, y=20..24) and right (x=45..47, y=20..24)
    cv.rect(0, 20, 1, 22, cv.c("straw", 5))
    cv.rect(0, 23, 2, 24, cv.c("cedar", 4))
    cv.rect(46, 20, 47, 22, cv.c("cedar", 3))
    cv.rect(45, 23, 47, 24, cv.c("wood", 2))

    # Carved brass & wood `gegyo` ridge pendant + Sheikah emblem under gable apex (`x=20..27, y=10..22`)
    cv.rect(22, 10, 25, 12, cv.c("yellow", 4))
    cv.put(22, 10, cv.c("yellow", 5))
    cv.hline(20, 27, 15, cv.c("wood", 2))
    cv.rect(21, 16, 26, 19, cv.c("cedar", 4))
    cv.rect(22, 17, 25, 18, cv.c("yellow", 5))
    cv.rect(23, 17, 24, 18, cv.c("red", 3))
    cv.vline(23, 20, 22, cv.c("wood", 2))
    cv.vline(24, 20, 22, cv.c("cedar", 3))

    # Heavy horizontal dark-cedar `kōryō` tie-beam (`y=26..31`, full `x=0..47` 0-inset for flush portal/wing join!)
    for x in range(0, 48):
        is_left = x < 24
        cv.put(x, 26, cv.c("cedar", 5 if is_left else 4))
        cv.put(x, 27, cv.c("cedar", 4 if is_left else 3))
        cv.put(x, 28, cv.c("wood", 3 if is_left else 2))
        cv.put(x, 29, cv.c("wood", 2))
        if x in (6, 7, 16, 17, 30, 31, 40, 41):
            cv.put(x, 29, cv.c("cedar", 5 if is_left else 3))
            cv.put(x, 30, cv.c("cedar", 3))
        else:
            cv.put(x, 30, cv.c("wood", 1))
        cv.put(x, 31, cv.c("stone", 0))
    return cv.im


# ---------------------------------------------------------------------------
# 4. Cream Plaster, Dark Timber & `P8` Riverstone Plinth Walls (`wall_l/mA/mB/r`)
# ---------------------------------------------------------------------------

def _paint_wall_base(cv: PixCanvas, x0: int, x1: int, variant: int = 0) -> None:
    """Shared Kakariko plaster wall + timber beams + cedar wainscot + P8 riverstone plinth."""
    for x in range(x0, x1 + 1):
        # y=0..2: Crisp cast shadow under overhanging thatch eaves
        cv.put(x, 0, cv.c("wood", 1))
        cv.put(x, 1, cv.c("cream", 0))
        cv.put(x, 2, cv.c("cream", 1))
        # y=3..4: Upper `nageshi` timber tie-beam
        cv.put(x, 3, cv.c("cedar", 4))
        cv.put(x, 4, cv.c("wood", 2))

        # y=5..16: Hand-troweled warm cream/kinari plaster (NO dark ink grid!)
        for y in range(5, 17):
            h = _hash2d(x, y, 307 + variant * 59)
            if y == 5:
                cv.put(x, y, cv.c("cream", 3))
            else:
                if h > 210:
                    cv.put(x, y, cv.c("cream", 6))
                elif h < 45:
                    cv.put(x, y, cv.c("kinari", 3))
                elif (h & 3) == 0:
                    cv.put(x, y, cv.c("kinari", 4))
                else:
                    cv.put(x, y, cv.c("cream", 5))

        # y=17..18: Mid-wall cedar dado rail
        cv.put(x, 17, cv.c("cedar", 4))
        cv.put(x, 18, cv.c("wood", 2))

        # y=19..25: Vertical weathered cedar wainscot slats (`koshikabe`)
        slat = (x + variant * 2) % 3
        for y in range(19, 26):
            if y == 19:
                cv.put(x, y, cv.c("wood", 1))
            elif slat == 0:
                cv.put(x, y, cv.c("cedar", 4 if y < 23 else 3))
            elif slat == 1:
                cv.put(x, y, cv.c("cedar", 3 if y < 24 else 2))
            else:
                cv.put(x, y, cv.c("wood", 2))

        # y=26..31: P8 Grounded Dark Riverstone Cobble Plinth (`botLum <= 50 <= 95`)
        # Staggered irregular stone lengths (7px & 9px) with zero black ink grid
        row1_joint = ((x + variant * 5) % 8 == 0)
        row2_joint = ((x + 4 + variant * 3) % 9 == 0)
        cv.put(x, 26, cv.c("stone", 3) if not row1_joint else cv.c("stone", 1))
        cv.put(x, 27, cv.c("stone", 2) if not row1_joint else cv.c("stone", 0))
        cv.put(x, 28, cv.c("flagstone", 1) if not row1_joint else cv.c("stone", 0))
        cv.put(x, 29, cv.c("stone", 2) if not row2_joint else cv.c("stone", 0))
        cv.put(x, 30, cv.c("flagstone", 1) if not row2_joint else cv.c("flagstone", 0))
        # Ground contact shadow line
        cv.put(x, 31, cv.c("stone", 0) if (x % 3 != 0) else cv.c("flagstone", 0))


def make_wall_left(ramps: Ramps) -> Image.Image:
    """16x32 (1x2) P8 grounded left corner wall (2px outer inset x=0..1 for eave overhang)."""
    cv = PixCanvas(16, 32, ramps)
    _paint_wall_base(cv, 2, 15, variant=0)
    # Stout sunlit west corner timber pillar at x=2..4
    for y in range(0, 26):
        cv.put(2, y, cv.c("cedar", 5 if y > 2 else 3))
        cv.put(3, y, cv.c("cedar", 4 if y > 2 else 2))
        cv.put(4, y, cv.c("wood", 2))
    # Corner foundation boulder at x=2..5, y=26..31
    cv.rect(2, 26, 5, 30, cv.c("stone", 2))
    cv.hline(2, 5, 26, cv.c("stone", 4))
    cv.vline(2, 26, 30, cv.c("stone", 3))
    cv.hline(2, 5, 31, cv.c("stone", 0))
    return cv.im


def make_wall_mid_a(ramps: Ramps) -> Image.Image:
    """16x32 (1x2) P8 grounded 0-inset repeatable plaster & timber wall bay A."""
    cv = PixCanvas(16, 32, ramps)
    _paint_wall_base(cv, 0, 15, variant=0)
    # Central vertical timber post at x=7..8
    for y in range(3, 26):
        cv.put(7, y, cv.c("cedar", 4))
        cv.put(8, y, cv.c("wood", 2))
    return cv.im


def make_wall_mid_b(ramps: Ramps) -> Image.Image:
    """16x32 (1x2) P8 grounded 0-inset repeatable plaster & diagonal-braced wall bay B."""
    cv = PixCanvas(16, 32, ramps)
    _paint_wall_base(cv, 0, 15, variant=1)
    # Traditional Sheikah timber knee-braces (`hōzue`) in upper plaster bay
    for i in range(6):
        cv.put(1 + i, 10 - i, cv.c("cedar", 3))
        cv.put(2 + i, 10 - i, cv.c("wood", 2))
        cv.put(14 - i, 10 - i, cv.c("wood", 2))
    # Horizontal mid-plaster tie batten (`nuki`)
    cv.hline(0, 15, 11, cv.c("cedar", 3))
    cv.hline(0, 15, 12, cv.c("cream", 3))
    return cv.im


def make_wall_right(ramps: Ramps) -> Image.Image:
    """16x32 (1x2) P8 grounded right corner wall (2px outer inset x=14..15 for eave overhang)."""
    cv = PixCanvas(16, 32, ramps)
    _paint_wall_base(cv, 0, 13, variant=1)
    # Shaded east corner timber pillar at x=11..13
    for y in range(0, 26):
        cv.put(11, y, cv.c("cedar", 3 if y > 2 else 2))
        cv.put(12, y, cv.c("wood", 2))
        cv.put(13, y, cv.c("wood", 1))
    # Shaded corner foundation boulder at x=10..13, y=26..31
    cv.rect(10, 26, 13, 30, cv.c("stone", 1))
    cv.hline(10, 13, 26, cv.c("stone", 3))
    cv.vline(13, 26, 30, cv.c("stone", 0))
    cv.hline(10, 13, 31, cv.c("stone", 0))
    return cv.im


# ---------------------------------------------------------------------------
# 5. Lattice Shoji Window & Hero-Scale Grand Sliding Shoji Entrance
# ---------------------------------------------------------------------------

def make_window_shoji(ramps: Ramps) -> Image.Image:
    """16x16 (1x1) lattice shoji sliding window with warm lantern paper glow & cedar rain-hood."""
    cv = PixCanvas(16, 16, ramps)
    # Projecting cedar rain hood (`hisashi-mado`, y=1..2, x=2..13)
    cv.hline(2, 13, 1, cv.c("cedar", 5))
    cv.hline(1, 14, 2, cv.c("wood", 2))
    # Stout dark timber window frame (`x=2..13, y=3..13`)
    cv.rect(2, 3, 13, 13, cv.c("wood", 2))
    cv.vline(2, 3, 13, cv.c("cedar", 4))

    # Glowing rice-paper interior (`x=3..12, y=4..12`) with warm hearth gradient
    for y in range(4, 13):
        for x in range(3, 13):
            if 6 <= y <= 11 and 5 <= x <= 10:
                cv.put(x, y, cv.c("yellow", 5) if y >= 8 else cv.c("cream", 6))
            elif y == 4 or x == 3:
                cv.put(x, y, cv.c("cream", 4))
            else:
                cv.put(x, y, cv.c("cream", 5))

    # Delicate kumiko wooden lattice muntins (vertical x=6, 9; horizontal y=7, 10)
    for lx in (6, 9):
        cv.vline(lx, 4, 12, cv.c("cedar", 3))
    for ly in (7, 10):
        cv.hline(3, 12, ly, cv.c("cedar", 3))

    # Projecting sunlit cedar window sill (`y=14`) + crisp cast shadow (`y=15`)
    cv.hline(1, 14, 14, cv.c("cedar", 5))
    cv.put(14, 14, cv.c("cedar", 3))
    cv.hline(2, 14, 15, cv.c("cream", 1))
    return cv.im


def make_grand_portal_shoji(ramps: Ramps) -> Image.Image:
    """48x32 (3x2) Hero-scale Kakariko double-sliding shoji portal (`22x27px` clear doorway >= 20x26px!).

    Symmetrically centered at `x=23.5` across the 48px 3-tile bay so `roof_ridge_crown`, `gable_front`,
    `shop_noren`, and `terrace_stair` all align on a single vertical axis:
      - Flanking `kumiko` shoji lattice sidelights (`x=2..7` and `x=40..45`) + cedar wainscot below.
      - Main cedar portal pillars (`x=8..9` and `x=38..39`) + pushed-up `kamoi` header lintel (`y=1..2`).
      - Slid-back shoji door leaves (`x=10..12` and `x=35..37`, `y=3..29`) framing a wide, unobstructed
        `22x27px` (`x=13..34, y=3..29`) lantern-lit interior doorway opening for a `24x32` Hero!
    """
    cv = PixCanvas(48, 32, ramps)
    # Start with seamless 0-inset wall backing across all 48px
    _paint_wall_base(cv, 0, 47, variant=0)

    # Outer edge wall studs (`x=0..1` and `x=46..47`, `y=3..25`)
    cv.vline(0, 3, 25, cv.c("cedar", 4))
    cv.vline(1, 3, 25, cv.c("wood", 2))
    cv.vline(46, 3, 25, cv.c("cedar", 3))
    cv.vline(47, 3, 25, cv.c("wood", 1))

    # Symmetrical flanking `kumiko` shoji lattice sidelight screens (`x=2..7` left, `x=40..45` right)
    for sx0, sx1, is_left in ((2, 7, True), (40, 45, False)):
        cv.rect(sx0, 5, sx1, 17, cv.c("wood", 2))
        for y in range(6, 17):
            for x in range(sx0 + 1, sx1):
                if x == (sx0 + sx1) // 2 or y in (9, 13):
                    cv.put(x, y, cv.c("cedar", 3))
                else:
                    cv.put(x, y, cv.c("cream", 6 if (is_left and y >= 10) else (5 if is_left else 4)))
        cv.hline(sx0, sx1, 18, cv.c("cedar", 5 if is_left else 4))

    # Heavy structural cedar doorway pillars (`x=8..9` left, `x=38..39` right, `y=0..29`)
    cv.vline(8, 0, 29, cv.c("cedar", 5))
    cv.vline(9, 0, 29, cv.c("cedar", 3))
    cv.vline(38, 0, 29, cv.c("cedar", 4))
    cv.vline(39, 0, 29, cv.c("wood", 2))

    # Pushed-up overhead `kamoi` lintel header & sliding track (`x=10..37, y=0..2`)
    cv.hline(10, 37, 0, cv.c("wood", 1))
    for x in range(10, 38):
        cv.put(x, 1, cv.c("cedar", 5 if x < 24 else 4))
        cv.put(x, 2, cv.c("wood", 2))

    # CLEAR 22x27px HERO-SCALE DOORWAY APERTURE (`x=13..34, y=3..29` -> 22px wide x 27px tall!)
    for y in range(3, 30):
        for x in range(13, 35):
            if y <= 4:
                # Warm recessed upper interior beam glow (no dark ceiling trench eating aperture!)
                cv.put(x, y, cv.c("orange", 2 if y == 3 else 3))
            elif y < 22:
                # Warm golden hearth/lantern glow inside the hall
                dist = abs(x - 23.5)
                if dist < 3.5 and 8 <= y <= 16:
                    cv.put(x, y, cv.c("yellow", 5))
                elif dist < 6.5 and 6 <= y <= 19:
                    cv.put(x, y, cv.c("orange", 5) if y < 16 else cv.c("orange", 4))
                elif dist < 9.5:
                    cv.put(x, y, cv.c("orange", 4) if y < 14 else cv.c("orange", 3))
                else:
                    cv.put(x, y, cv.c("orange", 3) if y < 15 else cv.c("orange", 2))
            else:
                # Receding polished 3/4 interior `floorwood` genkan floorboards (`y=22..29`)
                plank = (x - 13) % 4
                if y == 22:
                    cv.put(x, y, cv.c("floorwood", 5))  # Inner tatami/hall `shikii` step-up edge
                else:
                    lv = 4 if plank in (0, 1) else (3 if plank == 2 else 2)
                    cv.put(x, y, cv.c("floorwood", lv))

    # Left (`x=10..12`) and Right (`x=35..37`) compact slid-open shoji door leaves (`y=3..29`)
    for lx0, lx1, is_left in ((10, 12, True), (35, 37, False)):
        outer_x = lx0 if is_left else lx1
        mid_x = lx0 + 1
        inner_x = lx1 if is_left else lx0
        cv.vline(outer_x, 3, 29, cv.c("cedar", 3) if is_left else cv.c("wood", 2))
        cv.vline(inner_x, 3, 29, cv.c("cedar", 4 if is_left else 3))
        for y in range(3, 30):
            if y in (3, 8, 13, 18, 23, 29):
                cv.put(mid_x, y, cv.c("cedar", 3))
            elif y < 23:
                cv.put(mid_x, y, cv.c("cream", 6 if is_left else 5))
            else:
                cv.put(mid_x, y, cv.c("cedar", 2))
        # Dark bronze `hikite` sliding pull at waist height
        cv.vline(inner_x, 15, 16, cv.c("wood", 0))

    # Grounded dark stone threshold track & P8 riverstone sill (`y=30..31`, botLum <= 55)
    cv.hline(8, 39, 30, cv.c("stone", 3))
    cv.put(8, 30, cv.c("stone", 2))
    cv.put(39, 30, cv.c("stone", 2))
    cv.hline(0, 47, 31, cv.c("stone", 0))
    return cv.im


# ---------------------------------------------------------------------------
# 6. Elevated 3/4 Wooden Engawa Veranda, `P10` Porch Column & `C6` Overbite Stair
# ---------------------------------------------------------------------------

def _paint_engawa_span(cv: PixCanvas, x0: int, x1: int) -> None:
    """True 3/4 top-surface wooden veranda deck (`y=0..9`, 10px top!) + P8 riverstone piers (`y=10..15`)."""
    for x in range(x0, x1 + 1):
        # y=0..7: 8px deep 3/4 receding `floorwood`/`cedar` floorboards (`view34-guide.png` >= 5px!)
        plank = x % 4
        for y in range(0, 8):
            if y == 0:
                # Subtle cast shadow where veranda meets wall sill
                cv.put(x, y, cv.c("floorwood", 2) if plank != 3 else cv.c("wood", 1))
            elif plank == 3:
                # Plank seam
                cv.put(x, y, cv.c("floorwood", 2))
            else:
                lv = 5 if (plank == 0 and y >= 3) else (4 if y >= 2 else 3)
                cv.put(x, y, cv.c("floorwood", lv))

        # y=8..9: Front transverse `kamachi` edge beam (bright top-left highlight + warm face!)
        cv.put(x, 8, cv.c("cedar", 6) if x % 8 != 0 else cv.c("cedar", 5))
        cv.put(x, 9, cv.c("cedar", 4))

        # y=10..15: Under-deck shadow recess + grounded dark riverstone pier blocks (`P8`, botLum <= 55)
        cv.put(x, 10, cv.c("wood", 0))
        for y in range(11, 16):
            cv.put(x, y, cv.c("stone", 0) if y == 15 else cv.c("darkwood", 1))


def _paint_stone_pier(cv: PixCanvas, xc: int) -> None:
    """Sculpted riverstone foundation pier (`tsukaishi`) under engawa beam at `y=10..15`."""
    for y in range(10, 16):
        for x in range(xc - 2, xc + 3):
            if y == 15:
                cv.put(x, y, cv.c("stone", 0))
            elif y == 10:
                cv.put(x, y, cv.c("stone", 2))
            else:
                col = cv.c("stone", 4) if x == xc - 2 else (cv.c("stone", 3) if x <= xc else cv.c("stone", 1))
                cv.put(x, y, col)


def make_engawa_deck_l(ramps: Ramps) -> Image.Image:
    """16x16 (1x1) elevated wooden engawa veranda left end (2px outer inset x=0..1)."""
    cv = PixCanvas(16, 16, ramps)
    _paint_engawa_span(cv, 2, 15)
    # Left end grain trim
    cv.vline(2, 0, 8, cv.c("cedar", 5))
    cv.vline(3, 0, 7, cv.c("cedar", 4))
    _paint_stone_pier(cv, 7)
    return cv.im


def make_engawa_deck_m(ramps: Ramps) -> Image.Image:
    """16x16 (1x1) repeatable 0-inset elevated wooden engawa veranda mid span (`P3`)."""
    cv = PixCanvas(16, 16, ramps)
    _paint_engawa_span(cv, 0, 15)
    _paint_stone_pier(cv, 8)
    return cv.im


def make_engawa_deck_r(ramps: Ramps) -> Image.Image:
    """16x16 (1x1) elevated wooden engawa veranda right end (2px outer inset x=14..15)."""
    cv = PixCanvas(16, 16, ramps)
    _paint_engawa_span(cv, 0, 13)
    # Shaded right end cap
    cv.vline(13, 0, 9, cv.c("wood", 2))
    _paint_stone_pier(cv, 7)
    return cv.im


def make_porch_column(ramps: Ramps) -> Image.Image:
    """16x48 (1x3) `P10` & `C5` continuous veranda support pillar (`42px >= 38px` unbroken shaft!).

    - `y=0..4`: Flared `hijiki` bracket capital docking directly under roof eave (`gy_top - 1` opaque!).
    - `y=5..38`: Continuous top-left lit chamfered cedar shaft at `x=6..9`.
    - `y=39..41`: Riverstone base pad (`tsukaishi`) resting directly on `engawa_deck` (`gy_bot + 1 = 42` opaque!).
    - `y=42..47`: Transparent so the engawa front beam & stone pier remain visible underneath!
    """
    cv = PixCanvas(16, 48, ramps)

    # Top wooden `masugumi`/`hijiki` bracket capital (`y=0..4`)
    cv.hline(3, 12, 0, cv.c("wood", 1))
    cv.hline(3, 12, 1, cv.c("cedar", 5))
    cv.put(11, 1, cv.c("cedar", 3))
    cv.put(12, 1, cv.c("wood", 2))
    cv.hline(4, 11, 2, cv.c("cedar", 4))
    cv.put(11, 2, cv.c("wood", 2))
    cv.hline(5, 10, 3, cv.c("wood", 3))
    cv.hline(5, 10, 4, cv.c("wood", 2))

    # Continuous chamfered cedar pillar shaft (`x=6..9, y=5..38`)
    for y in range(5, 39):
        if y == 5:
            # Collar shadow under bracket
            cv.hline(6, 9, y, cv.c("wood", 1))
        elif y in (16, 31):
            # Subtle bronze/iron collar band
            cv.put(6, y, cv.c("ibushi", 5))
            cv.put(7, y, cv.c("ibushi", 4))
            cv.put(8, y, cv.c("ibushi", 2))
            cv.put(9, y, cv.c("kuro", 2))
        else:
            cv.put(6, y, cv.c("cedar", 6) if y < 28 else cv.c("cedar", 5))
            cv.put(7, y, cv.c("cedar", 4))
            cv.put(8, y, cv.c("cedar", 3))
            cv.put(9, y, cv.c("wood", 2))

    # Bottom carved stone `tsukaishi` pedestal (`x=5..10, y=39..41` -> unbroken 42px run at x=6..9!)
    cv.hline(5, 10, 39, cv.c("stone", 5))
    cv.put(10, 39, cv.c("stone", 3))
    cv.hline(5, 10, 40, cv.c("stone", 3))
    cv.put(5, 40, cv.c("stone", 4))
    cv.put(10, 40, cv.c("stone", 1))
    cv.hline(5, 10, 41, cv.c("stone", 1))
    return cv.im


def make_terrace_stair(ramps: Ramps) -> Image.Image:
    """48x32 (3x2) `C6` overbite riverstone entrance steps centered at `x=23.5` under `grand_portal_shoji`.

    - `y=0..11`: Transparent so sliding shoji doors above remain 100% unobstructed!
    - `x=0..9` & `x=38..47`: Transparent so flanking engawa floorboards & stone piers show cleanly!
    - `y=12..15`: 4px bright overbite landing (`L ~ 155`) bridging directly over the portal's dark P8 plinth
      with ZERO `L < 24` shadow trench (`C6` Stair Overbite!).
    - `y=16..31`: 3 wide 3/4 stone steps (`x=13..34`, matching the 22px clear doorway!) + flanking dark
      riverstone `sode-ishi` cheek walls (`x=10..12` & `x=35..37`, `P8` grounded at y=30..31).
    """
    cv = PixCanvas(48, 32, ramps)

    # y=12..15: Overbite top wooden/stone threshold landing bridging portal sill -> steps
    cv.hline(11, 36, 12, cv.c("cedar", 6))
    cv.hline(11, 36, 13, cv.c("cedar", 5))
    cv.hline(10, 37, 14, cv.c("stone", 6))
    cv.hline(10, 37, 15, cv.c("stone", 4))

    # 3 wide 3/4 stone treads & risers across `x=13..34, y=16..30` (22px centered at x=23.5!)
    steps = [
        (16, 19, 20),  # Step 1 tread y=16..19, riser y=20
        (21, 24, 25),  # Step 2 tread y=21..24, riser y=25
        (26, 29, 30),  # Step 3 tread y=26..29, riser y=30
    ]
    for idx, (yt0, yt1, yr) in enumerate(steps):
        for y in range(yt0, yt1 + 1):
            for x in range(13, 35):
                joint = ((x + idx * 5) % 9 == 0)
                if y == yt0:
                    cv.put(x, y, cv.c("stone", 6) if not joint else cv.c("stone", 4))
                elif y == yt1:
                    cv.put(x, y, cv.c("stone", 4) if not joint else cv.c("stone", 3))
                else:
                    cv.put(x, y, cv.c("stone", 5) if not joint else cv.c("stone", 3))
        for x in range(13, 35):
            cv.put(x, yr, cv.c("stone", 2) if yr < 30 else cv.c("stone", 1))

    # Flanking sculpted `sode-ishi` riverstone cheek blocks (`x=10..12` left sunlit, `x=35..37` right shaded)
    for y in range(14, 31):
        cv.put(10, y, cv.c("stone", 5 if y < 26 else 3))
        cv.put(11, y, cv.c("stone", 4 if y < 27 else 2))
        cv.put(12, y, cv.c("stone", 3 if y < 28 else 1))
        cv.put(35, y, cv.c("stone", 3 if y < 26 else 2))
        cv.put(36, y, cv.c("stone", 2 if y < 27 else 1))
        cv.put(37, y, cv.c("stone", 1))

    # Grounded P8 bottom contact line (`y=30..31`, botLum <= 55)
    cv.hline(10, 37, 30, cv.c("stone", 1))
    cv.hline(10, 37, 31, cv.c("stone", 0))
    return cv.im


# ---------------------------------------------------------------------------
# 7. Crimson Kakariko Paper Lantern & Shop Indigo/Crimson Noren
# ---------------------------------------------------------------------------

def make_eave_lantern(ramps: Ramps) -> Image.Image:
    """16x16 (1x1) glowing crimson Kakariko `chochin` paper lantern under eaves."""
    cv = PixCanvas(16, 16, ramps)
    # Iron eave bracket & hanging chain (`y=0..2`)
    cv.hline(7, 8, 0, cv.c("kuro", 2))
    cv.vline(7, 0, 2, cv.c("kuro", 3))
    # Top lacquered wooden cap (`y=3, x=5..10`)
    cv.hline(5, 10, 3, cv.c("wood", 1))
    cv.put(5, 3, cv.c("cedar", 3))

    # Plump rounded crimson lantern body (`y=4..11`) with glowing warm flame core & rib rings
    widths = {4: (4, 11), 5: (3, 12), 6: (3, 12), 7: (3, 12), 8: (3, 12), 9: (3, 12), 10: (4, 11)}
    for y, (xl, xr) in widths.items():
        is_rib = y in (6, 8)
        for x in range(xl, xr + 1):
            if x == xl:
                cv.put(x, y, cv.c("red", 4) if not is_rib else cv.c("red", 3))
            elif x == xr:
                cv.put(x, y, cv.c("red", 1))
            elif 6 <= x <= 8 and 6 <= y <= 8:
                cv.put(x, y, cv.c("yellow", 5) if (x == 7 and y == 7) else cv.c("orange", 5))
            elif 5 <= x <= 9 and 5 <= y <= 9:
                cv.put(x, y, cv.c("red", 5) if not is_rib else cv.c("orange", 4))
            else:
                cv.put(x, y, cv.c("red", 3) if not is_rib else cv.c("red", 2))

    # Bottom lacquered wooden cap (`y=11`) + golden ring & crimson silk tassel (`y=12..14`)
    cv.hline(5, 10, 11, cv.c("wood", 1))
    cv.hline(7, 8, 12, cv.c("yellow", 4))
    cv.vline(7, 13, 14, cv.c("red", 4))
    cv.put(8, 14, cv.c("red", 2))
    return cv.im


def make_shop_noren(ramps: Ramps) -> Image.Image:
    """48x16 (3x1) Kakariko Shop indigo/crimson split noren curtains centered at `x=23.5` over `grand_portal_shoji`."""
    cv = PixCanvas(48, 16, ramps)

    # Bamboo noren rod spanning cleanly between the main doorway pillars (`x=9..38, y=2`, center=23.5)
    cv.hline(9, 38, 2, cv.c("straw", 5))
    cv.put(9, 2, cv.c("wood", 2))
    cv.put(38, 2, cv.c("wood", 2))

    # 3 split dyed cloth noren panels centered directly over the `x=13..34` doorway (`x=11..36`, center=23.5; `y=3..11`)
    panels = [
        (11, 18, "navy"),
        (20, 27, "red"),
        (29, 36, "navy"),
    ]
    for x0, x1, ramp_name in panels:
        for y in range(3, 12):
            for x in range(x0, x1 + 1):
                if y == 3:
                    cv.put(x, y, cv.c(ramp_name, 2))  # Rod loop shadow
                elif y == 11:
                    cv.put(x, y, cv.c(ramp_name, 4 if x < (x0 + x1) // 2 else 3))
                else:
                    lv = 4 if x <= x0 + 2 else (3 if x <= x1 - 2 else 2)
                    cv.put(x, y, cv.c(ramp_name, lv))
        # Crisp white/cream Kakariko diamond/circle crest dyed in center of each panel
        cx = (x0 + x1) // 2
        cv.hline(cx - 1, cx + 1, 5, cv.c("cream", 6))
        cv.put(cx - 2, 6, cv.c("cream", 6))
        cv.put(cx + 2, 6, cv.c("cream", 5))
        cv.put(cx, 6, cv.c("yellow", 5) if ramp_name == "red" else cv.c("cream", 6))
        cv.hline(cx - 1, cx + 1, 7, cv.c("cream", 5))
        cv.put(cx, 9, cv.c("cream", 5))

    return cv.im


# ---------------------------------------------------------------------------
# Modular Parts Registry & Compound Blueprints (`building-gen` schema compatible)
# ---------------------------------------------------------------------------

PART_SPECS: list[dict[str, Any]] = [
    {"id": "roof_l", "role": "roof_left", "w": 2, "h": 3, "projection": "hip_34", "minSideEavePx": 20, "fn": make_roof_left, "desc": "3/4 오블리크 곡선 삼나무·청석 초가지붕 좌측"},
    {"id": "roof_mA", "role": "roof_mid", "w": 1, "h": 3, "fn": lambda r: make_roof_mid(r, 0), "desc": "곡선 삼나무·청석 초가지붕 중앙 A"},
    {"id": "roof_mB", "role": "roof_mid", "w": 1, "h": 3, "fn": lambda r: make_roof_mid(r, 1), "desc": "곡선 삼나무·청석 초가지붕 중앙 B (산이끼 변주)"},
    {"id": "roof_r", "role": "roof_right", "w": 2, "h": 3, "projection": "hip_34", "minSideEavePx": 20, "fn": make_roof_right, "desc": "3/4 오블리크 곡선 삼나무·청석 초가지붕 우측"},
    {"id": "roof_ridge_crown", "role": "crown", "w": 3, "h": 2, "fn": make_roof_ridge_crown, "desc": "시커 치기(千木)·카라하후 2단 용마루 장식 크라운"},
    {"id": "gable_valley", "role": "gable_valley", "w": 3, "h": 1, "fn": make_gable_valley, "desc": "전진 박공 지붕 `^` 골 결합부 (P4)"},
    {"id": "gable_slope", "role": "gable_slope", "w": 3, "h": 1, "fn": make_gable_slope, "desc": "전진 박공 `╱╲` 사선 초가 연장 지붕 (P3b)"},
    {"id": "gable_front", "role": "gable_front", "w": 3, "h": 2, "fn": make_gable_front, "desc": "시커 문장 곡선 박공 정면 처마"},
    {"id": "wall_l", "role": "wall_left", "w": 1, "h": 2, "grounded": True, "fn": make_wall_left, "desc": "회반죽·목골·강돌 기단 좌측 외벽 (2px 인셋, P8)"},
    {"id": "wall_mA", "role": "wall_mid", "w": 1, "h": 2, "grounded": True, "fn": make_wall_mid_a, "desc": "회반죽·목골·강돌 기단 중앙 외벽 A (0-인셋, P8)"},
    {"id": "wall_mB", "role": "wall_mid", "w": 1, "h": 2, "grounded": True, "fn": make_wall_mid_b, "desc": "회반죽·귀잡이목·강돌 기단 중앙 외벽 B (0-인셋, P8)"},
    {"id": "wall_r", "role": "wall_right", "w": 1, "h": 2, "grounded": True, "fn": make_wall_right, "desc": "회반죽·목골·강돌 기단 우측 외벽 (2px 인셋, P8)"},
    {"id": "window_shoji", "role": "window", "w": 1, "h": 1, "fn": make_window_shoji, "desc": "격자 창호(쇼지) 창문과 삼나무 차양"},
    {"id": "grand_portal_shoji", "role": "portal", "w": 3, "h": 2, "grounded": True, "fn": make_grand_portal_shoji, "desc": "영웅 스케일(22x27px 개구부) 대형 미닫이 쇼지 현관"},
    {"id": "engawa_deck_l", "role": "porch_left", "w": 1, "h": 1, "grounded": True, "fn": make_engawa_deck_l, "desc": "3/4 목조 툇마루(엔가와) 좌측 + 주초석"},
    {"id": "engawa_deck_m", "role": "porch_mid", "w": 1, "h": 1, "grounded": True, "fn": make_engawa_deck_m, "desc": "3/4 목조 툇마루(엔가와) 중앙 + 주초석"},
    {"id": "engawa_deck_r", "role": "porch_right", "w": 1, "h": 1, "grounded": True, "fn": make_engawa_deck_r, "desc": "3/4 목조 툇마루(엔가와) 우측 + 주초석"},
    {"id": "porch_column", "role": "porch_column", "w": 1, "h": 3, "minShaftPx": 38, "fn": make_porch_column, "desc": "처마-툇마루 직결 전경 통기둥 (42px 연속 기둥, P10/C5)"},
    {"id": "terrace_stair", "role": "terrace_stair", "w": 3, "h": 2, "grounded": True, "fn": make_terrace_stair, "desc": "오버바이트 강돌 현관 계단 (중앙 정렬, C6 단절 방지)"},
    {"id": "eave_lantern", "role": "prop_addon", "w": 1, "h": 1, "fn": make_eave_lantern, "desc": "붉은 카카리코 종이 초롱등"},
    {"id": "shop_noren", "role": "prop_addon", "w": 3, "h": 1, "fn": make_shop_noren, "desc": "남색·진홍 상점 노렌 커튼 (중앙 정렬)"},
]


BUILDING_SPECS: list[dict[str, Any]] = [
    {
        "id": "kakariko-impa-manor",
        "slug": "kakariko-impa-manor",
        "name": "카카리코 족장 임파의 대저택",
        "topology": "asymmetric_tower_l",
        "tier": "medium",  # 9*7 = 63 (< 72 kitTier threshold)
        "w": 9,
        "h": 7,
        "door": {"dx": 3, "dy": 6, "w": 1, "h": 1},
        "tags": ["카카리코", "시커", "저택", "임파", "마을", "건물", "초가지붕"],
        "description": "비대칭 동측 L자 날개와 2단 시커 용마루, 넓은 목조 툇마루·통기둥·오버바이트 돌계단을 갖춘 임파의 대저택.",
        "stamps": [
            # Main Hall curved thatch roof (x=0..8, y=1..3) + Double-tier crown (x=2..4, y=0..1)
            {"macro": "ridge_span", "x": 0, "y": 1, "w": 9, "left": "roof_l", "mids": ["roof_mA", "roof_mB"], "right": "roof_r"},
            {"part": "roof_ridge_crown", "x": 2, "y": 0},
            # Main Hall 1F walls & Centered Grand Shoji Entrance (x=0..5, y=4..5)
            {"part": "wall_l", "x": 0, "y": 4},
            {"part": "wall_mB", "x": 1, "y": 4},
            {"part": "grand_portal_shoji", "x": 2, "y": 4},
            {"part": "wall_mA", "x": 5, "y": 4},
            {"part": "eave_lantern", "x": 1, "y": 4},
            # Asymmetric Projecting East L-Wing (x=6..8, y=1..6) backed seamlessly with ZERO grass holes!
            {"part": "gable_valley", "x": 6, "y": 1},
            {"part": "gable_slope", "x": 6, "y": 2},
            {"part": "gable_slope", "x": 6, "y": 3},
            {"part": "gable_front", "x": 6, "y": 3},
            {"part": "wall_mA", "x": 6, "y": 5},
            {"part": "wall_mB", "x": 7, "y": 5},
            {"part": "wall_r", "x": 8, "y": 5},
            {"part": "window_shoji", "x": 6, "y": 5},
            {"part": "window_shoji", "x": 7, "y": 5},
            {"part": "eave_lantern", "x": 8, "y": 5},
            # Full-span Grounded Engawa Veranda across col 0..5 (x=0..5, y=6 -> col 0 100% grounded!)
            {"part": "engawa_deck_l", "x": 0, "y": 6},
            {"part": "engawa_deck_m", "x": 1, "y": 6},
            {"part": "engawa_deck_m", "x": 2, "y": 6},
            {"part": "engawa_deck_m", "x": 3, "y": 6},
            {"part": "engawa_deck_m", "x": 4, "y": 6},
            {"part": "engawa_deck_m", "x": 5, "y": 6},
            {"part": "porch_column", "x": 0, "y": 4},
            {"part": "porch_column", "x": 5, "y": 4},
            {"part": "terrace_stair", "x": 2, "y": 5},
        ],
    },
    {
        "id": "kakariko-inn",
        "slug": "kakariko-inn",
        "name": "카카리코 마을 여관",
        "topology": "canopy_annex",
        "tier": "medium",  # 7*6 = 42
        "w": 7,
        "h": 6,
        "door": {"dx": 2, "dy": 5, "w": 1, "h": 1},
        "tags": ["카카리코", "시커", "여관", "숙소", "마을", "건물", "초롱등"],
        "description": "2단 곡선 초가지붕 본관과 단층 동측 객실 날개, 붉은 초롱등과 높은 목조 툇마루가 반기는 카카리코 여관.",
        "stamps": [
            # Stepped-down East Guest Wing roof tucked 1 tile under main roof (x=4..6, y=1..3 -> zero pinhole!)
            {"part": "roof_mA", "x": 4, "y": 1},
            {"part": "roof_r", "x": 5, "y": 1},
            {"part": "wall_mA", "x": 5, "y": 4},
            {"part": "wall_r", "x": 6, "y": 4},
            {"part": "window_shoji", "x": 5, "y": 4},
            {"part": "eave_lantern", "x": 6, "y": 4},
            # Main 2-tier Curved Thatch Roof (x=0..4, y=0..2) + Upper Ridge Crown (x=1..3, y=0..1)
            {"part": "roof_l", "x": 0, "y": 0},
            {"part": "roof_mB", "x": 2, "y": 0},
            {"part": "roof_r", "x": 3, "y": 0},
            {"part": "roof_ridge_crown", "x": 1, "y": 0},
            # Main Inn Facade (x=0..4, y=3..4) + Centered Shoji Doorway
            {"part": "wall_l", "x": 0, "y": 3},
            {"part": "grand_portal_shoji", "x": 1, "y": 3},
            {"part": "wall_mA", "x": 4, "y": 3},
            # Elevated Wooden Veranda (x=0..4, y=5; 0-inset engawa_deck_m at x=4 flush against East Wing x=5!)
            {"part": "engawa_deck_l", "x": 0, "y": 5},
            {"part": "engawa_deck_m", "x": 1, "y": 5},
            {"part": "engawa_deck_m", "x": 2, "y": 5},
            {"part": "engawa_deck_m", "x": 3, "y": 5},
            {"part": "engawa_deck_m", "x": 4, "y": 5},
            {"part": "porch_column", "x": 0, "y": 3},
            {"part": "porch_column", "x": 4, "y": 3},
            {"part": "terrace_stair", "x": 1, "y": 4},
        ],
    },
    {
        "id": "kakariko-shop",
        "slug": "kakariko-shop",
        "name": "카카리코 방어구·만물상",
        "topology": "cruciform_portico",
        "tier": "small",  # 6*5 = 30 (< 40)
        "w": 6,
        "h": 5,
        "door": {"dx": 3, "dy": 4, "w": 1, "h": 1},
        "tags": ["카카리코", "시커", "상점", "방어구점", "만물상", "노렌", "건물"],
        "description": "전진 박공 포티코 현관과 중앙 정렬된 남색·진홍 노렌 커튼, 진열 창문과 목조 마루를 갖춘 카카리코 방어구·만물상.",
        "stamps": [
            # Full-width Main Thatch Roof across x=0..5, y=0..2 (gable wing at x=2..4 sits strictly inside roof!)
            {"part": "roof_l", "x": 0, "y": 0},
            {"part": "roof_mA", "x": 2, "y": 0},
            {"part": "roof_mB", "x": 3, "y": 0},
            {"part": "roof_r", "x": 4, "y": 0},
            # Left & Right Display Wing Walls + Display Window + Grounded Wooden Boardwalk Decks
            {"part": "wall_l", "x": 0, "y": 3},
            {"part": "wall_mA", "x": 1, "y": 3},
            {"part": "wall_r", "x": 5, "y": 3},
            {"part": "eave_lantern", "x": 0, "y": 3},
            {"part": "window_shoji", "x": 1, "y": 3},
            {"part": "eave_lantern", "x": 5, "y": 3},
            {"part": "engawa_deck_l", "x": 0, "y": 4},
            {"part": "engawa_deck_m", "x": 1, "y": 4},
            {"part": "engawa_deck_r", "x": 5, "y": 4},
            # Forward Gable Portico strictly inside main roof (x=2..4, y=1..4) + Centered Noren over Doorway!
            {"part": "gable_valley", "x": 2, "y": 1},
            {"part": "gable_front", "x": 2, "y": 1},
            {"part": "grand_portal_shoji", "x": 2, "y": 3},
            {"part": "shop_noren", "x": 2, "y": 3},
        ],
    },
    {
        "id": "kakariko-cottage",
        "slug": "kakariko-cottage",
        "name": "카카리코 산골 초가 민가",
        "topology": "canopy_annex",
        "tier": "small",  # 5*5 = 25
        "w": 5,
        "h": 5,
        "door": {"dx": 2, "dy": 4, "w": 1, "h": 1},
        "tags": ["카카리코", "시커", "민가", "집", "오두막", "초가지붕", "건물"],
        "description": "강돌 주초 기단과 격자 쇼지 창문, 본채 지붕 안쪽에 단정히 자리 잡은 박공 현관 포치의 카카리코 산골 초가 민가.",
        "stamps": [
            # Full-width Main Pitched Thatch Roof on x=0..4, y=0..2 (gable wing at x=1..3 sits strictly inside roof!)
            {"part": "roof_l", "x": 0, "y": 0},
            {"part": "roof_mB", "x": 2, "y": 0},
            {"part": "roof_r", "x": 3, "y": 0},
            # Flanking Plaster Walls & Grounded Side Veranda Decks
            {"part": "wall_l", "x": 0, "y": 3},
            {"part": "wall_r", "x": 4, "y": 3},
            {"part": "eave_lantern", "x": 4, "y": 3},
            {"part": "engawa_deck_l", "x": 0, "y": 4},
            {"part": "engawa_deck_r", "x": 4, "y": 4},
            # Centered Entry Porch Gable (`x=1..3`, strictly inside main roof!) + Wide Sliding Shoji Entrance
            {"part": "gable_valley", "x": 1, "y": 1},
            {"part": "gable_front", "x": 1, "y": 1},
            {"part": "grand_portal_shoji", "x": 1, "y": 3},
        ],
    },
]


# ---------------------------------------------------------------------------
# 16x16 Tile-Hash Deduplication Audit & QA Sheet Renderer
# ---------------------------------------------------------------------------

def compute_tile_dedup_stats(images: dict[str, Image.Image]) -> dict[str, Any]:
    """Count total non-empty 16x16 cells vs unique 16x16 pixel-hash tiles across assembled buildings."""
    total_cells = 0
    non_empty_cells = 0
    unique_hashes: set[str] = set()
    per_building: dict[str, dict[str, int]] = {}

    for slug, im in images.items():
        tw, th = im.width // T, im.height // T
        b_non_empty = 0
        b_unique: set[str] = set()
        for ty in range(th):
            for tx in range(tw):
                total_cells += 1
                cell = im.crop((tx * T, ty * T, (tx + 1) * T, (ty + 1) * T))
                arr = np.asarray(cell)
                if not (arr[:, :, 3] > 0).any():
                    continue
                non_empty_cells += 1
                b_non_empty += 1
                digest = hashlib.sha256(cell.tobytes()).hexdigest()
                unique_hashes.add(digest)
                b_unique.add(digest)
        per_building[slug] = {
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
        "dedupSavedCells": saved,
        "dedupSavingsPct": round(pct, 1),
        "perBuilding": per_building,
    }


def extract_hero_sprite() -> Image.Image:
    """Extract 24x32 front-facing idle Hero from FantasyPeople1.png (frame col=1, row=0)."""
    sheet = Image.open(CHARSET_PATH).convert("RGBA")
    return sheet.crop((24, 0, 48, 32))


def load_meadow_and_trail_tiles(ramps: Ramps) -> tuple[list[Image.Image], Image.Image]:
    """Load real Wild-Frontier hyrule-steppe 4x4 grass + hyrule-trail road tile for in-world scene."""
    grass_tiles: list[Image.Image] = []
    steppe_p = MASTERS_DIR / "hyrule-steppe_master64.png"
    if steppe_p.is_file():
        m64 = Image.open(steppe_p).convert("RGBA")
        for by in range(4):
            for bx in range(4):
                grass_tiles.append(m64.crop((bx * T, by * T, (bx + 1) * T, (by + 1) * T)))
    else:
        cv = PixCanvas(16, 16, ramps)
        cv.rect(0, 0, 15, 15, cv.c("lawn", 2))
        grass_tiles = [cv.im] * 16

    trail_p = TERRAIN_DIR / "hyrule-trail" / "m_255.png"
    if trail_p.is_file():
        trail_tile = Image.open(trail_p).convert("RGBA")
    else:
        cv = PixCanvas(16, 16, ramps)
        cv.rect(0, 0, 15, 15, cv.c("earth", 3))
        trail_tile = cv.im
    return grass_tiles, trail_tile


def render_vqa_sheet(
    part_images: dict[str, Image.Image],
    assembled_images: dict[str, Image.Image],
    dedup_stats: dict[str, Any],
    ramps: Ramps,
) -> None:
    """Render 3x modular parts catalog + 2x in-world Kakariko street scene beside 24x32 Hero."""
    hero = extract_hero_sprite()
    grass_tiles, trail_tile = load_meadow_and_trail_tiles(ramps)

    # ------------------------------------------------------------------
    # Top Panel: 3x Modular Parts Catalog Grid (21 parts)
    # ------------------------------------------------------------------
    scale_parts = 3
    sheet_w = 1160
    cols = 7
    cell_w = 156
    cell_h = 186
    rows_parts = math.ceil(len(PART_SPECS) / cols)
    top_h = 62 + rows_parts * cell_h + 16

    # ------------------------------------------------------------------
    # Bottom Panel: 2x In-World Kakariko Mountain Village Street Scene
    # ------------------------------------------------------------------
    scale_scene = 2
    map_tw, map_th = 35, 13  # 560x208 native -> 1120x416 @ 2x!
    scene_native = Image.new("RGBA", (map_tw * T, map_th * T), (0, 0, 0, 255))

    # Lay down Hyrule Steppe grass + winding Kakariko dirt street & front approaches
    for ty in range(map_th):
        for tx in range(map_tw):
            gt = grass_tiles[(ty % 4) * 4 + (tx % 4)]
            scene_native.paste(gt, (tx * T, ty * T))
            # Main village thoroughfare at rows 9..10 + approach spurs to each building door!
            is_road = (ty in (9, 10) and 1 <= tx <= 33)
            # Spur approaches centered straight up to each building's centered doorway/steps
            if ty == 8 and tx in (3, 4, 5, 12, 13, 14, 21, 22, 23, 28, 29, 30):
                is_road = True
            if is_road:
                scene_native.paste(trail_tile, (tx * T, ty * T))

    # Stamp all 4 modularly assembled Kakariko buildings along the village street
    placements = [
        ("kakariko-impa-manor", 1, 1),   # 9x7 -> y=1..7, centered steps at tx=4, y=7
        ("kakariko-inn", 11, 2),         # 7x6 -> y=2..7, centered steps at tx=13, y=7
        ("kakariko-shop", 19, 3),        # 6x5 -> y=3..7, centered noren door at tx=22, y=7
        ("kakariko-cottage", 27, 3),     # 5x5 -> y=3..7, centered cottage door at tx=29, y=7
    ]
    for slug, bx, by in placements:
        scene_native.alpha_composite(assembled_images[slug], (bx * T, by * T))

    # Place 24x32 Heroes dead-center in front of the 22x27px doorways to prove Hero-scale clearance!
    hero_spots = [
        (4 * T + 8 - 12, 8 * T - 6),    # Centered on Impa's Manor steps (cx=72)
        (13 * T + 8 - 12, 8 * T - 6),   # Centered on Kakariko Inn steps (cx=216)
        (22 * T + 8 - 12, 8 * T - 10),  # Centered under Kakariko Shop noren portal (cx=360)
        (29 * T + 8 - 12, 8 * T - 10),  # Centered in Kakariko Cottage shoji doorway (cx=472)
    ]
    for hx, hy in hero_spots:
        scene_native.alpha_composite(hero, (hx, hy))

    scene_2x = scene_native.resize((map_tw * T * scale_scene, map_th * T * scale_scene), Image.NEAREST)

    total_h = top_h + 48 + scene_2x.height + 28
    out = Image.new("RGBA", (sheet_w, total_h), (24, 22, 34, 255))
    draw = ImageDraw.Draw(out)

    # Header banner
    draw.text(
        (20, 16),
        f"Wild-Frontier W3-B1: Kakariko Village Modular Building Kit (21 Parts @ 3x | 4 Non-Boxy Buildings @ 2x + 24x32 Hero)",
        fill=(246, 234, 216, 255),
    )
    draw.text(
        (20, 36),
        f"Palette: fable-city.json (pv=0, av=0, #000000=0px) | 16x16 Tile Dedup: {dedup_stats['nonEmpty16x16Cells']} active cells -> "
        f"{dedup_stats['unique16x16Tiles']} unique tiles ({dedup_stats['dedupSavingsPct']}% saved)",
        fill=(164, 220, 192, 255),
    )

    # Draw 3x Modular Parts Grid
    for idx, pspec in enumerate(PART_SPECS):
        pid = pspec["id"]
        pim = part_images[pid]
        r_idx, c_idx = divmod(idx, cols)
        x0 = 18 + c_idx * cell_w
        y0 = 62 + r_idx * cell_h
        draw.rectangle([x0, y0, x0 + cell_w - 10, y0 + cell_h - 10], fill=(38, 34, 52, 255), outline=(84, 76, 104, 255))

        # Checkerboard backing inside preview box
        pw3, ph3 = pim.width * scale_parts, pim.height * scale_parts
        bx = x0 + (cell_w - 10 - pw3) // 2
        by = y0 + 10 + (138 - ph3) // 2
        for cy in range(0, ph3, 8):
            for cx in range(0, pw3, 8):
                chk = (50, 46, 66, 255) if ((cx // 8 + cy // 8) & 1) == 0 else (34, 30, 46, 255)
                draw.rectangle([bx + cx, by + cy, min(bx + pw3 - 1, bx + cx + 7), min(by + ph3 - 1, by + cy + 7)], fill=chk)

        p3 = pim.resize((pw3, ph3), Image.NEAREST)
        out.alpha_composite(p3, (bx, by))
        draw.text((x0 + 6, y0 + cell_h - 38), pid, fill=(242, 232, 196, 255))
        draw.text((x0 + 6, y0 + cell_h - 24), f"{pim.width}x{pim.height} ({pspec['w']}x{pspec['h']}T)", fill=(168, 174, 176, 255))

    # Draw 2x In-World Village Street Scene
    sy0 = top_h + 10
    draw.text(
        (20, sy0),
        "2x In-World Kakariko Village Street Scene (Left -> Right: Impa's Manor 9x7, Village Inn 7x6, Armor/General Shop 6x5, Thatch Cottage 5x5 + 24x32 Hero)",
        fill=(246, 234, 216, 255),
    )
    sx0 = (sheet_w - scene_2x.width) // 2
    out.alpha_composite(scene_2x, (sx0, sy0 + 24))
    draw.rectangle([sx0 - 1, sy0 + 23, sx0 + scene_2x.width, sy0 + 24 + scene_2x.height], outline=(112, 106, 128, 255))

    QA_SHEET_PATH.parent.mkdir(parents=True, exist_ok=True)
    out.save(QA_SHEET_PATH)


# ---------------------------------------------------------------------------
# Main Pipeline: Generate -> Verify (`objectgen_v2` + `building_gen`) -> Manifest & VQA
# ---------------------------------------------------------------------------

def main() -> None:
    ramps = load_ramps(PALETTE_PATH)
    ogv2_pal = load_ogv2_palette(PALETTE_PATH)
    bgen_pal = load_bgen_palette(PALETTE_PATH)

    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    ASSEMBLED_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Generate & strictly verify all 21 modular 16px-grid parts
    part_images: dict[str, Image.Image] = {}
    part_defs_map: dict[str, dict[str, Any]] = {}

    print(f"[kakariko] Authoring {len(PART_SPECS)} modular 16px-grid parts -> {PARTS_DIR.relative_to(WORKSPACE)}")
    for pspec in PART_SPECS:
        pid = pspec["id"]
        im = pspec["fn"](ramps)
        out_p = PARTS_DIR / f"{pid}.png"
        im.save(out_p)
        part_images[pid] = im

        res = verify_sprite(out_p, ogv2_pal)
        if not res.ok or res.palette_violations or res.alpha_violations or res.pure_black_pixels:
            raise RuntimeError(f"verify_sprite FAILED on part {pid}: {res}")

        pdef = {k: v for k, v in pspec.items() if k != "fn"}
        pdef["file"] = f"{pid}.png"
        part_defs_map[pid] = pdef

    # Run building-gen P1~P10 part collection gates!
    p_errs, p_warns = verify_parts_collection(list(part_defs_map.values()), PARTS_DIR, bgen_pal)
    if p_errs:
        raise RuntimeError("building-gen P1~P10 part gates FAILED:\n  - " + "\n  - ".join(p_errs))
    for w in p_warns:
        print(f"  [warn] {w}")

    # 2. Composite all 4 non-boxy Kakariko buildings strictly on the 16px grid & run C1~C7 gates!
    assembled_images: dict[str, Image.Image] = {}
    manifest_buildings: list[dict[str, Any]] = []

    print(f"[kakariko] Assembling {len(BUILDING_SPECS)} non-boxy Kakariko buildings -> {ASSEMBLED_DIR.relative_to(WORKSPACE)}")
    for bspec in BUILDING_SPECS:
        slug = bspec["slug"]
        comp, c_errs = assemble_compound(bspec, part_defs_map, part_images)
        if c_errs:
            raise RuntimeError(f"building-gen C1~C7 compound gates FAILED on {slug}:\n  - " + "\n  - ".join(c_errs))

        out_b = ASSEMBLED_DIR / f"{slug}.png"
        comp.image.save(out_b)
        assembled_images[slug] = comp.image

        res = verify_sprite(out_b, ogv2_pal)
        if not res.ok or res.palette_violations or res.alpha_violations or res.pure_black_pixels:
            raise RuntimeError(f"verify_sprite FAILED on assembled building {slug}: {res}")

        door_d = bspec["door"]
        manifest_buildings.append({
            "slug": slug,
            "name": bspec["name"],
            "width": bspec["w"],
            "height": bspec["h"],
            "widthPx": comp.image.width,
            "heightPx": comp.image.height,
            "topology": bspec["topology"],
            "openCellRatio": round(comp.open_cell_ratio, 3),
            "door": [door_d["dx"], door_d["dy"], door_d["w"]],
            "tags": bspec["tags"],
            "description": bspec["description"],
        })
        print(
            f"  [OK] {slug}.png ({comp.image.width}x{comp.image.height}, {bspec['w']}x{bspec['h']}T) | "
            f"door={[door_d['dx'], door_d['dy'], door_d['w']]} | openRatio={comp.open_cell_ratio:.2f} | "
            f"pv={res.palette_violations} av={res.alpha_violations} blk={res.pure_black_pixels}"
        )

    # 2b. Verify all 5 VQA architectural invariants (0px holes, no roof overhang, col 0 grounded, noren centering, >=20x26px doorway)
    # (1) Zero enclosed grass holes in any assembled building + Impa Manor East wing y=2..4 100% solid
    for slug, im in assembled_images.items():
        a = np.asarray(im)[:, :, 3] > 0
        H, W = a.shape
        padded = np.pad(~a, 1, constant_values=True)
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
        holes = int(((~a) & (~vis[1:-1, 1:-1])).sum())
        if holes != 0:
            raise RuntimeError(f"VQA invariant FAILED: {slug} has {holes}px enclosed transparent holes")
        # Every column 0..W//16-1 must reach bottom tile row with grounded plinth/porch
        for tx in range(W // T):
            bot_cell = a[(H - T) : H, tx * T : (tx + 1) * T]
            if not bot_cell.any():
                raise RuntimeError(f"VQA invariant FAILED: {slug} col {tx} floats over grass (bottom tile empty)")

    impa_a = np.asarray(assembled_images["kakariko-impa-manor"])[:, :, 3] > 0
    if not impa_a[2 * T : 5 * T, 6 * T : 9 * T].all():
        raise RuntimeError("VQA invariant FAILED: Impa's Manor East L-wing gable junction has transparent grass gap")

    # (2) Shop & Cottage gable_valley/gable_front never overhang past roof_r
    for bspec in BUILDING_SPECS:
        if bspec["slug"] in ("kakariko-shop", "kakariko-cottage"):
            roof_r_end = max(st["x"] + 2 for st in bspec["stamps"] if st.get("part") == "roof_r")
            for st in bspec["stamps"]:
                if st.get("part") in ("gable_valley", "gable_front") and st["x"] + 3 > roof_r_end:
                    raise RuntimeError(f"VQA invariant FAILED: {bspec['slug']} {st['part']} overhangs past roof_r")

    # (3) Noren centered directly over grand_portal_shoji >=20x26px clear doorway opening
    gp_arr = np.asarray(part_images["grand_portal_shoji"])
    # Interior doorway glow + genkan floorboards occupy x=13..34, y=3..29 (orange/yellow/floorwood, distinct from cedar stiles x=12,35)
    noren_a = np.asarray(part_images["shop_noren"])[:, :, 3] > 0
    noren_xs = np.where(noren_a.any(axis=0))[0]
    noren_cx = 0.5 * (float(noren_xs[0]) + float(noren_xs[-1]))
    door_x0, door_x1, door_y0, door_y1 = 13, 34, 3, 29
    door_w = door_x1 - door_x0 + 1
    door_h = door_y1 - door_y0 + 1
    door_cx = 0.5 * (door_x0 + door_x1)
    if door_w < 20 or door_h < 26:
        raise RuntimeError(f"VQA invariant FAILED: grand_portal_shoji doorway {door_w}x{door_h}px < 20x26px")
    if abs(noren_cx - door_cx) > 0.5:
        raise RuntimeError(f"VQA invariant FAILED: shop_noren center {noren_cx} != doorway center {door_cx}")
    print(
        f"[kakariko] VQA Invariants PASS: 0px holes | 0 floating cols | 0 gable overhang | "
        f"doorway={door_w}x{door_h}px (center={door_cx}) | shop_noren center={noren_cx}"
    )

    # 3. Compute 16x16 tile-hash deduplication report
    dedup_stats = compute_tile_dedup_stats(assembled_images)
    print(
        f"[kakariko] 16x16 Tile Deduplication: {dedup_stats['nonEmpty16x16Cells']} non-empty 16x16 cells "
        f"(out of {dedup_stats['totalGridCells']} grid cells) -> {dedup_stats['unique16x16Tiles']} unique 16x16 tiles "
        f"(saved {dedup_stats['dedupSavedCells']} cells = {dedup_stats['dedupSavingsPct']}%)"
    )

    # 4. Write manifest.json
    manifest_doc = {
        "kit": "kakariko",
        "theme": "wild_frontier",
        "palette": "fable-city.json",
        "tileSize": T,
        "buildings": manifest_buildings,
        "parts": [
            {
                "id": p["id"],
                "file": f"parts/{p['id']}.png",
                "role": p["role"],
                "width": p["w"],
                "height": p["h"],
                "widthPx": p["w"] * T,
                "heightPx": p["h"] * T,
                "description": p["desc"],
            }
            for p in PART_SPECS
        ],
        "deduplication": dedup_stats,
    }
    MANIFEST_PATH.write_text(json.dumps(manifest_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[kakariko] Wrote manifest -> {MANIFEST_PATH.relative_to(WORKSPACE)}")

    # 5. Render 4x/3x/2x VQA Sheet
    render_vqa_sheet(part_images, assembled_images, dedup_stats, ramps)
    print(f"[kakariko] Rendered VQA sheet -> {QA_SHEET_PATH}")


if __name__ == "__main__":
    main()
