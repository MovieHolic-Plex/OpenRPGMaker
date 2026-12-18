#!/usr/bin/env python3
"""100% Original Fable-DNA 64x96 Monumental Sheer Cliff 19-Piece Kit — BoTW Biome #6:
Akkala Autumn Maple Highlands (`sheer-akkala`).

Authors all 19 sheer terrain PNGs from scratch in `tiledata/fable-dna-akkala/sheer/`,
plus `tiledata/fable-dna-akkala/ramps.json` and a 2x contact sheet `akkala_kit_2x.png`.

Strictly locked to the 27-color Akkala Fable-DNA palette:
  - pv = 0 (zero off-palette pixels)
  - av = 0 (strictly binary alpha 0 | 255)
  - #000000 = 0px
  - Fable-DNA contrast & painterly smoothness (dark_pct 18..40%, adj_dl 8..22, wrap_dl < 30)
"""
from __future__ import annotations

import json
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[3]
BIOME_DIR = ROOT / "tiledata" / "fable-dna-akkala"
OUT_DIR = BIOME_DIR / "sheer"

# ---------------------------------------------------------------------------
# STRICT LOCKED AKKALA FABLE-DNA PALETTE (27 colors, #000000 forbidden)
# ---------------------------------------------------------------------------
PLUM_INK = [
    "#140b14",  # V0 deepest plum-umber tectonic void (luma ~14.7)
    "#24141e",  # V1 deep violet-umber overhang shadow / iron core (luma ~25.9)
    "#341e25",  # V2 warm plum-umber rock crevice shadow (luma ~37.4)
    "#4d2f33",  # V3 deep highland heather / umber penumbra (luma ~56.4)
]
HIGHLAND_ROCK = [
    "#5a3c38",  # R0 dark undercut russet-umber rock
    "#6f4e45",  # R1 shaded east weathered terracotta-taupe facet
    "#856252",  # R2 warm russet-taupe highland cliff body
    "#9d7964",  # R3 mid weathered highland stone cleavage plane
    "#b49178",  # R4 sunlit warm slate-taupe rock face
    "#cbb094",  # R5 upper sunlit weathered buff-stone bevel
    "#e0ccb0",  # R6 crisp highland granite crown highlight
]
AUTUMN_MAPLE = [
    "#6e1c24",  # M0 deep crimson-garnet foliage shade & highland heather
    "#9c2824",  # M1 rich Akkala crimson maple cluster
    "#c44424",  # M2 vivid scarlet-vermilion autumn foliage
    "#de6c28",  # M3 fiery burnt-orange autumn turf & maple
    "#f09c38",  # M4 warm golden-amber autumn crown & leaf drift
    "#fad064",  # M5 bright sunlit golden maple highlight
]
STREAM_WATER = [
    "#1c4878",  # W0 deep cerulean mountain pool edge & shadow streak
    "#2d6ea8",  # W1 clear autumn mountain stream cerulean trough
    "#4c98d4",  # W2 crisp sunlit cerulean cascade body
    "#88ccf0",  # W3 luminous aerated mountain stream ribbon
    "#eef8ff",  # W4 bright white foam crest & splash spray
]
CITADEL_TIMBER = [
    "#3d2218",  # T0 dark charred cedar / weathered iron-brown shadow
    "#613822",  # T1 shaded autumn cedar beam / stair riser
    "#8a5430",  # T2 mid warm autumn cedar plank & hemp rope
    "#b57c48",  # T3 sunlit cedar timber slat & braided rope
    "#dbb074",  # T4 bright worn cedar nosing & sunlit rope highlight
]

ALL_HEX = PLUM_INK + HIGHLAND_ROCK + AUTUMN_MAPLE + STREAM_WATER + CITADEL_TIMBER


def hx(c: str) -> tuple[int, int, int]:
    c = c.lstrip("#")
    return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16))


V_RGB = [hx(c) for c in PLUM_INK]
R_RGB = [hx(c) for c in HIGHLAND_ROCK]
M_RGB = [hx(c) for c in AUTUMN_MAPLE]
W_RGB = [hx(c) for c in STREAM_WATER]
T_RGB = [hx(c) for c in CITADEL_TIMBER]
ROCK11_RGB = V_RGB + R_RGB  # 11-step dark-to-light Akkala highland rock ramp
PALETTE_SET = {hx(c) for c in ALL_HEX}


# ---------------------------------------------------------------------------
# DETERMINISTIC NOISE & GEOMETRY PRIMITIVES
# ---------------------------------------------------------------------------
def hash2(ix: int, iy: int, seed: int = 0) -> float:
    n = (int(ix) * 374761393 + int(iy) * 668265263 + int(seed) * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    n = n ^ (n >> 16)
    return (n & 0xFFFFFF) / float(0x1000000)


def smoothstep(e0: float, e1: float, x: float) -> float:
    t = max(0.0, min(1.0, (x - e0) / max(1e-6, e1 - e0)))
    return t * t * (3.0 - 2.0 * t)


def value_noise_periodic_x(
    x: float, y: float, period_x: int, scale_x: float, scale_y: float, seed: int
) -> float:
    """Smooth 2D value noise periodic in x with period `period_x`."""
    nx_cells = max(1, round(period_x / scale_x))
    fx = (x / period_x) * nx_cells
    fy = y / scale_y
    ix0 = math.floor(fx)
    iy0 = math.floor(fy)
    tx = fx - ix0
    ty = fy - iy0
    ux = tx * tx * (3.0 - 2.0 * tx)
    uy = ty * ty * (3.0 - 2.0 * ty)

    ix0_m = ix0 % nx_cells
    ix1_m = (ix0 + 1) % nx_cells
    v00 = hash2(ix0_m, iy0, seed)
    v10 = hash2(ix1_m, iy0, seed)
    v01 = hash2(ix0_m, iy0 + 1, seed)
    v11 = hash2(ix1_m, iy0 + 1, seed)
    a = v00 + (v10 - v00) * ux
    b = v01 + (v11 - v01) * ux
    return a + (b - a) * uy


def value_noise_2d(x: float, y: float, scale_x: float, scale_y: float, seed: int) -> float:
    fx = x / scale_x
    fy = y / scale_y
    ix0 = math.floor(fx)
    iy0 = math.floor(fy)
    tx = fx - ix0
    ty = fy - iy0
    ux = tx * tx * (3.0 - 2.0 * tx)
    uy = ty * ty * (3.0 - 2.0 * ty)
    v00 = hash2(ix0, iy0, seed)
    v10 = hash2(ix0 + 1, iy0, seed)
    v01 = hash2(ix0, iy0 + 1, seed)
    v11 = hash2(ix0 + 1, iy0 + 1, seed)
    a = v00 + (v10 - v00) * ux
    b = v01 + (v11 - v01) * ux
    return a + (b - a) * uy


def wrap_dx(x: float, cx: float, w: int = 64) -> float:
    d = (x - cx) % w
    if d > w * 0.5:
        d -= w
    return d


# ---------------------------------------------------------------------------
# MONUMENTAL AKKALA ANGULAR HIGHLAND CLIFF SLAB MODEL
# ---------------------------------------------------------------------------
@dataclass
class HighlandSlab:
    cx: float                  # center x in [0, 64)
    cy: float                  # center y
    rx: float                  # half-width (2*rx ~ 16..31px chunky highland blocks)
    ry: float                  # half-height (2*ry ~ 14..28px)
    z: float                   # protrusion depth / overhang priority
    tilt: float                # angular fracture tilt (-0.25..+0.25)
    cleave_x: float            # crisp faceted vertical ridge offset (-0.28..+0.26)
    shelf_y: float             # flat upper highland rock shelf plane (-0.52..-0.28)
    tone_bias: float = 0.0     # brightness offset
    recessed: float = 0.0      # >0 creates shadowed highland rock niche
    seam_shared: bool = False


def highland_slab_field(
    x: int,
    y: int,
    slabs: list[HighlandSlab],
    seed: int,
    period_x: int = 64,
    periodic: bool = True,
) -> tuple[int, float, float, float, int, float, float]:
    """Evaluate interlocking angular weathered Akkala highland rock slabs."""
    if periodic:
        d_seam = min(x, period_x - x)
        var_mix = smoothstep(2.5, 9.5, float(d_seam))

        # Angular highland granite fracture domain warp (bold faceted blocks, crisp shelf breaks)
        swx = (value_noise_periodic_x(x, y, period_x, 9.5, 7.8, 6101) - 0.5) * 3.6 + (
            value_noise_periodic_x(x, y, period_x, 4.4, 3.6, 6113) - 0.5
        ) * 1.15
        swy = (value_noise_periodic_x(x, y, period_x, 11.0, 7.2, 6121) - 0.5) * 2.8 + (
            value_noise_periodic_x(x, y, period_x, 4.8, 3.4, 6133) - 0.5
        ) * 1.00

        vwx = (value_noise_periodic_x(x, y, period_x, 9.5, 7.8, seed + 17) - 0.5) * 3.8 + (
            value_noise_periodic_x(x, y, period_x, 4.4, 3.6, seed + 43) - 0.5
        ) * 1.20
        vwy = (value_noise_periodic_x(x, y, period_x, 11.0, 7.2, seed + 29) - 0.5) * 2.9 + (
            value_noise_periodic_x(x, y, period_x, 4.8, 3.4, seed + 59) - 0.5
        ) * 1.05

        wx = (1.0 - var_mix) * swx + var_mix * vwx
        wy = (1.0 - var_mix) * swy + var_mix * vwy
    else:
        d_seam = 999
        var_mix = 1.0
        wx = (value_noise_2d(x, y, 9.5, 7.8, seed + 17) - 0.5) * 3.6 + (
            value_noise_2d(x, y, 4.4, 3.6, seed + 43) - 0.5
        ) * 1.15
        wy = (value_noise_2d(x, y, 11.0, 7.2, seed + 29) - 0.5) * 2.8 + (
            value_noise_2d(x, y, 4.8, 3.4, seed + 59) - 0.5
        ) * 1.00

    best_i = 0
    best_s = -1e9
    sec_s = -1e9
    sec_i = 0

    for i, b in enumerate(slabs):
        dx = wrap_dx(x + wx, b.cx, period_x) if periodic else ((x + wx) - b.cx)
        dy = (y + wy) - b.cy

        # Monumental angular highland block geometry: stepped flat upper shelf + bold chiseled cheeks
        taper = 1.0 + max(-0.18, min(0.20, -dy / max(7.0, b.ry) * 0.10))
        tx = (dx - dy * b.tilt * 0.65) / taper
        ty = dy + dx * (b.tilt * 0.28)
        nx = tx / b.rx
        ny = ty / (b.ry * (0.90 if ty < 0 else 1.06))

        # Angular 6-plane fractured highland granite norm
        p_top = -ny * 1.10 + abs(nx - 0.05) * 0.16
        p_bot = ny * 1.06 + abs(nx + 0.05) * 0.24
        p_sides = abs(nx) * 0.98 + max(0.0, ny) * 0.14
        p_bevel1 = abs(nx * 0.72 + ny * 0.75)
        p_bevel2 = abs(nx * 0.70 - ny * 0.77)
        poly_d = max(p_top, p_bot, p_sides, p_bevel1, p_bevel2)
        l2_d = math.sqrt(nx * nx + ny * ny)
        dist = 0.87 * poly_d + 0.13 * l2_d

        score = (1.0 - dist) * 14.6 + b.z * 1.62
        if periodic and not b.seam_shared and d_seam < 7:
            score -= (1.0 - var_mix) * 7.4

        if score > best_s:
            sec_s = best_s
            sec_i = best_i
            best_s = score
            best_i = i
        elif score > sec_s:
            sec_s = score
            sec_i = i

    margin = best_s - sec_s

    # Painterly weathered russet-taupe stone brushwork (broad 3.5-7px strokes, zero 1px static!)
    if periodic:
        s_gr1 = value_noise_periodic_x(x + y * 0.18, y * 1.18, period_x, 4.5, 2.8, 6163)
        s_gr2 = value_noise_periodic_x(x - y * 0.20, y, period_x, 8.0, 4.4, 6173)
        s_pit = value_noise_periodic_x(x, y, period_x, 2.8, 2.2, 6197)

        v_gr1 = value_noise_periodic_x(x + y * 0.18, y * 1.18, period_x, 4.5, 2.8, seed + 109)
        v_gr2 = value_noise_periodic_x(x - y * 0.20, y, period_x, 8.0, 4.4, seed + 139)
        v_pit = value_noise_periodic_x(x, y, period_x, 2.8, 2.2, seed + 167)

        gr1 = (1.0 - var_mix) * s_gr1 + var_mix * v_gr1
        gr2 = (1.0 - var_mix) * s_gr2 + var_mix * v_gr2
        pit = (1.0 - var_mix) * s_pit + var_mix * v_pit
    else:
        gr1 = value_noise_2d(x + y * 0.18, y * 1.18, 4.5, 2.8, seed + 109)
        gr2 = value_noise_2d(x - y * 0.20, y, 8.0, 4.4, seed + 139)
        pit = value_noise_2d(x, y, 2.8, 2.2, seed + 167)

    grain = (gr1 - 0.5) * 1.14 + (gr2 - 0.5) * 0.86
    micro = (pit - 0.5) * 0.58
    return best_i, best_s, sec_s, margin, sec_i, grain, micro


def build_shared_seam_slabs_96() -> list[HighlandSlab]:
    """4 monumental seam-straddling Akkala highland slabs shared across face-96-a/b/c!"""
    return [
        # Upper seam weathered russet-taupe lintel under maple foliage lip
        HighlandSlab(cx=1.0,  cy=19.5, rx=12.4, ry=9.2,  z=1.26, tilt=0.10,  cleave_x=-0.12, shelf_y=-0.45, seam_shared=True),
        # Upper-mid jutting highland shoulder
        HighlandSlab(cx=62.0, cy=38.5, rx=12.8, ry=10.8, z=1.38, tilt=-0.12, cleave_x=-0.15, shelf_y=-0.46, seam_shared=True),
        # Lower-mid stepped highland ledge block
        HighlandSlab(cx=1.5,  cy=59.0, rx=12.4, ry=10.6, z=1.28, tilt=0.09,  cleave_x=-0.12, shelf_y=-0.44, seam_shared=True),
        # Grounded base highland buttress plunging into deep plum-umber shadow
        HighlandSlab(cx=62.5, cy=81.5, rx=12.4, ry=14.8, z=1.16, tilt=-0.10, cleave_x=-0.14, shelf_y=-0.45, seam_shared=True),
    ]


def build_slabs_96_a() -> list[HighlandSlab]:
    """face-96-a: Broad sunlit left highland shelf + towering 2-tier weathered granite buttress on right-center."""
    return build_shared_seam_slabs_96() + [
        HighlandSlab(cx=23.5, cy=19.0, rx=14.4, ry=9.0,  z=1.34, tilt=-0.09, cleave_x=-0.14, shelf_y=-0.46, tone_bias=0.18),
        HighlandSlab(cx=47.0, cy=19.5, rx=11.4, ry=8.8,  z=1.10, tilt=0.12,  cleave_x=-0.10, shelf_y=-0.41),
        # Shadowed highland niche left + monumental tall highland escarpment spanning y=27..59
        HighlandSlab(cx=19.0, cy=38.0, rx=12.2, ry=10.4, z=1.02, tilt=-0.10, cleave_x=-0.08, shelf_y=-0.40, recessed=0.44),
        HighlandSlab(cx=41.5, cy=43.0, rx=14.0, ry=15.8, z=1.54, tilt=0.10,  cleave_x=-0.16, shelf_y=-0.48, tone_bias=0.22),
        # Broad lower-mid leaf-catching shelf left-center
        HighlandSlab(cx=22.5, cy=60.5, rx=14.8, ry=10.4, z=1.42, tilt=-0.07, cleave_x=-0.15, shelf_y=-0.46, tone_bias=0.14),
        HighlandSlab(cx=50.0, cy=64.0, rx=10.6, ry=9.6,  z=1.14, tilt=0.11,  cleave_x=-0.10, shelf_y=-0.42),
        # Grounded base highland roots
        HighlandSlab(cx=19.5, cy=81.5, rx=12.6, ry=14.6, z=1.20, tilt=0.08,  cleave_x=-0.12, shelf_y=-0.45),
        HighlandSlab(cx=42.5, cy=81.5, rx=13.6, ry=15.0, z=1.30, tilt=-0.09, cleave_x=-0.16, shelf_y=-0.46),
    ]


def build_slabs_96_b() -> list[HighlandSlab]:
    """face-96-b: Sweeping staggered highland terrace with massive overhanging upper-left granite monolith."""
    return build_shared_seam_slabs_96() + [
        HighlandSlab(cx=22.5, cy=24.0, rx=14.2, ry=13.2, z=1.48, tilt=0.12,  cleave_x=-0.15, shelf_y=-0.48, tone_bias=0.22),
        HighlandSlab(cx=46.0, cy=19.5, rx=12.4, ry=9.2,  z=1.16, tilt=-0.10, cleave_x=-0.12, shelf_y=-0.43, tone_bias=0.06),
        # Diagonal right-center highland escarpment + recessed mid-left heather pocket
        HighlandSlab(cx=43.0, cy=39.5, rx=14.6, ry=11.8, z=1.46, tilt=-0.14, cleave_x=-0.16, shelf_y=-0.47, tone_bias=0.20),
        HighlandSlab(cx=18.5, cy=46.5, rx=11.4, ry=10.2, z=1.04, tilt=-0.12, cleave_x=-0.08, shelf_y=-0.39, recessed=0.46),
        # Massive 33px-wide lower-center highland granite shelf (ideal for a lush autumn leaf drift!)
        HighlandSlab(cx=32.5, cy=62.5, rx=16.4, ry=10.6, z=1.44, tilt=0.06,  cleave_x=-0.16, shelf_y=-0.46, tone_bias=0.16),
        # Grounded base pillars
        HighlandSlab(cx=24.5, cy=82.0, rx=14.0, ry=14.2, z=1.24, tilt=-0.09, cleave_x=-0.14, shelf_y=-0.45),
        HighlandSlab(cx=47.5, cy=81.0, rx=11.2, ry=15.0, z=1.12, tilt=0.10,  cleave_x=-0.10, shelf_y=-0.44),
    ]


def build_slabs_96_c() -> list[HighlandSlab]:
    """face-96-c: Deep highland fault cleft splitting a jutting west granite crag from a towering east brow."""
    return build_shared_seam_slabs_96() + [
        HighlandSlab(cx=19.0, cy=18.5, rx=11.6, ry=8.6,  z=1.14, tilt=-0.10, cleave_x=-0.12, shelf_y=-0.42),
        # Towering overhanging upper-right highland brow
        HighlandSlab(cx=42.5, cy=23.5, rx=15.0, ry=12.4, z=1.50, tilt=0.11,  cleave_x=-0.16, shelf_y=-0.47, tone_bias=0.24),
        # Jutting mid-left highland crag + deep mid-right recessed shadow cleft
        HighlandSlab(cx=21.5, cy=40.5, rx=14.0, ry=13.0, z=1.48, tilt=-0.10, cleave_x=-0.15, shelf_y=-0.46, tone_bias=0.18),
        HighlandSlab(cx=47.0, cy=46.0, rx=11.6, ry=10.8, z=0.98, tilt=0.14,  cleave_x=-0.08, shelf_y=-0.38, recessed=0.50),
        # Lower stepped granite shelves
        HighlandSlab(cx=40.0, cy=63.5, rx=15.2, ry=10.4, z=1.40, tilt=-0.08, cleave_x=-0.16, shelf_y=-0.46, tone_bias=0.14),
        HighlandSlab(cx=18.0, cy=66.0, rx=11.2, ry=10.6, z=1.20, tilt=0.10,  cleave_x=-0.12, shelf_y=-0.43),
        # Grounded base highland buttresses
        HighlandSlab(cx=20.0, cy=82.0, rx=12.4, ry=14.0, z=1.22, tilt=0.08,  cleave_x=-0.14, shelf_y=-0.45),
        HighlandSlab(cx=43.0, cy=81.5, rx=13.6, ry=14.6, z=1.28, tilt=-0.08, cleave_x=-0.16, shelf_y=-0.46),
    ]


def build_shared_seam_slabs_48() -> list[HighlandSlab]:
    """Seam-straddling Akkala highland slabs for 1-tier 64x48 autumn bluffs (face-48-a/b)."""
    return [
        HighlandSlab(cx=1.0,  cy=18.5, rx=12.4, ry=8.8,  z=1.26, tilt=0.10,  cleave_x=-0.12, shelf_y=-0.44, seam_shared=True),
        HighlandSlab(cx=62.5, cy=36.0, rx=12.6, ry=12.4, z=1.18, tilt=-0.10, cleave_x=-0.14, shelf_y=-0.45, seam_shared=True),
    ]


def build_slabs_48_a() -> list[HighlandSlab]:
    return build_shared_seam_slabs_48() + [
        HighlandSlab(cx=23.0, cy=19.5, rx=14.2, ry=9.4,  z=1.44, tilt=-0.10, cleave_x=-0.15, shelf_y=-0.46, tone_bias=0.20),
        HighlandSlab(cx=46.5, cy=18.5, rx=11.8, ry=8.8,  z=1.14, tilt=0.12,  cleave_x=-0.10, shelf_y=-0.42),
        HighlandSlab(cx=18.5, cy=36.5, rx=12.2, ry=12.2, z=1.20, tilt=0.09,  cleave_x=-0.12, shelf_y=-0.45),
        HighlandSlab(cx=40.5, cy=35.5, rx=14.0, ry=12.8, z=1.36, tilt=-0.10, cleave_x=-0.16, shelf_y=-0.46, tone_bias=0.12),
    ]


def build_slabs_48_b() -> list[HighlandSlab]:
    return build_shared_seam_slabs_48() + [
        HighlandSlab(cx=20.0, cy=18.5, rx=11.8, ry=9.0,  z=1.12, tilt=0.12,  cleave_x=-0.10, shelf_y=-0.41, recessed=0.38),
        HighlandSlab(cx=43.0, cy=19.5, rx=14.6, ry=9.6,  z=1.46, tilt=-0.09, cleave_x=-0.16, shelf_y=-0.46, tone_bias=0.22),
        HighlandSlab(cx=26.5, cy=36.0, rx=14.4, ry=12.6, z=1.38, tilt=-0.09, cleave_x=-0.15, shelf_y=-0.46, tone_bias=0.14),
        HighlandSlab(cx=48.5, cy=37.0, rx=10.4, ry=12.0, z=1.08, tilt=0.10,  cleave_x=-0.10, shelf_y=-0.42),
    ]


# ---------------------------------------------------------------------------
# ICONIC AKKALA AUTUMN TURF & MAPLE FOLIAGE OVERHANG LIP (y=0..12)
# ---------------------------------------------------------------------------
# Overlapping scalloped foliage clusters: (x0, x1, max_depth, prio, hue_mode)
# hue_mode: 0 = golden-amber (M3..M5), 1 = burnt-orange (M1..M4), 2 = crimson-scarlet (M0..M3)
# Seam cluster (-8..11 / 56..75) is IDENTICAL across variants A/B/C for seamless tiling!
FOLIAGE_CLUSTERS_A = [
    (-8, 11, 9.5,  1, 1),  # seam-spanning burnt-orange maple cluster (matches 56..75)
    (8,  25, 10.8, 2, 2),  # lush overhanging Akkala crimson maple bough
    (22, 39, 9.2,  0, 0),  # sunlit golden-amber autumn highland turf swell
    (36, 51, 10.6, 2, 1),  # fiery burnt-orange overhanging leaf cluster
    (48, 59, 9.0,  0, 2),  # tucked crimson maple tuft
    (56, 75, 9.5,  1, 1),  # seam partner
]

FOLIAGE_CLUSTERS_B = [
    (-8, 11, 9.5,  1, 1),  # identical seam!
    (8,  22, 9.0,  0, 0),  # sunlit golden-amber highland grass ledge
    (19, 38, 11.0, 2, 2),  # monumental central crimson-and-scarlet maple cluster
    (35, 50, 9.8,  1, 0),  # warm golden-amber overhang
    (47, 59, 9.4,  1, 2),  # deep crimson corner foliage
    (56, 75, 9.5,  1, 1),  # identical seam!
]

FOLIAGE_CLUSTERS_C = [
    (-8, 11, 9.5,  1, 1),  # identical seam!
    (8,  27, 10.6, 2, 0),  # broad sweeping golden-amber & burnt-orange canopy
    (24, 39, 8.8,  0, 1),  # tucked burnt-orange notch
    (36, 54, 10.9, 2, 2),  # rich deep crimson-scarlet overhanging maple cluster
    (51, 59, 9.2,  0, 0),  # amber edge tuft
    (56, 75, 9.5,  1, 1),  # identical seam!
]

# Plump overhanging maple leaf lobes tucked cleanly along the autumn foliage brow: (cx, hue_mode, width_px)
# x=4 is shared across variants near seam!
LEAF_LOBES_96_A = [(4, 1, 5), (16, 2, 6), (30, 0, 5), (43, 1, 6), (54, 2, 5)]
LEAF_LOBES_96_B = [(4, 1, 5), (15, 0, 5), (28, 2, 6), (42, 0, 5), (52, 2, 5)]
LEAF_LOBES_96_C = [(4, 1, 5), (18, 0, 6), (31, 1, 5), (45, 2, 6), (55, 0, 5)]
LEAF_LOBES_48_A = [(4, 1, 4), (17, 2, 5), (43, 1, 5)]
LEAF_LOBES_48_B = [(4, 1, 4), (27, 2, 5), (48, 0, 4)]


def eval_autumn_lip(x: int, variant: int, max_lip: float = 11.0) -> tuple[int, float, int, int]:
    """Evaluate scalloped overhanging Akkala autumn turf & maple foliage depth along x."""
    clusters = (
        FOLIAGE_CLUSTERS_A if variant == 0
        else (FOLIAGE_CLUSTERS_B if variant == 1 else FOLIAGE_CLUSTERS_C)
    )
    xm = x % 64
    best_d = -1e9
    best_u = 0.5
    best_idx = 0
    best_hue = 1

    scale = max_lip / 11.0
    base_d = 6.2 * scale

    for idx, (x0, x1, depth, prio, hue_mode) in enumerate(clusters):
        d_scaled = min(max_lip, depth * scale)
        for xt in (xm, xm + 64, xm - 64):
            if x0 <= xt <= x1:
                u = (xt - x0) / max(1.0, float(x1 - x0))
                # Billowing leafy maple canopy lobe (plump rounded crown + crisp tucked leaf cusps)
                lobe = math.sin(max(0.0, min(1.0, u)) * math.pi) ** 0.55
                sub_scallop = 0.65 * math.sin(max(0.0, min(1.0, u)) * math.pi * 3.0)
                d = base_d + (d_scaled - base_d) * lobe + sub_scallop * scale + prio * 0.08
                if d > best_d:
                    best_d = d
                    best_u = u
                    best_idx = idx
                    best_hue = hue_mode

    lip_y = int(round(max(5.0, min(max_lip, best_d))))
    return lip_y, best_u, best_idx, best_hue


def pick_autumn_tone(hue_mode: int, level: int) -> tuple[int, int, int]:
    """Map (hue_mode 0=gold, 1=burnt-orange, 2=crimson) & brightness level (0=dark..4=bright) to M_RGB."""
    lvl = max(0, min(4, level))
    if hue_mode == 0:
        # Golden-amber cluster: M1 -> M2 -> M3 -> M4 -> M5
        idx = [1, 2, 3, 4, 5][lvl]
    elif hue_mode == 1:
        # Burnt-orange cluster: M0 -> M1 -> M2 -> M3 -> M4
        idx = [0, 1, 2, 3, 4][lvl]
    else:
        # Rich Akkala crimson cluster: M0 -> M0 -> M1 -> M2 -> M3
        idx = [0, 0, 1, 2, 3][lvl]
    return M_RGB[idx]


def paint_hanging_maple_lobe(
    img: np.ndarray, cx: int, y_root: int, hue_mode: int, width: int, periodic: bool = True
) -> None:
    """Paint a plump rounded 2px-deep drooping maple leaf cluster + crisp plum-umber shadow (zero icicle spikes!)."""
    H, W, _ = img.shape
    half = width // 2
    for i, dx in enumerate(range(-half, width - half)):
        px = ((cx + dx) % W) if periodic else (cx + dx)
        if not (0 <= px < W):
            continue
        is_outer = (i == 0 or i == width - 1)
        is_sun = (i <= half)
        # Row 0: lush leaf shoulder seamlessly continuing the overhanging canopy
        if 0 <= y_root < H - 4:
            img[y_root, px] = pick_autumn_tone(hue_mode, 3 if (is_sun and not is_outer) else (2 if not is_outer else 1))
        # Row 1: rounded lower maple leaf belly (inner pixels dip 1px lower than outer edges)
        if not is_outer and 0 <= y_root + 1 < H - 3:
            img[y_root + 1, px] = pick_autumn_tone(hue_mode, 2 if is_sun else 1)
            # Row 2: deep crimson-garnet leaf rim at center 2px
            if 1 < i < width - 2 and 0 <= y_root + 2 < H - 3:
                img[y_root + 2, px] = pick_autumn_tone(hue_mode, 0 if not is_sun else 1)
                if y_root + 3 < H - 2:
                    img[y_root + 3, px] = V_RGB[0]
                if y_root + 4 < H - 2:
                    img[y_root + 4, px] = V_RGB[1]
            else:
                if y_root + 2 < H - 2:
                    img[y_root + 2, px] = V_RGB[0]
                if y_root + 3 < H - 2:
                    img[y_root + 3, px] = V_RGB[1]
        elif is_outer and 0 <= y_root + 1 < H - 2:
            img[y_root + 1, px] = V_RGB[0]
            if y_root + 2 < H - 2:
                img[y_root + 2, px] = V_RGB[1]


def paint_autumn_foliage_lip(
    img: np.ndarray,
    variant: int,
    seed: int,
    lobes: list[tuple[int, int, int]],
    max_lip: float = 11.0,
) -> None:
    """Paint Akkala autumn turf & maple foliage overhang lip + crisp 2-3px plum-umber shadow."""
    H, W, _ = img.shape
    lips = [eval_autumn_lip(x, variant=variant, max_lip=max_lip) for x in range(W)]

    for x in range(W):
        lip_y, u, c_idx, hue_mode = lips[x]
        lip_rt = lips[(x + 1) % W][0]
        idx_rt = lips[(x + 1) % W][2]

        d_seam = min(x, 64 - x)
        s_seed = 6301 if d_seam < 10 else (seed + 307)
        canopy_wave = value_noise_periodic_x(
            x, 2.0, 64, 9.5, 4.0, 6317 if d_seam < 10 else (seed + 419)
        )
        # Painterly rounded 3-4px leaf-tuft dappling across the maple canopy
        leaf_dapple = value_noise_periodic_x(
            x, 4.8, 64, 3.6, 2.6, 6329 if d_seam < 10 else (seed + 439)
        )

        # Crisp 2-3px deep plum-umber overhang shadow cast onto upper highland rock!
        if lip_y + 1 < H:
            img[lip_y + 1, x] = V_RGB[0]
        if lip_y + 2 < H:
            img[lip_y + 2, x] = V_RGB[0] if (u > 0.40 or lip_y >= 9) else V_RGB[1]
        if lip_y + 3 < H and (lip_y >= 9 or u > 0.48):
            img[lip_y + 3, x] = V_RGB[1] if u > 0.58 else V_RGB[2]

        for y in range(0, lip_y + 1):
            cl_n = hash2((x // 2) % 32, y // 2, s_seed)
            rel = y / max(1.0, float(lip_y))
            cusp_crease = (idx_rt != c_idx and u > 0.80 and y >= 3)
            # Chunky rounded maple-leaf cluster modulation (gives unmistakable leafy canopy texture!)
            puff_b = math.sin(u * math.pi * 3.0) * 0.16 + (leaf_dapple - 0.5) * 0.34

            # Sunlit NW autumn foliage volume: bright golden/orange crown -> rich crimson underside
            lit = (1.0 - u * 0.48) * 0.46 + (1.0 - rel) * 0.54 + (canopy_wave - 0.5) * 0.24 + puff_b

            if y <= 2:
                # Autumn highland turf & sunlit maple canopy transition along top edge (y=0..2)
                if y == 0:
                    if hue_mode == 0 or lit > 0.70:
                        col = M_RGB[5] if lit > 0.64 else M_RGB[4]
                    elif hue_mode == 1:
                        col = M_RGB[4] if lit > 0.50 else M_RGB[3]
                    else:
                        col = M_RGB[3] if lit > 0.48 else M_RGB[2]
                elif y == 1:
                    if lit > 0.70 and u < 0.68:
                        col = M_RGB[5]
                    elif lit > 0.52:
                        col = pick_autumn_tone(hue_mode, 4)
                    else:
                        col = pick_autumn_tone(hue_mode, 3)
                else:
                    if cusp_crease:
                        col = pick_autumn_tone(hue_mode, 1)
                    elif lit > 0.60 and u < 0.64:
                        col = M_RGB[5] if hue_mode != 2 else M_RGB[4]
                    else:
                        col = pick_autumn_tone(hue_mode, 4 if lit > 0.46 else 3)
            elif y == lip_y:
                # Crisp deep crimson-garnet / plum underside edge of foliage overhang
                if u > 0.72 or lip_rt < lip_y or cusp_crease:
                    col = V_RGB[3] if cl_n < 0.45 else M_RGB[0]
                else:
                    col = M_RGB[0] if (hue_mode == 2 or u > 0.46) else M_RGB[1]
            elif y == lip_y - 1:
                if cusp_crease or u > 0.80:
                    col = M_RGB[0]
                elif u < 0.52 and (leaf_dapple > 0.40 or puff_b > 0.05):
                    col = pick_autumn_tone(hue_mode, 2)
                else:
                    col = pick_autumn_tone(hue_mode, 1)
            else:
                # Painterly clustered autumn maple leaf canopy front (y = 3 .. lip_y - 2)
                if cusp_crease:
                    col = M_RGB[0] if y >= 5 else M_RGB[1]
                elif rel < 0.50:
                    if u < 0.48 and lit > 0.64:
                        col = M_RGB[5] if hue_mode == 0 else M_RGB[4]
                    elif lit > 0.48:
                        col = pick_autumn_tone(hue_mode, 4 if u < 0.55 else 3)
                    else:
                        col = pick_autumn_tone(hue_mode, 2)
                elif rel < 0.76:
                    col = pick_autumn_tone(hue_mode, 3 if lit > 0.50 else (2 if lit > 0.34 else 1))
                else:
                    col = pick_autumn_tone(hue_mode, 2 if (u < 0.46 and lit > 0.42) else 1)

            img[y, x] = col

    # Paint plump rounded overhanging maple leaf clusters along the brow (zero spiky stalactites!)
    for lb_x, lb_hue, lb_w in lobes:
        root_y = lips[lb_x % W][0]
        paint_hanging_maple_lobe(img, lb_x, root_y, lb_hue, lb_w, periodic=True)


# ---------------------------------------------------------------------------
# MID-WALL AUTUMN LEAF DRIFTS & HIGHLAND HEATHER TUFTS ON ROCK SHELVES
# ---------------------------------------------------------------------------
def paint_autumn_leaf_drift(
    img: np.ndarray, b_idx: np.ndarray, cx: int, target_y: int, width: int, seed: int
) -> None:
    """Paint a warm crimson/burnt-orange/golden-amber fallen maple leaf drift on a rock shelf."""
    H, W, _ = img.shape
    half = width // 2

    raw_ys: list[int] = []
    for dx in range(-half, width - half):
        px = (cx + dx) % W
        found_y = target_y
        for py in range(max(15, target_y - 4), min(H - 13, target_y + 5)):
            if b_idx[py, px] != b_idx[py - 1, px]:
                found_y = py
                break
        raw_ys.append(found_y)

    med_y = int(round(float(np.median(raw_ys))))
    shelf_ys = [max(med_y - 1, min(med_y + 1, ry)) for ry in raw_ys]
    for i in range(1, len(shelf_ys)):
        shelf_ys[i] = max(shelf_ys[i - 1] - 1, min(shelf_ys[i - 1] + 1, shelf_ys[i]))

    for i, dx in enumerate(range(-half, width - half)):
        px = (cx + dx) % W
        u = (i + 0.5) / max(1.0, float(width))
        sy = shelf_ys[i]
        dome = math.sin(u * math.pi)
        ln = hash2(i // 2, sy, seed)

        if i in (0, width - 1):
            thick = 1
        elif i in (1, width - 2):
            thick = 2 if dome > 0.35 else 1
        else:
            thick = 3 if (0.26 <= u <= 0.72 and dome > 0.70) else 2

        for dy in range(-thick + 1, 1):
            py = sy + dy
            if not (14 <= py < H - 11):
                continue
            if thick == 1:
                col = M_RGB[3] if u < 0.5 else M_RGB[1]
            elif dy == -thick + 1:
                # Sunlit top leaves: golden-amber & fiery burnt-orange highlights
                col = M_RGB[5] if (u < 0.52 and ln > 0.36) else (M_RGB[4] if u < 0.76 else M_RGB[3])
            elif dy == 0:
                # Shaded crimson-garnet leaf bed resting on stone
                col = M_RGB[1] if u < 0.54 else M_RGB[0]
            else:
                col = M_RGB[3] if (u < 0.55 and ln > 0.32) else M_RGB[2]
            img[py, px] = col

        # Crisp dark plum-umber shadow directly below the leaf drift
        if 15 <= sy + 1 < H - 10 and 1 <= i <= width - 2:
            img[sy + 1, px] = V_RGB[0] if 0.22 <= u <= 0.78 else V_RGB[1]


def paint_highland_heather_tuft(
    img: np.ndarray, b_idx: np.ndarray, cx: int, target_y: int, width: int, seed: int
) -> None:
    """Paint a compact highland heather & crimson-gold shrub tuft tucked cleanly into a cliff crevice."""
    H, W, _ = img.shape
    half = width // 2

    raw_ys: list[int] = []
    for dx in range(-half, width - half):
        px = (cx + dx) % W
        found_y = target_y
        for py in range(max(14, target_y - 3), min(H - 11, target_y + 4)):
            if b_idx[py, px] != b_idx[py - 1, px]:
                found_y = py
                break
        raw_ys.append(found_y)

    med_y = int(round(float(np.median(raw_ys))))
    shelf_ys = [max(med_y - 1, min(med_y + 1, ry)) for ry in raw_ys]
    for i in range(1, len(shelf_ys)):
        shelf_ys[i] = max(shelf_ys[i - 1] - 1, min(shelf_ys[i - 1] + 1, shelf_ys[i]))

    for i, dx in enumerate(range(-half, width - half)):
        px = (cx + dx) % W
        u = (i + 0.5) / max(1.0, float(width))
        sy = shelf_ys[i]
        cd = abs(u - 0.5) * 2.0
        if i in (0, width - 1):
            top_h = 1
        elif cd < 0.30:
            top_h = 3
        elif cd < 0.72:
            top_h = 2
        else:
            top_h = 1

        for dy in range(-top_h, 1):
            py = sy + dy
            if not (13 <= py < H - 10):
                continue
            if dy == -top_h:
                # Warm golden-orange / scarlet heather tips
                col = M_RGB[4] if (u < 0.44 and top_h >= 2) else (M_RGB[2] if u < 0.68 else M_RGB[1])
            elif dy == -1 and top_h >= 2:
                col = M_RGB[2] if u < 0.50 else M_RGB[1]
            else:
                # Deep crimson-plum heather base stems
                col = M_RGB[0] if u < 0.58 else V_RGB[3]
            img[py, px] = col

        if 14 <= sy + 1 < H - 9:
            img[sy + 1, px] = V_RGB[1] if 0.18 <= u <= 0.82 else V_RGB[2]


# ---------------------------------------------------------------------------
# CORE AKKALA HIGHLAND GRANITE / RUSSET-TAUPE ROCK SHADING ENGINE
# ---------------------------------------------------------------------------
def shade_highland_rock_pixel(
    x: int,
    y: int,
    W: int,
    H: int,
    slabs: list[HighlandSlab],
    b_idx: np.ndarray,
    b_margin: np.ndarray,
    b_grain: np.ndarray,
    b_micro: np.ndarray,
    foot_start: float,
    foot_span: float,
    seed: int,
    periodic: bool = True,
    global_bias: float = 0.0,
) -> tuple[int, int, int]:
    """Compute locked 11-step (V0..V3 + R0..R6) Akkala weathered russet-taupe rock color at (x, y)."""
    bi = int(b_idx[y, x])
    b = slabs[bi]
    margin = float(b_margin[y, x])
    grain = float(b_grain[y, x])
    micro = float(b_micro[y, x])

    bi_up1 = int(b_idx[max(0, y - 1), x])
    bi_up2 = int(b_idx[max(0, y - 2), x])
    bi_up3 = int(b_idx[max(0, y - 3), x])
    bi_dn1 = int(b_idx[min(H - 1, y + 1), x])
    bi_dn2 = int(b_idx[min(H - 1, y + 2), x])
    bi_lt1 = int(b_idx[y, (x - 1) % W if periodic else max(0, x - 1)])
    bi_rt1 = int(b_idx[y, (x + 1) % W if periodic else min(W - 1, x + 1)])

    dx = (wrap_dx(x, b.cx, W) if periodic else (x - b.cx)) / b.rx
    dy = (y - b.cy) / b.ry

    if periodic:
        d_seam = min(x, W - x)
        var_mix = smoothstep(2.5, 9.5, float(d_seam))
        toe_s = foot_start + 1.4 * math.sin(2.0 * math.pi * x / W * 2.0 + 0.5)
        toe_v = foot_start - 0.3 + 1.7 * math.cos(2.0 * math.pi * x / W * 3.0 + seed * 0.1)
        toe_y = (1.0 - var_mix) * toe_s + var_mix * toe_v
    else:
        toe_y = foot_start + 1.4 * math.sin(x * 0.22 + seed * 0.1)
    base_depth = max(0.0, (y - toe_y) / max(1.0, foot_span))

    # Bold 2-3px deep plum-umber / violet-umber crevices (V0..V2 give Fable dark anchor!)
    fissure_thresh = 1.06
    if dy > 0.24:
        fissure_thresh = 1.48
    elif dx > 0.36:
        fissure_thresh = 1.26

    if margin < fissure_thresh:
        if margin < 0.50 or base_depth > 0.50:
            return V_RGB[0] if (margin < 0.24 or base_depth > 0.74) else V_RGB[1]
        elif margin < 0.88:
            return V_RGB[1] if (dy > -0.08 or dx > 0.20 or base_depth > 0.25) else V_RGB[2]
        else:
            return V_RGB[2] if (dy > 0.12 or dx > 0.22 or base_depth > 0.18) else V_RGB[3]

    # Overhang cast shadow from protruding upper highland block onto lower rock brow
    overhang_shadow = 0
    if bi_up1 != bi and slabs[bi_up1].z >= b.z - 0.04:
        overhang_shadow = 3
    elif bi_up2 != bi and slabs[bi_up2].z > b.z + 0.02:
        overhang_shadow = 2
    elif bi_up3 != bi and slabs[bi_up3].z > b.z + 0.14:
        overhang_shadow = 1

    protruding_ledge = (
        (bi_up1 != bi or bi_up2 != bi)
        and b.z > slabs[bi_up2].z + 0.04
        and overhang_shadow == 0
    )

    if overhang_shadow == 3:
        return V_RGB[0] if (base_depth > 0.38 or dx > 0.14) else V_RGB[1]
    if overhang_shadow == 2:
        return V_RGB[1] if (dx > 0.12 or base_depth > 0.28) else V_RGB[2]
    if overhang_shadow == 1 and base_depth < 0.45:
        return V_RGB[3] if dx > 0.22 else R_RGB[0]

    # Angular weathered highland rock planes & chiseled vertical cleavage ridge
    cleave_curve = b.cleave_x + 0.13 * math.sin(dy * 2.4 + b.cx * 0.16) + dy * b.tilt * 0.42
    shelf_curve = b.shelf_y + 0.07 * math.cos(dx * 2.5 + b.cy * 0.13) + dx * 0.11

    # Subtle weathered highland granite banding (combination of horizontal shelves + angular cleavage)
    rock_phase = (y * 0.38) + dx * (0.48 + b.tilt * 1.1) + b.cx * 0.19
    rock_wave = (
        math.sin(rock_phase) * 0.68
        + math.cos(rock_phase * 2.05 - dx * 1.0) * 0.34
    )

    if dy < shelf_curve:
        # Sunlit weathered upper stone shelf bevel (#e0ccb0 / #cbb094 / #b49178)
        shelf_t = (shelf_curve - dy) / max(0.18, abs(shelf_curve + 0.95))
        shade = 5.20 + shelf_t * 1.22 - max(0.0, dx - 0.20) * 1.32 + rock_wave * 0.46
    elif dx < cleave_curve:
        # Sunlit NW/west highland stone plane (#cbb094 -> #b49178 -> #9d7964 -> #856252)
        shade = 4.30 - (dy - shelf_curve) * 1.40 - (cleave_curve - dx) * 0.30 + rock_wave * 0.86
    else:
        # Shaded SE/east russet-umber flank (#856252 -> #6f4e45 -> #5a3c38 -> #4d2f33 -> #341e25)
        flank_t = (dx - cleave_curve) / max(0.35, 1.0 - cleave_curve)
        shade = 3.15 - flank_t * 2.22 - max(0.0, dy) * 1.52 + rock_wave * 0.80

    if b.recessed > 0.1:
        alc_d = math.sqrt((dx * 1.15) ** 2 + ((dy - 0.05) * 1.32) ** 2)
        if alc_d < 0.70:
            shade -= b.recessed * (1.0 - alc_d / 0.70) * 2.75

    # Crisp sunlit arris along vertical highland fracture ridge
    if abs(dx - cleave_curve) < 0.10 and shelf_curve <= dy < 0.42 and base_depth < 0.15:
        shade += 0.74

    # Internal stepped shelf fracture inside tall highland granite blocks
    step_line = (dy - 0.05) + dx * (0.26 * (1.0 if b.tilt >= 0 else -1.0)) + 0.07 * math.sin(dx * 3.0 + b.cx)
    if -0.07 < step_line < 0.02 and -0.58 < dx < 0.50 and b.ry >= 9.8 and base_depth < 0.16:
        shade -= 1.38
    elif 0.02 <= step_line < 0.12 and -0.56 < dx < 0.48 and b.ry >= 9.8 and base_depth < 0.16:
        shade += 0.92

    shade += b.tone_bias * 1.25 + global_bias + grain * 1.18 + micro * 0.52

    if protruding_ledge and dy < -0.26:
        shade = max(shade, 5.45 + global_bias + grain * 0.58 + micro * 0.28)
    if bi_lt1 != bi and margin < 2.1 and dx < -0.05 and base_depth < 0.20:
        shade += 0.68
    if (bi_dn1 != bi or bi_dn2 != bi) and dy > 0.33:
        shade = min(shade, 0.72 + global_bias * 0.45 + grain * 0.40)
    if bi_rt1 != bi and margin < 1.9 and dx > 0.20:
        shade = min(shade, 0.95 + global_bias * 0.45 + grain * 0.34)

    # Grounded cliff foot darkening into deep plum-umber (#341e25 -> #24141e -> #140b14)
    if base_depth > 0.0:
        shade = shade * max(0.0, 1.0 - base_depth * 0.90) - base_depth * 4.65

    if shade < -1.08:
        return V_RGB[0]
    elif shade < -0.36:
        return V_RGB[1]
    elif shade < 0.14:
        return V_RGB[2]
    elif shade < 0.58:
        return V_RGB[3]
    else:
        ri = int(round(max(0.0, min(6.0, shade - 0.52))))
        return R_RGB[ri]


def render_face_panel(
    W: int,
    H: int,
    slabs: list[HighlandSlab],
    leaf_drifts: list[tuple[int, int, int]],
    heather_tufts: list[tuple[int, int, int]],
    sprigs: list[tuple[int, int, int]],
    variant: int,
    seed: int,
) -> np.ndarray:
    """Render an opaque 64x96 or 64x48 horizontally seamless Akkala highland cliff face."""
    rgba = np.zeros((H, W, 4), dtype=np.uint8)
    rgb = np.zeros((H, W, 3), dtype=np.uint8)

    b_idx = np.zeros((H, W), dtype=np.int32)
    b_margin = np.zeros((H, W), dtype=np.float32)
    b_grain = np.zeros((H, W), dtype=np.float32)
    b_micro = np.zeros((H, W), dtype=np.float32)

    for y in range(H):
        for x in range(W):
            bi, _, _, margin, _, gr, mc = highland_slab_field(
                x, y, slabs, seed, period_x=W, periodic=True
            )
            b_idx[y, x] = bi
            b_margin[y, x] = margin
            b_grain[y, x] = gr
            b_micro[y, x] = mc

    foot_start = 82.4 if H == 96 else 37.2
    foot_span = 11.6 if H == 96 else 9.5

    for y in range(H):
        for x in range(W):
            rgb[y, x] = shade_highland_rock_pixel(
                x, y, W, H, slabs, b_idx, b_margin, b_grain, b_micro,
                foot_start=foot_start, foot_span=foot_span, seed=seed, periodic=True,
            )

    # Tucked into rock shelves: warm crimson/gold autumn leaf drifts & highland heather tufts
    for idx, (lx, ly, lw) in enumerate(leaf_drifts):
        paint_autumn_leaf_drift(rgb, b_idx, lx, ly, lw, seed + idx * 53)
    for idx, (hx0, hy0, hw) in enumerate(heather_tufts):
        paint_highland_heather_tuft(rgb, b_idx, hx0, hy0, hw, seed + 211 + idx * 47)

    # Iconic Akkala autumn turf & maple foliage overhang lip + crisp 2-3px plum-umber shadow
    paint_autumn_foliage_lip(
        rgb, variant=variant, seed=seed, lobes=sprigs, max_lip=11.0 if H == 96 else 8.8
    )

    rgba[:, :, :3] = rgb
    rgba[:, :, 3] = 255
    return rgba


# ---------------------------------------------------------------------------
# LOBE (64x96 RGBA) & LOBE-96 (64x128 RGBA) — TRANSPARENT TOP PLATEAU CAP!
# ---------------------------------------------------------------------------
def render_lobe_piece(H: int, rock_span: int, seed: int) -> np.ndarray:
    """Render lobe.png (64x96, rock_span=62) or lobe-96.png (64x128, rock_span=96).

    CRITICAL ENGINE CONTRACT:
      - Semi-circular top plateau cap ABOVE the curved autumn foliage rim `rim_top[x]`
        is strictly TRANSPARENT (alpha = 0, arr[0:3,:,3]==0) so `sheerPaint.ts` `lobeEdge()`
        detects the exact curved rim!
      - Left half x=0..31 is sunlit west-curving promontory; right half x=32..63 is
        shaded east-curving flank.
    """
    W = 64
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    # Curved U-shaped promontory rim line: outer tips high at y=5, curving smoothly to y=24 at center
    rim_top: list[int] = []
    for x in range(W):
        nx = (x - 31.5) / 31.5  # -1.0 .. +1.0
        arc = math.sqrt(max(0.0, 1.0 - nx * nx * 0.92))
        scallop = math.sin(x * 0.34 + 0.6) * 0.75
        ry = int(round(5.0 + 19.5 * arc + scallop))
        rim_top.append(max(4, min(26, ry)))

    # Staggered interlocking angular highland rock slabs wrapping the promontory
    slabs: list[HighlandSlab] = []
    n_tiers = 4 if rock_span <= 66 else 5
    for tier in range(n_tiers):
        ty_base = 23.0 + tier * (rock_span / float(n_tiers))
        if tier % 2 == 0:
            slabs.extend([
                HighlandSlab(cx=12.5, cy=ty_base - 3.0, rx=14.0, ry=10.0, z=1.38, tilt=-0.16, cleave_x=0.05,  shelf_y=-0.45, tone_bias=0.22),
                HighlandSlab(cx=32.0, cy=ty_base + 2.0, rx=14.8, ry=10.6, z=1.50, tilt=0.06,  cleave_x=-0.13, shelf_y=-0.46, tone_bias=0.08),
                HighlandSlab(cx=51.5, cy=ty_base - 3.0, rx=14.0, ry=10.0, z=1.20, tilt=0.18,  cleave_x=-0.28, shelf_y=-0.42, tone_bias=-0.28),
            ])
        else:
            slabs.extend([
                HighlandSlab(cx=7.5,  cy=ty_base - 4.5, rx=10.5, ry=9.4,  z=1.24, tilt=-0.20, cleave_x=0.08,  shelf_y=-0.44, tone_bias=0.24),
                HighlandSlab(cx=23.5, cy=ty_base + 1.0, rx=13.5, ry=10.4, z=1.46, tilt=-0.08, cleave_x=-0.09, shelf_y=-0.46, tone_bias=0.16),
                HighlandSlab(cx=41.5, cy=ty_base + 1.5, rx=13.5, ry=10.4, z=1.36, tilt=0.10,  cleave_x=-0.22, shelf_y=-0.44, tone_bias=-0.14),
                HighlandSlab(cx=56.5, cy=ty_base - 4.5, rx=10.5, ry=9.4,  z=1.14, tilt=0.22,  cleave_x=-0.30, shelf_y=-0.40, tone_bias=-0.32),
            ])

    b_idx = np.zeros((H, W), dtype=np.int32)
    b_margin = np.zeros((H, W), dtype=np.float32)
    b_grain = np.zeros((H, W), dtype=np.float32)
    b_micro = np.zeros((H, W), dtype=np.float32)

    for y in range(H):
        for x in range(W):
            bi, _, _, margin, _, gr, mc = highland_slab_field(
                x, y, slabs, seed, period_x=W, periodic=False
            )
            b_idx[y, x] = bi
            b_margin[y, x] = margin
            b_grain[y, x] = gr
            b_micro[y, x] = mc

    lip_bot_ys: list[int] = [0] * W

    for x in range(W):
        y0 = rim_top[x]
        nx = (x - 31.5) / 31.5
        taper_cut = int(round(max(0.0, (abs(nx) - 0.86) * 24.0)))
        y1 = min(H, y0 + rock_span - taper_cut)
        if y1 <= y0 + 8:
            continue

        # Cylindrical wrap lighting: sunlit left (x=0..31), shaded darker right (x=32..63)
        turn_bias = -1.18 * nx - 0.38 * max(0.0, nx)
        lobe_wave = int(round(math.sin(x * 0.42 + 0.5) * 0.8))
        lip_h = (8 if abs(nx) < 0.74 else 6) + lobe_wave
        lip_bot_ys[x] = y0 + lip_h - 1

        # Autumn hue clustering around the curved promontory (sunlit gold-amber west -> fiery orange center -> deep crimson east!)
        hue_mode = 0 if (x < 21 or (36 <= x < 45)) else (1 if x < 36 else 2)

        for y in range(y0, y1):
            rel_y = y - y0
            foot_d = max(0.0, (rel_y - (rock_span - 14.0)) / 12.8)

            if rel_y < lip_h:
                cl = hash2(x // 2, rel_y // 2, seed + 91)
                if rel_y == 0:
                    col = M_RGB[5] if nx < 0.08 else (M_RGB[4] if nx < 0.48 else M_RGB[2])
                elif rel_y <= 2:
                    if nx < -0.10:
                        col = M_RGB[5] if cl > 0.38 else M_RGB[4]
                    elif nx < 0.34:
                        col = pick_autumn_tone(hue_mode, 4 if cl > 0.42 else 3)
                    else:
                        col = M_RGB[2] if cl > 0.42 else M_RGB[1]
                elif rel_y < lip_h - 2:
                    col = pick_autumn_tone(hue_mode, 3 if nx < -0.04 else (2 if nx < 0.40 else 1))
                elif rel_y == lip_h - 2:
                    col = pick_autumn_tone(hue_mode, 2 if nx < -0.15 else (1 if nx < 0.34 else 0))
                else:
                    col = M_RGB[0] if nx < 0.30 else V_RGB[3]
            elif rel_y < lip_h + 2:
                # Crisp 2px deep plum-umber overhang shadow beneath curved autumn foliage lip
                col = V_RGB[0] if (rel_y == lip_h or nx > 0.12) else V_RGB[1]
            else:
                col = shade_highland_rock_pixel(
                    x, y, W, H, slabs, b_idx, b_margin, b_grain, b_micro,
                    foot_start=y0 + rock_span - 14.0,
                    foot_span=12.8,
                    seed=seed,
                    periodic=False,
                    global_bias=turn_bias,
                )
                if foot_d > 0.72:
                    col = V_RGB[0] if foot_d > 0.88 else V_RGB[1]

            rgba[y, x, :3] = col
            rgba[y, x, 3] = 255

    # Plump rounded overhanging maple leaf clusters on the curved promontory brow
    for lb_x, lb_hue, lb_w in [(15, 0, 5), (27, 1, 6), (39, 2, 5), (49, 2, 5)]:
        ry = lip_bot_ys[lb_x]
        if ry > 0 and rgba[ry, lb_x, 3] == 255:
            paint_hanging_maple_lobe(rgba[:, :, :3], lb_x, ry, lb_hue, lb_w, periodic=False)

    # Cozy mid-wall golden-orange leaf drift snapped cleanly onto an actual rock shelf crevice!
    target_dy = 52 if rock_span <= 66 else 62
    raw_ys: list[int] = []
    for dx in range(-6, 7):
        px = 24 + dx
        fy = target_dy
        for py in range(max(36, target_dy - 6), min(H - 18, target_dy + 7)):
            if b_idx[py, px] != b_idx[py - 1, px]:
                fy = py
                break
        raw_ys.append(fy)
    med_y = int(round(float(np.median(raw_ys))))
    shelf_ys = [max(med_y - 1, min(med_y + 1, ry)) for ry in raw_ys]
    for i in range(1, len(shelf_ys)):
        shelf_ys[i] = max(shelf_ys[i - 1] - 1, min(shelf_ys[i - 1] + 1, shelf_ys[i]))
    for i, dx in enumerate(range(-6, 7)):
        px = 24 + dx
        u = (i + 0.5) / 13.0
        sy = shelf_ys[i]
        if not (0 <= px < W and 34 <= sy < H - 14 and rgba[sy, px, 3] == 255):
            continue
        thick = 2 if (2 <= i <= 10) else 1
        for dyy in range(-thick + 1, 1):
            py = sy + dyy
            if rgba[py, px, 3] == 255:
                if thick == 1:
                    col = M_RGB[3] if u < 0.5 else M_RGB[1]
                elif dyy == -1:
                    col = M_RGB[5] if u < 0.45 else (M_RGB[4] if u < 0.78 else M_RGB[3])
                else:
                    col = M_RGB[2] if u < 0.55 else M_RGB[1]
                rgba[py, px, :3] = col
        if 1 <= i <= 11 and rgba[sy + 1, px, 3] == 255:
            rgba[sy + 1, px, :3] = V_RGB[0] if 0.25 <= u <= 0.75 else V_RGB[1]

    return rgba


# ---------------------------------------------------------------------------
# CORNER (64x96 RGBA) — 45° AUTUMN-DRAPED HIGHLAND CLIFF CORNER
# ---------------------------------------------------------------------------
def render_corner_piece(seed: int = 505) -> np.ndarray:
    """Render corner.png (64x96 RGBA): monumental 45° autumn-draped highland ridge corner."""
    W, H = 64, 96
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    slabs = [
        HighlandSlab(cx=20.0, cy=22.0, rx=17.0, ry=10.0, z=1.48, tilt=-0.18, cleave_x=0.32,  shelf_y=-0.46, tone_bias=0.22),
        HighlandSlab(cx=48.0, cy=20.0, rx=15.0, ry=9.4,  z=1.22, tilt=0.22,  cleave_x=-0.28, shelf_y=-0.42, tone_bias=-0.28),
        HighlandSlab(cx=14.0, cy=41.5, rx=13.0, ry=10.8, z=1.36, tilt=-0.20, cleave_x=0.14,  shelf_y=-0.45, tone_bias=0.24),
        HighlandSlab(cx=34.0, cy=43.0, rx=14.6, ry=11.8, z=1.56, tilt=0.06,  cleave_x=-0.10, shelf_y=-0.47, tone_bias=0.10),
        HighlandSlab(cx=53.5, cy=40.5, rx=11.5, ry=10.4, z=1.16, tilt=0.24,  cleave_x=-0.30, shelf_y=-0.40, tone_bias=-0.34),
        HighlandSlab(cx=22.0, cy=63.5, rx=16.5, ry=11.0, z=1.50, tilt=-0.16, cleave_x=0.30,  shelf_y=-0.46, tone_bias=0.18),
        HighlandSlab(cx=47.5, cy=62.0, rx=15.0, ry=10.8, z=1.26, tilt=0.20,  cleave_x=-0.28, shelf_y=-0.42, tone_bias=-0.30),
        HighlandSlab(cx=18.5, cy=82.5, rx=14.5, ry=13.5, z=1.24, tilt=-0.14, cleave_x=0.10,  shelf_y=-0.44),
        HighlandSlab(cx=35.5, cy=83.5, rx=13.2, ry=13.8, z=1.38, tilt=0.05,  cleave_x=-0.10, shelf_y=-0.45),
        HighlandSlab(cx=51.0, cy=81.0, rx=12.5, ry=13.0, z=1.12, tilt=0.18,  cleave_x=-0.28, shelf_y=-0.40, tone_bias=-0.34),
    ]

    b_idx = np.zeros((H, W), dtype=np.int32)
    b_margin = np.zeros((H, W), dtype=np.float32)
    b_grain = np.zeros((H, W), dtype=np.float32)
    b_micro = np.zeros((H, W), dtype=np.float32)

    for y in range(H):
        for x in range(W):
            bi, _, _, margin, _, gr, mc = highland_slab_field(
                x, y, slabs, seed, period_x=W, periodic=False
            )
            b_idx[y, x] = bi
            b_margin[y, x] = margin
            b_grain[y, x] = gr
            b_micro[y, x] = mc

    lip_bot_ys: list[int] = [0] * W

    for x in range(W):
        dx_c = abs(x - 31.5)
        chamfer = max(0.0, dx_c - 5.5) * 0.46
        scallop = int(round(math.sin(x * 0.36 + 0.4) * 0.8))
        y_top = max(3, int(round(16.0 - chamfer)) + scallop)
        y_bot = min(H, int(round(95.0 - chamfer * 0.82)) + scallop)

        x_trim = 2 if (x in (0, 63) and hash2(x, 19, seed) > 0.35) else 0
        is_east = x >= 33
        bias = 0.25 if x < 29 else (-0.52 if x > 35 else (0.25 - (x - 29) * 0.13))
        lip_h = 7 if dx_c < 20 else 6
        lip_bot_ys[x] = y_top + x_trim + lip_h - 1
        hue_mode = 0 if x < 18 else (1 if x < 34 else 2)

        for y in range(y_top + x_trim, y_bot - x_trim):
            rel_y = y - (y_top + x_trim)
            if rel_y < lip_h:
                if rel_y == 0:
                    col = M_RGB[5] if not is_east else M_RGB[3]
                elif rel_y <= 2:
                    col = (M_RGB[5] if (hue_mode == 0 and rel_y == 1) else M_RGB[4]) if not is_east else M_RGB[2]
                elif rel_y < lip_h - 1:
                    col = pick_autumn_tone(hue_mode, 3 if not is_east else 1)
                else:
                    col = M_RGB[1] if not is_east else M_RGB[0]
            elif rel_y < lip_h + 2:
                col = V_RGB[0] if (rel_y == lip_h or is_east) else V_RGB[1]
            else:
                col = shade_highland_rock_pixel(
                    x, y, W, H, slabs, b_idx, b_margin, b_grain, b_micro,
                    foot_start=y_bot - 12.5,
                    foot_span=12.0,
                    seed=seed,
                    periodic=False,
                    global_bias=bias,
                )

            rgba[y, x, :3] = col
            rgba[y, x, 3] = 255

    # Plump rounded overhanging maple leaf clusters on the 45° autumn corner brow
    for lb_x, lb_hue, lb_w in [(18, 0, 5), (30, 1, 6), (44, 2, 5)]:
        ry = lip_bot_ys[lb_x]
        if ry > 0:
            paint_hanging_maple_lobe(rgba[:, :, :3], lb_x, ry, lb_hue, lb_w, periodic=False)

    return rgba


# ---------------------------------------------------------------------------
# SIDE (32x96 RGBA) — 0..15 SUNLIT WEST FLANK, 16..31 SHADED EAST FLANK
# ---------------------------------------------------------------------------
def render_side_piece(face_ref: np.ndarray, seed: int = 607) -> np.ndarray:
    """Render side.png (32x96 RGBA): x=0..15 sunlit west flank, x=16..31 shaded east flank."""
    W, H = 32, 96
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    rock_index = {c: i for i, c in enumerate(ROCK11_RGB)}
    maple_index = {c: i for i, c in enumerate(M_RGB)}

    def shift_col(c: tuple[int, int, int], step: int) -> tuple[int, int, int]:
        if c in rock_index:
            return ROCK11_RGB[max(0, min(len(ROCK11_RGB) - 1, rock_index[c] + step))]
        if c in maple_index:
            m_step = 1 if step > 0 else (-1 if step < 0 else 0)
            return M_RGB[max(0, min(len(M_RGB) - 1, maple_index[c] + m_step))]
        return c

    for y in range(H):
        w_jut = 0 if (int(value_noise_2d(1.0, y, 4.0, 7.5, seed) * 10) >= 3) else 1
        e_jut = 0 if (int(value_noise_2d(29.0, y, 4.0, 7.5, seed + 31) * 10) >= 3) else 1

        # West sunlit highland flank (x = w_jut .. 15)
        for x in range(w_jut, 16):
            src_x = (x + 20) % 64
            base_c = tuple(int(v) for v in face_ref[y, src_x, :3])
            if x == w_jut:
                c = V_RGB[1] if y > 80 else (M_RGB[4] if y <= 8 else R_RGB[1])
            elif x == w_jut + 1 and 10 < y < 80:
                c = shift_col(base_c, +2)
            else:
                c = shift_col(base_c, +1)
            rgba[y, x, :3] = c
            rgba[y, x, 3] = 255

        # East shaded highland flank (x = 16 .. 31 - e_jut)
        for x in range(16, 32 - e_jut):
            src_x = (42 + (x - 16)) % 64
            base_c = tuple(int(v) for v in face_ref[y, src_x, :3])
            if x == 31 - e_jut:
                c = V_RGB[0] if y > 70 else V_RGB[1]
            elif x >= 29 - e_jut:
                c = shift_col(base_c, -2)
            else:
                c = shift_col(base_c, -1)
            rgba[y, x, :3] = c
            rgba[y, x, 3] = 255

    return rgba


# ---------------------------------------------------------------------------
# RIM (48x16 RGBA) — 0..15 NORTH, 16..31 WEST, 32..47 EAST AUTUMN FOLIAGE RIM
# ---------------------------------------------------------------------------
def render_rim_piece(seed: int = 709) -> np.ndarray:
    """Render rim.png (48x16 RGBA): 0..15 north autumn maple rim, 16..31 west, 32..47 east."""
    W, H = 48, 16
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    # 1) North autumn turf & maple foliage rim (x=0..15, y=0 outer edge fading inward)
    for x in range(16):
        wave = value_noise_periodic_x(x, 1.0, 16, 4.5, 4.0, seed)
        reach = 5 + int(round(wave * 2.4))
        for y in range(reach):
            if y == 0:
                col = M_RGB[1] if wave < 0.40 else M_RGB[2]
            elif y == 1:
                col = M_RGB[5] if wave > 0.45 else M_RGB[4]
            elif y == 2:
                col = M_RGB[4] if wave > 0.42 else M_RGB[3]
            elif y == 3:
                col = M_RGB[3] if ((x // 2) % 3 != 0) else M_RGB[2]
            else:
                if hash2(x // 2, y, seed + 11) < 0.32 and y == reach - 1:
                    continue
                col = M_RGB[2] if y == 4 else M_RGB[3]
            rgba[y, x, :3] = col
            rgba[y, x, 3] = 255

    # 2) West sunlit golden-amber rim (x=16..31, dx=0 outer west edge)
    for y in range(16):
        wave = value_noise_periodic_x(y, 2.0, 16, 4.5, 4.0, seed + 29)
        reach = 5 + int(round(wave * 2.4))
        for dx in range(reach):
            x = 16 + dx
            if dx == 0:
                col = M_RGB[2]
            elif dx == 1:
                col = M_RGB[5]
            elif dx == 2:
                col = M_RGB[5] if wave > 0.45 else M_RGB[4]
            elif dx == 3:
                col = M_RGB[3]
            else:
                if hash2(dx, y // 2, seed + 41) < 0.32 and dx == reach - 1:
                    continue
                col = M_RGB[3] if dx == 4 else M_RGB[2]
            rgba[y, x, :3] = col
            rgba[y, x, 3] = 255

    # 3) East shaded crimson-garnet rim (x=32..47, de=0 outer east edge)
    for y in range(16):
        wave = value_noise_periodic_x(y, 3.0, 16, 4.5, 4.0, seed + 59)
        reach = 5 + int(round(wave * 2.4))
        for de in range(reach):
            x = 47 - de
            if de == 0:
                col = V_RGB[3] if wave < 0.42 else M_RGB[0]
            elif de == 1:
                col = M_RGB[1] if wave > 0.40 else M_RGB[0]
            elif de == 2:
                col = M_RGB[2]
            elif de == 3:
                col = M_RGB[3] if wave > 0.48 else M_RGB[2]
            else:
                if hash2(de, y // 2, seed + 73) < 0.35 and de == reach - 1:
                    continue
                col = M_RGB[2]
            rgba[y, x, :3] = col
            rgba[y, x, 3] = 255

    return rgba


# ---------------------------------------------------------------------------
# DROP (64x48 RGBA) — DEEP HIGHLAND RAVINE UNDERSIDE FADING TO #140b14 & ALPHA 0
# ---------------------------------------------------------------------------
def render_drop_piece(seed: int = 811) -> np.ndarray:
    """Render drop.png (64x48 RGBA): highland ravine underside fading cleanly to #140b14 & transparent."""
    W, H = 64, 48
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    for x in range(W):
        rib1 = math.sin(2.0 * math.pi * x / 64.0 * 3.0 + 0.45)
        rib2 = math.cos(2.0 * math.pi * x / 64.0 * 5.0 + 1.05)
        nw = value_noise_periodic_x(x, 6.0, 64, 5.2, 6.0, seed)
        max_y = int(round(35.0 + 6.4 * rib1 + 3.5 * rib2 + (nw - 0.5) * 4.8))
        max_y = max(26, min(47, max_y))

        for y in range(max_y):
            t = y / float(max(1, max_y))
            gn = value_noise_periodic_x(x, y, 64, 4.0, 5.0, seed + 19)
            score = (1.0 - t) * 3.2 + rib1 * 0.45 + (gn - 0.5) * 0.85

            if y >= max_y - 3 and hash2(x // 2, y, seed + 37) < 0.35:
                continue

            if score > 2.45 and y < 12:
                col = R_RGB[0] if gn > 0.45 else V_RGB[3]
            elif score > 1.75 and y < 20:
                col = V_RGB[3] if gn > 0.50 else V_RGB[2]
            elif score > 1.05 and y < 29:
                col = V_RGB[2] if gn > 0.42 else V_RGB[1]
            elif y < 24 and score > 0.75:
                col = V_RGB[1]
            else:
                col = V_RGB[0]  # #140b14 deepest plum-umber void

            rgba[y, x, :3] = col
            rgba[y, x, 3] = 255

    return rgba


# ---------------------------------------------------------------------------
# STAIRS-1 (32x80 OPAQUE) & STAIRS-2 (32x160 OPAQUE) — AKKALA CITADEL STONE & TIMBER STAIRS
# ---------------------------------------------------------------------------
def render_akkala_stairs(H: int, face_ref: np.ndarray, seed: int = 907) -> np.ndarray:
    """Render stairs-1.png (32x80 opaque) or stairs-2.png (32x160 opaque).

    Weathered Akkala Citadel stone & autumn timber-framed mountain staircase featuring:
      - Outer autumn-draped highland cliff shoulders (x=0..4, x=27..31)
      - Citadel stone & cedar timber balustrades (x=5..7, x=24..26) with dark iron straps & fallen maple leaves!
      - Weathered Akkala cut-stone treads framed by warm cedar nosing & scattered autumn leaf corners!
    """
    W = 32
    rgba = np.zeros((H, W, 4), dtype=np.uint8)
    rgb = np.zeros((H, W, 3), dtype=np.uint8)

    # 1. Outer highland cliff shoulders mapped cleanly from face_ref
    for y in range(H):
        fy = int(round(y * 95.0 / max(1, H - 1))) if H == 80 else (
            y if y < 80 else 16 + ((y - 16) % 64) if y < H - 16 else 96 - (H - y)
        )
        fy = max(0, min(95, fy))
        for x in range(0, 6):
            rgb[y, x] = face_ref[fy, x, :3]
        for x in range(26, 32):
            rgb[y, x] = face_ref[fy, 64 - (32 - x), :3]

    # 2. Akkala Citadel timber & iron-bound balustrades (x=5..7, x=24..26) with fallen maple leaves
    for y in range(5, H):
        foot_dark = max(0.0, (y - (H - 12.5)) / 11.5)
        tier_mod = (y - 5) % 16
        post_idx = (y - 5) // 16

        jut_l = 1 if (19 <= (y % 48) <= 29) else 0
        jut_r = 1 if (31 <= (y % 48) <= 41) else 0
        rgb[y, 4 + jut_l] = V_RGB[0] if foot_dark > 0.35 else V_RGB[1]
        rgb[y, 27 - jut_r] = V_RGB[0] if foot_dark > 0.35 else V_RGB[1]

        # Left balustrade (x=5..7): weathered citadel stone cap + iron bracket + warm cedar post + maple leaf
        for bx in (5, 6, 7):
            if bx <= 4 + jut_l:
                continue
            if tier_mod == 0:
                col = V_RGB[1]
            elif tier_mod == 1 and y < H - 14:
                # Warm stone cap with occasional crimson/amber fallen maple leaf!
                if post_idx % 2 == 0 and bx == 6:
                    col = M_RGB[4]
                elif post_idx % 2 == 1 and bx == 5:
                    col = M_RGB[2]
                else:
                    col = R_RGB[5] if bx == 5 else (R_RGB[4] if bx == 6 else R_RGB[2])
            elif tier_mod == 2 and y < H - 14:
                if post_idx % 2 == 0 and bx == 6:
                    col = M_RGB[2]
                else:
                    col = R_RGB[4] if bx == 5 else (R_RGB[3] if bx == 6 else R_RGB[1])
            elif tier_mod in (5, 6) and y < H - 14:
                # Dark forged Akkala citadel iron band with warm bronze/amber rivet!
                col = T_RGB[3] if (tier_mod == 5 and bx == 6) else (V_RGB[2] if bx == 5 else V_RGB[1])
            else:
                col = T_RGB[3] if bx == 5 else (T_RGB[2] if bx == 6 else T_RGB[0])

            if foot_dark > 0.60:
                col = V_RGB[0] if foot_dark > 0.84 else V_RGB[1]
            elif foot_dark > 0.28 and col not in V_RGB:
                col = T_RGB[0]
            rgb[y, bx] = col

        # Right balustrade (x=24..26)
        for bx in (24, 25, 26):
            if bx >= 27 - jut_r:
                continue
            if tier_mod == 0:
                col = V_RGB[1]
            elif tier_mod == 1 and y < H - 14:
                if post_idx % 2 == 1 and bx == 25:
                    col = M_RGB[3]
                else:
                    col = R_RGB[4] if bx == 24 else (R_RGB[3] if bx == 25 else R_RGB[1])
            elif tier_mod == 2 and y < H - 14:
                if post_idx % 2 == 1 and bx == 25:
                    col = M_RGB[1]
                else:
                    col = R_RGB[3] if bx == 24 else (R_RGB[2] if bx == 25 else R_RGB[0])
            elif tier_mod in (5, 6) and y < H - 14:
                col = T_RGB[2] if (tier_mod == 5 and bx == 24) else V_RGB[1]
            else:
                col = T_RGB[2] if bx == 24 else (T_RGB[1] if bx == 25 else T_RGB[0])

            if foot_dark > 0.60:
                col = V_RGB[0] if foot_dark > 0.84 else V_RGB[1]
            elif foot_dark > 0.28 and col not in V_RGB:
                col = T_RGB[0]
            rgb[y, bx] = col

    # 3. Top autumn-leaf threshold & Akkala timber-framed citadel head-beam landing (y = 0..7, x = 5..26)
    for y in range(0, 8):
        for x in range(5, 27):
            if x in (5, 6, 7, 24, 25, 26):
                if y <= 1:
                    # Maple leaves draped over top citadel stone newel posts
                    rgb[y, x] = M_RGB[4] if (y == 0 and x in (5, 6, 24)) else M_RGB[2]
                elif y == 2:
                    rgb[y, x] = R_RGB[5] if x in (5, 24) else R_RGB[3]
                elif y == 3:
                    rgb[y, x] = V_RGB[2] if x in (6, 25) else R_RGB[2]  # iron collar
                elif y <= 6:
                    rgb[y, x] = T_RGB[3] if x in (5, 24) else (T_RGB[2] if x in (6, 25) else T_RGB[0])
                else:
                    rgb[y, x] = V_RGB[1]
                continue

            gr = hash2(x // 2, y, seed + 31)
            if y <= 1:
                # Autumn highland path & scattered golden/crimson leaves at cliff brow
                if x in (8, 9, 22, 23):
                    col = M_RGB[4] if y == 0 else M_RGB[2]
                else:
                    col = R_RGB[5] if gr > 0.40 else R_RGB[4]
            elif y == 2:
                col = M_RGB[3] if x in (8, 23) else (R_RGB[5] if gr > 0.42 else R_RGB[4])
            elif y in (3, 4):
                # Warm cedar timber threshold beam with iron center boss
                if y == 4 and x in (15, 16):
                    col = V_RGB[2]
                else:
                    col = T_RGB[4] if (y == 3 and 10 <= x <= 21) else T_RGB[3]
            elif y == 5:
                col = T_RGB[2] if 9 <= x <= 22 else T_RGB[1]
            elif y == 6:
                col = T_RGB[0]
            else:
                col = V_RGB[0] if x <= 9 else V_RGB[1]
            rgb[y, x] = col

    # 4. Weathered Akkala Citadel cut-stone & timber-framed steps (y = 8..H-1, x = 8..23)
    step_h = 6
    for y in range(8, H):
        foot_dark = max(0.0, (y - (H - 11.5)) / 10.5)

        # Mid-cliff Akkala citadel timber & cut-stone bastion landing on stairs-2 (y = 74..85)!
        if H == 160 and 74 <= y <= 85:
            ly = y - 74
            for x in range(8, 24):
                gr = hash2(x // 2, ly, seed + 99)
                leaf_l = (x <= 10 and ly <= 3)
                leaf_r = (x >= 21 and 4 <= ly <= 7)
                if ly == 0:
                    col = M_RGB[4] if x in (8, 9) else (T_RGB[4] if 10 <= x <= 21 else T_RGB[3])
                elif ly <= 7:
                    if leaf_l and (x <= 9 or gr > 0.35):
                        col = M_RGB[4] if ly <= 1 else M_RGB[2]
                    elif leaf_r and (x >= 22 or gr > 0.38):
                        col = M_RGB[3] if ly <= 5 else M_RGB[1]
                    elif ly in (3, 4) and 11 <= x <= 20:
                        # Citadel iron-and-stone heraldic centerpiece inlay
                        if x in (14, 15, 16, 17):
                            col = V_RGB[2] if (ly == 4 or x in (14, 17)) else M_RGB[4]
                        else:
                            col = R_RGB[5] if gr > 0.42 else R_RGB[4]
                    elif x in (8, 23):
                        col = T_RGB[1]
                    else:
                        col = R_RGB[4] if gr > 0.38 else R_RGB[3]
                elif ly == 8:
                    col = T_RGB[4] if 10 <= x <= 21 else T_RGB[3]
                elif ly == 9:
                    col = T_RGB[1]
                elif ly == 10:
                    col = T_RGB[0]
                else:
                    col = V_RGB[0] if x <= 10 else V_RGB[1]
                rgb[y, x] = col
            continue

        adj_y = (y - 8) if (H < 160 or y < 74) else (y - 86)
        step_idx = adj_y // step_h
        ry = adj_y % step_h
        has_joint = (step_idx % 2 == 0)
        joint_x = 12 + ((step_idx * 5) % 7)

        # Occasional fallen crimson/amber maple leaf clusters tucked in step corners
        leaf_l_on = (step_idx % 3 == 0) and (foot_dark < 0.35)
        leaf_r_on = (step_idx % 3 == 2) and (foot_dark < 0.35)

        for x in range(8, 24):
            gr = hash2(x // 2, step_idx * 7 + ry, seed + 103)

            if leaf_l_on and x <= 10 and ry <= 2:
                if ry == 0:
                    col = M_RGB[4] if x <= 9 else M_RGB[3]
                elif ry == 1:
                    col = M_RGB[3] if x <= 9 else M_RGB[2]
                else:
                    col = M_RGB[1]
            elif leaf_r_on and x >= 21 and ry <= 2:
                if ry == 0:
                    col = M_RGB[3] if x >= 22 else M_RGB[4]
                elif ry == 1:
                    col = M_RGB[2]
                else:
                    col = M_RGB[0]
            elif ry == 0:
                # Warm cedar timber front nosing beam with dark iron end-plates at x=9, 22
                if x == 8:
                    col = T_RGB[1]
                elif x in (9, 22) and step_idx % 2 == 1:
                    col = V_RGB[2]  # warm iron corner bracket
                elif 10 <= x <= 21:
                    col = T_RGB[4] if gr > 0.25 else T_RGB[3]
                else:
                    col = T_RGB[3] if gr > 0.42 else T_RGB[2]
            elif ry in (1, 2):
                # Weathered Akkala citadel cut-stone tread behind cedar nosing
                if has_joint and x == joint_x:
                    col = R_RGB[1] if ry == 1 else R_RGB[0]
                elif ry == 1:
                    col = R_RGB[5] if (11 <= x <= 20 and gr > 0.38) else R_RGB[4]
                else:
                    col = R_RGB[4] if (11 <= x <= 20 and gr > 0.48) else R_RGB[3]
            elif ry == 3:
                col = T_RGB[1] if (11 <= x <= 20 and gr > 0.45) else T_RGB[0]
            elif ry == 4:
                col = V_RGB[0] if (x <= 9 or x == 23 or gr < 0.36) else V_RGB[1]
            else:
                col = V_RGB[1] if (x <= 9 or x == 23) else (V_RGB[2] if gr > 0.38 else V_RGB[1])

            if foot_dark > 0.70:
                col = V_RGB[0] if (ry >= 3 or x in (8, 23)) else V_RGB[1]
            elif foot_dark > 0.36:
                if col in M_RGB:
                    col = M_RGB[0]
                elif col in (T_RGB[4], T_RGB[3], R_RGB[5], R_RGB[4]):
                    col = R_RGB[1]
                elif col in (T_RGB[2], T_RGB[1], R_RGB[3], R_RGB[2]):
                    col = R_RGB[0]
                elif col in (T_RGB[0], R_RGB[1], R_RGB[0]):
                    col = V_RGB[2]
                elif col in (V_RGB[3], V_RGB[2]):
                    col = V_RGB[1]

            rgb[y, x] = col

    rgba[:, :, :3] = rgb
    rgba[:, :, 3] = 255
    return rgba


# ---------------------------------------------------------------------------
# FALLS (192x64 RGBA) — 4-FRAME CRISP CERULEAN AUTUMN MOUNTAIN STREAM WATERFALL
# ---------------------------------------------------------------------------
def render_falls_piece(seed: int = 1009) -> np.ndarray:
    """Render falls.png (192x64 RGBA): 4-frame crisp clear cerulean-blue autumn mountain stream waterfall.

    Zones per 48x64 frame:
      - x_local = 7..40, y = 0..15:  Autumn-leaf-edged stream lip & bright white foam crest
      - x_local = 7..40, y = 16..47: Crisp cerulean-blue 32px-periodic mountain cascade
      - x_local = 4..43, y = 48..63: Bright white foaming plunge-pool splash billows
    """
    W, H = 192, 64
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    for frame in range(4):
        ox = frame * 48
        phase_y = frame * 8  # exact 8px shift per frame over 32px vertical repeat!

        for lx in range(48):
            x = ox + lx

            # 1) Stream lip & bright white foaming crest (y = 0..15, x_local = 7..40)
            if 7 <= lx <= 40:
                u = (lx - 7) / 33.0
                lip_curve = int(round(1.8 + 1.4 * math.sin(u * math.pi) + 0.5 * math.cos(lx * 0.6)))
                edge_l = lx - 7
                edge_r = 40 - lx

                for y in range(lip_curve, 16):
                    py_crest = (y - 16 - phase_y) % 32
                    s_col = value_noise_periodic_x(py_crest, lx * 1.4, 32, 5.5, 2.4, seed + 11)
                    rip = math.sin(y * 0.85 - frame * math.pi * 0.5 + math.sin(lx * 0.5) * 0.8)

                    # Curved organic maple-leaf bank accents softly rounding the very top stream corners
                    corner_d_l = edge_l + max(0, y - lip_curve)
                    corner_d_r = edge_r + max(0, y - lip_curve)
                    if corner_d_l <= 3 or corner_d_r <= 3:
                        is_left_c = corner_d_l <= 3
                        cd_c = corner_d_l if is_left_c else corner_d_r
                        if cd_c <= 1:
                            col = M_RGB[4] if is_left_c else M_RGB[3]
                        elif cd_c == 2:
                            col = M_RGB[3] if is_left_c else M_RGB[2]
                        else:
                            col = M_RGB[1] if is_left_c else M_RGB[0]
                    elif y < lip_curve + 2:
                        col = W_RGB[0] if (edge_l < 4 or edge_r < 4) else W_RGB[1]
                    elif y < 8:
                        if edge_r == 0:
                            col = W_RGB[0]
                        elif edge_r <= 2:
                            col = W_RGB[1]
                        elif rip > 0.22 or s_col > 0.58:
                            col = W_RGB[4] if y >= 5 else W_RGB[3]
                        else:
                            col = W_RGB[2] if s_col < 0.42 else W_RGB[3]
                    else:
                        # Bright white foam crest breaking over the sheer drop (y = 8..15)
                        if edge_r == 0:
                            col = W_RGB[0]
                        elif edge_r <= 2:
                            col = W_RGB[2] if s_col > 0.50 else W_RGB[1]
                        elif edge_l == 0:
                            col = W_RGB[3]
                        elif s_col > 0.50 or (8 <= y <= 12 and rip > -0.22):
                            col = W_RGB[4]
                        elif s_col > 0.30:
                            col = W_RGB[3]
                        else:
                            col = W_RGB[2]

                    rgba[y, x, :3] = col
                    rgba[y, x, 3] = 255

            # 2) Crisp clear cerulean-blue mountain cascade (y = 16..47, x_local = 7..40, seamless 32px period!)
            if 7 <= lx <= 40:
                edge_l = lx - 7
                edge_r = 40 - lx
                for y in range(16, 48):
                    py = (y - 16 - phase_y) % 32
                    s1 = value_noise_periodic_x(py, lx * 1.4, 32, 5.5, 2.4, seed + 11)
                    s2 = value_noise_periodic_x(py, lx * 0.8 + 7.0, 32, 10.5, 3.5, seed + 29)
                    flow = s1 * 0.62 + s2 * 0.38

                    if edge_r == 0:
                        col = W_RGB[0]
                    elif edge_r <= 2:
                        col = W_RGB[1] if flow > 0.45 else W_RGB[0]
                    elif edge_l == 0:
                        col = W_RGB[3] if flow > 0.42 else W_RGB[2]
                    else:
                        if flow > 0.68:
                            col = W_RGB[4]  # crisp bright white aerated foam streak
                        elif flow > 0.50:
                            col = W_RGB[3]  # sparkling sky-cerulean ribbon
                        elif flow > 0.32:
                            col = W_RGB[2]  # clear cerulean mountain stream body
                        elif flow > 0.19:
                            col = W_RGB[1]  # deep cerulean trough
                        else:
                            col = W_RGB[0]  # deep cobalt-cerulean shadow streak

                    rgba[y, x, :3] = col
                    rgba[y, x, 3] = 255

            # 3) Bright white foam splash & cerulean plunge-pool billows (y = 48..63, x_local = 4..43)
            if 4 <= lx <= 43:
                u_sp = (lx - 23.5) / 20.5
                dome = math.cos(max(-1.0, min(1.0, u_sp)) * math.pi * 0.5)
                puff = (
                    0.58 * dome
                    + 0.24 * math.sin(lx * 0.42 + frame * math.pi * 0.5) * dome
                    + 0.16 * math.cos(lx * 0.72 - frame * math.pi * 0.5) * dome
                )
                y_max = int(round(53.0 + puff * 9.5))
                y_min = 48 if (7 <= lx <= 40) else int(round(49.5 + (7 - lx if lx < 7 else lx - 40) * 1.1))
                if y_max <= y_min:
                    continue

                for y in range(max(48, y_min), min(64, y_max)):
                    dy_sp = (y - y_min) / max(1.0, float(y_max - y_min))
                    bub = hash2((lx + frame * 3) // 2, (y + frame) // 2, seed + 71)
                    if dy_sp < 0.42 and abs(u_sp) < 0.78:
                        col = W_RGB[4] if (bub > 0.26 or dy_sp < 0.22) else W_RGB[3]
                    elif dy_sp < 0.72:
                        col = W_RGB[4] if (bub > 0.62 and u_sp < 0.32) else (W_RGB[3] if bub > 0.28 else W_RGB[2])
                    else:
                        col = W_RGB[2] if bub > 0.44 else (W_RGB[1] if bub > 0.20 else W_RGB[0])

                    rgba[y, x, :3] = col
                    rgba[y, x, 3] = 255

    return rgba


# ---------------------------------------------------------------------------
# CAVE-UPPER (32x32 RGBA) & CAVE-LOWER (32x48 RGBA) — AUTUMN-LEAF DRAPED CAVERN
# ---------------------------------------------------------------------------
def render_cave_pieces(seed: int = 1103) -> tuple[np.ndarray, np.ndarray]:
    """Render cave-upper.png (32x32 RGBA) & cave-lower.png (32x48 RGBA):
    autumn-leaf draped highland rock cavern entrance with cedar-braced stone arch & deep #140b14 void.
    """
    W = 32
    upper = np.zeros((32, W, 4), dtype=np.uint8)
    lower = np.zeros((48, W, 4), dtype=np.uint8)

    # --- CAVE-UPPER (32x32): Billowing crimson/gold maple canopy brow + weathered highland stone arch ---
    for y in range(32):
        for x in range(W):
            dx = abs(x - 15.5)
            max_dx = 15.5 - max(0.0, (9.0 - y) * 0.72) + (hash2(x // 2, y // 2, seed) - 0.5) * 1.1
            if y < 2 or dx > max_dx:
                continue

            is_right = x >= 16
            gr = hash2(x // 2, y // 2, seed + 17)

            # Lush crimson, burnt-orange & golden-amber maple foliage draping the cavern brow (y = 2..10)
            leaf_brow_bot = int(
                round(8.8 + 1.8 * math.cos((x - 15.5) / 15.5 * math.pi * 0.85) + 0.9 * math.sin(x * 0.65))
            )
            if y <= leaf_brow_bot:
                hue_m = 0 if x < 12 else (1 if x < 21 else 2)
                if y <= 4:
                    col = M_RGB[5] if (not is_right and hue_m == 0) else (M_RGB[4] if not is_right else M_RGB[3])
                elif y < leaf_brow_bot - 1:
                    col = pick_autumn_tone(hue_m, 3 if not is_right else 2)
                elif y == leaf_brow_bot - 1:
                    col = pick_autumn_tone(hue_m, 2 if not is_right else 1)
                else:
                    col = M_RGB[0]
            elif y >= 15:
                # Weathered highland granite cavern arch opening (y = 15..31)
                arch_half_w = max(0.0, 9.2 - max(0.0, (24.0 - y) * 0.70))
                if y >= 18 and dx < arch_half_w:
                    # Deep plum-umber cavern interior (#140b14 / #24141e receding inner stone ring)
                    if arch_half_w - dx <= 1.3 or y <= 19:
                        col = V_RGB[1] if is_right else V_RGB[2]
                    else:
                        col = V_RGB[0]
                elif dx <= arch_half_w + 3.4:
                    # Chiseled highland stone voussoirs framing the cavern mouth
                    if y == 15:
                        col = V_RGB[1]
                    elif not is_right:
                        col = R_RGB[5] if (dx <= arch_half_w + 1.5 and gr > 0.35) else (R_RGB[4] if gr > 0.35 else R_RGB[3])
                    else:
                        col = R_RGB[2] if gr > 0.45 else (R_RGB[1] if gr > 0.25 else R_RGB[0])
                else:
                    # Rugged weathered russet-taupe highland cliff surround
                    if dx > max_dx - 1.2:
                        col = V_RGB[1] if is_right else R_RGB[0]
                    elif not is_right:
                        col = R_RGB[4] if gr > 0.42 else R_RGB[3]
                    else:
                        col = R_RGB[1] if gr > 0.42 else R_RGB[0]
            else:
                # Weathered highland lintel rock & rustic timber brace under the autumn foliage canopy
                if y == leaf_brow_bot + 1:
                    col = V_RGB[0] if is_right else V_RGB[1]
                elif 11 <= y <= 14 and dx <= 11.0:
                    # Heavy weathered Akkala cedar timber lintel beam spanning the cavern brow!
                    if y == 11:
                        col = T_RGB[4] if not is_right else T_RGB[3]
                    elif y == 14:
                        col = T_RGB[0]
                    elif dx <= 2.2:
                        col = V_RGB[2]  # forged iron center bracket
                    else:
                        col = (T_RGB[3] if gr > 0.38 else T_RGB[2]) if not is_right else (T_RGB[2] if gr > 0.45 else T_RGB[1])
                else:
                    col = (R_RGB[4] if gr > 0.40 else R_RGB[3]) if not is_right else (R_RGB[2] if gr > 0.45 else R_RGB[1])

            upper[y, x, :3] = col
            upper[y, x, 3] = 255

    # Clustered autumn maple-ivy drapes framing the upper cavern arch corners (organic leafy clusters!)
    arch_leaf_clusters = [
        # Left upper arch autumn ivy spray
        (7, 15, M_RGB[4]), (8, 15, M_RGB[5]), (9, 15, M_RGB[3]), (10, 15, M_RGB[2]),
        (7, 16, M_RGB[3]), (8, 16, M_RGB[4]), (9, 16, M_RGB[2]), (10, 16, M_RGB[1]), (11, 16, M_RGB[3]),
        (8, 17, M_RGB[2]), (9, 17, M_RGB[1]), (10, 17, M_RGB[2]), (11, 17, M_RGB[0]),
        (7, 18, M_RGB[3]), (8, 18, M_RGB[1]), (9, 18, M_RGB[0]),
        (7, 19, M_RGB[2]), (8, 19, M_RGB[0]),
        # Right upper arch crimson maple drape
        (21, 15, M_RGB[3]), (22, 15, M_RGB[4]), (23, 15, M_RGB[2]), (24, 15, M_RGB[1]),
        (20, 16, M_RGB[2]), (21, 16, M_RGB[3]), (22, 16, M_RGB[2]), (23, 16, M_RGB[1]), (24, 16, M_RGB[0]),
        (21, 17, M_RGB[1]), (22, 17, M_RGB[2]), (23, 17, M_RGB[1]), (24, 17, M_RGB[0]),
        (22, 18, M_RGB[1]), (23, 18, M_RGB[2]), (24, 18, M_RGB[0]),
        (23, 19, M_RGB[1]), (24, 19, M_RGB[0]),
    ]
    for px, py, c in arch_leaf_clusters:
        if 0 <= px < W and 0 <= py < 32:
            upper[py, px, :3] = c
            upper[py, px, 3] = 255

    # --- CAVE-LOWER (32x48): Highland rock jambs, cedar mine-posts, fallen leaf drifts & #140b14 void ---
    for y in range(48):
        for x in range(W):
            dx = abs(x - 15.5)
            max_dx = 15.2 - (0.6 if (hash2(x, y // 4, seed + 51) > 0.72) else 0.0)
            if dx > max_dx:
                continue

            is_right = x >= 16
            gr = hash2(x // 2, y // 2, seed + 67)
            open_half_w = 8.8 if y < 44 else 9.2

            if y >= 44 and dx <= 12.2:
                # Autumn leaf-scattered stone cavern sill at ground level (y = 44..47)
                if y == 44 and (6.4 <= dx <= 11.6):
                    col = M_RGB[4] if not is_right else M_RGB[2]
                elif y == 45:
                    col = M_RGB[2] if dx >= 6.8 else R_RGB[2]
                elif y == 46:
                    col = R_RGB[1] if dx >= 6.5 else V_RGB[2]
                else:
                    col = V_RGB[1] if dx < 8.5 else V_RGB[0]
            elif dx < open_half_w:
                # Deep plum-umber cavern void (#140b14) with subtle receding inner rock rib on left
                if not is_right and (open_half_w - dx) <= 1.4 and y < 42:
                    col = V_RGB[2] if (y % 11 < 6) else V_RGB[1]
                elif is_right and (open_half_w - dx) <= 1.1:
                    col = V_RGB[1]
                elif y >= 42:
                    col = V_RGB[1] if (y >= 43 and dx < 6.0) else V_RGB[0]
                else:
                    col = V_RGB[0]
            elif dx <= 11.4:
                # Warm autumn cedar timber portal jamb posts with iron collars & banked fallen leaves at base
                if y >= 40:
                    col = (M_RGB[3] if y <= 41 else M_RGB[1]) if not is_right else (M_RGB[2] if y <= 41 else M_RGB[0])
                elif y in (13, 14, 30, 31):
                    col = V_RGB[2] if not is_right else V_RGB[1]  # dark forged iron post strap
                elif not is_right:
                    col = T_RGB[4] if (dx < 9.8 and gr > 0.35) else (T_RGB[3] if gr > 0.30 else T_RGB[2])
                else:
                    col = T_RGB[2] if (dx < 9.8 and gr > 0.48) else (T_RGB[1] if gr > 0.32 else T_RGB[0])
            else:
                # Outer weathered russet-taupe highland rock surround + grounded foot shadow
                foot_d = max(0.0, (y - 36.5) / 10.5)
                if dx > max_dx - 1.1:
                    col = V_RGB[1] if (is_right or foot_d > 0.4) else R_RGB[0]
                elif foot_d > 0.65:
                    col = V_RGB[0] if foot_d > 0.86 else V_RGB[1]
                elif not is_right:
                    col = R_RGB[3] if gr > 0.42 else R_RGB[2]
                else:
                    col = R_RGB[1] if gr > 0.45 else R_RGB[0]

            lower[y, x, :3] = col
            lower[y, x, 3] = 255

    return upper, lower


# ---------------------------------------------------------------------------
# LADDER (32x64 RGBA), VINE (16x64 RGBA), BRIDGE (80x48 RGBA)
# ---------------------------------------------------------------------------
def render_ladder_piece() -> np.ndarray:
    """Render ladder.png (32x64 RGBA): warm Akkala cedar-and-rope climbing ladder.

    Zones (sheerPaint.ts contract):
      - y = 0..15:  Plateau cedar mooring pegs & rope hooks (y=0..4 transparent)
      - y = 16..47: 32px seamless vertical repeat (rails x=8..10 & x=21..23, rungs every 8px)
      - y = 48..63: Bottom 16px resting cleanly at highland cliff foot
    """
    W, H = 32, 64
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    def put(x: int, y: int, c: tuple[int, int, int]) -> None:
        if 0 <= x < W and 0 <= y < H:
            rgba[y, x, :3] = c
            rgba[y, x, 3] = 255

    # 1. Top cedar mooring stakes & rope hooks (y = 5..15) with small autumn leaf accent
    for rx0 in (8, 21):
        put(rx0, 5, T_RGB[4])
        put(rx0 + 1, 5, T_RGB[3])
        put(rx0 + 2, 5, T_RGB[1])
        for y in range(6, 10):
            put(rx0, y, T_RGB[3] if y == 6 else T_RGB[2])
            put(rx0 + 1, y, T_RGB[2] if y <= 7 else T_RGB[1])
            put(rx0 + 2, y, T_RGB[0])
            put(rx0 + 3, y, V_RGB[1])
        # Braided hemp-rope anchor curving over the autumn cliff lip (y = 10..15)
        for y in range(10, 16):
            put(rx0, y, T_RGB[4] if y in (10, 11) else T_RGB[3])
            put(rx0 + 1, y, T_RGB[3] if y in (11, 12) else T_RGB[2])
            put(rx0 + 2, y, T_RGB[1])
            put(rx0 + 3, y, V_RGB[1])

    # Subtle crimson/amber maple leaf caught on the left plateau anchor stake
    put(7, 6, M_RGB[4])
    put(6, 7, M_RGB[2])
    put(7, 7, M_RGB[1])

    # 2. Vertical warm cedar timber side rails & cliff drop-shadow (y = 16..61)
    for y in range(16, 62):
        for rx0 in (8, 21):
            if y == 61:
                put(rx0, y, V_RGB[1])
                put(rx0 + 1, y, V_RGB[0])
                put(rx0 + 2, y, V_RGB[0])
                continue
            gr = hash2(rx0, y // 3, 6501)
            put(rx0 - 1, y, V_RGB[1])
            put(rx0, y, T_RGB[4] if gr > 0.42 else T_RGB[3])
            put(rx0 + 1, y, T_RGB[2] if gr > 0.35 else T_RGB[1])
            put(rx0 + 2, y, T_RGB[0])
            put(rx0 + 3, y, V_RGB[0] if y > 52 else V_RGB[1])

    # 3. Rope-lashed warm cedar rungs every 8px (y_rung in 18, 26, 34, 42 [exact 32px period!], plus 50, 58)
    for ry0 in (18, 26, 34, 42, 50, 58):
        for x in range(7, 25):
            if x in (7, 8, 9, 10, 21, 22, 23, 24):
                # Braided rope lashing knots binding cedar rung to rail
                if x in (8, 9, 21, 22):
                    put(x, ry0 - 1, R_RGB[5] if x in (8, 21) else T_RGB[3])
                    put(x, ry0, T_RGB[4] if x in (8, 21) else T_RGB[3])
                    put(x, ry0 + 1, T_RGB[2])
                    put(x, ry0 + 2, T_RGB[0])
                elif x in (7, 24):
                    put(x, ry0, T_RGB[2] if x == 7 else T_RGB[0])
                    put(x, ry0 + 1, V_RGB[1])
            else:
                wear = 1 if (14 <= x <= 17) else 0
                put(x, ry0 - 1, V_RGB[2])
                put(x, ry0, R_RGB[6] if (wear and x % 2 == 0) else T_RGB[4])
                put(x, ry0 + 1, T_RGB[2] if x < 18 else T_RGB[1])
                put(x, ry0 + 2, V_RGB[1])

    return rgba


def render_vine_piece() -> np.ndarray:
    """Render vine.png (16x64 RGBA): crimson-and-amber autumn ivy climbing vine.

    Zones (sheerPaint.ts contract):
      - y = 0..15:  Autumn maple-ivy root crown anchored on plateau rim
      - y = 16..47: Exact 32px vertical periodic woody climbing vine + lush crimson & amber ivy leaves
      - y = 48..63: Tapered trailing autumn ivy tip
    """
    W, H = 16, 64
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    def put(x: int, y: int, c: tuple[int, int, int]) -> None:
        if 0 <= x < W and 0 <= y < H:
            rgba[y, x, :3] = c
            rgba[y, x, 3] = 255

    # 1. Top plateau autumn ivy root crown (y = 5..15)
    for y in range(6, 16):
        cx = 7 + int(round(math.sin((y - 16) * 2.0 * math.pi / 16.0) * 1.2))
        put(cx - 1, y, V_RGB[2])
        put(cx, y, T_RGB[3] if y % 2 == 0 else T_RGB[2])
        put(cx + 1, y, T_RGB[1])
        put(cx + 2, y, V_RGB[1])

    # Lush crimson & golden-amber maple-ivy anchor cluster at cliff lip (y = 7..14)
    for dx, dy, c in (
        (-2, 7, M_RGB[5]), (-1, 7, M_RGB[4]), (0, 7, M_RGB[3]), (1, 7, M_RGB[2]),
        (-3, 8, M_RGB[4]), (-2, 8, M_RGB[3]), (1, 8, M_RGB[1]), (2, 8, M_RGB[2]),
        (-3, 9, M_RGB[2]), (-2, 9, M_RGB[1]), (2, 9, M_RGB[0]),
        (-3, 12, M_RGB[3]), (-2, 11, M_RGB[4]), (-2, 12, M_RGB[2]), (-1, 13, M_RGB[0]),
        (2, 12, M_RGB[3]), (3, 12, M_RGB[4]), (3, 13, M_RGB[1]), (2, 13, M_RGB[0]),
    ):
        put(7 + dx, dy, c)

    # 2. Seamless 32px periodic climbing autumn ivy body (y = 16..47) + trailing tip (y = 48..61)
    for y in range(16, 62):
        phase = ((y - 16) % 32) * (2.0 * math.pi / 16.0)
        cx = 7 + int(round(math.sin(phase) * 1.5))

        if y >= 57:
            # Tapered crimson-amber trailing ivy tendril tip (y = 57..61)
            if y <= 58:
                put(cx - 1, y, M_RGB[3])
                put(cx, y, M_RGB[2])
                put(cx + 1, y, M_RGB[0])
            elif y <= 60:
                put(cx, y, M_RGB[4] if y == 59 else M_RGB[2])
                put(cx + 1, y, V_RGB[1])
            else:
                put(cx, y, M_RGB[1])
            continue

        # Twisting woody climbing vine stem + cliff contact shadow
        twist = (y % 3 == 0)
        put(cx - 1, y, V_RGB[2])
        put(cx, y, T_RGB[3] if twist else T_RGB[2])
        put(cx + 1, y, T_RGB[1] if twist else T_RGB[0])
        put(cx + 2, y, V_RGB[1])

        py32 = (y - 16) % 32
        # Rich alternating clusters of crimson, burnt-orange, and golden-amber autumn ivy leaves!
        # Every 4px along the 32px period (py32 in 0,4,8,12,16,20,24,28) -> lush climbable silhouette!
        if py32 in (0, 8, 16, 24) and y < 55:
            # Left-side broad 3-lobed autumn ivy leaf cluster (alternating golden-amber & crimson!)
            is_gold = (py32 in (0, 16))
            c_hi = M_RGB[5] if is_gold else M_RGB[3]
            c_md = M_RGB[4] if is_gold else M_RGB[2]
            c_lo = M_RGB[2] if is_gold else M_RGB[1]
            c_sh = M_RGB[1] if is_gold else M_RGB[0]
            put(cx - 2, y, c_hi)
            put(cx - 3, y, c_md)
            put(cx - 4, y + 1, c_md)
            put(cx - 3, y + 1, c_lo)
            put(cx - 2, y + 1, c_sh)
            put(cx - 1, y + 1, c_sh)
            put(cx - 3, y + 2, c_sh)
            put(cx - 2, y + 2, V_RGB[1])
        elif py32 in (4, 12, 20, 28) and y < 55:
            # Right-side broad 3-lobed autumn ivy leaf cluster (alternating burnt-orange & crimson!)
            is_orange = (py32 in (4, 20))
            c_hi = M_RGB[4] if is_orange else M_RGB[3]
            c_md = M_RGB[3] if is_orange else M_RGB[2]
            c_lo = M_RGB[2] if is_orange else M_RGB[1]
            c_sh = M_RGB[0]
            put(cx + 1, y, c_hi)
            put(cx + 2, y, c_md)
            put(cx + 3, y, c_lo)
            put(cx + 2, y + 1, c_lo)
            put(cx + 3, y + 1, c_sh)
            put(cx + 4, y + 1, c_lo)
            put(cx + 2, y + 2, c_sh)
            put(cx + 3, y + 2, V_RGB[1])

    return rgba


def render_bridge_piece() -> np.ndarray:
    """Render bridge.png (80x48 RGBA): warm Akkala autumn cedar-plank & rope suspension bridge.

    Exact sheerPaint.ts coordinates:
      - x = 0..31:  Left cedar-and-iron mooring posts (x=6..11) + left transition span
      - x = 32..47: Center 16px horizontally repeating suspension bridge span
      - x = 48..79: Right transition span + right cedar-and-iron mooring posts (x=68..73)
      - y = 18..37: Walkable autumn cedar plank deck (20px tall)
    """
    W, H = 80, 48
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    def put(x: int, y: int, c: tuple[int, int, int]) -> None:
        if 0 <= x < W and 0 <= y < H:
            rgba[y, x, :3] = c
            rgba[y, x, 3] = 255

    def rope_catenary_y(x: int, base_y: float) -> int:
        if x < 24:
            t = (24 - x) / 14.0
            return int(round(base_y - min(1.3, max(0.0, t)) * 3.2))
        elif x > 55:
            t = (x - 55) / 14.0
            return int(round(base_y - min(1.3, max(0.0, t)) * 3.2))
        else:
            return int(round(base_y + 0.45 * math.cos(2.0 * math.pi * (x - 32) / 16.0)))

    # 1. Back suspension handrail rope (around y=7..10) & vertical suspender cords (every 8px)
    for x in range(10, 70):
        ry = rope_catenary_y(x, 9.0)
        put(x, ry - 1, T_RGB[4] if (x % 2 == 0) else T_RGB[3])
        put(x, ry, T_RGB[2])
        put(x, ry + 1, V_RGB[2])

        if 14 <= x <= 65 and (x % 8 == 3):
            for sy in range(ry + 1, 18):
                put(x, sy, T_RGB[3] if sy % 2 == 0 else T_RGB[2])
                put(x + 1, sy, V_RGB[2])

    # 2. Walkable warm autumn cedar plank deck (y = 18..37, x = 8..71; 4 planks * 4px = 16px exact center repeat!)
    for x in range(8, 72):
        on_plateau = (x < 13) or (x > 66)
        plank_idx = x // 4
        px_in_plank = x % 4

        for sy in (20, 21, 34, 35):
            put(x, sy, T_RGB[0] if sy in (20, 34) else V_RGB[1])

        if px_in_plank == 0 and not on_plateau:
            for y in (19, 20, 21, 34, 35, 36):
                put(x, y, V_RGB[1] if y in (20, 35) else V_RGB[2])
            continue

        len_var = ((plank_idx % 4) * 3) % 2
        y0 = 18 + (0 if on_plateau else len_var)
        y1 = 37 - (0 if on_plateau else ((plank_idx + 1) % 2))

        for y in range(y0, y1 + 1):
            gr = hash2(plank_idx % 4, y // 3, 6709)
            is_footpath = (23 <= y <= 32)

            # Scattered fallen autumn maple leaf touches on unwalked outer plank ends (periodic mod 16!)
            if y == y0 + 1 and px_in_plank == 1 and (plank_idx % 4 == 1) and not on_plateau:
                col = M_RGB[4]
            elif y == y0 + 2 and px_in_plank == 2 and (plank_idx % 4 == 1) and not on_plateau:
                col = M_RGB[2]
            elif y == y1 - 2 and px_in_plank == 2 and (plank_idx % 4 == 3) and not on_plateau:
                col = M_RGB[3]
            elif y == y0:
                col = T_RGB[4] if px_in_plank == 1 else T_RGB[3]
            elif y == y1:
                col = T_RGB[0]
            elif px_in_plank == 1:
                col = T_RGB[4]
            elif px_in_plank == 2:
                if is_footpath:
                    col = T_RGB[4] if gr > 0.42 else T_RGB[3]
                else:
                    col = T_RGB[3] if gr > 0.40 else T_RGB[2]
            else:
                col = T_RGB[2] if (is_footpath and gr > 0.48) else T_RGB[1]

            put(x, y, col)

        # Crisp 2px underside cedar plank thickness & shadow
        if y1 + 1 < H:
            put(x, y1 + 1, T_RGB[0] if px_in_plank in (1, 2) else V_RGB[1])
        if y1 + 2 < H:
            put(x, y1 + 2, V_RGB[1])

    # 3. Foreground front suspension handrail rope & lashings (around y = 34..39)
    for x in range(10, 70):
        fy = rope_catenary_y(x, 36.0)
        put(x, fy, T_RGB[4] if (x % 2 == 0) else T_RGB[3])
        put(x, fy + 1, T_RGB[2])
        put(x, fy + 2, V_RGB[1])
        if 14 <= x <= 65 and (x % 8 == 7):
            put(x, fy - 1, T_RGB[3])
            put(x, fy + 3, V_RGB[1])

    # 4. Warm autumn cedar & forged-iron mooring posts at both highland rims!
    for px0 in (6, 68):
        for py0, py1 in ((3, 20), (27, 45)):
            for y in range(py0, py1 + 1):
                for dx in range(6):
                    x = px0 + dx
                    if dx in (0, 5) and y == py0:
                        continue
                    if y == py0:
                        # Sunlit autumn maple leaf / carved cedar finial cap
                        col = M_RGB[4] if (py0 == 3 and dx in (1, 2)) else (T_RGB[4] if dx <= 2 else T_RGB[2])
                    elif y == py0 + 1:
                        col = M_RGB[2] if (py0 == 3 and dx == 2) else (T_RGB[4] if dx <= 2 else T_RGB[2])
                    elif y in (py0 + 3, py0 + 4) and 1 <= dx <= 4:
                        # Forged dark iron citadel band + warm amber-bronze stud
                        col = M_RGB[4] if (y == py0 + 3 and dx == 2) else (V_RGB[2] if dx <= 2 else V_RGB[1])
                    elif y in (py0 + 7, py0 + 8) and 1 <= dx <= 4:
                        # Thick braided hemp rope coiled around cedar post
                        col = R_RGB[5] if (y == py0 + 7 and dx <= 2) else (T_RGB[3] if dx <= 3 else T_RGB[1])
                    elif y == py1:
                        col = V_RGB[1]
                    else:
                        if dx == 0:
                            col = V_RGB[2]
                        elif dx == 1:
                            col = T_RGB[4]
                        elif dx in (2, 3):
                            col = T_RGB[3] if dx == 2 else T_RGB[2]
                        elif dx == 4:
                            col = T_RGB[0]
                        else:
                            col = V_RGB[1]
                    put(x, y, col)

    return rgba


# ---------------------------------------------------------------------------
# PIXEL METRIC VERIFICATION & 2X CONTACT SHEET
# ---------------------------------------------------------------------------
SIZES: dict[str, tuple[int, int, bool]] = {
    "face-96-a":  (64, 96,  True),
    "face-96-b":  (64, 96,  True),
    "face-96-c":  (64, 96,  True),
    "face-48-a":  (64, 48,  True),
    "face-48-b":  (64, 48,  True),
    "lobe":       (64, 96,  False),
    "lobe-96":    (64, 128, False),
    "corner":     (64, 96,  False),
    "side":       (32, 96,  False),
    "rim":        (48, 16,  False),
    "drop":       (64, 48,  False),
    "stairs-1":   (32, 80,  True),
    "stairs-2":   (32, 160, True),
    "falls":      (192, 64, False),
    "cave-upper": (32, 32,  False),
    "cave-lower": (32, 48,  False),
    "ladder":     (32, 64,  False),
    "vine":       (16, 64,  False),
    "bridge":     (80, 48,  False),
}


def save_rgba_png(arr: np.ndarray, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    out = arr.copy()
    out[out[:, :, 3] == 0] = 0
    Image.fromarray(out, "RGBA").save(path)


def measure_piece(arr: np.ndarray) -> dict[str, Any]:
    h, w, _ = arr.shape
    alpha = arr[:, :, 3]
    av = int(np.sum((alpha > 0) & (alpha < 255)))
    op = alpha == 255
    rgb = arr[:, :, :3]
    op_px = rgb[op]

    pv = 0
    pure_black = 0
    for px in np.unique(op_px.reshape(-1, 3), axis=0):
        t = (int(px[0]), int(px[1]), int(px[2]))
        if t == (0, 0, 0):
            pure_black += int(np.sum((op_px == px).all(axis=-1)))
        if t not in PALETTE_SET:
            pv += int(np.sum((op_px == px).all(axis=-1)))

    af = arr.astype(np.float32)
    lgrid = 0.299 * af[:, :, 0] + 0.587 * af[:, :, 1] + 0.114 * af[:, :, 2]
    luma = lgrid[op]

    same_rd = (
        (rgb[:-1, :-1] == rgb[:-1, 1:]).all(axis=-1)
        & (rgb[:-1, :-1] == rgb[1:, :-1]).all(axis=-1)
        & op[:-1, :-1]
    )
    rb_flat = float(same_rd.sum() / max(1, int(op[:-1, :-1].sum())) * 100.0)

    mh = op[:, :-1] & op[:, 1:]
    adj_dl = float(np.mean(np.abs(np.diff(lgrid, axis=1))[mh])) if np.any(mh) else 0.0

    seam_mask = op[:, 0] & op[:, -1]
    wrap_dl = float(np.mean(np.abs(lgrid[:, 0] - lgrid[:, -1])[seam_mask])) if np.any(seam_mask) else 0.0

    return {
        "w": w,
        "h": h,
        "op_pct": round(float(np.mean(op) * 100.0), 1),
        "pv": pv,
        "av": av,
        "black": pure_black,
        "cols": int(len(np.unique(op_px.reshape(-1, 3), axis=0))),
        "dark_pct": round(float(np.mean(luma < 40.0) * 100.0), 1),
        "rb_flat": round(rb_flat, 1),
        "adj_dl": round(adj_dl, 1),
        "wrap_dl": round(wrap_dl, 1),
    }


def cross_seam_dl(left: np.ndarray, right: np.ndarray) -> float:
    lf = left.astype(np.float32)
    rf = right.astype(np.float32)
    ll = 0.299 * lf[:, -1, 0] + 0.587 * lf[:, -1, 1] + 0.114 * lf[:, -1, 2]
    rl = 0.299 * rf[:, 0, 0] + 0.587 * rf[:, 0, 1] + 0.114 * rf[:, 0, 2]
    return round(float(np.mean(np.abs(ll - rl))), 1)


def build_contact_sheet_2x(pieces: dict[str, np.ndarray], out_path: Path) -> None:
    """Build a crisp 2x pixel-art contact sheet showcasing seamless 256px Akkala walls + all 19 pieces."""
    CW, CH = 980, 816
    sheet = Image.new("RGBA", (CW, CH), (24, 15, 22, 255))
    draw = ImageDraw.Draw(sheet)

    def paste_2x(arr: np.ndarray, x: int, y: int, label: str | None = None, checker: bool = True) -> None:
        h, w, _ = arr.shape
        w2, h2 = w * 2, h * 2
        if checker:
            chk = np.zeros((h2, w2, 4), dtype=np.uint8)
            yy, xx = np.indices((h2, w2))
            c_mask = ((xx // 8) + (yy // 8)) % 2 == 0
            chk[c_mask] = (44, 30, 38, 255)
            chk[~c_mask] = (32, 20, 28, 255)
            bg = Image.fromarray(chk, "RGBA")
            sheet.paste(bg, (x, y))
        im2 = Image.fromarray(arr, "RGBA").resize((w2, h2), Image.Resampling.NEAREST)
        sheet.paste(im2, (x, y), im2)
        draw.rectangle([x - 1, y - 1, x + w2, y + h2], outline=(111, 78, 69, 255), width=1)
        if label:
            draw.text((x, y - 13), label, fill=(240, 156, 56, 255))

    draw.text(
        (16, 10),
        "BoTW Biome #6: AKKALA AUTUMN MAPLE HIGHLANDS (sheer-akkala) - 19-Piece Fable-DNA Kit (2x)",
        fill=(250, 208, 100, 255),
    )

    # Palette swatch bar
    sx = 16
    for ramp_name, ramp in [("V", PLUM_INK), ("R", HIGHLAND_ROCK), ("M", AUTUMN_MAPLE), ("W", STREAM_WATER), ("T", CITADEL_TIMBER)]:
        draw.text((sx, 28), ramp_name, fill=(224, 204, 176, 255))
        sx += 12
        for c in ramp:
            rgb = hx(c)
            draw.rectangle([sx, 28, sx + 12, 40], fill=(*rgb, 255), outline=(20, 11, 20, 255))
            sx += 13
        sx += 10

    # Row 1: Seamless 256px Akkala Highland Wall + individual face-96-a, b, c
    pano_96 = np.concatenate(
        [pieces["face-96-a"], pieces["face-96-b"], pieces["face-96-c"], pieces["face-96-a"]], axis=1
    )
    paste_2x(pano_96, 16, 62, "Seamless 256px Autumn Highland Wall: [face-96-a | face-96-b | face-96-c | face-96-a]", checker=False)
    paste_2x(pieces["face-96-a"], 552, 62, "face-96-a", checker=False)
    paste_2x(pieces["face-96-b"], 692, 62, "face-96-b", checker=False)
    paste_2x(pieces["face-96-c"], 832, 62, "face-96-c", checker=False)

    # Row 2: face-48 seamless strip + drop + falls (4-frame)
    pano_48 = np.concatenate([pieces["face-48-a"], pieces["face-48-b"], pieces["face-48-a"]], axis=1)
    paste_2x(pano_48, 16, 276, "Seamless 1-Tier Autumn Bluff: [face-48-a | face-48-b | face-48-a]", checker=False)
    paste_2x(pieces["drop"], 418, 276, "drop (64x48)")
    paste_2x(pieces["falls"], 568, 276, "falls (192x64 - 4-frame cerulean stream)")

    # Row 3: lobe, lobe-96, corner, side, stairs-1, stairs-2, cave, ladder, vine
    paste_2x(pieces["lobe"], 16, 428, "lobe (64x96)")
    paste_2x(pieces["lobe-96"], 158, 428, "lobe-96 (64x128)")
    paste_2x(pieces["corner"], 300, 428, "corner (64x96)")
    paste_2x(pieces["side"], 442, 428, "side (32x96)")
    paste_2x(pieces["stairs-1"], 522, 428, "stairs-1", checker=False)
    paste_2x(pieces["stairs-2"], 604, 428, "stairs-2 (32x160)", checker=False)

    paste_2x(pieces["cave-upper"], 692, 428, "cave-upper")
    paste_2x(pieces["cave-lower"], 692, 514, "cave-lower")
    cave_stack = np.concatenate([pieces["cave-upper"], pieces["cave-lower"]], axis=0)
    paste_2x(cave_stack, 774, 428, "cave stacked")

    paste_2x(pieces["ladder"], 856, 428, "ladder")
    paste_2x(pieces["vine"], 932, 428, "vine")

    # Bottom row: bridge, extended bridge, rim, face-48-a, face-48-b
    paste_2x(pieces["bridge"], 16, 706, "bridge (80x48)")
    bridge_long = np.concatenate(
        [
            pieces["bridge"][:, :32],
            pieces["bridge"][:, 32:48],
            pieces["bridge"][:, 32:48],
            pieces["bridge"][:, 32:48],
            pieces["bridge"][:, 48:],
        ],
        axis=1,
    )
    paste_2x(bridge_long, 194, 706, "bridge extended (3x center)")
    paste_2x(pieces["rim"], 472, 706, "rim (48x16 N|W|E)")
    paste_2x(pieces["face-48-a"], 692, 706, "face-48-a", checker=False)
    paste_2x(pieces["face-48-b"], 832, 706, "face-48-b", checker=False)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    pieces: dict[str, np.ndarray] = {}

    # 1. face-96-a, face-96-b, face-96-c (64x96 opaque, mutually seamless, maple cap + leaf drifts + heather!)
    pieces["face-96-a"] = render_face_panel(
        64, 96, build_slabs_96_a(),
        leaf_drifts=[(22, 50, 14)],
        heather_tufts=[(20, 28, 7), (48, 54, 7)],
        sprigs=LEAF_LOBES_96_A,
        variant=0, seed=7103,
    )
    pieces["face-96-b"] = render_face_panel(
        64, 96, build_slabs_96_b(),
        leaf_drifts=[(32, 52, 15)],
        heather_tufts=[(45, 29, 7), (18, 36, 7)],
        sprigs=LEAF_LOBES_96_B,
        variant=1, seed=7219,
    )
    pieces["face-96-c"] = render_face_panel(
        64, 96, build_slabs_96_c(),
        leaf_drifts=[(40, 53, 14)],
        heather_tufts=[(21, 28, 7), (19, 55, 7)],
        sprigs=LEAF_LOBES_96_C,
        variant=2, seed=7331,
    )

    # 2. face-48-a, face-48-b (64x48 opaque, mutually seamless!)
    pieces["face-48-a"] = render_face_panel(
        64, 48, build_slabs_48_a(),
        leaf_drifts=[(23, 27, 13)],
        heather_tufts=[(46, 26, 6)],
        sprigs=LEAF_LOBES_48_A,
        variant=0, seed=7411,
    )
    pieces["face-48-b"] = render_face_panel(
        64, 48, build_slabs_48_b(),
        leaf_drifts=[(42, 27, 13)],
        heather_tufts=[(19, 27, 6)],
        sprigs=LEAF_LOBES_48_B,
        variant=1, seed=7523,
    )

    # 3. lobe.png (64x96 RGBA) & lobe-96.png (64x128 RGBA) — transparent top plateau cap!
    pieces["lobe"] = render_lobe_piece(H=96, rock_span=62, seed=7607)
    pieces["lobe-96"] = render_lobe_piece(H=128, rock_span=96, seed=7717)

    # 4. corner.png (64x96 RGBA), side.png (32x96 RGBA), rim.png (48x16 RGBA), drop.png (64x48 RGBA)
    pieces["corner"] = render_corner_piece(seed=7817)
    pieces["side"] = render_side_piece(pieces["face-96-a"], seed=7853)
    pieces["rim"] = render_rim_piece(seed=7883)
    pieces["drop"] = render_drop_piece(seed=7919)

    # 5. stairs-1.png (32x80 opaque) & stairs-2.png (32x160 opaque)
    pieces["stairs-1"] = render_akkala_stairs(80, pieces["face-96-a"], seed=7951)
    pieces["stairs-2"] = render_akkala_stairs(160, pieces["face-96-b"], seed=7993)

    # 6. falls.png (192x64 RGBA — 4-frame crisp cerulean autumn mountain stream waterfall)
    pieces["falls"] = render_falls_piece(seed=8017)

    # 7. cave-upper.png (32x32 RGBA) & cave-lower.png (32x48 RGBA)
    cave_up, cave_lo = render_cave_pieces(seed=8069)
    pieces["cave-upper"] = cave_up
    pieces["cave-lower"] = cave_lo

    # 8. ladder.png (32x64 RGBA), vine.png (16x64 RGBA), bridge.png (80x48 RGBA)
    pieces["ladder"] = render_ladder_piece()
    pieces["vine"] = render_vine_piece()
    pieces["bridge"] = render_bridge_piece()

    # Save all 19 PNGs & verify strict Fable-DNA metrics
    print(f"=== Akkala Sheer Cliff 19-Piece Kit Gate ({OUT_DIR.relative_to(ROOT)}) ===")
    all_ok = True
    for name, (ew, eh, must_opaque) in SIZES.items():
        arr = pieces[name]
        out_p = OUT_DIR / f"{name}.png"
        save_rgba_png(arr, out_p)
        m = measure_piece(np.asarray(Image.open(out_p).convert("RGBA"), dtype=np.uint8))

        errs: list[str] = []
        if (m["w"], m["h"]) != (ew, eh):
            errs.append(f"size {m['w']}x{m['h']} != {ew}x{eh}")
        if must_opaque and m["op_pct"] != 100.0:
            errs.append(f"opaque={m['op_pct']}% != 100%")
        if m["pv"] > 0:
            errs.append(f"pv={m['pv']}")
        if m["av"] > 0:
            errs.append(f"av={m['av']}")
        if m["black"] > 0:
            errs.append(f"black={m['black']}")
        if name.startswith("face-"):
            if not (18.0 <= m["dark_pct"] <= 40.0):
                errs.append(f"dark_pct={m['dark_pct']}% out of [18,40]")
            if not (8.0 <= m["adj_dl"] <= 22.0):
                errs.append(f"adj_dl={m['adj_dl']} out of [8,22]")
            if m["wrap_dl"] >= 30.0:
                errs.append(f"wrap_dl={m['wrap_dl']} >= 30")

        # Verify transparent top plateau cap on lobe / lobe-96
        if name in ("lobe", "lobe-96"):
            top_row_opaque = int(np.sum(arr[0:3, :, 3] > 0))
            if top_row_opaque > 0:
                errs.append(f"top_cap_not_transparent({top_row_opaque}px)")

        tag = "PASS" if not errs else "FAIL"
        if errs:
            all_ok = False
        print(
            f"  [{tag}] {name:11s} {m['w']:3d}x{m['h']:3d} | op={m['op_pct']:5.1f}% cols={m['cols']:2d} "
            f"dk={m['dark_pct']:4.1f}% flat={m['rb_flat']:4.1f}% dL={m['adj_dl']:4.1f} wrap={m['wrap_dl']:4.1f} "
            f"{' '.join(errs)}"
        )

    # Cross-panel horizontal wrap check across a|b, b|c, c|a and 48-a|48-b
    ab = cross_seam_dl(pieces["face-96-a"], pieces["face-96-b"])
    bc = cross_seam_dl(pieces["face-96-b"], pieces["face-96-c"])
    ca = cross_seam_dl(pieces["face-96-c"], pieces["face-96-a"])
    ab48 = cross_seam_dl(pieces["face-48-a"], pieces["face-48-b"])
    ba48 = cross_seam_dl(pieces["face-48-b"], pieces["face-48-a"])
    print(f"  [SEAM] 96(a|b={ab}, b|c={bc}, c|a={ca})  48(a|b={ab48}, b|a={ba48})")
    if max(ab, bc, ca, ab48, ba48) >= 30.0:
        print("  [FAIL] Cross-panel wrap_dl >= 30!")
        all_ok = False

    # Save ramps.json (11-step dark-to-light Akkala highland rock ramp V + R)
    rock_ramp = PLUM_INK + HIGHLAND_ROCK
    ramps_doc = {
        "style": "sheer-akkala",
        "rock": rock_ramp,
        "ramps": {
            "rock": rock_ramp,
            "dark": PLUM_INK,
            "stone": HIGHLAND_ROCK,
            "maple": AUTUMN_MAPLE,
            "stream": STREAM_WATER,
            "timber": CITADEL_TIMBER,
        },
    }
    ramps_path = BIOME_DIR / "ramps.json"
    ramps_path.write_text(json.dumps(ramps_doc, indent=2) + "\n", encoding="utf-8")
    print(f"  [SAVE] {ramps_path.relative_to(ROOT)} (rock={len(rock_ramp)} steps)")

    # Save 2x contact sheet
    sheet_path = OUT_DIR / "akkala_kit_2x.png"
    build_contact_sheet_2x(pieces, sheet_path)
    print(f"  [SAVE] {sheet_path.relative_to(ROOT)}")

    if not all_ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
