#!/usr/bin/env python3
"""Wild-Frontier Wave 4 — Batch 3: Gerudo Town Sandstone & Silk-Canopy Oasis Citadel Modular Kit.

Authors 24 reusable 16px-grid 3/4 modular `building-gen` architectural parts
(`tiledata/wild-frontier/buildings/gerudo/parts/`) and composites 4 non-boxy Gerudo Town
buildings (`tiledata/wild-frontier/buildings/gerudo/assembled/` + `manifest.json`) strictly
on the 16px tile grid for deterministic 16x16 tile-hash deduplication (`unique_tiles_16x16 <= 95`).

100% locked to `harness/object-gen-v2/palettes/fable-city.json` (`pv=0, av=0, #000000=0px`,
binary alpha 0|255) and verified against `objectgen_v2.palette.verify_sprite` + `building_gen`
P1~P10 & C1~C8 gates:

  24 Modular Parts (`tiledata/wild-frontier/buildings/gerudo/parts/`):
    1..9.  parapet_nw, parapet_n, parapet_ne, parapet_w, aqueduct_deck_c,
           parapet_e, parapet_sw, parapet_s, parapet_se
           (Crenellated 3/4 sandstone parapet roof `deck_9slice` with 5-7px sunlit rim bevels,
            3px cast interior deck shadows, and turquoise tile-lined rooftop water channel)
    10..13. wall_adobe_l, wall_adobe_mA, wall_adobe_mB, wall_adobe_r
           (Warm terracotta-ochre sandstone/adobe walls with Gerudo geometric relief friezes,
            turquoise ceramic inlays, carved ogee lattice mashrabiya window & P8 dark ochre plinths)
    14.    grand_portal_palace (5x3 — Ornate Gerudo Citadel palace doorway portal with 26x34px
           Hero-scale dark ogee arch opening, twin gold-trimmed ogee arches, crimson silk banners
           & flowing turquoise water-basin wall fountains)
    15.    ogee_portal_bay (3x2 — Carved desert pointed-ogee sandstone portal with 22x27px
           Hero-scale dark arch opening, gilded keystone, turquoise spandrels & brass lanterns)
    16.    bazaar_display_bay (3x2 — Oasis market spice & silk-cloth display ogee arches resting
           on dark warm-ochre sandstone colonnade plinths)
    17.    silk_arcade_canopy (3x2 — Vibrant crimson, gold & turquoise striped 3/4 silk bazaar
           arcade canopy & rooftop shade pergola with scalloped golden valance & tassels)
    18.    canopy_wall_backing (1x2 — Carved sandstone & gilded ledger backing strip with 2px
           wing-junction cast shadow sealing L-wing silk canopy joins against masonry walls)
    19.    awning_turquoise (2x1 — 3/4 turquoise & gold striped silk cloth window awning)
    20.    sandstone_gold_pillar (1x3 — Tall gold-banded carved sandstone pillar, 44px shaft, P10/C5)
    21.    terrace_stair (3x1 — Carved sandstone terrace entry steps with gold-capped balustrades & C6 overbite)
    22..24. plinth_sandstone_terrace_l, plinth_sandstone_terrace, plinth_sandstone_terrace_r
           (1x1 — Carved 3/4 sandstone terrace retaining plinths with sunlit coping, turquoise/gold
            ceramic relief band, 2px outer eave-inset end quoins & P8 dark ochre ground contact)

  4 Assembled Non-Boxy Gerudo Buildings (`tiledata/wild-frontier/buildings/gerudo/assembled/`):
    1. gerudo-palace-hall.png     (9x7, 144x112px) — Stepped Gerudo Citadel Palace Hall
    2. gerudo-bazaar-arcade.png   (7x6, 112x96px)  — L-Shaped Oasis Bazaar Silk-Canopy Colonnade
    3. gerudo-oasis-canteen.png   (6x6, 96x96px)   — Noble Canteen & Rooftop Pergola Desert Inn
    4. gerudo-sandstone-house.png (5x5, 80x80px)   — Terraced Sun-Baked Sandstone Dwelling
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
for _p in (OBJGEN_ROOT, BGEN_ROOT):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from objectgen_v2.palette import load_palette as load_ogv2_palette, verify_sprite  # noqa: E402
from building_gen.palette import load_palette as load_bgen_palette  # noqa: E402
from building_gen.gates import verify_parts_collection  # noqa: E402
from building_gen.assemble import _expand_macro, assemble_compound  # noqa: E402

PALETTE_PATH = OBJGEN_ROOT / "palettes" / "fable-city.json"
CHARSET_PATH = REPO_ROOT / "public" / "assets" / "generated" / "charsets" / "FantasyPeople1.png"
DESERT_SAND_TILE_PATH = REPO_ROOT / "tiledata" / "wild-frontier" / "terrain" / "coastal-sand-beach" / "m_255.png"

GERUDO_DIR = REPO_ROOT / "tiledata" / "wild-frontier" / "buildings" / "gerudo"
PARTS_DIR = GERUDO_DIR / "parts"
ASSEMBLED_DIR = GERUDO_DIR / "assembled"
MANIFEST_PATH = GERUDO_DIR / "manifest.json"

QA_SHEET_PATH = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "404f29b3a6136bda535a7d3105eccd57b210560a9a3ef0697abf9fa54f228d5a/"
    "antigravity-acp/brain/a0cc1e82-2945-48d4-9da3-6687ce538a38/"
    "scratch/wild_frontier_w4_vqa/w4_b3_gerudo_buildings_4x.png"
)

TILE = 16
Color = tuple[int, int, int, int]
Ramps = dict[str, list[Color]]
CLEAR: Color = (0, 0, 0, 0)


def load_ramps(path: Path = PALETTE_PATH) -> Ramps:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: Ramps = {}
    for name, hexes in raw.items():
        cols: list[Color] = []
        for h in hexes:
            rgb = (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))
            if rgb == (0, 0, 0):
                raise ValueError(f"Pure black #000000 forbidden in ramp {name}")
            cols.append((*rgb, 255))
        ramps[name] = cols
    return ramps


class PixCanvas:
    """Palette-locked binary-alpha pixel canvas."""

    def __init__(self, w: int, h: int, ramps: Ramps) -> None:
        self.w = w
        self.h = h
        self.R = ramps
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def c(self, ramp: str, idx: int) -> Color:
        arr = self.R[ramp]
        return arr[max(0, min(len(arr) - 1, idx))]

    def put(self, x: int, y: int, col: Color | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = CLEAR if col is None else col

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, col: Color | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.put(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: Color | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.put(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: Color | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.put(x, y, col)


# ---------------------------------------------------------------------------
# Shared Gerudo Sandstone, Terracotta-Ochre Adobe, Silk & Ogee Arch Primitives
# ---------------------------------------------------------------------------


def _paint_roof_sandstone_deck(cv: PixCanvas, x0: int, y0: int, x1: int, y1: int, seed: int = 0) -> None:
    """Recessed 3/4 sun-baked sandstone courtyard roof slab (staggered pavers, zero dark0 ink)."""
    for y in range(y0, y1 + 1):
        course = y // 4
        ry = y % 4
        shift = (course * 4 + seed * 2) % 8
        for x in range(x0, x1 + 1):
            rx = (x + shift) % 8
            hv = (x * 19 + y * 31 + seed * 13) & 0xFF
            if ry == 0:
                # Warm sandstone slab horizontal joint (never dark0!)
                col = cv.c("cedar", 3) if rx != 0 else cv.c("cha", 4)
            elif rx == 0:
                col = cv.c("cedar", 3)
            elif ry == 1 and rx in (1, 2, 3):
                col = cv.c("cream", 4) if hv % 5 != 0 else cv.c("cedar", 6)
            else:
                if hv % 11 == 0:
                    col = cv.c("cha", 6)
                elif hv % 7 == 0:
                    col = cv.c("cream", 3)
                else:
                    col = cv.c("cedar", 5)
            cv.put(x, y, col)


def _paint_sandstone_adobe_wall(
    cv: PixCanvas, x0: int, y0: int, x1: int, y1: int, seed: int = 0
) -> None:
    """Warm terracotta-ochre desert adobe & staggered dressed sandstone blocks (zero dark0 gridlines)."""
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
            is_top = y == cy
            is_joint_h = y == ry_end and y < y1
            for x in range(x0, x1 + 1):
                pos = (x + off + seed * 3) % 32
                acc = 0
                b_idx = 0
                in_bx = 0
                bw = widths[0]
                for wi, wv in enumerate(widths):
                    if pos < acc + wv:
                        b_idx = wi
                        in_bx = pos - acc
                        bw = wv
                        break
                    acc += wv
                is_joint_v = in_bx == bw - 1
                tone = (b_idx + c_idx * 2 + seed) % 4
                hv = (x * 17 + y * 29 + seed * 7) & 0xFF
                if is_joint_h or is_joint_v:
                    col = cv.c("cha", 4) if (x + y) % 3 != 0 else cv.c("cedar", 3)
                elif is_top:
                    col = cv.c("cream", 5) if tone == 0 else cv.c("cedar", 6)
                else:
                    if tone == 0:
                        col = cv.c("cedar", 5)
                    elif tone == 1:
                        col = cv.c("cha", 6)
                    elif tone == 2:
                        col = cv.c("aka", 6) if hv % 3 == 0 else cv.c("cedar", 5)
                    else:
                        col = cv.c("cream", 4) if in_bx == 0 else cv.c("cedar", 4)
                cv.put(x, y, col)
        cy = ry_end + 1
        c_idx += 1


def _paint_gerudo_frieze(cv: PixCanvas, x0: int, x1: int, y_top: int) -> None:
    """6px sculpted Gerudo under-cornice terracotta-ochre geometric diamond frieze & turquoise tile inlay."""
    # y_top + 0: deep cornice cast shadow
    # y_top + 1: warm terracotta shadow transition
    # y_top + 2..4: carved sandstone & gold diamond/chevron relief with turquoise glazed tiles
    # y_top + 5: lower sandstone stringcourse ledge
    for x in range(x0, x1 + 1):
        cv.put(x, y_top, cv.c("cha", 2))
        cv.put(x, y_top + 1, cv.c("rooftile", 3))
        mx = x % 4
        if mx == 0:
            cv.put(x, y_top + 2, cv.c("rooftile", 4))
            cv.put(x, y_top + 3, cv.c("teal", 4))
            cv.put(x, y_top + 4, cv.c("rooftile", 3))
        elif mx == 1:
            cv.put(x, y_top + 2, cv.c("cream", 5))
            cv.put(x, y_top + 3, cv.c("teal", 5) if (x // 4) % 2 == 0 else cv.c("yellow", 4))
            cv.put(x, y_top + 4, cv.c("cedar", 4))
        elif mx == 2:
            cv.put(x, y_top + 2, cv.c("yellow", 4) if (x // 4) % 2 == 1 else cv.c("cream", 5))
            cv.put(x, y_top + 3, cv.c("cream", 5))
            cv.put(x, y_top + 4, cv.c("cedar", 4))
        else:
            cv.put(x, y_top + 2, cv.c("rooftile", 4))
            cv.put(x, y_top + 3, cv.c("brick", 4))
            cv.put(x, y_top + 4, cv.c("cha", 3))
        cv.put(x, y_top + 5, cv.c("cream", 4) if mx in (1, 2) else cv.c("cedar", 5))


def _paint_dark_ochre_plinth(cv: PixCanvas, x0: int, x1: int, y_bot: int) -> None:
    """P8 grounded dark warm-ochre sandstone plinth (`y_bot-3 .. y_bot`, bottom-2px mean L ~ 28 <= 95)."""
    for x in range(x0, x1 + 1):
        joint = (x + 2) % 8 == 0
        cv.put(x, y_bot - 3, cv.c("cha", 5 if not joint else 3))
        cv.put(x, y_bot - 2, cv.c("cha", 3 if not joint else 2))
        cv.put(x, y_bot - 1, cv.c("cha", 1 if not joint else 0))
        cv.put(x, y_bot, cv.c("wood", 0) if x % 4 != 0 else cv.c("cha", 0))


def _paint_desert_lantern(cv: PixCanvas, cx: int, y_top: int) -> None:
    """Ornate brass-and-amber Gerudo wall lantern (`3x6px`)."""
    cv.put(cx, y_top, cv.c("yellow", 3))
    cv.hline(cx - 1, cx + 1, y_top + 1, cv.c("yellow", 4))
    cv.put(cx - 1, y_top + 2, cv.c("orange", 4))
    cv.put(cx, y_top + 2, cv.c("yellow", 5))
    cv.put(cx + 1, y_top + 2, cv.c("yellow", 4))
    cv.put(cx - 1, y_top + 3, cv.c("orange", 3))
    cv.put(cx, y_top + 3, cv.c("yellow", 4))
    cv.put(cx + 1, y_top + 3, cv.c("orange", 4))
    cv.hline(cx - 1, cx + 1, y_top + 4, cv.c("cha", 2))
    cv.put(cx, y_top + 5, cv.c("yellow", 3))


def _ogee_half_width(dy: int, arch_rise: int, half_w: int) -> int:
    """Pointed desert ogee arch half-width at `dy` pixels below apex (`0 <= dy <= arch_rise`)."""
    if dy >= arch_rise:
        return half_w
    t = dy / max(1.0, float(arch_rise))
    # Subtle S-curve ogee inflecting smoothly from pointed apex to full vertical jambs
    ogee = 0.5 - 0.5 * math.cos(math.pi * (t ** 0.78))
    return max(1, min(half_w, int(round(1.0 + (half_w - 1.0) * ogee))))


def _paint_hero_ogee_opening(
    cv: PixCanvas,
    cx_l: int,
    cx_r: int,
    y_apex: int,
    y_floor: int,
    half_w: int,
    arch_rise: int,
    *,
    gold_trim: bool = True,
) -> None:
    """Carve a clear dark interior pointed-ogee doorway opening (`>=20px wide x >=26px tall`) + stone jambs."""
    # 1) Outer carved sandstone & gold archivolt surround (3px thick around opening)
    for y in range(max(0, y_apex - 3), y_floor + 1):
        dy_outer = max(0, y - (y_apex - 3))
        hw_outer = _ogee_half_width(dy_outer, arch_rise + 3, half_w + 3)
        xl_o = cx_l - hw_outer + 1
        xr_o = cx_r + hw_outer - 1
        for x in range(xl_o, xr_o + 1):
            is_left = x <= cx_l
            if x in (xl_o, xl_o + 1):
                col = cv.c("yellow", 4) if (gold_trim and x == xl_o + 1 and y < y_apex + arch_rise) else cv.c("cream", 5)
            elif x in (xr_o, xr_o - 1):
                col = cv.c("yellow", 3) if (gold_trim and x == xr_o - 1 and y < y_apex + arch_rise) else cv.c("cedar", 4)
            else:
                col = cv.c("cream", 6 if is_left else 4)
            cv.put(x, y, col)

    # Gilded apex keystone finial
    if gold_trim and y_apex >= 2:
        cv.hline(cx_l, cx_r, y_apex - 3, cv.c("yellow", 5))
        cv.hline(cx_l - 1, cx_r + 1, y_apex - 2, cv.c("yellow", 4))
        cv.put(cx_l, y_apex - 2, cv.c("teal", 4))
        cv.put(cx_r, y_apex - 2, cv.c("teal", 5))

    # 2) Clear dark interior arch opening (cool shaded oasis sanctuary + subtle receding floor & distant lamp)
    for y in range(y_apex, y_floor + 1):
        dy = y - y_apex
        hw = _ogee_half_width(dy, arch_rise, half_w)
        xl = cx_l - hw + 1
        xr = cx_r + hw - 1
        for x in range(xl, xr + 1):
            # Inner 1px stone soffit thickness on left (top-left light catches inner right jamb slightly)
            if x == xl and y >= y_apex + 2:
                col = cv.c("cha", 1)
            elif x == xr and y >= y_apex + 3:
                col = cv.c("cha", 2)
            elif y >= y_floor - 3:
                # Receding shaded interior sandstone floor tiles just inside threshold
                checker = ((x // 3) + (y - (y_floor - 3))) % 2 == 0
                col = cv.c("cha", 1) if checker else cv.c("wood", 1)
            elif y < y_apex + 5:
                col = cv.c("ink", 0)
            else:
                # Deep dark interior (`L ~ 16..24`) with subtle warm depth gradient
                col = cv.c("ink", 0) if (y < y_floor - 9) else cv.c("darkwood", 1)
            cv.put(x, y, col)

    # Distant warm oasis lantern glow deep inside the dark archway (keeps opening unmistakably an interior!)
    mid_x = (cx_l + cx_r) // 2
    lamp_y = y_apex + arch_rise + 3
    if lamp_y < y_floor - 5:
        cv.put(mid_x, lamp_y, cv.c("orange", 3))
        cv.put(mid_x + 1, lamp_y, cv.c("yellow", 3))
        cv.put(mid_x, lamp_y + 1, cv.c("cha", 2))


# ---------------------------------------------------------------------------
# Parts 1..9: 3/4 Crenellated Sandstone Parapet `deck_9slice` + Turquoise Aqueduct
# ---------------------------------------------------------------------------


def _paint_north_parapet(cv: PixCanvas, x0: int, x1: int) -> None:
    """5px 3/4 north crenellated parapet (`y=0..5`) + 3px crisp inner drop shadow (`y=6..8`)."""
    for x in range(x0, x1 + 1):
        merlon = (x % 8) not in (0, 7)
        if merlon:
            cv.put(x, 0, cv.c("cha", 2))
            cv.put(x, 1, cv.c("cream", 6))
        else:
            # Crenel notch exposes sky at y=0 and dark parapet lip at y=1
            cv.put(x, 0, None)
            cv.put(x, 1, cv.c("cha", 2))
        # Sunlit 3/4 flat top thickness of north parapet wall (y=2..3)
        cv.put(x, 2, cv.c("cream", 6) if merlon else cv.c("cream", 5))
        cv.put(x, 3, cv.c("cream", 5) if (x % 4 != 2) else cv.c("yellow", 4))
        # Inner south-facing vertical wall thickness of north parapet (y=4..5)
        cv.put(x, 4, cv.c("cedar", 4))
        cv.put(x, 5, cv.c("teal", 3) if (x % 4 in (1, 2)) else cv.c("cha", 3))
        # 3px cast shadow from north parapet onto recessed sandstone roof deck (y=6..8)
        cv.put(x, 6, cv.c("cha", 2))
        cv.put(x, 7, cv.c("cedar", 2))
        cv.put(x, 8, cv.c("cedar", 3))


def _paint_south_parapet(cv: PixCanvas, x0: int, x1: int) -> None:
    """7px 3/4 south crenellated parapet (`y=9..15`): inner lip + sunlit 3px coping + carved cornice."""
    for x in range(x0, x1 + 1):
        merlon = (x % 8) not in (0, 7)
        # Inner deck-to-parapet shadow crease (y=8..9)
        cv.put(x, 8, cv.c("cedar", 3) if not merlon else cv.c("cha", 3))
        cv.put(x, 9, cv.c("cream", 6) if merlon else cv.c("cedar", 4))
        # Sunlit 3/4 top coping surface (y=10..11, 3px thick on merlons!)
        cv.put(x, 10, cv.c("cream", 6) if merlon else cv.c("cream", 5))
        cv.put(x, 11, cv.c("cream", 5) if (x % 8 != 3) else cv.c("cedar", 6))
        # Front vertical sandstone fascia with turquoise & gold desert inlay (y=12..13)
        cv.put(x, 12, cv.c("cedar", 5) if merlon else cv.c("cedar", 4))
        cv.put(x, 13, cv.c("teal", 4) if (x % 4 == 1) else (cv.c("yellow", 4) if (x % 4 == 2) else cv.c("rooftile", 4)))
        # Corbelled dentil cornice & under-lip shadow (y=14..15)
        cv.put(x, 14, cv.c("cedar", 3) if (x % 2 == 0) else cv.c("cha", 3))
        cv.put(x, 15, cv.c("cha", 2))


def _paint_west_parapet(cv: PixCanvas, y0: int, y1: int) -> None:
    """5px 3/4 west parapet (`x=0..4`) + 3px crisp inner drop shadow (`x=5..7`)."""
    for y in range(y0, y1 + 1):
        merlon = (y % 8) != 7
        cv.put(0, y, cv.c("cha", 2))
        cv.put(1, y, cv.c("cream", 6) if merlon else cv.c("cream", 4))
        cv.put(2, y, cv.c("cream", 5) if merlon else cv.c("cedar", 5))
        cv.put(3, y, cv.c("cedar", 6) if (y % 4 != 0) else cv.c("yellow", 4))
        # Inner east-facing vertical face of west parapet + 3px cast deck shadow
        cv.put(4, y, cv.c("cha", 3))
        if cv.get(5, y) != CLEAR:
            cv.put(5, y, cv.c("cha", 2))
            cv.put(6, y, cv.c("cedar", 2))
            cv.put(7, y, cv.c("cedar", 3))


def _paint_east_parapet(cv: PixCanvas, y0: int, y1: int) -> None:
    """6px 3/4 east parapet (`x=10..15`): sunlit inner west face (`x=10..11`) + coping + shaded east edge."""
    for y in range(y0, y1 + 1):
        merlon = (y % 8) != 7
        # Inner face of east parapet faces WEST toward top-left sun!
        cv.put(10, y, cv.c("cedar", 4))
        cv.put(11, y, cv.c("cream", 5) if merlon else cv.c("cedar", 5))
        # Flat top thickness of east parapet (`x=12..14`)
        cv.put(12, y, cv.c("cream", 5) if merlon else cv.c("cedar", 5))
        cv.put(13, y, cv.c("cedar", 6) if (y % 4 != 2) else cv.c("teal", 4))
        cv.put(14, y, cv.c("cedar", 4))
        # Shaded outer east vertical face
        cv.put(15, y, cv.c("cha", 2))


def _paint_corner_bastion_cap(cv: PixCanvas, x0: int, y0: int, shaded_east: bool = False) -> None:
    """6x6px raised Gerudo corner merlon pier with gold & turquoise cap inlay."""
    cv.rect(x0, y0, x0 + 5, y0 + 5, cv.c("cha", 2))
    cv.rect(x0 + 1, y0 + 1, x0 + 4, y0 + 4, cv.c("cream", 5 if shaded_east else 6))
    cv.hline(x0 + 1, x0 + 4, y0 + 4, cv.c("cedar", 4 if shaded_east else 5))
    cv.put(x0 + 2, y0 + 2, cv.c("yellow", 5))
    cv.put(x0 + 3, y0 + 2, cv.c("teal", 4))
    cv.put(x0 + 2, y0 + 3, cv.c("teal", 5))
    cv.put(x0 + 3, y0 + 3, cv.c("yellow", 4))


def build_parapet_nw(ramps: Ramps) -> Image.Image:
    cv = PixCanvas(16, 16, ramps)
    _paint_roof_sandstone_deck(cv, 0, 0, 15, 15, seed=0)
    _paint_north_parapet(cv, 0, 15)
    _paint_west_parapet(cv, 1, 15)
    _paint_corner_bastion_cap(cv, 0, 1, shaded_east=False)
    cv.put(0, 0, None)
    cv.put(1, 0, None)
    cv.put(0, 1, None)
    return cv.im


def build_parapet_n(ramps: Ramps) -> Image.Image:
    cv = PixCanvas(16, 16, ramps)
    _paint_roof_sandstone_deck(cv, 0, 0, 15, 15, seed=1)
    _paint_north_parapet(cv, 0, 15)
    return cv.im


def build_parapet_ne(ramps: Ramps) -> Image.Image:
    cv = PixCanvas(16, 16, ramps)
    _paint_roof_sandstone_deck(cv, 0, 0, 15, 15, seed=2)
    _paint_north_parapet(cv, 0, 15)
    _paint_east_parapet(cv, 1, 15)
    _paint_corner_bastion_cap(cv, 10, 1, shaded_east=True)
    cv.put(14, 0, None)
    cv.put(15, 0, None)
    cv.put(15, 1, None)
    return cv.im


def build_parapet_w(ramps: Ramps) -> Image.Image:
    cv = PixCanvas(16, 16, ramps)
    _paint_roof_sandstone_deck(cv, 0, 0, 15, 15, seed=3)
    _paint_west_parapet(cv, 0, 15)
    return cv.im


def build_aqueduct_deck_c(ramps: Ramps) -> Image.Image:
    """1x1 (16x16) recessed sandstone roof deck with turquoise tile-lined rooftop oasis water channel (P3)."""
    cv = PixCanvas(16, 16, ramps)
    _paint_roof_sandstone_deck(cv, 0, 0, 15, 15, seed=4)
    for x in range(16):
        # Raised north sandstone aqueduct curb (y=3..4)
        cv.put(x, 3, cv.c("cream", 5) if x % 8 != 0 else cv.c("cedar", 4))
        cv.put(x, 4, cv.c("teal", 2) if x % 2 == 0 else cv.c("teal", 3))
        # Flowing crystal turquoise oasis water channel (y=5..10)
        ripple1 = (x + 1) % 6 in (0, 1)
        ripple2 = (x + 4) % 6 in (0, 1)
        cv.put(x, 5, cv.c("teal", 3))
        cv.put(x, 6, cv.c("glass", 6) if ripple1 else cv.c("teal", 5))
        cv.put(x, 7, cv.c("teal", 5) if not ripple1 else cv.c("teal", 4))
        cv.put(x, 8, cv.c("teal", 4))
        cv.put(x, 9, cv.c("glass", 5) if ripple2 else cv.c("teal", 4))
        cv.put(x, 10, cv.c("teal", 3))
        # Glazed turquoise mosaic liner & south sandstone curb (y=11..12)
        cv.put(x, 11, cv.c("teal", 5) if x % 2 == 0 else cv.c("teal", 3))
        cv.put(x, 12, cv.c("cream", 5) if x % 8 != 4 else cv.c("cedar", 4))
        cv.put(x, 13, cv.c("cha", 3))
    return cv.im


def build_parapet_e(ramps: Ramps) -> Image.Image:
    cv = PixCanvas(16, 16, ramps)
    _paint_roof_sandstone_deck(cv, 0, 0, 15, 15, seed=5)
    _paint_east_parapet(cv, 0, 15)
    return cv.im


def build_parapet_sw(ramps: Ramps) -> Image.Image:
    cv = PixCanvas(16, 16, ramps)
    _paint_roof_sandstone_deck(cv, 0, 0, 15, 15, seed=6)
    _paint_west_parapet(cv, 0, 14)
    _paint_south_parapet(cv, 0, 15)
    _paint_corner_bastion_cap(cv, 0, 8, shaded_east=False)
    cv.hline(0, 5, 14, cv.c("cedar", 3))
    cv.hline(0, 5, 15, cv.c("cha", 2))
    return cv.im


def build_parapet_s(ramps: Ramps) -> Image.Image:
    cv = PixCanvas(16, 16, ramps)
    _paint_roof_sandstone_deck(cv, 0, 0, 15, 15, seed=7)
    _paint_south_parapet(cv, 0, 15)
    return cv.im


def build_parapet_se(ramps: Ramps) -> Image.Image:
    cv = PixCanvas(16, 16, ramps)
    _paint_roof_sandstone_deck(cv, 0, 0, 15, 15, seed=8)
    _paint_east_parapet(cv, 0, 14)
    _paint_south_parapet(cv, 0, 15)
    _paint_corner_bastion_cap(cv, 10, 8, shaded_east=True)
    cv.hline(10, 15, 14, cv.c("cha", 3))
    cv.hline(10, 15, 15, cv.c("cha", 1))
    return cv.im


# ---------------------------------------------------------------------------
# Parts 10..13: Terracotta-Ochre Sandstone/Adobe Walls & Mashrabiya Lattice Window
# ---------------------------------------------------------------------------


def build_wall_adobe_l(ramps: Ramps) -> Image.Image:
    """1x2 (16x32) left exterior sandstone/adobe wall with 2px west eave inset, quoins & P8 plinth."""
    cv = PixCanvas(16, 32, ramps)
    # x=0..1 stays transparent (2px exterior eave overhang)
    _paint_sandstone_adobe_wall(cv, 2, 6, 15, 27, seed=1)
    _paint_gerudo_frieze(cv, 2, 15, 0)
    # Sculpted sunlit west sandstone corner quoins (x=2..6)
    for y in range(6, 28):
        long_q = ((y - 6) // 4) % 2 == 0
        qw = 5 if long_q else 3
        cv.put(2, y, cv.c("cha", 3))
        for qx in range(3, 2 + qw + 1):
            if (y - 6) % 4 == 0:
                cv.put(qx, y, cv.c("cream", 6))
            elif (y - 6) % 4 == 3:
                cv.put(qx, y, cv.c("cedar", 3))
            else:
                cv.put(qx, y, cv.c("cream", 5) if qx == 3 else cv.c("cedar", 6))
    # Lower horizontal turquoise & gold desert wainscot band (y=24..25)
    for x in range(5, 16):
        cv.put(x, 24, cv.c("teal", 4) if x % 3 != 0 else cv.c("yellow", 4))
        cv.put(x, 25, cv.c("cha", 3))
    _paint_dark_ochre_plinth(cv, 2, 15, 31)
    return cv.im


def build_wall_adobe_mA(ramps: Ramps) -> Image.Image:
    """1x2 (16x32) 0-inset repeatable terracotta-ochre wall with geometric relief panel & turquoise trim."""
    cv = PixCanvas(16, 32, ramps)
    _paint_sandstone_adobe_wall(cv, 0, 6, 15, 27, seed=2)
    _paint_gerudo_frieze(cv, 0, 15, 0)
    # Recessed carved Gerudo diamond medallion relief panel (x=3..12, y=10..20)
    cv.rect(3, 10, 12, 20, cv.c("cha", 4))
    cv.rect(4, 11, 11, 19, cv.c("rooftile", 4))
    cv.hline(4, 11, 19, cv.c("cream", 5))
    cv.vline(11, 11, 19, cv.c("cedar", 6))
    # Gilded & turquoise desert diamond emblem centered at (7..8, 14..16)
    diamond = [
        (7, 13, cv.c("yellow", 4)), (8, 13, cv.c("yellow", 4)),
        (6, 14, cv.c("yellow", 5)), (7, 14, cv.c("teal", 5)), (8, 14, cv.c("teal", 4)), (9, 14, cv.c("yellow", 3)),
        (6, 15, cv.c("yellow", 4)), (7, 15, cv.c("teal", 4)), (8, 15, cv.c("teal", 3)), (9, 15, cv.c("yellow", 3)),
        (7, 16, cv.c("yellow", 3)), (8, 16, cv.c("yellow", 3)),
    ]
    for dx, dy, col in diamond:
        cv.put(dx, dy, col)
    # Lower horizontal turquoise & gold wainscot band (y=24..25, seamless across x=0..15)
    for x in range(16):
        cv.put(x, 24, cv.c("teal", 4) if x % 3 != 0 else cv.c("yellow", 4))
        cv.put(x, 25, cv.c("cha", 3))
    _paint_dark_ochre_plinth(cv, 0, 15, 31)
    return cv.im


def build_wall_adobe_mB(ramps: Ramps) -> Image.Image:
    """1x2 (16x32) 0-inset repeatable adobe wall with carved ogee lattice mashrabiya window & sill."""
    cv = PixCanvas(16, 32, ramps)
    _paint_sandstone_adobe_wall(cv, 0, 6, 15, 27, seed=5)
    _paint_gerudo_frieze(cv, 0, 15, 0)

    # Carved sandstone pointed-ogee window surround (x=2..13, y=7..21)
    for y in range(8, 22):
        dy = y - 8
        hw = _ogee_half_width(dy, 5, 6)
        xl, xr = 8 - hw, 7 + hw
        for x in range(xl, xr + 1):
            if x == xl or y == 8:
                cv.put(x, y, cv.c("cream", 6))
            elif x == xr:
                cv.put(x, y, cv.c("cedar", 4))
            else:
                # Dark shaded interior behind wooden mashrabiya lattice screen!
                lattice = ((x + y) % 2 == 0) and (y >= 11)
                if lattice:
                    cv.put(x, y, cv.c("cedar", 4) if x < 8 else cv.c("wood", 4))
                else:
                    glow = (6 <= x <= 9 and 15 <= y <= 19)
                    cv.put(x, y, cv.c("orange", 3) if glow else cv.c("cha", 0))
    # Warm golden lamp highlight & gold arch apex stud
    cv.put(7, 17, cv.c("yellow", 4))
    cv.put(8, 18, cv.c("orange", 4))
    cv.hline(7, 8, 7, cv.c("yellow", 5))
    # Turquoise spandrel dots at upper window corners
    cv.put(3, 9, cv.c("teal", 4))
    cv.put(12, 9, cv.c("teal", 4))

    # Projecting 3/4 carved sandstone & turquoise window sill + 2px cast shadow (y=21..23)
    cv.hline(1, 14, 21, cv.c("cream", 6))
    for x in range(2, 14):
        cv.put(x, 22, cv.c("teal", 4) if x % 2 == 0 else cv.c("cedar", 5))
    cv.hline(2, 14, 23, cv.c("cha", 2))

    for x in range(16):
        cv.put(x, 24, cv.c("teal", 4) if x % 3 != 0 else cv.c("yellow", 4))
        cv.put(x, 25, cv.c("cha", 3))
    _paint_dark_ochre_plinth(cv, 0, 15, 31)
    return cv.im


def build_wall_adobe_r(ramps: Ramps) -> Image.Image:
    """1x2 (16x32) right exterior sandstone/adobe wall with 2px east eave inset, shaded quoins & P8 plinth."""
    cv = PixCanvas(16, 32, ramps)
    # x=14..15 stays transparent (2px exterior eave overhang)
    _paint_sandstone_adobe_wall(cv, 0, 6, 13, 27, seed=7)
    _paint_gerudo_frieze(cv, 0, 13, 0)
    # East-shaded sandstone corner quoins (x=9..13)
    for y in range(6, 28):
        long_q = ((y - 6) // 4) % 2 == 0
        qw = 5 if long_q else 3
        for qx in range(13 - qw, 13):
            if (y - 6) % 4 == 0:
                cv.put(qx, y, cv.c("cream", 4))
            elif (y - 6) % 4 == 3:
                cv.put(qx, y, cv.c("cha", 3))
            else:
                cv.put(qx, y, cv.c("cedar", 4))
        cv.put(13, y, cv.c("cha", 2))
    for x in range(0, 13):
        cv.put(x, 24, cv.c("teal", 3) if x % 3 != 0 else cv.c("yellow", 3))
        cv.put(x, 25, cv.c("cha", 2))
    _paint_dark_ochre_plinth(cv, 0, 13, 31)
    return cv.im


# ---------------------------------------------------------------------------
# Parts 14..16: Monumental Gerudo Palace Portal, Ogee Portal & Bazaar Display Arch
# ---------------------------------------------------------------------------


def build_grand_portal_palace(ramps: Ramps) -> Image.Image:
    """5x3 (80x48) Gerudo Citadel palace portal: 26x34px ogee arch, twin fountain arches & crimson banners."""
    cv = PixCanvas(80, 48, ramps)
    _paint_sandstone_adobe_wall(cv, 0, 6, 79, 43, seed=4)
    _paint_gerudo_frieze(cv, 0, 79, 0)

    # Heavy dark warm-ochre sandstone plinths on flanking wings (`x=0..26` and `x=53..79`)
    _paint_dark_ochre_plinth(cv, 0, 26, 47)
    _paint_dark_ochre_plinth(cv, 53, 79, 47)

    # Turquoise mosaic spandrel field framing central royal portal (x=25..54, y=6..24)
    for y in range(6, 25):
        for x in range(25, 55):
            diag = (x + y) % 4
            if diag == 0:
                col = cv.c("yellow", 4)
            elif diag in (1, 2):
                col = cv.c("teal", 4 if (x - y) % 3 != 0 else 5)
            else:
                col = cv.c("teal", 2)
            cv.put(x, y, col)
    cv.vline(24, 6, 43, cv.c("yellow", 4))
    cv.vline(55, 6, 43, cv.c("yellow", 3))

    # Gilded Gerudo Sun-Crest Emblem crowning central portal apex (x=34..45, y=2..9)
    cv.rect(35, 3, 44, 8, cv.c("yellow", 4))
    cv.hline(37, 42, 2, cv.c("yellow", 5))
    cv.rect(37, 4, 42, 7, cv.c("teal", 4))
    cv.rect(39, 5, 40, 6, cv.c("yellow", 5))

    # Central Monumental Dark Interior Ogee Arch Opening: 26px wide (x=27..52) x 34px tall (y=11..44)!
    _paint_hero_ogee_opening(
        cv, cx_l=39, cx_r=40, y_apex=11, y_floor=44, half_w=13, arch_rise=13, gold_trim=True
    )

    # Warm sunlit sandstone threshold steps across central doorway (`x=27..52, y=45..47`) for C6 overbite!
    for x in range(27, 53):
        cv.put(x, 45, cv.c("cream", 5) if x % 6 != 0 else cv.c("cedar", 5))
        cv.put(x, 46, cv.c("cedar", 4))
        cv.put(x, 47, cv.c("cha", 4) if x % 6 != 0 else cv.c("cha", 3))

    # Twin Flanking Gold-Trimmed Ogee Fountain Arches (`cx=11..12` on left, `cx=67..68` on right)
    for f_l, f_r in ((10, 11), (68, 69)):
        # Gold-trimmed ogee niche (12px wide, y=13..38)
        for y in range(12, 39):
            dy = max(0, y - 12)
            hw = _ogee_half_width(dy, 7, 7)
            xl, xr = f_l - hw + 1, f_r + hw - 1
            for x in range(xl, xr + 1):
                if x == xl or x == xr or y == 12:
                    cv.put(x, y, cv.c("yellow", 4 if x <= f_l else 3))
                elif x in (xl + 1, xr - 1):
                    cv.put(x, y, cv.c("cream", 5 if x <= f_l else 4))
                else:
                    cv.put(x, y, cv.c("teal", 1) if y < 22 else cv.c("cha", 1))
        # Golden lion/lotus spout at y=18 pouring shimmering turquoise oasis water into 3/4 stone basin!
        cv.rect(f_l, 17, f_r, 18, cv.c("yellow", 5))
        for wy in range(19, 35):
            ripple = (wy % 3 == 0)
            cv.put(f_l, wy, cv.c("glass", 6) if ripple else cv.c("teal", 5))
            cv.put(f_r, wy, cv.c("teal", 4) if ripple else cv.c("glass", 5))
        # Carved 3/4 semicircular sandstone water basin at y=34..40 filled with turquoise water
        cv.hline(f_l - 5, f_r + 5, 34, cv.c("cream", 6))
        cv.hline(f_l - 4, f_r + 4, 35, cv.c("teal", 5))
        cv.hline(f_l - 4, f_r + 4, 36, cv.c("glass", 6))
        cv.hline(f_l - 5, f_r + 5, 37, cv.c("cream", 5))
        cv.hline(f_l - 5, f_r + 5, 38, cv.c("cedar", 4))
        cv.hline(f_l - 4, f_r + 4, 39, cv.c("cha", 3))
        cv.hline(f_l - 3, f_r + 3, 40, cv.c("cha", 2))

    # Hanging Crimson & Gold Royal Silk Banners (`x=19..23` and `x=56..60`, `y=9..39`)
    for bx0 in (19, 56):
        cv.hline(bx0 - 1, bx0 + 5, 8, cv.c("yellow", 5))
        for by in range(9, 37):
            tail_cut = by >= 34 and (by - 34) > min(2, abs((bx0 + 2) - (bx0 + 2)))
            for dx in range(5):
                if by >= 34 and dx in (0, 4) and by >= 35:
                    continue
                if by == 36 and dx != 2:
                    continue
                col = (
                    cv.c("yellow", 4)
                    if dx in (0, 4)
                    else (cv.c("red", 4) if dx == 1 else (cv.c("red", 3) if dx == 2 else cv.c("maple", 3)))
                )
                cv.put(bx0 + dx, by, col)
        # Gold Gerudo crest diamond woven onto crimson banner
        cv.put(bx0 + 2, 18, cv.c("yellow", 5))
        cv.hline(bx0 + 1, bx0 + 3, 19, cv.c("yellow", 4))
        cv.put(bx0 + 2, 19, cv.c("teal", 5))
        cv.hline(bx0 + 1, bx0 + 3, 20, cv.c("yellow", 4))
        cv.put(bx0 + 2, 21, cv.c("yellow", 3))
        # Golden tassel tip
        cv.put(bx0 + 2, 37, cv.c("yellow", 5))
        cv.put(bx0 + 2, 38, cv.c("yellow", 3))

    return cv.im


def build_ogee_portal_bay(ramps: Ramps) -> Image.Image:
    """3x2 (48x32) carved desert pointed-ogee sandstone portal (`22x27px` Hero-scale dark arch opening)."""
    cv = PixCanvas(48, 32, ramps)
    _paint_sandstone_adobe_wall(cv, 0, 5, 47, 27, seed=3)
    _paint_gerudo_frieze(cv, 0, 47, 0)

    # Flanking dark warm-ochre sandstone plinths (`x=0..12` and `x=35..47`, P8 grounded!)
    _paint_dark_ochre_plinth(cv, 0, 12, 31)
    _paint_dark_ochre_plinth(cv, 35, 47, 31)

    # Glazed turquoise mosaic spandrels around upper arch (x=10..37, y=4..14)
    for y in range(4, 15):
        for x in range(10, 38):
            cv.put(x, y, cv.c("teal", 4 if (x + y) % 2 == 0 else 3))
    cv.vline(9, 4, 27, cv.c("yellow", 4))
    cv.vline(38, 4, 27, cv.c("yellow", 3))

    # Clear Hero-scale dark interior pointed-ogee arch opening:
    # x = 13..34 (22px wide >= 20px!), y = 3..29 (27px tall >= 26px!)
    _paint_hero_ogee_opening(
        cv, cx_l=23, cx_r=24, y_apex=3, y_floor=29, half_w=11, arch_rise=10, gold_trim=True
    )

    # 2px warm sandstone threshold step (`x=13..34, y=30..31`) for P8 grounding & seamless C6 stair overbite
    for x in range(13, 35):
        cv.put(x, 30, cv.c("cedar", 4) if x % 5 != 0 else cv.c("cha", 4))
        cv.put(x, 31, cv.c("cha", 2) if x % 5 != 0 else cv.c("cha", 1))

    # Flanking carved sandstone pilasters & warm brass Gerudo wall lanterns
    _paint_desert_lantern(cv, 5, 11)
    _paint_desert_lantern(cv, 42, 11)
    return cv.im


def build_bazaar_display_bay(ramps: Ramps) -> Image.Image:
    """3x2 (48x32) oasis bazaar spice & silk display arches resting on dark warm-ochre sandstone plinths."""
    cv = PixCanvas(48, 32, ramps)
    # x=0 left 1px stays transparent so x=1 aligns 100% flush under silk_arcade_canopy (x=1..46)!
    _paint_sandstone_adobe_wall(cv, 1, 0, 47, 23, seed=6)
    cv.hline(1, 47, 0, cv.c("cha", 2))
    cv.hline(1, 47, 1, cv.c("cha", 3))
    cv.vline(1, 0, 27, cv.c("cha", 2))

    # Twin shaded bazaar display ogee arches (`x=4..22` and `x=25..44`, `y=3..23`)
    for al, ar in ((12, 13), (34, 35)):
        for y in range(3, 24):
            dy = y - 3
            hw = _ogee_half_width(dy, 7, 9)
            xl, xr = max(2, al - hw + 1), ar + hw - 1
            for x in range(xl, xr + 1):
                if x == xl or y == 3:
                    cv.put(x, y, cv.c("cream", 5))
                elif x == xr:
                    cv.put(x, y, cv.c("cedar", 4))
                else:
                    cv.put(x, y, cv.c("cha", 0) if y < 16 else cv.c("cha", 1))

    # Left Arch: 3/4 Top-Down Woven Baskets of Saffron, Crimson Spice & Turquoise Amphora
    # Counter top in 3/4 view (y=17..23)
    cv.rect(5, 18, 20, 20, cv.c("cedar", 5))
    cv.hline(5, 20, 21, cv.c("wood", 3))
    cv.rect(5, 22, 20, 23, cv.c("wood", 2))
    for bx, spice_ramp in ((7, "yellow"), (12, "red"), (17, "moss")):
        # Elliptical 3/4 basket rim + heaped aromatic spice dome
        cv.rect(bx - 1, 15, bx + 2, 17, cv.c("straw", 3))
        cv.hline(bx, bx + 1, 14, cv.c(spice_ramp, 5 if spice_ramp != "red" else 4))
        cv.hline(bx - 1, bx + 2, 15, cv.c(spice_ramp, 4 if spice_ramp != "red" else 3))
        cv.hline(bx - 1, bx + 2, 16, cv.c("straw", 4))
    # Glazed turquoise oasis jug beside baskets
    cv.rect(18, 12, 20, 16, cv.c("teal", 4))
    cv.put(19, 11, cv.c("yellow", 4))
    cv.put(18, 13, cv.c("teal", 5))

    # Right Arch: 3/4 Draped Crimson, Gold & Turquoise Gerudo Silk Cloth Bolts on Display Table
    cv.rect(27, 18, 42, 20, cv.c("cedar", 5))
    cv.rect(27, 21, 42, 23, cv.c("red", 3))
    cv.hline(27, 42, 23, cv.c("yellow", 4))  # gold carpet fringe
    # Upright & rolled 3/4 cylindrical silk bolts showing elliptical top ends!
    bolts = [
        (28, "red", 4, 3),
        (32, "yellow", 5, 3),
        (36, "teal", 5, 3),
        (40, "pink", 4, 2),
    ]
    for sx, sramp, hi, lo in bolts:
        cv.hline(sx, sx + 2, 11, cv.c("cream", 6))  # rolled cloth spiral top ellipse
        cv.rect(sx, 12, sx + 2, 18, cv.c(sramp, hi))
        cv.vline(sx + 2, 12, 18, cv.c(sramp, lo))
        cv.hline(sx, sx + 2, 15, cv.c("yellow", 4))

    # Walkable 3/4 Sandstone Colonnade Plinth Deck (`y=24..27`) + Solid 4px Dark Warm-Ochre Plinth (`y=28..31`)
    _paint_roof_sandstone_deck(cv, 1, 24, 47, 27, seed=2)
    cv.hline(1, 47, 24, cv.c("cream", 5))
    _paint_dark_ochre_plinth(cv, 1, 47, 31)
    return cv.im


# ---------------------------------------------------------------------------
# Parts 17..20: Striped Silk Canopy/Pergola, Turquoise Awning, Gold Pillar & Stairs
# ---------------------------------------------------------------------------


def build_silk_arcade_canopy(ramps: Ramps) -> Image.Image:
    """3x2 (48x32) 3/4 crimson, gold & turquoise striped silk canopy & rooftop shade pergola (`crown`)."""
    cv = PixCanvas(48, 32, ramps)

    # Top gilded cedar ridge beam with carved gold lotus finials (`x=1..46, y=2..4`)
    cv.rect(1, 2, 3, 5, cv.c("yellow", 5))
    cv.rect(44, 2, 46, 5, cv.c("yellow", 4))
    cv.hline(4, 43, 2, cv.c("yellow", 5))
    cv.hline(4, 43, 3, cv.c("cedar", 4))
    cv.hline(4, 43, 4, cv.c("wood", 2))

    # 3/4 Sloped Striped Silk Canopy (`y=5..26`): alternating Crimson (4px), Gold (2px), Turquoise (3px), Gold (1px)
    for y in range(5, 27):
        # Subtle 3/4 perspective flare from x=3..44 at top to x=1..46 at front eave
        flare = (y - 5) // 10
        xl = max(1, 3 - flare)
        xr = min(46, 44 + flare)
        sun_top = y < 14
        sag_wave = int(round(math.sin((y - 5) / 21.0 * math.pi) * 1.0))
        for x in range(xl, xr + 1):
            if x == xl:
                col = cv.c("yellow", 5 if sun_top else 4)
            elif x == xr:
                col = cv.c("yellow", 3)
            else:
                band = (x + sag_wave) % 10
                east_shade = 1 if x > 32 else 0
                if band in (0, 1, 2, 3):
                    # Rich Gerudo crimson silk stripe with woven sheen
                    idx = (4 if band in (1, 2) else 3) + (1 if (sun_top and band == 1) else 0) - east_shade
                    col = cv.c("red", max(1, min(5, idx))) if idx >= 2 else cv.c("maple", 2)
                elif band in (4, 5):
                    # Gleaming gold brocade stripe
                    idx = (5 if (sun_top and band == 4) else 4) - east_shade
                    col = cv.c("yellow", max(2, min(5, idx)))
                elif band in (6, 7, 8):
                    # Oasis turquoise silk accent stripe
                    idx = (5 if (sun_top and band == 7) else 4) - east_shade
                    col = cv.c("teal", max(2, min(5, idx)))
                else:
                    col = cv.c("yellow", 3 if not east_shade else 2)
            # Subtle pergola timber rafter rib shadow every 7px in Y
            if y in (11, 19) and x not in (xl, xr):
                if (x + sag_wave) % 10 in (0, 1, 2, 3):
                    col = cv.c("maple", 2)
            cv.put(x, y, col)

    # Front Gilded Eave Beam (`y=27..28`) + Scalloped Crimson/Gold Valance (`y=29..31`)
    # NOTE: y=31 is 100% opaque across x=2..45 so `sandstone_gold_pillar` at (0,3) & (2,3) anchors cleanly (C5)!
    cv.hline(1, 46, 27, cv.c("yellow", 5))
    cv.hline(1, 46, 28, cv.c("cedar", 3))
    for x in range(2, 46):
        scallop = (x % 6) in (1, 2, 3, 4)
        is_tassel = (x % 6) in (0, 5)
        cv.put(x, 29, cv.c("red", 4) if scallop else cv.c("maple", 2))
        cv.put(x, 30, cv.c("red", 3) if scallop else cv.c("yellow", 4))
        cv.put(x, 31, cv.c("yellow", 4) if scallop else (cv.c("yellow", 5) if is_tassel else cv.c("maple", 2)))
    return cv.im


def build_awning_turquoise(ramps: Ramps) -> Image.Image:
    """2x1 (32x16) 3/4 turquoise & gold striped silk cloth window awning (top 8px, keeping lower window clear!)."""
    cv = PixCanvas(32, 16, ramps)
    # Ledger bar at y=0
    cv.hline(1, 30, 0, cv.c("cedar", 3))
    # 3/4 sloped turquoise, cream & gold silk stripes (y=1..5)
    for y in range(1, 6):
        xl = 2 if y < 3 else 1
        xr = 29 if y < 3 else 30
        for x in range(xl, xr + 1):
            band = x % 6
            if band in (0, 1, 2):
                col = cv.c("teal", 5 if (y <= 3 and band == 1) else (4 if y <= 4 else 3))
            elif band == 3:
                col = cv.c("yellow", 5 if y <= 3 else 4)
            else:
                col = cv.c("cream", 6 if y <= 3 else 5)
            cv.put(x, y, col)
    # Scalloped golden fringe valance at y=6..7 + carved sandstone brackets at ends (y=7..9)
    for x in range(1, 31):
        scallop = (x % 4) in (1, 2)
        cv.put(x, 6, cv.c("teal", 3) if scallop else cv.c("yellow", 4))
        if scallop or x in (1, 2, 29, 30):
            cv.put(x, 7, cv.c("yellow", 4) if scallop else cv.c("cedar", 3))
    # Small side corbel brackets leaving center x=4..27 y=8..15 100% transparent for mashrabiya window!
    cv.rect(2, 8, 3, 10, cv.c("cedar", 3))
    cv.rect(28, 8, 29, 10, cv.c("cha", 2))
    return cv.im


def build_sandstone_gold_pillar(ramps: Ramps) -> Image.Image:
    """1x3 (16x48) tall gold-banded sandstone pillar (`ly=0..43` = 44px unbroken shaft >= 38px, P10 & C5)."""
    cv = PixCanvas(16, 48, ramps)
    # Flared carved lotus/palm sandstone & gold capital (`y=0..5`) touching overhead canopy at y=-1!
    cv.hline(3, 12, 0, cv.c("yellow", 4))
    cv.hline(3, 12, 1, cv.c("cream", 6))
    cv.hline(4, 11, 2, cv.c("yellow", 5))
    cv.put(7, 2, cv.c("teal", 4))
    cv.put(8, 2, cv.c("teal", 5))
    cv.hline(4, 11, 3, cv.c("cedar", 5))
    cv.hline(5, 10, 4, cv.c("yellow", 4))
    cv.hline(5, 10, 5, cv.c("cha", 3))

    # Cylindrical 3/4 top-left-lit sandstone shaft (`x=5..10, y=6..38`) with hammered gold collar bands
    gold_bands = {13, 14, 23, 24, 33, 34}
    for y in range(6, 39):
        if y in gold_bands:
            top_ring = y in (13, 23, 33)
            cols = [
                cv.c("yellow", 3),
                cv.c("yellow", 5 if top_ring else 4),
                cv.c("yellow", 5),
                cv.c("yellow", 4),
                cv.c("yellow", 3),
                cv.c("yellow", 2),
            ]
            for dx, col in enumerate(cols):
                cv.put(5 + dx, y, col)
            if y == 23:
                cv.put(7, y, cv.c("teal", 5))
                cv.put(8, y, cv.c("teal", 4))
        else:
            joint = (y % 8 == 0)
            cols = [
                cv.c("cedar", 4),
                cv.c("cream", 6 if not joint else 4),
                cv.c("cream", 5 if not joint else 4),
                cv.c("cedar", 5 if not joint else 3),
                cv.c("cha", 5 if not joint else 3),
                cv.c("cha", 2),
            ]
            for dx, col in enumerate(cols):
                cv.put(5 + dx, y, col)

    # Flared gold-trimmed sandstone base torus & square pedestal (`y=39..43`) resting on y=44 plinth!
    cv.hline(4, 11, 39, cv.c("yellow", 4))
    cv.hline(4, 11, 40, cv.c("cream", 5))
    cv.hline(3, 12, 41, cv.c("cedar", 5))
    cv.hline(3, 12, 42, cv.c("cedar", 4))
    cv.hline(3, 12, 43, cv.c("cha", 3))
    return cv.im


def build_terrace_stair(ramps: Ramps) -> Image.Image:
    """3x1 (48x16) carved sandstone terrace steps with gold-capped cheek walls & C6 threshold overbite (P8)."""
    cv = PixCanvas(48, 16, ramps)
    # 4 broad 3/4 sandstone treads (`x=11..36`, 4px per step: y=0..3, 4..7, 8..11, 12..15)
    # Top tread y=0..2 is bright warm sandstone (`L ~ 180`) welding directly into doorway threshold (C6)!
    steps = [
        (0, 3, ("cream", 6), ("cream", 5), ("cedar", 4)),
        (4, 7, ("cream", 5), ("cedar", 6), ("cedar", 3)),
        (8, 11, ("cream", 5), ("cedar", 5), ("cha", 4)),
        (12, 15, ("cedar", 5), ("cedar", 4), ("cha", 1)),
    ]
    for y0, y1, top_c, mid_c, ris_c in steps:
        for x in range(11, 37):
            joint = (x % 7 == 0)
            cv.put(x, y0, cv.c(*top_c) if not joint else cv.c("cedar", 4))
            cv.put(x, y0 + 1, cv.c(*mid_c) if not joint else cv.c("cedar", 3))
            cv.put(x, y0 + 2, cv.c(*mid_c))
            cv.put(x, y1, cv.c(*ris_c))
        # Subtle step shadow from left cheek wall onto left 2px of treads
        cv.put(11, y0 + 1, cv.c("cedar", 3))
        cv.put(12, y0 + 1, cv.c("cedar", 4))
    # Crisp dark warm-ochre ground contact line at bottom riser y=15 (ensures P8 botLum <= 70 <= 95!)
    for x in range(11, 37):
        cv.put(x, 14, cv.c("cha", 2))
        cv.put(x, 15, cv.c("cha", 0) if x % 3 != 0 else cv.c("wood", 0))

    # Flanking carved sandstone cheek-walls / stepped balustrades (`x=6..10` and `x=37..41`)
    for bx0, sunlit in ((6, True), (37, False)):
        for y in range(0, 16):
            if y < 2:
                col = cv.c("cream", 6 if sunlit else 5)
            elif y >= 13:
                col = cv.c("cha", 2 if y == 13 else (1 if y == 14 else 0))
            else:
                col = cv.c("cream", 5) if sunlit else cv.c("cedar", 4)
            for dx in range(5):
                if dx == 0:
                    c_px = cv.c("cha", 3) if not sunlit else col
                elif dx == 4:
                    c_px = cv.c("cha", 2)
                else:
                    c_px = col
                cv.put(bx0 + dx, y, c_px)
        # Gilded Gerudo front pier finial & turquoise jewel inlay at y=8..11
        cv.rect(bx0 + 1, 8, bx0 + 3, 10, cv.c("yellow", 5 if sunlit else 4))
        cv.put(bx0 + 2, 9, cv.c("teal", 4))
    return cv.im


def build_canopy_wall_backing(ramps: Ramps) -> Image.Image:
    """1x2 (16x32) sandstone ledger & 2px cast-shadow backing sealing L-wing silk canopy into East masonry wall."""
    cv = PixCanvas(16, 32, ramps)
    # y=0..1 stays transparent to match silk_arcade_canopy's open sky top above ridge beam (y=2..31 = 30px)
    _paint_sandstone_adobe_wall(cv, 8, 5, 13, 26, seed=8)
    # Carved gilded cedar & sandstone ridge-corbel bracket (y=2..4)
    cv.hline(8, 14, 2, cv.c("yellow", 4))
    cv.hline(8, 14, 3, cv.c("cedar", 4))
    cv.hline(8, 14, 4, cv.c("wood", 2))
    # Gilded vertical flashing strip & turquoise ceramic studs along canopy-to-wall ledger (x=13, y=5..26)
    for y in range(5, 27):
        cv.put(13, y, cv.c("teal", 4) if y in (10, 18) else cv.c("yellow", 3))
    # Front eave beam corbel & shaded valance return (y=27..31)
    cv.hline(8, 14, 27, cv.c("yellow", 4))
    cv.hline(8, 14, 28, cv.c("cedar", 3))
    cv.hline(8, 12, 29, cv.c("maple", 2))
    cv.hline(8, 12, 30, cv.c("red", 3))
    cv.hline(8, 12, 31, cv.c("yellow", 3))
    for y in range(29, 32):
        cv.put(13, y, cv.c("cedar", 3))
    # Crisp 2px vertical wing-junction cast shadow (`x=14..15`, `y=2..31`) flush against col 3 wall (`x=48`)
    for y in range(2, 32):
        cv.put(14, y, cv.c("cha", 2))
        cv.put(15, y, cv.c("cha", 1))
    return cv.im


def _paint_sandstone_terrace_plinth_core(cv: PixCanvas, x0: int, x1: int, seed: int = 9) -> None:
    """Shared 3/4 sandstone terrace retaining plinth matching `terrace_stair` coping, relief & P8 dark base."""
    _paint_sandstone_adobe_wall(cv, x0, 3, x1, 11, seed=seed)
    for x in range(x0, x1 + 1):
        joint = (x + seed) % 8 == 0
        # 2px sunlit 3/4 sandstone terrace coping matching terrace_stair cheek coping (`y=0..1`)
        cv.put(x, 0, cv.c("cream", 6) if not joint else cv.c("cedar", 5))
        cv.put(x, 1, cv.c("cream", 5) if not joint else cv.c("cedar", 4))
        # Crisp 1px coping overhang reveal shadow (`y=2`)
        cv.put(x, 2, cv.c("cha", 3) if (x % 2 == 0) else cv.c("cedar", 3))
        # Sculpted turquoise & gold desert ceramic relief band (`y=8..9`, aligning with stair finial inlay)
        cv.put(x, 8, cv.c("teal", 4) if (x % 3 != 0) else cv.c("yellow", 4))
        cv.put(x, 9, cv.c("cha", 3))
    _paint_dark_ochre_plinth(cv, x0, x1, 15)


def build_plinth_sandstone_terrace_l(ramps: Ramps) -> Image.Image:
    """1x1 (16x16) left sandstone terrace retaining plinth with 2px west eave inset, quoins & P8 base."""
    cv = PixCanvas(16, 16, ramps)
    _paint_sandstone_terrace_plinth_core(cv, 2, 15, seed=8)
    # Sunlit west sandstone corner quoins (`x=2..6`) matching `wall_adobe_l`
    for y in range(0, 12):
        cv.put(2, y, cv.c("cha", 3))
    for y in range(3, 12):
        qw = 4 if ((y - 3) // 3) % 2 == 0 else 2
        for qx in range(3, 3 + qw):
            cv.put(qx, y, cv.c("cream", 6) if y in (3, 7) else cv.c("cream", 5))
    return cv.im


def build_plinth_sandstone_terrace(ramps: Ramps) -> Image.Image:
    """1x1 (16x16) 0-inset repeatable sandstone terrace retaining plinth matching `terrace_stair` (P3/P8)."""
    cv = PixCanvas(16, 16, ramps)
    _paint_sandstone_terrace_plinth_core(cv, 0, 15, seed=9)
    return cv.im


def build_plinth_sandstone_terrace_r(ramps: Ramps) -> Image.Image:
    """1x1 (16x16) right sandstone terrace retaining plinth with 2px east eave inset, shaded quoins & P8 base."""
    cv = PixCanvas(16, 16, ramps)
    _paint_sandstone_terrace_plinth_core(cv, 0, 13, seed=10)
    # Shaded east sandstone corner quoins (`x=9..13`) matching `wall_adobe_r`
    cv.put(11, 0, cv.c("cream", 5))
    cv.put(12, 0, cv.c("cream", 5))
    cv.put(11, 1, cv.c("cedar", 5))
    cv.put(12, 1, cv.c("cedar", 5))
    for y in range(3, 12):
        qw = 4 if ((y - 3) // 3) % 2 == 0 else 2
        for qx in range(13 - qw, 13):
            cv.put(qx, y, cv.c("cream", 4) if y in (3, 7) else cv.c("cedar", 4))
    for y in range(0, 12):
        cv.put(13, y, cv.c("cha", 2))
    return cv.im


# ---------------------------------------------------------------------------
# 24 Modular Part Registry & 4 Non-Boxy Gerudo Building Blueprints
# ---------------------------------------------------------------------------


PART_SPECS: list[dict[str, Any]] = [
    {
        "id": "parapet_nw",
        "role": "deck_corner",
        "w": 1,
        "h": 1,
        "fn": build_parapet_nw,
        "description": "3/4 crenellated sandstone parapet NW corner turret (5px sunlit rim + inner deck shadow)",
    },
    {
        "id": "parapet_n",
        "role": "deck_edge",
        "w": 1,
        "h": 1,
        "fn": build_parapet_n,
        "description": "3/4 crenellated north sandstone parapet (5px wall + 3px inner deck shadow + turquoise inlay)",
    },
    {
        "id": "parapet_ne",
        "role": "deck_corner",
        "w": 1,
        "h": 1,
        "fn": build_parapet_ne,
        "description": "3/4 crenellated sandstone parapet NE corner turret",
    },
    {
        "id": "parapet_w",
        "role": "deck_edge",
        "w": 1,
        "h": 1,
        "fn": build_parapet_w,
        "description": "3/4 sunlit west sandstone parapet (5px top thickness + 3px inner deck shadow)",
    },
    {
        "id": "aqueduct_deck_c",
        "role": "deck_fill",
        "w": 1,
        "h": 1,
        "fn": build_aqueduct_deck_c,
        "description": "Recessed 3/4 sandstone roof deck with turquoise tile-lined oasis water channel (P3)",
    },
    {
        "id": "parapet_e",
        "role": "deck_edge",
        "w": 1,
        "h": 1,
        "fn": build_parapet_e,
        "description": "3/4 east sandstone parapet (sunlit inner west face + coping + shaded outer face)",
    },
    {
        "id": "parapet_sw",
        "role": "deck_corner",
        "w": 1,
        "h": 1,
        "fn": build_parapet_sw,
        "description": "3/4 SW corner merlon pier & overhanging cornice bevel",
    },
    {
        "id": "parapet_s",
        "role": "deck_edge",
        "w": 1,
        "h": 1,
        "fn": build_parapet_s,
        "description": "3/4 south crenellated parapet coping + turquoise/gold relief frieze + corbelled cornice (7px rim)",
    },
    {
        "id": "parapet_se",
        "role": "deck_corner",
        "w": 1,
        "h": 1,
        "fn": build_parapet_se,
        "description": "3/4 SE corner merlon pier & shaded cornice bevel",
    },
    {
        "id": "wall_adobe_l",
        "role": "wall_left",
        "w": 1,
        "h": 2,
        "grounded": True,
        "fn": build_wall_adobe_l,
        "description": "Left terracotta-ochre adobe wall with 2px west eave inset, sandstone quoins & P8 dark ochre plinth",
    },
    {
        "id": "wall_adobe_mA",
        "role": "wall_mid",
        "w": 1,
        "h": 2,
        "grounded": True,
        "fn": build_wall_adobe_mA,
        "description": "0-inset terracotta-ochre adobe wall with geometric Gerudo diamond relief frieze & turquoise trim",
    },
    {
        "id": "wall_adobe_mB",
        "role": "wall_mid",
        "w": 1,
        "h": 2,
        "grounded": True,
        "fn": build_wall_adobe_mB,
        "description": "0-inset terracotta-ochre adobe wall with carved ogee lattice mashrabiya window & warm lantern glow",
    },
    {
        "id": "wall_adobe_r",
        "role": "wall_right",
        "w": 1,
        "h": 2,
        "grounded": True,
        "fn": build_wall_adobe_r,
        "description": "Right terracotta-ochre adobe wall with 2px east eave inset, shaded quoins & P8 dark ochre plinth",
    },
    {
        "id": "grand_portal_palace",
        "role": "grand_portal",
        "w": 5,
        "h": 3,
        "grounded": True,
        "fn": build_grand_portal_palace,
        "description": "Ornate Gerudo Citadel palace doorway portal (26x34px Hero arch, twin fountain arches & crimson banners)",
    },
    {
        "id": "ogee_portal_bay",
        "role": "portal",
        "w": 3,
        "h": 2,
        "grounded": True,
        "fn": build_ogee_portal_bay,
        "description": "Carved desert pointed-ogee sandstone portal (22x27px Hero arch, gold keystone, turquoise spandrels & lanterns)",
    },
    {
        "id": "bazaar_display_bay",
        "role": "arcade_bay",
        "w": 3,
        "h": 2,
        "grounded": True,
        "fn": build_bazaar_display_bay,
        "description": "Bustling bazaar spice & silk-cloth display ogee arches resting on dark warm-ochre sandstone plinths",
    },
    {
        "id": "silk_arcade_canopy",
        "role": "crown",
        "w": 3,
        "h": 2,
        "fn": build_silk_arcade_canopy,
        "description": "3/4 vibrant crimson, gold & turquoise striped silk bazaar arcade canopy & rooftop shade pergola",
    },
    {
        "id": "canopy_wall_backing",
        "role": "prop_addon",
        "w": 1,
        "h": 2,
        "fn": build_canopy_wall_backing,
        "description": "Carved sandstone ledger & 2px wing-junction cast shadow sealing L-wing silk canopy into East wall",
    },
    {
        "id": "awning_turquoise",
        "role": "prop_addon",
        "w": 2,
        "h": 1,
        "fn": build_awning_turquoise,
        "description": "3/4 turquoise & gold striped silk cloth window awning with sandstone corbel brackets",
    },
    {
        "id": "sandstone_gold_pillar",
        "role": "porch_column",
        "w": 1,
        "h": 3,
        "fn": build_sandstone_gold_pillar,
        "description": "Tall gold-banded carved sandstone colonnade pillar (44px continuous shaft, P10/C5)",
    },
    {
        "id": "terrace_stair",
        "role": "terrace_stair",
        "w": 3,
        "h": 1,
        "grounded": True,
        "fn": build_terrace_stair,
        "description": "Carved sandstone terrace entry steps with gold-capped balustrades & C6 threshold overbite",
    },
    {
        "id": "plinth_sandstone_terrace_l",
        "role": "band_left",
        "w": 1,
        "h": 1,
        "grounded": True,
        "fn": build_plinth_sandstone_terrace_l,
        "description": "Left 3/4 sandstone terrace retaining plinth with 2px west eave inset, sunlit quoins & P8 dark base",
    },
    {
        "id": "plinth_sandstone_terrace",
        "role": "band_mid",
        "w": 1,
        "h": 1,
        "grounded": True,
        "fn": build_plinth_sandstone_terrace,
        "description": "0-inset repeatable 3/4 sandstone terrace retaining plinth matching terrace_stair coping & P8 dark base",
    },
    {
        "id": "plinth_sandstone_terrace_r",
        "role": "band_right",
        "w": 1,
        "h": 1,
        "grounded": True,
        "fn": build_plinth_sandstone_terrace_r,
        "description": "Right 3/4 sandstone terrace retaining plinth with 2px east eave inset, shaded quoins & P8 dark base",
    },
]


def _parapet_9slice_macro(x: int, y: int, w: int, h: int) -> dict[str, Any]:
    return {
        "macro": "deck_9slice",
        "x": x,
        "y": y,
        "w": w,
        "h": h,
        "nw": "parapet_nw",
        "n": "parapet_n",
        "ne": "parapet_ne",
        "w_edge": "parapet_w",
        "center": "aqueduct_deck_c",
        "e_edge": "parapet_e",
        "sw": "parapet_sw",
        "s": "parapet_s",
        "se": "parapet_se",
    }


BUILDING_SPECS: list[dict[str, Any]] = [
    {
        "id": "gerudo-palace-hall",
        "name": "Gerudo Citadel Palace Hall",
        "label": "겔드 성채 왕궁 대회당 (9×7)",
        "topology": "terrace_acropolis",
        "tier": "medium",
        "w": 9,
        "h": 7,
        "door": {"dx": 4, "dy": 5, "w": 1, "h": 1},
        "tags": ["gerudo", "desert", "palace", "citadel", "sandstone", "aqueduct", "landmark", "building"],
        "stamps": [
            # Flanking West & East recessed courtyard aqueduct wings (y=1..5, leaving (0..1,0) & (7..8,0) sky!)
            _parapet_9slice_macro(x=0, y=1, w=3, h=3),
            _parapet_9slice_macro(x=6, y=1, w=3, h=3),
            {"part": "wall_adobe_l", "x": 0, "y": 4},
            {"part": "wall_adobe_mB", "x": 1, "y": 4},
            {"part": "wall_adobe_mA", "x": 2, "y": 4},
            {"part": "wall_adobe_mA", "x": 6, "y": 4},
            {"part": "wall_adobe_mB", "x": 7, "y": 4},
            {"part": "wall_adobe_r", "x": 8, "y": 4},
            # Raised Central Gilded Parapet Citadel Pavilion (x=2..6, y=0..5) + rooftop silk crown & aqueduct
            _parapet_9slice_macro(x=2, y=0, w=5, h=3),
            {"part": "silk_arcade_canopy", "x": 3, "y": 0},
            {"part": "grand_portal_palace", "x": 2, "y": 3},
            # Full-width sandstone acropolis terrace podium across (0..8, 6) down to y=111 + central entry steps!
            {"part": "plinth_sandstone_terrace_l", "x": 0, "y": 6},
            {"part": "plinth_sandstone_terrace", "x": 1, "y": 6},
            {"part": "plinth_sandstone_terrace", "x": 2, "y": 6},
            {"part": "plinth_sandstone_terrace", "x": 3, "y": 6},
            {"part": "plinth_sandstone_terrace", "x": 5, "y": 6},
            {"part": "plinth_sandstone_terrace", "x": 6, "y": 6},
            {"part": "plinth_sandstone_terrace", "x": 7, "y": 6},
            {"part": "plinth_sandstone_terrace_r", "x": 8, "y": 6},
            {"part": "terrace_stair", "x": 3, "y": 6},
        ],
    },
    {
        "id": "gerudo-bazaar-arcade",
        "name": "Gerudo Oasis Bazaar Arcade",
        "label": "겔드 오아시스 비단 회랑 시장 (7×6)",
        "topology": "arcade_hall",
        "tier": "medium",
        "w": 7,
        "h": 6,
        "door": {"dx": 4, "dy": 4, "w": 1, "h": 1},
        "tags": ["gerudo", "desert", "bazaar", "market", "arcade", "silk-canopy", "sandstone", "building"],
        "stamps": [
            # East Market Hall Wing (x=3..6, y=0..4) with turquoise rooftop aqueduct & wide 22x27px market portal
            _parapet_9slice_macro(x=3, y=0, w=4, h=3),
            {"part": "ogee_portal_bay", "x": 3, "y": 3},
            {"part": "wall_adobe_r", "x": 6, "y": 3},
            # Ground East Market Hall Wing & ogee portal across (3..6, 5) down to y=95 + central terrace steps!
            {"part": "plinth_sandstone_terrace", "x": 3, "y": 5},
            {"part": "plinth_sandstone_terrace", "x": 5, "y": 5},
            {"part": "plinth_sandstone_terrace_r", "x": 6, "y": 5},
            {"part": "terrace_stair", "x": 3, "y": 5},
            # West Advancing L-Shaped Shaded Crimson-and-Gold Silk Canopy Arcade (x=0..2, y=1..5; (0..2,0) open sky!)
            {"part": "wall_adobe_l", "x": 0, "y": 3},
            {"part": "wall_adobe_mA", "x": 1, "y": 3},
            {"part": "wall_adobe_mA", "x": 2, "y": 3},
            {"part": "bazaar_display_bay", "x": 0, "y": 4},
            # Opaque sandstone ledger & 2px cast-shadow backing at (2,1) seals x=45..47, y=18..47 into East wing!
            {"part": "canopy_wall_backing", "x": 2, "y": 1},
            {"part": "silk_arcade_canopy", "x": 0, "y": 1},
            # Tall gold-banded sandstone pillars (1x3 at y=3..5) anchored under canopy (y=2) & on plinths (y=5)!
            {"part": "sandstone_gold_pillar", "x": 0, "y": 3},
            {"part": "sandstone_gold_pillar", "x": 2, "y": 3},
        ],
    },
    {
        "id": "gerudo-oasis-canteen",
        "name": "Gerudo Oasis Noble Canteen & Inn",
        "label": "겔드 오아시스 노블 캔틴 여관 (6×6)",
        "topology": "canopy_annex",
        "tier": "small",
        "w": 6,
        "h": 6,
        "door": {"dx": 2, "dy": 4, "w": 1, "h": 1},
        "tags": ["gerudo", "desert", "canteen", "inn", "tavern", "pergola", "oasis", "building"],
        "stamps": [
            # East stepped lower parapet roof deck (x=3..5, y=1..2, leaving (4,0) & (5,0) open sky!)
            _parapet_9slice_macro(x=3, y=1, w=3, h=2),
            # West raised flat roof deck with turquoise aqueduct (x=0..3, y=0..2) + rooftop silk shade pergola!
            _parapet_9slice_macro(x=0, y=0, w=4, h=3),
            {"part": "silk_arcade_canopy", "x": 0, "y": 0},
            # Ground-floor terracotta-ochre adobe walls, lattice mashrabiya window & wide 22x27px arched doorway
            {"part": "wall_adobe_l", "x": 0, "y": 3},
            {"part": "ogee_portal_bay", "x": 1, "y": 3},
            {"part": "wall_adobe_mB", "x": 4, "y": 3},
            {"part": "wall_adobe_r", "x": 5, "y": 3},
            {"part": "awning_turquoise", "x": 4, "y": 3},
            # Full-width sandstone terrace plinth across (0..5, 5) down to y=95 + entry steps at (1..3, 5)!
            {"part": "plinth_sandstone_terrace_l", "x": 0, "y": 5},
            {"part": "plinth_sandstone_terrace", "x": 1, "y": 5},
            {"part": "plinth_sandstone_terrace", "x": 3, "y": 5},
            {"part": "plinth_sandstone_terrace", "x": 4, "y": 5},
            {"part": "plinth_sandstone_terrace_r", "x": 5, "y": 5},
            {"part": "terrace_stair", "x": 1, "y": 5},
        ],
    },
    {
        "id": "gerudo-sandstone-house",
        "name": "Gerudo Terraced Sandstone House",
        "label": "겔드 계단식 사암 테라스 민가 (5×5)",
        "topology": "cruciform_portico",
        "tier": "small",
        "w": 5,
        "h": 5,
        "door": {"dx": 3, "dy": 3, "w": 1, "h": 1},
        "tags": ["gerudo", "desert", "house", "dwelling", "sandstone", "adobe", "building"],
        "stamps": [
            # West stepped lower parapet terrace wing (x=0..1, y=1..4; (0,0) & (1,0) open sky!)
            _parapet_9slice_macro(x=0, y=1, w=2, h=2),
            {"part": "wall_adobe_l", "x": 0, "y": 3},
            {"part": "wall_adobe_mB", "x": 1, "y": 3},
            {"part": "awning_turquoise", "x": 0, "y": 3},
            # East raised parapet cornice wing (x=2..4, y=0..4) with carved sandstone ogee doorway & step!
            _parapet_9slice_macro(x=2, y=0, w=3, h=2),
            {"part": "ogee_portal_bay", "x": 2, "y": 2},
            # Ground ogee_portal_bay flanks cleanly across (2, 4) & out to x=77 at (4, 4) behind terrace_stair!
            {"part": "plinth_sandstone_terrace", "x": 2, "y": 4},
            {"part": "plinth_sandstone_terrace_r", "x": 4, "y": 4},
            {"part": "terrace_stair", "x": 2, "y": 4},
        ],
    },
]


# ---------------------------------------------------------------------------
# 16x16 Tile-Hash Deduplication Analyzer & 4x Visual QA Sheet Renderer
# ---------------------------------------------------------------------------


def extract_parts_used(bspec: dict[str, Any]) -> list[str]:
    expanded: list[dict[str, Any]] = []
    for op in bspec["stamps"]:
        expanded.extend(_expand_macro(op))
    seen: list[str] = []
    for st in expanded:
        pid = str(st["part"])
        if pid not in seen:
            seen.append(pid)
    return seen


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
            "unique_tiles_16x16": len(b_unique),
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
    """Extract front-facing idle 24x32 RPG Hero from FantasyPeople1.png."""
    sheet = Image.open(CHARSET_PATH).convert("RGBA")
    hero = sheet.crop((24, 64, 48, 96))
    if not np.asarray(hero)[:, :, 3].any():
        hero = sheet.crop((24, 0, 48, 32))
    return hero


def _make_desert_plaza_1x(
    w_tiles: int,
    h_tiles: int,
    assembled_images: dict[str, Image.Image],
) -> tuple[Image.Image, list[tuple[str, str, int, int]]]:
    """Compose a 1x Gerudo Town desert oasis scene tiled with `coastal-sand-beach/m_255.png` + Hero at EVERY door."""
    sand_tile = Image.open(DESERT_SAND_TILE_PATH).convert("RGBA")
    W, H = w_tiles * TILE, h_tiles * TILE
    scene = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for ty in range(h_tiles):
        for tx in range(w_tiles):
            scene.paste(sand_tile, (tx * TILE, ty * TILE))

    hero = extract_hero_24x32()

    # Arrange all 4 buildings on the 16px desert grid with spacious oasis lanes & Hero right beside EVERY doorway!
    # Scene size: 32 x 10 tiles = 512 x 160 px -> at 4x zoom = 2048 x 640 px!
    placements = [
        # (slug, tile_x, tile_y, hero_px_x, hero_px_y)
        ("gerudo-palace-hall", 1, 1, 1 * 16 + 4 * 16 - 24, 1 * 16 + 5 * 16 - 8),
        ("gerudo-bazaar-arcade", 11, 2, 11 * 16 + 4 * 16 + 18, 2 * 16 + 4 * 16 - 8),
        ("gerudo-oasis-canteen", 19, 2, 19 * 16 + 2 * 16 - 22, 2 * 16 + 4 * 16 - 8),
        ("gerudo-sandstone-house", 26, 3, 26 * 16 + 3 * 16 - 22, 3 * 16 + 3 * 16 - 6),
    ]

    labels_1x: list[tuple[str, str, int, int]] = []
    for slug, btx, bty, hx, hy in placements:
        bim = assembled_images[slug]
        bx, by = btx * TILE, bty * TILE
        scene.alpha_composite(bim, (bx, by))
        scene.alpha_composite(hero, (hx, hy))
        bspec = next(b for b in BUILDING_SPECS if b["id"] == slug)
        d = bspec["door"]
        labels_1x.append(
            (
                f"{slug}.png ({bspec['w']}x{bspec['h']}T = {bim.width}x{bim.height}px)",
                f"door_tile=[{d['dx']},{d['dy']}] | Hero 24x32 at doorway",
                bx,
                by,
            )
        )

    return scene, labels_1x


def render_4x_vqa_sheet(
    part_images: dict[str, Image.Image],
    assembled_images: dict[str, Image.Image],
    dedup_stats: dict[str, Any],
    out_path: Path = QA_SHEET_PATH,
) -> None:
    """Render true 4x Visual QA Sheet: 4x Labeled Modular Parts + 4x In-World Sandy Desert Scene + Dedup Banner."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    font = ImageFont.load_default()

    bg_col = (26, 20, 30, 255)
    card_col = (38, 30, 44, 255)
    border_col = (108, 86, 98, 255)
    checker_a = (48, 38, 54, 255)
    checker_b = (60, 48, 66, 255)
    txt_gold = (248, 232, 168, 255)
    txt_teal = (140, 224, 204, 255)
    txt_muted = (204, 190, 198, 255)

    # Bottom 4x Desert Context Diorama: 32x10 tiles = 512x160px -> 4x = 2048x640px
    scene_1x, labels_1x = _make_desert_plaza_1x(32, 10, assembled_images)
    scene_4x = scene_1x.resize((scene_1x.width * 4, scene_1x.height * 4), Image.Resampling.NEAREST)

    PAD = 24
    COLS = 5
    GAP = 14
    SHEET_W = PAD * 2 + scene_4x.width  # 2096px
    CELL_W = (SHEET_W - PAD * 2 - GAP * (COLS - 1)) // COLS  # 398px (comfortably fits 5x3=80px * 4x = 320px!)
    CELL_H = 260

    rows_parts = math.ceil(len(PART_SPECS) / COLS)  # 20 / 5 = 4 rows
    parts_y0 = 84
    parts_sec_h = rows_parts * CELL_H + (rows_parts - 1) * GAP

    sec2_y0 = parts_y0 + parts_sec_h + 26
    SHEET_H = sec2_y0 + 34 + scene_4x.height + 28

    sheet = Image.new("RGBA", (SHEET_W, SHEET_H), bg_col)
    dr = ImageDraw.Draw(sheet)

    # Top Header & 16x16 Tile-Deduplication Telemetry Banner
    dr.rectangle([PAD, 14, SHEET_W - PAD, 68], fill=(46, 28, 42, 255), outline=(186, 138, 64, 255), width=2)
    dr.text(
        (PAD + 14, 22),
        "WILD-FRONTIER W4-B3: GERUDO TOWN SANDSTONE & SILK-CANOPY OASIS CITADEL KIT (4x VISUAL QA)",
        fill=txt_gold,
        font=font,
    )
    dr.text(
        (PAD + 14, 42),
        f"Palette: fable-city.json LOCKED (pv=0, av=0, #000000=0px, alpha=0|255)  |  "
        f"Parts: {len(PART_SPECS)} (4x Zoom)  |  Buildings: 4 Non-Boxy (4x on coastal-sand-beach/m_255.png)  |  "
        f"16x16 Dedup: {dedup_stats['non_empty_cells']} non-empty cells -> "
        f"{dedup_stats['unique_16x16_tiles']} unique tiles (<= 95 cap, -{dedup_stats['dedup_ratio_pct']}% saved)",
        fill=txt_teal,
        font=font,
    )

    # Section 1: All 20 Modular Parts at 4x Nearest-Neighbor Zoom
    for idx, pspec in enumerate(PART_SPECS):
        pid = pspec["id"]
        pim = part_images[pid]
        r, c = divmod(idx, COLS)
        cx0 = PAD + c * (CELL_W + GAP)
        cy0 = parts_y0 + r * (CELL_H + GAP)
        dr.rectangle([cx0, cy0, cx0 + CELL_W, cy0 + CELL_H], fill=card_col, outline=border_col)

        p4 = pim.resize((pim.width * 4, pim.height * 4), Image.Resampling.NEAREST)
        px_x = cx0 + (CELL_W - p4.width) // 2
        px_y = cy0 + 28 + (CELL_H - 54 - p4.height) // 2

        # 32px checkerboard (= 8px at 1x) behind 4x sprite
        for ty in range(0, p4.height, 32):
            for tx in range(0, p4.width, 32):
                cc = checker_a if ((tx // 32 + ty // 32) % 2 == 0) else checker_b
                dr.rectangle(
                    [px_x + tx, px_y + ty, px_x + min(p4.width, tx + 32) - 1, px_y + min(p4.height, ty + 32) - 1],
                    fill=cc,
                )
        sheet.alpha_composite(p4, (px_x, px_y))
        # Subtle 16px tile-grid lines (every 64px at 4x)
        for gx in range(0, p4.width + 1, 64):
            dr.line([(px_x + gx, px_y), (px_x + gx, px_y + p4.height)], fill=(255, 240, 210, 44))
        for gy in range(0, p4.height + 1, 64):
            dr.line([(px_x, px_y + gy), (px_x + p4.width, px_y + gy)], fill=(255, 240, 210, 44))

        dr.text((cx0 + 10, cy0 + 8), f"[{idx + 1:02d}] {pid}.png", fill=txt_gold, font=font)
        dr.text(
            (cx0 + 10, cy0 + CELL_H - 20),
            f"{pspec['w']}x{pspec['h']}T ({pim.width}x{pim.height}px) | role={pspec['role']}",
            fill=txt_muted,
            font=font,
        )

    # Section 2: 4x Assembled Gerudo Buildings on `coastal-sand-beach/m_255.png` + 24x32 Hero Beside Every Doorway
    dr.text(
        (PAD, sec2_y0),
        "4x ASSEMBLED NON-BOXY GERUDO BUILDINGS ON DESERT SAND (coastal-sand-beach/m_255.png) WITH 24x32 HERO BESIDE EVERY DOORWAY:",
        fill=txt_gold,
        font=font,
    )
    sx0, sy0 = PAD, sec2_y0 + 24
    sheet.alpha_composite(scene_4x, (sx0, sy0))
    dr.rectangle([sx0 - 2, sy0 - 2, sx0 + scene_4x.width + 2, sy0 + scene_4x.height + 2], outline=(186, 138, 64, 255), width=2)

    for line1, line2, bx_1x, by_1x in labels_1x:
        lx = sx0 + bx_1x * 4
        ly = max(sy0 + 6, sy0 + by_1x * 4 - 34)
        box_w = max(len(line1), len(line2)) * 6 + 14
        dr.rectangle([lx, ly, lx + box_w, ly + 28], fill=(24, 18, 28, 224), outline=(186, 138, 64, 220))
        dr.text((lx + 6, ly + 3), line1, fill=txt_gold, font=font)
        dr.text((lx + 6, ly + 15), line2, fill=txt_teal, font=font)

    sheet.save(out_path)


# ---------------------------------------------------------------------------
# Main Execution & Strict Gate Verification
# ---------------------------------------------------------------------------


def verify_zero_slits_and_floating_piers(slug: str, im: Image.Image) -> None:
    """Enforce zero interior vertical slits (`>= 3px` tall) and zero floating bottom-row wall piers."""
    alpha = np.asarray(im)[:, :, 3] > 0
    h_px, w_px = alpha.shape
    tw, th = w_px // TILE, h_px // TILE

    # 1) Zero interior vertical slits (`>= 3px` tall) flanked left & right on the same scanlines
    slit_cols: list[tuple[int, int]] = []
    for x in range(1, w_px - 1):
        cur = 0
        best = 0
        for y in range(h_px):
            if (not alpha[y, x]) and bool(alpha[y, :x].any()) and bool(alpha[y, x + 1 :].any()):
                cur += 1
                if cur > best:
                    best = cur
            else:
                cur = 0
        if best >= 3:
            slit_cols.append((x, best))
    if slit_cols:
        raise RuntimeError(f"Assembled {slug} has interior vertical slit(s) (slits={len(slit_cols)}): {slit_cols}")

    # 2) Zero floating bottom-row wall columns: every tile column occupied in row `th - 2`
    #    must be solidly grounded in bottom tile row `th - 1` all the way to `y = h_px - 1`
    y_above_seam = (th - 1) * TILE - 1
    y_ground = h_px - 1
    for tx in range(tw):
        x0, x1 = tx * TILE, (tx + 1) * TILE
        if bool(alpha[y_above_seam, x0:x1].any()):
            ground_px = int(alpha[y_ground, x0:x1].sum())
            if ground_px < 12:
                raise RuntimeError(
                    f"Assembled {slug} has floating bottom-row column at tile ({tx}, {th - 1}): "
                    f"only {ground_px}px touching y={y_ground}"
                )


def main() -> int:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    ASSEMBLED_DIR.mkdir(parents=True, exist_ok=True)

    ramps = load_ramps(PALETTE_PATH)
    ogv2_palette = load_ogv2_palette(PALETTE_PATH)
    bgen_palette = load_bgen_palette(PALETTE_PATH)

    part_defs_by_id: dict[str, dict[str, Any]] = {}
    part_defs_list: list[dict[str, Any]] = []
    part_images: dict[str, Image.Image] = {}
    manifest_parts: list[dict[str, Any]] = []

    print(f"=== [1/4] Authoring & Verifying {len(PART_SPECS)} Modular Gerudo Parts ===")
    for pspec in PART_SPECS:
        pid = str(pspec["id"])
        im: Image.Image = pspec["fn"](ramps)
        exp_w, exp_h = int(pspec["w"]) * TILE, int(pspec["h"]) * TILE
        if (im.width, im.height) != (exp_w, exp_h):
            raise RuntimeError(f"Part {pid}: expected {exp_w}x{exp_h}px, got {im.width}x{im.height}px")

        out_png = PARTS_DIR / f"{pid}.png"
        im.save(out_png)

        vrep = verify_sprite(out_png, ogv2_palette, forbid_pure_black=True)
        if not vrep.ok or vrep.palette_violations or vrep.alpha_violations or vrep.pure_black_pixels:
            raise RuntimeError(
                f"Part {pid} failed verify_sprite: pv={vrep.palette_violations}, "
                f"av={vrep.alpha_violations}, black={vrep.pure_black_pixels}, errs={vrep.errors}"
            )

        pdef = {k: v for k, v in pspec.items() if k != "fn"}
        pdef["file"] = f"{pid}.png"
        part_defs_by_id[pid] = pdef
        part_defs_list.append(pdef)
        part_images[pid] = im
        manifest_parts.append(
            {
                "id": pid,
                "file": f"parts/{pid}.png",
                "role": pspec["role"],
                "width_tiles": int(pspec["w"]),
                "height_tiles": int(pspec["h"]),
                "width": int(pspec["w"]),
                "height": int(pspec["h"]),
                "widthPx": im.width,
                "heightPx": im.height,
                "description": pspec["description"],
            }
        )
        print(
            f"  [PASS] parts/{pid}.png ({im.width}x{im.height}px, {pspec['w']}x{pspec['h']}T, "
            f"role={pspec['role']}) pv=0 av=0 black=0"
        )

    p_errs, p_warns = verify_parts_collection(part_defs_list, PARTS_DIR, bgen_palette)
    if p_errs:
        for e in p_errs:
            print(f"  [GATE ERROR] {e}", file=sys.stderr)
        raise RuntimeError(f"building-gen part gates failed with {len(p_errs)} error(s)")
    print(f"  [PASS] All {len(PART_SPECS)} parts passed building-gen P1~P10 gates (0 errors, {len(p_warns)} warnings)")

    print("\n=== [2/4] Assembling & Verifying 4 Non-Boxy Gerudo Buildings (16px Grid) ===")
    assembled_images: dict[str, Image.Image] = {}
    compounds_by_id: dict[str, Any] = {}
    used_topologies: set[str] = set()

    for bspec in BUILDING_SPECS:
        slug = str(bspec["id"])
        comp, c_errs = assemble_compound(bspec, part_defs_by_id, part_images)
        if c_errs:
            for e in c_errs:
                print(f"  [COMPOUND ERROR] {e}", file=sys.stderr)
            raise RuntimeError(f"Compound {slug} failed building-gen C1~C8 gates: {c_errs}")

        out_png = ASSEMBLED_DIR / f"{slug}.png"
        comp.image.save(out_png)

        vrep = verify_sprite(out_png, ogv2_palette, forbid_pure_black=True)
        if not vrep.ok or vrep.palette_violations or vrep.alpha_violations or vrep.pure_black_pixels:
            raise RuntimeError(
                f"Assembled {slug} failed verify_sprite: pv={vrep.palette_violations}, "
                f"av={vrep.alpha_violations}, black={vrep.pure_black_pixels}, errs={vrep.errors}"
            )
        if vrep.opaque_pixels >= vrep.width * vrep.height:
            raise RuntimeError(f"Assembled {slug} must have transparent non-boxy exterior cells!")

        verify_zero_slits_and_floating_piers(slug, comp.image)

        assembled_images[slug] = comp.image
        compounds_by_id[slug] = comp
        used_topologies.add(comp.topology)
        d = bspec["door"]
        print(
            f"  [PASS] assembled/{slug}.png ({comp.image.width}x{comp.image.height}px, "
            f"{comp.width}x{comp.height}T, topology={comp.topology}, open_ratio={comp.open_cell_ratio:.2f}, "
            f"door_tile={[d['dx'], d['dy']]}) pv=0 av=0 black=0 slits=0 floating_piers=0 C1~C8=OK"
        )

    if len(used_topologies) < 3:
        raise RuntimeError(f"C4 topology diversity failed: {sorted(used_topologies)}")

    print("\n=== [3/4] 16x16 Tile-Hash Deduplication Report (Cap <= 95) ===")
    dedup = compute_tile_dedup_stats(assembled_images)
    print(
        f"  Total grid cells:      {dedup['total_grid_cells']}\n"
        f"  Non-empty 16x16 cells: {dedup['non_empty_cells']}\n"
        f"  Unique 16x16 tiles:    {dedup['unique_16x16_tiles']} (cap <= 95)\n"
        f"  Deduplicated savings:  -{dedup['dedup_saved_tiles']} cells (-{dedup['dedup_ratio_pct']}%)"
    )
    if dedup["unique_16x16_tiles"] > 95:
        raise RuntimeError(
            f"Unique 16x16 tiles ({dedup['unique_16x16_tiles']}) exceeded budget cap 95!"
        )

    manifest_buildings: list[dict[str, Any]] = []
    for bspec in BUILDING_SPECS:
        slug = str(bspec["id"])
        comp = compounds_by_id[slug]
        d = bspec["door"]
        b_dedup = dedup["per_building"][slug]
        manifest_buildings.append(
            {
                "id": slug,
                "slug": slug,
                "name": bspec["name"],
                "label": bspec["label"],
                "width_tiles": comp.width,
                "height_tiles": comp.height,
                "width": comp.width,
                "height": comp.height,
                "widthPx": comp.image.width,
                "heightPx": comp.image.height,
                "door_tile": [int(d["dx"]), int(d["dy"])],
                "door": [int(d["dx"]), int(d["dy"]), int(d.get("w", 1))],
                "file": f"assembled/{slug}.png",
                "topology": comp.topology,
                "openCellRatio": round(comp.open_cell_ratio, 3),
                "parts_used": extract_parts_used(bspec),
                "unique_tiles_16x16": b_dedup["unique_tiles_16x16"],
                "tags": bspec["tags"],
            }
        )

    manifest_doc = {
        "kit": "gerudo",
        "theme": "wild_frontier",
        "palette": "fable-city.json",
        "tileSize": TILE,
        "unique_tiles_16x16": dedup["unique_16x16_tiles"],
        "parts": manifest_parts,
        "buildings": manifest_buildings,
        "deduplication": {
            "totalGridCells": dedup["total_grid_cells"],
            "nonEmpty16x16Cells": dedup["non_empty_cells"],
            "unique16x16Tiles": dedup["unique_16x16_tiles"],
            "dedupSavedCells": dedup["dedup_saved_tiles"],
            "dedupSavingsPct": dedup["dedup_ratio_pct"],
            "perBuilding": dedup["per_building"],
        },
    }
    MANIFEST_PATH.write_text(json.dumps(manifest_doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"  [WROTE] {MANIFEST_PATH}")

    print("\n=== [4/4] Rendering 4x Gerudo Town Visual QA Sheet ===")
    render_4x_vqa_sheet(part_images, assembled_images, dedup, QA_SHEET_PATH)
    print(f"  [WROTE] {QA_SHEET_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
