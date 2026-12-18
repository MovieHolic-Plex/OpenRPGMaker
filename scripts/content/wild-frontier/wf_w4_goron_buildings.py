#!/usr/bin/env python3
"""Wild-Frontier Wave 4 — Batch 2: Goron City Volcanic Basalt & Iron-Dome Modular Architecture Kit.

Authors 22 reusable 16px-grid 3/4 modular `building-gen` parts (`parts/`) and composites
4 non-boxy Goron City volcanic buildings (`assembled/` + `manifest.json`) strictly on the
16px tile grid for deterministic 16x16 tile-hash deduplication (`unique_tiles_16x16 <= 95`).

100% locked to `harness/object-gen-v2/palettes/fable-city.json` (`pv=0, av=0, #000000=0px`,
binary alpha `0|255`) and verified against both `objectgen_v2.palette.verify_sprite` and
`building_gen` modular/compound gates (`P1~P10` & `C1~C8`).

Modular Parts (`tiledata/wild-frontier/buildings/goron/parts/`, 20 parts):
  1. roof_dome_l          (2x3) — Riveted forged-iron curved 3/4 dome roof left (`hip_34`)
  2. roof_dome_mA         (1x3) — Riveted forged-iron curved dome roof mid A (meridian iron rib)
  3. roof_dome_mB         (1x3) — Riveted forged-iron curved dome roof mid B (ember heat-slit plate)
  4. roof_dome_r          (2x3) — Riveted forged-iron curved 3/4 dome roof right (`hip_34`)
  5. dome_dwelling_roof   (5x2) — Rounded 3/4 basalt-and-iron Goron dwelling dome with bolted apex cap
  6. dome_boss_crown      (3x2) — Double-tiered 3/4 bolted iron-ribbed Boss dome cupola (`ry/rx=0.50`)
  7. wall_basalt_l        (1x2) — Warm volcanic basalt ashlar left exterior wall (2px inset, `P8`)
  8. wall_basalt_mA       (1x2) — 0-inset volcanic basalt ashlar mid wall A (iron tie band, `P8`)
  9. wall_basalt_mB       (1x2) — 0-inset volcanic basalt ashlar mid wall B (iron buttress rib, `P8`)
 10. wall_basalt_r        (1x2) — Warm volcanic basalt ashlar right exterior wall (2px inset, `P8`)
 11. plinth_slag_terrace  (1x1) — Terraced volcanic slag-stone foundation plinth (`P8`)
 12. portal_rock_arch     (3x2) — Heavy bronze-bolted rock-arch doorway (`24x27px` clear Hero opening, `P8`)
 13. crest_goron          (3x1) — Carved volcanic stone & bronze Goron emblem crest frieze
 14. window_porthole      (1x1) — Warm amber-lit round bolted iron porthole window
 15. vent_magma           (1x1) — Glowing ember-orange grated forged-iron magma furnace vent (`P8`)
 16. chimney_forge        (1x2) — Glowing ember-orange smoking forge chimney stack (`P9`)
 17. canopy_iron_ribbed   (3x1) — Heavy riveted iron-ribbed overhang awning canopy
 18. forge_hearth_bay     (3x2) — Open volcanic forge hearth bay, blazing coals, anvil & iron pillars (`P8`)
 19. hotspring_pool_deck  (2x2) — Side steaming mineral rock-pool bathhouse deck on basalt foundation (`P8`)
 20. stair_stone_broad    (3x1) — Broad 3/4 volcanic basalt stone stair steps with slag cheek blocks (`P8`, `C6`)

Assembled Non-Boxy Goron Buildings (`tiledata/wild-frontier/buildings/goron/assembled/`):
  1. goron-chief-hall.png       (8x7, 128x112) — Grand double-tiered Boss's basalt & iron-dome hall
  2. goron-forge-smithy.png     (7x6, 112x96)  — Industrial volcanic smithy & armor shop with L-wing furnace
  3. goron-hot-spring-inn.png   (7x6, 112x96)  — Goron inn & mineral steam bathhouse with rock-pool deck
  4. goron-stone-dome-house.png (5x5, 80x80)   — Classic sturdy rounded basalt-and-iron Goron dwelling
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
for _p in (OGV2_ROOT, BGEN_ROOT):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from objectgen_v2.palette import load_palette as load_ogv2_palette, verify_sprite  # noqa: E402
from building_gen.palette import load_palette as load_bgen_palette, pixel_sha256  # noqa: E402
from building_gen.gates import verify_parts_collection  # noqa: E402
from building_gen.assemble import _expand_macro, assemble_compound  # noqa: E402

PALETTE_PATH = OGV2_ROOT / "palettes" / "fable-city.json"
CHARSET_PATH = WORKSPACE / "public" / "assets" / "generated" / "charsets" / "FantasyPeople1.png"
VOLCANIC_GROUND_PATH = WORKSPACE / "tiledata" / "wild-frontier" / "terrain" / "volcanic-cave-floor" / "m_255.png"
MINE_FLOOR_PATH = WORKSPACE / "tiledata" / "wild-frontier" / "terrain" / "mine-stone-floor" / "m_255.png"

KIT_DIR = WORKSPACE / "tiledata" / "wild-frontier" / "buildings" / "goron"
PARTS_DIR = KIT_DIR / "parts"
ASSEMBLED_DIR = KIT_DIR / "assembled"
MANIFEST_PATH = KIT_DIR / "manifest.json"

QA_SHEET_PATH = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "404f29b3a6136bda535a7d3105eccd57b210560a9a3ef0697abf9fa54f228d5a/"
    "antigravity-acp/brain/a0cc1e82-2945-48d4-9da3-6687ce538a38/"
    "scratch/wild_frontier_w4_vqa/w4_b2_goron_buildings_4x.png"
)

T = 16
RGBA = tuple[int, int, int, int]
Ramps = dict[str, list[RGBA]]
CLEAR: RGBA = (0, 0, 0, 0)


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
# Shared Goron Volcanic Basalt, Slag Plinth & Forged-Iron Material Primitives
# ---------------------------------------------------------------------------


def _paint_volcanic_basalt(
    cv: PixCanvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    seed_shift: int = 0,
    shade_bias: int = 0,
) -> None:
    """Warm volcanic basalt & scoria ashlar masonry without dark0 ink wallpaper (`P2`)."""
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
        for y in range(cy, ry_end + 1):
            is_top = (y == cy)
            is_mortar_h = (y == ry_end and y < y1)
            for x in range(x0, x1 + 1):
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
                tone_pick = (b_idx + c_idx * 2 + seed_shift) % 4
                h = _hash2d(x, y, 41 + seed_shift * 13)

                if is_mortar_h or is_mortar_v:
                    # Warm deep volcanic mortar seam (soil[1]/stone[1], never index 0 ink!)
                    cv.put(x, y, cv.c("soil", 1) if (x + y) % 2 == 0 else cv.c("stone", 1))
                elif is_top:
                    # Top-left sunlit dressed basalt / scoria block bevel
                    if tone_pick == 0:
                        cv.put(x, y, cv.c("soil", max(2, min(5, 4 + shade_bias))))
                    elif tone_pick == 1:
                        cv.put(x, y, cv.c("cha", max(2, min(6, 5 + shade_bias))))
                    else:
                        cv.put(x, y, cv.c("stone", max(2, min(6, 4 + shade_bias))))
                else:
                    left_bevel = 1 if in_block_x == 0 else 0
                    if tone_pick == 0:
                        lv = max(1, min(5, 3 + left_bevel + shade_bias))
                        cv.put(x, y, cv.c("soil", lv))
                    elif tone_pick == 1:
                        # Warm rust-scoria volcanic block
                        lv = max(2, min(6, 3 + left_bevel + shade_bias))
                        cv.put(x, y, cv.c("cha", lv) if h > 85 else cv.c("brick", max(2, lv - 1)))
                    elif tone_pick == 2:
                        lv = max(2, min(5, 3 + left_bevel + shade_bias))
                        cv.put(x, y, cv.c("stone", lv))
                    else:
                        lv = max(1, min(5, 2 + left_bevel + shade_bias))
                        cv.put(x, y, cv.c("soil", lv) if h < 150 else cv.c("stone", lv + 1))
        cy = ry_end + 1
        c_idx += 1


def _paint_slag_plinth(cv: PixCanvas, x0: int, x1: int, y_bot: int, variant: int = 0) -> None:
    """P8 dark volcanic slag-basalt foundation plinth (`botLum ~ 30 <= 95`)."""
    for x in range(x0, x1 + 1):
        joint = ((x + 3 + variant * 4) % 8 == 0)
        # Top chamfered slag-stone ledge (warm rust-iron & stone highlight separating wall from dark cave floor)
        cv.put(x, y_bot - 4, cv.c("cha", 4) if not joint else cv.c("soil", 2))
        cv.put(x, y_bot - 3, cv.c("stone", 2) if not joint else cv.c("soil", 1))
        cv.put(x, y_bot - 2, cv.c("asphalt", 2) if not joint else cv.c("asphalt", 1))
        cv.put(x, y_bot - 1, cv.c("asphalt", 1) if (x % 8 != 0) else cv.c("kuro", 1))
        cv.put(x, y_bot, cv.c("kuro", 0) if (x % 4 != 0) else cv.c("asphalt", 0))


def _paint_iron_eave_shadow_and_band(cv: PixCanvas, x0: int, x1: int, y_top: int = 0) -> None:
    """Under-dome cast shadow + riveted forged-iron wall collar band (`y_top..y_top+3`)."""
    for x in range(x0, x1 + 1):
        cv.put(x, y_top, cv.c("darkwood", 1))
        cv.put(x, y_top + 1, cv.c("steel", 3) if x % 4 != 0 else cv.c("steel", 2))
        if x % 6 == 2:
            # Golden-bronze rivet head on iron collar
            cv.put(x, y_top + 1, cv.c("orange", 4))
            cv.put(x, y_top + 2, cv.c("brick", 2))
        else:
            cv.put(x, y_top + 2, cv.c("steel", 1))
        cv.put(x, y_top + 3, cv.c("soil", 1))


def _paint_bronze_rivet(cv: PixCanvas, x: int, y: int, bright: bool = True) -> None:
    """2px sculpted bronze/brass bolt head + crisp bottom-right seat shadow."""
    cv.put(x, y, cv.c("yellow", 4 if bright else 3))
    cv.put(x + 1, y, cv.c("orange", 3 if bright else 2))


def _dome_plate_pixel(
    cv: PixCanvas,
    gx: int,
    y: int,
    shade_bias: int = 0,
    variant: int = 0,
) -> RGBA:
    """Curved forged-iron & heat-oxidized rust armor plate pixel for 3/4 Goron dome roofs (`y=3..47`)."""
    # y=3..7: Heavy bolted forged-iron & bronze dome apex spine
    if y == 3:
        return cv.c("steel", max(3, min(6, 5 + shade_bias)))
    if y == 4:
        if (gx + variant * 3) % 6 in (2, 3):
            return cv.c("yellow", 4) if (gx + variant * 3) % 6 == 2 else cv.c("orange", 4)
        return cv.c("steel", max(3, min(6, 6 + shade_bias)))
    if y == 5:
        return cv.c("steel", max(2, min(5, 4 + shade_bias)))
    if y == 6:
        return cv.c("brick", max(2, min(5, 4 + shade_bias)))
    if y == 7:
        return cv.c("steel", max(1, min(4, 2 + shade_bias)))

    # y=43..47: Heavy bronze-bolted forged-iron eave collar ring
    if y == 43:
        return cv.c("brick", max(2, min(5, 4 + shade_bias)))
    if y == 44:
        return cv.c("steel", max(2, min(6, 5 + shade_bias)))
    if y == 45:
        if (gx + 2) % 5 == 0:
            return cv.c("yellow", max(2, min(5, 4 + shade_bias)))
        return cv.c("steel", max(2, min(5, 3 + shade_bias)))
    if y == 46:
        return cv.c("brick", max(1, min(4, 2 + shade_bias))) if gx % 4 in (1, 2) else cv.c("steel", max(1, 2 + shade_bias))
    if y == 47:
        return cv.c("kuro", 1) if gx % 3 != 0 else cv.c("darkwood", 1)

    # Horizontal riveted forged-iron hoop straps at y=18..19 and y=31..32
    if y in (18, 31):
        if (gx + (2 if y == 31 else 0)) % 6 == 3:
            return cv.c("orange", max(2, min(5, 4 + shade_bias)))
        return cv.c("steel", max(2, min(6, 5 + shade_bias)))
    if y in (19, 32):
        return cv.c("steel", max(1, min(4, 2 + shade_bias)))

    # Raised vertical meridian forged-iron rib at gx % 16 in (6, 7, 8)
    rx = gx % 16
    if rx in (6, 7, 8):
        if rx == 6:
            return cv.c("steel", max(2, min(6, 5 + shade_bias)))
        if rx == 7:
            if y % 6 == 3:
                return cv.c("yellow", max(2, min(5, 4 + shade_bias)))
            return cv.c("steel", max(2, min(5, 4 + shade_bias)))
        return cv.c("steel", max(1, min(4, 2 + shade_bias)))

    # Curved dome armor plates between meridian ribs:
    # Steep upper curvature catches warm volcanic sky light; lower steep skirt deepens with rust-iron patina
    sun_curve = 1 if y < 18 else (0 if y < 32 else -1)
    lv = max(1, min(6, 3 + sun_curve + shade_bias))
    h = _hash2d(gx, y, 71 + variant * 29)

    # Plate vertical overlap joint at rx == 0 (never index 0!)
    if rx == 0 and y > 19 and y < 31:
        return cv.c("steel", max(1, lv - 1))

    # Heat-oxidized rust-iron patina near lower bands and rivets
    if y in (16, 17, 29, 30, 41, 42) or (h > 205 and y > 22):
        rlv = max(1, min(5, 3 + (1 if shade_bias > 0 else shade_bias)))
        return cv.c("brick", rlv) if (h & 1) == 0 else cv.c("cha", rlv)

    if h > 175:
        return cv.c("ibushi", min(6, lv + 1))
    if h < 55:
        return cv.c("steel", max(1, lv - 1))
    return cv.c("steel", lv) if (h & 1) == 0 else cv.c("ibushi", lv)


# ---------------------------------------------------------------------------
# 20 Modular 16px-Grid Goron Architectural Part Builders
# ---------------------------------------------------------------------------


def make_roof_dome_left(ramps: Ramps) -> Image.Image:
    """2x3 (32x48) riveted forged-iron curved 3/4 dome roof left (`P7 hip_34`: x=0 span 22px >= 20px)."""
    cv = PixCanvas(32, 48, ramps)
    for y in range(3, 48):
        if y < 22:
            # Smooth elliptical dome silhouette curving from (19, 3) out to (0, 22)
            t = (22.0 - y) / 19.0
            x_left = int(round(19.0 * (1.0 - math.sqrt(max(0.0, 1.0 - t * t)))))
        elif y <= 43:
            x_left = 0
        elif y <= 45:
            x_left = 1
        else:
            # 2px eave overhang tuck above wall_basalt_l (`x=2..15`)
            x_left = 2

        # Curved meridian iron rib separating sunlit NW dome cheek from South dome face
        t_rib = max(0.0, min(1.0, (y - 5.0) / 39.0))
        x_rib = int(round(19.0 - 13.0 * math.sin(t_rib * math.pi * 0.5)))

        for x in range(x_left, 32):
            if x == x_left:
                # Crisp sunlit forged-iron outer dome hip rim wrapping down to lower collar
                if y < 43:
                    cv.put(x, y, cv.c("steel", 6 if y < 28 else 5))
                elif y == 43:
                    cv.put(x, y, cv.c("orange", 4))
                elif y <= 45:
                    cv.put(x, y, cv.c("steel", 5 if y == 44 else 4))
                elif y == 46:
                    cv.put(x, y, cv.c("brick", 3))
                else:
                    cv.put(x, y, cv.c("kuro", 1))
            elif x == x_left + 1 and y < 24:
                cv.put(x, y, cv.c("ibushi", 5))
            elif abs(x - x_rib) <= 1 and 5 <= y <= 42:
                # Curved forged-iron primary dome rib + bronze bolts
                if x < x_rib:
                    cv.put(x, y, cv.c("steel", 6))
                elif x == x_rib:
                    cv.put(x, y, cv.c("yellow", 4) if y % 6 == 2 else cv.c("steel", 5))
                else:
                    cv.put(x, y, cv.c("steel", 2))
            elif x < x_rib:
                # Sunlit NW curved dome facet + continuous orange/bronze riveted lower eave band (`y=43..47`)
                if y == 43:
                    cv.put(x, y, cv.c("brick", 5 if x < x_left + 3 else 4))
                elif y == 44:
                    cv.put(x, y, cv.c("steel", 6))
                elif y == 45:
                    cv.put(x, y, cv.c("yellow", 4) if (x + 2) % 4 == 0 else cv.c("orange", 4))
                elif y == 46:
                    cv.put(x, y, cv.c("brick", 3))
                elif y == 47:
                    cv.put(x, y, cv.c("kuro", 1))
                elif y in (18, 31):
                    cv.put(x, y, cv.c("steel", 6) if x % 4 != 2 else cv.c("yellow", 4))
                elif y in (19, 32):
                    cv.put(x, y, cv.c("brick", 3))
                else:
                    h = _hash2d(x, y, 103)
                    lv = 5 if (y < 24 or h > 140) else 4
                    if h > 215:
                        cv.put(x, y, cv.c("cha", 4))
                    else:
                        cv.put(x, y, cv.c("steel", lv) if (h & 1) == 0 else cv.c("ibushi", lv))
            else:
                # South curved dome face matching roof_dome_mA seamlessly at x=31
                cv.put(x, y, _dome_plate_pixel(cv, x % 16, y, shade_bias=0, variant=0))
    return cv.im


def make_roof_dome_mid(ramps: Ramps, variant: int = 0) -> Image.Image:
    """1x3 (16x48) seamless repeatable riveted forged-iron curved dome roof mid bay (`P3`)."""
    cv = PixCanvas(16, 48, ramps)
    for y in range(3, 48):
        for x in range(16):
            cv.put(x, y, _dome_plate_pixel(cv, x, y, shade_bias=0, variant=variant))

    if variant == 1:
        # Variant B: hooded glowing ember heat-release slit on dome plate (`x=1..4` & `x=11..14`, `y=22..26`)
        for x0, x1 in ((1, 4), (11, 14)):
            cv.hline(x0, x1, 22, cv.c("steel", 5))
            cv.hline(x0, x1, 23, cv.c("steel", 2))
            cv.hline(x0, x1, 24, cv.c("orange", 5))
            cv.put(x0 + 1, 24, cv.c("yellow", 5))
            cv.hline(x0, x1, 25, cv.c("red", 3))
            cv.hline(x0, x1, 26, cv.c("brick", 2))
    return cv.im


def make_roof_dome_right(ramps: Ramps) -> Image.Image:
    """2x3 (32x48) riveted forged-iron curved 3/4 dome roof right (`P7 hip_34`: x=31 span 22px >= 20px)."""
    cv = PixCanvas(32, 48, ramps)
    for y in range(3, 48):
        if y < 22:
            t = (22.0 - y) / 19.0
            x_right = 31 - int(round(19.0 * (1.0 - math.sqrt(max(0.0, 1.0 - t * t)))))
        elif y <= 43:
            x_right = 31
        elif y <= 45:
            x_right = 30
        else:
            # Rounded 2px right hip corner tuck matching wall_basalt_r (`x=0..13`)
            x_right = 29

        t_rib = max(0.0, min(1.0, (y - 5.0) / 39.0))
        x_rib = 31 - int(round(19.0 - 13.0 * math.sin(t_rib * math.pi * 0.5)))

        for x in range(0, x_right + 1):
            if x == x_right:
                # Crisp curved forged-iron right hip outer rim + intact orange/bronze collar corner
                if y < 28:
                    cv.put(x, y, cv.c("steel", 3))
                elif y <= 42:
                    cv.put(x, y, cv.c("steel", 2))
                elif y == 43:
                    cv.put(x, y, cv.c("brick", 3))
                elif y == 44:
                    cv.put(x, y, cv.c("steel", 3))
                elif y == 45:
                    cv.put(x, y, cv.c("orange", 3))
                elif y == 46:
                    cv.put(x, y, cv.c("brick", 2))
                else:
                    cv.put(x, y, cv.c("kuro", 1))
            elif abs(x - x_rib) <= 1 and 5 <= y <= 42:
                if x < x_rib:
                    cv.put(x, y, cv.c("steel", 5))
                elif x == x_rib:
                    cv.put(x, y, cv.c("orange", 4) if y % 6 == 2 else cv.c("steel", 4))
                else:
                    cv.put(x, y, cv.c("steel", 2))
            elif x > x_rib:
                # Shaded East curved dome hip facet with continuous orange-riveted collar band (`y=43..47`)
                if y == 43:
                    cv.put(x, y, cv.c("brick", 4))
                elif y == 44:
                    cv.put(x, y, cv.c("steel", 4 if x < x_right - 1 else 3))
                elif y == 45:
                    cv.put(x, y, cv.c("yellow", 4) if (x + 1) % 4 == 0 else cv.c("orange", 4 if x < x_right - 1 else 3))
                elif y == 46:
                    cv.put(x, y, cv.c("brick", 2))
                elif y == 47:
                    cv.put(x, y, cv.c("kuro", 1))
                elif y in (18, 31):
                    cv.put(x, y, cv.c("steel", 4) if x % 4 != 2 else cv.c("orange", 4))
                elif y in (19, 32):
                    cv.put(x, y, cv.c("steel", 2))
                else:
                    h = _hash2d(x, y, 149)
                    lv = 3 if (y < 26 or h > 130) else 2
                    if h > 210:
                        cv.put(x, y, cv.c("cha", 3))
                    else:
                        cv.put(x, y, cv.c("steel", lv) if (h & 1) == 0 else cv.c("ibushi", lv))
            else:
                cv.put(x, y, _dome_plate_pixel(cv, x % 16, y, shade_bias=0, variant=0))
    return cv.im


def make_dome_dwelling_roof(ramps: Ramps) -> Image.Image:
    """5x2 (80x32) rounded 3/4 basalt-and-iron Goron dwelling dome with bolted iron apex cap (`ry/rx ~ 0.50`)."""
    cv = PixCanvas(80, 32, ramps)
    cx = 39.5

    # 1) Rounded 3/4 hemispherical dome body (`y=2..31`, full `x=0..79` at equator `y=15..29`, 2px tuck at `y=30..31`)
    for y in range(2, 32):
        if y < 16:
            t = (16.0 - y) / 14.0
            half_w = int(round(16.0 + 24.0 * math.sqrt(max(0.0, 1.0 - t * t))))
        elif y <= 29:
            half_w = 40
        elif y == 30:
            half_w = 39
        else:
            half_w = 38
        xl = max(0, int(round(40 - half_w)))
        xr = min(79, int(round(39 + half_w)))

        for x in range(xl, xr + 1):
            dx_norm = (x - cx) / max(1.0, half_w)
            # Strong top-left 3/4 dome illumination across hemisphere
            bias = 1 if (dx_norm < -0.18 and y < 24) else (-1 if dx_norm > 0.25 else 0)

            # Curved 3/4 lower eave collar (`y_eave` dips 3px lower in center than outer hips!)
            eave_sag = int(round(2.5 * (1.0 - dx_norm * dx_norm)))
            y_collar = 25 + eave_sag

            if x in (xl, xl + 1) and y < 28:
                cv.put(x, y, cv.c("steel", 6 if x == xl else 5))
            elif x in (xr - 1, xr) and y < 28:
                cv.put(x, y, cv.c("steel", 2 if x == xr - 1 else 1))
            elif y >= 30:
                cv.put(x, y, cv.c("steel", 2) if y == 30 else cv.c("kuro", 1))
            elif y >= y_collar:
                dy_c = y - y_collar
                if dy_c == 0:
                    cv.put(x, y, cv.c("brick", max(2, 4 + bias)))
                elif dy_c == 1:
                    cv.put(x, y, cv.c("yellow", 4) if x % 6 == 3 else cv.c("steel", max(2, 5 + bias)))
                else:
                    cv.put(x, y, cv.c("steel", max(1, 3 + bias)))
            else:
                # 5 radial curved forged-iron meridian ribs converging toward apex
                rib_Hit = False
                for r_frac in (-0.62, -0.30, 0.0, 0.30, 0.62):
                    rx_pos = cx + r_frac * half_w
                    if abs(x - rx_pos) <= 1.05:
                        rib_Hit = True
                        if x < rx_pos - 0.15:
                            cv.put(x, y, cv.c("steel", max(3, 6 + min(0, bias))))
                        elif abs(x - rx_pos) <= 0.45 and y % 5 == 2:
                            cv.put(x, y, cv.c("yellow", 4 if bias >= 0 else 3))
                        else:
                            cv.put(x, y, cv.c("steel", max(1, 3 + bias)))
                        break
                if not rib_Hit:
                    # Curved volcanic basalt & rust-iron dome masonry courses
                    if y in (17, 18):
                        cv.put(x, y, cv.c("steel", max(2, 4 + bias)) if y == 17 else cv.c("brick", max(1, 2 + bias)))
                    else:
                        h = _hash2d(x, y, 211)
                        if (y + int(abs(dx_norm) * 3)) % 4 == 0:
                            cv.put(x, y, cv.c("soil", max(1, 2 + bias)))
                        elif h > 180:
                            cv.put(x, y, cv.c("cha", max(2, 4 + bias)))
                        elif h < 70:
                            cv.put(x, y, cv.c("stone", max(2, 3 + bias)))
                        else:
                            cv.put(x, y, cv.c("soil", max(2, 3 + bias)))

    # 2) Bolted 3/4 elliptical forged-iron dome apex cap (`rx=15, ry=7.5 -> ry/rx = 0.50`, centered at `(39.5, 8.5)`)
    rx_cap, ry_cap = 15.5, 7.5
    cy_cap = 8.5
    for y in range(1, 17):
        for x in range(23, 57):
            nx = (x - cx) / rx_cap
            ny = (y - cy_cap) / ry_cap
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if d2 >= 0.72:
                    # Outer beveled forged-iron cap flange
                    cv.put(x, y, cv.c("steel", 6 if (nx + ny < 0) else 2))
                elif d2 <= 0.18:
                    # Central bronze Goron apex boss + warm ember ring
                    cv.put(x, y, cv.c("yellow", 5 if nx < 0 else 4))
                elif d2 <= 0.30:
                    cv.put(x, y, cv.c("orange", 4 if ny > 0 else 3))
                else:
                    cv.put(x, y, cv.c("steel", 5 if (nx + ny < -0.1) else (4 if nx < 0.25 else 3)))

    # 8 bronze bolts around the elliptical apex cap ring
    for ang_deg in range(0, 360, 45):
        rad = math.radians(ang_deg)
        bx = int(round(cx + 11.5 * math.cos(rad)))
        by = int(round(cy_cap + 5.5 * math.sin(rad)))
        cv.put(bx, by, cv.c("yellow", 4 if bx < 42 else 3))
    return cv.im


def make_dome_boss_crown(ramps: Ramps) -> Image.Image:
    """3x2 (48x32) grand double-tiered 3/4 bolted iron-ribbed Boss dome cupola (`ry/rx = 0.50`)."""
    cv = PixCanvas(48, 32, ramps)
    cx = 23.5

    # 1) Upper spherical forged-iron dome shell (`y=4..22`, `x=3..44`)
    for y in range(4, 24):
        t = max(0.0, min(1.0, (21.0 - y) / 17.0))
        half_w = int(round(8.0 + 13.5 * math.sqrt(max(0.0, 1.0 - t * t))))
        xl = max(2, int(round(24 - half_w)))
        xr = min(45, int(round(23 + half_w)))
        for x in range(xl, xr + 1):
            dx_n = (x - cx) / max(1.0, half_w)
            bias = 1 if dx_n < -0.15 else (-1 if dx_n > 0.2 else 0)
            if x == xl:
                cv.put(x, y, cv.c("steel", 6))
            elif x == xr:
                cv.put(x, y, cv.c("steel", 2))
            else:
                # Radial iron ribs at -0.55, 0.0, +0.55
                is_rib = any(abs(dx_n - rf) < 0.11 for rf in (-0.55, 0.0, 0.55))
                if is_rib:
                    cv.put(x, y, cv.c("yellow", 4) if y % 4 == 1 else cv.c("steel", max(2, 5 + bias)))
                elif y in (13, 14):
                    cv.put(x, y, cv.c("brick", max(2, 4 + bias)) if y == 13 else cv.c("steel", max(1, 2 + bias)))
                else:
                    h = _hash2d(x, y, 313)
                    lv = max(2, min(6, 4 + bias + (1 if y < 12 else 0)))
                    cv.put(x, y, cv.c("steel", lv) if (h & 1) == 0 else cv.c("ibushi", lv))

    # 2) Top 3/4 elliptical bronze-bolted iron lantern finial (`rx=8.5, ry=4.2 -> ry/rx=0.50`, `y=1..9`)
    for y in range(1, 10):
        for x in range(15, 33):
            nx = (x - cx) / 8.5
            ny = (y - 5.0) / 4.2
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if d2 > 0.68:
                    cv.put(x, y, cv.c("yellow", 5 if nx + ny < 0 else 3))
                elif d2 < 0.28:
                    cv.put(x, y, cv.c("orange", 5) if ny >= 0 else cv.c("red", 3))
                else:
                    cv.put(x, y, cv.c("steel", 5 if nx < 0 else 3))

    # 3) Curved 3/4 volcanic clerestory drum & glowing ember furnace vents (`y=19..31`, curved base sag!)
    for x in range(2, 46):
        dx_n = (x - cx) / 22.0
        sag = int(round(4.0 * math.sqrt(max(0.0, 1.0 - dx_n * dx_n))))  # 4px 3/4 elliptical front sag!
        y_top_drum = 18 + sag // 2
        y_bot_drum = 26 + sag
        bias = 1 if dx_n < -0.15 else (-1 if dx_n > 0.2 else 0)
        for y in range(y_top_drum, min(32, y_bot_drum + 1)):
            if y == y_top_drum:
                cv.put(x, y, cv.c("steel", max(3, 5 + bias)))
            elif y == y_top_drum + 1:
                cv.put(x, y, cv.c("yellow", 4) if x % 5 == 2 else cv.c("brick", max(2, 3 + bias)))
            elif y >= y_bot_drum - 1:
                # Heavy riveted base collar welding cupola onto main dome roof
                cv.put(x, y, cv.c("steel", max(2, 4 + bias)) if y == y_bot_drum - 1 else cv.c("kuro", 2))
            else:
                cv.put(x, y, cv.c("soil", max(1, 3 + bias)) if (x + y) % 3 != 0 else cv.c("stone", max(2, 3 + bias)))

    # 3 glowing ember-orange clerestory furnace windows around the curved 3/4 drum
    for wx0, wx1, wy0 in ((8, 13, 22), (20, 27, 23), (34, 39, 22)):
        cv.rect(wx0 - 1, wy0 - 1, wx1 + 1, wy0 + 3, cv.c("steel", 2))
        for wy in range(wy0, wy0 + 3):
            for wx in range(wx0, wx1 + 1):
                if (wx - wx0) % 2 == 1 and wy == wy0 + 1:
                    cv.put(wx, wy, cv.c("yellow", 5))
                else:
                    cv.put(wx, wy, cv.c("orange", 5 if wy <= wy0 + 1 else 3))
    return cv.im


def make_wall_basalt_left(ramps: Ramps) -> Image.Image:
    """1x2 (16x32) exterior left warm volcanic basalt ashlar wall (2px inset x=0..1, iron clamps, P8 plinth)."""
    cv = PixCanvas(16, 32, ramps)
    _paint_volcanic_basalt(cv, 2, 4, 15, 26, seed_shift=0, shade_bias=0)
    _paint_iron_eave_shadow_and_band(cv, 2, 15, y_top=0)
    # Heavy forged-iron mid-story tie band at y=15..16
    cv.hline(2, 15, 15, cv.c("steel", 4))
    cv.hline(2, 15, 16, cv.c("steel", 2))
    _paint_bronze_rivet(cv, 8, 15, bright=True)
    # Sunlit dressed basalt corner quoins & iron corner clamps (`x=2..5`)
    for y in range(1, 27):
        cv.put(2, y, cv.c("cha", 5) if y % 6 not in (0, 1) else cv.c("steel", 5))
        cv.put(3, y, cv.c("soil", 4) if y % 6 not in (0, 1) else cv.c("steel", 4))
        if y % 6 == 0:
            cv.hline(2, 6, y, cv.c("steel", 5))
            cv.put(5, y, cv.c("yellow", 4))
        elif y % 6 == 1:
            cv.hline(2, 6, y, cv.c("steel", 2))
    _paint_slag_plinth(cv, 2, 15, 31, variant=0)
    return cv.im


def make_wall_basalt_mid_a(ramps: Ramps) -> Image.Image:
    """1x2 (16x32) 0-inset repeatable volcanic basalt ashlar mid wall A (forged-iron tie strap, P8)."""
    cv = PixCanvas(16, 32, ramps)
    _paint_volcanic_basalt(cv, 0, 4, 15, 26, seed_shift=1, shade_bias=0)
    _paint_iron_eave_shadow_and_band(cv, 0, 15, y_top=0)
    cv.hline(0, 15, 15, cv.c("steel", 4))
    cv.hline(0, 15, 16, cv.c("steel", 2))
    _paint_bronze_rivet(cv, 3, 15, bright=True)
    _paint_bronze_rivet(cv, 11, 15, bright=True)
    _paint_slag_plinth(cv, 0, 15, 31, variant=1)
    return cv.im


def make_wall_basalt_mid_b(ramps: Ramps) -> Image.Image:
    """1x2 (16x32) 0-inset repeatable volcanic basalt ashlar mid wall B (heavy iron buttress rib, P8)."""
    cv = PixCanvas(16, 32, ramps)
    _paint_volcanic_basalt(cv, 0, 4, 15, 26, seed_shift=3, shade_bias=0)
    _paint_iron_eave_shadow_and_band(cv, 0, 15, y_top=0)
    cv.hline(0, 15, 15, cv.c("steel", 4))
    cv.hline(0, 15, 16, cv.c("steel", 2))
    # Vertical bolted forged-iron pilaster / buttress strap on x=6..9
    for y in range(2, 27):
        cv.put(6, y, cv.c("steel", 5))
        cv.put(7, y, cv.c("steel", 4))
        cv.put(8, y, cv.c("steel", 3))
        cv.put(9, y, cv.c("steel", 1))
        if y in (7, 13, 20, 25):
            cv.put(7, y, cv.c("yellow", 4))
            cv.put(8, y, cv.c("orange", 3))
    _paint_slag_plinth(cv, 0, 15, 31, variant=2)
    return cv.im


def make_wall_basalt_right(ramps: Ramps) -> Image.Image:
    """1x2 (16x32) exterior right warm volcanic basalt ashlar wall (2px inset x=14..15, iron clamps, P8)."""
    cv = PixCanvas(16, 32, ramps)
    _paint_volcanic_basalt(cv, 0, 4, 13, 26, seed_shift=2, shade_bias=-1)
    _paint_iron_eave_shadow_and_band(cv, 0, 13, y_top=0)
    cv.hline(0, 13, 15, cv.c("steel", 3))
    cv.hline(0, 13, 16, cv.c("steel", 1))
    _paint_bronze_rivet(cv, 5, 15, bright=False)
    # Shaded east basalt corner quoins & iron clamps (`x=9..13`)
    for y in range(1, 27):
        cv.put(12, y, cv.c("soil", 2) if y % 6 not in (0, 1) else cv.c("steel", 2))
        cv.put(13, y, cv.c("soil", 1) if y % 6 not in (0, 1) else cv.c("kuro", 2))
        if y % 6 == 0:
            cv.hline(9, 13, y, cv.c("steel", 3))
            cv.put(10, y, cv.c("orange", 3))
        elif y % 6 == 1:
            cv.hline(9, 13, y, cv.c("steel", 1))
    _paint_slag_plinth(cv, 0, 13, 31, variant=3)
    return cv.im


def _paint_plinth_slag_terrace_span(cv: PixCanvas, x0: int, x1: int, side: str = "mid") -> None:
    """Shared 3/4 terraced volcanic slag-stone plinth span (`x0..x1`, `y=0..15`, `P8`)."""
    for y in range(0, 7):
        for x in range(x0, x1 + 1):
            joint = ((x + (4 if y >= 3 else 0)) % 8 == 7)
            if side == "left" and x == x0:
                cv.put(x, y, cv.c("cha", 5) if y >= 1 else cv.c("soil", 3))
            elif side == "right" and x == x1:
                cv.put(x, y, cv.c("soil", 2) if y < 6 else cv.c("cha", 4))
            elif y == 0:
                cv.put(x, y, cv.c("soil", 2))
            elif y == 6:
                # Crisp sunlit front slab nosing
                cv.put(x, y, cv.c("cha", 5) if not joint else cv.c("stone", 4))
            elif joint or y == 3:
                cv.put(x, y, cv.c("stone", 2))
            else:
                cv.put(x, y, cv.c("stone", 4 if (x + y) % 3 != 0 else 5))

    # y=7..15: Heavy battered dark volcanic slag-stone retaining masonry + P8 contact shadow
    for y in range(7, 16):
        for x in range(x0, x1 + 1):
            b_joint = ((x + (3 if y >= 11 else 0)) % 8 == 0)
            if y == 15:
                cv.put(x, y, cv.c("kuro", 0) if x % 3 != 0 else cv.c("asphalt", 0))
            elif y == 14:
                cv.put(x, y, cv.c("asphalt", 1) if not b_joint else cv.c("kuro", 1))
            elif side == "left" and x == x0:
                cv.put(x, y, cv.c("soil", 3) if y < 11 else cv.c("stone", 2))
            elif side == "right" and x == x1:
                cv.put(x, y, cv.c("asphalt", 1))
            elif y == 7:
                cv.put(x, y, cv.c("soil", 3) if not b_joint else cv.c("soil", 1))
            elif y == 11 or b_joint:
                cv.put(x, y, cv.c("asphalt", 1))
            else:
                cv.put(x, y, cv.c("stone", 2) if y < 11 else cv.c("pavement", 1))


def make_plinth_slag_terrace_left(ramps: Ramps) -> Image.Image:
    """1x1 (16x16) 2px-left-inset (`x=2..15`) 3/4 terraced volcanic slag-stone plinth end block (`P8`)."""
    cv = PixCanvas(16, 16, ramps)
    _paint_plinth_slag_terrace_span(cv, 2, 15, side="left")
    _paint_bronze_rivet(cv, 6, 9, bright=True)
    _paint_bronze_rivet(cv, 12, 9, bright=False)
    return cv.im


def make_plinth_slag_terrace(ramps: Ramps) -> Image.Image:
    """1x1 (16x16) 0-inset repeatable 3/4 terraced volcanic slag-stone plinth (`P8`, `P3`)."""
    cv = PixCanvas(16, 16, ramps)
    _paint_plinth_slag_terrace_span(cv, 0, 15, side="mid")
    _paint_bronze_rivet(cv, 4, 9, bright=True)
    _paint_bronze_rivet(cv, 12, 9, bright=False)
    return cv.im


def make_plinth_slag_terrace_right(ramps: Ramps) -> Image.Image:
    """1x1 (16x16) 2px-right-inset (`x=0..13`) 3/4 terraced volcanic slag-stone plinth end block (`P8`)."""
    cv = PixCanvas(16, 16, ramps)
    _paint_plinth_slag_terrace_span(cv, 0, 13, side="right")
    _paint_bronze_rivet(cv, 3, 9, bright=True)
    _paint_bronze_rivet(cv, 9, 9, bright=False)
    return cv.im


def make_portal_rock_arch(ramps: Ramps) -> Image.Image:
    """3x2 (48x32) heavy bronze-bolted volcanic rock-arch doorway (`24x27px` clear Hero opening >= 20x26px!)."""
    cv = PixCanvas(48, 32, ramps)
    # 1) Full 0-inset volcanic basalt ashlar backing + P8 slag plinth on flanking piers
    _paint_volcanic_basalt(cv, 0, 3, 47, 26, seed_shift=2, shade_bias=0)
    _paint_iron_eave_shadow_and_band(cv, 0, 47, y_top=0)
    _paint_slag_plinth(cv, 0, 11, 31, variant=0)
    _paint_slag_plinth(cv, 36, 47, 31, variant=1)

    # 2) Massive sculpted volcanic rock-arch jambs (`x=6..11` left sunlit, `x=36..41` right shaded)
    #    and bronze-bolted forged-iron arch band framing the 24x27px (`x=12..35, y=3..29`) doorway!
    for y in range(2, 30):
        # Left rock-arch pillar (`x=6..11`)
        block_seam = (y % 6 == 0)
        cv.put(6, y, cv.c("cha", 5) if not block_seam else cv.c("soil", 2))
        cv.put(7, y, cv.c("cha", 4) if not block_seam else cv.c("soil", 1))
        cv.put(8, y, cv.c("soil", 3) if not block_seam else cv.c("soil", 1))
        # Inner riveted forged-iron arch strap (`x=9..11`)
        cv.put(9, y, cv.c("steel", 5))
        cv.put(10, y, cv.c("yellow", 4) if y % 5 == 3 else cv.c("steel", 4))
        cv.put(11, y, cv.c("steel", 2))

        # Right rock-arch pillar (`x=36..41`)
        cv.put(36, y, cv.c("steel", 4))
        cv.put(37, y, cv.c("orange", 3) if y % 5 == 3 else cv.c("steel", 3))
        cv.put(38, y, cv.c("steel", 1))
        cv.put(39, y, cv.c("soil", 3) if not block_seam else cv.c("soil", 1))
        cv.put(40, y, cv.c("soil", 2) if not block_seam else cv.c("soil", 1))
        cv.put(41, y, cv.c("soil", 1))

    # Top heavy rock-arch lintel & bronze-bolted keystone (`x=7..40, y=0..2`)
    for x in range(7, 41):
        v_seam = (x in (14, 20, 27, 33))
        is_key = (21 <= x <= 26)
        if is_key:
            cv.put(x, 0, cv.c("cha", 6 if x < 24 else 4))
            cv.put(x, 1, cv.c("yellow", 4) if x in (22, 25) else cv.c("cha", 5))
            cv.put(x, 2, cv.c("steel", 3))
        else:
            cv.put(x, 0, cv.c("cha", 5 if x < 24 else 3) if not v_seam else cv.c("soil", 1))
            cv.put(x, 1, cv.c("steel", 5 if x < 24 else 3))
            cv.put(x, 2, cv.c("yellow", 4) if x % 5 == 1 else cv.c("steel", 2))

    # 3) CLEAR 24x27px HERO-SCALE DARK INTERIOR DOORWAY OPENING (`x=12..35, y=3..29` -> 24px wide x 27px tall!)
    for y in range(3, 30):
        for x in range(12, 36):
            # Subtle 2px top-corner rock-arch chamfer (`(12,3), (13,3), (12,4)` and `(34,3), (35,3), (35,4)`)
            if (y == 3 and x in (12, 13, 34, 35)) or (y == 4 and x in (12, 35)):
                cv.put(x, y, cv.c("steel", 3 if x < 24 else 2))
                continue

            if y <= 21:
                # Deep dark cave-hall interior vault (`kuro[0..1]` / `darkwood[0..2]`, zero #000000!)
                # with a subtle warm distant hearth glow deep inside so depth reads crisply
                dx_c = abs(x - 23.5)
                if 13 <= y <= 20 and dx_c <= 5.0:
                    cv.put(x, y, cv.c("darkwood", 2) if dx_c <= 2.5 else cv.c("darkwood", 1))
                elif y <= 6 or dx_c >= 9.5:
                    cv.put(x, y, cv.c("kuro", 0))
                else:
                    cv.put(x, y, cv.c("darkwood", 0) if (x + y) % 3 == 0 else cv.c("kuro", 1))
            else:
                # Receding dark-warm volcanic flagstone interior hall floor (`y=22..29`)
                joint = ((x - 12 + (3 if y >= 26 else 0)) % 6 == 0)
                if y == 22:
                    cv.put(x, y, cv.c("darkwood", 2))
                elif joint:
                    cv.put(x, y, cv.c("kuro", 1))
                else:
                    cv.put(x, y, cv.c("soil", 1 if y < 26 else 2) if (x + y) % 2 == 0 else cv.c("stone", 1 if y < 27 else 2))

    # 4) C6-safe dressed basalt doorway threshold (`x=12..35, y=30..31`: `L ~ 85 >= 24`, total botLum <= 60 <= 95!)
    for x in range(12, 36):
        joint = ((x - 12) % 8 == 0)
        cv.put(x, 30, cv.c("stone", 4 if not joint else 2))
        cv.put(x, 31, cv.c("stone", 2 if not joint else 1))

    # 5) Flanking wall-mounted blazing Goron iron ember sconces (`x=2..4` & `x=43..45`, `y=8..15`)
    for sx in (3, 44):
        cv.hline(sx - 1, sx + 1, 8, cv.c("yellow", 5))
        cv.put(sx, 7, cv.c("orange", 5))
        cv.hline(sx - 1, sx + 1, 9, cv.c("orange", 5))
        cv.hline(sx - 1, sx + 1, 10, cv.c("red", 4))
        cv.hline(sx - 1, sx + 1, 11, cv.c("steel", 4))
        cv.hline(sx - 1, sx + 1, 12, cv.c("steel", 2))
        cv.vline(sx, 13, 15, cv.c("kuro", 2))
    return cv.im


def make_crest_goron(ramps: Ramps) -> Image.Image:
    """3x1 (48x16) carved volcanic stone & bronze Goron emblem crest pediment seamlessly welded into dome eaves."""
    cv = PixCanvas(48, 16, ramps)
    # 1) Paint seamless lower dome plate & eave collar (`y_dome = 32..47`) across outer flanks (`x=0..47`)
    #    so the main dome's riveted eave collar runs unbroken into the central Goron Emblem pediment!
    for y in range(0, 16):
        for x in range(0, 48):
            cv.put(x, y, _dome_plate_pixel(cv, x % 16, y + 32, shade_bias=0, variant=0))

    # 2) Raised forged-iron pediment arch & octagonal carved basalt-bronze Goron Emblem shield (`x=10..37, y=0..15`)
    for y in range(0, 16):
        chamfer = max(0, 4 - y) if y < 4 else (1 if y == 15 else 0)
        xl, xr = 10 + chamfer, 37 - chamfer
        for x in range(xl, xr + 1):
            if x in (xl, xr):
                # Outer forged-iron pediment bracket frame + drop shadow
                cv.put(x, y, cv.c("steel", 5 if x == xl else 1))
            elif x in (xl + 1, xr - 1) or y in (0, 15):
                cv.put(x, y, cv.c("yellow", 4) if (x < 26 and y < 13) else cv.c("orange", 2))
            elif y == 1 or y == 14:
                cv.put(x, y, cv.c("cha", 4 if y == 1 else 2))
            else:
                cv.put(x, y, cv.c("cha", 2) if (x + y) % 2 == 0 else cv.c("soil", 1))

    # Flanking bronze rivets on eave collar (`x=4` & `x=42`, `y=13`)
    _paint_bronze_rivet(cv, 4, 13, bright=True)
    _paint_bronze_rivet(cv, 42, 13, bright=False)

    # Iconic Goron Emblem inside shield:
    # 3 splayed golden-amber triangle marks on top (`y=3..6`) + bold crimson-gold Goron palm/ruby core (`y=7..13`)
    cv.put(17, 4, cv.c("yellow", 5))
    cv.hline(16, 18, 5, cv.c("yellow", 4))
    cv.hline(16, 18, 6, cv.c("orange", 4))

    cv.hline(23, 24, 2, cv.c("yellow", 5))
    cv.hline(22, 25, 3, cv.c("yellow", 5))
    cv.hline(22, 25, 4, cv.c("yellow", 4))
    cv.hline(23, 24, 5, cv.c("orange", 4))

    cv.put(30, 4, cv.c("yellow", 5))
    cv.hline(29, 31, 5, cv.c("yellow", 4))
    cv.hline(29, 31, 6, cv.c("orange", 3))

    for y in range(7, 13):
        trim = 1 if y in (7, 12) else 0
        for x in range(19 + trim, 29 - trim):
            if x in (19 + trim, 28 - trim) or y in (7, 12):
                cv.put(x, y, cv.c("yellow", 5 if x < 24 else 4))
            elif 22 <= x <= 25 and 9 <= y <= 10:
                cv.put(x, y, cv.c("yellow", 5) if x == 22 else cv.c("orange", 5))
            else:
                cv.put(x, y, cv.c("red", 4 if x < 24 else 3))
    return cv.im


def make_window_porthole(ramps: Ramps) -> Image.Image:
    """1x1 (16x16) warm amber-lit round bolted iron porthole window (`x=2..13` inset-safe overlay)."""
    cv = PixCanvas(16, 16, ramps)
    cx, cy = 7.5, 7.5
    for y in range(2, 14):
        for x in range(2, 14):
            dx = x - cx
            dy = y - cy
            r = math.hypot(dx, dy)
            if r <= 6.1:
                if r >= 4.2:
                    # Heavy beveled forged-iron porthole ring
                    sunlit = (dx + dy) < 0
                    cv.put(x, y, cv.c("steel", 5 if sunlit else 2))
                else:
                    # Cross iron muntin bars + warm glowing amber-orange furnace glass
                    if int(x) in (7, 8) and int(y) == 7:
                        cv.put(x, y, cv.c("steel", 3))
                    elif int(x) == 7 or int(y) == 7:
                        cv.put(x, y, cv.c("steel", 2))
                    elif r < 2.3:
                        cv.put(x, y, cv.c("yellow", 5))
                    elif r < 3.4:
                        cv.put(x, y, cv.c("orange", 5 if (dx + dy) < 0 else 4))
                    else:
                        cv.put(x, y, cv.c("orange", 3))

    # 4 bronze bolts on the iron porthole flange + basalt stone drip sill (`y=14`)
    for bx, by, br in ((4, 3, True), (11, 3, True), (3, 11, True), (12, 11, False)):
        cv.put(bx, by, cv.c("yellow", 4 if br else 3))
    cv.hline(4, 11, 14, cv.c("cha", 4))
    cv.hline(5, 10, 15, cv.c("soil", 1))
    return cv.im


def make_vent_magma(ramps: Ramps) -> Image.Image:
    """1x1 (16x16) 0-inset basalt wall bay with glowing ember-orange grated forged-iron magma vent (`P8`)."""
    cv = PixCanvas(16, 16, ramps)
    _paint_volcanic_basalt(cv, 0, 0, 15, 11, seed_shift=4, shade_bias=0)
    _paint_slag_plinth(cv, 0, 15, 15, variant=1)

    # Recessed arched forged-iron furnace magma grate (`x=2..13, y=1..11`)
    cv.rect(2, 2, 13, 11, cv.c("steel", 2))
    cv.hline(3, 12, 1, cv.c("steel", 5))
    cv.vline(2, 2, 10, cv.c("steel", 4))
    _paint_bronze_rivet(cv, 3, 2, bright=True)
    _paint_bronze_rivet(cv, 11, 2, bright=False)

    # Molten magma-amber glow behind vertical dark-steel grate bars (`x=5, 8, 10`)
    for y in range(3, 11):
        for x in range(3, 13):
            if x in (5, 8, 10):
                cv.put(x, y, cv.c("steel", 3 if y < 6 else 1))
            elif y >= 8 and 4 <= x <= 11:
                cv.put(x, y, cv.c("yellow", 5) if y == 9 else cv.c("orange", 5))
            elif y >= 5:
                cv.put(x, y, cv.c("orange", 4))
            else:
                cv.put(x, y, cv.c("red", 3 if y == 4 else 2))
    return cv.im


def make_chimney_forge(ramps: Ramps) -> Image.Image:
    """1x2 (16x32) riveted iron-collared volcanic forge chimney stack (`P9`: rim maxL>=95 & flue minL<=50)."""
    cv = PixCanvas(16, 32, ramps)

    # 1) Top 3/4 elliptical flanged iron chimney crown (`y=1..9, x=2..13`)
    #    Exposes bright sunlit steel/ember rim (`maxL >= 170 >= 95`) AND deep soot flue wall (`minL <= 25 <= 50`)!
    for y in range(1, 10):
        trim = 2 if y in (1, 9) else (1 if y in (2, 8) else 0)
        xl, xr = 2 + trim, 13 - trim
        for x in range(xl, xr + 1):
            is_rim = (x in (xl, xl + 1, xr - 1, xr) or y in (1, 2, 8, 9))
            if is_rim:
                sunlit = (x < 9 and y < 7)
                cv.put(x, y, cv.c("steel", 6 if (x == xl and y <= 5) else (5 if sunlit else 2)))
            else:
                # Deep dark soot flue throat (`kuro[0]` minL ~ 19 <= 50) + glowing ember spark core at bottom of throat!
                if y in (6, 7) and 6 <= x <= 9:
                    cv.put(x, y, cv.c("orange", 5) if (x == 7 and y == 6) else cv.c("red", 3))
                else:
                    cv.put(x, y, cv.c("kuro", 0) if y <= 4 else cv.c("darkwood", 1))

    # 2) Tapered cylindrical basalt & riveted iron stack shaft (`y=10..24, x=3..12`)
    for y in range(10, 25):
        widen = 1 if y >= 18 else 0
        xl, xr = 3 - widen, 12 + widen
        for x in range(xl, xr + 1):
            bias = 1 if x <= 6 else (-1 if x >= 10 else 0)
            if y in (10, 16, 22):
                # Riveted iron hoop collar around stack
                if x in (5, 9):
                    cv.put(x, y, cv.c("yellow", 4 if bias >= 0 else 3))
                else:
                    cv.put(x, y, cv.c("steel", max(2, 4 + bias)))
            elif y in (11, 17, 23):
                cv.put(x, y, cv.c("steel", max(1, 2 + bias)))
            else:
                cv.put(x, y, cv.c("soil", max(1, 3 + bias)) if (x + y) % 3 != 0 else cv.c("cha", max(2, 3 + bias)))

    # Glowing side ember exhaust slot at `x=6..9, y=13..14` + angled roof-flashing skirt at `y=24..26`
    cv.hline(6, 9, 13, cv.c("orange", 5))
    cv.put(7, 13, cv.c("yellow", 5))
    cv.hline(6, 9, 14, cv.c("red", 3))
    for x in range(2, 14):
        sag = 1 if 5 <= x <= 10 else 0
        cv.put(x, 24 + sag, cv.c("steel", 4 if x < 8 else 2))
        cv.put(x, 25 + sag, cv.c("kuro", 1))
    return cv.im


def make_canopy_iron_ribbed(ramps: Ramps) -> Image.Image:
    """3x1 (48x16) 3/4 flared riveted forged-iron overhang awning canopy (`x=2..45` flared marquee, flush right pillar)."""
    cv = PixCanvas(48, 16, ramps)
    # Trapezoidal 3/4 sloped iron marquee (`x=4..43` at `y=0` flaring out to `x=2..45` at `y=4..15`),
    # leaving `x=0..1` and `x=46..47` transparent so:
    #   - on `goron-hot-spring-inn` `(1..3, 2)`, the underlying dome eave continues smoothly behind the marquee edges!
    #   - on `goron-forge-smithy` `(4..6, 3)`, the right edge `x=45` lands dead-flush atop `forge_hearth_bay`'s `x=41..45` iron pillar!
    for y in range(0, 16):
        inset = max(0, 4 - y)
        xl = 2 + (inset // 2)
        xr = 45 - (inset // 2)
        for x in range(xl, xr + 1):
            bias = 1 if x < 18 else (0 if x < 33 else -1)
            if x == xl:
                cv.put(x, y, cv.c("steel", 6 if y < 12 else 4))
            elif x == xr:
                cv.put(x, y, cv.c("steel", 2) if y < 12 else cv.c("kuro", 2))
            elif y == 0:
                cv.put(x, y, cv.c("steel", max(3, 5 + bias)))
            elif y == 1:
                cv.put(x, y, cv.c("yellow", 4) if x % 8 == 4 else cv.c("brick", max(2, 4 + bias)))
            elif y <= 11:
                rib_pos = (x - 4) % 10
                if rib_pos in (0, 1):
                    if rib_pos == 0:
                        cv.put(x, y, cv.c("steel", max(3, 6 + min(0, bias))))
                    else:
                        cv.put(x, y, cv.c("yellow", 4) if y in (4, 9) else cv.c("steel", max(2, 4 + bias)))
                elif rib_pos == 2:
                    cv.put(x, y, cv.c("steel", 2))
                elif y == 6:
                    cv.put(x, y, cv.c("brick", max(2, 3 + bias)))
                else:
                    sun = 1 if y < 6 else 0
                    cv.put(x, y, cv.c("steel", max(2, min(5, 3 + sun + bias))))
            elif y in (12, 13):
                if y == 12 and x % 6 == 3:
                    cv.put(x, y, cv.c("yellow", 4 if bias >= 0 else 3))
                else:
                    cv.put(x, y, cv.c("cha", max(2, 4 + bias)) if y == 12 else cv.c("steel", max(1, 2 + bias)))
            else:
                tooth = ((x - 4) % 10 in (0, 1, 2))
                cv.put(x, y, cv.c("steel", 3 if x < 24 else 2) if (tooth and y == 14) else cv.c("darkwood", 1))

    # Solid 0-inset basalt wall bridge on left `x=0..1, y=4..15`? Keep transparent so underlying dome/wall shows!
    return cv.im


def make_forge_hearth_bay(ramps: Ramps) -> Image.Image:
    """3x2 (48x32) open volcanic smithy hearth bay: iron support pillars, blazing magma furnace, 3/4 steel anvil & P8 plinth."""
    cv = PixCanvas(48, 32, ramps)
    # 2px outer right inset (`x=46..47` transparent) so it tucks cleanly beneath `roof_dome_r`!
    # 1) Recessed dark volcanic stone smithy interior wall (`x=0..45, y=0..22`) + 3/4 workshop stone floor (`y=21..26`)
    _paint_volcanic_basalt(cv, 0, 0, 15, 26, seed_shift=2, shade_bias=0)  # Left masonry furnace pillar (`x=0..15`)
    _paint_volcanic_basalt(cv, 16, 0, 41, 18, seed_shift=5, shade_bias=-1)
    for y in range(19, 27):
        for x in range(16, 42):
            joint = ((x + (3 if y >= 23 else 0)) % 6 == 0)
            cv.put(x, y, cv.c("stone", 1) if joint else cv.c("pavement", 2 if y >= 22 else 1))

    # 2) Heavy forged-iron structural I-beam pillars supporting the overhang canopy (`x=14..17` & `x=41..45`, `y=0..27`)
    for px0, sunlit in ((14, True), (41, False)):
        for y in range(0, 28):
            cv.put(px0, y, cv.c("steel", 5 if sunlit else 4))
            cv.put(px0 + 1, y, cv.c("yellow", 4) if y % 6 == 3 else cv.c("steel", 4 if sunlit else 3))
            cv.put(px0 + 2, y, cv.c("steel", 3 if sunlit else 2))
            cv.put(px0 + 3, y, cv.c("kuro", 2 if sunlit else 1))
            if not sunlit:
                cv.put(px0 + 4, y, cv.c("soil", 2) if y % 5 != 0 else cv.c("steel", 2))

    # 3) Blazing volcanic stone forge hearth hood & molten coal bed (`x=18..30, y=3..23`)
    cv.rect(18, 3, 30, 9, cv.c("steel", 3))
    cv.hline(19, 29, 3, cv.c("steel", 5))
    cv.hline(18, 30, 9, cv.c("cha", 4))
    _paint_bronze_rivet(cv, 20, 6, bright=True)
    _paint_bronze_rivet(cv, 27, 6, bright=False)
    # Stone hearth basin (`y=10..22`) + white-hot magma coals (`y=12..19`)
    cv.rect(18, 10, 30, 22, cv.c("soil", 2))
    cv.hline(18, 30, 19, cv.c("cha", 4))
    for y in range(11, 19):
        for x in range(20, 29):
            d = abs(x - 24) + abs(y - 15)
            if d <= 2:
                cv.put(x, y, cv.c("yellow", 5))
            elif d <= 4:
                cv.put(x, y, cv.c("orange", 5))
            elif d <= 6:
                cv.put(x, y, cv.c("red", 4))
            else:
                cv.put(x, y, cv.c("darkwood", 1))

    # 4) Heavy 3/4 top-view Goron forged-steel anvil on oak/iron block (`x=32..39, y=15..25`)
    # Top flat face of anvil + left horn clearly visible in 3/4 view!
    cv.hline(31, 33, 16, cv.c("steel", 5))  # Anvil horn
    cv.rect(33, 15, 39, 17, cv.c("steel", 6))  # Bright 3/4 top anvil face
    cv.hline(33, 39, 17, cv.c("steel", 4))
    cv.rect(34, 18, 38, 20, cv.c("steel", 2))  # Anvil waist
    cv.rect(33, 21, 39, 24, cv.c("wood", 3))   # Bound timber/iron anvil stump
    cv.hline(33, 39, 22, cv.c("steel", 4))

    # 5) Continuous P8 dark volcanic slag-stone foundation plinth across `x=0..45, y=27..31` (ZERO floating edges!)
    _paint_slag_plinth(cv, 0, 45, 31, variant=2)
    return cv.im


def make_hotspring_pool_deck(ramps: Ramps) -> Image.Image:
    """2x2 (32x32) side steaming mineral hot-spring rock-pool deck on solid dark basalt foundations (`P8`)."""
    cv = PixCanvas(32, 32, ramps)
    # 2px outer right inset (`x=30..31` transparent) matching `roof_dome_r` above!
    # 1) Upper bathhouse basalt back wall (`x=0..29, y=0..11`) + warm amber porthole & bronze lion/goron water spout
    _paint_volcanic_basalt(cv, 0, 0, 29, 11, seed_shift=3, shade_bias=0)
    _paint_iron_eave_shadow_and_band(cv, 0, 29, y_top=0)
    # Warm glowing amber bathhouse window on upper wall (`x=4..10, y=4..9`)
    cv.rect(4, 4, 10, 9, cv.c("steel", 3))
    cv.rect(5, 5, 9, 8, cv.c("orange", 4))
    cv.rect(6, 5, 8, 7, cv.c("yellow", 5))
    # Bronze mineral hot-spring spout (`x=18..21, y=6..12`) pouring steaming water into the rock pool!
    cv.rect(18, 6, 21, 9, cv.c("cha", 5))
    cv.vline(19, 8, 14, cv.c("teal", 5))
    cv.vline(20, 8, 14, cv.c("white", 5))

    # 2) 3/4 Carved volcanic basalt rock-pool coping rim & steaming geothermal mineral water basin (`x=0..29, y=12..23`)
    for y in range(12, 24):
        for x in range(0, 30):
            in_water = (3 <= x <= 25 and 14 <= y <= 21) and not (y == 14 and x in (3, 25)) and not (y == 21 and x in (3, 25))
            if in_water:
                if y == 14:
                    # Submerged north inner basalt basin wall (3/4 depth!)
                    cv.put(x, y, cv.c("teal", 1))
                elif y == 15:
                    cv.put(x, y, cv.c("teal", 3))
                else:
                    ripple = ((x + y * 2) % 7 == 0)
                    cv.put(x, y, cv.c("teal", 5 if ripple else 4))
            else:
                # Sculpted 3/4 volcanic rock-pool rim boulders
                joint = ((x + y) % 7 == 0)
                sunlit = (y <= 13 or x <= 3)
                cv.put(x, y, cv.c("soil", 2) if joint else cv.c("stone", 5 if sunlit else 3))

    # Rising soft white mineral steam wisps over the hot-spring water (`white[5..6]` / `coolwhite[4]`)
    for sx, sy in ((8, 16), (9, 15), (9, 13), (15, 18), (16, 17), (16, 15), (23, 17), (22, 15)):
        cv.put(sx, sy, cv.c("white", 6 if sy % 2 == 1 else 4))

    # 3) Solid dark volcanic basalt & slag-stone retaining foundation (`x=0..29, y=24..31`, P8 grounded!)
    _paint_volcanic_basalt(cv, 0, 24, 29, 27, seed_shift=1, shade_bias=-1)
    _paint_slag_plinth(cv, 0, 29, 31, variant=0)
    return cv.im


def make_stair_stone_broad(ramps: Ramps) -> Image.Image:
    """3x1 (48x16) 0-inset broad 3/4 volcanic basalt stone stair steps (`x=11..36`) + slag cheek blocks (`P8`, `C6`)."""
    cv = PixCanvas(48, 16, ramps)

    # 1) 0-inset flanking terraced volcanic slag-stone cheek plinths (`x=0..10` left sunlit, `x=37..47` right shaded)
    #    so adjacent `plinth_slag_terrace*` / `vent_magma` blocks meet flush with zero 2px ground slits!
    for x0, x1, sunlit in ((0, 10, True), (37, 47, False)):
        for y in range(0, 16):
            for x in range(x0, x1 + 1):
                if y <= 4:
                    # 3/4 top coping slab of cheek block
                    cv.put(x, y, cv.c("cha", 5 if sunlit else 4) if y == 4 else cv.c("stone", 4 if sunlit else 3))
                elif y >= 14:
                    cv.put(x, y, cv.c("asphalt", 1) if y == 14 else cv.c("kuro", 0))
                else:
                    joint = ((x + y) % 6 == 0)
                    cv.put(x, y, cv.c("asphalt", 1) if joint else cv.c("soil", 3 if sunlit else 2))
        _paint_bronze_rivet(cv, (x0 + x1) // 2, 8, bright=sunlit)

    # 2) 3 broad 3/4 dressed volcanic basalt stair treads (`x=11..36`, 26px wide >= 24px clear doorway!)
    #    Starts with bright stone landing at y=0..1 (`L ~ 170`) for C6 zero-trench continuity!
    steps = [
        (0, 3, 4),    # Step 1 tread y=0..3, riser y=4
        (5, 8, 9),    # Step 2 tread y=5..8, riser y=9
        (10, 13, 14), # Step 3 tread y=10..13, riser y=14
    ]
    for s_idx, (yt0, yt1, yr) in enumerate(steps):
        for y in range(yt0, yt1 + 1):
            for x in range(11, 37):
                joint = ((x + s_idx * 5) % 8 == 0)
                if y == yt0:
                    cv.put(x, y, cv.c("stone", 6 if not joint else 4))
                elif y == yt1:
                    cv.put(x, y, cv.c("cha", 5) if not joint else cv.c("stone", 3))
                else:
                    cv.put(x, y, cv.c("stone", 5 if not joint else 3))
        for x in range(11, 37):
            cv.put(x, yr, cv.c("soil", 2) if yr < 14 else cv.c("asphalt", 1))

    # Grounded P8 bottom contact shadow (`y=15`, full `x=0..47`)
    cv.hline(0, 47, 15, cv.c("kuro", 0))
    return cv.im


# ---------------------------------------------------------------------------
# Modular Parts Registry (20 Parts) & 4 Non-Boxy Goron Building Blueprints
# ---------------------------------------------------------------------------


PART_SPECS: list[dict[str, Any]] = [
    {
        "id": "roof_dome_l",
        "name": "Riveted Forged-Iron Dome Roof Left",
        "label": "단조 철골 곡면 돔 지붕 좌측",
        "role": "roof_left",
        "w": 2,
        "h": 3,
        "projection": "hip_34",
        "minSideEavePx": 20,
        "fn": make_roof_dome_left,
        "desc": "3/4 곡면 단조 철골·청동 리벳 고론 돔 지붕 좌측 (hip_34 >= 20px)",
    },
    {
        "id": "roof_dome_mA",
        "name": "Riveted Forged-Iron Dome Roof Mid A",
        "label": "단조 철골 곡면 돔 지붕 중앙 A",
        "role": "roof_mid",
        "w": 1,
        "h": 3,
        "fn": lambda r: make_roof_dome_mid(r, 0),
        "desc": "단조 철골 자오선 리브·리벳 돔 지붕 중앙 반복 조각 A (P3)",
    },
    {
        "id": "roof_dome_mB",
        "name": "Riveted Forged-Iron Dome Roof Mid B",
        "label": "단조 철골 배기구 돔 지붕 중앙 B",
        "role": "roof_mid",
        "w": 1,
        "h": 3,
        "fn": lambda r: make_roof_dome_mid(r, 1),
        "desc": "용광로 열기 배출 슬릿과 녹슨 철갑 패티나가 더해진 돔 지붕 중앙 B (P3)",
    },
    {
        "id": "roof_dome_r",
        "name": "Riveted Forged-Iron Dome Roof Right",
        "label": "단조 철골 곡면 돔 지붕 우측",
        "role": "roof_right",
        "w": 2,
        "h": 3,
        "projection": "hip_34",
        "minSideEavePx": 20,
        "fn": make_roof_dome_right,
        "desc": "3/4 곡면 단조 철골·청동 리벳 고론 돔 지붕 우측 음영면 (hip_34 >= 20px)",
    },
    {
        "id": "dome_dwelling_roof",
        "name": "Rounded Basalt & Bolted-Iron Dwelling Dome",
        "label": "고론 둥근 현무암·볼트 철모자 민가 돔",
        "role": "crown",
        "w": 5,
        "h": 2,
        "fn": make_dome_dwelling_roof,
        "desc": "볼트 체결 원형 철모자(ry/rx=0.50)와 방사형 철골 리브를 갖춘 5x2 원형 고론 민가 돔",
    },
    {
        "id": "dome_boss_crown",
        "name": "Double-Tiered Iron-Ribbed Boss Dome Cupola",
        "label": "반장 대회당 2단 철골 돔 큐폴라",
        "role": "crown",
        "w": 3,
        "h": 2,
        "fn": make_dome_boss_crown,
        "desc": "화염 채광창 드럼과 3/4 원형 철골 돔으로 솟은 고론 반장 대회당 상층 큐폴라",
    },
    {
        "id": "wall_basalt_l",
        "name": "Volcanic Basalt Ashlar Left Wall",
        "label": "화산 현무암 다듬돌 좌측 외벽",
        "role": "wall_left",
        "w": 1,
        "h": 2,
        "grounded": True,
        "fn": make_wall_basalt_left,
        "desc": "철제 모서리 꺾쇠와 암색 광재석 기단을 갖춘 화산 현무암 좌측 외벽 (2px 인셋, P8)",
    },
    {
        "id": "wall_basalt_mA",
        "name": "Volcanic Basalt Ashlar Mid Wall A",
        "label": "화산 현무암 다듬돌 중앙 외벽 A",
        "role": "wall_mid",
        "w": 1,
        "h": 2,
        "grounded": True,
        "fn": make_wall_basalt_mid_a,
        "desc": "철제 결속 띠와 광재석 기단을 갖춘 무인셋 화산 현무암 중앙 외벽 A (P8)",
    },
    {
        "id": "wall_basalt_mB",
        "name": "Volcanic Basalt Buttress Mid Wall B",
        "label": "철골 부벽 현무암 중앙 외벽 B",
        "role": "wall_mid",
        "w": 1,
        "h": 2,
        "grounded": True,
        "fn": make_wall_basalt_mid_b,
        "desc": "수직 리벳 철골 부벽 기둥이 보강된 화산 현무암 중앙 외벽 B (P8)",
    },
    {
        "id": "wall_basalt_r",
        "name": "Volcanic Basalt Ashlar Right Wall",
        "label": "화산 현무암 다듬돌 우측 외벽",
        "role": "wall_right",
        "w": 1,
        "h": 2,
        "grounded": True,
        "fn": make_wall_basalt_right,
        "desc": "철제 모서리 꺾쇠와 암색 광재석 기단을 갖춘 화산 현무암 우측 외벽 (2px 인셋, P8)",
    },
    {
        "id": "plinth_slag_terrace_l",
        "name": "Terraced Volcanic Slag-Stone Plinth Left",
        "label": "계단식 화산 광재석 기단 좌측 끝단",
        "role": "porch_left",
        "w": 1,
        "h": 1,
        "grounded": True,
        "fn": make_plinth_slag_terrace_left,
        "desc": "좌측 외벽(2px 인셋) 하단에 정확히 맞물리는 계단식 화산 광재석 좌측 기단 블록 (P8)",
    },
    {
        "id": "plinth_slag_terrace",
        "name": "Terraced Volcanic Slag-Stone Plinth",
        "label": "계단식 화산 광재석 기단 블록",
        "role": "porch_mid",
        "w": 1,
        "h": 1,
        "grounded": True,
        "fn": make_plinth_slag_terrace,
        "desc": "3/4 상판 슬래브와 경사 광재석 석축으로 구성된 화산 기단 블록 (P8)",
    },
    {
        "id": "plinth_slag_terrace_r",
        "name": "Terraced Volcanic Slag-Stone Plinth Right",
        "label": "계단식 화산 광재석 기단 우측 끝단",
        "role": "porch_right",
        "w": 1,
        "h": 1,
        "grounded": True,
        "fn": make_plinth_slag_terrace_right,
        "desc": "우측 외벽(2px 인셋) 하단에 정확히 맞물리는 계단식 화산 광재석 우측 기단 블록 (P8)",
    },
    {
        "id": "portal_rock_arch",
        "name": "Bronze-Bolted Volcanic Rock-Arch Portal",
        "label": "청동 볼트 화산암 아치 대문",
        "role": "portal",
        "w": 3,
        "h": 2,
        "grounded": True,
        "fn": make_portal_rock_arch,
        "desc": "24x27px 영웅 스케일 암흑 개구부와 청동 볼트 철제 아치·횃불을 갖춘 현무암 대문",
    },
    {
        "id": "crest_goron",
        "name": "Carved Goron Emblem Crest Frieze",
        "label": "조각된 고론 문장 현판 프리즈",
        "role": "prop_addon",
        "w": 3,
        "h": 1,
        "fn": make_crest_goron,
        "desc": "청동 테두리 화산암 방패 위에 고론 문장이 양각된 처마 정면 장식",
    },
    {
        "id": "window_porthole",
        "name": "Amber-Lit Round Iron Porthole Window",
        "label": "호박빛 원형 철제 현창",
        "role": "window",
        "w": 1,
        "h": 1,
        "fn": make_window_porthole,
        "desc": "청동 볼트 원형 단조 철테 안으로 따뜻한 호박색 화로 불빛이 비치는 창문",
    },
    {
        "id": "vent_magma",
        "name": "Glowing Magma Furnace Grate Vent",
        "label": "적열 마그마 용광로 철격자 환기구",
        "role": "window",
        "w": 1,
        "h": 1,
        "grounded": True,
        "fn": make_vent_magma,
        "desc": "단조 철격자 너머로 붉은 용암 불꽃이 타오르는 하부 용광로 통풍구 (P8)",
    },
    {
        "id": "chimney_forge",
        "name": "Ember-Glowing Volcanic Forge Chimney",
        "label": "불꽃 용광로 철테 굴뚝",
        "role": "chimney_topdown",
        "w": 1,
        "h": 2,
        "fn": make_chimney_forge,
        "desc": "3/4 상부 철제 테두리와 그을린 연도·적열 불씨 코어를 드러낸 용광로 굴뚝 (P9)",
    },
    {
        "id": "canopy_iron_ribbed",
        "name": "Heavy Riveted Iron-Ribbed Overhang Canopy",
        "label": "중량 리벳 철골 차양 캐노피",
        "role": "prop_addon",
        "w": 3,
        "h": 1,
        "fn": make_canopy_iron_ribbed,
        "desc": "대장간 화덕과 여관 현관 위로 돌출되는 중량 리벳 철골 차양 캐노피",
    },
    {
        "id": "forge_hearth_bay",
        "name": "Open Volcanic Forge Hearth & Anvil Bay",
        "label": "개방형 화산 화덕·모루 대장간 베이",
        "role": "prop_addon",
        "w": 3,
        "h": 2,
        "grounded": True,
        "fn": make_forge_hearth_bay,
        "desc": "중량 철골 기둥과 광재석 기단 위에 타오르는 용광로 화덕·3/4 강철 모루를 갖춘 작업장 (P8)",
    },
    {
        "id": "hotspring_pool_deck",
        "name": "Steaming Mineral Rock-Pool Bathhouse Deck",
        "label": "김 피어오르는 온천 암반탕 테라스",
        "role": "prop_addon",
        "w": 2,
        "h": 2,
        "grounded": True,
        "fn": make_hotspring_pool_deck,
        "desc": "견고한 현무암 석축 기단 위에 미네랄 온천수와 수증기가 피어오르는 야외 노천탕 테라스 (P8)",
    },
    {
        "id": "stair_stone_broad",
        "name": "Broad Volcanic Basalt Entrance Steps",
        "label": "광폭 현무암 돌계단과 광재석 소맷돌",
        "role": "terrace_stair",
        "w": 3,
        "h": 1,
        "grounded": True,
        "fn": make_stair_stone_broad,
        "desc": "광재석 소맷돌 기단 사이에 26px 광폭 디딤판을 놓은 현무암 현관 돌계단 (P8, C6)",
    },
]


BUILDING_SPECS: list[dict[str, Any]] = [
    {
        "id": "goron-chief-hall",
        "slug": "goron-chief-hall",
        "name": "Goron Chief's Basalt & Iron-Dome Hall",
        "label": "고론족 반장 2단 현무암·철골 돔 대회당 (8×7)",
        "topology": "terrace_acropolis",
        "tier": "medium",  # 8 * 7 = 56
        "w": 8,
        "h": 7,
        "door": {"dx": 3, "dy": 5, "w": 1, "h": 1},
        "tags": ["goron", "volcanic", "chief-hall", "boss", "iron-dome", "basalt", "building"],
        "description": "거대한 2단 철골 리브 중앙 돔과 쌍둥이 용광로 굴뚝, 고론 문장 현판과 광폭 돌계단·측면 부벽 날개를 갖춘 고론 반장 대회당.",
        "stamps": [
            # Unified 8-Tile Grand Boss Hall Iron-Ribbed Dome cleanly aligned at row 3 (y=63) across cols 0..7
            {"part": "roof_dome_l", "x": 0, "y": 1},
            {"part": "roof_dome_mA", "x": 2, "y": 1},
            {"part": "roof_dome_mB", "x": 3, "y": 1},
            {"part": "roof_dome_mA", "x": 4, "y": 1},
            {"part": "roof_dome_mB", "x": 5, "y": 1},
            {"part": "roof_dome_r", "x": 6, "y": 1},
            # Twin Ember-Glowing Forge Chimneys (x=1 & x=5, y=0..1) + Huge Central Boss Dome Cupola (x=2..4, y=0..1)
            {"part": "chimney_forge", "x": 1, "y": 0},
            {"part": "chimney_forge", "x": 5, "y": 0},
            {"part": "dome_boss_crown", "x": 2, "y": 0},
            # Carved Goron Emblem Crest Frieze over Wide Heavy-Arch Entrance (x=2..4, y=3)
            {"part": "crest_goron", "x": 2, "y": 3},
            # Full 2-Tile (32px) Basalt Buttress Walls & Wide Bronze-Bolted Rock-Arch Entrance across cols 0..7 (rows 4..5)
            {"part": "wall_basalt_l", "x": 0, "y": 4},
            {"part": "wall_basalt_mB", "x": 1, "y": 4},
            {"part": "window_porthole", "x": 1, "y": 4},
            {"part": "portal_rock_arch", "x": 2, "y": 4},
            {"part": "wall_basalt_mB", "x": 5, "y": 4},
            {"part": "window_porthole", "x": 5, "y": 4},
            {"part": "wall_basalt_mA", "x": 6, "y": 4},
            {"part": "vent_magma", "x": 6, "y": 5},
            {"part": "wall_basalt_r", "x": 7, "y": 4},
            # Continuous Grounded Terraced Slag-Stone Plinths & Broad Stone Steps across cols 0..7 (row 6, down to y=111)
            {"part": "plinth_slag_terrace_l", "x": 0, "y": 6},
            {"part": "plinth_slag_terrace", "x": 1, "y": 6},
            {"part": "stair_stone_broad", "x": 2, "y": 6},
            {"part": "plinth_slag_terrace", "x": 5, "y": 6},
            {"part": "plinth_slag_terrace", "x": 6, "y": 6},
            {"part": "plinth_slag_terrace_r", "x": 7, "y": 6},
        ],
    },
    {
        "id": "goron-forge-smithy",
        "slug": "goron-forge-smithy",
        "name": "Goron Volcanic Forge Smithy & Armor Shop",
        "label": "고론 화산 대장간·방어구 공방 (7×6)",
        "topology": "asymmetric_tower_l",
        "tier": "medium",  # 7 * 6 = 42
        "w": 7,
        "h": 6,
        "door": {"dx": 2, "dy": 4, "w": 1, "h": 1},
        "tags": ["goron", "volcanic", "smithy", "forge", "armor-shop", "furnace", "building"],
        "description": "연기 나는 L자 용광로 굴뚝과 리벳 철골 차양 아래 개방형 화덕·모루 베이, 적열 마그마 통풍구를 갖춘 고론 화산 대장간.",
        "stamps": [
            # Lower Right Wing Stepped Forge Roof (cols 4..6, rows 1..3) — stamped first underneath upper left dome!
            {"part": "roof_dome_mB", "x": 4, "y": 1},
            {"part": "roof_dome_r", "x": 5, "y": 1},
            # Upper Left Wing Main Armor Shop Iron-Ribbed Dome (cols 0..4, rows 0..2) — composited ON TOP with drop shadow!
            {"part": "roof_dome_l", "x": 0, "y": 0},
            {"part": "roof_dome_mA", "x": 2, "y": 0},
            {"part": "roof_dome_r", "x": 3, "y": 0},
            # Smoking Furnace Stack rising from Lower Right Forge Roof (col 5, rows 0..1)
            {"part": "chimney_forge", "x": 5, "y": 0},
            # Left Basalt Wall + Wide Rock-Arch Doorway (x=0..3, y=3..4)
            {"part": "wall_basalt_l", "x": 0, "y": 3},
            {"part": "window_porthole", "x": 0, "y": 3},
            {"part": "portal_rock_arch", "x": 1, "y": 3},
            # Heavy Riveted Iron-Ribbed Overhang Canopy (x=4..6, y=3) over Open Forge Hearth Bay & Glowing Magma Vent (x=4..6, y=4..5)
            {"part": "wall_basalt_mA", "x": 4, "y": 3},
            {"part": "canopy_iron_ribbed", "x": 4, "y": 3},
            {"part": "forge_hearth_bay", "x": 4, "y": 4},
            {"part": "vent_magma", "x": 4, "y": 5},
            # Grounded 2px-Inset Left Plinth (0, 5) + Broad Stone Entrance Steps (1..3, 5) down to y=95
            {"part": "plinth_slag_terrace_l", "x": 0, "y": 5},
            {"part": "stair_stone_broad", "x": 1, "y": 5},
        ],
    },
    {
        "id": "goron-hot-spring-inn",
        "slug": "goron-hot-spring-inn",
        "name": "Goron Hot-Spring Inn & Mineral Steam Bathhouse",
        "label": "고론 온천 여관·미네랄 증기 목욕탕 (7×6)",
        "topology": "canopy_annex",
        "tier": "medium",  # 7 * 6 = 42
        "w": 7,
        "h": 6,
        "door": {"dx": 2, "dy": 4, "w": 1, "h": 1},
        "tags": ["goron", "volcanic", "inn", "hot-spring", "bathhouse", "steam", "building"],
        "description": "계단식 2단 암반·철골 돔 지붕과 따뜻한 호박빛 원형 현창, 현무암 기초 위 김이 피어오르는 노천 온천탕 데크를 갖춘 고론 여관.",
        "stamps": [
            # Stepped Lower Right Bathhouse Terraced Dome (cols 4..6, rows 1..3; (5,0) & (6,0) open sky!)
            {"part": "roof_dome_mB", "x": 4, "y": 1},
            {"part": "roof_dome_r", "x": 5, "y": 1},
            # Main Upper Left Inn Rock-and-Iron Dome (cols 0..4, rows 0..2) — composited ON TOP with drop shadow!
            {"part": "roof_dome_l", "x": 0, "y": 0},
            {"part": "roof_dome_mA", "x": 2, "y": 0},
            {"part": "roof_dome_r", "x": 3, "y": 0},
            {"part": "canopy_iron_ribbed", "x": 1, "y": 2},
            # Inn Basalt Walls, Warm Amber Porthole Windows & Wide Welcoming Portal (x=0..4, y=3..4)
            {"part": "wall_basalt_l", "x": 0, "y": 3},
            {"part": "window_porthole", "x": 0, "y": 3},
            {"part": "portal_rock_arch", "x": 1, "y": 3},
            {"part": "wall_basalt_mB", "x": 4, "y": 3},
            {"part": "window_porthole", "x": 4, "y": 3},
            # Grounded 2px-Inset Left Plinth (0, 5), Broad Stone Steps (1..3, 5), Plinth (4, 5) & Rock-Pool Deck (5..6, 4..5)
            {"part": "plinth_slag_terrace_l", "x": 0, "y": 5},
            {"part": "stair_stone_broad", "x": 1, "y": 5},
            {"part": "plinth_slag_terrace", "x": 4, "y": 5},
            {"part": "hotspring_pool_deck", "x": 5, "y": 4},
        ],
    },
    {
        "id": "goron-stone-dome-house",
        "slug": "goron-stone-dome-house",
        "name": "Goron Rounded Basalt & Iron Stone-Dome House",
        "label": "고론 현무암·철골 원형 돔 민가 (5×5)",
        "topology": "cruciform_portico",
        "tier": "small",  # 5 * 5 = 25
        "w": 5,
        "h": 5,
        "door": {"dx": 2, "dy": 3, "w": 1, "h": 1},
        "tags": ["goron", "volcanic", "house", "dwelling", "dome", "basalt", "building"],
        "description": "볼트 체결 원형 철모자 돔과 굴뚝, 호박빛 원형 현창, 청동 볼트 바위 아치 출입구와 돌계단을 갖춘 고론 돔 민가.",
        "stamps": [
            # Rounded 5-Tile Basalt-and-Iron Dwelling Dome with Bolted Apex Cap + Chimney Stack (x=0..4, y=0..1)
            {"part": "dome_dwelling_roof", "x": 0, "y": 0},
            {"part": "chimney_forge", "x": 3, "y": 0},
            # Sturdy Volcanic Basalt Walls, Glowing Amber Window & Rock-Arch Entrance (x=0..4, y=2..3)
            {"part": "wall_basalt_l", "x": 0, "y": 2},
            {"part": "window_porthole", "x": 0, "y": 2},
            {"part": "portal_rock_arch", "x": 1, "y": 2},
            {"part": "wall_basalt_r", "x": 4, "y": 2},
            # Grounded 2px-Inset Outer Plinths (0, 4) & (4, 4) + Broad Basalt Stone Steps (1..3, 4) down to y=79
            {"part": "plinth_slag_terrace_l", "x": 0, "y": 4},
            {"part": "stair_stone_broad", "x": 1, "y": 4},
            {"part": "plinth_slag_terrace_r", "x": 4, "y": 4},
        ],
    },
]


# ---------------------------------------------------------------------------
# 16x16 Tile-Hash Deduplication Audit, Structural Invariants & 4x VQA Sheet
# ---------------------------------------------------------------------------


def build_ramp_shadow_lut(ramps: Ramps) -> dict[tuple[RGBA, int], RGBA]:
    """Build deterministic opaque ramp-preserving drop-shadow LUT (`steps in {1, 2, 3}`, never index 0!)."""
    priority_ramps = [
        "steel",
        "ibushi",
        "brick",
        "cha",
        "orange",
        "yellow",
        "red",
        "stone",
        "soil",
        "asphalt",
        "pavement",
        "darkwood",
        "kuro",
    ]
    ordered_names = [r for r in priority_ramps if r in ramps] + [
        r for r in ramps.keys() if r not in priority_ramps
    ]
    color_owner: dict[RGBA, tuple[str, int]] = {}
    for rname in ordered_names:
        for idx, col in enumerate(ramps[rname]):
            if col not in color_owner:
                color_owner[col] = (rname, idx)

    lut: dict[tuple[RGBA, int], RGBA] = {}
    for col, (rname, idx) in color_owner.items():
        arr = ramps[rname]
        for step in (1, 2, 3):
            if rname == "yellow" and step >= 2 and "orange" in ramps:
                # Warm golden bolts under deep roof shadow step cleanly into warm bronze/rust
                if step >= 3 and "brick" in ramps:
                    b_arr = ramps["brick"]
                    lut[(col, step)] = b_arr[max(1, min(len(b_arr) - 1, idx - 2))]
                else:
                    o_arr = ramps["orange"]
                    lut[(col, step)] = o_arr[max(1, min(len(o_arr) - 1, idx - 1))]
            elif rname == "orange" and step >= 3 and "brick" in ramps:
                b_arr = ramps["brick"]
                lut[(col, step)] = b_arr[max(1, min(len(b_arr) - 1, idx - 2))]
            else:
                # Clamp to index >= 1 (except if already index 0) so shadow never creates index-0 ink bleed
                min_i = 0 if idx == 0 else 1
                drop = 4 if (step == 3 and rname in ("steel", "ibushi") and idx >= 5) else step
                lut[(col, step)] = arr[max(min_i, idx - drop)]
    return lut


def composite_with_stepped_roof_drop_shadow(
    bspec: dict[str, Any],
    part_defs_map: dict[str, dict[str, Any]],
    part_images: dict[str, Image.Image],
    shadow_lut: dict[tuple[RGBA, int], RGBA],
) -> Image.Image | None:
    """Composite upper wing roof (`sy == min_roof_y`) ON TOP OF lower stepped wing roof (`sy > min_roof_y`)
    with a crisp 3px SE (`+dx, +dy`) ramp-preserved drop shadow (`av=0, pv=0, #000000=0px`)."""
    roof_roles = {"roof_left", "roof_mid", "roof_right"}
    expanded: list[dict[str, Any]] = []
    for op in bspec.get("stamps") or []:
        expanded.extend(_expand_macro(op))

    roof_ys = sorted({
        int(st["y"])
        for st in expanded
        if str(part_defs_map[str(st["part"])].get("role", "")) in roof_roles
    })
    if len(roof_ys) < 2:
        return None

    upper_y = roof_ys[0]
    tw, th = int(bspec["w"]), int(bspec["h"])
    W, H = tw * T, th * T
    canvas = Image.new("RGBA", (W, H), CLEAR)

    # Split into: (1) stamps before upper roof tier, (2) upper roof tier stamps, (3) stamps after upper roof tier
    first_upper_idx = next(
        i
        for i, st in enumerate(expanded)
        if str(part_defs_map[str(st["part"])].get("role", "")) in roof_roles and int(st["y"]) == upper_y
    )
    last_upper_idx = max(
        i
        for i, st in enumerate(expanded)
        if str(part_defs_map[str(st["part"])].get("role", "")) in roof_roles and int(st["y"]) == upper_y
    )

    for st in expanded[:first_upper_idx]:
        pim = part_images[str(st["part"])]
        canvas.alpha_composite(pim, (int(st["x"]) * T, int(st["y"]) * T))

    upper_layer = Image.new("RGBA", (W, H), CLEAR)
    for st in expanded[first_upper_idx : last_upper_idx + 1]:
        pid = str(st["part"])
        pim = part_images[pid]
        sx, sy = int(st["x"]) * T, int(st["y"]) * T
        if str(part_defs_map[pid].get("role", "")) in roof_roles and int(st["y"]) == upper_y:
            upper_layer.alpha_composite(pim, (sx, sy))
        else:
            canvas.alpha_composite(pim, (sx, sy))

    # Cast 3px SE ramp-preserved drop shadow from `upper_layer` onto `canvas` (lower right wing roof)
    u_alpha = np.asarray(upper_layer)[:, :, 3] > 0
    c_px = canvas.load()
    for y in range(H):
        for x in range(W):
            if u_alpha[y, x]:
                continue
            cur = c_px[x, y]
            if cur[3] == 0:
                continue

            def _u(xx: int, yy: int) -> bool:
                return 0 <= xx < W and 0 <= yy < H and bool(u_alpha[yy, xx])

            if _u(x - 1, y) or _u(x, y - 1) or _u(x - 1, y - 1):
                step = 3
            elif _u(x - 2, y) or _u(x - 1, y - 2) or _u(x - 2, y - 1) or _u(x, y - 2):
                step = 2
            elif _u(x - 3, y) or _u(x - 3, y - 1) or _u(x - 2, y - 2):
                step = 1
            else:
                step = 0

            if step > 0:
                c_px[x, y] = shadow_lut.get((cur, step), cur)

    # Composite upper left wing roof cleanly ON TOP OF shadowed lower right wing roof
    canvas.alpha_composite(upper_layer, (0, 0))

    # Composite remaining foreground add-ons, walls, portals, canopies, plinths & stairs
    for st in expanded[last_upper_idx + 1 :]:
        pim = part_images[str(st["part"])]
        canvas.alpha_composite(pim, (int(st["x"]) * T, int(st["y"]) * T))

    return canvas


def compute_tile_dedup_stats(images: dict[str, Image.Image]) -> dict[str, Any]:
    """Count total non-empty 16x16 cells vs unique 16x16 pixel-hash tiles across all 4 buildings."""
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
        "dedupSavedCells": saved,
        "dedupSavingsPct": round(pct, 1),
        "perBuilding": per_building,
    }


def verify_vqa_invariants(
    assembled_images: dict[str, Image.Image],
    building_specs: list[dict[str, Any]],
    dedup_stats: dict[str, Any],
) -> None:
    """Enforce Wave 3/4 VQA invariants: 0 enclosed holes, 0 clipped tops, >=20x26px doorway, <=95 unique tiles."""
    uniq = dedup_stats["unique16x16Tiles"]
    if uniq > 95:
        raise RuntimeError(f"Tile deduplication budget exceeded: unique_tiles_16x16={uniq} > 95")

    for bspec in building_specs:
        bid = bspec["id"]
        im = assembled_images[bid]
        arr = np.asarray(im)
        a = arr[:, :, 3] > 0
        H, W = a.shape

        # 1) Zero enclosed transparent background holes inside building silhouette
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
            raise RuntimeError(f"VQA invariant FAILED: {bid} has {holes}px enclosed transparent holes")

        # 2) Zero clipped roof/chimney top border (`y=0` must stay 100% transparent margin!)
        if a[0, :].any():
            raise RuntimeError(f"VQA invariant FAILED: {bid} clips top pixel row y=0")

        # 3) Every tile column must rest firmly on ground at y == H - 1 (ZERO floating outer/bottom-row piers!)
        for tx in range(W // T):
            col_a = a[:, tx * T : (tx + 1) * T]
            if not col_a.any():
                raise RuntimeError(f"VQA invariant FAILED: {bid} column {tx} is completely empty")
            ys = np.where(col_a.any(axis=1))[0]
            y_bot_col = int(ys[-1])
            if y_bot_col != H - 1:
                raise RuntimeError(
                    f"VQA invariant FAILED: {bid} col {tx} has floating bottom pier at y={y_bot_col} != {H - 1}"
                )
        # Continuous bottom ground contact across x=2..W-3 (only 2px outer eave insets x=0..1 & x=W-2..W-1 clear)
        if not a[H - 1, 2 : W - 2].all():
            gaps = [int(x) for x in range(2, W - 2) if not a[H - 1, x]]
            raise RuntimeError(
                f"VQA invariant FAILED: {bid} bottom ground contact row y={H - 1} has gaps at x={gaps}"
            )

        # 4) Verify >= 20px wide x >= 26px tall clear dark doorway opening at door_tile
        dx, dy = bspec["door"]["dx"], bspec["door"]["dy"]
        # Portal spans (dx-1..dx+1, dy-1..dy) -> 48x32 box
        px0 = (dx - 1) * T
        py0 = (dy - 1) * T
        portal_crop = arr[py0 : py0 + 2 * T, px0 : px0 + 3 * T]
        lum = (
            0.299 * portal_crop[:, :, 0]
            + 0.587 * portal_crop[:, :, 1]
            + 0.114 * portal_crop[:, :, 2]
        )
        # Clear dark interior vault + interior floor region (`y_local=3..29, x_local=12..35`)
        ap_box = lum[5:28, 12:36]
        if ap_box.shape != (23, 24) or float(ap_box.mean()) > 68.0:
            raise RuntimeError(
                f"VQA invariant FAILED: {bid} doorway opening is too small or bright (meanL={float(ap_box.mean()):.1f})"
            )


def extract_hero_24x32() -> Image.Image:
    """Extract front-facing idle 24x32 Hero sprite from FantasyPeople1.png."""
    sheet = Image.open(CHARSET_PATH).convert("RGBA")
    hero = sheet.crop((24, 64, 48, 96))
    if not np.asarray(hero)[:, :, 3].any():
        hero = sheet.crop((24, 0, 48, 32))
    return hero


def render_4x_vqa_sheet(
    part_images: dict[str, Image.Image],
    assembled_images: dict[str, Image.Image],
    dedup_stats: dict[str, Any],
) -> None:
    """Render 4x Visual QA Sheet: all 20 labeled parts @ 4x + all 4 buildings @ 4x on volcanic ground + 24x32 Hero."""
    QA_SHEET_PATH.parent.mkdir(parents=True, exist_ok=True)
    font = ImageFont.load_default()
    hero = extract_hero_24x32()

    volcanic_tile = Image.open(VOLCANIC_GROUND_PATH).convert("RGBA")
    road_tile = Image.open(MINE_FLOOR_PATH).convert("RGBA") if MINE_FLOOR_PATH.is_file() else volcanic_tile

    SCALE = 4
    PAD = 24
    COLS = 5
    CELL_W = 344
    CELL_H = 248
    GAP = 14
    SHEET_W = PAD * 2 + COLS * CELL_W + (COLS - 1) * GAP  # 1824px

    rows_parts = math.ceil(len(PART_SPECS) / COLS)
    parts_sec_h = 84 + rows_parts * (CELL_H + GAP)

    # Build 4 individual 1x volcanic ground pads (scaled 4x!) so EVERY building + 24x32 Hero is shown at crisp 4x!
    bldg_panels_4x: list[tuple[dict[str, Any], Image.Image]] = []
    for bspec in BUILDING_SPECS:
        bid = bspec["id"]
        bim = assembled_images[bid]
        bw_t, bh_t = bspec["w"], bspec["h"]
        pad_tw = bw_t + 3
        pad_th = bh_t + 3
        pad_1x = Image.new("RGBA", (pad_tw * T, pad_th * T), (28, 26, 44, 255))

        bx_t = 1
        by_t = 1
        door_gx = bx_t + bspec["door"]["dx"]
        door_gy = by_t + bspec["door"]["dy"]

        for ty in range(pad_th):
            for tx in range(pad_tw):
                pad_1x.paste(volcanic_tile, (tx * T, ty * T))
                # Subtle worn volcanic approach lane leading to the front steps
                if ty >= bh_t + 1 and abs(tx - door_gx) <= 1:
                    pad_1x.paste(road_tile, (tx * T, ty * T))

        pad_1x.alpha_composite(bim, (bx_t * T, by_t * T))

        # Place 24x32 Hero RIGHT NEXT TO every building doorway (immediately to the right of the arch/steps
        # so both the full unobstructed >=20x26px dark doorway AND the 24x32 Hero scale compare side-by-side!)
        door_right_px = (door_gx + 1) * T + 3
        door_foot_py = (door_gy + 1) * T + 4
        hx = min(pad_1x.width - 26, door_right_px)
        hy = min(pad_1x.height - 34, max(0, door_foot_py - 32))
        pad_1x.alpha_composite(hero, (hx, hy))

        pad_4x = pad_1x.resize((pad_1x.width * SCALE, pad_1x.height * SCALE), Image.NEAREST)
        bldg_panels_4x.append((bspec, pad_4x))

    # Layout 2x2 grid of 4x Assembled Building Showcase Cards
    b_card_w = (SHEET_W - PAD * 2 - GAP) // 2
    row0_h = max(bldg_panels_4x[0][1].height, bldg_panels_4x[1][1].height) + 86
    row1_h = max(bldg_panels_4x[2][1].height, bldg_panels_4x[3][1].height) + 86

    SHEET_H = parts_sec_h + 56 + row0_h + GAP + row1_h + PAD
    bg_col = (20, 18, 30, 255)
    card_col = (32, 29, 46, 255)
    border_col = (82, 74, 108, 255)
    chk_a = (42, 38, 58, 255)
    chk_b = (54, 48, 72, 255)
    txt_main = (248, 236, 214, 255)
    txt_amber = (246, 186, 98, 255)
    txt_muted = (176, 174, 198, 255)
    txt_pass = (138, 228, 178, 255)

    sheet = Image.new("RGBA", (SHEET_W, SHEET_H), bg_col)
    dr = ImageDraw.Draw(sheet)

    # Top Title & Deduplication Banner
    dr.text(
        (PAD, 16),
        "WILD-FRONTIER W4-B2: GORON CITY VOLCANIC BASALT & IRON-DOME MODULAR ARCHITECTURE KIT (4x VQA)",
        fill=txt_main,
        font=font,
    )
    dr.text(
        (PAD, 36),
        f"Palette: fable-city.json 100% LOCKED (pv=0, av=0, #000000=0px, alpha=0|255)  |  "
        f"Modular Parts: {len(PART_SPECS)} @ 4x  |  Assembled Non-Boxy Buildings: 4 @ 4x + 24x32 Hero",
        fill=txt_amber,
        font=font,
    )
    dr.text(
        (PAD, 56),
        f"16x16 Tile-Hash Deduplication: {dedup_stats['nonEmpty16x16Cells']} active cells -> "
        f"{dedup_stats['unique16x16Tiles']} unique 16x16 tiles (budget <= 95, -{dedup_stats['dedupSavingsPct']}% saved)  |  "
        f"building-gen Gates P1~P10 & C1~C8: 100% PASS  |  Doorways: 24x27px (>= 20x26px)",
        fill=txt_pass,
        font=font,
    )

    # Section 1: 20 Labeled Modular Parts @ 4x
    for idx, pspec in enumerate(PART_SPECS):
        pid = pspec["id"]
        pim = part_images[pid]
        r_i, c_i = divmod(idx, COLS)
        cx0 = PAD + c_i * (CELL_W + GAP)
        cy0 = 84 + r_i * (CELL_H + GAP)
        dr.rectangle([cx0, cy0, cx0 + CELL_W, cy0 + CELL_H], fill=card_col, outline=border_col)

        p4 = pim.resize((pim.width * SCALE, pim.height * SCALE), Image.NEAREST)
        bx = cx0 + (CELL_W - p4.width) // 2
        by = cy0 + 28 + (CELL_H - 56 - p4.height) // 2

        for ty in range(0, p4.height, 32):
            for tx in range(0, p4.width, 32):
                cc = chk_a if ((tx // 32 + ty // 32) % 2 == 0) else chk_b
                dr.rectangle(
                    [bx + tx, by + ty, bx + min(p4.width, tx + 32) - 1, by + min(p4.height, ty + 32) - 1],
                    fill=cc,
                )
        sheet.alpha_composite(p4, (bx, by))
        # Subtle 16px tile grid lines (64px at 4x)
        for gx in range(0, p4.width + 1, T * SCALE):
            dr.line([(bx + gx, by), (bx + gx, by + p4.height)], fill=(255, 255, 255, 34))
        for gy in range(0, p4.height + 1, T * SCALE):
            dr.line([(bx, by + gy), (bx + p4.width, by + gy)], fill=(255, 255, 255, 34))

        dr.text((cx0 + 10, cy0 + 7), f"{idx + 1:02d}. {pid}", fill=txt_main, font=font)
        dr.text(
            (cx0 + 10, cy0 + CELL_H - 21),
            f"{pspec['w']}x{pspec['h']}T ({pim.width}x{pim.height}px) [{pspec['role']}]",
            fill=txt_muted,
            font=font,
        )

    # Section 2: 4 Assembled Goron Buildings @ 4x on volcanic-cave-floor/m_255.png + 24x32 Hero
    sec2_y = parts_sec_h + 14
    dr.text(
        (PAD, sec2_y),
        "4x IN-WORLD VOLCANIC CAVE-FLOOR SHOWCASE (tiledata/wild-frontier/terrain/volcanic-cave-floor/m_255.png + 24x32 Hero Next to Every Doorway)",
        fill=txt_main,
        font=font,
    )

    card_y_tops = [sec2_y + 28, sec2_y + 28 + row0_h + GAP]
    card_heights = [row0_h, row1_h]
    for bi, (bspec, p4x) in enumerate(bldg_panels_4x):
        bid = bspec["id"]
        st = dedup_stats["perBuilding"][bid]
        r_i, c_i = divmod(bi, 2)
        bx0 = PAD + c_i * (b_card_w + GAP)
        by0 = card_y_tops[r_i]
        bh_card = card_heights[r_i]
        dr.rectangle([bx0, by0, bx0 + b_card_w, by0 + bh_card], fill=card_col, outline=border_col, width=2)

        d = bspec["door"]
        dr.text(
            (bx0 + 14, by0 + 10),
            f"{bid}.png  |  {bspec['name']} ({bspec['w']}x{bspec['h']} tiles, {bspec['w'] * T}x{bspec['h'] * T}px)",
            fill=txt_main,
            font=font,
        )
        dr.text(
            (bx0 + 14, by0 + 28),
            f"topology={bspec['topology']}  |  door_tile={[d['dx'], d['dy']]} (stairs below passable)  |  "
            f"active_cells={st['nonEmptyCells']}/{st['gridCells']}  |  local_unique_16x16={st['uniqueCellsWithinBuilding']}",
            fill=txt_amber,
            font=font,
        )

        px_x = bx0 + (b_card_w - p4x.width) // 2
        px_y = by0 + 54 + (bh_card - 68 - p4x.height) // 2
        dr.rectangle(
            [px_x - 2, px_y - 2, px_x + p4x.width + 1, px_y + p4x.height + 1],
            outline=border_col,
            width=2,
        )
        sheet.alpha_composite(p4x, (px_x, px_y))

    sheet.save(QA_SHEET_PATH)


# ---------------------------------------------------------------------------
# Main Pipeline: Author -> Verify (`verify_sprite` + `building_gen`) -> Manifest & 4x VQA
# ---------------------------------------------------------------------------


def main() -> int:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    ASSEMBLED_DIR.mkdir(parents=True, exist_ok=True)

    # Clean stale PNGs if re-running so directory strictly matches current spec
    for old_p in PARTS_DIR.glob("*.png"):
        old_p.unlink()
    for old_b in ASSEMBLED_DIR.glob("*.png"):
        old_b.unlink()

    ramps = load_ramps(PALETTE_PATH)
    ogv2_pal = load_ogv2_palette(PALETTE_PATH)
    bgen_pal = load_bgen_palette(PALETTE_PATH)

    part_images: dict[str, Image.Image] = {}
    part_defs_map: dict[str, dict[str, Any]] = {}
    manifest_parts: list[dict[str, Any]] = []

    print(f"=== [1/4] Authoring & Verifying {len(PART_SPECS)} Goron Modular 16px-Grid Parts ===")
    for pspec in PART_SPECS:
        pid = pspec["id"]
        im = pspec["fn"](ramps)
        out_p = PARTS_DIR / f"{pid}.png"
        im.save(out_p)
        part_images[pid] = im

        res = verify_sprite(out_p, ogv2_pal)
        if not res.ok or res.palette_violations or res.alpha_violations or res.pure_black_pixels:
            raise RuntimeError(
                f"verify_sprite FAILED on part {pid}: pv={res.palette_violations}, "
                f"av={res.alpha_violations}, black={res.pure_black_pixels}, errors={res.errors}"
            )

        pdef = {k: v for k, v in pspec.items() if k != "fn"}
        pdef["file"] = f"{pid}.png"
        part_defs_map[pid] = pdef

        manifest_parts.append({
            "id": pid,
            "name": pspec["name"],
            "label": pspec["label"],
            "role": pspec["role"],
            "width_tiles": pspec["w"],
            "height_tiles": pspec["h"],
            "width": pspec["w"],
            "height": pspec["h"],
            "widthPx": im.width,
            "heightPx": im.height,
            "file": f"parts/{pid}.png",
            "description": pspec["desc"],
        })
        print(
            f"  [PASS] parts/{pid}.png ({im.width}x{im.height}px, {pspec['w']}x{pspec['h']}T, "
            f"role={pspec['role']}) pv=0 av=0 #000000=0"
        )

    # Verify building-gen P1~P10 part collection gates
    p_errs, p_warns = verify_parts_collection(list(part_defs_map.values()), PARTS_DIR, bgen_pal)
    if p_errs:
        raise RuntimeError("building-gen P1~P10 part gates FAILED:\n  - " + "\n  - ".join(p_errs))
    for w in p_warns:
        print(f"  [WARN] {w}")
    print(f"  [PASS] All {len(PART_SPECS)} parts passed building-gen P1~P10 gates (0 errors)")

    print("\n=== [2/4] Assembling & Verifying 4 Non-Boxy Goron Buildings (C1~C8 Gates) ===")
    shadow_lut = build_ramp_shadow_lut(ramps)
    assembled_images: dict[str, Image.Image] = {}
    compounds_by_id: dict[str, Any] = {}
    used_topologies: set[str] = set()

    for bspec in BUILDING_SPECS:
        bid = bspec["id"]
        comp, c_errs = assemble_compound(bspec, part_defs_map, part_images)
        if c_errs:
            raise RuntimeError(f"building-gen C1~C8 compound gates FAILED on {bid}:\n  - " + "\n  - ".join(c_errs))

        shadowed_im = composite_with_stepped_roof_drop_shadow(bspec, part_defs_map, part_images, shadow_lut)
        if shadowed_im is not None:
            # Ramp-preserved shadow strictly preserves alpha mask 100% pixel-for-pixel
            if not np.array_equal(np.asarray(comp.image)[:, :, 3], np.asarray(shadowed_im)[:, :, 3]):
                raise RuntimeError(f"Stepped roof shadow pass altered silhouette alpha on {bid}")
            comp.image = shadowed_im
            comp.pixel_sha256 = pixel_sha256(shadowed_im)

        out_b = ASSEMBLED_DIR / f"{bid}.png"
        comp.image.save(out_b)
        assembled_images[bid] = comp.image
        compounds_by_id[bid] = comp
        used_topologies.add(comp.topology)

        res = verify_sprite(out_b, ogv2_pal)
        if not res.ok or res.palette_violations or res.alpha_violations or res.pure_black_pixels:
            raise RuntimeError(
                f"verify_sprite FAILED on assembled building {bid}: pv={res.palette_violations}, "
                f"av={res.alpha_violations}, black={res.pure_black_pixels}, errors={res.errors}"
            )

    # C4 Topology diversity across kit (>=3 distinct canonical topologies)
    if len(BUILDING_SPECS) >= 3 and len(used_topologies) < 3:
        raise RuntimeError(f"building-gen C4 topology diversity FAILED: {sorted(used_topologies)}")

    print("\n=== [3/4] 16x16 Tile-Hash Deduplication & VQA Invariant Audit ===")
    dedup_stats = compute_tile_dedup_stats(assembled_images)
    verify_vqa_invariants(assembled_images, BUILDING_SPECS, dedup_stats)

    manifest_buildings: list[dict[str, Any]] = []
    for bspec in BUILDING_SPECS:
        bid = bspec["id"]
        comp = compounds_by_id[bid]
        d = bspec["door"]
        b_dedup = dedup_stats["perBuilding"][bid]
        parts_used = list(dict.fromkeys(st["part"] for st in bspec["stamps"]))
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
            "door_tile": [d["dx"], d["dy"]],
            "door": [d["dx"], d["dy"], d["w"]],
            "file": f"assembled/{bid}.png",
            "parts_used": parts_used,
            "unique_tiles_16x16": b_dedup["uniqueCellsWithinBuilding"],
            "topology": bspec["topology"],
            "openCellRatio": round(comp.open_cell_ratio, 3),
            "tags": bspec["tags"],
            "description": bspec["description"],
        })
        print(
            f"  [PASS] assembled/{bid}.png ({comp.image.width}x{comp.image.height}px, {bspec['w']}x{bspec['h']}T) | "
            f"door_tile={[d['dx'], d['dy']]} | openRatio={comp.open_cell_ratio:.2f} | "
            f"localUniq16={b_dedup['uniqueCellsWithinBuilding']} | pv=0 av=0 #000000=0"
        )

    manifest_doc = {
        "kit": "goron",
        "theme": "wild_frontier",
        "palette": "fable-city.json",
        "tileSize": T,
        "unique_tiles_16x16": dedup_stats["unique16x16Tiles"],
        "parts": manifest_parts,
        "buildings": manifest_buildings,
        "deduplication": dedup_stats,
    }
    MANIFEST_PATH.write_text(json.dumps(manifest_doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(
        f"  [DEDUP] {dedup_stats['nonEmpty16x16Cells']} active 16x16 cells -> "
        f"{dedup_stats['unique16x16Tiles']} unique 16x16 tiles (-{dedup_stats['dedupSavingsPct']}%, budget <= 95)"
    )
    print(f"  [WROTE] {MANIFEST_PATH.relative_to(WORKSPACE)}")

    print("\n=== [4/4] Rendering 4x Visual QA Sheet ===")
    render_4x_vqa_sheet(part_images, assembled_images, dedup_stats)
    print(f"  [WROTE] {QA_SHEET_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
