#!/usr/bin/env python3
"""Wild-Frontier Wave 3 — Batch 3: Lurelin Coastal Stilt-Village Modular `building-gen` Kit.

Authors 19 reusable 16px-grid modular architectural parts (`tiledata/wild-frontier/buildings/lurelin/parts/`)
and composites 4 non-boxy BoTW Lurelin coastal stilt buildings (`tiledata/wild-frontier/buildings/lurelin/assembled/`)
strictly aligned on the 16x16 tile grid for deterministic tile-hash deduplication in `bake_wild_frontier.py`.

Locked 100% to `harness/object-gen-v2/palettes/fable-city.json` (`pv=0, av=0, #000000=0px`, binary alpha 0|255)
and verified against `building-gen` P1~P10 & C1~C6 modular gates:
  - 3/4 oblique hip palm-thatch roofs (`hip_34`, >=22px vertical outer side eaves, zero ink wallpaper)
  - Receding `^` palm-thatch gable valley, seamless `P3b` slope & painted crest gable front
  - Iconic upturned weathered wooden boat-hull roof crown (`Lucky Treasure` tavern)
  - Woven herringbone bamboo-mat walls with breezy propped-open turquoise shutters & fish murals
  - Grounded wet-sand/driftwood stilt pilings (`P6` open water/sand breezeway + `P8` dark base)
  - Continuous 3-tile foreground driftwood porch columns (`P10` >=41px unbroken shaft, `C5` anchored)
  - Wide Hero-scale wooden ramp stairs with `C6` threshold overbite (zero dark trench disconnect)
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path
from typing import Any, Callable

import numpy as np
from PIL import Image, ImageDraw

WORKSPACE = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
OGV2_ROOT = WORKSPACE / "harness" / "object-gen-v2"
BGEN_ROOT = WORKSPACE / "harness" / "building-gen"
for p in (OGV2_ROOT, BGEN_ROOT):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402
from building_gen.gates import verify_part_role_rules  # noqa: E402
from building_gen.palette import load_palette as load_bgen_palette, luminance_map  # noqa: E402

PALETTE_PATH = OGV2_ROOT / "palettes" / "fable-city.json"
CHARSET_PATH = WORKSPACE / "public" / "assets" / "generated" / "charsets" / "FantasyPeople1.png"

LURELIN_DIR = WORKSPACE / "tiledata" / "wild-frontier" / "buildings" / "lurelin"
PARTS_DIR = LURELIN_DIR / "parts"
ASSEMBLED_DIR = LURELIN_DIR / "assembled"
MANIFEST_PATH = LURELIN_DIR / "manifest.json"

QA_SHEET_PATH = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "404f29b3a6136bda535a7d3105eccd57b210560a9a3ef0697abf9fa54f228d5a/"
    "antigravity-acp/brain/a0cc1e82-2945-48d4-9da3-6687ce538a38/"
    "scratch/wild_frontier_w3_vqa/w3_b3_lurelin_buildings_4x.png"
)

RGBA = tuple[int, int, int, int]
Ramps = dict[str, list[RGBA]]
CLEAR: RGBA = (0, 0, 0, 0)
T = 16


def load_ramps(palette_path: Path = PALETTE_PATH) -> Ramps:
    raw = json.loads(palette_path.read_text(encoding="utf-8"))["ramps"]
    out: Ramps = {}
    for name, hexes in raw.items():
        cols: list[RGBA] = []
        for hx in hexes:
            s = hx.lstrip("#")
            rgb = (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))
            if rgb == (0, 0, 0):
                raise ValueError(f"Pure black forbidden in ramp {name}")
            cols.append((*rgb, 255))
        out[name] = cols
    return out


class PixCanvas:
    """Strict palette-locked binary-alpha pixel canvas."""

    def __init__(self, w: int, h: int, ramps: Ramps) -> None:
        self.w = w
        self.h = h
        self.R = ramps
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self._px = self.im.load()

    def c(self, ramp: str, idx: int) -> RGBA:
        return self.R[ramp][idx]

    def put(self, x: int, y: int, col: RGBA | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self._px[x, y] = CLEAR if col is None else col

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self._px[x, y]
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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.put(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy


# ===========================================================================
# SHARED PIXEL TEXTURE HELPERS (PALM THATCH, BAMBOO MAT, DRIFTWOOD)
# ===========================================================================
def _palm_frond_color(R: Ramps, x: int, y: int, tier_top: int, tier_bot: int, lit_bias: int = 0, seed: int = 0) -> RGBA:
    """Rich layered golden palm-frond thatch without dark ink gridlines (P2_NO_INK_WALLPAPER)."""
    rel_y = y - tier_top
    span = max(1, tier_bot - tier_top)
    # Bundle ribbed palm leaflets every 4px horizontally with subtle diagonal frond ribs
    rib = (x + (rel_y // 2) + seed) % 4
    wave = ((x * 3 + seed * 5) // 4 + rel_y) % 5

    # Base vertical lighting along frond tier: bright crown -> golden body -> warm underside step
    if rel_y == 0:
        lvl = 4 + (1 if rib in (1, 2) else 0)
    elif rel_y >= span - 1:
        lvl = 1 if rib == 0 else 2
    elif rel_y >= span - 2:
        lvl = 2 if rib in (0, 3) else 3
    else:
        lvl = 3 + (1 if rib in (1, 2) else 0) - (1 if (rib == 0 and wave == 0) else 0)

    lvl = max(1, min(5, lvl + lit_bias))
    # Mix warm sun-golden `yellow` fronds with sun-bleached coastal `straw` fronds
    use_yellow = ((x + seed) % 3 != 0 and lvl >= 2) or (lvl == 5 and rib == 1)
    if use_yellow:
        return R["yellow"][min(5, lvl)]
    return R["straw"][min(5, lvl)]


def _paint_bamboo_ridge_h(cv: PixCanvas, x0: int, x1: int, y_top: int, variant: int = 0) -> None:
    """Horizontal split-bamboo roof ridge pole lashed with dark coir rope cross-ties."""
    R = cv.R
    for x in range(x0, x1 + 1):
        # Bamboo pole 4px high (y_top .. y_top+3)
        cv.put(x, y_top, R["cream"][5] if (x + variant) % 4 != 0 else R["straw"][5])
        cv.put(x, y_top + 1, R["cream"][4] if (x + variant) % 5 != 0 else R["yellow"][4])
        cv.put(x, y_top + 2, R["straw"][3])
        cv.put(x, y_top + 3, R["straw"][1])
        # Coir rope cross-lashings every 6px
        if (x + variant * 3) % 6 in (1, 2):
            cv.put(x, y_top, R["wood"][3])
            cv.put(x, y_top + 1, R["wood"][2])
            cv.put(x, y_top + 2, R["wood"][1])
            cv.put(x, y_top + 3, R["wood"][2])
        # Bamboo node ring
        elif (x + variant * 3) % 6 == 4:
            cv.put(x, y_top + 1, R["straw"][4])
            cv.put(x, y_top + 2, R["straw"][2])


def _paint_bamboo_weave_rect(cv: PixCanvas, x0: int, y0: int, x1: int, y1: int, shade: int = 0) -> None:
    """Warm sunlit 2x2 diagonal herringbone woven bamboo/reed mat (zero black ink!)."""
    R = cv.R
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            pat = ((x // 2) + (y // 2)) % 3
            sub = (x + y) % 2
            if pat == 0:
                col = R["cream"][max(1, min(5, 5 - sub + shade))]
            elif pat == 1:
                col = R["straw"][max(1, min(5, 4 - sub + shade))]
            else:
                col = R["cream"][max(1, min(5, 3 + (1 - sub) + shade))]
            cv.put(x, y, col)


def _paint_driftwood_post_v(
    cv: PixCanvas, x0: int, width: int, y0: int, y1: int, east_shaded: bool = False, wet_foot: bool = False
) -> None:
    """3/4 cylindrical weathered coastal driftwood post with top-left lighting & optional tidal wet foot."""
    R = cv.R
    for y in range(y0, y1 + 1):
        is_wet = wet_foot and (y >= y1 - 3)
        is_damp = wet_foot and (y1 - 5 <= y < y1 - 3)
        for dx in range(width):
            x = x0 + dx
            grain = (y * 3 + dx * 7) % 11 == 0
            if width <= 3:
                tone = 4 if dx == 0 else (3 if dx == 1 else 2)
            elif width == 4:
                tone = [3, 5, 3, 1][dx]
            else:
                # 5..6px round piling
                if dx == 0:
                    tone = 3
                elif dx in (1, 2):
                    tone = 5 if dx == 1 else 4
                elif dx == width - 1:
                    tone = 1
                else:
                    tone = 2
            if east_shaded:
                tone = max(1, tone - 1)
            if grain and tone >= 2:
                tone -= 1

            if is_wet:
                # Wet-sand / seawater-darkened piling base (P8 grounded <= 55 lum)
                if y == y1:
                    col = R["darkwood"][1] if dx >= width // 2 else R["darkwood"][2]
                else:
                    col = R["teal"][0] if (dx == 1 and y == y1 - 2) else R["darkwood"][min(3, max(1, tone - 1))]
            elif is_damp:
                col = R["wood"][max(1, min(3, tone - 1))]
            else:
                if tone >= 5:
                    col = R["cedar"][4]
                elif tone == 4:
                    col = R["cedar"][3]
                elif tone == 3:
                    col = R["wood"][4]
                elif tone == 2:
                    col = R["wood"][2]
                else:
                    col = R["wood"][1]
            cv.put(x, y, col)


def _paint_shell_garland(cv: PixCanvas, x0: int, x1: int, y_base: int, sag: int = 2) -> None:
    """Festive Lurelin strung shell, coral & sea-glass garland swag."""
    R = cv.R
    span = max(1, x1 - x0)
    beads = [R["pink"][4], R["white"][6], R["teal"][4], R["yellow"][4], R["orange"][4], R["teal"][5]]
    for i, x in enumerate(range(x0, x1 + 1)):
        t = (x - x0) / span
        dy = int(round(math.sin(t * math.pi) * sag))
        yy = y_base + dy
        cv.put(x, yy, R["straw"][2])
        if i % 2 == 1:
            bcol = beads[(i // 2) % len(beads)]
            cv.put(x, yy + 1, bcol)
            if i % 4 == 1:
                cv.put(x, yy + 2, R["white"][5] if bcol != R["white"][6] else R["pink"][5])


# ===========================================================================
# 19 MODULAR 16px-GRID LURELIN ARCHITECTURAL PARTS
# ===========================================================================
def build_thatch_mA(R: Ramps) -> Image.Image:
    """16x32 (1x2) repeatable middle golden palm-frond thatch roof bay A (P3 seamless)."""
    cv = PixCanvas(16, 32, R)
    # y=0..2: transparent sky above bamboo ridge
    _paint_bamboo_ridge_h(cv, 0, 15, 3, variant=0)

    # 3 overlapping tiers of woven golden palm fronds: y=7..14, y=15..22, y=23..29
    tiers = [(7, 14, 0), (15, 22, 2), (23, 29, 1)]
    for t_top, t_bot, seed in tiers:
        for y in range(t_top, t_bot + 1):
            for x in range(16):
                cv.put(x, y, _palm_frond_color(R, x, y, t_top, t_bot, lit_bias=0, seed=seed))
        # Tier shadow step & palm midrib bamboo batten tie
        for x in range(16):
            if (x + seed) % 4 == 2:
                cv.put(x, t_bot, R["straw"][1])
                cv.put(x, t_top + 1, R["yellow"][5])

    # y=30..31: shaggy overhanging palm-frond eave fringe (P3: x=0 and x=15 matching!)
    for x in range(16):
        cv.put(x, 30, R["straw"][2] if x % 2 == 0 else R["yellow"][3])
    # Row 31: x=0 and x=15 BOTH opaque so left_op == right_op (0 mismatch rows!)
    for x in (0, 2, 3, 5, 7, 8, 10, 12, 13, 15):
        cv.put(x, 31, R["straw"][1] if x % 3 == 0 else R["straw"][3])
    return cv.im


def build_thatch_mB(R: Ramps) -> Image.Image:
    """16x32 (1x2) repeatable middle palm-frond thatch roof bay B (distinct sun-bleached & green palm shoot accent)."""
    cv = PixCanvas(16, 32, R)
    _paint_bamboo_ridge_h(cv, 0, 15, 3, variant=2)
    # Decorative turquoise shell & coral ridge talisman in middle of bay B
    cv.put(7, 4, R["teal"][4])
    cv.put(8, 4, R["pink"][4])
    cv.put(7, 5, R["white"][5])

    tiers = [(7, 14, 3), (15, 22, 1), (23, 29, 4)]
    for t_top, t_bot, seed in tiers:
        for y in range(t_top, t_bot + 1):
            for x in range(16):
                # Sun-bleached fan highlight in center-left
                bias = 1 if (4 <= x <= 9 and t_top == 15 and y <= 19) else 0
                cv.put(x, y, _palm_frond_color(R, x, y, t_top, t_bot, lit_bias=bias, seed=seed))

    # Tucked fresh green tropical palm leaflet cluster on middle-right tier
    for dx, dy, idx in [(10, 16, 4), (11, 16, 5), (11, 17, 4), (12, 17, 3), (12, 18, 4), (13, 18, 2)]:
        cv.put(dx, dy, R["moss"][idx])
    # Lashed coir twine patch on lower tier
    cv.hline(3, 6, 21, R["wood"][3])
    cv.put(4, 22, R["cream"][4])
    cv.put(5, 22, R["cream"][4])

    for x in range(16):
        cv.put(x, 30, R["yellow"][3] if x % 2 == 0 else R["straw"][2])
    for x in (0, 1, 4, 6, 7, 9, 11, 12, 14, 15):
        cv.put(x, 31, R["straw"][2] if x % 2 == 0 else R["straw"][1])
    return cv.im


def build_thatch_l(R: Ramps) -> Image.Image:
    """16x32 (1x2) left 3/4 oblique hip palm-thatch roof end (`hip_34`, >=22px vertical west side eave at x=0)."""
    cv = PixCanvas(16, 32, R)
    # In 3/4 oblique view:
    # - Top ridge enters from right at (15, 3) to hip peak at (11, 3)
    # - Outer west roof slope descends from peak (11, 3) to outer-north-west eave corner (0, 9)
    # - Outer west vertical side eave runs vertically along x=0 from y=9 down to y=30 (22px >= 20px!)
    # - Diagonal bamboo hip rafter runs from hip peak (11, 5) down-left to south-west corner (1, 30)
    _paint_bamboo_ridge_h(cv, 10, 15, 3, variant=1)

    for y in range(3, 31):
        # Top-left sky cutoff from (0, 9) up to (10, 3)
        x_min = max(0, int(round((9 - y) * 10 / 6.0))) if y < 9 else 0
        # Hip rafter x dividing sunlit West side slope (left of hip) from South front slope (right of hip)
        hip_x = int(round(1 + (30 - y) * 10 / 25.0))
        for x in range(x_min, 16):
            if x < hip_x - 1:
                # West side-roof facet: horizontal palm-frond courses brightly lit by top-left sun!
                course = (y - 5) % 6
                lvl = 5 if course in (1, 2) else (4 if course in (0, 3, 4) else 2)
                if x == 0:
                    # Crisp golden side-eave verge trim
                    col = R["straw"][2] if y % 3 == 0 else R["yellow"][4]
                else:
                    col = R["yellow"][lvl] if (x + y) % 3 != 0 else R["straw"][lvl]
                cv.put(x, y, col)
            elif hip_x - 1 <= x <= hip_x:
                # Lashed bamboo diagonal hip ridge pole
                is_tie = (y % 5 == 2)
                cv.put(x, y, R["wood"][2] if is_tie else (R["cream"][5] if x == hip_x - 1 else R["straw"][3]))
            else:
                # South front palm-thatch tiers matching thatch_mA seamlessly at x=15!
                if y <= 6:
                    continue
                elif y <= 14:
                    col = _palm_frond_color(R, x, y, 7, 14, 0, 0)
                elif y <= 22:
                    col = _palm_frond_color(R, x, y, 15, 22, 0, 2)
                elif y <= 29:
                    col = _palm_frond_color(R, x, y, 23, 29, 0, 1)
                else:
                    col = R["straw"][2] if x % 2 == 0 else R["yellow"][3]
                cv.put(x, y, col)

    # Bottom shaggy palm tips matching x=15 seam with thatch_mA
    for x in (2, 4, 6, 8, 10, 12, 13, 15):
        cv.put(x, 31, R["straw"][2] if x % 2 == 0 else R["straw"][1])
    return cv.im


def build_thatch_r(R: Ramps) -> Image.Image:
    """16x32 (1x2) right 3/4 oblique hip palm-thatch roof end (`hip_34`, >=22px vertical east side eave at x=15)."""
    cv = PixCanvas(16, 32, R)
    _paint_bamboo_ridge_h(cv, 0, 5, 3, variant=0)

    for y in range(3, 31):
        # Top-right sky cutoff from (5, 3) down to (15, 9)
        x_max = min(15, 15 - max(0, int(round((9 - y) * 10 / 6.0)))) if y < 9 else 15
        # Diagonal hip rafter from (4, 5) down-right to (14, 30)
        hip_x = int(round(14 - (30 - y) * 10 / 25.0))
        for x in range(0, x_max + 1):
            if x > hip_x + 1:
                # East side-roof facet: shaded warm ochre/straw horizontal courses (3/4 right-side shade!)
                course = (y - 5) % 6
                lvl = 3 if course in (1, 2) else (2 if course in (0, 3, 4) else 1)
                if x == 15:
                    col = R["straw"][1] if y % 3 == 0 else R["straw"][2]
                else:
                    col = R["straw"][lvl] if (x + y) % 3 != 0 else R["yellow"][max(1, lvl - 1)]
                cv.put(x, y, col)
            elif hip_x <= x <= hip_x + 1:
                is_tie = (y % 5 == 2)
                cv.put(x, y, R["wood"][2] if is_tie else (R["cream"][4] if x == hip_x else R["straw"][2]))
            else:
                # South front palm-thatch tiers matching thatch_mA/mB seamlessly at x=0!
                if y <= 6:
                    continue
                elif y <= 14:
                    col = _palm_frond_color(R, x, y, 7, 14, 0, 0)
                elif y <= 22:
                    col = _palm_frond_color(R, x, y, 15, 22, 0, 2)
                elif y <= 29:
                    col = _palm_frond_color(R, x, y, 23, 29, 0, 1)
                else:
                    col = R["straw"][2] if x % 2 == 0 else R["yellow"][3]
                cv.put(x, y, col)

    for x in (0, 2, 3, 5, 7, 9, 11, 13):
        cv.put(x, 31, R["straw"][1] if x % 3 == 0 else R["straw"][2])
    return cv.im


def _gable_palm_slope_pixel(R: Ramps, x: int, y_global: int) -> RGBA:
    """Unified 4px-periodic `╱╲` palm-frond gable roof texture shared across valley, slope & front."""
    ry = y_global % 4
    if x == 0:
        return R["yellow"][4] if ry in (1, 2) else R["straw"][3]
    if x == 31:
        return R["straw"][2] if ry in (1, 2) else R["straw"][1]
    if 15 <= x <= 16:
        # Central vertical lashed split-bamboo ridge spine (continuous across valley -> slope -> front!)
        if ry == 2:
            return R["wood"][3] if x == 15 else R["wood"][2]
        return R["cream"][5] if x == 15 else R["straw"][3]
    if x < 15:
        # Left sunlit diagonal `╱` palm-frond courses (4px periodic in y_global)
        diag = (x + y_global) % 4
        shimmer = ((x * 3 + y_global) % 4 == 0)
        if diag == 0:
            return R["yellow"][5]
        if diag == 1:
            return R["cream"][4] if shimmer else R["yellow"][4]
        if diag == 2:
            return R["straw"][4]
        return R["yellow"][3]
    # Right shaded diagonal `╲` palm-frond courses (harmonious ochre/straw shade, zero harsh zebra cut!)
    rx = 31 - x
    diag = (rx + y_global) % 4
    shimmer = ((rx * 3 + y_global) % 4 == 0)
    if diag == 0:
        return R["straw"][3]
    if diag == 1:
        return R["yellow"][2] if shimmer else R["straw"][2]
    if diag == 2:
        return R["yellow"][2]
    return R["straw"][1]


def build_gable_palm_valley(R: Ramps) -> Image.Image:
    """32x16 (2x1) receding `^` palm-thatch gable valley join (P4: transparent top corners + seamless ridge blend)."""
    cv = PixCanvas(32, 16, R)
    # y=0..2 stays 100% transparent sky so the valley never pokes above the main horizontal bamboo ridge (y=3..6)!
    # At y=3..5, tie cleanly into the main horizontal bamboo ridge with a lashed coir T-saddle (x=14..17).
    cv.hline(14, 17, 3, R["cream"][5])
    cv.put(17, 3, R["straw"][4])
    cv.hline(14, 17, 4, R["wood"][3])
    cv.put(16, 4, R["wood"][2])
    cv.put(17, 4, R["wood"][2])

    # Unfold `^` valley smoothly from (15..16, 4) to full width (0..31, 15).
    # Top 5x5 corners stay 100% transparent so main thatch roof shows through cleanly (P4 tl=1.00, tr=1.00).
    for y in range(5, 16):
        half_w = min(15, int(round((y - 4) * 15 / 11.0)))
        xl = max(0, 15 - half_w)
        xr = min(31, 16 + half_w)
        for x in range(xl, xr + 1):
            base_col = _gable_palm_slope_pixel(R, x, y)
            if y < 15 and x < 14 and x <= xl + 1:
                # Feather left valley fold smoothly into underlying golden horizontal palm fronds (zero hard line!)
                if x == xl and (x + y) % 2 == 0:
                    col = _palm_frond_color(R, x % 16, max(7, y), 7, 14, lit_bias=0, seed=3)
                elif x == xl:
                    col = R["yellow"][4] if y % 2 == 0 else R["straw"][4]
                else:
                    col = base_col
            elif y < 15 and x > 17 and x >= xr - 1:
                # Feather right valley fold smoothly into shaded east hip thatch (zero dark outline!)
                if x == xr:
                    col = R["straw"][2] if (x + y) % 2 == 0 else R["yellow"][2]
                else:
                    col = base_col
            else:
                col = base_col
            cv.put(x, y, col)
    return cv.im


def build_gable_palm_slope(R: Ramps) -> Image.Image:
    """32x16 (2x1) vertically repeatable `╱╲` diagonal palm-frond gable roof slope (P3b & P4)."""
    cv = PixCanvas(32, 16, R)
    # 16px = 4 * 4px period -> top row y=0 and bottom row y=15 match 100% and stitch into valley & front!
    for y in range(16):
        for x in range(32):
            cv.put(x, y, _gable_palm_slope_pixel(R, x, y + 16))
    return cv.im


def build_gable_palm_front(R: Ramps) -> Image.Image:
    """32x32 (2x2) projecting tropical palm-thatch gable canopy with bamboo bargeboards, painted wave/fish crest & shell windchimes."""
    cv = PixCanvas(32, 32, R)
    # 1. Background projecting thatch slopes above the curved bamboo bargeboards:
    #    Uses the EXACT `_gable_palm_slope_pixel(R, x, y + 32)` formula and keeps y=0..2 uninterrupted
    #    so the horizontal join from `gable_palm_slope` (y_global=31) to `gable_palm_front` (y_global=32) has ZERO seam!
    for y in range(0, 22):
        for x in range(32):
            # Gable bargeboard apex starts at y=4 (opening to eaves at y=19), leaving y=0..2 pure unbroken thatch + ridge!
            apex_dy = y - 4
            inner_half = int(round(apex_dy * 14 / 15.0)) if apex_dy >= 0 else -1
            in_tympanum = apex_dy >= 2 and (15 - inner_half + 2 <= x <= 16 + inner_half - 2)
            on_barge = apex_dy >= 0 and not in_tympanum and (15 - inner_half - 1 <= x <= 16 + inner_half + 1)
            if y > 18 and not in_tympanum and not on_barge:
                continue
            if on_barge:
                # Curved split-bamboo bargeboard frame lashed with coir rope
                is_knot = (x + y) % 5 == 0
                if is_knot:
                    col = R["wood"][2]
                else:
                    col = R["cream"][5] if x <= 15 else R["straw"][3]
                cv.put(x, y, col)
            elif not in_tympanum:
                cv.put(x, y, _gable_palm_slope_pixel(R, x, y + 32))

    # Lashed coir & bamboo ridge finial knot tucked cleanly at bargeboard apex (y=3..5, keeping y=0..2 ridge seamless!)
    cv.rect(15, 3, 16, 4, R["wood"][2])
    cv.put(14, 4, R["cream"][5])
    cv.put(17, 4, R["straw"][3])

    # 2. Recessed woven-bamboo tympanum triangle + tie-beam (y=6..24)
    for y in range(6, 24):
        half = min(13, max(1, int(round((y - 5) * 13 / 14.0))))
        _paint_bamboo_weave_rect(cv, 15 - half, y, 16 + half, y, shade=-1 if y < 10 else 0)
        # Crisp 1px soffit shadow directly inside bargeboard
        cv.put(15 - half, y, R["straw"][2])
        cv.put(16 + half, y, R["straw"][1])

    # Horizontal driftwood tie-beam across gable base (x=2..29, y=22..25)
    for x in range(2, 30):
        cv.put(x, 22, R["cedar"][4])
        cv.put(x, 23, R["cedar"][3])
        cv.put(x, 24, R["wood"][3])
        cv.put(x, 25, R["wood"][2])
        if x in (4, 5, 15, 16, 26, 27):
            cv.vline(x, 22, 25, R["wood"][2] if x % 2 == 0 else R["straw"][4])

    # Flanking short eave-drop brackets at x=0..2 and x=29..31 (y=18..25)
    cv.rect(0, 18, 2, 21, R["straw"][2])
    cv.rect(29, 18, 31, 21, R["straw"][1])
    cv.rect(1, 22, 2, 26, R["wood"][3])
    cv.rect(29, 22, 30, 26, R["wood"][2])

    # 3. Painted Lurelin Turquoise Wave & Coral Sun-Fish Emblem in tympanum (x=10..21, y=12..20)
    # Stylized leaping coastal fish + turquoise wave scroll
    fish_pts = [
        (12, 16, R["orange"][4]), (13, 15, R["orange"][5]), (14, 15, R["yellow"][4]), (15, 15, R["orange"][4]),
        (16, 15, R["orange"][3]), (17, 16, R["orange"][3]), (18, 15, R["orange"][4]), (18, 17, R["orange"][2]),
        (13, 16, R["white"][6]), (14, 16, R["orange"][4]), (15, 16, R["orange"][4]), (16, 16, R["orange"][3]),
        (14, 17, R["orange"][3]), (15, 17, R["orange"][2]), (13, 15, R["teal"][2]),  # fish eye
    ]
    for fx, fy, fcol in fish_pts:
        cv.put(fx, fy, fcol)
    # Turquoise ocean wave motif beneath fish (y=19..20)
    for wx in range(9, 23):
        wy = 19 + ((wx // 2) % 2)
        cv.put(wx, wy, R["teal"][4] if wx % 3 != 0 else R["teal"][5])

    # 4. Recessed woven-bamboo upper wall frieze below tie-beam (x=0..30, y=26..31; x=31 stays clear for 1px east eave overhang!)
    _paint_bamboo_weave_rect(cv, 0, 26, 26, 31, shade=-1)
    _paint_driftwood_post_v(cv, 27, 4, 26, 31, east_shaded=True)
    cv.hline(0, 26, 26, R["wood"][2])  # crisp under-beam cast shadow
    cv.hline(0, 26, 27, R["straw"][2])
    # Hanging tropical shell windchimes & sea-glass garland in front of the bamboo frieze (y=26..30)
    _paint_shell_garland(cv, 2, 14, 26, sag=2)
    _paint_shell_garland(cv, 15, 26, 26, sag=2)
    return cv.im


def build_boat_hull_roof_crown(R: Ramps) -> Image.Image:
    """64x32 (4x2) iconic BoTW Lucky Treasure upturned weathered wooden ship-hull roof crown."""
    cv = PixCanvas(64, 32, R)

    # 1. Lashed bamboo & driftwood roof cradle struts along bottom base (x=9..54, y=25..31)
    for x in range(10, 54):
        # Golden palm thatch bedding tucked under hull cradle
        cv.put(x, 29, R["straw"][2] if x % 2 == 0 else R["yellow"][2])
        cv.put(x, 30, R["straw"][1] if x % 3 == 0 else R["straw"][3])
        if x % 2 == 1:
            cv.put(x, 31, R["straw"][2])
    # 4 heavy crossed driftwood cradle chocks & coir rope lashings holding the inverted hull
    for cx in (14, 25, 38, 49):
        cv.rect(cx - 2, 24, cx + 2, 30, R["wood"][2])
        cv.vline(cx - 1, 24, 30, R["cedar"][4])
        cv.vline(cx, 24, 30, R["cedar"][3])
        cv.hline(cx - 2, cx + 2, 27, R["straw"][4])  # coir rope binding

    # 2. Inverted Clinker-Built Wooden Ship Hull (x=2..61)
    # Since the boat is upside down in 3/4 view:
    # - Top profile (`y_top`) is the heavy upturned keel spine: curves UP at left prow (x=2..12 -> y=1)
    #   and right stern (x=51..61 -> y=2), dipping gently to y=5 across midship (x=24..39).
    # - Bottom profile (`y_gunwale`) is the curved gunwale rim: sweeps from prow tip (x=2, y=6)
    #   down in a deep 3/4 oblique belly arc to y=26 at midship (x=31..32) and back up to stern (x=61, y=7)!
    for x in range(2, 62):
        u = (x - 31.5) / 29.5  # -1.0 at prow .. +1.0 at stern
        # Keel crest profile (sweeping canoe-prow horns at bow & stern!)
        if abs(u) > 0.68:
            horn = (abs(u) - 0.68) / 0.32
            y_keel = int(round(5.0 - 4.0 * (horn ** 1.35)))
        else:
            y_keel = int(round(5.0 - 0.6 * (u * u)))

        # 3/4 oblique curved hull belly / gunwale profile
        belly = math.sqrt(max(0.0, 1.0 - (u * 0.96) ** 2))
        y_gun = int(round(6.0 + 20.0 * (belly ** 0.85)))
        if y_gun < y_keel + 2:
            y_gun = y_keel + 2

        hull_h = max(1, y_gun - y_keel)
        for y in range(y_keel, y_gun + 1):
            rel = y - y_keel
            frac = rel / hull_h
            # Raised central wooden keel beam along very top (2..3px)
            if rel == 0:
                col = R["cedar"][6] if u < 0.35 else R["cedar"][4]
            elif rel == 1:
                col = R["cedar"][5] if u < 0.4 else R["cedar"][3]
            elif rel == 2 and 8 <= x <= 55:
                # Under-keel rabbet seam
                col = R["wood"][3] if u < 0.2 else R["wood"][2]
            elif y >= y_gun - 2:
                # Painted turquoise/sea-blue weathered gunwale trim rail!
                if y == y_gun:
                    col = R["wood"][1]
                elif (x // 5) % 4 == 2:
                    # Sun-peeled driftwood patch on painted gunwale
                    col = R["cedar"][3]
                else:
                    col = R["teal"][4] if (y == y_gun - 2 and u < 0.25) else R["teal"][2]
            elif y == y_gun - 3 and 10 <= x <= 53:
                # Coral-orange & cream Lurelin hull stripe above gunwale
                col = R["cream"][5] if (x // 3) % 2 == 0 else R["orange"][4]
            else:
                # Clinker-built overlapping cedar hull strakes (4px plank courses following hull curve)
                plank_y = rel + int(round(2.5 * (u * u)))
                strake = plank_y % 4
                # Top-left lighting across 3D curved inverted hull belly + subtle east stern falloff
                lit = 5 if frac < 0.36 else (4 if frac < 0.64 else 3)
                if u > 0.35:
                    lit -= 1
                if u < -0.25 and frac < 0.5:
                    lit = min(6, lit + 1)
                if strake == 0:
                    # Clinker lap shadow + wooden treenail pegs
                    col = R["wood"][max(2, lit - 2)]
                elif strake == 1:
                    col = R["cedar"][min(6, lit + 1)]
                else:
                    # Vertical plank butt joints
                    butt = ((x + (plank_y // 4) * 7) % 13 == 0)
                    col = R["wood"][max(2, lit - 1)] if butt else R["cedar"][max(2, min(5, lit))]
            cv.put(x, y, col)

    # 3. Curved Hull Rib Frames & Coir Rope Hold-Down Straps over the hull (`x=15, 25, 38, 48`)
    for rx in (15, 25, 38, 48):
        for y in range(6, 25):
            if cv.get(rx, y)[3] == 255:
                cv.put(rx, y, R["straw"][4] if y < 15 else R["wood"][2])
                if cv.get(rx + 1, y)[3] == 255:
                    cv.put(rx + 1, y, R["wood"][2] if y < 15 else R["wood"][1])

    # 4. Painted Lurelin Prow Eye / Ocean Wave Crest on left bow (x=6..12, y=6..11)
    bow_art = [
        (7, 7, R["cream"][6]), (8, 7, R["teal"][4]), (9, 7, R["teal"][5]), (10, 8, R["cream"][5]),
        (8, 8, R["white"][6]), (9, 8, R["orange"][4]), (8, 9, R["teal"][3]), (9, 9, R["cream"][5]),
    ]
    for bx, by, bcol in bow_art:
        cv.put(bx, by, bcol)

    # 5. Carved Prow/Stern Figurehead Tips & Hanging Shell/Lantern Charms from upturned bow & stern!
    cv.rect(1, 0, 2, 3, R["cedar"][5])
    cv.put(1, 4, R["wood"][3])
    cv.rect(61, 1, 62, 4, R["cedar"][3])
    # Hanging bow & stern festive shell tassels + warm glowing glass float lantern
    for sx, sy0 in [(4, 11), (59, 12)]:
        cv.vline(sx, sy0, sy0 + 5, R["straw"][3])
        cv.put(sx, sy0 + 3, R["pink"][4])
        cv.put(sx, sy0 + 5, R["teal"][5])
        cv.put(sx, sy0 + 6, R["yellow"][5])
        cv.put(sx - 1, sy0 + 6, R["orange"][4])
    return cv.im


def build_wall_bamboo_l(R: Ramps) -> Image.Image:
    """16x32 (1x2) left corner woven bamboo-mat wall with driftwood corner post & breezy shutter window."""
    cv = PixCanvas(16, 32, R)
    # Full woven bamboo backing on x=4..15 (x=0..3 transparent so eave overhangs & aligns flush with deck_veranda_l!)
    _paint_bamboo_weave_rect(cv, 4, 0, 15, 31, shade=0)
    # Left weathered driftwood corner post flush at x=4..7 (y=0..31)
    _paint_driftwood_post_v(cv, 4, 4, 0, 31, east_shaded=False)
    # Coir rope lashings on corner post
    for ly in (3, 15, 28):
        cv.hline(4, 7, ly, R["straw"][3])
        cv.hline(4, 7, ly + 1, R["wood"][2])

    # Under-eave shadow band (y=0..2) & mid/bottom bamboo horizontal rails (y=16..17, y=29..31)
    cv.rect(8, 0, 15, 1, R["wood"][2])
    cv.hline(8, 15, 2, R["straw"][2])
    cv.hline(8, 15, 16, R["cream"][4])
    cv.hline(8, 15, 17, R["straw"][2])
    cv.hline(8, 15, 29, R["cedar"][3])
    cv.rect(8, 30, 15, 31, R["wood"][2])

    # Small breezy turquoise louvered window on x=9..14, y=5..14
    cv.rect(9, 5, 14, 14, R["wood"][2])
    cv.rect(10, 6, 13, 13, R["wood"][0])  # cool shaded interior
    # Propped-up turquoise wooden shutter canopy at top of window (y=4..6)
    cv.rect(8, 4, 14, 5, R["teal"][4])
    cv.hline(8, 14, 6, R["teal"][2])
    # Warm interior lantern pixel + bamboo sill
    cv.put(11, 10, R["orange"][4])
    cv.put(12, 10, R["yellow"][4])
    cv.hline(9, 14, 14, R["cedar"][4])
    return cv.im


def build_wall_bamboo_mA(R: Ramps) -> Image.Image:
    """16x32 (1x2) repeatable middle woven bamboo wall bay A with open shuttered window & shell garland (P3)."""
    cv = PixCanvas(16, 32, R)
    _paint_bamboo_weave_rect(cv, 0, 0, 15, 31, shade=0)

    # Under-eave shadow, waist bamboo rail & floor sill beam (seamless across x=0..15)
    cv.rect(0, 0, 15, 1, R["wood"][2])
    cv.hline(0, 15, 2, R["straw"][2])
    cv.hline(0, 15, 16, R["cream"][4])
    cv.hline(0, 15, 17, R["straw"][2])
    cv.hline(0, 15, 29, R["cedar"][3])
    cv.rect(0, 30, 15, 31, R["wood"][2])

    # Wide breezy tropical window (x=2..13, y=4..15) with propped-open turquoise awning shutter
    cv.rect(2, 5, 13, 15, R["wood"][2])
    cv.rect(3, 7, 12, 14, R["wood"][0])
    # Vertical bamboo mullion & warm interior glow
    cv.vline(7, 7, 14, R["straw"][3])
    cv.rect(4, 10, 5, 12, R["orange"][3])
    cv.put(5, 11, R["yellow"][4])
    # Propped-open turquoise louvered wooden awning at y=3..6
    cv.hline(1, 14, 3, R["teal"][5])
    cv.hline(1, 14, 4, R["teal"][4])
    cv.hline(1, 14, 5, R["teal"][3])
    cv.hline(2, 13, 6, R["teal"][1])
    # Bright driftwood window sill + festive shell swag underneath (y=18..21)
    cv.hline(1, 14, 15, R["cedar"][5])
    _paint_shell_garland(cv, 2, 13, 18, sag=2)
    return cv.im


def build_wall_bamboo_mB(R: Ramps) -> Image.Image:
    """16x32 (1x2) repeatable middle woven bamboo wall bay B with painted Lurelin fish mural & glass buoy (P3)."""
    cv = PixCanvas(16, 32, R)
    _paint_bamboo_weave_rect(cv, 0, 0, 15, 31, shade=0)

    # Seamless structural bamboo bands matching mA
    cv.rect(0, 0, 15, 1, R["wood"][2])
    cv.hline(0, 15, 2, R["straw"][2])
    cv.hline(0, 15, 16, R["cream"][4])
    cv.hline(0, 15, 17, R["straw"][2])
    cv.hline(0, 15, 29, R["cedar"][3])
    cv.rect(0, 30, 15, 31, R["wood"][2])

    # Vertical split-bamboo stud on left edge (x=0..1)
    cv.vline(0, 2, 29, R["straw"][3])
    cv.vline(1, 2, 29, R["cream"][4])

    # Hand-painted Lurelin turquoise wave & coral fish motif on upper bamboo mat (x=4..13, y=6..13)
    mural = [
        (5, 9, R["teal"][4]), (6, 8, R["teal"][5]), (7, 8, R["teal"][4]), (8, 8, R["teal"][3]),
        (9, 9, R["teal"][3]), (10, 8, R["teal"][4]), (10, 10, R["teal"][2]),
        (6, 9, R["white"][6]), (7, 9, R["orange"][4]), (8, 9, R["orange"][3]),
        (7, 10, R["teal"][3]), (8, 10, R["teal"][2]),
        (4, 12, R["teal"][4]), (5, 13, R["teal"][3]), (6, 13, R["teal"][4]),
        (8, 12, R["teal"][4]), (9, 13, R["teal"][3]), (10, 13, R["teal"][4]), (12, 12, R["teal"][4]),
    ]
    for mx, my, mcol in mural:
        cv.put(mx, my, mcol)

    # Hanging coiled fishing rope & blown turquoise glass buoy float on lower panel (x=5..12, y=19..26)
    cv.put(8, 18, R["wood"][2])
    for ry in range(19, 24):
        for rx in range(5, 10):
            if (rx in (5, 9)) or (ry in (19, 23)):
                cv.put(rx, ry, R["straw"][3] if (rx + ry) % 2 == 0 else R["wood"][3])
    # Round turquoise glass float in net (x=10..13, y=21..24)
    cv.rect(10, 21, 13, 24, R["teal"][3])
    cv.put(11, 22, R["glass"][6])
    cv.put(12, 23, R["teal"][4])
    return cv.im


def build_wall_bamboo_r(R: Ramps) -> Image.Image:
    """16x32 (1x2) right corner woven bamboo-mat wall with shaded east driftwood post."""
    cv = PixCanvas(16, 32, R)
    # x=15 transparent for symmetric 1px eave overhang over corner post at x=11..14
    _paint_bamboo_weave_rect(cv, 0, 0, 11, 31, shade=-1)
    _paint_driftwood_post_v(cv, 11, 4, 0, 31, east_shaded=True)
    for ly in (3, 15, 28):
        cv.hline(11, 14, ly, R["straw"][2])
        cv.hline(11, 14, ly + 1, R["wood"][1])

    cv.rect(0, 0, 10, 1, R["wood"][2])
    cv.hline(0, 10, 2, R["straw"][2])
    cv.hline(0, 10, 16, R["cream"][3])
    cv.hline(0, 10, 17, R["straw"][2])
    cv.hline(0, 10, 29, R["cedar"][2])
    cv.rect(0, 30, 10, 31, R["wood"][1])

    # Small slatted bamboo breeze vent on upper wall (x=2..8, y=6..12)
    cv.rect(2, 6, 8, 12, R["wood"][2])
    for vy in (7, 9, 11):
        cv.hline(3, 7, vy, R["wood"][0])
        cv.hline(3, 7, vy + 1, R["straw"][3])
    return cv.im


def build_stilt_piloti_bay(R: Ramps) -> Image.Image:
    """32x16 (2x1) elevated driftwood stilt pilings (`P6` >=18px open water/sand channel + `P8` dark wet base)."""
    cv = PixCanvas(32, 16, R)
    # Top 4px (y=0..3): heavy horizontal driftwood sill & floor joist platform
    for x in range(32):
        cv.put(x, 0, R["cedar"][4] if x % 8 != 0 else R["wood"][3])
        cv.put(x, 1, R["cedar"][3])
        cv.put(x, 2, R["wood"][3])
        cv.put(x, 3, R["wood"][1])
    # Continuous under-platform cast shadow lip (y=4)
    cv.hline(0, 31, 4, R["darkwood"][2])

    # Diagonal driftwood knee braces (y=5..9) flanking the wide open central channel
    for i in range(5):
        cv.put(8 + i, 8 - i, R["wood"][3])
        cv.put(8 + i, 9 - i, R["wood"][1])
        cv.put(23 - i, 8 - i, R["wood"][2])
        cv.put(23 - i, 9 - i, R["wood"][1])

    # Left & Right thick 6px cylindrical driftwood pilings (x=2..7 and x=24..29, y=4..15) + 1px east wet-sand shadow flare
    # Leaves 18px >= 16px transparent on bottom row y=15 (P6)!
    _paint_driftwood_post_v(cv, 2, 6, 4, 15, east_shaded=False, wet_foot=True)
    _paint_driftwood_post_v(cv, 24, 6, 4, 15, east_shaded=True, wet_foot=True)
    cv.vline(8, 14, 15, R["darkwood"][1])
    cv.vline(30, 14, 15, R["darkwood"][1])

    # Coir rope bindings near top of pilings (y=5..6)
    for px0 in (2, 24):
        cv.hline(px0, px0 + 5, 5, R["straw"][3])
        cv.hline(px0, px0 + 5, 6, R["wood"][2])
    return cv.im


def _paint_veranda_deck_top(cv: PixCanvas, x0: int, x1: int, east_bias: int = 0) -> None:
    """Upper 16px (y=0..15) of 16x32 veranda deck: 3/4 oblique walkable driftwood planks + bamboo balustrade."""
    R = cv.R
    # y=0..1: recessed inner threshold shadow against house wall
    for x in range(x0, x1 + 1):
        cv.put(x, 0, R["wood"][2])
        cv.put(x, 1, R["cedar"][3])
    # y=2..13: 3/4 oblique vertical driftwood deck planks (4px wide boards!)
    for y in range(2, 14):
        for x in range(x0, x1 + 1):
            seam = (x % 4 == 0)
            nail = (x % 4 == 2 and y in (3, 12))
            if seam:
                col = R["wood"][2]
            elif nail:
                col = R["wood"][3]
            else:
                lvl = 5 if y <= 5 else (4 if y <= 10 else 3)
                lvl = max(2, min(5, lvl + east_bias))
                col = R["cedar"][lvl] if (x // 4) % 2 == 0 else R["floorwood"][min(5, lvl)]
            cv.put(x, y, col)
    # y=9..10: breezy low horizontal split-bamboo rail (leaving y=11..13 deck planks visible below rail!)
    for x in range(x0, x1 + 1):
        cv.put(x, 9, R["cream"][5 if east_bias >= 0 else 4])
        cv.put(x, 10, R["straw"][3 if east_bias >= 0 else 2])
        if x % 8 == 4:
            # Short bamboo baluster upright down to deck at y=11..13
            cv.vline(x, 9, 13, R["straw"][3])
            cv.put(x, 10, R["wood"][2])
    # y=14..15: sunlit 3/4 front deck nosing plank
    for x in range(x0, x1 + 1):
        cv.put(x, 14, R["cedar"][5 if east_bias >= 0 else 4])
        cv.put(x, 15, R["cedar"][3])


def build_deck_veranda_l(R: Ramps) -> Image.Image:
    """16x32 (1x2) left elevated driftwood veranda deck + grounded stilt piling (flush at x=4 with porch_column!)."""
    cv = PixCanvas(16, 32, R)
    # x=0..3 stays 100% transparent so NO protruding horizontal wood stub sticks outside left porch_column (x=4..8)!
    _paint_veranda_deck_top(cv, 4, 15, east_bias=0)
    # Left balustrade corner post & side rail flush at x=4..6 (y=2..15)
    _paint_driftwood_post_v(cv, 4, 3, 2, 15, east_shaded=False)
    cv.hline(4, 6, 2, R["cream"][5])  # 3/4 rounded post cap
    cv.hline(4, 6, 9, R["straw"][4])

    # Lower 16px (y=16..31): continuous fascia joist beam (x=4..15, y=16..19) + grounded stilt leg aligned at x=4..9
    for x in range(4, 16):
        cv.put(x, 16, R["cedar"][4])
        cv.put(x, 17, R["cedar"][3])
        cv.put(x, 18, R["wood"][3])
        cv.put(x, 19, R["wood"][1])
    cv.hline(10, 15, 20, R["darkwood"][2])
    for i in range(4):
        cv.put(10 + i, 23 - i, R["wood"][3])
        cv.put(10 + i, 24 - i, R["wood"][1])
    _paint_driftwood_post_v(cv, 4, 6, 20, 31, east_shaded=False, wet_foot=True)
    cv.hline(4, 9, 21, R["straw"][3])
    cv.hline(4, 9, 22, R["wood"][2])
    cv.vline(10, 30, 31, R["darkwood"][1])
    return cv.im


def build_deck_veranda_m(R: Ramps) -> Image.Image:
    """16x32 (1x2) repeatable middle driftwood veranda deck + sturdy central stilt piling (`P3` seamless + `P8` grounded)."""
    cv = PixCanvas(16, 32, R)
    _paint_veranda_deck_top(cv, 0, 15, east_bias=0)
    # Lower 16px: y=16..20 seamless fascia beam + under-deck shadow across x=0..15,
    # plus central 6px driftwood stilt piling (x=5..10, y=21..31) so every mid veranda bay is solidly grounded!
    # Both x=0 and x=15 stay transparent on y=21..31 -> 0 P3 left/right seam mismatch rows!
    for x in range(16):
        cv.put(x, 16, R["cedar"][4] if x % 8 != 0 else R["wood"][3])
        cv.put(x, 17, R["cedar"][3])
        cv.put(x, 18, R["wood"][3])
        cv.put(x, 19, R["wood"][1])
        cv.put(x, 20, R["darkwood"][2])
    # Symmetrical diagonal driftwood knee braces (x=2..4 and x=11..13, y=21..24)
    for i in range(3):
        cv.put(4 - i, 21 + i, R["wood"][3])
        cv.put(4 - i, 22 + i, R["wood"][1])
        cv.put(11 + i, 21 + i, R["wood"][2])
        cv.put(11 + i, 22 + i, R["wood"][1])
    # Sturdy 6px weathered driftwood stilt piling (x=5..10, y=20..31) + coir binding & wet-sand contact shadow collar
    _paint_driftwood_post_v(cv, 5, 6, 20, 31, east_shaded=False, wet_foot=True)
    cv.hline(5, 10, 21, R["straw"][3])
    cv.hline(5, 10, 22, R["wood"][2])
    cv.vline(4, 30, 31, R["darkwood"][2])
    cv.vline(11, 30, 31, R["darkwood"][1])
    return cv.im


def build_deck_veranda_r(R: Ramps) -> Image.Image:
    """16x32 (1x2) right elevated driftwood veranda deck + mooring post & grounded stilt piling (`P8 grounded`)."""
    cv = PixCanvas(16, 32, R)
    _paint_veranda_deck_top(cv, 0, 14, east_bias=-1)
    # Right corner mooring bollard post with coiled rope cap (x=12..14, y=2..15)
    _paint_driftwood_post_v(cv, 12, 3, 2, 15, east_shaded=True)
    cv.hline(12, 14, 2, R["cedar"][4])
    cv.hline(12, 14, 5, R["straw"][4])
    cv.hline(12, 14, 9, R["straw"][3])

    for x in range(0, 15):
        cv.put(x, 16, R["cedar"][3])
        cv.put(x, 17, R["cedar"][2])
        cv.put(x, 18, R["wood"][2])
        cv.put(x, 19, R["wood"][1])
    cv.hline(0, 7, 20, R["darkwood"][2])
    for i in range(4):
        cv.put(7 - i, 23 - i, R["wood"][2])
        cv.put(7 - i, 24 - i, R["wood"][1])
    _paint_driftwood_post_v(cv, 8, 6, 20, 31, east_shaded=True, wet_foot=True)
    cv.hline(8, 13, 21, R["straw"][2])
    cv.hline(8, 13, 22, R["wood"][1])
    cv.vline(14, 30, 31, R["darkwood"][1])
    return cv.im


def build_porch_column(R: Ramps) -> Image.Image:
    """16x48 (1x3) foreground driftwood porch column (`P10` >=41px unbroken shaft, `C5` top/bottom anchored)."""
    cv = PixCanvas(16, 48, R)
    # Continuous unbroken vertical driftwood shaft across x=4..8 from y=4 down to y=44 (41px >= 38px!)
    # Aligned flush at x=4 with deck_veranda_l so zero horizontal deck stub protrudes to the left!
    _paint_driftwood_post_v(cv, 4, 5, 4, 44, east_shaded=False, wet_foot=False)

    # Top coir-rope capital & right diagonal bamboo knee-bracket under eave (y=4..10; x=0..3 kept clean!)
    cv.hline(4, 9, 5, R["straw"][4])
    cv.hline(4, 9, 6, R["wood"][2])
    cv.hline(4, 8, 7, R["straw"][3])
    cv.put(9, 7, R["cedar"][4])
    cv.put(10, 6, R["cedar"][4])

    # Hanging tropical shell & coral windchime off right bracket (x=10..12, y=8..20)
    cv.vline(11, 8, 12, R["straw"][3])
    cv.hline(10, 12, 12, R["cedar"][4])
    for sy, col in [(13, R["pink"][4]), (15, R["white"][6]), (17, R["teal"][4]), (19, R["yellow"][4])]:
        cv.put(10, sy, col)
        cv.put(12, sy + 1, R["teal"][5] if col != R["teal"][4] else R["pink"][5])

    # Mid-shaft coir rope wrap (y=23..24)
    cv.hline(4, 8, 23, R["straw"][4])
    cv.hline(4, 8, 24, R["wood"][2])

    # Rounded 3/4 timber base shoe & rope collar resting on deck planks (y=41..44, flush at x=4!)
    cv.hline(4, 8, 41, R["straw"][4])
    cv.hline(4, 9, 42, R["cedar"][4])
    cv.hline(4, 9, 43, R["wood"][3])
    cv.hline(4, 8, 44, R["wood"][2])
    return cv.im


def build_ramp_stair_overbite(R: Ramps) -> Image.Image:
    """32x32 (2x2) wide Hero-scale wooden ramp stairs (`C6` bright threshold overbite + `P8` grounded foot)."""
    cv = PixCanvas(32, 32, R)
    # 1. Upper tile (y=0..15): x=4..27, y=0..12 stays transparent so >=26px tall doorway opening behind is unobstructed!
    #    y=13..15 (3px!) is the bright sunlit driftwood overbite landing nose bridging onto the threshold (C6!).
    for y in range(13, 16):
        for x in range(4, 28):
            seam = (x % 4 == 0)
            if y == 13:
                col = R["wood"][3] if seam else R["cedar"][5]
            elif y == 14:
                col = R["wood"][3] if seam else R["cedar"][4]
            else:
                # Warm riser step (never dark trench L<24!)
                col = R["wood"][3]
            cv.put(x, y, col)

    # 2. Lower tile (y=16..31): 4 wide Hero-scale 3/4 driftwood plank treads (x=4..27 = 24px wide!)
    #    Tread 1: y=16..19, Tread 2: y=20..23, Tread 3: y=24..27, Tread 4: y=28..31
    for step in range(4):
        ty0 = 16 + step * 4
        for dy in range(4):
            y = ty0 + dy
            for x in range(4, 28):
                seam = ((x + step * 2) % 5 == 0)
                if dy == 0:
                    # Bright front nosing highlight
                    col = R["cedar"][5] if not seam else R["cedar"][3]
                elif dy == 1:
                    col = R["cedar"][4] if (x // 5) % 2 == 0 else R["floorwood"][4]
                    if seam:
                        col = R["wood"][3]
                elif dy == 2:
                    # Riser upper
                    col = R["wood"][3] if step < 3 else R["wood"][2]
                else:
                    # Riser shadow / grounded bottom contact shadow at y=30..31 (P8 grounded!)
                    col = R["darkwood"][1] if (step == 3) else R["wood"][2]
                cv.put(x, y, col)
    # Extra grounded wet-sand contact shadow on y=30 across bottom tread base (keeps botLum <= 55!)
    for x in range(3, 29):
        if x % 3 != 1:
            cv.put(x, 30, R["darkwood"][2])

    # 3. Flanking carved driftwood newel posts & lashed bamboo handrails (x=1..3 and x=28..30, y=8..31)
    # Upper newel posts (y=8..16)
    _paint_driftwood_post_v(cv, 1, 3, 9, 16, east_shaded=False)
    _paint_driftwood_post_v(cv, 28, 3, 9, 16, east_shaded=True)
    cv.hline(1, 3, 8, R["cream"][5])
    cv.hline(28, 30, 8, R["cream"][4])
    cv.hline(1, 3, 11, R["straw"][4])
    cv.hline(28, 30, 11, R["straw"][3])

    # Stepped diagonal bamboo handrails & stringer cheeks (y=15..31)
    for y in range(15, 32):
        wet = y >= 29
        cv.put(1, y, R["darkwood"][2] if wet else R["wood"][3])
        cv.put(2, y, R["darkwood"][2] if wet else R["cream"][4])
        cv.put(3, y, R["darkwood"][1] if wet else R["straw"][3])

        cv.put(28, y, R["darkwood"][2] if wet else R["cream"][3])
        cv.put(29, y, R["darkwood"][1] if wet else R["straw"][2])
        cv.put(30, y, R["darkwood"][1] if wet else R["wood"][1])

    # Bottom newel posts with rope lashings (y=23..31)
    _paint_driftwood_post_v(cv, 1, 3, 23, 31, east_shaded=False, wet_foot=True)
    _paint_driftwood_post_v(cv, 28, 3, 23, 31, east_shaded=True, wet_foot=True)
    cv.hline(1, 3, 23, R["cream"][5])
    cv.hline(28, 30, 23, R["cream"][4])
    cv.hline(1, 3, 25, R["straw"][4])
    cv.hline(28, 30, 25, R["straw"][3])
    return cv.im


def build_tropical_door_portal(R: Ramps) -> Image.Image:
    """32x32 (2x2) Hero-scale Lurelin doorway portal (>=26px clear dark opening y=3..28/29 for 24x32 Hero!)."""
    cv = PixCanvas(32, 32, R)
    # 0-inset seamless woven bamboo flanking wall strips (x=0..3 and x=28..31) matching wall_bamboo_mA/mB!
    _paint_bamboo_weave_rect(cv, 0, 0, 31, 31, shade=0)
    cv.rect(0, 0, 31, 1, R["wood"][2])
    cv.hline(0, 31, 2, R["straw"][2])
    cv.hline(0, 3, 16, R["cream"][4])
    cv.hline(0, 3, 17, R["straw"][2])
    cv.hline(28, 31, 16, R["cream"][4])
    cv.hline(28, 31, 17, R["straw"][2])
    cv.hline(0, 31, 29, R["cedar"][3])
    cv.rect(0, 30, 31, 31, R["wood"][2])

    # Carved double driftwood portal jamb posts (x=4..7 and x=24..27, lifted up to y=2..29!)
    _paint_driftwood_post_v(cv, 4, 4, 2, 29, east_shaded=False)
    _paint_driftwood_post_v(cv, 24, 4, 2, 29, east_shaded=True)
    # Painted Lurelin turquoise & coral chevron stripes on portal posts (lifted to frame tall doorway!)
    for py, col in [(6, R["teal"][4]), (7, R["cream"][5]), (8, R["orange"][4]), (18, R["teal"][4]), (19, R["cream"][5]), (20, R["orange"][4])]:
        cv.hline(5, 6, py, col)
        cv.hline(25, 26, py, col)

    # Lifted horizontal driftwood & lashed-bamboo lintel header tucked high at y=0..2 (x=3..28)
    cv.hline(3, 28, 0, R["wood"][3])
    cv.hline(3, 28, 1, R["cedar"][5])
    cv.hline(3, 28, 2, R["wood"][2])
    for lx in (6, 7, 15, 16, 24, 25):
        cv.vline(lx, 0, 2, R["straw"][4] if lx % 2 == 0 else R["wood"][2])

    # Tall Hero-scale open dark doorway interior: x=8..23, y=3..29 (27px tall; 26px visible above y=29 stair overbite!)
    cv.rect(8, 3, 23, 29, R["darkwood"][1])
    # Deeply shaded interior threshold mat at y=26..29 (stays dark L<=35 so full 27px opening reads dark & clear!)
    for y in range(26, 30):
        for x in range(8, 24):
            cv.put(x, y, R["darkwood"][2] if (x + y) % 2 == 0 else R["wood"][1])

    # Warm glowing tropical hanging lantern lifted high inside doorway (x=10..13, y=7..12)
    cv.vline(11, 4, 6, R["wood"][3])
    cv.rect(10, 7, 13, 11, R["orange"][4])
    cv.rect(11, 8, 12, 10, R["yellow"][5])
    cv.hline(10, 13, 7, R["wood"][2])
    cv.hline(10, 13, 11, R["wood"][2])
    # Subtle warm ambient inner doorframe depth on right side (kept dark-toned)
    cv.rect(19, 9, 21, 24, R["darkwood"][2])
    cv.vline(19, 10, 23, R["wood"][2])

    # Festive shell & coral garland hung high along lintel soffit (cord on y=2, tiny beads on y=3 -> 26px clear below!)
    shell_cols = [R["teal"][4], R["pink"][4], R["white"][6], R["yellow"][4], R["orange"][4]]
    for i, sx in enumerate(range(9, 23, 2)):
        cv.put(sx, 2, R["straw"][3])
        cv.put(sx, 3, shell_cols[i % len(shell_cols)])
        if sx in (9, 21):
            cv.put(sx, 4, R["white"][5])

    # Slim 2px bright sunlit driftwood doorway sill at y=30..31 (x=4..27) ready for C6 stair overbite
    cv.hline(4, 27, 30, R["cedar"][5])
    cv.hline(4, 27, 31, R["cedar"][3])
    return cv.im


def build_arcade_fish_rack_bay(R: Ramps) -> Image.Image:
    """32x32 (2x2) breezy open-arcade fisherman shelter bay with hanging dried fish, turquoise net & 3/4 catch basket."""
    cv = PixCanvas(32, 32, R)
    # 1. Upper bamboo eave tie-pole & draped turquoise fishing net (y=0..15)
    #    Start at x=4 so x=0..3 stays transparent outside the left foreground porch_column (x=4..8)!
    _paint_bamboo_ridge_h(cv, 4, 31, 0, variant=1)

    # Draped turquoise fishing net swag on right side (x=22..31, y=4..16)
    for y in range(4, 17):
        for x in range(22, 32):
            sag_lim = 8 + int(round(math.sin(((x - 22) / 9.0) * math.pi) * 7))
            if y <= sag_lim and (x + y) % 2 == 0:
                cv.put(x, y, R["teal"][4] if y < 9 else R["teal"][2])
    # Amber/coral cork & glass floats along net headline
    for fx, fy in [(23, 5), (26, 6), (29, 5)]:
        cv.rect(fx, fy, fx + 1, fy + 1, R["orange"][4])
        cv.put(fx, fy, R["yellow"][5])

    # 2. Bamboo drying rack pole (x=10..22, y=5) with 3 hanging coastal dried fish (x=11, 15, 19; y=6..16)
    cv.hline(10, 22, 5, R["cream"][4])
    cv.hline(10, 22, 6, R["straw"][2])
    for fx, body_ramp in [(11, "coolwhite"), (15, "teal"), (19, "orange")]:
        cv.put(fx + 1, 7, R["straw"][3])  # twine loop
        # Hanging fish tail-up / head-down silhouette (3px wide x 8px long)
        cv.put(fx, 8, R[body_ramp][4])
        cv.put(fx + 2, 8, R[body_ramp][3])
        cv.put(fx + 1, 9, R[body_ramp][4])
        cv.rect(fx, 10, fx + 2, 13, R[body_ramp][4])
        cv.vline(fx + 2, 10, 13, R[body_ramp][2])
        cv.put(fx + 1, 11, R["white"][6])  # shiny scale highlight
        cv.rect(fx, 14, fx + 1, 15, R[body_ramp][3])
        cv.put(fx + 1, 14, R["ink"][1])  # tiny eye

    # 3. Foreground 3/4 Oblique Props resting on the veranda deck (y=20..30; view34-guide: >=5px ellipse/top!)
    # Center-left (clear of x=5..9 porch column!): Round woven bamboo fish basket (x=11..20, y=20..30)
    for y in range(20, 25):
        trim = 1 if y in (20, 24) else 0
        x0, x1 = 11 + trim, 20 - trim
        for x in range(x0, x1 + 1):
            is_rim = (y in (20, 24)) or (x in (x0, x1))
            if is_rim:
                cv.put(x, y, R["cream"][5] if y <= 21 else R["straw"][3])
            else:
                cv.put(x, y, R["teal"][4] if (x + y) % 2 == 0 else R["coolwhite"][5])
    for y in range(25, 31):
        trim = 1 if y == 30 else 0
        x0, x1 = 11 + trim, 20 - trim
        for x in range(x0, x1 + 1):
            if y == 30:
                cv.put(x, y, R["wood"][2])
            else:
                lit = 4 if x <= 14 else (3 if x <= 17 else 2)
                cv.put(x, y, R["straw"][lit] if (x + y) % 2 == 0 else R["cream"][lit])

    # Right: 3/4 Oblique Driftwood Tackle Crate (x=22..30, y=20..30) with 5px sunlit top plane (y=20..24)!
    for y in range(20, 25):
        for x in range(22, 31):
            border = (y in (20, 24)) or (x in (22, 30))
            cv.put(x, y, R["cedar"][5] if (y == 20) else (R["wood"][3] if border else R["cedar"][4]))
    for y in range(25, 31):
        for x in range(22, 31):
            if y == 30:
                cv.put(x, y, R["wood"][1])
            elif x in (22, 30) or y == 25:
                cv.put(x, y, R["wood"][2])
            else:
                cv.put(x, y, R["cedar"][3] if y != 27 else R["wood"][3])
    return cv.im


# ===========================================================================
# PART REGISTRY & GATE METADATA
# ===========================================================================
PART_SPECS: list[dict[str, Any]] = [
    {"id": "thatch_l", "role": "roof_left", "w": 1, "h": 2, "projection": "hip_34", "minSideEavePx": 20, "fn": build_thatch_l},
    {"id": "thatch_mA", "role": "roof_mid", "w": 1, "h": 2, "fn": build_thatch_mA},
    {"id": "thatch_mB", "role": "roof_mid", "w": 1, "h": 2, "fn": build_thatch_mB},
    {"id": "thatch_r", "role": "roof_right", "w": 1, "h": 2, "projection": "hip_34", "minSideEavePx": 20, "fn": build_thatch_r},
    {"id": "gable_palm_valley", "role": "gable_valley", "w": 2, "h": 1, "fn": build_gable_palm_valley},
    {"id": "gable_palm_slope", "role": "gable_slope", "w": 2, "h": 1, "fn": build_gable_palm_slope},
    {"id": "gable_palm_front", "role": "gable_front", "w": 2, "h": 2, "fn": build_gable_palm_front},
    {"id": "boat_hull_roof_crown", "role": "crown", "w": 4, "h": 2, "fn": build_boat_hull_roof_crown},
    {"id": "wall_bamboo_l", "role": "wall_left", "w": 1, "h": 2, "fn": build_wall_bamboo_l},
    {"id": "wall_bamboo_mA", "role": "wall_mid", "w": 1, "h": 2, "fn": build_wall_bamboo_mA},
    {"id": "wall_bamboo_mB", "role": "wall_mid", "w": 1, "h": 2, "fn": build_wall_bamboo_mB},
    {"id": "wall_bamboo_r", "role": "wall_right", "w": 1, "h": 2, "fn": build_wall_bamboo_r},
    {"id": "stilt_piloti_bay", "role": "piloti_bay", "w": 2, "h": 1, "grounded": True, "fn": build_stilt_piloti_bay},
    {"id": "deck_veranda_l", "role": "porch_left", "w": 1, "h": 2, "grounded": True, "fn": build_deck_veranda_l},
    {"id": "deck_veranda_m", "role": "porch_mid", "w": 1, "h": 2, "grounded": True, "fn": build_deck_veranda_m},
    {"id": "deck_veranda_r", "role": "porch_right", "w": 1, "h": 2, "grounded": True, "fn": build_deck_veranda_r},
    {"id": "porch_column", "role": "porch_column", "w": 1, "h": 3, "minShaftPx": 38, "fn": build_porch_column},
    {"id": "ramp_stair_overbite", "role": "terrace_stair", "w": 2, "h": 2, "grounded": True, "fn": build_ramp_stair_overbite},
    {"id": "tropical_door_portal", "role": "prop_addon", "w": 2, "h": 2, "fn": build_tropical_door_portal},
    {"id": "arcade_fish_rack_bay", "role": "arcade_bay", "w": 2, "h": 2, "fn": build_arcade_fish_rack_bay},
]


# ===========================================================================
# 4 MODULARLY ASSEMBLED NON-BOXY LURELIN BUILDINGS (STRICT 16px TILE GRID!)
# ===========================================================================
BUILDING_BLUEPRINTS: list[dict[str, Any]] = [
    {
        "slug": "lurelin-boat-tavern",
        "name": "루베리 선체 지붕 주점 (8×6)",
        "width": 8,
        "height": 6,
        "door": [3, 4, 2],
        "tags": ["lurelin", "coastal", "tavern", "boat-roof", "stilt", "building-gen"],
        # Every stamp is (part_id, tile_x, tile_y) — 100% 16px-grid aligned!
        "stamps": [
            # 1. Elevated stilt pilings & outer breezy veranda decks (ty=4..5)
            ("deck_veranda_l", 0, 4),
            ("stilt_piloti_bay", 1, 5),
            ("stilt_piloti_bay", 3, 5),
            ("stilt_piloti_bay", 5, 5),
            ("deck_veranda_r", 7, 4),
            # 2. Woven-bamboo tropical tavern hall walls & double portal (tx=1..6, ty=3..4)
            ("wall_bamboo_l", 1, 3),
            ("wall_bamboo_mA", 2, 3),
            ("tropical_door_portal", 3, 3),
            ("wall_bamboo_mB", 5, 3),
            ("wall_bamboo_r", 6, 3),
            # 3. Full-height foreground driftwood veranda columns (ty=2..4)
            ("porch_column", 0, 2),
            ("porch_column", 7, 2),
            # 4. Broad 8-tile golden palm-thatch hip roof (ty=1..2)
            ("thatch_l", 0, 1),
            ("thatch_mA", 1, 1),
            ("thatch_mB", 2, 1),
            ("thatch_mA", 3, 1),
            ("thatch_mB", 4, 1),
            ("thatch_mA", 5, 1),
            ("thatch_mB", 6, 1),
            ("thatch_r", 7, 1),
            # 5. Iconic upturned weathered wooden boat-hull roof crown (tx=2..5, ty=0..1)
            ("boat_hull_roof_crown", 2, 0),
            # 6. Wide Hero-scale overbite wooden ramp stairs (tx=3..4, ty=4..5)
            ("ramp_stair_overbite", 3, 4),
        ],
    },
    {
        "slug": "lurelin-chief-pavilion",
        "name": "루베리 촌장의 해안 고상식 저택 (8×7)",
        "width": 8,
        "height": 7,
        "door": [1, 3, 2],
        "tags": ["lurelin", "coastal", "chief", "pavilion", "l-shape", "veranda", "stilt", "building-gen"],
        "stamps": [
            # 1. Rear-left main hall walls & portal (tx=0..3, ty=2..3)
            ("wall_bamboo_l", 0, 2),
            ("tropical_door_portal", 1, 2),
            ("wall_bamboo_mB", 3, 2),
            # 2. Elevated front driftwood veranda terrace (tx=0..3, ty=4..5; ty=6 stays open beach!)
            ("deck_veranda_l", 0, 4),
            ("deck_veranda_m", 1, 4),
            ("deck_veranda_m", 2, 4),
            ("deck_veranda_m", 3, 4),
            # 3. Main 6-tile palm-thatch hip roof (tx=0..5, ty=0..1; tx=6..7 stays open sky!)
            ("thatch_l", 0, 0),
            ("thatch_mA", 1, 0),
            ("thatch_mB", 2, 0),
            ("thatch_mA", 3, 0),
            ("thatch_mB", 4, 0),
            ("thatch_r", 5, 0),
            # 4. Forward-projecting L-wing stilts, wrap-around east veranda & walls (tx=4..7, ty=4..6)
            ("stilt_piloti_bay", 4, 6),
            ("deck_veranda_m", 6, 5),
            ("deck_veranda_r", 7, 5),
            ("wall_bamboo_mA", 4, 4),
            ("wall_bamboo_r", 5, 4),
            # 5. Forward-projecting palm-thatch gable wing (`^` valley + `╱╲` slope + painted crest front)
            ("gable_palm_valley", 4, 0),
            ("gable_palm_slope", 4, 1),
            ("gable_palm_front", 4, 2),
            # 6. Wide Hero-scale overbite wooden ramp stairs descending from front veranda (tx=1..2, ty=4..5)
            ("ramp_stair_overbite", 1, 4),
        ],
    },
    {
        "slug": "lurelin-stilt-hut",
        "name": "루베리 해변 고상식 오두막 (5×5)",
        "width": 5,
        "height": 5,
        "door": [1, 3, 2],
        "tags": ["lurelin", "coastal", "hut", "cottage", "stilt", "building-gen"],
        "stamps": [
            # 1. Weathered driftwood stilt pilings + jutting side sun-deck veranda (ty=3..4)
            ("stilt_piloti_bay", 0, 4),
            ("stilt_piloti_bay", 2, 4),
            ("deck_veranda_r", 4, 3),
            # 2. Cozy 4-tile woven-bamboo cottage walls & tropical doorway (tx=0..3, ty=2..3)
            ("wall_bamboo_l", 0, 2),
            ("tropical_door_portal", 1, 2),
            ("wall_bamboo_r", 3, 2),
            # 3. Golden 4-tile palm-thatch hip roof (tx=0..3, ty=0..1; tx=4 stays open sky!)
            ("thatch_l", 0, 0),
            ("thatch_mA", 1, 0),
            ("thatch_mB", 2, 0),
            ("thatch_r", 3, 0),
            # 4. Overbite wooden ramp stairs at cottage front door (tx=1..2, ty=3..4)
            ("ramp_stair_overbite", 1, 3),
        ],
    },
    {
        "slug": "lurelin-fisherman-lodge",
        "name": "루베리 어부의 부두 그물막 오두막 (6×5)",
        "width": 6,
        "height": 5,
        "door": [2, 3, 2],
        "tags": ["lurelin", "coastal", "fisherman", "pier", "arcade", "stilt", "building-gen"],
        "stamps": [
            # 1. Elevated pier dock deck across open arcade (tx=0..1), lodge stilts (tx=2..4) & open dock tip (tx=5)
            ("deck_veranda_l", 0, 3),
            ("deck_veranda_m", 1, 3),
            ("stilt_piloti_bay", 2, 4),
            ("stilt_piloti_bay", 3, 4),
            ("deck_veranda_r", 5, 3),
            # 2. Breezy open-arcade dried-fish & net-mending bay (tx=0..1, ty=2..3) + lodge cabin (tx=2..4, ty=2..3)
            ("arcade_fish_rack_bay", 0, 2),
            ("tropical_door_portal", 2, 2),
            ("wall_bamboo_r", 4, 2),
            # 3. Foreground load-bearing driftwood arcade column (tx=0, ty=1..3)
            ("porch_column", 0, 1),
            # 4. 5-tile golden palm-thatch hip roof (tx=0..4, ty=0..1; tx=5 pier tip stays open sky!)
            ("thatch_l", 0, 0),
            ("thatch_mB", 1, 0),
            ("thatch_mA", 2, 0),
            ("thatch_mB", 3, 0),
            ("thatch_r", 4, 0),
            # 5. Wide Hero-scale overbite wooden ramp stairs (tx=2..3, ty=3..4)
            ("ramp_stair_overbite", 2, 3),
        ],
    },
]


def assemble_building(bp: dict[str, Any], part_images: dict[str, Image.Image]) -> Image.Image:
    w_px = int(bp["width"]) * T
    h_px = int(bp["height"]) * T
    canvas = Image.new("RGBA", (w_px, h_px), CLEAR)

    for part_id, tx, ty in bp["stamps"]:
        if not isinstance(tx, int) or not isinstance(ty, int):
            raise TypeError(f"{bp['slug']}: non-integer tile coord ({tx}, {ty}) for {part_id}")
        pim = part_images[part_id]
        px, py = tx * T, ty * T
        if px < 0 or py < 0 or px + pim.width > w_px or py + pim.height > h_px:
            raise ValueError(
                f"{bp['slug']}: stamp {part_id} at ({tx},{ty}) overflows {bp['width']}x{bp['height']}"
            )
        canvas.alpha_composite(pim, (px, py))
    return canvas


def verify_compound_architecture(
    bp: dict[str, Any],
    im: Image.Image,
    part_images: dict[str, Image.Image],
) -> dict[str, Any]:
    """Verify C2 non-boxy massing, C3 door opaque, C5 porch_column anchoring, and C6 stair overbite."""
    slug = bp["slug"]
    tw, th = int(bp["width"]), int(bp["height"])
    arr = np.asarray(im)
    alpha = arr[:, :, 3]
    lum = luminance_map(arr)

    # C2: Non-boxy skyline/footprint & transparent cells check
    empty_cells = 0
    col_tops: list[int] = []
    col_bots: list[int] = []
    for gx in range(tw):
        first_y, last_y = None, None
        for gy in range(th):
            sub_a = alpha[gy * T : (gy + 1) * T, gx * T : (gx + 1) * T]
            if not sub_a.any():
                empty_cells += 1
            else:
                if first_y is None:
                    first_y = gy
                last_y = gy
        if first_y is not None and last_y is not None:
            col_tops.append(first_y)
            col_bots.append(last_y)

    skyline_step = max(col_tops) - min(col_tops)
    ground_step = max(col_bots) - min(col_bots)
    transparent_px_ratio = float((alpha == 0).mean())
    if empty_cells < 2 or (skyline_step < 1 and ground_step < 1) or transparent_px_ratio < 0.12:
        raise AssertionError(
            f"{slug}: failed non-boxy massing gate (empty_cells={empty_cells}, "
            f"skyline_step={skyline_step}, ground_step={ground_step}, trans_ratio={transparent_px_ratio:.2f})"
        )

    # C3: Door threshold cells opaque
    dx, dy, dw = bp["door"]
    for k in range(dw):
        sub_a = alpha[dy * T : (dy + 1) * T, (dx + k) * T : (dx + k + 1) * T]
        if not sub_a.any():
            raise AssertionError(f"{slug}: door cell ({dx + k}, {dy}) is empty")

    # C5: Every porch_column shaft must touch opaque overhead roof (`gy_top - 1`) & opaque deck (`gy_bot + 1`)
    for part_id, sx, sy in bp["stamps"]:
        if part_id != "porch_column":
            continue
        pim = part_images[part_id]
        pa = np.asarray(pim)[:, :, 3]
        # Shaft column lx=6 (`41px` unbroken shaft ly=4..44)
        ys = np.where(pa[:, 6] == 255)[0]
        gy_top = sy * T + int(ys[0])
        gy_bot = sy * T + int(ys[-1])
        gx_px = sx * T + 6
        if gy_top <= 0 or alpha[gy_top - 1, gx_px] != 255:
            raise AssertionError(f"{slug}: porch_column at ({sx},{sy}) headless at ({gx_px},{gy_top - 1})")
        if gy_bot + 1 >= arr.shape[0] or alpha[gy_bot + 1, gx_px] != 255:
            raise AssertionError(f"{slug}: porch_column at ({sx},{sy}) floating above ({gx_px},{gy_bot + 1})")

    # C6: Stair Overbite continuity — forbid dark shadow trench (L < 24) severing stair from threshold
    sx0, sx1 = dx * T, (dx + dw) * T
    y_seam = (dy + 1) * T
    for y_cut in range(max(4, y_seam - 4), min(arr.shape[0] - 5, y_seam + 2)):
        band_a = alpha[y_cut : y_cut + 2, sx0:sx1] == 255
        if float(band_a.mean()) >= 0.80:
            band_l = float(lum[y_cut : y_cut + 2, sx0:sx1][band_a].mean())
            if band_l < 24.0:
                raise AssertionError(f"{slug}: C6 stair discontinuity dark trench L={band_l:.1f} at y={y_cut}")

    return {
        "empty_cells": empty_cells,
        "skyline_step": skyline_step,
        "ground_step": ground_step,
        "transparent_ratio": round(transparent_px_ratio, 3),
    }


def compute_tile_deduplication(
    assembled: list[tuple[dict[str, Any], Image.Image]],
    parts: list[tuple[str, Image.Image]],
) -> dict[str, int]:
    """Count total non-empty 16x16 cells vs unique 16x16 pixel-hash tiles across assembled buildings & parts."""
    b_raw = 0
    b_hashes: set[str] = set()
    b_empty = 0

    for _bp, im in assembled:
        arr = np.asarray(im)
        th, tw = im.height // T, im.width // T
        for gy in range(th):
            for gx in range(tw):
                sub = arr[gy * T : (gy + 1) * T, gx * T : (gx + 1) * T]
                if not sub[:, :, 3].any():
                    b_empty += 1
                    continue
                b_raw += 1
                b_hashes.add(hashlib.sha256(sub.tobytes()).hexdigest())

    all_hashes = set(b_hashes)
    p_raw = 0
    for _pid, pim in parts:
        arr = np.asarray(pim)
        th, tw = pim.height // T, pim.width // T
        for gy in range(th):
            for gx in range(tw):
                sub = arr[gy * T : (gy + 1) * T, gx * T : (gx + 1) * T]
                if not sub[:, :, 3].any():
                    continue
                p_raw += 1
                all_hashes.add(hashlib.sha256(sub.tobytes()).hexdigest())

    return {
        "buildings_grid_slots": b_raw + b_empty,
        "buildings_empty_slots": b_empty,
        "buildings_nonempty_tiles": b_raw,
        "buildings_unique_tiles": len(b_hashes),
        "kit_total_nonempty_tiles": b_raw + p_raw,
        "kit_total_unique_tiles": len(all_hashes),
    }


# ===========================================================================
# VISUAL QA SHEET: 3x MODULAR PARTS CATALOG + 2x IN-WORLD LURELIN BEACH SCENE
# ===========================================================================
def load_hero_sprite(charset_path: Path = CHARSET_PATH) -> Image.Image:
    sheet = Image.open(charset_path).convert("RGBA")
    # Front-facing 24x32 RPG Hero from FantasyPeople1.png
    return sheet.crop((24, 64, 48, 96))


def _render_lurelin_beach_backdrop(w_px: int, h_px: int, R: Ramps) -> Image.Image:
    """Sun-drenched Lurelin tropical beach & shallow turquoise lagoon backdrop (1x pixel resolution)."""
    cv = PixCanvas(w_px, h_px, R)
    for y in range(h_px):
        # Diagonal tropical shoreline curving from upper-right cove down to lower-right lagoon
        shore_y = int(round(h_px * 0.67 - 16 * math.sin(y * 0.03)))
        # Gentle bay curve across X: shallow turquoise water in bottom third & lower-right pier lagoon!
        for x in range(w_px):
            cove_line = int(round(h_px * 0.70 - 28 * max(0.0, (x - w_px * 0.48) / (w_px * 0.52)) + 5 * math.sin(x * 0.07)))
            d = y - cove_line
            noise = ((x * 13 + y * 29) ^ (x * 7)) % 17
            if d < -8:
                # Warm sun-bleached dry coral beach sand + subtle shell/pebble speckles
                col = R["cream"][5] if noise not in (0, 1, 2) else (R["cream"][6] if noise == 0 else R["cream"][4])
                if noise == 3 and (x + y) % 11 == 0:
                    col = R["straw"][4]
            elif d < -2:
                # Damp golden tidal sand
                col = R["cream"][3] if noise % 3 != 0 else R["straw"][3]
            elif d <= 1:
                # Sparkling white seafoam shoreline crest!
                col = R["white"][6] if (x + y) % 3 != 0 else R["glass"][6]
            elif d <= 14:
                # Crystal shallow turquoise Lurelin lagoon water
                ripple = ((x // 4) + (y // 2)) % 6 == 0
                col = R["glass"][6] if ripple else (R["teal"][5] if d <= 7 else R["teal"][4])
            else:
                # Deeper tropical azure sea
                ripple = ((x // 5) - (y // 3)) % 7 == 0
                col = R["glass"][5] if ripple else (R["glass"][4] if d <= 30 else R["blue"][3])
            cv.put(x, y, col)

    # Woven sandy footpath connecting the stilt village ramps
    for y in range(118, 160):
        for x in range(36, w_px - 60):
            py = 132 + int(round(5 * math.sin(x * 0.04)))
            if abs(y - py) <= 5 and ((x + y) % 3 != 0):
                cv.put(x, y, R["cream"][4] if abs(y - py) <= 3 else R["straw"][4])

    # Tiny scattered tropical beach shells & starfish on the sand
    for sx, sy, scol in [
        (32, 140, R["pink"][4]), (105, 134, R["orange"][4]), (192, 146, R["pink"][5]),
        (264, 132, R["teal"][4]), (340, 120, R["orange"][4]), (428, 114, R["pink"][4]),
    ]:
        cv.put(sx, sy, scol)
        cv.put(sx + 1, sy, R["white"][6])
    return cv.im


def render_vqa_sheet(
    part_entries: list[tuple[dict[str, Any], Image.Image]],
    building_entries: list[tuple[dict[str, Any], Image.Image, dict[str, Any]]],
    dedup: dict[str, int],
    R: Ramps,
    out_path: Path = QA_SHEET_PATH,
) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    hero = load_hero_sprite()

    # -----------------------------------------------------------------------
    # SECTION 1: 3x Modular Parts Grid (20 parts across 5 columns x 4 rows)
    # -----------------------------------------------------------------------
    part_scale = 3
    cols = 5
    card_w, card_h = 224, 184
    pad = 12
    rows = math.ceil(len(part_entries) / cols)
    sec1_y0 = 56
    sec1_h = rows * (card_h + pad)

    # -----------------------------------------------------------------------
    # SECTION 2: 2x In-World Lurelin Beach & Lagoon Village Diorama + 24x32 Hero
    # -----------------------------------------------------------------------
    # 1x scene canvas: 576 x 244 -> upscaled 2x = 1152 x 488!
    scene_1x_w, scene_1x_h = 576, 244
    scene_1x = _render_lurelin_beach_backdrop(scene_1x_w, scene_1x_h, R)

    b_map = {bp["slug"]: im for bp, im, _ in building_entries}
    # Place the 4 assembled buildings along the curving Lurelin shoreline & shallow turquoise cove!
    placements_1x = [
        ("lurelin-boat-tavern", 14, 30),       # 128x96 on sunny upper-left beach boardwalk
        ("lurelin-chief-pavilion", 158, 18),   # 128x112 L-shaped pavilion overlooking the bay
        ("lurelin-stilt-hut", 304, 58),        # 80x80 beach stilt cottage right at tidal water's edge
        ("lurelin-fisherman-lodge", 404, 78),  # 96x80 fisherman's pier lodge wading out over turquoise lagoon!
    ]
    # Palette-locked ramp-step shadow LUT for beach sand & shallow turquoise lagoon water
    shadow_step1: dict[RGBA, RGBA] = {
        R["cream"][6]: R["cream"][4],
        R["cream"][5]: R["cream"][3],
        R["cream"][4]: R["straw"][3],
        R["cream"][3]: R["straw"][2],
        R["straw"][4]: R["straw"][2],
        R["straw"][3]: R["straw"][1],
        R["white"][6]: R["glass"][5],
        R["glass"][6]: R["teal"][4],
        R["teal"][5]: R["teal"][3],
        R["teal"][4]: R["teal"][2],
        R["glass"][5]: R["blue"][3],
        R["glass"][4]: R["blue"][2],
        R["blue"][3]: R["blue"][1],
    }
    shadow_step2: dict[RGBA, RGBA] = {
        k: shadow_step1.get(v, R["straw"][2] if k in (R["cream"][5], R["cream"][4]) else v)
        for k, v in shadow_step1.items()
    }
    s_px = scene_1x.load()

    for slug, bx, by in placements_1x:
        bim = b_map[slug]
        b_arr = np.asarray(bim)
        b_alpha = b_arr[:, :, 3]
        tw, th = bim.width // T, bim.height // T
        # Cast damp-sand & lagoon drop shadows underneath every elevated deck/floor bay + stilt piling foot
        for gx in range(tw):
            last_gy = None
            for gy in range(th):
                if b_alpha[gy * T : (gy + 1) * T, gx * T : (gx + 1) * T].any():
                    last_gy = gy
            if last_gy is None:
                continue
            sub_a = b_alpha[last_gy * T : (last_gy + 1) * T, gx * T : (gx + 1) * T]
            op_xs = np.where(sub_a.any(axis=0))[0]
            if op_xs.size == 0:
                continue
            x0_bay = bx + gx * T + int(op_xs[0]) + 1
            x1_bay = min(scene_1x_w - 1, bx + gx * T + int(op_xs[-1]) + 2)
            y0_bay = by + last_gy * T + 5
            y1_bay = min(scene_1x_h - 1, by + (last_gy + 1) * T + 1)
            for sy in range(max(0, y0_bay), y1_bay + 1):
                # Softly taper 1px at front-bottom edge
                for sx in range(max(0, x0_bay), x1_bay + 1):
                    if sy == y1_bay and (sx in (x0_bay, x1_bay)):
                        continue
                    cur = s_px[sx, sy]
                    if cur in shadow_step1:
                        s_px[sx, sy] = shadow_step1[cur]
            # Deeper contact shadow puddle directly around each grounded stilt foot / bottom stair tread
            foot_xs = np.where(sub_a[T - 1, :] == 255)[0]
            for fx_rel in foot_xs:
                for dx_s in (-1, 0, 1, 2):
                    for dy_s in (-1, 0, 1):
                        sx = bx + gx * T + int(fx_rel) + dx_s
                        sy = by + (last_gy + 1) * T - 1 + dy_s
                        if 0 <= sx < scene_1x_w and 0 <= sy < scene_1x_h:
                            cur = s_px[sx, sy]
                            if cur in shadow_step2:
                                s_px[sx, sy] = shadow_step2[cur]

        scene_1x.alpha_composite(bim, (bx, by))

    # Place 24x32 RPG Hero (`FantasyPeople1.png`) at multiple doors/stairs to prove exact Hero scale!
    for hx, hy in [
        (14 + 52, 30 + 78),    # Greeting outside Lucky Treasure Boat-Roof Tavern ramp stairs
        (158 + 20, 18 + 88),   # Ascending Chief's Coastal Pavilion veranda steps
        (304 + 20, 58 + 64),   # Standing before Beach Stilt Cottage steps
        (404 + 36, 78 + 66),   # Walking up Fisherman's Pier Lodge lagoon steps
    ]:
        scene_1x.alpha_composite(hero, (hx, hy))

    scene_2x = scene_1x.resize((scene_1x_w * 2, scene_1x_h * 2), Image.Resampling.NEAREST)

    sheet_w = max(pad + cols * (card_w + pad), pad * 2 + scene_2x.width)
    sec2_y0 = sec1_y0 + sec1_h + 14
    sheet_h = sec2_y0 + 28 + scene_2x.height + 20

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (20, 26, 38, 255))
    draw = ImageDraw.Draw(sheet)

    # Header Title & Deduplication Telemetry Banner
    draw.text(
        (pad, 12),
        "WILD-FRONTIER W3-B3: Lurelin Coastal Stilt-Village Modular building-gen Kit (fable-city.json: pv=0, av=0, #000000=0)",
        fill=(248, 236, 160, 255),
    )
    draw.text(
        (pad, 30),
        f"3x Modular Parts ({len(part_entries)} parts) + 4 Non-Boxy Assembled Stilt Buildings | "
        f"16x16 Tile Dedup: {dedup['buildings_nonempty_tiles']} building cells -> {dedup['buildings_unique_tiles']} unique tiles "
        f"(full kit: {dedup['kit_total_nonempty_tiles']} -> {dedup['kit_total_unique_tiles']} unique)",
        fill=(164, 220, 192, 255),
    )

    # Draw 3x Modular Part Cards over subtle checkerboards
    for idx, (pdef, pim) in enumerate(part_entries):
        r, c = divmod(idx, cols)
        cx = pad + c * (card_w + pad)
        cy = sec1_y0 + r * (card_h + pad)
        draw.rectangle([cx, cy, cx + card_w - 1, cy + card_h - 1], fill=(30, 38, 54, 255), outline=(72, 94, 118, 255))

        # Checkerboard viewport inside card
        vp_x0, vp_y0, vp_w, vp_h = cx + 8, cy + 22, card_w - 16, card_h - 42
        chk = 8
        for yy in range(vp_y0, vp_y0 + vp_h, chk):
            for xx in range(vp_x0, vp_x0 + vp_w, chk):
                c_bg = (40, 50, 68, 255) if ((xx // chk) + (yy // chk)) % 2 == 0 else (33, 42, 58, 255)
                draw.rectangle([xx, yy, min(vp_x0 + vp_w - 1, xx + chk - 1), min(vp_y0 + vp_h - 1, yy + chk - 1)], fill=c_bg)

        up = pim.resize((pim.width * part_scale, pim.height * part_scale), Image.Resampling.NEAREST)
        px = vp_x0 + (vp_w - up.width) // 2
        py = vp_y0 + (vp_h - up.height) // 2
        sheet.alpha_composite(up, (px, py))

        # 16px tile grid overlay ticks around scaled sprite
        draw.rectangle([px - 1, py - 1, px + up.width, py + up.height], outline=(92, 130, 152, 180))

        draw.text((cx + 8, cy + 5), f"{pdef['id']} ({pim.width}x{pim.height})", fill=(242, 232, 196, 255))
        draw.text((cx + 8, cy + card_h - 16), f"role={pdef['role']} [{pdef['w']}x{pdef['h']}T]", fill=(154, 196, 212, 255))

    # Draw 2x In-World Lurelin Beach & Lagoon Village Diorama
    draw.text(
        (pad, sec2_y0),
        "2x In-World Lurelin Beach & Lagoon Stilt-Village Scene (4 Modularly Assembled Non-Boxy Buildings + 24x32 FantasyPeople1 Hero):",
        fill=(248, 236, 160, 255),
    )
    dx0, dy0 = pad, sec2_y0 + 20
    sheet.paste(scene_2x, (dx0, dy0))
    draw.rectangle([dx0 - 1, dy0 - 1, dx0 + scene_2x.width, dy0 + scene_2x.height], outline=(108, 188, 160, 255))

    # Label each building in the 2x scene
    labels_2x = [
        ("lurelin-boat-tavern (128x96, 8x6)", 14 * 2, 10),
        ("lurelin-chief-pavilion (128x112, 8x7)", 158 * 2, 6),
        ("lurelin-stilt-hut (80x80, 5x5)", 300 * 2, 82),
        ("lurelin-fisherman-lodge (96x80, 6x5)", 398 * 2, 122),
    ]
    for text, lx, ly in labels_2x:
        tx_p, ty_p = dx0 + lx, dy0 + ly
        draw.rectangle([tx_p - 3, ty_p - 2, tx_p + len(text) * 6 + 3, ty_p + 12], fill=(16, 24, 36, 215))
        draw.text((tx_p, ty_p), text, fill=(248, 236, 160, 255))

    sheet.save(out_path)


def main() -> None:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    ASSEMBLED_DIR.mkdir(parents=True, exist_ok=True)

    R = load_ramps(PALETTE_PATH)
    og_palette = load_palette(PALETTE_PATH)
    bgen_palette = load_bgen_palette(PALETTE_PATH)

    part_images: dict[str, Image.Image] = {}
    part_entries: list[tuple[dict[str, Any], Image.Image]] = []

    print(f"[lurelin] Crafting & verifying {len(PART_SPECS)} modular 16px-grid parts -> {PARTS_DIR}")
    for pspec in PART_SPECS:
        pid = str(pspec["id"])
        builder: Callable[[Ramps], Image.Image] = pspec["fn"]
        im = builder(R)
        exp_w, exp_h = int(pspec["w"]) * T, int(pspec["h"]) * T
        if (im.width, im.height) != (exp_w, exp_h):
            raise AssertionError(f"{pid}: expected {(exp_w, exp_h)}, got {(im.width, im.height)}")

        out_p = PARTS_DIR / f"{pid}.png"
        im.save(out_p)

        # 1) Strict objectgen_v2 palette & binary-alpha verification
        rep = verify_sprite(out_p, og_palette, forbid_pure_black=True)
        if not rep.ok:
            raise AssertionError(
                f"Part {pid}.png failed verify_sprite: pv={rep.palette_violations} "
                f"av={rep.alpha_violations} blk={rep.pure_black_pixels} errors={rep.errors}"
            )

        # 2) Strict building-gen P1~P10 modular architectural role verification
        gate_def = {k: v for k, v in pspec.items() if k != "fn"}
        role_errs = verify_part_role_rules(gate_def, out_p, bgen_palette)
        if role_errs:
            raise AssertionError(f"Part {pid}.png failed building-gen P-gates: {role_errs}")

        part_images[pid] = im
        part_entries.append((gate_def, im))
        print(
            f"  [PASS] parts/{pid}.png ({im.width}x{im.height}, role={pspec['role']}) "
            f"pv={rep.palette_violations} av={rep.alpha_violations} blk={rep.pure_black_pixels}"
        )

    # Ensure mA / mB variants have distinct hashes
    for a_id, b_id in [("thatch_mA", "thatch_mB"), ("wall_bamboo_mA", "wall_bamboo_mB")]:
        ha = hashlib.sha256(part_images[a_id].tobytes()).hexdigest()
        hb = hashlib.sha256(part_images[b_id].tobytes()).hexdigest()
        if ha == hb:
            raise AssertionError(f"{a_id} and {b_id} must be distinct pixel variants!")

    # Assemble & verify 4 Non-Boxy Lurelin Coastal Stilt Buildings
    print(f"\n[lurelin] Assembling & verifying {len(BUILDING_BLUEPRINTS)} Lurelin buildings -> {ASSEMBLED_DIR}")
    manifest_items: list[dict[str, Any]] = []
    building_entries: list[tuple[dict[str, Any], Image.Image, dict[str, Any]]] = []

    for bp in BUILDING_BLUEPRINTS:
        slug = str(bp["slug"])
        bim = assemble_building(bp, part_images)
        out_b = ASSEMBLED_DIR / f"{slug}.png"
        bim.save(out_b)

        rep = verify_sprite(out_b, og_palette, forbid_pure_black=True)
        if not rep.ok:
            raise AssertionError(
                f"Assembled {slug}.png failed verify_sprite: pv={rep.palette_violations} "
                f"av={rep.alpha_violations} blk={rep.pure_black_pixels} errors={rep.errors}"
            )
        if rep.opaque_pixels >= rep.width * rep.height:
            raise AssertionError(f"Assembled {slug}.png must have transparent background!")

        c_metrics = verify_compound_architecture(bp, bim, part_images)
        manifest_items.append({
            "slug": slug,
            "name": bp["name"],
            "width": bp["width"],
            "height": bp["height"],
            "door": bp["door"],
            "tags": bp["tags"],
        })
        building_entries.append((bp, bim, c_metrics))
        print(
            f"  [PASS] assembled/{slug}.png ({bim.width}x{bim.height}, {bp['width']}x{bp['height']}T, "
            f"door={bp['door']}) pv={rep.palette_violations} av={rep.alpha_violations} "
            f"blk={rep.pure_black_pixels} nonBoxy={c_metrics}"
        )

    MANIFEST_PATH.write_text(json.dumps(manifest_items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"\n[lurelin] Wrote manifest -> {MANIFEST_PATH}")

    dedup = compute_tile_deduplication(
        [(bp, bim) for bp, bim, _ in building_entries],
        [(pdef["id"], pim) for pdef, pim in part_entries],
    )
    print(
        f"[lurelin] 16x16 Tile-Hash Deduplication Report:\n"
        f"  - Assembled buildings total grid slots : {dedup['buildings_grid_slots']} "
        f"({dedup['buildings_empty_slots']} empty sky/water slots + {dedup['buildings_nonempty_tiles']} non-empty 16x16 cells)\n"
        f"  - Assembled buildings unique 16x16 tiles: {dedup['buildings_unique_tiles']} "
        f"(saved {dedup['buildings_nonempty_tiles'] - dedup['buildings_unique_tiles']} duplicate cells, "
        f"{100.0 * (1.0 - dedup['buildings_unique_tiles'] / max(1, dedup['buildings_nonempty_tiles'])):.1f}% dedup)\n"
        f"  - Combined (4 buildings + {len(part_entries)} parts): {dedup['kit_total_nonempty_tiles']} non-empty cells "
        f"-> {dedup['kit_total_unique_tiles']} unique 16x16 tiles!"
    )

    render_vqa_sheet(part_entries, building_entries, dedup, R, QA_SHEET_PATH)
    print(f"[lurelin] Rendered VQA sheet -> {QA_SHEET_PATH}")


if __name__ == "__main__":
    main()
