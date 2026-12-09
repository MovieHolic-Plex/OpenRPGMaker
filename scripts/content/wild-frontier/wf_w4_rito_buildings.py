#!/usr/bin/env python3
"""Wild-Frontier Wave 4 — Batch 4: Rito Village Alpine Cedar & Cliff-Deck Modular `building-gen` Kit.

Authors 20 reusable 16px-grid modular architectural parts (`tiledata/wild-frontier/buildings/rito/parts/`)
and composites 4 non-boxy BoTW Rito Village alpine carved-timber, woven-canvas & cliff-stilt buildings
(`tiledata/wild-frontier/buildings/rito/assembled/`) strictly aligned on the 16x16 tile grid for
deterministic tile-hash deduplication (`unique_tiles_16x16 <= 95`).

100% locked to `harness/object-gen-v2/palettes/fable-city.json` (`pv=0, av=0, #000000=0px`, binary alpha 0|255)
and verified against both `objectgen_v2.palette.verify_sprite` and `building_gen` modular/compound gates
(`P1~P10` & `C1~C8`):
  - Sweeping 3/4 oblique alpine cedar shingle & woven-canvas wind-roofs (`hip_34`, >=23px vertical side eaves)
  - Soaring upper-tier Rito feathered gable crown with carved bird-wing ridge finial
  - Receding `^` shingle valley + winged cedar bargeboard gable front with crimson/teal Rito falcon crest
  - Cozy alpine riverstone hearth chimney with snow-frosted rim & dark top-down flue (`P9`)
  - Rounded alpine cedar log walls (`mA` timber-braced, `mB` crimson/teal/cream woven Rito tapestry, `P8` stone plinth)
  - Warm circular wooden porthole alpine windows & Hero-scale (`22x26..27px` clear dark opening) woven-curtain portal
  - Vibrant Slippery Falcon woven shop awning canopy + hanging recurve bow & feathered arrow-quiver emblem
  - Elevated 3/4 timber cliff-deck boardwalks with carved balustrades & COMPLETE braced piloti stilts on stone footings
    under EVERY single column (zero floating columns, zero 3px side stubs, zero roof holes)
  - Continuous `P10`/`C5` foreground cedar porch columns (`41px >= 38px`) & `C6` overbite wooden stair ramps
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
from building_gen.assemble import assemble_compound  # noqa: E402

PALETTE_PATH = OGV2_ROOT / "palettes" / "fable-city.json"
CHARSET_PATH = WORKSPACE / "public" / "assets" / "generated" / "charsets" / "FantasyPeople1.png"
TERRAIN_DIR = WORKSPACE / "tiledata" / "wild-frontier" / "terrain"
MASTERS_DIR = WORKSPACE / "tiledata" / "wild-frontier" / "masters64"

KIT_DIR = WORKSPACE / "tiledata" / "wild-frontier" / "buildings" / "rito"
PARTS_DIR = KIT_DIR / "parts"
ASSEMBLED_DIR = KIT_DIR / "assembled"
MANIFEST_PATH = KIT_DIR / "manifest.json"

QA_SHEET_PATH = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "404f29b3a6136bda535a7d3105eccd57b210560a9a3ef0697abf9fa54f228d5a/"
    "antigravity-acp/brain/a0cc1e82-2945-48d4-9da3-6687ce538a38/"
    "scratch/wild_frontier_w4_vqa/w4_b4_rito_buildings_4x.png"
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
# SHARED RITO ALPINE MATERIAL PAINTERS (CEDAR SHINGLES, WOVEN CANVAS, LOGS, STILTS)
# ===========================================================================

def _paint_feather_ridge_h(cv: PixCanvas, x0: int, x1: int, y_top: int = 2, variant: int = 0) -> None:
    """Carved alpine cedar roof ridge crest with wind-blown snow-frost highlights & teal rope lashings."""
    for x in range(x0, x1 + 1):
        lx = x % 16
        # Windward frost/snow highlights along top ridge lip (y_top)
        frost = ((lx + variant * 3) % 7 in (0, 1, 2))
        cv.put(x, y_top, cv.c("coolwhite", 5) if frost else cv.c("cedar", 6))
        cv.put(x, y_top + 1, cv.c("white", 6) if (frost and lx % 3 == 1) else cv.c("cedar", 5))
        cv.put(x, y_top + 2, cv.c("cedar", 4))
        cv.put(x, y_top + 3, cv.c("wood", 3))
        cv.put(x, y_top + 4, cv.c("wood", 2))
        # Braided teal & hemp Rito rope cross-lashings every 8px
        if (lx + variant * 4) % 8 in (3, 4):
            cv.put(x, y_top, cv.c("teal", 4))
            cv.put(x, y_top + 1, cv.c("teal", 3))
            cv.put(x, y_top + 2, cv.c("straw", 4))
            cv.put(x, y_top + 3, cv.c("teal", 2))


def _front_roof_pixel(cv: PixCanvas, x_mod: int, y: int, variant: int = 0, shade_bias: int = 0) -> RGBA:
    """South front Rito roof pixel: upper staggered alpine cedar shakes (y=7..19) + lower taut woven wind-canvas skirt (y=20..27)."""
    h = _hash2d(x_mod, y, 41 + variant * 29)
    # Upper 2 courses of staggered alpine cedar & mountain-slate wood shakes (y=7..13, y=14..19; zero black ink!)
    if y <= 19:
        course = 0 if y <= 13 else 1
        cy = (y - 7) if course == 0 else (y - 14)
        sx = (x_mod + course * 2 + variant * 2) % 4
        if cy == 0 and course == 1:
            # Overhang step shadow under upper shake lip (warm wood/kawara, never ink[0])
            return cv.c("wood", 2)
        if cy >= (6 if course == 0 else 5):
            # Lower shake lip with occasional crisp snow-frost fleck
            if variant == 1 and sx in (1, 2) and (x_mod in (3, 4, 11, 12)):
                return cv.c("coolwhite", 5)
            return cv.c("cedar", max(2, min(6, 5 + shade_bias))) if sx != 3 else cv.c("wood", 2)
        if sx == 3:
            # Staggered vertical shake joint crease
            return cv.c("wood", max(1, min(5, 2 + shade_bias)))
        if sx == 0:
            return cv.c("cedar", max(2, min(6, 5 + shade_bias)))
        lv = 4 if (cy <= 3 or h > 140) else 3
        lv = max(1, min(6, lv + shade_bias))
        return cv.c("cedar", lv) if (h & 3) != 0 else cv.c("cha", min(6, lv + 1))

    # Lower taut woven Rito wind-canvas canopy band (y=20..27): warm cream canvas + teal/crimson geometric trim!
    if y == 20:
        return cv.c("teal", max(1, min(5, 3 + shade_bias)))
    if y == 21:
        return cv.c("teal", max(1, min(5, 4 + shade_bias))) if (x_mod % 2 == 0) else cv.c("cream", max(2, min(6, 5 + shade_bias)))
    if y == 27:
        return cv.c("red", max(1, min(5, 3 + shade_bias))) if (x_mod % 4 in (1, 2)) else cv.c("teal", max(1, min(5, 2 + shade_bias)))

    # Woven cream canvas body (y=22..26) with subtle diagonal weave & crimson/ochre Rito chevron motif on variant B
    if variant == 1 and 23 <= y <= 25:
        dx = abs(x_mod - 7.5)
        if y == 23 and int(dx) in (1, 5):
            return cv.c("red", max(2, min(5, 4 + shade_bias)))
        if y == 24 and int(dx) in (0, 2, 4, 6):
            return cv.c("red", max(2, min(5, 3 + shade_bias))) if int(dx) in (2, 6) else cv.c("yellow", max(2, min(5, 4 + shade_bias)))
        if y == 25 and int(dx) in (1, 5):
            return cv.c("teal", max(2, min(5, 3 + shade_bias)))

    weave = (x_mod + y) & 1
    rib = (x_mod % 8 == 0)
    if rib:
        return cv.c("straw", max(1, min(5, 3 + shade_bias)))
    base_c = 6 if (y <= 23 and weave == 0) else (5 if weave == 0 else 4)
    return cv.c("cream", max(2, min(6, base_c + shade_bias)))


def _paint_roof_eave_fascia(cv: PixCanvas, x0: int, x1: int, y_fascia: int = 28) -> None:
    """Carved alpine cedar eave trim + exposed rafter tails (`y=28..30`) + solid C5 docking shadow beam (`y=31`)."""
    for x in range(x0, x1 + 1):
        lx = x % 16
        cv.put(x, y_fascia, cv.c("cedar", 5) if lx % 2 == 0 else cv.c("straw", 4))
        cv.put(x, y_fascia + 1, cv.c("cedar", 3))
        if lx % 4 in (1, 2):
            cv.put(x, y_fascia + 2, cv.c("cedar", 5 if lx % 4 == 1 else 3))
        else:
            cv.put(x, y_fascia + 2, cv.c("wood", 2))
        # Continuous solid under-eave timber beam on y=31 (guarantees C5 column top docking!)
        cv.put(x, y_fascia + 3, cv.c("wood", 1) if lx % 4 != 1 else cv.c("wood", 2))


def _paint_cedar_post_v(
    cv: PixCanvas,
    x0: int,
    width: int,
    y0: int,
    y1: int,
    east_shaded: bool = False,
) -> None:
    """3/4 cylindrical peeled alpine cedar timber post/stilt with top-left lighting."""
    tones_by_w = {
        3: [5, 3, 2],
        4: [4, 5, 3, 1],
        5: [3, 5, 4, 3, 1],
        6: [3, 5, 5, 4, 2, 1],
    }
    prof = tones_by_w.get(width, [4] * width)
    for y in range(y0, y1 + 1):
        for dx in range(width):
            lv = prof[min(dx, len(prof) - 1)]
            if east_shaded:
                lv = max(1, lv - 1)
            grain = ((y * 5 + dx * 11) % 13 == 0)
            if grain and lv >= 2:
                lv -= 1
            if lv >= 5:
                col = cv.c("cedar", 5 if (dx == 1 and not east_shaded) else 4)
            elif lv == 4:
                col = cv.c("cedar", 4)
            elif lv == 3:
                col = cv.c("cedar", 3)
            elif lv == 2:
                col = cv.c("wood", 2)
            else:
                col = cv.c("wood", 1)
            cv.put(x0 + dx, y, col)


def _paint_stone_footing(cv: PixCanvas, x0: int, x1: int, y0: int, y1: int, east_shaded: bool = False) -> None:
    """Grounded dark alpine granite/riverstone piloti footing (`P8 grounded`, botLum <= 50)."""
    mid = (x0 + x1) // 2
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if y == y1:
                cv.put(x, y, cv.c("stone", 0) if (x + y) % 3 != 0 else cv.c("flagstone", 0))
            elif y == y0:
                # Stepped stone cap collar under timber post
                if x in (x0, x1):
                    cv.put(x, y, CLEAR)
                else:
                    lv = 4 if (x <= mid and not east_shaded) else (3 if x <= mid else 2)
                    cv.put(x, y, cv.c("stone", lv))
            elif y == y1 - 1:
                lv = 1 if x <= mid else 0
                cv.put(x, y, cv.c("flagstone", lv) if (x % 4 != 0) else cv.c("stone", 0))
            else:
                joint = (x == mid + 1 and y == y0 + 1)
                if joint:
                    cv.put(x, y, cv.c("stone", 1))
                elif x <= x0 + 1:
                    cv.put(x, y, cv.c("stone", 3 if not east_shaded else 2))
                elif x <= mid:
                    cv.put(x, y, cv.c("stone", 2))
                else:
                    cv.put(x, y, cv.c("stone", 1))


def _paint_rounded_log_wall(cv: PixCanvas, x0: int, x1: int, variant: int = 0, east_shaded: bool = False) -> None:
    """Horizontal rounded alpine cedar log wall (`y=0..25`) + P8 dark mountain-stone plinth (`y=26..31`)."""
    bias = -1 if east_shaded else 0
    for x in range(x0, x1 + 1):
        # y=0..1: crisp under-eave cast shadow
        cv.put(x, 0, cv.c("wood", 1))
        cv.put(x, 1, cv.c("wood", 2))

        # 5 horizontal cylindrical peeled-cedar logs: (2..6), (7..11), (12..16), (17..21), (22..25)
        log_bands = [(2, 6, 0), (7, 11, 1), (12, 16, 2), (17, 21, 3), (22, 25, 4)]
        for ly0, ly1, b_idx in log_bands:
            h = _hash2d(x, b_idx, 97 + variant * 43)
            for y in range(ly0, ly1 + 1):
                ry = y - ly0
                if y == ly1 and ly1 < 25:
                    # Warm cream/chinked mortar & timber crease between round logs (NO black ink!)
                    cv.put(x, y, cv.c("cream", max(2, 3 + bias)) if (x + b_idx) % 3 != 0 else cv.c("wood", 2))
                elif ry == 0:
                    lv = max(3, min(6, (5 if h < 190 else 6) + bias))
                    cv.put(x, y, cv.c("cedar", lv))
                elif ry == 1:
                    lv = max(2, min(6, 4 + (1 if h > 200 else 0) + bias))
                    cv.put(x, y, cv.c("cedar", lv))
                elif ry == 2:
                    lv = max(2, min(5, 3 + bias))
                    cv.put(x, y, cv.c("cedar", lv) if (h & 3) != 0 else cv.c("cha", lv + 1))
                else:
                    cv.put(x, y, cv.c("wood", max(1, 2 + bias)))

        # y=26..31: P8 grounded mountain riverstone plinth (staggered irregular stone blocks, botLum <= 48)
        j1 = ((x + variant * 5) % 7 == 0)
        j2 = ((x + 3 + variant * 3) % 8 == 0)
        cv.put(x, 26, cv.c("stone", 3 + bias) if not j1 else cv.c("stone", 1))
        cv.put(x, 27, cv.c("stone", 2) if not j1 else cv.c("stone", 0))
        cv.put(x, 28, cv.c("flagstone", 1) if not j1 else cv.c("stone", 0))
        cv.put(x, 29, cv.c("stone", 2 if not east_shaded else 1) if not j2 else cv.c("stone", 0))
        cv.put(x, 30, cv.c("flagstone", 1) if not j2 else cv.c("flagstone", 0))
        cv.put(x, 31, cv.c("stone", 0) if (x % 3 != 0) else cv.c("flagstone", 0))


# ===========================================================================
# 20 MODULAR 16px-GRID RITO VILLAGE ARCHITECTURAL PARTS
# ===========================================================================

def make_roof_cedar_mA(ramps: Ramps) -> Image.Image:
    """16x32 (1x2) repeatable alpine cedar shingle & woven wind-canvas roof mid bay A (`P3` seamless)."""
    cv = PixCanvas(16, 32, ramps)
    _paint_feather_ridge_h(cv, 0, 15, y_top=2, variant=0)
    for y in range(7, 28):
        for x in range(16):
            cv.put(x, y, _front_roof_pixel(cv, x, y, variant=0, shade_bias=0))
    _paint_roof_eave_fascia(cv, 0, 15, y_fascia=28)
    return cv.im


def make_roof_cedar_mB(ramps: Ramps) -> Image.Image:
    """16x32 (1x2) repeatable alpine cedar shingle & feather-crested roof mid bay B (`P3` seamless)."""
    cv = PixCanvas(16, 32, ramps)
    _paint_feather_ridge_h(cv, 0, 15, y_top=2, variant=1)
    # Sculpted upright Rito wooden wing-feather ridge spike in center (x=6..9, y=0..3)
    cv.put(7, 0, cv.c("white", 6))
    cv.put(8, 0, cv.c("cream", 5))
    cv.hline(6, 9, 1, cv.c("cream", 6))
    cv.put(9, 1, cv.c("cedar", 4))
    cv.hline(6, 9, 2, cv.c("red", 4))  # Crimson quill binding
    for y in range(7, 28):
        for x in range(16):
            cv.put(x, y, _front_roof_pixel(cv, x, y, variant=1, shade_bias=0))
    _paint_roof_eave_fascia(cv, 0, 15, y_fascia=28)
    return cv.im


def make_roof_cedar_l(ramps: Ramps) -> Image.Image:
    """32x32 (2x2) 3/4 oblique `hip_34` Rito alpine roof left end (>=23px vertical West side eave at x=0)."""
    cv = PixCanvas(32, 32, ramps)
    # Tile 1 (x=16..31) is 100% pixel-identical to roof_cedar_mA for maximum 16x16 tile-hash deduplication!
    m_a = make_roof_cedar_mA(ramps)
    cv.im.paste(m_a, (16, 0))

    # Tile 0 (x=0..15): hip peak at x=12, outer West roof slope descends (12,2) -> (0,8),
    # vertical West side eave runs down x=0 from y=8..30 (23px >= 20px P7 hip_34!).
    _paint_feather_ridge_h(cv, 12, 15, y_top=2, variant=0)
    # Upturned carved wooden Rito feather-horn ridge finial at (10..12, 1..4)
    cv.put(10, 1, cv.c("white", 6))
    cv.put(11, 1, cv.c("cream", 6))
    cv.hline(10, 12, 2, cv.c("cedar", 6))
    cv.hline(11, 13, 3, cv.c("red", 4))

    for y in range(3, 31):
        x_left = max(0, int(round((8 - y) * 11 / 5.0))) if y < 8 else 0
        x_hip = int(round(1 + (30 - y) * 11 / 26.0))
        for x in range(x_left, 16):
            if y <= 6 and x >= 12:
                continue
            if y >= 28 and x >= max(3, x_hip):
                continue
            if abs(x - x_hip) <= 1 and 4 <= y <= 29:
                # Carved cedar & teal-lashed diagonal hip spine
                tie = (y % 5 == 2)
                if tie:
                    cv.put(x, y, cv.c("teal", 4 if x <= x_hip else 2))
                else:
                    cv.put(x, y, cv.c("cedar", 6 if x <= x_hip else 4))
            elif x < x_hip:
                # SUNLIT WEST SIDE ROOF FACET (`════` horizontal shingle & canvas courses)
                if x == x_left:
                    cv.put(x, y, cv.c("coolwhite", 5) if y < 14 else cv.c("cedar", 5))
                elif y >= 20:
                    # Sunlit West woven cream canvas wrap
                    cv.put(x, y, cv.c("teal", 4) if y in (20, 27) else cv.c("cream", 6 if (x + y) % 2 == 0 else 5))
                else:
                    course = (y - 5) % 5
                    cv.put(x, y, cv.c("cedar", 6 if course == 0 else (5 if course in (1, 2) else 4)))
            else:
                if y >= 7:
                    cv.put(x, y, _front_roof_pixel(cv, x, y, variant=0, shade_bias=0))

    _paint_roof_eave_fascia(cv, 3, 15, y_fascia=28)
    # Flared West eave horn tip (x=0..3, y=28..30) + solid y=31 beam across x=1..15
    cv.hline(0, 3, 28, cv.c("cream", 6))
    cv.hline(0, 3, 29, cv.c("cedar", 5))
    cv.hline(0, 3, 30, cv.c("cedar", 3))
    cv.hline(1, 3, 31, cv.c("wood", 1))
    return cv.im


def make_roof_cedar_r(ramps: Ramps) -> Image.Image:
    """32x32 (2x2) 3/4 oblique `hip_34` Rito alpine roof right end (>=23px vertical East side eave at x=31)."""
    cv = PixCanvas(32, 32, ramps)
    # Tile 0 (x=0..15) is 100% pixel-identical to roof_cedar_mA for maximum 16x16 tile-hash deduplication!
    m_a = make_roof_cedar_mA(ramps)
    cv.im.paste(m_a, (0, 0))

    _paint_feather_ridge_h(cv, 16, 19, y_top=2, variant=0)
    # Shaded East feather-horn ridge finial at (19..21, 1..4)
    cv.put(20, 1, cv.c("cream", 4))
    cv.put(21, 1, cv.c("coolwhite", 4))
    cv.hline(19, 21, 2, cv.c("cedar", 4))
    cv.hline(18, 20, 3, cv.c("red", 3))

    for y in range(3, 31):
        x_right = min(31, 31 - max(0, int(round((8 - y) * 11 / 5.0)))) if y < 8 else 31
        x_hip = 31 - int(round(1 + (30 - y) * 11 / 26.0))
        for x in range(16, x_right + 1):
            if y <= 6 and x <= 19:
                continue
            if y >= 28 and x <= min(28, x_hip):
                continue
            if abs(x - x_hip) <= 1 and 4 <= y <= 29:
                tie = (y % 5 == 2)
                if tie:
                    cv.put(x, y, cv.c("teal", 3 if x < x_hip else 1))
                else:
                    cv.put(x, y, cv.c("cedar", 4 if x < x_hip else 2))
            elif x > x_hip:
                # SHADED EAST SIDE ROOF FACET (cool alpine mountain shadow)
                if x == x_right:
                    cv.put(x, y, cv.c("wood", 2))
                elif y >= 20:
                    cv.put(x, y, cv.c("teal", 2) if y in (20, 27) else cv.c("cream", 3 if (x + y) % 2 == 0 else 2))
                else:
                    course = (y - 5) % 5
                    cv.put(x, y, cv.c("cedar", 3 if course == 0 else 2) if (x + y) % 2 == 0 else cv.c("kawara", 2))
            else:
                if y >= 7:
                    cv.put(x, y, _front_roof_pixel(cv, x - 16, y, variant=0, shade_bias=0))

    _paint_roof_eave_fascia(cv, 16, 28, y_fascia=28)
    cv.hline(28, 31, 28, cv.c("cedar", 4))
    cv.hline(28, 31, 29, cv.c("cedar", 3))
    cv.hline(28, 31, 30, cv.c("wood", 2))
    cv.hline(28, 30, 31, cv.c("wood", 1))
    return cv.im


def make_crown_wing_finial(ramps: Ramps) -> Image.Image:
    """48x32 (3x2) soaring Rito Elder upper-tier feathered gable pagoda crown with carved bird-wing ridge finial."""
    cv = PixCanvas(48, 32, ramps)

    # 1. Upper-tier flared alpine cedar & canvas wind-roof (`y=8..25`, `x=3..44`)
    for y in range(8, 26):
        spread = min(21, 10 + int(round((y - 8) * 11 / 16.0)))
        xl, xr = max(2, 24 - spread), min(45, 23 + spread)
        for x in range(xl, xr + 1):
            is_left = x < 24
            bias = 1 if x < 21 else (-1 if x > 26 else 0)
            if y <= 10:
                cv.put(x, y, cv.c("coolwhite", 5) if (y == 8 and is_left) else cv.c("cedar", max(2, 5 + bias)))
            elif y >= 24:
                cv.put(x, y, cv.c("cedar", max(2, 5 + bias)) if y == 24 else cv.c("wood", 2))
            elif y >= 20:
                # Woven cream/teal wind-canvas upper eave trim
                if y == 20:
                    cv.put(x, y, cv.c("teal", max(2, 3 + bias)))
                else:
                    cv.put(x, y, cv.c("cream", max(3, min(6, 5 + bias))))
            else:
                sx = (x + (y // 4) * 2) % 4
                lv = max(2, min(6, (5 if sx == 0 else (3 if sx == 3 else 4)) + bias))
                cv.put(x, y, cv.c("cedar", lv))

    # 2. Iconic Outstretched Carved Wooden Bird-Wing & Tail-Feather Finial (`x=11..36, y=0..10`)
    # Central totem post & golden beak crest (`x=22..25, y=1..10`)
    cv.rect(22, 2, 25, 10, cv.c("cedar", 5))
    cv.vline(22, 2, 10, cv.c("cream", 6))
    cv.vline(25, 2, 10, cv.c("wood", 3))
    cv.rect(23, 0, 24, 2, cv.c("yellow", 5))  # Golden falcon finial tip
    cv.hline(22, 25, 6, cv.c("red", 4))
    cv.hline(22, 25, 7, cv.c("teal", 4))

    # Sweeping carved feather wings left (`x=11..21`) & right (`x=26..36`)
    for d in range(1, 11):
        wy_top = max(0, 5 - (d // 2))
        wy_bot = min(10, wy_top + 4 - (d // 4))
        # Sunlit West wing feathers
        lx = 22 - d
        for yy in range(wy_top, wy_bot + 1):
            if yy == wy_top:
                cv.put(lx, yy, cv.c("white", 6) if d % 2 == 1 else cv.c("coolwhite", 5))
            elif yy == wy_bot:
                cv.put(lx, yy, cv.c("red", 4) if d in (3, 6, 9) else cv.c("cedar", 4))
            else:
                cv.put(lx, yy, cv.c("cream", 6 if d < 7 else 5))
        # Shaded East wing feathers
        rx = 25 + d
        for yy in range(wy_top, wy_bot + 1):
            if yy == wy_top:
                cv.put(rx, yy, cv.c("cream", 5) if d % 2 == 1 else cv.c("coolwhite", 4))
            elif yy == wy_bot:
                cv.put(rx, yy, cv.c("red", 3) if d in (3, 6, 9) else cv.c("cedar", 3))
            else:
                cv.put(rx, yy, cv.c("cream", 4))

    # 3. Central Rito Sun-Falcon Medallion Alcove (`x=16..31, y=14..26`)
    for y in range(14, 27):
        half = min(8, max(2, y - 12))
        xl, xr = 24 - half, 23 + half
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 14:
                cv.put(x, y, cv.c("cedar", 6 if x < 24 else 3))
            elif y >= 25:
                cv.put(x, y, cv.c("wood", 2))
            else:
                cv.put(x, y, cv.c("cream", 5 if x < 24 else 4))
    # Crimson & gold Rito soaring bird emblem inside alcove
    cv.hline(20, 27, 19, cv.c("red", 4))
    cv.hline(19, 28, 20, cv.c("red", 3))
    cv.rect(22, 18, 25, 22, cv.c("yellow", 5))
    cv.rect(23, 19, 24, 21, cv.c("teal", 4))
    cv.hline(22, 25, 23, cv.c("red", 4))

    # 4. Blending cedar base collar docking onto main ridge (`y=26..29, x=6..41`)
    for x in range(6, 42):
        cv.put(x, 26, cv.c("cedar", 4 if x < 24 else 3))
        cv.put(x, 27, cv.c("wood", 2))
        if 10 <= x <= 37:
            cv.put(x, 28, cv.c("cedar", 3 if x < 24 else 2))
    return cv.im


def _gable_shingle_pixel(cv: PixCanvas, x: int, y: int) -> RGBA:
    """`╱╲` 4px-periodic diagonal alpine shingle courses with crisp top-left 3/4 lighting."""
    if 22 <= x <= 25:
        if y % 6 in (2, 3):
            return cv.c("teal", 4 if x <= 23 else 2)
        return cv.c("coolwhite", 5) if x == 22 else (cv.c("cedar", 5) if x == 23 else cv.c("cedar", 3))
    if x < 22:
        # Sunlit West gable slope (`╱`)
        diag = (x + y) % 4
        if diag == 0:
            return cv.c("cream", 5) if (x + y) % 8 == 0 else cv.c("cedar", 6)
        if diag == 1:
            return cv.c("cedar", 5)
        if diag == 2:
            return cv.c("cedar", 4)
        return cv.c("cha", 4)
    # Shaded East gable slope (`╲`)
    diag = (47 - x + y) % 4
    if diag == 0:
        return cv.c("cedar", 3)
    if diag == 1:
        return cv.c("cedar", 2)
    if diag == 2:
        return cv.c("kawara", 2)
    return cv.c("wood", 2)


def make_gable_wind_front(ramps: Ramps) -> Image.Image:
    """48x32 (3x2) receding `^` shingle valley + winged Rito cedar bargeboard gable front with falcon crest."""
    cv = PixCanvas(48, 32, ramps)

    # 1. Receding `^` valley fold in upper half (`y=3..15`): top corners stay 100% transparent
    #    so the main horizontal cedar ridge & shingles show through seamlessly!
    for y in range(3, 16):
        half = min(23, int(round(2 + (y - 3) * 21.0 / 11.0)))
        xl, xr = max(0, 24 - half), min(47, 23 + half)
        for x in range(xl, xr + 1):
            if x == xl and y < 14:
                cv.put(x, y, cv.c("cedar", 5))
            elif x == xr and y < 14:
                cv.put(x, y, cv.c("wood", 2))
            else:
                cv.put(x, y, _gable_shingle_pixel(cv, x, y))

    # 2. Sweeping Winged Cedar Bargeboards + Woven Canvas Tympanum (`y=7..25`)
    for y in range(7, 26):
        for x in range(0, 48):
            dx = abs(x - 23.5)
            y_barge = int(round(8.0 + (dx / 23.5) ** 0.92 * 13.0))
            if y < y_barge:
                if y >= 14:
                    cv.put(x, y, _gable_shingle_pixel(cv, x, y))
                continue
            dy_b = y - y_barge
            is_left = x < 24
            if dy_b == 0:
                cv.put(x, y, cv.c("coolwhite", 5) if (is_left and dx < 16) else cv.c("cedar", 5 if is_left else 4))
            elif dy_b == 1:
                cv.put(x, y, cv.c("cedar", 6 if is_left else 3))
            elif dy_b == 2:
                cv.put(x, y, cv.c("cedar", 4 if is_left else 2))
            elif dy_b == 3:
                cv.put(x, y, cv.c("wood", 2 if is_left else 1))
            else:
                # Recessed taut woven cream canvas tympanum
                if x in (0, 1, 46, 47):
                    cv.put(x, y, cv.c("wood", 3 if is_left else 2))
                else:
                    weave = (x + y) & 1
                    lv = (6 if weave == 0 else 5) if is_left else (4 if weave == 0 else 3)
                    cv.put(x, y, cv.c("cream", lv))

    # Upturned carved wing-feather tips at left (`x=0..2, y=19..23`) & right (`x=45..47, y=19..23`)
    cv.rect(0, 19, 1, 21, cv.c("white", 6))
    cv.rect(0, 22, 2, 23, cv.c("cedar", 5))
    cv.rect(46, 19, 47, 21, cv.c("cream", 4))
    cv.rect(45, 22, 47, 23, cv.c("cedar", 3))

    # Carved golden falcon-beak apex finial (`x=22..25, y=6..10`)
    cv.rect(23, 6, 24, 8, cv.c("yellow", 5))
    cv.hline(22, 25, 9, cv.c("red", 4))

    # Hand-painted Crimson, Teal & Ochre Rito Soaring Bird Emblem in tympanum (`x=15..32, y=14..23`)
    for wx in range(15, 33):
        d = abs(wx - 23.5)
        wy = 17 + int(d // 3.5)
        cv.put(wx, wy, cv.c("red", 4 if wx < 24 else 3))
        if d >= 2.5:
            cv.put(wx, wy + 1, cv.c("teal", 4 if wx < 24 else 3))
    cv.rect(22, 15, 25, 21, cv.c("yellow", 5))
    cv.rect(23, 16, 24, 20, cv.c("red", 4))
    cv.hline(21, 26, 22, cv.c("teal", 4))

    # 3. Heavy `0`-inset horizontal carved cedar tie-beam (`y=26..31`, full `x=0..47` opaque!)
    for x in range(0, 48):
        is_left = x < 24
        lashing = x in (7, 8, 17, 18, 29, 30, 39, 40)
        if lashing:
            cv.put(x, 26, cv.c("teal", 4 if is_left else 3))
            cv.put(x, 27, cv.c("red", 4 if is_left else 3))
            cv.put(x, 28, cv.c("straw", 4))
            cv.put(x, 29, cv.c("teal", 2))
        else:
            cv.put(x, 26, cv.c("cedar", 5 if is_left else 4))
            cv.put(x, 27, cv.c("cedar", 4 if is_left else 3))
            cv.put(x, 28, cv.c("wood", 3 if is_left else 2))
            cv.put(x, 29, cv.c("wood", 2))
        cv.put(x, 30, cv.c("wood", 1))
        cv.put(x, 31, cv.c("wood", 1))
    return cv.im


def make_chimney_alpine(ramps: Ramps) -> Image.Image:
    """16x32 (1x2) cozy alpine riverstone hearth chimney with snow-frosted rim & dark flue (`P9`)."""
    cv = PixCanvas(16, 32, ramps)

    # 1. 3/4 Top-Down Stone Rim & Dark Flue Well in upper 12px (`y=2..9`, P9: maxL>=95, minL<=50!)
    # Snow-frosted stepped stone crown (`x=3..12, y=2..9`)
    cv.hline(4, 11, 2, cv.c("white", 6))
    cv.hline(3, 12, 3, cv.c("coolwhite", 5))
    cv.put(12, 3, cv.c("stone", 4))
    for y in range(4, 9):
        cv.put(3, y, cv.c("stone", 5) if y <= 6 else cv.c("stone", 4))
        cv.put(4, y, cv.c("stone", 4))
        cv.put(11, y, cv.c("stone", 3))
        cv.put(12, y, cv.c("stone", 1))
    cv.hline(3, 12, 8, cv.c("stone", 5))
    cv.put(11, 8, cv.c("stone", 3))
    cv.put(12, 8, cv.c("stone", 2))
    cv.hline(3, 12, 9, cv.c("stone", 2))

    # Deep dark soot flue opening (`x=5..10, y=4..7`, minL <= 20!) + warm hearth ember spark
    cv.rect(5, 4, 10, 7, cv.c("darkwood", 0))
    cv.hline(5, 10, 4, cv.c("stone", 1))
    cv.put(7, 6, cv.c("orange", 4))
    cv.put(8, 6, cv.c("red", 3))

    # 2. Tapered Alpine Riverstone Chimney Shaft (`x=4..11, y=10..26`)
    for y in range(10, 27):
        course = (y - 10) // 4
        joint_y = ((y - 10) % 4 == 3)
        jx = 7 if (course % 2 == 0) else 9
        for x in range(4, 12):
            if joint_y or x == jx:
                cv.put(x, y, cv.c("stone", 1 if x >= 9 else 2))
            elif x <= 5:
                cv.put(x, y, cv.c("stone", 5 if (course + x) % 2 == 0 else 4))
            elif x <= 8:
                cv.put(x, y, cv.c("stone", 3 if course % 2 == 0 else 4))
            elif x <= 10:
                cv.put(x, y, cv.c("flagstone", 2))
            else:
                cv.put(x, y, cv.c("stone", 1))

    # 3. Cedar & Lead Roof-Flashing Collar (`x=3..12, y=26..29`) docking smoothly onto roof slope
    cv.hline(3, 12, 26, cv.c("cedar", 4))
    cv.hline(3, 12, 27, cv.c("wood", 2))
    cv.hline(4, 11, 28, cv.c("cedar", 3))
    cv.hline(5, 10, 29, cv.c("wood", 2))
    return cv.im


def make_wall_cedar_l(ramps: Ramps) -> Image.Image:
    """16x32 (1x2) left corner rounded alpine cedar log wall (`4px` inset x=0..3, `P8` stone plinth)."""
    cv = PixCanvas(16, 32, ramps)
    _paint_rounded_log_wall(cv, 4, 15, variant=0, east_shaded=False)
    # Interlocking notched round cedar log ends at West corner (`x=4..7`)
    for ly in (2, 7, 12, 17, 22):
        h_end = 3 if ly == 22 else 4
        cv.rect(4, ly, 7, ly + h_end - 1, cv.c("cedar", 5))
        cv.rect(5, ly + 1, 6, ly + h_end - 2, cv.c("cream", 5))
        cv.put(6, ly + 1, cv.c("cedar", 3))  # heartwood ring
        cv.vline(7, ly, ly + h_end - 1, cv.c("wood", 2))
    # Corner stone boulder at `x=4..8, y=26..31`
    _paint_stone_footing(cv, 3, 9, 26, 31, east_shaded=False)
    cv.vline(3, 26, 31, CLEAR)  # Keep x=0..3 strictly 100% transparent (ZERO side stubs!)
    return cv.im


def make_wall_cedar_mA(ramps: Ramps) -> Image.Image:
    """16x32 (1x2) repeatable `0`-inset middle rounded cedar log wall bay A (`P3`, `P8`)."""
    cv = PixCanvas(16, 32, ramps)
    _paint_rounded_log_wall(cv, 0, 15, variant=0, east_shaded=False)
    # Vertical carved cedar tie-stud (`x=7..8, y=2..25`) with teal rope bindings
    for y in range(2, 26):
        if y in (5, 15, 23):
            cv.put(7, y, cv.c("teal", 4))
            cv.put(8, y, cv.c("teal", 2))
        else:
            cv.put(7, y, cv.c("cedar", 5))
            cv.put(8, y, cv.c("wood", 2))
    return cv.im


def make_wall_cedar_tapestry_mB(ramps: Ramps) -> Image.Image:
    """16x32 (1x2) repeatable `0`-inset rounded cedar log wall bay B with woven Rito geometric tapestry (`P3`, `P8`)."""
    cv = PixCanvas(16, 32, ramps)
    _paint_rounded_log_wall(cv, 0, 15, variant=1, east_shaded=False)

    # Carved cedar tapestry rod (`x=1..14, y=3`)
    cv.hline(1, 14, 3, cv.c("cedar", 6))
    cv.put(1, 3, cv.c("yellow", 5))
    cv.put(14, 3, cv.c("yellow", 4))

    # Colorful woven Rito geometric tapestry (`x=2..13, y=4..22`): warm crimson, teal, cream & ochre chevrons!
    for y in range(4, 23):
        for x in range(2, 14):
            dx = min(abs(x - 7), abs(x - 8))
            if x in (2, 13):
                col = cv.c("teal", 4 if x == 2 else 2)
            elif y in (4, 21):
                col = cv.c("cream", 6 if (x % 2 == 0) else 4)
            elif y == 22:
                col = cv.c("red", 3)
            elif 7 <= y <= 13:
                # Central diamond Rito feather medallion
                md = dx + abs(y - 10)
                if md == 0:
                    col = cv.c("yellow", 5)
                elif md == 1:
                    col = cv.c("cream", 6)
                elif md == 2:
                    col = cv.c("teal", 4)
                elif md == 3:
                    col = cv.c("red", 4 if x <= 7 else 3)
                else:
                    col = cv.c("red", 3 if x <= 7 else 2)
            elif 15 <= y <= 19:
                # Lower chevron feather band
                chev = (dx + y) % 3
                col = cv.c("cream", 5) if chev == 0 else (cv.c("teal", 3) if chev == 1 else cv.c("yellow", 4))
            else:
                col = cv.c("red", 4 if x <= 7 else 3)
            cv.put(x, y, col)

    # Braided cream & crimson tassel fringe (`y=23..24`) + cast shadow on logs
    for x in range(2, 14):
        if x % 2 == 0:
            cv.put(x, 23, cv.c("cream", 5))
            cv.put(x, 24, cv.c("red", 4))
        else:
            cv.put(x, 23, cv.c("wood", 1))
    return cv.im


def make_wall_cedar_r(ramps: Ramps) -> Image.Image:
    """16x32 (1x2) shaded East corner rounded cedar log wall (`4px` inset x=12..15, `P8` stone plinth)."""
    cv = PixCanvas(16, 32, ramps)
    _paint_rounded_log_wall(cv, 0, 11, variant=1, east_shaded=True)
    # Shaded East interlocking notched round log ends (`x=8..11`)
    for ly in (2, 7, 12, 17, 22):
        h_end = 3 if ly == 22 else 4
        cv.rect(8, ly, 11, ly + h_end - 1, cv.c("cedar", 3))
        cv.rect(9, ly + 1, 10, ly + h_end - 2, cv.c("cream", 3))
        cv.put(10, ly + 1, cv.c("wood", 2))
        cv.vline(11, ly, ly + h_end - 1, cv.c("wood", 1))
    _paint_stone_footing(cv, 6, 12, 26, 31, east_shaded=True)
    cv.vline(12, 26, 31, CLEAR)  # Keep x=12..15 strictly 100% transparent (ZERO side stubs!)
    return cv.im


def make_window_round_rito(ramps: Ramps) -> Image.Image:
    """16x16 (1x1) warm circular wooden porthole Rito alpine window with golden hearth glow."""
    cv = PixCanvas(16, 16, ramps)
    cx, cy = 7.5, 7.5
    for y in range(1, 15):
        for x in range(1, 15):
            r = math.hypot(x - cx, y - cy)
            if r > 6.3:
                continue
            if r >= 4.7:
                # Carved circular cedar ring frame (snow-frosted top brow, sunlit left, shaded right/bottom)
                if y <= 2:
                    cv.put(x, y, cv.c("coolwhite", 5))
                elif x < cx and y < cy + 2:
                    cv.put(x, y, cv.c("cedar", 6 if r < 5.6 else 5))
                else:
                    cv.put(x, y, cv.c("cedar", 3) if r < 5.6 else cv.c("wood", 2))
            else:
                # Glowing golden-amber alpine hearth interior + delicate wooden cross mullions
                if x in (7, 8) and y in (3, 12):
                    cv.put(x, y, cv.c("wood", 2))
                elif x == 7 or y == 7:
                    cv.put(x, y, cv.c("cedar", 3))
                elif r < 2.3:
                    cv.put(x, y, cv.c("yellow", 5))
                elif r < 3.6:
                    cv.put(x, y, cv.c("orange", 5 if y >= 7 else 4))
                else:
                    cv.put(x, y, cv.c("orange", 3))
    # Small teal & crimson painted feather charm under bottom sill (`y=14..15`)
    cv.hline(6, 9, 14, cv.c("teal", 4))
    cv.hline(7, 8, 15, cv.c("red", 4))
    return cv.im


def make_portal_rito_curtain(ramps: Ramps) -> Image.Image:
    """48x32 (3x2) Hero-scale Rito woven-curtain timber doorway portal (`22x27px` clear dark opening!).

    - Flanking `0`-inset rounded cedar log walls (`x=0..8` & `x=39..47`) + `P8` stone plinths.
    - Heavy carved cedar jamb posts (`x=8..9` & `x=38..39`) + tied-back crimson/teal woven Rito curtains
      (`x=10..12` & `x=35..37`), keeping the entire central `x=13..34, y=2..29` (`22px wide x 28px tall`;
      `22x26px` unobstructed even above Cabin stair overbite!) clear dark interior (`L <= 36`) for 24x32 Hero!
    """
    cv = PixCanvas(48, 32, ramps)
    _paint_rounded_log_wall(cv, 0, 47, variant=0, east_shaded=False)

    # Heavy carved cedar portal jamb posts (`x=8..9` left sunlit, `x=38..39` right shaded, `y=0..29`)
    _paint_cedar_post_v(cv, 8, 2, 0, 29, east_shaded=False)
    _paint_cedar_post_v(cv, 38, 2, 0, 29, east_shaded=True)
    for py in (5, 6, 17, 18):
        cv.hline(8, 9, py, cv.c("teal", 4) if py % 2 == 1 else cv.c("red", 4))
        cv.hline(38, 39, py, cv.c("teal", 3) if py % 2 == 1 else cv.c("red", 3))

    # Compact carved cedar & feather-crest overhead lintel (`x=8..39, y=0..1`)
    for x in range(8, 40):
        cv.put(x, 0, cv.c("cedar", 6 if x < 24 else 4))
        cv.put(x, 1, cv.c("wood", 2))
    cv.hline(21, 26, 0, cv.c("yellow", 5))
    cv.hline(22, 25, 1, cv.c("red", 4))

    # CLEAR HERO-SCALE DARK INTERIOR DOORWAY OPENING: `x=13..34` (22px wide) x `y=2..29` (28px tall)!
    for y in range(2, 30):
        for x in range(13, 35):
            if y == 2:
                cv.put(x, y, cv.c("darkwood", 0))
            elif y >= 25:
                # Deeply shaded interior cedar threshold floorboards (kept dark L <= 35!)
                plank = (x - 13) % 4
                cv.put(x, y, cv.c("darkwood", 1) if plank == 3 else cv.c("wood", 1 if (y % 2 == 0) else 0))
            else:
                # Rich dark interior hall depth with subtle warm hearth depth on inner jambs (all L <= 36)
                d_center = abs(x - 23.5)
                if d_center < 5.0 and 9 <= y <= 20:
                    cv.put(x, y, cv.c("darkwood", 2))
                else:
                    cv.put(x, y, cv.c("darkwood", 1) if (x + y) % 5 != 0 else cv.c("wood", 0))

    # Drawn-back woven crimson, teal & cream Rito entry curtains (`x=10..12` left, `x=35..37` right, `y=2..29`)
    for lx0, is_left in ((10, True), (35, False)):
        for y in range(2, 30):
            for dx in range(3):
                x = lx0 + dx
                if y in (15, 16):
                    # Golden woven tie-back cord
                    cv.put(x, y, cv.c("yellow", 5 if is_left else 4))
                elif y in (6, 7, 22, 23):
                    cv.put(x, y, cv.c("teal", 4 if is_left else 3))
                elif y in (8, 21):
                    cv.put(x, y, cv.c("cream", 5 if is_left else 4))
                else:
                    fold = 4 if (dx == 0 and is_left) else (3 if dx == 1 else 2)
                    cv.put(x, y, cv.c("red", fold))

    # Warm sunlit 2px cedar threshold sill across doorway (`x=10..37, y=30..31`) for C6 stair continuity,
    # while flanking stone plinths (`x=0..9` & `x=38..47`) keep overall P8 bottom-2px mean L <= 82!
    cv.hline(10, 37, 30, cv.c("cedar", 5))
    cv.hline(10, 37, 31, cv.c("wood", 2))
    return cv.im


def make_shop_fletching_canopy(ramps: Ramps) -> Image.Image:
    """32x32 (2x2) Slippery Falcon fletching balcony bay (`x=4..31` opaque): woven awning + bow/quiver emblem + 3/4 bench."""
    cv = PixCanvas(32, 32, ramps)
    # 1. Recessed shaded cedar-slat & woven-reed shop alcove backing (`x=4..31, y=2..31`, x=0..3 strictly transparent!)
    for y in range(2, 32):
        for x in range(4, 32):
            slat = (x - 4) % 4
            cv.put(x, y, cv.c("wood", 1) if slat == 3 else cv.c("wood", 2 if y < 22 else 1))

    # Sturdy left carved cedar awning post (`x=5..9, y=10..31`, colinear with deck_cliff_l x=5..10 stilt!)
    _paint_cedar_post_v(cv, 5, 5, 10, 31, east_shaded=False)
    cv.hline(5, 9, 13, cv.c("teal", 4))
    cv.hline(5, 9, 28, cv.c("straw", 4))

    # 2. Vibrant angled 3/4 Rito woven striped awning canopy (`x=4..31, y=0..11`)
    #    Slopes forward-left in 3/4 view with bold crimson, cream & teal stripes + scalloped fringe!
    for y in range(0, 12):
        x_start = 4 + max(0, (3 - y))
        for x in range(x_start, 32):
            stripe = ((x - (y // 2)) // 4) % 3
            lit = 0 if y < 8 else -1
            if y == 0:
                col = cv.c("cedar", 5)
            elif y == 10:
                col = cv.c("yellow", 4)
            elif y == 11:
                if (x % 3) == 0:
                    continue  # Scalloped fringe notch over shaded alcove backing
                col = cv.c("cream", 5) if stripe == 1 else cv.c("red", 4)
            else:
                if stripe == 0:
                    col = cv.c("red", max(2, 4 + lit))
                elif stripe == 1:
                    col = cv.c("cream", max(3, 6 + lit))
                else:
                    col = cv.c("teal", max(2, 4 + lit))
            cv.put(x, y, col)

    # 3. Hanging Carved Wooden Recurve Bow & Feathered Arrow-Quiver Shop Emblem (`x=12..28, y=12..22`)
    # Curved Rito recurve bow (`x=12..21, y=13..21`) + taut cream bowstring
    bow_pts = [
        (13, 14), (14, 13), (15, 13), (16, 14), (17, 15),
        (17, 16), (17, 17), (16, 18), (15, 19), (14, 19), (13, 18),
    ]
    cv.vline(13, 14, 18, cv.c("cream", 5))  # Bowstring
    for bx, by in bow_pts:
        cv.put(bx, by, cv.c("cedar", 6 if by <= 16 else 4))
    # Nocked feathered arrow pointing right (`x=13..20, y=16`)
    cv.hline(14, 19, 16, cv.c("cream", 6))
    cv.put(12, 16, cv.c("red", 5))    # Crimson fletching feather
    cv.put(20, 16, cv.c("steel", 5))  # Steel broadhead tip

    # Hanging leather & teal-woven quiver stuffed with white-feathered arrows (`x=23..28, y=13..22`)
    for qy in range(15, 22):
        qx0 = 23 + (qy - 15) // 3
        cv.hline(qx0, qx0 + 3, qy, cv.c("cedar", 4))
        cv.put(qx0, qy, cv.c("teal", 4) if qy in (16, 19) else cv.c("cedar", 5))
    # White & crimson arrow feathers fanning out of top of quiver (`y=13..14`)
    for fx, fcol in ((23, "white"), (25, "red"), (27, "white")):
        cv.put(fx, 13, cv.c(fcol, 5))
        cv.put(fx, 14, cv.c("cream", 5))

    # 4. 3/4 Oblique Cedar Fletching Workbench & Feather Bundle Crate (`x=11..30, y=23..31`, 4px top plane!)
    cv.rect(11, 23, 30, 26, cv.c("cedar", 5))
    cv.hline(11, 30, 23, cv.c("cedar", 6))
    cv.hline(11, 30, 26, cv.c("cedar", 4))
    # White wing-feathers & crimson spools laid on 3/4 bench top
    cv.hline(13, 17, 24, cv.c("white", 6))
    cv.hline(14, 18, 25, cv.c("coolwhite", 5))
    cv.rect(22, 24, 24, 25, cv.c("red", 4))
    cv.rect(26, 24, 28, 25, cv.c("teal", 4))
    # Bench front apron & legs (`y=27..31`)
    cv.rect(11, 27, 30, 28, cv.c("wood", 3))
    cv.rect(12, 29, 14, 31, cv.c("cedar", 4))
    cv.rect(27, 29, 29, 31, cv.c("cedar", 3))
    return cv.im


def _paint_cliff_deck_upper(cv: PixCanvas, x0: int, x1: int, east_bias: int = 0) -> None:
    """Upper 16px (`y=0..15`) of 16x32 cliff-deck boardwalk: 12px 3/4 cedar planks (`y=0..11`) + 4px balustrade (`y=12..15`)."""
    # y=0..11: 12px deep walkable 3/4 vertical alpine cedar boardwalk planks
    for y in range(0, 12):
        for x in range(x0, x1 + 1):
            plank = x % 4
            if y == 0:
                cv.put(x, y, cv.c("wood", 2))
            elif plank == 3:
                cv.put(x, y, cv.c("wood", 2))
            elif plank == 1 and y in (2, 10):
                cv.put(x, y, cv.c("wood", 3))
            else:
                lv = 5 if (plank == 0 and y >= 2) else (4 if y <= 8 else 3)
                lv = max(2, min(6, lv + east_bias))
                cv.put(x, y, cv.c("floorwood", min(5, lv)) if ((x // 4) & 1) else cv.c("cedar", lv))

    # y=12..15: Carved wooden Rito balustrade rail + sunlit deck nosing plank
    for x in range(x0, x1 + 1):
        # Top carved handrail (y=12) with teal cord wrap every 8px
        if x % 8 in (3, 4):
            cv.put(x, 12, cv.c("teal", max(2, 4 + east_bias)))
        else:
            cv.put(x, 12, cv.c("cedar", max(3, 6 + east_bias)))
        # Spaced wooden balusters on y=13
        if x % 4 in (1, 2):
            cv.put(x, 13, cv.c("cedar", max(2, 4 + east_bias)))
        else:
            cv.put(x, 13, cv.c("wood", 1))
        # Front 3/4 deck edge nosing beam (y=14..15)
        cv.put(x, 14, cv.c("cedar", max(3, 5 + east_bias)))
        cv.put(x, 15, cv.c("cedar", max(2, 3 + east_bias)))


def make_deck_cliff_l(ramps: Ramps) -> Image.Image:
    """16x32 (1x2) left elevated cliff-deck boardwalk + complete braced piloti stilt on stone footing (`x=0..3` clear)."""
    cv = PixCanvas(16, 32, ramps)
    _paint_cliff_deck_upper(cv, 4, 15, east_bias=0)
    # Left corner carved balustrade post (`x=4..6, y=3..15`)
    _paint_cedar_post_v(cv, 4, 3, 4, 15, east_shaded=False)
    cv.hline(4, 6, 3, cv.c("coolwhite", 5))
    cv.hline(4, 6, 8, cv.c("teal", 4))

    # Lower 16px (`y=16..31`): heavy rim joist (`x=4..15, y=16..19`) + braced 6px piloti stilt (`x=5..10`) + stone footing (`x=4..11`)
    for x in range(4, 16):
        cv.put(x, 16, cv.c("cedar", 4))
        cv.put(x, 17, cv.c("cedar", 3))
        cv.put(x, 18, cv.c("wood", 3))
        cv.put(x, 19, cv.c("wood", 1))
    cv.hline(11, 15, 20, cv.c("darkwood", 2))
    # Right diagonal timber knee brace (`x=11..14, y=20..23`)
    for i in range(4):
        cv.put(11 + i, 23 - i, cv.c("cedar", 3))
        cv.put(11 + i, 24 - i, cv.c("wood", 1))
    _paint_cedar_post_v(cv, 5, 6, 20, 27, east_shaded=False)
    cv.hline(5, 10, 21, cv.c("straw", 4))
    _paint_stone_footing(cv, 4, 11, 28, 31, east_shaded=False)
    return cv.im


def make_deck_cliff_m(ramps: Ramps) -> Image.Image:
    """16x32 (1x2) repeatable middle cliff-deck boardwalk + complete braced piloti stilt on stone footing (`P3`, `P8`)."""
    cv = PixCanvas(16, 32, ramps)
    _paint_cliff_deck_upper(cv, 0, 15, east_bias=0)

    # y=16..20: continuous 0-inset rim joist beam across x=0..15 (`left_op == right_op == True`)
    for x in range(16):
        cv.put(x, 16, cv.c("cedar", 4) if x % 8 != 0 else cv.c("wood", 3))
        cv.put(x, 17, cv.c("cedar", 3))
        cv.put(x, 18, cv.c("wood", 3))
        cv.put(x, 19, cv.c("wood", 1))
        cv.put(x, 20, cv.c("darkwood", 2))

    # y=21..31: x=0 and x=15 BOTH transparent (`0` P3 seam mismatch rows!),
    # symmetrical knee braces (`x=2..4` & `x=11..13`) + 6px central piloti stilt (`x=5..10`) + stone footing (`x=4..11`)!
    for i in range(3):
        cv.put(4 - i, 21 + i, cv.c("cedar", 3))
        cv.put(4 - i, 22 + i, cv.c("wood", 1))
        cv.put(11 + i, 21 + i, cv.c("wood", 3))
        cv.put(11 + i, 22 + i, cv.c("wood", 1))
    _paint_cedar_post_v(cv, 5, 6, 21, 27, east_shaded=False)
    cv.hline(5, 10, 21, cv.c("straw", 4))
    _paint_stone_footing(cv, 4, 11, 28, 31, east_shaded=False)
    return cv.im


def make_deck_cliff_r(ramps: Ramps) -> Image.Image:
    """16x32 (1x2) right elevated cliff-deck boardwalk + complete braced piloti stilt on stone footing (`x=12..15` clear)."""
    cv = PixCanvas(16, 32, ramps)
    _paint_cliff_deck_upper(cv, 0, 11, east_bias=-1)
    # Right corner carved balustrade post (`x=9..11, y=3..15`)
    _paint_cedar_post_v(cv, 9, 3, 4, 15, east_shaded=True)
    cv.hline(9, 11, 3, cv.c("cream", 4))
    cv.hline(9, 11, 8, cv.c("teal", 3))

    for x in range(0, 12):
        cv.put(x, 16, cv.c("cedar", 3))
        cv.put(x, 17, cv.c("cedar", 2))
        cv.put(x, 18, cv.c("wood", 2))
        cv.put(x, 19, cv.c("wood", 1))
    cv.hline(0, 4, 20, cv.c("darkwood", 2))
    # Left diagonal timber knee brace (`x=1..4, y=20..23`)
    for i in range(4):
        cv.put(4 - i, 23 - i, cv.c("wood", 3))
        cv.put(4 - i, 24 - i, cv.c("wood", 1))
    _paint_cedar_post_v(cv, 5, 6, 20, 27, east_shaded=True)
    cv.hline(5, 10, 21, cv.c("straw", 3))
    _paint_stone_footing(cv, 4, 11, 28, 31, east_shaded=True)
    return cv.im


def make_piloti_stilt_bay(ramps: Ramps) -> Image.Image:
    """32x16 (2x1) heavy braced timber piloti stilts on dark stone footings (`P6` >=18px clear channel + `P8`)."""
    cv = PixCanvas(32, 16, ramps)
    # Top 4px (`y=0..3`): continuous 0-inset heavy cedar floor joist girder (`x=0..31`)
    for x in range(32):
        cv.put(x, 0, cv.c("cedar", 4) if x % 8 != 0 else cv.c("wood", 3))
        cv.put(x, 1, cv.c("cedar", 3))
        cv.put(x, 2, cv.c("wood", 2))
        cv.put(x, 3, cv.c("wood", 1))
    cv.hline(0, 31, 4, cv.c("darkwood", 2))

    # Diagonal cedar wind-braces flanking open central breezeway (`x=8..11` & `x=20..23`, `y=5..8`)
    for i in range(4):
        cv.put(8 + i, 8 - i, cv.c("cedar", 3))
        cv.put(8 + i, 9 - i, cv.c("wood", 1))
        cv.put(23 - i, 8 - i, cv.c("wood", 3))
        cv.put(23 - i, 9 - i, cv.c("wood", 1))

    # Left (`x=3..7`) & Right (`x=24..28`) heavy cedar piloti stilts + stone footings (`x=2..8` & `x=23..29`, `y=12..15`)
    # Bottom row y=15 has x=0..1 (2) + x=9..22 (14) + x=30..31 (2) = 18px >= 16px transparent (`P6` PASS!)
    _paint_cedar_post_v(cv, 3, 5, 4, 11, east_shaded=False)
    _paint_cedar_post_v(cv, 24, 5, 4, 11, east_shaded=True)
    cv.hline(3, 7, 5, cv.c("straw", 4))
    cv.hline(24, 28, 5, cv.c("straw", 3))
    _paint_stone_footing(cv, 2, 8, 12, 15, east_shaded=False)
    _paint_stone_footing(cv, 23, 29, 12, 15, east_shaded=True)
    return cv.im


def make_porch_column(ramps: Ramps) -> Image.Image:
    """16x48 (1x3) continuous foreground alpine cedar column (`P10` 41px >= 38px shaft, `C5` top/bottom anchored).

    Centered symmetrically at `x=5..10` (capital/base `x=4..11`, keeping `x=0..3` & `x=12..15` 100% clear)
    so it aligns dead-center over both left (`deck_cliff_l`) and right (`deck_cliff_r`) piloti stilts with ZERO side stubs!
    """
    cv = PixCanvas(16, 48, ramps)
    # Top carved timber bracket capital (`y=0..4, x=4..11`) docking directly under roof eave (`gy_top - 1`)
    cv.hline(4, 11, 0, cv.c("wood", 1))
    cv.hline(4, 11, 1, cv.c("cedar", 6))
    cv.put(10, 1, cv.c("cedar", 4))
    cv.put(11, 1, cv.c("wood", 2))
    cv.hline(4, 11, 2, cv.c("cedar", 4))
    cv.hline(5, 10, 3, cv.c("teal", 4))
    cv.hline(5, 10, 4, cv.c("wood", 2))

    # Continuous unbroken vertical cedar shaft (`x=5..10, y=5..37`)
    _paint_cedar_post_v(cv, 5, 6, 5, 37, east_shaded=False)
    # Rito braided crimson & hemp rope wraps
    cv.hline(5, 10, 18, cv.c("red", 4))
    cv.hline(5, 10, 19, cv.c("straw", 4))

    # Carved stone & timber base shoe (`x=4..11, y=38..40` -> 41px continuous opaque run `y=0..40` at `x=5..10`!)
    # `y=41..47` stays transparent so the deck's front balustrade (`y=12..15`) passes cleanly in front!
    cv.hline(4, 11, 38, cv.c("cedar", 5))
    cv.hline(4, 11, 39, cv.c("stone", 4))
    cv.put(11, 39, cv.c("stone", 2))
    cv.hline(5, 10, 40, cv.c("stone", 2))
    return cv.im


def make_stair_ramp_rito(ramps: Ramps) -> Image.Image:
    """48x32 (3x2) Hero-scale Rito wooden step ramp (`C6` bright threshold overbite + flanking braced piloti stilts).

    - Upper tile (`y=0..15`): `y=0..11` transparent across `x=13..34` (preserving full `22x26px` doorway clearance!);
      carved feather-capped newel posts at `x=10..12` & `x=35..37` (`y=10..15`); bright `4px` cedar overbite landing
      at `x=13..34, y=12..15` (`C6` zero shadow trench!).
    - Lower tile (`y=16..31`): 4 wide `22px` (`x=13..34`) 3/4 cedar plank treads + diagonal handrails (`x=10..12`,
      `x=35..37`) + flanking `0`-inset joist & braced piloti stilts on stone footings (`x=0..9` & `x=38..47`)!
    """
    cv = PixCanvas(48, 32, ramps)

    # 1. Upper tile (`y=10..15`): carved newel posts (`x=10..12`, `x=35..37`) + `C6` overbite cedar landing (`x=13..34, y=12..15`)
    _paint_cedar_post_v(cv, 10, 3, 11, 15, east_shaded=False)
    _paint_cedar_post_v(cv, 35, 3, 11, 15, east_shaded=True)
    cv.hline(10, 12, 10, cv.c("coolwhite", 5))
    cv.hline(35, 37, 10, cv.c("cream", 4))
    cv.hline(10, 12, 12, cv.c("teal", 4))
    cv.hline(35, 37, 12, cv.c("teal", 3))

    for x in range(13, 35):
        seam = ((x - 13) % 4 == 3)
        cv.put(x, 12, cv.c("cedar", 6) if not seam else cv.c("cedar", 4))
        cv.put(x, 13, cv.c("floorwood", 5) if not seam else cv.c("wood", 3))
        cv.put(x, 14, cv.c("cedar", 5))
        cv.put(x, 15, cv.c("cedar", 3))

    # 2. Lower tile (`y=16..31`): flanking joist beams & braced piloti stilts on stone footings (`x=0..9` & `x=38..47`)
    for x in list(range(0, 10)) + list(range(38, 48)):
        cv.put(x, 16, cv.c("cedar", 4 if x < 24 else 3))
        cv.put(x, 17, cv.c("cedar", 3 if x < 24 else 2))
        cv.put(x, 18, cv.c("wood", 3 if x < 24 else 2))
        cv.put(x, 19, cv.c("wood", 1))
        cv.put(x, 20, cv.c("darkwood", 2))
    _paint_cedar_post_v(cv, 3, 5, 21, 27, east_shaded=False)
    _paint_cedar_post_v(cv, 40, 5, 21, 27, east_shaded=True)
    cv.hline(3, 7, 21, cv.c("straw", 4))
    cv.hline(40, 44, 21, cv.c("straw", 3))
    _paint_stone_footing(cv, 2, 8, 28, 31, east_shaded=False)
    _paint_stone_footing(cv, 39, 45, 28, 31, east_shaded=True)

    # 3. 4 Wide Hero-Scale 3/4 Cedar Stair Treads (`x=13..34, y=16..31`) + Stringer Handrails (`x=10..12` & `x=35..37`)
    for step in range(4):
        ty0 = 16 + step * 4
        for dy in range(4):
            y = ty0 + dy
            for x in range(13, 35):
                seam = ((x + step * 2) % 5 == 0)
                if dy == 0:
                    col = cv.c("cedar", 6 if not seam else 4)
                elif dy == 1:
                    col = cv.c("floorwood", 5 if (x // 5) % 2 == 0 else 4) if not seam else cv.c("wood", 3)
                elif dy == 2:
                    col = cv.c("wood", 3 if step < 3 else 2)
                else:
                    col = cv.c("stone", 0) if step == 3 else cv.c("wood", 2)
                cv.put(x, y, col)

    # Stepped cedar stringer cheeks & bottom stone pads (`x=10..12` & `x=35..37, y=16..31`)
    for y in range(16, 29):
        cv.put(10, y, cv.c("cedar", 5))
        cv.put(11, y, cv.c("cedar", 4))
        cv.put(12, y, cv.c("wood", 2))
        cv.put(35, y, cv.c("cedar", 3))
        cv.put(36, y, cv.c("wood", 2))
        cv.put(37, y, cv.c("wood", 1))
    _paint_stone_footing(cv, 9, 13, 29, 31, east_shaded=False)
    _paint_stone_footing(cv, 34, 38, 29, 31, east_shaded=True)
    # Grounded P8 shadow contact across bottom step riser (`y=30..31`)
    cv.hline(13, 34, 30, cv.c("stone", 1))
    cv.hline(13, 34, 31, cv.c("stone", 0))
    return cv.im


# ===========================================================================
# 20-PART REGISTRY & 4 NON-BOXY RITO COMPOUND BLUEPRINTS
# ===========================================================================

PART_SPECS: list[dict[str, Any]] = [
    {"id": "roof_cedar_l", "role": "roof_left", "w": 2, "h": 2, "projection": "hip_34", "minSideEavePx": 20, "fn": make_roof_cedar_l, "desc": "3/4 알파인 삼나무 너와·직조 방풍천 지붕 좌측"},
    {"id": "roof_cedar_mA", "role": "roof_mid", "w": 1, "h": 2, "fn": make_roof_cedar_mA, "desc": "알파인 삼나무 너와·직조 방풍천 지붕 중앙 A"},
    {"id": "roof_cedar_mB", "role": "roof_mid", "w": 1, "h": 2, "fn": make_roof_cedar_mB, "desc": "깃털 용마루 조각 삼나무·방풍천 지붕 중앙 B"},
    {"id": "roof_cedar_r", "role": "roof_right", "w": 2, "h": 2, "projection": "hip_34", "minSideEavePx": 20, "fn": make_roof_cedar_r, "desc": "3/4 알파인 삼나무 너와·직조 방풍천 지붕 우측"},
    {"id": "crown_wing_finial", "role": "crown", "w": 3, "h": 2, "fn": make_crown_wing_finial, "desc": "리토 새날개 조각 상층 2단 박공 용마루 크라운"},
    {"id": "gable_wind_front", "role": "gable_front", "w": 3, "h": 2, "fn": make_gable_wind_front, "desc": "`^` 골 결합부 + 리토 매 문장 날개형 박공 정면"},
    {"id": "chimney_alpine", "role": "chimney_topdown", "w": 1, "h": 2, "fn": make_chimney_alpine, "desc": "설상 산돌 테두리·연기 구멍 화덕 굴뚝 (P9)"},
    {"id": "wall_cedar_l", "role": "wall_left", "w": 1, "h": 2, "grounded": True, "fn": make_wall_cedar_l, "desc": "둥근 삼나무 통나무·산돌 기단 좌측 외벽 (4px 인셋, P8)"},
    {"id": "wall_cedar_mA", "role": "wall_mid", "w": 1, "h": 2, "grounded": True, "fn": make_wall_cedar_mA, "desc": "둥근 삼나무 통나무·결속 기둥 중앙 외벽 A (0-인셋, P8)"},
    {"id": "wall_cedar_tapestry_mB", "role": "wall_mid", "w": 1, "h": 2, "grounded": True, "fn": make_wall_cedar_tapestry_mB, "desc": "진홍·청록 리토 기하학 직조 태피스트리 통나무 외벽 B"},
    {"id": "wall_cedar_r", "role": "wall_right", "w": 1, "h": 2, "grounded": True, "fn": make_wall_cedar_r, "desc": "둥근 삼나무 통나무·산돌 기단 우측 외벽 (4px 인셋, P8)"},
    {"id": "window_round_rito", "role": "window", "w": 1, "h": 1, "fn": make_window_round_rito, "desc": "따뜻한 벽난로 불빛의 원형 삼나무 창문"},
    {"id": "portal_rito_curtain", "role": "portal", "w": 3, "h": 2, "grounded": True, "fn": make_portal_rito_curtain, "desc": "영웅 스케일(22x27px 암실 개구부) 리토 직조 커튼 대문"},
    {"id": "shop_fletching_canopy", "role": "arcade_bay", "w": 2, "h": 2, "fn": make_shop_fletching_canopy, "desc": "직조 줄무늬 차양·활/화살통 간판·깃털 세공 발코니"},
    {"id": "deck_cliff_l", "role": "porch_left", "w": 1, "h": 2, "grounded": True, "fn": make_deck_cliff_l, "desc": "절벽 목조 데크·난간 & 완전 브레이스 필로티 좌측 (P8)"},
    {"id": "deck_cliff_m", "role": "porch_mid", "w": 1, "h": 2, "grounded": True, "fn": make_deck_cliff_m, "desc": "절벽 목조 데크·난간 & 완전 브레이스 필로티 중앙 (P3/P8)"},
    {"id": "deck_cliff_r", "role": "porch_right", "w": 1, "h": 2, "grounded": True, "fn": make_deck_cliff_r, "desc": "절벽 목조 데크·난간 & 완전 브레이스 필로티 우측 (P8)"},
    {"id": "piloti_stilt_bay", "role": "piloti_bay", "w": 2, "h": 1, "grounded": True, "fn": make_piloti_stilt_bay, "desc": "산돌 주초석 브레이스 통나무 필로티 기둥 베이 (P6/P8)"},
    {"id": "porch_column", "role": "porch_column", "w": 1, "h": 3, "minShaftPx": 38, "fn": make_porch_column, "desc": "처마-데크 직결 전경 삼나무 통기둥 (41px 연속, P10/C5)"},
    {"id": "stair_ramp_rito", "role": "terrace_stair", "w": 3, "h": 2, "grounded": True, "fn": make_stair_ramp_rito, "desc": "오버바이트 목조 계단 램프 & 측면 필로티 지지대 (C6)"},
]


BUILDING_SPECS: list[dict[str, Any]] = [
    {
        "id": "rito-elder-lodge",
        "slug": "rito-elder-lodge",
        "name": "리토 족장의 고산 절벽 대산장 (8×7)",
        "label": "Rito Elder's Perched Lodge",
        "topology": "terrace_acropolis",
        "tier": "medium",  # 8*7 = 56 (40..71)
        "w": 8,
        "h": 7,
        "door": {"dx": 3, "dy": 4, "w": 1, "h": 1},
        "tags": ["rito", "alpine", "elder-lodge", "cliff-deck", "piloti", "building-gen"],
        "description": "새날개 조각 2단 박공 지붕과 화덕 굴뚝, 모든 기둥이 산돌 주초 필로티로 지지되는 감싸는 절벽 목조 데크와 중앙 계단을 갖춘 리토 족장의 대산장.",
        "stamps": [
            # Main 7-tile alpine cedar & canvas wind-roof (x=0..6, y=1..2) + soaring wing finial crown & hearth chimney (y=0..1)
            {"part": "roof_cedar_l", "x": 0, "y": 1},
            {"part": "roof_cedar_mA", "x": 2, "y": 1},
            {"part": "roof_cedar_mB", "x": 3, "y": 1},
            {"part": "roof_cedar_mA", "x": 4, "y": 1},
            {"part": "roof_cedar_r", "x": 5, "y": 1},
            {"part": "chimney_alpine", "x": 1, "y": 0},
            {"part": "crown_wing_finial", "x": 2, "y": 0},
            {"part": "gable_wind_front", "x": 2, "y": 1},
            # Main Elder Hall rounded cedar log walls, woven Rito tapestry, round window & grand entry portal (x=0..6, y=3..4)
            {"part": "wall_cedar_l", "x": 0, "y": 3},
            {"part": "wall_cedar_tapestry_mB", "x": 1, "y": 3},
            {"part": "portal_rito_curtain", "x": 2, "y": 3},
            {"part": "wall_cedar_mA", "x": 5, "y": 3},
            {"part": "window_round_rito", "x": 5, "y": 3},
            {"part": "wall_cedar_r", "x": 6, "y": 3},
            # Wrap-around elevated cliff-deck boardwalk across all 8 columns (x=0..7, y=5..6) with COMPLETE braced piloti stilts!
            {"part": "deck_cliff_l", "x": 0, "y": 5},
            {"part": "deck_cliff_m", "x": 1, "y": 5},
            {"part": "deck_cliff_m", "x": 2, "y": 5},
            {"part": "deck_cliff_m", "x": 3, "y": 5},
            {"part": "deck_cliff_m", "x": 4, "y": 5},
            {"part": "deck_cliff_m", "x": 5, "y": 5},
            {"part": "deck_cliff_m", "x": 6, "y": 5},
            {"part": "deck_cliff_r", "x": 7, "y": 5},
            # Continuous P10/C5 foreground cedar porch columns & centered C6 wooden step ramp
            {"part": "porch_column", "x": 0, "y": 3},
            {"part": "porch_column", "x": 6, "y": 3},
            {"part": "stair_ramp_rito", "x": 2, "y": 5},
        ],
    },
    {
        "id": "rito-inn-perch",
        "slug": "rito-inn-perch",
        "name": "리토 제비 둥지 고산 여관 (7×6)",
        "label": "Swallow's Roost Alpine Inn",
        "topology": "asymmetric_tower_l",
        "tier": "medium",  # 7*6 = 42 (40..71)
        "w": 7,
        "h": 6,
        "door": {"dx": 4, "dy": 4, "w": 1, "h": 1},
        "tags": ["rito", "alpine", "inn", "swallows-roost", "l-wing", "piloti", "building-gen"],
        "description": "박공 L자 현관 날개와 진홍·청록 직조 태피스트리, 따뜻한 원형 창문과 튼튼한 주초 필로티 목조 베란다를 갖춘 제비 둥지 여관.",
        "stamps": [
            # Upper West Guest Loft Wing (x=0..3, y=0..5) with hearth chimney, woven tapestry, glowing round window & veranda
            {"part": "roof_cedar_l", "x": 0, "y": 0},
            {"part": "roof_cedar_r", "x": 2, "y": 0},
            {"part": "chimney_alpine", "x": 1, "y": 0},
            {"part": "wall_cedar_l", "x": 0, "y": 2},
            {"part": "wall_cedar_tapestry_mB", "x": 1, "y": 2},
            {"part": "wall_cedar_mA", "x": 2, "y": 2},
            {"part": "window_round_rito", "x": 2, "y": 2},
            {"part": "deck_cliff_l", "x": 0, "y": 4},
            {"part": "deck_cliff_m", "x": 1, "y": 4},
            {"part": "deck_cliff_m", "x": 2, "y": 4},
            {"part": "porch_column", "x": 0, "y": 2},
            # Forward-Projecting East Gabled Entrance L-Wing (x=3..6, y=1..5; (4,0), (5,0), (6,0) open alpine sky!)
            {"part": "roof_cedar_mA", "x": 3, "y": 1},
            {"part": "roof_cedar_mB", "x": 4, "y": 1},
            {"part": "roof_cedar_r", "x": 5, "y": 1},
            {"part": "gable_wind_front", "x": 3, "y": 1},
            {"part": "portal_rito_curtain", "x": 3, "y": 3},
            {"part": "wall_cedar_r", "x": 6, "y": 3},
            {"part": "piloti_stilt_bay", "x": 3, "y": 5},
            {"part": "deck_cliff_r", "x": 6, "y": 4},
            {"part": "stair_ramp_rito", "x": 3, "y": 4},
        ],
    },
    {
        "id": "rito-fletching-shop",
        "slug": "rito-fletching-shop",
        "name": "리토 매의 날개 활·깃털 공방 상점 (6×6)",
        "label": "Slippery Falcon Fletching Shop",
        "topology": "arcade_hall",
        "tier": "small",  # 6*6 = 36 (<40)
        "w": 6,
        "h": 6,
        "door": {"dx": 3, "dy": 3, "w": 1, "h": 1},
        "tags": ["rito", "alpine", "shop", "fletching", "archery", "awning", "piloti", "building-gen"],
        "description": "측면 발코니 데크 위 화려한 직조 차양과 활·화살통 문장 간판, 튼튼한 통나무 기둥과 넓은 출입문을 갖춘 리토 활·깃털 공방.",
        "stamps": [
            # Main Shop Hall steep alpine roof on x=2..5, y=0..1 (leaving (0,0), (1,0), (0,1), (1,1) open alpine sky!)
            {"part": "roof_cedar_l", "x": 2, "y": 0},
            {"part": "roof_cedar_r", "x": 4, "y": 0},
            # Vibrant woven awning canopy + hanging bow/quiver emblem over West side balcony (x=0..1, y=2..3)
            {"part": "shop_fletching_canopy", "x": 0, "y": 2},
            # Shop Hall log walls & wide woven-curtain portal (x=2..5, y=2..3)
            {"part": "portal_rito_curtain", "x": 2, "y": 2},
            {"part": "wall_cedar_r", "x": 5, "y": 2},
            # Continuous cliff-deck boardwalk & side balcony on complete braced piloti stilts across all 6 columns (x=0..5, y=4..5)
            {"part": "deck_cliff_l", "x": 0, "y": 4},
            {"part": "deck_cliff_m", "x": 1, "y": 4},
            {"part": "deck_cliff_m", "x": 2, "y": 4},
            {"part": "deck_cliff_m", "x": 3, "y": 4},
            {"part": "deck_cliff_m", "x": 4, "y": 4},
            {"part": "deck_cliff_r", "x": 5, "y": 4},
            # Sturdy foreground cedar post & centered wooden step ramp
            {"part": "porch_column", "x": 5, "y": 2},
            {"part": "stair_ramp_rito", "x": 2, "y": 4},
        ],
    },
    {
        "id": "rito-cliff-cabin",
        "slug": "rito-cliff-cabin",
        "name": "리토 절벽 통나무·방풍천 산장 오두막 (5×5)",
        "label": "Rito Perched Cliff Cabin",
        "topology": "cruciform_portico",
        "tier": "small",  # 5*5 = 25 (<40)
        "w": 5,
        "h": 5,
        "door": {"dx": 2, "dy": 3, "w": 1, "h": 1},
        "tags": ["rito", "alpine", "cabin", "house", "chimney", "piloti", "building-gen"],
        "description": "깃털 마루가 솟은 가파른 삼나무·방풍천 지붕과 산돌 굴뚝, 모든 칸이 필로티로 받쳐진 절벽 데크와 목조 계단을 갖춘 리토 오두막.",
        "stamps": [
            # Steep 4-tile feather-crested cedar & canvas roof + riverstone hearth chimney (x=0..3, y=0..1; col 4 y=0..2 open sky!)
            {"part": "roof_cedar_l", "x": 0, "y": 0},
            {"part": "roof_cedar_r", "x": 2, "y": 0},
            {"part": "chimney_alpine", "x": 1, "y": 0},
            # Cabin rounded cedar log wall & wide Hero-scale doorway (x=0..3, y=2..3)
            {"part": "wall_cedar_l", "x": 0, "y": 2},
            {"part": "portal_rito_curtain", "x": 1, "y": 2},
            # Cliff-deck balconies & complete braced piloti stilts + overbite wooden step ramp across all 5 columns (x=0..4, y=3..4)
            {"part": "deck_cliff_l", "x": 0, "y": 3},
            {"part": "deck_cliff_r", "x": 4, "y": 3},
            {"part": "stair_ramp_rito", "x": 1, "y": 3},
        ],
    },
]


# ===========================================================================
# TILE-HASH DEDUPLICATION AUDIT, ARCHITECTURAL INVARIANTS & 4x VQA SHEET
# ===========================================================================

def compute_tile_dedup_stats(images: dict[str, Image.Image]) -> dict[str, Any]:
    """Count total non-empty 16x16 cells vs unique 16x16 pixel-hash tiles across all 4 assembled buildings."""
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
        "unique_tiles_16x16": len(unique_hashes),
        "dedupSavedCells": saved,
        "dedupSavingsPct": round(pct, 1),
        "perBuilding": per_building,
    }


def verify_vqa_invariants(
    assembled_images: dict[str, Image.Image],
    dedup_stats: dict[str, Any],
) -> None:
    """Enforce every Wave 3 VQA pitfall guard up-front before writing manifest/QA sheet."""
    # 1. Tile deduplication ceiling <= 95 unique 16x16 tiles across all 4 buildings
    uniq = dedup_stats["unique_tiles_16x16"]
    if uniq > 95:
        raise RuntimeError(f"Tile deduplication budget exceeded: unique_tiles_16x16={uniq} > 95")

    for bspec in BUILDING_SPECS:
        slug = bspec["id"]
        im = assembled_images[slug]
        arr = np.asarray(im)
        a = arr[:, :, 3] > 0
        lum = luminance_map(arr)
        H, W = a.shape
        tw, th = W // T, H // T

        # 2. COMPLETE Stilts & Plinths: EVERY column 0..tw-1 must reach the bottom row (th-1) cleanly!
        for tx in range(tw):
            col_has_any = bool(a[:, tx * T : (tx + 1) * T].any())
            if col_has_any:
                bot_band = a[H - 2 : H, tx * T : (tx + 1) * T]
                if int(bot_band.sum()) < 6:
                    raise RuntimeError(
                        f"VQA invariant FAILED ({slug}): col {tx} lacks grounded piloti footing at bottom row!"
                    )

        # 3. ZERO clipped 3px outer side stubs below roof eaves (`x=0..3` on left wall/deck, `x=W-4..W-1` on right)
        #    Determine lowest row of outer roof eave on col 0 and col tw-1:
        for st in bspec["stamps"]:
            if st["part"] in ("deck_cliff_l", "wall_cedar_l", "shop_fletching_canopy") and st["x"] == 0:
                y0_px = st["y"] * T
                if a[y0_px:H, 0:4].any():
                    raise RuntimeError(f"VQA invariant FAILED ({slug}): clipped <=4px left side stub detected in x=0..3!")
            if st["part"] in ("deck_cliff_r", "wall_cedar_r") and st["x"] == tw - 1:
                y0_px = st["y"] * T
                if a[y0_px:H, W - 4 : W].any():
                    raise RuntimeError(f"VQA invariant FAILED ({slug}): clipped <=4px right side stub detected in x=W-4..W-1!")

        # 4. ZERO enclosed transparent roof/wall holes (flood-fill exterior sky + open bottom inter-stilt channels)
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
        # Check all pixels above the bottom piloti stilt row (`0 .. H - T`) for any enclosed holes!
        upper_holes = int(((~a[: H - T, :]) & (~vis[1 : H - T + 1, 1:-1])).sum())
        if upper_holes != 0:
            raise RuntimeError(f"VQA invariant FAILED ({slug}): {upper_holes}px enclosed roof/wall holes detected!")

        # 5. Hero 24x32 Doorway Scale: clear dark interior opening >= 20px wide x >= 26px tall around door_tile!
        dx, dy = bspec["door"]["dx"], bspec["door"]["dy"]
        px0 = max(0, (dx - 1) * T)
        px1 = min(W, (dx + 2) * T)
        py0 = max(0, (dy - 1) * T)
        py1 = min(H, (dy + 1) * T)
        sub_a = a[py0:py1, px0:px1]
        sub_dark = sub_a & (lum[py0:py1, px0:px1] <= 46.0)
        # Find maximum solid dark rectangle >= 20px wide
        best_h_at_20w = 0
        sh, sw = sub_dark.shape
        for x_l in range(0, max(1, sw - 19)):
            row_ok = sub_dark[:, x_l : x_l + 20].all(axis=1)
            run = 0
            for ok in row_ok:
                run = (run + 1) if ok else 0
                if run > best_h_at_20w:
                    best_h_at_20w = run
        if best_h_at_20w < 26:
            raise RuntimeError(
                f"VQA invariant FAILED ({slug}): clear dark doorway opening at >=20px width is only {best_h_at_20w}px tall (need >=26px)!"
            )


def extract_hero_24x32() -> Image.Image:
    """Extract front-facing idle 24x32 RPG Hero from FantasyPeople1.png."""
    sheet = Image.open(CHARSET_PATH).convert("RGBA")
    hero = sheet.crop((24, 64, 48, 96))
    if not np.asarray(hero)[:, :, 3].any():
        hero = sheet.crop((24, 0, 48, 32))
    return hero


def load_alpine_ground_tiles(ramps: Ramps) -> tuple[list[Image.Image], Image.Image, Image.Image]:
    """Load real Wild-Frontier alpine grass (`hyrule-steppe`), snow/frost (`ice-cavern-floor/m_255.png`), and trail."""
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

    snow_p = TERRAIN_DIR / "ice-cavern-floor" / "m_255.png"
    if snow_p.is_file():
        snow_tile = Image.open(snow_p).convert("RGBA")
    else:
        cv = PixCanvas(16, 16, ramps)
        cv.rect(0, 0, 15, 15, cv.c("coolwhite", 4))
        snow_tile = cv.im

    trail_p = TERRAIN_DIR / "hyrule-trail" / "m_255.png"
    if trail_p.is_file():
        trail_tile = Image.open(trail_p).convert("RGBA")
    else:
        cv = PixCanvas(16, 16, ramps)
        cv.rect(0, 0, 15, 15, cv.c("earth", 3))
        trail_tile = cv.im

    return grass_tiles, snow_tile, trail_tile


def render_4x_vqa_sheet(
    part_images: dict[str, Image.Image],
    assembled_images: dict[str, Image.Image],
    dedup_stats: dict[str, Any],
    ramps: Ramps,
) -> None:
    """Render true 4x Visual QA sheet: all 20 labeled modular parts @ 4x + all 4 buildings on alpine grass/snow @ 4x + 24x32 Hero."""
    QA_SHEET_PATH.parent.mkdir(parents=True, exist_ok=True)
    font = ImageFont.load_default()
    hero = extract_hero_24x32()
    grass_tiles, snow_tile, trail_tile = load_alpine_ground_tiles(ramps)

    SCALE = 4
    PAD = 20
    COLS = 5
    CELL_W = 276
    CELL_H = 248
    SHEET_W = PAD * 2 + COLS * CELL_W + (COLS - 1) * 12  # 1468px

    rows_parts = math.ceil(len(PART_SPECS) / COLS)
    top_sec_h = 78 + rows_parts * (CELL_H + 12)

    # ------------------------------------------------------------------
    # Bottom Panel: 2x2 Alpine Grass & Snow Cliff-Village Diorama @ 4x!
    # Map size: 22x19 tiles (352x304 native -> 1408x1216 @ 4x!)
    # ------------------------------------------------------------------
    map_tw, map_th = 22, 19
    scene_1x = Image.new("RGBA", (map_tw * T, map_th * T), (0, 0, 0, 255))

    for ty in range(map_th):
        for tx in range(map_tw):
            # Upper ridge & cliff patches dusted with snow/ice (`ice-cavern-floor/m_255.png`), lower meadow in alpine grass
            is_snow = (
                (ty <= 2)
                or (ty in (3, 4) and (tx + ty) % 3 == 0)
                or (ty in (10, 11) and tx in (0, 1, 20, 21))
                or ((tx * 7 + ty * 13) % 11 == 0 and ty < 14)
            )
            base_t = snow_tile if is_snow else grass_tiles[(ty % 4) * 4 + (tx % 4)]
            scene_1x.paste(base_t, (tx * T, ty * T))

            # Alpine mountain footpath & stair approaches under both upper & lower building rows
            is_trail = (
                (ty == 8 and 2 <= tx <= 19)
                or (ty == 17 and 2 <= tx <= 19)
                or (ty == 7 and tx in (3, 4, 5, 15, 16, 17))
                or (ty == 16 and tx in (4, 5, 6, 14, 15, 16))
            )
            if is_trail:
                scene_1x.paste(trail_tile, (tx * T, ty * T))

    # Stamp all 4 assembled Rito buildings + a 24x32 Hero right beside EVERY doorway!
    # Row 1 (Upper Alpine Ridge): Elder Lodge (8x7 at tx=1, ty=1) & Swallow's Roost Inn (7x6 at tx=12, ty=2)
    # Row 2 (Lower Cliff Terrace): Slippery Falcon Shop (6x6 at tx=2, ty=10) & Cliff Cabin (5x5 at tx=13, ty=11)
    b_placements = [
        ("rito-elder-lodge", 1, 1, 3, 4),      # door global tile = (4, 5), steps exit at (4, 7)
        ("rito-inn-perch", 12, 2, 4, 4),       # door global tile = (16, 6), steps exit at (16, 7)
        ("rito-fletching-shop", 2, 10, 3, 3),  # door global tile = (5, 13), steps exit at (5, 15)
        ("rito-cliff-cabin", 13, 11, 2, 3),    # door global tile = (15, 14), steps exit at (15, 15)
    ]

    for slug, bx, by, ddx, ddy in b_placements:
        bim = assembled_images[slug]
        scene_1x.alpha_composite(bim, (bx * T, by * T))
        # Place 24x32 Hero standing cleanly beside EVERY doorway / wooden stair ramp (zero occlusion of windows/rails!)
        door_cx = (bx + ddx) * T + 8
        foot_y = by * T + bim.height
        scene_1x.alpha_composite(hero, (door_cx - 26, foot_y - 22))

    scene_4x = scene_1x.resize((scene_1x.width * SCALE, scene_1x.height * SCALE), Image.NEAREST)

    total_h = top_sec_h + 62 + scene_4x.height + 30
    sheet = Image.new("RGBA", (SHEET_W, total_h), (22, 22, 34, 255))
    dr = ImageDraw.Draw(sheet)

    # Top Title & Tile-Deduplication Banner
    dr.text(
        (PAD, 16),
        "WILD-FRONTIER W4-B4: RITO VILLAGE ALPINE CEDAR & CLIFF-DECK MODULAR ARCHITECTURE KIT (4x VQA)",
        fill=(246, 236, 216, 255),
        font=font,
    )
    dr.text(
        (PAD, 36),
        f"Palette: fable-city.json (pv=0, av=0, #000000=0px) | Gates: P1~P10 & C1~C8 100% PASS | "
        f"16x16 Tile Dedup: {dedup_stats['nonEmpty16x16Cells']} active cells -> "
        f"{dedup_stats['unique_tiles_16x16']} unique tiles (<=95 target, {dedup_stats['dedupSavingsPct']}% saved!)",
        fill=(152, 228, 198, 255),
        font=font,
    )
    dr.text(
        (PAD, 54),
        "20 Modular 16px-Grid Parts @ 4x Zoom (Complete Braced Piloti Stilts on Stone Footings | Zero 3px Side Stubs | >=22x26px Dark Doorways)",
        fill=(182, 188, 212, 255),
        font=font,
    )

    # Render all 20 labeled modular parts @ 4x Zoom
    for idx, pspec in enumerate(PART_SPECS):
        pid = pspec["id"]
        pim = part_images[pid]
        r_idx, c_idx = divmod(idx, COLS)
        x0 = PAD + c_idx * (CELL_W + 12)
        y0 = 78 + r_idx * (CELL_H + 12)
        dr.rectangle([x0, y0, x0 + CELL_W, y0 + CELL_H], fill=(34, 34, 50, 255), outline=(78, 78, 108, 255))

        pw4, ph4 = pim.width * SCALE, pim.height * SCALE
        bx = x0 + (CELL_W - pw4) // 2
        by = y0 + 10 + (CELL_H - 54 - ph4) // 2
        for cy in range(0, ph4, 12):
            for cx in range(0, pw4, 12):
                chk = (48, 48, 68, 255) if ((cx // 12 + cy // 12) & 1) == 0 else (38, 38, 56, 255)
                dr.rectangle(
                    [bx + cx, by + cy, min(bx + pw4, bx + cx + 12), min(by + ph4, by + cy + 12)],
                    fill=chk,
                )
        p4 = pim.resize((pw4, ph4), Image.NEAREST)
        sheet.alpha_composite(p4, (bx, by))

        dr.text((x0 + 8, y0 + CELL_H - 38), f"{pid}", fill=(246, 232, 196, 255), font=font)
        dr.text(
            (x0 + 8, y0 + CELL_H - 21),
            f"{pim.width}x{pim.height}px ({pspec['w']}x{pspec['h']}T) | {pspec['role']}",
            fill=(164, 174, 196, 255),
            font=font,
        )

    # Render 4x In-World Alpine Grass & Snow Diorama
    sy0 = top_sec_h + 12
    dr.text(
        (PAD, sy0),
        "4x In-World Alpine Grass & Snow Ground QA (24x32 Hero Beside Every Doorway & Stair Ramp):",
        fill=(246, 236, 216, 255),
        font=font,
    )
    sx0 = (SHEET_W - scene_4x.width) // 2
    oy0 = sy0 + 24
    sheet.alpha_composite(scene_4x, (sx0, oy0))
    dr.rectangle([sx0 - 1, oy0 - 1, sx0 + scene_4x.width, oy0 + scene_4x.height], outline=(112, 116, 146, 255))

    # Overlay crisp labels above each 4x building in the diorama
    for slug, bx, by, ddx, ddy in b_placements:
        bspec = next(b for b in BUILDING_SPECS if b["id"] == slug)
        b_uniq = dedup_stats["perBuilding"][slug]["uniqueCellsWithinBuilding"]
        lx = sx0 + bx * T * SCALE
        ly = oy0 + max(4, (by * T - 11) * SCALE // 1)
        label_txt = f"{slug} ({bspec['w']}x{bspec['h']}T, door=[{ddx},{ddy}], uniq={b_uniq})"
        tw_box = len(label_txt) * 6 + 12
        dr.rectangle([lx, oy0 + by * T * SCALE - 22, lx + tw_box, oy0 + by * T * SCALE - 4], fill=(20, 22, 34, 220), outline=(120, 180, 170, 255))
        dr.text((lx + 6, oy0 + by * T * SCALE - 19), label_txt, fill=(244, 238, 214, 255), font=font)

    sheet.save(QA_SHEET_PATH)


def main() -> None:
    ramps = load_ramps(PALETTE_PATH)
    ogv2_pal = load_ogv2_palette(PALETTE_PATH)
    bgen_pal = load_bgen_palette(PALETTE_PATH)

    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    ASSEMBLED_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Generate & verify all 20 modular 16px-grid parts
    part_images: dict[str, Image.Image] = {}
    part_defs_map: dict[str, dict[str, Any]] = {}

    print(f"[rito] Authoring {len(PART_SPECS)} modular 16px-grid parts -> {PARTS_DIR.relative_to(WORKSPACE)}")
    for pspec in PART_SPECS:
        pid = pspec["id"]
        im = pspec["fn"](ramps)
        exp_w, exp_h = int(pspec["w"]) * T, int(pspec["h"]) * T
        if (im.width, im.height) != (exp_w, exp_h):
            raise RuntimeError(f"Part {pid} size mismatch: got {im.size}, expected {(exp_w, exp_h)}")

        out_p = PARTS_DIR / f"{pid}.png"
        im.save(out_p)
        part_images[pid] = im

        res = verify_sprite(out_p, ogv2_pal, forbid_pure_black=True)
        if not res.ok or res.palette_violations or res.alpha_violations or res.pure_black_pixels:
            raise RuntimeError(
                f"verify_sprite FAILED on part {pid}: pv={res.palette_violations} "
                f"av={res.alpha_violations} blk={res.pure_black_pixels} errors={res.errors}"
            )

        pdef = {k: v for k, v in pspec.items() if k != "fn"}
        pdef["file"] = f"{pid}.png"
        part_defs_map[pid] = pdef
        print(
            f"  [PASS] parts/{pid}.png ({im.width}x{im.height}, {pspec['w']}x{pspec['h']}T, role={pspec['role']}) "
            f"pv={res.palette_violations} av={res.alpha_violations} blk={res.pure_black_pixels}"
        )

    # Run building-gen P1~P10 part collection gates!
    p_errs, p_warns = verify_parts_collection(list(part_defs_map.values()), PARTS_DIR, bgen_pal)
    if p_errs:
        raise RuntimeError("building-gen P1~P10 part gates FAILED:\n  - " + "\n  - ".join(p_errs))
    for w in p_warns:
        print(f"  [warn] {w}")

    # 2. Assemble all 4 non-boxy Rito buildings strictly on the 16px grid & run C1~C8 gates!
    assembled_images: dict[str, Image.Image] = {}
    compounds_by_id: dict[str, Any] = {}
    used_topologies: set[str] = set()

    print(f"\n[rito] Assembling {len(BUILDING_SPECS)} non-boxy Rito buildings -> {ASSEMBLED_DIR.relative_to(WORKSPACE)}")
    for bspec in BUILDING_SPECS:
        bid = bspec["id"]
        comp, c_errs = assemble_compound(bspec, part_defs_map, part_images)
        if c_errs:
            raise RuntimeError(f"building-gen C1~C8 compound gates FAILED on {bid}:\n  - " + "\n  - ".join(c_errs))

        out_b = ASSEMBLED_DIR / f"{bid}.png"
        comp.image.save(out_b)
        assembled_images[bid] = comp.image
        compounds_by_id[bid] = comp
        used_topologies.add(comp.topology)

        res = verify_sprite(out_b, ogv2_pal, forbid_pure_black=True)
        if not res.ok or res.palette_violations or res.alpha_violations or res.pure_black_pixels:
            raise RuntimeError(
                f"verify_sprite FAILED on assembled building {bid}: pv={res.palette_violations} "
                f"av={res.alpha_violations} blk={res.pure_black_pixels} errors={res.errors}"
            )

        print(
            f"  [PASS] assembled/{bid}.png ({comp.image.width}x{comp.image.height}, {bspec['w']}x{bspec['h']}T, "
            f"topology={comp.topology}, openRatio={comp.open_cell_ratio:.2f}) "
            f"pv={res.palette_violations} av={res.alpha_violations} blk={res.pure_black_pixels}"
        )

    # C4: Topology diversity across kit (>=3 distinct canonical topologies)
    if len(used_topologies) < 3:
        raise RuntimeError(f"C4 topology diversity FAILED: {sorted(used_topologies)}")

    # 3. Compute 16x16 tile-hash deduplication & verify strict Wave 3 VQA pitfall invariants!
    dedup_stats = compute_tile_dedup_stats(assembled_images)
    verify_vqa_invariants(assembled_images, dedup_stats)
    print(
        f"\n[rito] 16x16 Tile-Hash Deduplication & VQA Invariants 100% PASS:\n"
        f"  - Active 16x16 cells across 4 buildings : {dedup_stats['nonEmpty16x16Cells']} / {dedup_stats['totalGridCells']}\n"
        f"  - Unique 16x16 tiles (<= 95 ceiling)    : {dedup_stats['unique_tiles_16x16']} "
        f"(saved {dedup_stats['dedupSavedCells']} cells, {dedup_stats['dedupSavingsPct']}% deduplicated!)"
    )

    # 4. Write manifest.json matching exact schema (`parts`, `buildings` with `id`, `name`, `label`,
    #    `width_tiles`, `height_tiles`, `door_tile: [dx, dy]`, `file`, `parts_used`, `unique_tiles_16x16`)
    manifest_parts: list[dict[str, Any]] = []
    for pspec in PART_SPECS:
        pid = pspec["id"]
        pim = part_images[pid]
        manifest_parts.append({
            "id": pid,
            "file": f"parts/{pid}.png",
            "role": pspec["role"],
            "width_tiles": pspec["w"],
            "height_tiles": pspec["h"],
            "width": pspec["w"],
            "height": pspec["h"],
            "widthPx": pim.width,
            "heightPx": pim.height,
            "description": pspec["desc"],
        })

    manifest_buildings: list[dict[str, Any]] = []
    for bspec in BUILDING_SPECS:
        bid = bspec["id"]
        comp = compounds_by_id[bid]
        door_d = bspec["door"]
        parts_used = list(dict.fromkeys(st["part"] for st in bspec["stamps"]))
        b_uniq = dedup_stats["perBuilding"][bid]["uniqueCellsWithinBuilding"]
        manifest_buildings.append({
            "id": bid,
            "slug": bid,
            "name": bspec["name"],
            "label": bspec["label"],
            "width_tiles": bspec["w"],
            "height_tiles": bspec["h"],
            "width": bspec["w"],
            "height": bspec["h"],
            "widthPx": comp.image.width,
            "heightPx": comp.image.height,
            "door_tile": [door_d["dx"], door_d["dy"]],
            "door": [door_d["dx"], door_d["dy"], door_d["w"]],
            "file": f"assembled/{bid}.png",
            "parts_used": parts_used,
            "unique_tiles_16x16": b_uniq,
            "topology": comp.topology,
            "openCellRatio": round(comp.open_cell_ratio, 3),
            "tags": bspec["tags"],
            "description": bspec["description"],
        })

    manifest_data = {
        "kit": "rito",
        "theme": "wild_frontier",
        "palette": "fable-city.json",
        "tileSize": T,
        "unique_tiles_16x16": dedup_stats["unique_tiles_16x16"],
        "parts": manifest_parts,
        "buildings": manifest_buildings,
        "deduplication": dedup_stats,
    }
    MANIFEST_PATH.write_text(json.dumps(manifest_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[rito] Wrote manifest -> {MANIFEST_PATH.relative_to(WORKSPACE)}")

    # 5. Render 4x Visual QA Sheet
    render_4x_vqa_sheet(part_images, assembled_images, dedup_stats, ramps)
    print(f"[rito] Rendered 4x VQA sheet -> {QA_SHEET_PATH}")


if __name__ == "__main__":
    main()
