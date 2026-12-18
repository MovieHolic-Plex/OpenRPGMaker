#!/usr/bin/env python3
"""100% Original Fable-DNA 64x96 Monumental Sheer Cliff 19-Piece Kit — BoTW Biome #1: Gerudo Red Sandstone Canyon (`sheer-gerudo`).

Authors all 19 sheer terrain PNGs from scratch in `tiledata/fable-dna-gerudo/sheer/`,
plus `tiledata/fable-dna-gerudo/ramps.json` and a 2x contact sheet `gerudo_kit_2x.png`.

Strictly locked to the 27-color Gerudo Fable-DNA palette:
  - pv = 0 (zero off-palette pixels)
  - av = 0 (strictly binary alpha 0 | 255)
  - #000000 = 0px
  - Fable-DNA contrast & smoothness (dark_pct 18..40%, adj_dl 8..22, wrap_dl < 30)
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
BIOME_DIR = ROOT / "tiledata" / "fable-dna-gerudo"
OUT_DIR = BIOME_DIR / "sheer"

# ---------------------------------------------------------------------------
# STRICT LOCKED GERUDO FABLE-DNA PALETTE (27 colors, #000000 forbidden)
# ---------------------------------------------------------------------------
VIOLET = [
    "#120a14",  # V0 deepest violet-maroon tectonic void (luma ~12.4)
    "#22121e",  # V1 deep crevice / overhang cast shadow (luma ~24.1)
    "#361b26",  # V2 canyon core shadow (luma ~36.3)
    "#4f272c",  # V3 warm maroon-umber penumbra (luma ~51.5)
]
STRATA = [
    "#66322b",  # R0 dark undercut red sandstone
    "#844232",  # R1 shaded canyon red-oxide facet
    "#a35538",  # R2 rich terracotta sandstone body
    "#be6d43",  # R3 mid red-ochre canyon stratum
    "#d48952",  # R4 sunlit warm sandstone plane
    "#e4aa6c",  # R5 upper sun-baked ochre ledge bevel
    "#f0c98d",  # R6 bright sun-bleached sandstone crown highlight
]
SAND = [
    "#8f6743",  # S0 shaded caprock underside / joint
    "#ae8252",  # S1 warm caprock side bevel
    "#c89c66",  # S2 mid desert caprock sandstone
    "#dcb67c",  # S3 sunlit plateau desert sand
    "#ebd098",  # S4 bright wind-rippled sand crest
    "#f6e4b8",  # S5 sun-bleached caprock rim highlight
]
ACCENT = [
    "#284a48",  # A0 deep oasis teal / agave base shade
    "#3a6d68",  # A1 shaded desert agave / dark turquoise inlay
    "#56978e",  # A2 mid oasis turquoise / succulent leaf
    "#7ec0b2",  # A3 luminous oasis cascade / bright agave tip
    "#b6e4d8",  # A4 seafoam oasis crest / sunlit turquoise relic gleam
]
STAIR = [
    "#4a2d24",  # T0 dark carved sandstone / rope-timber shadow
    "#6d4635",  # T1 shaded stair riser / weathered plank
    "#946448",  # T2 mid carved sandstone tread / rope
    "#ba8862",  # T3 sunlit tread / desert timber slat
    "#dab186",  # T4 bright nosing edge / sun-bleached plank highlight
]

ALL_HEX = VIOLET + STRATA + SAND + ACCENT + STAIR


def hx(c: str) -> tuple[int, int, int]:
    c = c.lstrip("#")
    return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16))


V_RGB = [hx(c) for c in VIOLET]
R_RGB = [hx(c) for c in STRATA]
S_RGB = [hx(c) for c in SAND]
A_RGB = [hx(c) for c in ACCENT]
T_RGB = [hx(c) for c in STAIR]
ROCK11_RGB = V_RGB + R_RGB  # 11-step dark-to-light canyon rock ramp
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
# MONUMENTAL GERUDO SANDSTONE MESA STRATA SLAB MODEL
# ---------------------------------------------------------------------------
@dataclass
class MesaSlab:
    cx: float             # center x in [0, 64)
    cy: float             # center y
    rx: float             # half-width (total width 2*rx ~ 18..34px: massive horizontal shelves!)
    ry: float             # half-height (total height 2*ry ~ 14..24px)
    z: float              # protrusion depth / overhang priority
    dip: float            # gentle sedimentary bedding tilt (-0.22..0.22)
    cleave_x: float       # vertical chiseled arris offset (-0.30..0.24)
    ledge_y: float        # broad flat horizontal top shelf plane (-0.54..-0.26)
    tone_bias: float = 0.0   # brightness shift (+0.30 for sun-bleached ochre cap)
    alcove: float = 0.0      # >0 creates wind-eroded concave alcove pocket
    seam_shared: bool = False


def mesa_strata_field(
    x: int,
    y: int,
    slabs: list[MesaSlab],
    seed: int,
    period_x: int = 64,
    periodic: bool = True,
) -> tuple[int, float, float, float, int, float, float]:
    """Evaluate interlocking wind-carved horizontal Gerudo sandstone strata slabs."""
    if periodic:
        d_seam = min(x, period_x - x)
        var_mix = smoothstep(2.5, 9.5, float(d_seam))

        # Wind-carved horizontal sedimentary warp (elongated horizontally, chunky angular steps)
        swx = (value_noise_periodic_x(x, y, period_x, 11.0, 6.5, 1901) - 0.5) * 4.2 + (
            value_noise_periodic_x(x, y, period_x, 4.8, 3.2, 1907) - 0.5
        ) * 1.35
        swy = (value_noise_periodic_x(x, y, period_x, 13.5, 6.2, 1919) - 0.5) * 2.5 + (
            value_noise_periodic_x(x, y, period_x, 5.5, 3.0, 1929) - 0.5
        ) * 1.05

        vwx = (value_noise_periodic_x(x, y, period_x, 11.0, 6.5, seed + 13) - 0.5) * 4.4 + (
            value_noise_periodic_x(x, y, period_x, 4.8, 3.2, seed + 37) - 0.5
        ) * 1.40
        vwy = (value_noise_periodic_x(x, y, period_x, 13.5, 6.2, seed + 29) - 0.5) * 2.7 + (
            value_noise_periodic_x(x, y, period_x, 5.5, 3.0, seed + 53) - 0.5
        ) * 1.10

        wx = (1.0 - var_mix) * swx + var_mix * vwx
        wy = (1.0 - var_mix) * swy + var_mix * vwy
    else:
        d_seam = 999
        var_mix = 1.0
        wx = (value_noise_2d(x, y, 10.5, 6.5, seed + 13) - 0.5) * 4.0 + (
            value_noise_2d(x, y, 4.6, 3.2, seed + 37) - 0.5
        ) * 1.30
        wy = (value_noise_2d(x, y, 13.0, 6.0, seed + 29) - 0.5) * 2.5 + (
            value_noise_2d(x, y, 5.2, 3.0, seed + 53) - 0.5
        ) * 1.00

    best_i = 0
    best_s = -1e9
    sec_s = -1e9
    sec_i = 0

    for i, b in enumerate(slabs):
        dx = wrap_dx(x + wx, b.cx, period_x) if periodic else ((x + wx) - b.cx)
        dy = (y + wy) - b.cy

        # Trapezoidal horizontal mesa shelf block: flat wind-planed upper table, stepped undercut base
        taper = 1.0 + max(-0.20, min(0.22, -dy / max(7.0, b.ry) * 0.14))
        tx = (dx + dy * b.dip * 0.85) / taper
        ty = dy - dx * (b.dip * 0.28)
        nx = tx / b.rx
        ny = ty / (b.ry * (0.86 if ty < 0 else 1.08))

        # Flat-topped 6-plane sandstone mesa norm (sharp horizontal shelves + chiseled escarpments)
        p_top = -ny * 1.12 + abs(nx) * 0.10
        p_bot = ny * 1.04 + abs(nx) * 0.22
        p_sides = abs(nx) * 0.96 + max(0.0, ny) * 0.14
        p_bevel1 = abs(nx * 0.68 + ny * 0.78)
        p_bevel2 = abs(nx * 0.65 - ny * 0.80)
        poly_d = max(p_top, p_bot, p_sides, p_bevel1, p_bevel2)
        l2_d = math.sqrt(nx * nx + ny * ny)
        dist = 0.86 * poly_d + 0.14 * l2_d

        score = (1.0 - dist) * 14.5 + b.z * 1.60
        if periodic and not b.seam_shared and d_seam < 7:
            score -= (1.0 - var_mix) * 7.2

        if score > best_s:
            sec_s = best_s
            sec_i = best_i
            best_s = score
            best_i = i
        elif score > sec_s:
            sec_s = score
            sec_i = i

    margin = best_s - sec_s

    # Horizontally elongated wind-scoured sandstone brushwork (3.5-7px wide strokes, zero 1px glitter!)
    if periodic:
        s_gr1 = value_noise_periodic_x(x, y * 1.30 + x * 0.12, period_x, 4.2, 2.1, 1941)
        s_gr2 = value_noise_periodic_x(x - y * 0.15, y, period_x, 8.0, 3.4, 1953)
        s_pit = value_noise_periodic_x(x, y, period_x, 2.6, 1.9, 1967)

        v_gr1 = value_noise_periodic_x(x, y * 1.30 + x * 0.12, period_x, 4.2, 2.1, seed + 101)
        v_gr2 = value_noise_periodic_x(x - y * 0.15, y, period_x, 8.0, 3.4, seed + 131)
        v_pit = value_noise_periodic_x(x, y, period_x, 2.6, 1.9, seed + 157)

        gr1 = (1.0 - var_mix) * s_gr1 + var_mix * v_gr1
        gr2 = (1.0 - var_mix) * s_gr2 + var_mix * v_gr2
        pit = (1.0 - var_mix) * s_pit + var_mix * v_pit
    else:
        gr1 = value_noise_2d(x, y * 1.30 + x * 0.12, 4.2, 2.1, seed + 101)
        gr2 = value_noise_2d(x - y * 0.15, y, 8.0, 3.4, seed + 131)
        pit = value_noise_2d(x, y, 2.6, 1.9, seed + 157)

    grain = (gr1 - 0.5) * 1.16 + (gr2 - 0.5) * 0.86
    micro = (pit - 0.5) * 0.62
    return best_i, best_s, sec_s, margin, sec_i, grain, micro


def build_shared_seam_slabs_96() -> list[MesaSlab]:
    """4 monumental seam-straddling Gerudo sandstone mesa shelves shared across face-96-a/b/c!"""
    return [
        # Upper seam overhanging sandstone lintel (x=52..0..13, 25px wide)
        MesaSlab(cx=1.0,  cy=18.0, rx=12.6, ry=8.6,  z=1.24, dip=-0.08, cleave_x=-0.12, ledge_y=-0.44, seam_shared=True),
        # Upper-mid jutting red-rock mesa shelf (cx=62.0, 26px wide)
        MesaSlab(cx=62.0, cy=36.5, rx=13.0, ry=10.4, z=1.38, dip=0.10,  cleave_x=-0.16, ledge_y=-0.46, seam_shared=True),
        # Lower-mid broad wind-carved horizontal shelf (cx=1.5, 25px wide)
        MesaSlab(cx=1.5,  cy=58.0, rx=12.8, ry=10.2, z=1.28, dip=-0.07, cleave_x=-0.10, ledge_y=-0.44, seam_shared=True),
        # Grounded base canyon buttress plunging into y=82..95 violet-maroon shadow
        MesaSlab(cx=62.5, cy=81.5, rx=12.4, ry=15.0, z=1.14, dip=0.09,  cleave_x=-0.14, ledge_y=-0.46, seam_shared=True),
    ]


def build_slabs_96_a() -> list[MesaSlab]:
    """face-96-a: Broad left mesa overhang + towering 2-tier vertical sandstone monolith on right-center."""
    return build_shared_seam_slabs_96() + [
        MesaSlab(cx=24.5, cy=17.0, rx=15.0, ry=8.5,  z=1.32, dip=0.05,  cleave_x=-0.14, ledge_y=-0.45, tone_bias=0.14),
        MesaSlab(cx=47.5, cy=18.0, rx=11.0, ry=8.8,  z=1.08, dip=-0.09, cleave_x=-0.12, ledge_y=-0.40),
        # Recessed wind-eroded alcove left + TALL towering vertical sandstone buttress spanning y=25..58 (breaks tier lines!)
        MesaSlab(cx=19.5, cy=36.0, rx=12.4, ry=10.2, z=1.02, dip=-0.08, cleave_x=-0.08, ledge_y=-0.40, alcove=0.42),
        MesaSlab(cx=41.5, cy=42.5, rx=13.8, ry=16.4, z=1.54, dip=0.06,  cleave_x=-0.16, ledge_y=-0.48, tone_bias=0.22),
        # Broad 30px-wide lower-mid sunlit mesa shelf on left-center (y=49..69)
        MesaSlab(cx=23.0, cy=58.5, rx=15.2, ry=10.2, z=1.40, dip=0.05,  cleave_x=-0.16, ledge_y=-0.46, tone_bias=0.12),
        MesaSlab(cx=50.5, cy=64.0, rx=10.2, ry=9.2,  z=1.12, dip=-0.10, cleave_x=-0.10, ledge_y=-0.42),
        # Grounded canyon foot pillars
        MesaSlab(cx=19.5, cy=81.5, rx=12.8, ry=14.6, z=1.18, dip=-0.07, cleave_x=-0.12, ledge_y=-0.45),
        MesaSlab(cx=42.0, cy=81.0, rx=13.8, ry=15.2, z=1.30, dip=0.08,  cleave_x=-0.16, ledge_y=-0.46),
    ]


def build_slabs_96_b() -> list[MesaSlab]:
    """face-96-b: Sweeping diagonal wind-carved sandstone cuesta + massive 34px-wide lower mesa table."""
    return build_shared_seam_slabs_96() + [
        # High left-center hero caprock monolith plunging deep to y=34 (breaks upper horizontal row!)
        MesaSlab(cx=23.0, cy=23.5, rx=14.6, ry=13.6, z=1.48, dip=-0.10, cleave_x=-0.15, ledge_y=-0.48, tone_bias=0.24),
        MesaSlab(cx=46.5, cy=18.5, rx=12.4, ry=9.2,  z=1.14, dip=0.08,  cleave_x=-0.10, ledge_y=-0.42),
        # Diagonal wind-eroded cuesta shelf stepping upward left-to-right!
        MesaSlab(cx=43.5, cy=38.0, rx=14.8, ry=11.4, z=1.44, dip=-0.15, cleave_x=-0.16, ledge_y=-0.46, tone_bias=0.18),
        MesaSlab(cx=19.0, cy=46.5, rx=11.6, ry=9.8,  z=1.04, dip=-0.12, cleave_x=-0.08, ledge_y=-0.38, alcove=0.48),
        # Monumental 34px-wide lower sandstone mesa table spanning center (cx=33.5, cy=63.0)
        MesaSlab(cx=33.5, cy=62.5, rx=17.0, ry=10.4, z=1.42, dip=0.04,  cleave_x=-0.18, ledge_y=-0.46, tone_bias=0.16),
        # Grounded base buttresses
        MesaSlab(cx=25.0, cy=82.0, rx=14.2, ry=14.2, z=1.22, dip=0.08,  cleave_x=-0.15, ledge_y=-0.46),
        MesaSlab(cx=47.5, cy=80.5, rx=11.2, ry=15.4, z=1.10, dip=-0.09, cleave_x=-0.10, ledge_y=-0.44),
    ]


def build_slabs_96_c() -> list[MesaSlab]:
    """face-96-c: Asymmetric canyon fault chimney splitting a high west mesa table from a deep east alcove."""
    return build_shared_seam_slabs_96() + [
        MesaSlab(cx=18.5, cy=17.0, rx=11.6, ry=8.2,  z=1.12, dip=0.08,  cleave_x=-0.12, ledge_y=-0.42),
        # Massive overhanging right-center upper mesa shelf (y=12..36, 31px wide!)
        MesaSlab(cx=42.0, cy=22.5, rx=15.5, ry=12.4, z=1.50, dip=-0.07, cleave_x=-0.16, ledge_y=-0.47, tone_bias=0.26),
        # Mid-left jutting red-ochre sandstone promontory (y=26..54) + recessed mid-right canyon alcove
        MesaSlab(cx=21.5, cy=39.5, rx=14.4, ry=13.2, z=1.46, dip=0.05,  cleave_x=-0.15, ledge_y=-0.46, tone_bias=0.16),
        MesaSlab(cx=47.0, cy=46.0, rx=11.8, ry=10.6, z=0.98, dip=-0.11, cleave_x=-0.08, ledge_y=-0.38, alcove=0.52),
        # Stepped lower horizontal sandstone ledges
        MesaSlab(cx=39.0, cy=64.0, rx=15.6, ry=10.2, z=1.38, dip=-0.06, cleave_x=-0.16, ledge_y=-0.46, tone_bias=0.14),
        MesaSlab(cx=17.5, cy=66.5, rx=11.0, ry=10.8, z=1.18, dip=0.08,  cleave_x=-0.12, ledge_y=-0.43),
        # Grounded base pillars
        MesaSlab(cx=20.0, cy=82.0, rx=12.4, ry=14.0, z=1.22, dip=-0.07, cleave_x=-0.14, ledge_y=-0.45),
        MesaSlab(cx=43.0, cy=81.5, rx=13.6, ry=14.6, z=1.28, dip=0.07,  cleave_x=-0.16, ledge_y=-0.46),
    ]


def build_shared_seam_slabs_48() -> list[MesaSlab]:
    """Seam-straddling Gerudo mesa slabs for 1-tier 64x48 cliff bluffs (face-48-a/b)."""
    return [
        MesaSlab(cx=1.0,  cy=17.0, rx=12.6, ry=8.6,  z=1.26, dip=-0.08, cleave_x=-0.12, ledge_y=-0.44, seam_shared=True),
        MesaSlab(cx=62.5, cy=36.0, rx=12.8, ry=12.6, z=1.18, dip=0.09,  cleave_x=-0.15, ledge_y=-0.45, seam_shared=True),
    ]


def build_slabs_48_a() -> list[MesaSlab]:
    return build_shared_seam_slabs_48() + [
        MesaSlab(cx=23.0, cy=18.5, rx=14.4, ry=9.2,  z=1.42, dip=0.06,  cleave_x=-0.16, ledge_y=-0.46, tone_bias=0.20),
        MesaSlab(cx=47.0, cy=17.5, rx=11.8, ry=8.6,  z=1.12, dip=-0.10, cleave_x=-0.12, ledge_y=-0.42),
        MesaSlab(cx=18.5, cy=36.5, rx=12.2, ry=12.4, z=1.20, dip=-0.07, cleave_x=-0.12, ledge_y=-0.45),
        MesaSlab(cx=40.5, cy=35.5, rx=14.0, ry=13.0, z=1.34, dip=0.08,  cleave_x=-0.16, ledge_y=-0.46, tone_bias=0.10),
    ]


def build_slabs_48_b() -> list[MesaSlab]:
    return build_shared_seam_slabs_48() + [
        MesaSlab(cx=20.0, cy=17.5, rx=11.8, ry=8.8,  z=1.10, dip=-0.11, cleave_x=-0.10, ledge_y=-0.40, alcove=0.40),
        MesaSlab(cx=43.0, cy=19.0, rx=14.8, ry=9.6,  z=1.46, dip=-0.06, cleave_x=-0.16, ledge_y=-0.46, tone_bias=0.24),
        MesaSlab(cx=26.5, cy=36.0, rx=14.6, ry=12.8, z=1.36, dip=0.07,  cleave_x=-0.16, ledge_y=-0.46, tone_bias=0.14),
        MesaSlab(cx=48.5, cy=37.0, rx=10.4, ry=12.2, z=1.08, dip=-0.09, cleave_x=-0.10, ledge_y=-0.42),
    ]


# ---------------------------------------------------------------------------
# SUN-BAKED DESERT SAND & STEPPED CAPROCK OVERHANG LIP (y=0..11)
# ---------------------------------------------------------------------------
# Broad 14-24px wide interlocking sandstone caprock slabs (NO 1-2px vertical teeth!)
CAP_SLABS_A = [
    (-7, 11, 8.2, 1),   # seam-spanning caprock ledge (matches 57..75 mod 64)
    (9,  27, 7.2, 0),   # wide sunlit desert mesa shelf
    (25, 42, 8.8, 2),   # jutting central overhanging caprock cornice
    (40, 59, 7.5, 0),   # broad right mesa sand/rock shelf
    (57, 75, 8.2, 1),   # seam partner
]

CAP_SLABS_B = [
    (-7, 11, 8.2, 1),   # identical seam!
    (9,  23, 8.6, 2),   # bold left-center overhanging caprock slab
    (21, 41, 7.1, 0),   # wide wind-scoured sand notch
    (39, 59, 8.4, 1),   # overhanging right caprock cornice
    (57, 75, 8.2, 1),   # identical seam!
]

CAP_SLABS_C = [
    (-7, 11, 8.2, 1),   # identical seam!
    (9,  29, 7.4, 0),   # broad swept desert rim
    (27, 46, 8.7, 2),   # thick stepped sandstone cornice block
    (44, 59, 7.2, 0),   # tucked right cap shelf
    (57, 75, 8.2, 1),   # identical seam!
]


def eval_caprock_lip(x: int, variant: int, seed: int, max_lip: float = 8.8) -> tuple[int, float, int]:
    """Evaluate broad stepped horizontal sandstone caprock cornice along x."""
    slabs = CAP_SLABS_A if variant == 0 else (CAP_SLABS_B if variant == 1 else CAP_SLABS_C)
    xm = x % 64
    best_d = -1e9
    best_u = 0.5
    best_idx = 0

    for idx, (x0, x1, depth, prio) in enumerate(slabs):
        d_scaled = min(max_lip, depth)
        for xt in (xm, xm + 64, xm - 64):
            if x0 <= xt <= x1:
                u = (xt - x0) / max(1.0, float(x1 - x0))
                # Flat-bottomed stepped sandstone slab profile (broad horizontal middle, crisp beveled ends!)
                bevel = min(1.0, min(u, 1.0 - u) * 5.2)
                d = 5.6 + (d_scaled - 5.6) * bevel + prio * 0.08
                if d > best_d:
                    best_d = d
                    best_u = u
                    best_idx = idx

    d_seam = min(xm, 64 - xm)
    j_seed = 1613 if d_seam < 10 else seed
    # Subtle 2-4px wide wind-chipped step along caprock bottom edge (never 1px comb teeth)
    step_chip = (hash2((xm // 3) % 22, best_idx, j_seed) - 0.5) * 0.9
    lip_y = int(round(max(5.0, min(max_lip, best_d + step_chip))))
    return lip_y, best_u, best_idx


def paint_desert_caprock_lip(
    img: np.ndarray, variant: int, seed: int, max_lip: float = 8.8
) -> None:
    """Paint sunlit desert sand plateau transition + stepped caprock overhang + 2-3px violet-maroon shadow."""
    H, W, _ = img.shape
    lips = [eval_caprock_lip(x, variant=variant, seed=seed, max_lip=max_lip) for x in range(W)]

    for x in range(W):
        lip_y, u, c_idx = lips[x]
        lip_rt = lips[(x + 1) % W][0]
        idx_rt = lips[(x + 1) % W][2]
        idx_lt = lips[(x - 1) % W][2]

        d_seam = min(x, 64 - x)
        s_seed = 1777 if d_seam < 10 else (seed + 307)
        sand_wave = value_noise_periodic_x(
            x, 1.2, 64, 12.0, 4.0, 1811 if d_seam < 10 else (seed + 419)
        )
        rock_grain = value_noise_periodic_x(
            x, 4.5, 64, 4.5, 2.5, 1823 if d_seam < 10 else (seed + 433)
        )

        for y in range(0, lip_y + 1):
            cl_n = hash2((x // 2) % 32, y, s_seed)
            if y <= 2:
                # Sun-baked wind-rippled desert sand top rim (S3..S5, zero vertical stripes!)
                lit = sand_wave * 0.65 + (1.0 - abs(u - 0.36)) * 0.28 + (cl_n - 0.5) * 0.25
                if y == 0:
                    col = S_RGB[5] if lit > 0.60 else (S_RGB[4] if lit > 0.34 else S_RGB[3])
                elif y == 1:
                    col = S_RGB[5] if (lit > 0.54 and u < 0.68) else (S_RGB[4] if lit > 0.30 else S_RGB[3])
                else:
                    # Crisp bright caprock brow arris catching zenith desert sun
                    col = S_RGB[5] if (u < 0.58 and lit > 0.36) else (S_RGB[4] if u < 0.80 else S_RGB[2])
            elif y == lip_y:
                # Undercut bottom edge of overhanging sandstone caprock slab
                if u > 0.74 or lip_rt < lip_y:
                    col = R_RGB[0] if cl_n > 0.4 else V_RGB[3]
                else:
                    col = S_RGB[0] if cl_n > 0.35 else R_RGB[1]
            elif y == lip_y - 1:
                if (idx_rt != c_idx and u > 0.78) or u > 0.84:
                    col = S_RGB[0]
                elif u < 0.54 and rock_grain > 0.42:
                    col = S_RGB[3] if cl_n > 0.45 else S_RGB[2]
                else:
                    col = S_RGB[1] if cl_n > 0.38 else S_RGB[0]
            else:
                # Chiseled vertical front face of the sandstone caprock cornice (y = 3 .. lip_y-2)
                joint_seam = (idx_rt != c_idx and u > 0.82) or (idx_lt != c_idx and u < 0.08 and y >= 4)
                if joint_seam:
                    col = S_RGB[0] if y <= 4 else R_RGB[0]
                elif y == 3 and u < 0.66:
                    col = S_RGB[4] if rock_grain > 0.44 else S_RGB[3]
                elif u < 0.55:
                    col = S_RGB[3] if (rock_grain > 0.46 and y <= 5) else S_RGB[2]
                elif u < 0.80:
                    col = S_RGB[2] if rock_grain > 0.48 else S_RGB[1]
                else:
                    col = S_RGB[1] if y <= 4 else S_RGB[0]

            img[y, x] = col

        # Bold 2-3px deep violet-maroon overhang shadow cast onto upper red sandstone cliff!
        if lip_y + 1 < H:
            img[lip_y + 1, x] = V_RGB[0] if (u > 0.38 or lip_y >= 8) else V_RGB[1]
        if lip_y + 2 < H:
            img[lip_y + 2, x] = V_RGB[1] if u > 0.32 else V_RGB[2]
        if lip_y + 3 < H and (lip_y >= 8 or u > 0.48):
            img[lip_y + 3, x] = V_RGB[2] if u > 0.60 else V_RGB[3]


# ---------------------------------------------------------------------------
# HARDY DESERT AGAVE / SCRUB SPRIGS TUCKED INTO SANDSTONE CREVICES
# ---------------------------------------------------------------------------
def paint_desert_agave_sprig(
    img: np.ndarray, b_idx: np.ndarray, cx: int, target_y: int, width: int, seed: int
) -> None:
    """Paint a compact spiky desert agave / sage scrub rosette tucked cleanly into a rock shelf."""
    H, W, _ = img.shape
    half = width // 2

    raw_ys: list[int] = []
    for dx in range(-half, width - half):
        px = (cx + dx) % W
        found_y = target_y
        for py in range(max(12, target_y - 3), min(H - 10, target_y + 4)):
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

        # Spiky 3-blade agave rosette profile (center blade + two angled side blades, zero orphan pixels!)
        center_dist = abs(u - 0.5) * 2.0
        if i == 0 or i == width - 1:
            top_h = 1
        elif center_dist < 0.24:
            top_h = 3
        elif 0.36 <= center_dist <= 0.68:
            top_h = 2
        else:
            top_h = 1

        for dy in range(-top_h, 1):
            py = sy + dy
            if not (11 <= py < H - 9):
                continue
            if dy == -top_h:
                col = A_RGB[3] if u < 0.56 else A_RGB[2]
            elif dy == -1 and top_h >= 2:
                col = A_RGB[2] if u < 0.52 else A_RGB[1]
            else:
                col = A_RGB[1] if u < 0.38 else A_RGB[0]
            img[py, px] = col

        if 12 <= sy + 1 < H - 8:
            img[sy + 1, px] = V_RGB[1] if 0.2 <= u <= 0.8 else V_RGB[2]


# ---------------------------------------------------------------------------
# CORE SANDSTONE ROCK SHADING ENGINE (USED BY FACES, LOBES, CORNER, SIDE)
# ---------------------------------------------------------------------------
def shade_mesa_rock_pixel(
    x: int,
    y: int,
    W: int,
    H: int,
    slabs: list[MesaSlab],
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
    """Compute locked 11-step (V0..V3 + R0..R6) Gerudo red-rock sandstone color at (x, y)."""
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
        toe_s = foot_start + 1.5 * math.sin(2.0 * math.pi * x / W * 2.0 + 0.6)
        toe_v = foot_start - 0.2 + 1.8 * math.cos(2.0 * math.pi * x / W * 3.0 + seed * 0.1)
        toe_y = (1.0 - var_mix) * toe_s + var_mix * toe_v
    else:
        toe_y = foot_start + 1.4 * math.sin(x * 0.22 + seed * 0.1)
    base_depth = max(0.0, (y - toe_y) / max(1.0, foot_span))

    # Bold 2-3px deep violet-maroon tectonic fissures & horizontal shelf undercuts
    fissure_thresh = 0.96
    if dy > 0.26:
        fissure_thresh = 1.38
    elif dx > 0.38:
        fissure_thresh = 1.18

    if margin < fissure_thresh:
        if margin < 0.42 or base_depth > 0.54:
            return V_RGB[0] if (margin < 0.20 or base_depth > 0.76) else V_RGB[1]
        elif margin < 0.78:
            return V_RGB[1] if (dy > -0.04 or base_depth > 0.28) else V_RGB[2]
        else:
            return V_RGB[2] if (dy > 0.14 or dx > 0.24 or base_depth > 0.18) else V_RGB[3]

    # Overhang cast shadow from upper sandstone shelf onto lower rock brow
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
        return V_RGB[0] if base_depth > 0.42 else V_RGB[1]
    if overhang_shadow == 2:
        return V_RGB[1] if (dx > 0.20 or base_depth > 0.32) else V_RGB[2]
    if overhang_shadow == 1 and base_depth < 0.45:
        return V_RGB[3] if dx > 0.24 else R_RGB[0]

    # Monumental horizontal Gerudo sedimentary strata planes + chiseled vertical cleavage ridge
    cleave_curve = b.cleave_x + 0.12 * math.sin(dy * 2.5 + b.cx * 0.18) - dy * b.dip * 0.4
    ledge_curve = b.ledge_y + 0.07 * math.cos(dx * 2.4 + b.cy * 0.14) + dx * 0.11

    # Wind-carved sub-horizontal sandstone bedding layers (painterly Gerudo sedimentary striations!)
    bed_phase = (y * 0.42) + dx * (0.55 + b.dip * 1.4) + b.cx * 0.17
    strata_wave = (
        math.sin(bed_phase) * 0.72
        + math.sin(bed_phase * 2.15 + dx * 0.9) * 0.34
    )

    if dy < ledge_curve:
        # Sun-baked horizontal sandstone mesa shelf top (#f0c98d / #e4aa6c / #d48952)
        shelf_t = (ledge_curve - dy) / max(0.18, abs(ledge_curve + 0.95))
        shade = 5.25 + shelf_t * 1.25 - max(0.0, dx - 0.22) * 1.30 + strata_wave * 0.48
    elif dx < cleave_curve:
        # Sunlit west/front sandstone escarpment (#e4aa6c -> #d48952 -> #be6d43 -> #a35538)
        shade = 4.35 - (dy - ledge_curve) * 1.38 - (cleave_curve - dx) * 0.30 + strata_wave * 0.92
    else:
        # Shaded east/undercut sandstone flank (#a35538 -> #844232 -> #66322b -> #4f272c)
        flank_t = (dx - cleave_curve) / max(0.35, 1.0 - cleave_curve)
        shade = 3.30 - flank_t * 2.15 - max(0.0, dy) * 1.48 + strata_wave * 0.85

    # Wind-eroded concave alcove pocket inside recessed sandstone blocks
    if b.alcove > 0.1:
        alc_d = math.sqrt((dx * 1.15) ** 2 + ((dy - 0.05) * 1.35) ** 2)
        if alc_d < 0.68:
            shade -= b.alcove * (1.0 - alc_d / 0.68) * 2.6

    # Crisp sunlit arris along vertical cleavage ridge
    if abs(dx - cleave_curve) < 0.10 and ledge_curve <= dy < 0.42 and base_depth < 0.15:
        shade += 0.70

    # Internal wind-carved horizontal step shelf inside big mesa blocks
    step_line = dy - 0.05 + 0.08 * math.sin(dx * 3.1 + b.cx) + dx * (b.dip * 0.42)
    if -0.07 < step_line < 0.02 and -0.60 < dx < 0.52 and b.ry >= 9.6 and base_depth < 0.15:
        shade -= 1.30  # tucked horizontal wind-cut groove shadow
    elif 0.02 <= step_line < 0.13 and -0.58 < dx < 0.48 and b.ry >= 9.6 and base_depth < 0.15:
        shade += 0.95  # sunlit lower sub-ledge brow

    shade += b.tone_bias * 1.25 + global_bias + grain * 1.10 + micro * 0.48

    # Rim bevels & deep undercuts at slab edges
    if protruding_ledge and dy < -0.26:
        shade = max(shade, 5.45 + global_bias + grain * 0.60 + micro * 0.30)
    if bi_lt1 != bi and margin < 2.1 and dx < -0.05 and base_depth < 0.20:
        shade += 0.70
    if (bi_dn1 != bi or bi_dn2 != bi) and dy > 0.34:
        shade = min(shade, 0.90 + global_bias * 0.5 + grain * 0.42)
    if bi_rt1 != bi and margin < 1.9 and dx > 0.22:
        shade = min(shade, 1.10 + global_bias * 0.5 + grain * 0.35)

    # Grounded canyon foot darkening into deep violet-maroon (#361b26 -> #22121e -> #120a14)
    if base_depth > 0.0:
        shade = shade * max(0.0, 1.0 - base_depth * 0.88) - base_depth * 4.45

    if shade < -1.05:
        return V_RGB[0]
    elif shade < -0.42:
        return V_RGB[1]
    elif shade < 0.06:
        return V_RGB[2]
    elif shade < 0.50:
        return V_RGB[3]
    else:
        ri = int(round(max(0.0, min(6.0, shade - 0.44))))
        return R_RGB[ri]


def render_face_panel(
    W: int,
    H: int,
    slabs: list[MesaSlab],
    agave_specs: list[tuple[int, int, int]],
    variant: int,
    seed: int,
) -> np.ndarray:
    """Render an opaque 64x96 or 64x48 horizontally seamless Gerudo cliff face panel."""
    rgba = np.zeros((H, W, 4), dtype=np.uint8)
    rgb = np.zeros((H, W, 3), dtype=np.uint8)

    b_idx = np.zeros((H, W), dtype=np.int32)
    b_margin = np.zeros((H, W), dtype=np.float32)
    b_grain = np.zeros((H, W), dtype=np.float32)
    b_micro = np.zeros((H, W), dtype=np.float32)

    for y in range(H):
        for x in range(W):
            bi, _, _, margin, _, gr, mc = mesa_strata_field(
                x, y, slabs, seed, period_x=W, periodic=True
            )
            b_idx[y, x] = bi
            b_margin[y, x] = margin
            b_grain[y, x] = gr
            b_micro[y, x] = mc

    foot_start = 83.2 if H == 96 else 37.8
    foot_span = 11.2 if H == 96 else 9.4

    for y in range(H):
        for x in range(W):
            rgb[y, x] = shade_mesa_rock_pixel(
                x, y, W, H, slabs, b_idx, b_margin, b_grain, b_micro,
                foot_start=foot_start, foot_span=foot_span, seed=seed, periodic=True,
            )

    paint_desert_caprock_lip(rgb, variant=variant, seed=seed, max_lip=8.8 if H == 96 else 7.6)

    for idx, (ax, ay, aw) in enumerate(agave_specs):
        paint_desert_agave_sprig(rgb, b_idx, ax, ay, aw, seed + idx * 53)

    rgba[:, :, :3] = rgb
    rgba[:, :, 3] = 255
    return rgba


# ---------------------------------------------------------------------------
# LOBE (64x96 RGBA) & LOBE-96 (64x128 RGBA) — TRANSPARENT TOP PLATEAU CAP!
# ---------------------------------------------------------------------------
def render_lobe_piece(H: int, rock_span: int, seed: int) -> np.ndarray:
    """Render lobe.png (64x96, rock_span=62) or lobe-96.png (64x128, rock_span=96).

    CRITICAL ENGINE CONTRACT:
      - Semi-circular top plateau cap ABOVE the curved mesa rim line `rim_top[x]`
        is strictly TRANSPARENT (alpha = 0) so `sheerPaint.ts` `lobeEdge()` detects
        the exact top pixel of the curved rock/caprock rim regardless of biome color!
      - Left half x=0..31 is sunlit west-curving promontory; right half x=32..63 is
        shaded east-curving flank.
      - Center seams around x=22..41 carry bold dark crevices (`luma < 46`) so `lobeAt`
        snakes invisibly into adjacent face-96 / face-48 panels.
    """
    W = 64
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    # Curved U-shaped promontory rim line: outer tips (x=0, 63) high at y=6, curving smoothly to y=25 at center
    rim_top: list[int] = []
    for x in range(W):
        nx = (x - 31.5) / 31.5  # -1.0 .. +1.0
        arc = math.sqrt(max(0.0, 1.0 - nx * nx * 0.92))
        chip = (hash2(x // 3, 7, seed) - 0.5) * 1.1
        ry = int(round(5.0 + 20.0 * arc + chip))
        rim_top.append(max(4, min(26, ry)))

    # Build staggered interlocking curved sandstone strata ledges across 64xH (NO 4x4 grid!)
    slabs: list[MesaSlab] = []
    n_tiers = 4 if rock_span <= 66 else 5
    for tier in range(n_tiers):
        ty_base = 22.0 + tier * (rock_span / float(n_tiers))
        if tier % 2 == 0:
            # 3 broad curved horizontal mesa shelves spanning the rounded promontory
            slabs.extend([
                MesaSlab(cx=12.5, cy=ty_base - 3.0, rx=14.2, ry=9.8,  z=1.36, dip=0.20,  cleave_x=0.04,  ledge_y=-0.45, tone_bias=0.22),
                MesaSlab(cx=32.0, cy=ty_base + 2.0, rx=15.0, ry=10.4, z=1.48, dip=-0.03, cleave_x=-0.14, ledge_y=-0.46, tone_bias=0.08),
                MesaSlab(cx=51.5, cy=ty_base - 3.0, rx=14.2, ry=9.8,  z=1.20, dip=-0.22, cleave_x=-0.28, ledge_y=-0.42, tone_bias=-0.26),
            ])
        else:
            # Staggered twin broad ledges + outer wing buttresses (ensures dark crevices near x=22..41!)
            slabs.extend([
                MesaSlab(cx=7.5,  cy=ty_base - 4.5, rx=10.5, ry=9.2,  z=1.24, dip=0.24,  cleave_x=0.06,  ledge_y=-0.44, tone_bias=0.24),
                MesaSlab(cx=23.5, cy=ty_base + 1.0, rx=13.6, ry=10.2, z=1.46, dip=0.07,  cleave_x=-0.10, ledge_y=-0.46, tone_bias=0.16),
                MesaSlab(cx=41.5, cy=ty_base + 1.5, rx=13.6, ry=10.2, z=1.36, dip=-0.09, cleave_x=-0.22, ledge_y=-0.44, tone_bias=-0.12),
                MesaSlab(cx=56.5, cy=ty_base - 4.5, rx=10.5, ry=9.2,  z=1.14, dip=-0.24, cleave_x=-0.30, ledge_y=-0.40, tone_bias=-0.30),
            ])

    b_idx = np.zeros((H, W), dtype=np.int32)
    b_margin = np.zeros((H, W), dtype=np.float32)
    b_grain = np.zeros((H, W), dtype=np.float32)
    b_micro = np.zeros((H, W), dtype=np.float32)

    for y in range(H):
        for x in range(W):
            bi, _, _, margin, _, gr, mc = mesa_strata_field(
                x, y, slabs, seed, period_x=W, periodic=False
            )
            b_idx[y, x] = bi
            b_margin[y, x] = margin
            b_grain[y, x] = gr
            b_micro[y, x] = mc

    for x in range(W):
        y0 = rim_top[x]
        # Outer tips taper slightly inward near the very bottom of the curved promontory
        nx = (x - 31.5) / 31.5
        taper_cut = int(round(max(0.0, (abs(nx) - 0.86) * 24.0)))
        y1 = min(H, y0 + rock_span - taper_cut)
        if y1 <= y0 + 8:
            continue

        # Directional cylinder wrap bias: bright sunlit NW/W on x=0..31, deep shaded E on x=32..63
        turn_bias = -1.15 * nx - 0.35 * max(0.0, nx)
        lip_h = 6 if abs(nx) < 0.80 else 5

        for y in range(y0, y1):
            rel_y = y - y0
            foot_d = max(0.0, (rel_y - (rock_span - 13.5)) / 12.5)

            if rel_y < lip_h:
                # Curved caprock rim lip right at y0..y0+lip_h-1 (NO transparent gap below y0!)
                cl = hash2(x // 2, rel_y, seed + 91)
                if rel_y == 0:
                    col = S_RGB[5] if nx < 0.15 else (S_RGB[4] if nx < 0.55 else S_RGB[2])
                elif rel_y <= 2:
                    if nx < -0.15:
                        col = S_RGB[5] if cl > 0.42 else S_RGB[4]
                    elif nx < 0.35:
                        col = S_RGB[4] if cl > 0.45 else S_RGB[3]
                    else:
                        col = S_RGB[2] if cl > 0.45 else S_RGB[1]
                elif rel_y < lip_h - 1:
                    col = S_RGB[2] if nx < 0.0 else (S_RGB[1] if nx < 0.45 else S_RGB[0])
                else:
                    col = S_RGB[0] if nx < 0.25 else R_RGB[0]
            elif rel_y < lip_h + 2:
                # Crisp 2px violet-maroon overhang shadow directly under curved caprock rim
                col = V_RGB[0] if (rel_y == lip_h or nx > 0.15) else V_RGB[1]
            else:
                col = shade_mesa_rock_pixel(
                    x, y, W, H, slabs, b_idx, b_margin, b_grain, b_micro,
                    foot_start=y0 + rock_span - 13.5,
                    foot_span=12.5,
                    seed=seed,
                    periodic=False,
                    global_bias=turn_bias,
                )
                if foot_d > 0.72:
                    col = V_RGB[0] if foot_d > 0.88 else V_RGB[1]

            rgba[y, x, :3] = col
            rgba[y, x, 3] = 255

    return rgba


# ---------------------------------------------------------------------------
# CORNER (64x96 RGBA) — 45° ANGLED GERUDO CANYON MESA CORNER
# ---------------------------------------------------------------------------
def render_corner_piece(seed: int = 505) -> np.ndarray:
    """Render corner.png (64x96 RGBA): monumental 45° chiseled canyon corner buttress."""
    W, H = 64, 96
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    # Asymmetric interlocking sandstone ledges wrapping around a 45° corner prow (NO symmetric diamond spine!)
    slabs = [
        # Upper tier: broad sunlit west shelf wrapping around x=34 onto shaded east escarpment
        MesaSlab(cx=20.0, cy=21.5, rx=17.5, ry=9.8,  z=1.48, dip=0.24,  cleave_x=0.35,  ledge_y=-0.46, tone_bias=0.22),
        MesaSlab(cx=48.0, cy=19.5, rx=15.0, ry=9.2,  z=1.22, dip=-0.28, cleave_x=-0.28, ledge_y=-0.42, tone_bias=-0.26),
        # Upper-mid tier: massive central-right corner buttress overlapping from x=22..46 + sunlit west flank
        MesaSlab(cx=13.5, cy=41.0, rx=13.0, ry=10.5, z=1.34, dip=0.26,  cleave_x=0.12,  ledge_y=-0.45, tone_bias=0.24),
        MesaSlab(cx=34.5, cy=42.5, rx=14.8, ry=11.6, z=1.56, dip=-0.08, cleave_x=-0.10, ledge_y=-0.47, tone_bias=0.10),
        MesaSlab(cx=53.5, cy=40.0, rx=11.5, ry=10.2, z=1.16, dip=-0.30, cleave_x=-0.30, ledge_y=-0.40, tone_bias=-0.32),
        # Lower-mid tier: wide sunlit west-prow sandstone table jutting to x=37 + shaded east recession
        MesaSlab(cx=22.0, cy=63.0, rx=16.8, ry=10.8, z=1.50, dip=0.20,  cleave_x=0.32,  ledge_y=-0.46, tone_bias=0.18),
        MesaSlab(cx=47.5, cy=61.5, rx=15.2, ry=10.6, z=1.26, dip=-0.26, cleave_x=-0.28, ledge_y=-0.42, tone_bias=-0.30),
        # Grounded base corner buttresses
        MesaSlab(cx=18.5, cy=82.5, rx=14.5, ry=13.5, z=1.24, dip=0.18,  cleave_x=0.10,  ledge_y=-0.44),
        MesaSlab(cx=35.5, cy=83.5, rx=13.2, ry=13.8, z=1.38, dip=-0.05, cleave_x=-0.10, ledge_y=-0.45),
        MesaSlab(cx=51.0, cy=81.0, rx=12.5, ry=13.0, z=1.12, dip=-0.22, cleave_x=-0.28, ledge_y=-0.40, tone_bias=-0.34),
    ]

    b_idx = np.zeros((H, W), dtype=np.int32)
    b_margin = np.zeros((H, W), dtype=np.float32)
    b_grain = np.zeros((H, W), dtype=np.float32)
    b_micro = np.zeros((H, W), dtype=np.float32)

    for y in range(H):
        for x in range(W):
            bi, _, _, margin, _, gr, mc = mesa_strata_field(
                x, y, slabs, seed, period_x=W, periodic=False
            )
            b_idx[y, x] = bi
            b_margin[y, x] = margin
            b_grain[y, x] = gr
            b_micro[y, x] = mc

    for x in range(W):
        # Convex 45° chamfered corner rim: outer wings (x=0,63) recede to y=4, central corner prow juts south to y=17!
        dx_c = abs(x - 31.5)
        chamfer = max(0.0, dx_c - 5.5) * 0.46
        step_chip = int(round((hash2(x // 3, 13, seed) - 0.5) * 1.2))
        y_top = max(3, int(round(16.5 - chamfer)) + step_chip)
        y_bot = min(H, int(round(95.0 - chamfer * 0.82)) + step_chip)

        x_trim = 2 if (x in (0, 63) and hash2(x, 19, seed) > 0.35) else 0
        is_east = x >= 33
        # Smooth corner lighting transition across the jagged rock prow around x=29..35
        bias = 0.24 if x < 29 else (-0.50 if x > 35 else (0.24 - (x - 29) * 0.12))

        for y in range(y_top + x_trim, y_bot - x_trim):
            rel_y = y - y_top
            if rel_y < 6:
                if rel_y == 0:
                    col = S_RGB[5] if not is_east else S_RGB[3]
                elif rel_y <= 2:
                    col = S_RGB[4] if not is_east else S_RGB[2]
                elif rel_y <= 4:
                    col = S_RGB[2] if not is_east else S_RGB[1]
                else:
                    col = S_RGB[0] if not is_east else R_RGB[0]
            elif rel_y < 8:
                col = V_RGB[0] if (rel_y == 6 or is_east) else V_RGB[1]
            else:
                col = shade_mesa_rock_pixel(
                    x, y, W, H, slabs, b_idx, b_margin, b_grain, b_micro,
                    foot_start=y_bot - 12.0,
                    foot_span=11.5,
                    seed=seed,
                    periodic=False,
                    global_bias=bias,
                )

            rgba[y, x, :3] = col
            rgba[y, x, 3] = 255

    return rgba


# ---------------------------------------------------------------------------
# SIDE (32x96 RGBA) — 0..15 SUNLIT WEST FLANK, 16..31 SHADED EAST FLANK
# ---------------------------------------------------------------------------
def render_side_piece(face_ref: np.ndarray, seed: int = 607) -> np.ndarray:
    """Render side.png (32x96 RGBA): x=0..15 sunlit west flank, x=16..31 shaded east flank."""
    W, H = 32, 96
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    rock_index = {c: i for i, c in enumerate(ROCK11_RGB)}
    sand_index = {c: i for i, c in enumerate(S_RGB)}

    def shift_col(c: tuple[int, int, int], step: int) -> tuple[int, int, int]:
        if c in rock_index:
            return ROCK11_RGB[max(0, min(len(ROCK11_RGB) - 1, rock_index[c] + step))]
        if c in sand_index:
            return S_RGB[max(0, min(len(S_RGB) - 1, sand_index[c] + (1 if step > 0 else -1 if step < 0 else 0)))]
        return c

    for y in range(H):
        # Craggy 1-2px rock escarpment profile on the outer edge (x=0..1 for west, x=30..31 for east)
        w_jut = 0 if (int(value_noise_2d(1.0, y, 4.0, 7.5, seed) * 10) >= 3) else 1
        e_jut = 0 if (int(value_noise_2d(29.0, y, 4.0, 7.5, seed + 31) * 10) >= 3) else 1

        # West sunlit flank (x = w_jut .. 15) — true 1:1 horizontal strata brushwork!
        for x in range(w_jut, 16):
            src_x = (x + 28) % 64
            base_c = tuple(int(v) for v in face_ref[y, src_x, :3])
            if x == w_jut:
                c = V_RGB[2] if y > 80 else (S_RGB[3] if y <= 6 else R_RGB[1])
            elif x == w_jut + 1 and 8 < y < 80:
                c = shift_col(base_c, +2)
            else:
                c = shift_col(base_c, +1)
            rgba[y, x, :3] = c
            rgba[y, x, 3] = 255

        # East shaded flank (x = 16 .. 31 - e_jut) — true 1:1 shaded horizontal strata brushwork!
        for x in range(16, 32 - e_jut):
            src_x = (44 + (x - 16)) % 64
            base_c = tuple(int(v) for v in face_ref[y, src_x, :3])
            if x == 31 - e_jut:
                c = V_RGB[0] if y > 72 else V_RGB[1]
            elif x >= 29 - e_jut:
                c = shift_col(base_c, -2)
            else:
                c = shift_col(base_c, -1)
            rgba[y, x, :3] = c
            rgba[y, x, 3] = 255

    return rgba


# ---------------------------------------------------------------------------
# RIM (48x16 RGBA) — 0..15 NORTH, 16..31 WEST, 32..47 EAST CAPROCK RIM
# ---------------------------------------------------------------------------
def render_rim_piece(seed: int = 709) -> np.ndarray:
    """Render rim.png (48x16 RGBA) matching sheerPaint.ts exact edge distance lookups!"""
    W, H = 48, 16
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    # 1) North rim (x=0..15, y=dn where y=0 is outer north cliff edge, fading inward to transparent at y>=7)
    for x in range(16):
        wave = value_noise_periodic_x(x, 1.0, 16, 4.5, 4.0, seed)
        reach = 5 + int(round(wave * 2.2))  # 5..7px deep
        for y in range(reach):
            if y == 0:
                col = S_RGB[0] if wave < 0.35 else S_RGB[1]
            elif y == 1:
                col = S_RGB[5] if wave > 0.38 else S_RGB[4]
            elif y == 2:
                col = S_RGB[4] if wave > 0.45 else S_RGB[3]
            elif y == 3:
                col = S_RGB[3] if ((x // 2) % 3 != 0) else S_RGB[2]
            else:
                # Scattered desert caprock stone bevel fading into plateau sand
                if hash2(x // 2, y, seed + 11) < 0.32 and y == reach - 1:
                    continue
                col = S_RGB[2] if y == 4 else S_RGB[3]
            rgba[y, x, :3] = col
            rgba[y, x, 3] = 255

    # 2) West sunlit rim (x=16..31, dx=x-16=dw where dx=0 is outer west edge, fading inward to transparent)
    for y in range(16):
        wave = value_noise_periodic_x(y, 2.0, 16, 4.5, 4.0, seed + 29)
        reach = 5 + int(round(wave * 2.2))
        for dx in range(reach):
            x = 16 + dx
            if dx == 0:
                col = S_RGB[1]
            elif dx == 1:
                col = S_RGB[5]
            elif dx == 2:
                col = S_RGB[5] if wave > 0.45 else S_RGB[4]
            elif dx == 3:
                col = S_RGB[3]
            else:
                if hash2(dx, y // 2, seed + 41) < 0.32 and dx == reach - 1:
                    continue
                col = S_RGB[3] if dx == 4 else S_RGB[2]
            rgba[y, x, :3] = col
            rgba[y, x, 3] = 255

    # 3) East shaded rim (x=32..47, de=47-x where x=47 is outer east edge, fading inward to transparent)
    for y in range(16):
        wave = value_noise_periodic_x(y, 3.0, 16, 4.5, 4.0, seed + 59)
        reach = 5 + int(round(wave * 2.2))
        for de in range(reach):
            x = 47 - de
            if de == 0:
                col = V_RGB[3] if wave < 0.4 else R_RGB[0]
            elif de == 1:
                col = S_RGB[1] if wave > 0.4 else S_RGB[0]
            elif de == 2:
                col = S_RGB[2]
            elif de == 3:
                col = S_RGB[3] if wave > 0.5 else S_RGB[2]
            else:
                if hash2(de, y // 2, seed + 73) < 0.35 and de == reach - 1:
                    continue
                col = S_RGB[2]
            rgba[y, x, :3] = col
            rgba[y, x, 3] = 255

    return rgba


# ---------------------------------------------------------------------------
# DROP (64x48 RGBA) — DEEP CANYON CHASM UNDERSIDE FADING TO #120a14 & ALPHA 0
# ---------------------------------------------------------------------------
def render_drop_piece(seed: int = 811) -> np.ndarray:
    """Render drop.png (64x48 RGBA): craggy canyon underside fading into #120a14 abyss & transparent bottom."""
    W, H = 64, 48
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    for x in range(W):
        # Periodic craggy canyon root columns plunging into the chasm (horizontally seamless over 64px!)
        rib1 = math.sin(2.0 * math.pi * x / 64.0 * 3.0 + 0.4)
        rib2 = math.cos(2.0 * math.pi * x / 64.0 * 5.0 + 1.1)
        nw = value_noise_periodic_x(x, 6.0, 64, 5.5, 6.0, seed)
        max_y = int(round(35.0 + 6.5 * rib1 + 3.5 * rib2 + (nw - 0.5) * 5.0))
        max_y = max(26, min(47, max_y))

        for y in range(max_y):
            t = y / float(max(1, max_y))
            gn = value_noise_periodic_x(x, y, 64, 4.0, 5.0, seed + 19)
            score = (1.0 - t) * 3.2 + rib1 * 0.45 + (gn - 0.5) * 0.85

            if y >= max_y - 3 and hash2(x // 2, y, seed + 37) < 0.35:
                continue  # crisp 2px clustered taper into transparent chasm!

            if score > 2.45 and y < 12:
                col = R_RGB[0] if gn > 0.45 else V_RGB[3]
            elif score > 1.75 and y < 20:
                col = V_RGB[3] if gn > 0.50 else V_RGB[2]
            elif score > 1.05 and y < 29:
                col = V_RGB[2] if gn > 0.42 else V_RGB[1]
            elif y < 24 and score > 0.75:
                col = V_RGB[1]
            else:
                col = V_RGB[0]  # #120a14 deepest violet-maroon void

            rgba[y, x, :3] = col
            rgba[y, x, 3] = 255

    return rgba


# ---------------------------------------------------------------------------
# STAIRS-1 (32x80 OPAQUE) & STAIRS-2 (32x160 OPAQUE) — CARVED GERUDO STAIRCASE
# ---------------------------------------------------------------------------
def render_gerudo_stairs(H: int, face_ref: np.ndarray, seed: int = 907) -> np.ndarray:
    """Render stairs-1.png (32x80 opaque) or stairs-2.png (32x160 opaque).

    Monumental carved Gerudo red-sandstone canyon staircase with:
      - Outer red-rock cliff shoulders (x=0..4, x=27..31) fusing cleanly with canyon walls
      - Low stepped sandstone balustrades (x=5..7, x=24..26) with subtle turquoise relic inlays!
      - Broad sun-baked carved sandstone treads (x=8..23) + mid-cliff landing on stairs-2!
    """
    W = 32
    rgba = np.zeros((H, W, 4), dtype=np.uint8)
    rgb = np.zeros((H, W, 3), dtype=np.uint8)

    # 1. Outer red-sandstone cliff shoulders (mapped cleanly from face_ref)
    for y in range(H):
        fy = int(round(y * 95.0 / max(1, H - 1))) if H == 80 else (
            y if y < 80 else 16 + ((y - 16) % 64) if y < H - 16 else 96 - (H - y)
        )
        fy = max(0, min(95, fy))
        for x in range(0, 6):
            rgb[y, x] = face_ref[fy, x, :3]
        for x in range(26, 32):
            rgb[y, x] = face_ref[fy, 64 - (32 - x), :3]

    # 2. Stepped Gerudo sandstone balustrades (x=5..7, x=24..26) & rock-cut crevice shadow
    for y in range(5, H):
        foot_dark = max(0.0, (y - (H - 12.0)) / 11.0)
        tier_mod = (y - 5) % 16

        # Deep rock-cut crevice separating cliff boulder wall from carved balustrade
        jut_l = 1 if (18 <= (y % 48) <= 29) else 0
        jut_r = 1 if (30 <= (y % 48) <= 41) else 0
        rgb[y, 4 + jut_l] = V_RGB[0] if foot_dark > 0.4 else V_RGB[1]
        rgb[y, 27 - jut_r] = V_RGB[0] if foot_dark > 0.4 else V_RGB[1]

        # Left balustrade (x=5..7): sunlit top cap every 16px + subtle Gerudo turquoise tile inlay!
        for bx in (5, 6, 7):
            if bx <= 4 + jut_l:
                continue
            if tier_mod == 0:
                col = V_RGB[2]
            elif tier_mod == 1:
                col = T_RGB[4] if bx == 6 else T_RGB[3]
            elif tier_mod == 2:
                col = T_RGB[3] if bx == 6 else T_RGB[2]
            elif tier_mod in (4, 5) and bx == 6 and y < H - 14:
                # Subtle carved Gerudo turquoise relic diamond/tile inlay on balustrade post!
                col = A_RGB[3] if tier_mod == 4 else A_RGB[1]
            else:
                col = T_RGB[2] if bx == 5 else (T_RGB[1] if bx == 6 else T_RGB[0])

            if foot_dark > 0.60:
                col = V_RGB[1] if foot_dark > 0.82 else V_RGB[2]
            elif foot_dark > 0.28 and col not in V_RGB:
                col = T_RGB[0]
            rgb[y, bx] = col

        # Right balustrade (x=24..26)
        for bx in (24, 25, 26):
            if bx >= 27 - jut_r:
                continue
            if tier_mod == 0:
                col = V_RGB[2]
            elif tier_mod == 1:
                col = T_RGB[4] if bx == 24 else T_RGB[3]
            elif tier_mod == 2:
                col = T_RGB[3] if bx == 24 else T_RGB[2]
            elif tier_mod in (4, 5) and bx == 25 and y < H - 14:
                col = A_RGB[2] if tier_mod == 4 else A_RGB[0]
            else:
                col = T_RGB[2] if bx == 24 else (T_RGB[1] if bx == 25 else T_RGB[0])

            if foot_dark > 0.60:
                col = V_RGB[1] if foot_dark > 0.82 else V_RGB[2]
            elif foot_dark > 0.28 and col not in V_RGB:
                col = T_RGB[0]
            rgb[y, bx] = col

    # 3. Top desert sand & carved threshold landing (y = 0..7, x = 5..26)
    for y in range(0, 8):
        for x in range(5, 27):
            if x in (5, 26) and y <= 4:
                rgb[y, x] = S_RGB[4] if y <= 1 else (S_RGB[2] if y <= 3 else V_RGB[2])
                continue
            if x in (6, 7, 24, 25) and y >= 2:
                if y == 2:
                    rgb[y, x] = T_RGB[4] if x in (6, 24) else T_RGB[3]
                elif y in (3, 4) and x in (6, 25):
                    # Top newel turquoise jewel inlay!
                    rgb[y, x] = A_RGB[3] if y == 3 else A_RGB[1]
                elif y <= 5:
                    rgb[y, x] = T_RGB[2] if x in (6, 24) else T_RGB[1]
                else:
                    rgb[y, x] = T_RGB[0] if y == 6 else V_RGB[2]
                continue

            gr = hash2(x // 2, y, seed + 31)
            if y <= 1:
                col = S_RGB[4] if (9 <= x <= 22 and gr > 0.35) else S_RGB[3]
            elif y in (2, 3):
                # Subtle turquoise center threshold emblem at x=15..16, y=2
                if y == 2 and x in (15, 16):
                    col = A_RGB[2]
                else:
                    col = T_RGB[4] if (10 <= x <= 21 and gr > 0.40) else T_RGB[3]
            elif y == 4:
                col = T_RGB[4] if 10 <= x <= 21 else T_RGB[3]
            elif y == 5:
                col = T_RGB[2] if 9 <= x <= 22 else T_RGB[1]
            elif y == 6:
                col = T_RGB[0]
            else:
                col = V_RGB[1] if x <= 9 else V_RGB[2]
            rgb[y, x] = col

    # 4. Monumental carved sandstone steps (y = 8..H-1, x = 8..23, 6px per step)
    step_h = 6
    for y in range(8, H):
        foot_dark = max(0.0, (y - (H - 11.0)) / 10.5)

        # Mid-stair grand Gerudo landing platform on stairs-2 (y = 74..85)!
        if H == 160 and 74 <= y <= 85:
            ly = y - 74
            for x in range(8, 24):
                gr = hash2(x // 2, ly, seed + 99)
                if ly == 0:
                    col = T_RGB[4] if 10 <= x <= 21 else T_RGB[3]
                elif ly <= 7:
                    # Carved Gerudo turquoise border band across mid-landing!
                    if ly in (3, 4) and 11 <= x <= 20:
                        col = A_RGB[3] if (ly == 3 and x % 3 != 0) else A_RGB[1]
                    elif x in (8, 23):
                        col = T_RGB[1]
                    elif x == 9:
                        col = T_RGB[2]
                    else:
                        col = T_RGB[3] if gr > 0.32 else T_RGB[2]
                elif ly == 8:
                    col = T_RGB[4] if 10 <= x <= 21 else T_RGB[3]
                elif ly == 9:
                    col = T_RGB[1]
                elif ly == 10:
                    col = T_RGB[0]
                else:
                    col = V_RGB[1]
                rgb[y, x] = col
            continue

        adj_y = (y - 8) if (H < 160 or y < 74) else (y - 86)
        step_idx = adj_y // step_h
        ry = adj_y % step_h
        has_joint = (step_idx % 3 == 1)
        joint_x = 12 + ((step_idx * 5) % 8)

        for x in range(8, 24):
            gr = hash2(x // 2, step_idx * 7 + ry, seed + 103)
            in_left_cast = (x == 8) or (x == 9 and ry >= 2)

            if ry == 0:
                # Sun-bleached sandstone nosing lip (#dab186 / #ba8862)
                if x == 8:
                    col = T_RGB[1]
                elif has_joint and x == joint_x:
                    col = T_RGB[2]
                elif 10 <= x <= 21:
                    col = T_RGB[4] if gr > 0.24 else T_RGB[3]
                else:
                    col = T_RGB[3] if gr > 0.40 else T_RGB[2]
            elif ry == 1:
                if x == 8:
                    col = T_RGB[0]
                elif x == 9:
                    col = T_RGB[1]
                elif has_joint and x == joint_x:
                    col = T_RGB[1]
                elif 10 <= x <= 21:
                    col = T_RGB[3] if gr > 0.36 else T_RGB[2]
                else:
                    col = T_RGB[2] if x < 23 else T_RGB[1]
            elif ry == 2:
                if in_left_cast:
                    col = T_RGB[0]
                elif has_joint and x == joint_x:
                    col = T_RGB[0]
                elif 10 <= x <= 21:
                    # Subtle turquoise mosaic center runner dot every 4th step!
                    if step_idx % 4 == 2 and x in (15, 16):
                        col = A_RGB[2] if x == 15 else A_RGB[1]
                    else:
                        col = T_RGB[2] if gr > 0.34 else T_RGB[1]
                else:
                    col = T_RGB[1] if x < 23 else T_RGB[0]
            elif ry == 3:
                col = V_RGB[3] if x == 8 else (T_RGB[1] if (11 <= x <= 20 and gr > 0.52) else T_RGB[0])
            elif ry == 4:
                col = V_RGB[1] if (x <= 9 or x == 23 or gr < 0.32) else V_RGB[2]
            else:
                col = V_RGB[2] if (x <= 9 or x == 23) else (V_RGB[3] if gr > 0.35 else V_RGB[2])

            if foot_dark > 0.70:
                col = V_RGB[0] if (ry >= 4 or x in (8, 23)) else V_RGB[1]
            elif foot_dark > 0.36:
                if col in (T_RGB[4], T_RGB[3], A_RGB[2], A_RGB[1]):
                    col = T_RGB[1]
                elif col in (T_RGB[2], T_RGB[1]):
                    col = T_RGB[0]
                elif col == T_RGB[0]:
                    col = V_RGB[3]
                elif col in (V_RGB[3], V_RGB[2]):
                    col = V_RGB[1]

            rgb[y, x] = col

    rgba[:, :, :3] = rgb
    rgba[:, :, 3] = 255
    return rgba


# ---------------------------------------------------------------------------
# FALLS (192x64 RGBA) — 4-FRAME LUMINOUS TURQUOISE DESERT OASIS WATERFALL
# ---------------------------------------------------------------------------
def render_falls_piece(seed: int = 1009) -> np.ndarray:
    """Render falls.png (192x64 RGBA): 4 animated 48x64 frames of turquoise desert oasis waterfall."""
    W, H = 192, 64
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    for frame in range(4):
        ox = frame * 48
        phase_y = frame * 8  # exact 8px shift per frame over 32px vertical body period!

        for lx in range(48):
            x = ox + lx

            # 1) Crest (y = 0..15, x_local = 7..40): smooth water spill accelerating into vertical plumes!
            if 7 <= lx <= 40:
                u = (lx - 7) / 33.0
                lip_curve = int(round(2.0 + 1.4 * math.sin(u * math.pi) + 0.6 * math.cos(lx * 0.6)))
                edge_l = lx - 7
                edge_r = 40 - lx
                for y in range(lip_curve, 16):
                    # Sample same vertical stream column as y=16 so crest plunges seamlessly into body!
                    py_crest = (y - 16 - phase_y) % 32
                    s_col = value_noise_periodic_x(py_crest, lx * 1.4, 32, 5.5, 2.4, seed + 11)
                    rip = math.sin(y * 0.85 - frame * math.pi * 0.5 + math.sin(lx * 0.5) * 0.8)

                    if y < lip_curve + 2:
                        # Deep wet jade-teal oasis pool lip at canyon edge
                        col = A_RGB[0] if (edge_l < 2 or edge_r < 3) else A_RGB[1]
                    elif y < 8:
                        # Horizontal oasis current bending over the sandstone lip
                        if edge_r == 0:
                            col = A_RGB[0]
                        elif edge_r <= 2:
                            col = A_RGB[1]
                        elif rip > 0.25 or s_col > 0.60:
                            col = A_RGB[3] if y == lip_curve + 2 else A_RGB[4]
                        else:
                            col = A_RGB[2] if s_col < 0.40 else A_RGB[3]
                    else:
                        # Frothy white-turquoise crest plumes breaking over the sheer drop (y = 8..15)
                        if edge_r == 0:
                            col = A_RGB[0]
                        elif edge_r <= 2:
                            col = A_RGB[2] if s_col > 0.52 else A_RGB[1]
                        elif edge_l == 0:
                            col = A_RGB[3]
                        elif s_col > 0.46 or (9 <= y <= 12 and rip > -0.25):
                            col = A_RGB[4]
                        elif s_col > 0.28:
                            col = A_RGB[3]
                        else:
                            col = A_RGB[2]
                    rgba[y, x, :3] = col
                    rgba[y, x, 3] = 255

            # 2) Cascading water body (y = 16..47, x_local = 7..40, seamless 32px period, all 5 A0..A4 tones!)
            if 7 <= lx <= 40:
                edge_l = lx - 7
                edge_r = 40 - lx
                for y in range(16, 48):
                    py = (y - 16 - phase_y) % 32
                    # Multi-ribbon vertical turquoise water streams
                    s1 = value_noise_periodic_x(py, lx * 1.4, 32, 5.5, 2.4, seed + 11)
                    s2 = value_noise_periodic_x(py, lx * 0.8 + 7.0, 32, 10.5, 3.5, seed + 29)
                    flow = s1 * 0.62 + s2 * 0.38

                    if edge_r == 0:
                        col = A_RGB[0]  # deep shaded right water edge
                    elif edge_r <= 2:
                        col = A_RGB[1] if flow > 0.46 else A_RGB[0]
                    elif edge_l == 0:
                        col = A_RGB[3] if flow > 0.42 else A_RGB[2]  # sunlit left edge
                    else:
                        if flow > 0.66:
                            col = A_RGB[4]  # sparkling seafoam ribbon
                        elif flow > 0.50:
                            col = A_RGB[3]  # bright turquoise stream
                        elif flow > 0.33:
                            col = A_RGB[2]  # mid oasis turquoise body
                        elif flow > 0.20:
                            col = A_RGB[1]  # deeper jade-teal trough
                        else:
                            col = A_RGB[0]  # deep oasis shadow streak

                    rgba[y, x, :3] = col
                    rgba[y, x, 3] = 255

            # 3) Plunge-pool foam spray & mist billows (y = 48..63, x_local = 2..45)
            if 2 <= lx <= 45:
                u_sp = (lx - 23.5) / 22.0  # -1..+1
                # Animated billowing foam puffs (3 overlapping clouds shifting phase per frame)
                puff = (
                    0.55 * math.cos(u_sp * math.pi * 0.85)
                    + 0.28 * math.sin(lx * 0.42 + frame * math.pi * 0.5)
                    + 0.20 * math.cos(lx * 0.75 - frame * math.pi * 0.5)
                )
                y_max = int(round(56.5 + puff * 6.2))
                y_min = 48 if (7 <= lx <= 40) else int(round(51.0 + abs(u_sp) * 3.5 - puff * 1.5))

                for y in range(max(48, y_min), min(64, y_max)):
                    dy_sp = (y - 48) / 15.0
                    bub = hash2((lx + frame * 3) // 2, (y + frame) // 2, seed + 71)
                    if abs(u_sp) > 0.82 and bub < 0.35:
                        continue
                    if dy_sp < 0.38 and abs(u_sp) < 0.72:
                        col = A_RGB[4] if (bub > 0.25 or dy_sp < 0.20) else A_RGB[3]
                    elif dy_sp < 0.68:
                        col = A_RGB[4] if (bub > 0.58 and u_sp < 0.35) else (A_RGB[3] if bub > 0.28 else A_RGB[2])
                    else:
                        col = A_RGB[2] if bub > 0.48 else (A_RGB[1] if bub > 0.22 else A_RGB[0])

                    rgba[y, x, :3] = col
                    rgba[y, x, 3] = 255

    return rgba


# ---------------------------------------------------------------------------
# CAVE-UPPER (32x32 RGBA) & CAVE-LOWER (32x48 RGBA) — GERUDO STEPPED CAVERN ARCH
# ---------------------------------------------------------------------------
def render_cave_pieces(seed: int = 1103) -> tuple[np.ndarray, np.ndarray]:
    """Render cave-upper.png (32x32 RGBA) & cave-lower.png (32x48 RGBA) as a cohesive stepped Gerudo portal."""
    W = 32
    upper = np.zeros((32, W, 4), dtype=np.uint8)
    lower = np.zeros((48, W, 4), dtype=np.uint8)

    # --- CAVE-UPPER (32x32): Stepped Gerudo sandstone cornice, turquoise keystone & upper corbeled arch ---
    for y in range(32):
        for x in range(W):
            dx = abs(x - 15.5)
            # Natural rock-cut outer silhouette embedding cleanly into canyon cliff face
            max_dx = 15.5 - max(0.0, (8.0 - y) * 0.75) + (hash2(x, y // 2, seed) - 0.5) * 1.2
            if y < 2 or dx > max_dx:
                continue

            is_right = x >= 16
            gr = hash2(x // 2, y // 2, seed + 17)

            # Stepped Gerudo temple lintel cornice (y = 4..17)
            if 5 <= y <= 7 and dx <= 12.5:
                # Upper sunlit sandstone cornice cap
                col = T_RGB[4] if (not is_right and y == 5) else (T_RGB[3] if y <= 6 else T_RGB[1])
            elif y == 8 and dx <= 12.5:
                col = V_RGB[1]  # crisp cornice overhang shadow
            elif 9 <= y <= 16 and dx <= 11.5:
                # Monumental carved lintel beam with centered Gerudo turquoise relic diamond emblem!
                keystone_d = abs(x - 15.5) + abs(y - 12.5) * 1.15
                if keystone_d <= 2.4:
                    col = A_RGB[4] if (keystone_d <= 1.1 and not is_right) else A_RGB[3]
                elif keystone_d <= 3.7:
                    col = A_RGB[2] if not is_right else A_RGB[0]
                elif keystone_d <= 4.7:
                    col = T_RGB[0]
                elif y == 9:
                    col = T_RGB[4] if not is_right else T_RGB[3]
                elif y == 16:
                    col = T_RGB[0]
                else:
                    col = (T_RGB[3] if gr > 0.35 else T_RGB[2]) if not is_right else (T_RGB[2] if gr > 0.45 else T_RGB[1])
            elif y >= 17:
                # Stepped corbeled cavern arch opening (y = 17..31)
                arch_half_w = max(0.0, 9.2 - max(0.0, (25.0 - y) * 0.75))
                if y >= 19 and dx < arch_half_w:
                    # Deep violet-black cavern void interior (#120a14 / #22121e receding inner arch ring)
                    if arch_half_w - dx <= 1.3 or y <= 20:
                        col = V_RGB[1] if is_right else V_RGB[2]
                    else:
                        col = V_RGB[0]
                elif dx <= arch_half_w + 3.2 and y >= 17:
                    # Carved sandstone arch voussoirs framing the opening
                    if y == 17:
                        col = V_RGB[1]
                    elif not is_right:
                        col = T_RGB[3] if gr > 0.40 else T_RGB[2]
                    else:
                        col = T_RGB[1] if gr > 0.40 else T_RGB[0]
                else:
                    # Rugged red-sandstone cliff surround
                    if dx > max_dx - 1.3:
                        col = V_RGB[2] if is_right else R_RGB[1]
                    elif not is_right:
                        col = R_RGB[4] if gr > 0.45 else R_RGB[3]
                    else:
                        col = R_RGB[1] if gr > 0.45 else R_RGB[0]
            else:
                # Upper red-sandstone brow above cornice (y = 2..5)
                if y <= 3:
                    col = R_RGB[5] if not is_right else R_RGB[3]
                else:
                    col = R_RGB[3] if not is_right else R_RGB[1]

            upper[y, x, :3] = col
            upper[y, x, 3] = 255

    # --- CAVE-LOWER (32x48): Carved jamb pillars, turquoise inlay bands & deep #120a14 cavern interior ---
    for y in range(48):
        for x in range(W):
            dx = abs(x - 15.5)
            # Rugged rock-cut outer jambs (w=30..32px) so it anchors solidly into the cliff base
            max_dx = 15.2 - (0.6 if (hash2(x, y // 4, seed + 51) > 0.72) else 0.0)
            if dx > max_dx:
                continue

            is_right = x >= 16
            gr = hash2(x // 2, y // 2, seed + 67)
            open_half_w = 8.8 if y < 44 else 9.2

            if y >= 45 and dx <= 11.5:
                # Worn sandy cavern threshold sill at ground level (y = 45..47)
                if y == 45:
                    col = S_RGB[2] if dx < 6.5 else T_RGB[1]
                elif y == 46:
                    col = T_RGB[1] if dx < 7.5 else T_RGB[0]
                else:
                    col = V_RGB[1] if dx < 8.5 else V_RGB[0]
            elif dx < open_half_w:
                # Deep violet-black cavern void (#120a14) with subtle receding inner rock rib on left inner wall
                if not is_right and (open_half_w - dx) <= 1.4 and y < 42:
                    col = V_RGB[2] if (y % 12 < 8) else V_RGB[1]
                elif is_right and (open_half_w - dx) <= 1.1:
                    col = V_RGB[1]
                elif y >= 41:
                    # Subtle ambient desert floor bounce fading into pitch-dark #120a14 cave depth
                    col = V_RGB[1] if (y >= 43 and dx < 6.0) else V_RGB[0]
                else:
                    col = V_RGB[0]
            elif dx <= 12.2:
                # Carved Gerudo sandstone jamb pillars (x=4..7 left sunlit, x=24..27 right shaded)
                if y in (12, 13, 30, 31) and 9.4 <= dx <= 11.4:
                    # Subtle Gerudo turquoise carved band inlays on jambs!
                    col = (A_RGB[3] if y in (12, 30) else A_RGB[2]) if not is_right else (A_RGB[1] if y in (12, 30) else A_RGB[0])
                elif y % 10 == 0:
                    col = T_RGB[0] if not is_right else V_RGB[2]  # horizontal masonry block joint
                elif not is_right:
                    col = T_RGB[4] if (dx < 9.8 and gr > 0.35) else (T_RGB[3] if gr > 0.30 else T_RGB[2])
                else:
                    col = T_RGB[2] if (dx < 9.8 and gr > 0.50) else (T_RGB[1] if gr > 0.35 else T_RGB[0])
            else:
                # Outer red-sandstone canyon rock surround + grounded foot shadow
                foot_d = max(0.0, (y - 37.0) / 10.0)
                if dx > max_dx - 1.1:
                    col = V_RGB[1] if (is_right or foot_d > 0.4) else R_RGB[0]
                elif foot_d > 0.65:
                    col = V_RGB[1] if foot_d > 0.85 else V_RGB[2]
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
    """Render ladder.png (32x64 RGBA): desert timber & lashed hemp-rope canyon ladder.

    Zones (sheerPaint.ts contract):
      - y = 0..15:  Plateau top anchor pegs & curved rail hooks (y=0..3 transparent)
      - y = 16..47: 32px seamless vertical repeat (rails x=8..10 & x=21..23, rungs every 8px)
      - y = 48..63: Bottom 16px resting cleanly at cliff foot
    """
    W, H = 32, 64
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    def put(x: int, y: int, c: tuple[int, int, int]) -> None:
        if 0 <= x < W and 0 <= y < H:
            rgba[y, x, :3] = c
            rgba[y, x, 3] = 255

    # 1. Top plateau mooring stakes & curved rope/timber hooks (y = 5..15)
    for rx0 in (8, 21):
        # Mooring stake driven into plateau sand at y=5..9 + shadow
        put(rx0 + 1, 5, S_RGB[5])
        put(rx0 + 2, 5, T_RGB[4])
        for y in range(6, 10):
            put(rx0, y, T_RGB[1])
            put(rx0 + 1, y, T_RGB[3] if y == 6 else T_RGB[2])
            put(rx0 + 2, y, T_RGB[0])
            put(rx0 + 3, y, V_RGB[2])
        # Lashed rope anchor curving over the cliff lip (y = 10..15)
        for y in range(10, 16):
            put(rx0, y, T_RGB[3] if y in (11, 12) else T_RGB[2])
            put(rx0 + 1, y, S_RGB[4] if y in (10, 11) else T_RGB[3])
            put(rx0 + 2, y, T_RGB[1])
            put(rx0 + 3, y, V_RGB[1])

    # 2. Vertical timber side rails & cliff drop-shadow (y = 16..61)
    for y in range(16, 62):
        for rx0 in (8, 21):
            if y == 61:
                put(rx0, y, V_RGB[1])
                put(rx0 + 1, y, V_RGB[0])
                put(rx0 + 2, y, V_RGB[0])
                continue
            gr = hash2(rx0, y // 3, 1201)
            put(rx0 - 1, y, V_RGB[2] if y < 56 else V_RGB[1])  # crisp dark outline
            put(rx0, y, T_RGB[4] if gr > 0.45 else T_RGB[3])   # sunlit left timber bevel
            put(rx0 + 1, y, T_RGB[2] if gr > 0.35 else T_RGB[1])
            put(rx0 + 2, y, T_RGB[0])                          # shaded right timber edge
            put(rx0 + 3, y, V_RGB[1])                          # cast shadow on cliff wall

    # 3. Lashed horizontal wooden rungs every 8px (y_rung in 18, 26, 34, 42 [period 32!], plus 50, 58)
    for ry0 in (18, 26, 34, 42, 50, 58):
        for x in range(7, 25):
            if x in (7, 8, 9, 10, 21, 22, 23, 24):
                # Crisscross hemp-rope lashing knots around rail + rung joints!
                if x in (8, 9, 21, 22):
                    put(x, ry0 - 1, S_RGB[3])
                    put(x, ry0, S_RGB[5] if x in (8, 21) else S_RGB[4])
                    put(x, ry0 + 1, S_RGB[2])
                    put(x, ry0 + 2, T_RGB[0])
                elif x in (7, 24):
                    put(x, ry0, T_RGB[2] if x == 7 else T_RGB[0])
                    put(x, ry0 + 1, V_RGB[1])
            else:
                # Carved wooden rung spanning x = 11..20 + cast shadow underneath
                wear = 1 if (14 <= x <= 17) else 0
                put(x, ry0 - 1, V_RGB[2])
                put(x, ry0, S_RGB[4] if (wear and x % 2 == 0) else T_RGB[4])
                put(x, ry0 + 1, T_RGB[2] if x < 18 else T_RGB[1])
                put(x, ry0 + 2, V_RGB[1])

    return rgba


def render_vine_piece() -> np.ndarray:
    """Render vine.png (16x64 RGBA): braided desert canyon climbing rope intertwined with hardy desert ivy.

    Zones (sheerPaint.ts contract):
      - y = 0..15:  Mooring knot & desert ivy anchor cluster on plateau rim
      - y = 16..47: Exact 32px vertical periodic braided rope + knotted footholds + sage-turquoise leaves
      - y = 48..63: Tapered rope tassel & trailing desert ivy tip
    """
    W, H = 16, 64
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    def put(x: int, y: int, c: tuple[int, int, int]) -> None:
        if 0 <= x < W and 0 <= y < H:
            rgba[y, x, :3] = c
            rgba[y, x, 3] = 255

    # 1. Top plateau mooring peg & desert ivy anchor tuft (y = 5..15)
    for y in range(6, 16):
        cx = 7 + int(round(math.sin((y - 16) * 2.0 * math.pi / 16.0) * 1.2))
        if y == 6:
            put(cx, y, T_RGB[4])
            put(cx + 1, y, T_RGB[3])
        elif y <= 9:
            put(cx - 1, y, T_RGB[1])
            put(cx, y, S_RGB[4] if y == 7 else T_RGB[3])
            put(cx + 1, y, T_RGB[1])
            put(cx + 2, y, V_RGB[1])
        else:
            put(cx - 1, y, V_RGB[2])
            put(cx, y, S_RGB[3] if y % 2 == 0 else T_RGB[3])
            put(cx + 1, y, T_RGB[1])
            put(cx + 2, y, V_RGB[1])
    # Anchor desert ivy leaves at cliff lip (y = 11..14)
    for dx, dy, c in (
        (-3, 12, A_RGB[2]), (-2, 11, A_RGB[3]), (-2, 12, A_RGB[1]), (-1, 13, A_RGB[0]),
        (2, 12, A_RGB[2]), (3, 13, A_RGB[1]), (2, 13, A_RGB[0]),
    ):
        put(7 + dx, dy, c)

    # 2. Seamless 32px periodic climbing rope & desert ivy body (y = 16..47) + tail (y = 48..61)
    for y in range(16, 62):
        # Exact period-16 (divides 32!) sine wave so y=16 and y=48 match identically!
        phase = ((y - 16) % 32) * (2.0 * math.pi / 16.0)
        cx = 7 + int(round(math.sin(phase) * 1.4))

        if y >= 58:
            # Frayed rope tassel tip (y = 58..61)
            if y <= 59:
                put(cx, y, S_RGB[3])
                put(cx + 1, y, T_RGB[1])
                put(cx + 2, y, V_RGB[1])
            else:
                put(cx, y, T_RGB[2] if y == 60 else T_RGB[0])
                put(cx + 1, y, V_RGB[1])
            continue

        # Thick braided hemp climbing rope + cliff contact shadow
        braid = (y % 3 == 0)
        put(cx - 1, y, V_RGB[2])
        put(cx, y, S_RGB[4] if braid else T_RGB[3])
        put(cx + 1, y, T_RGB[2] if braid else T_RGB[1])
        put(cx + 2, y, V_RGB[1])

        # Bulky climbing foothold knots every 8px (y = 20, 28, 36, 44, 52)
        py32 = (y - 16) % 32
        if py32 in (4, 5, 12, 13, 20, 21, 28, 29) and y < 56:
            is_top_k = (py32 % 8 == 4)
            put(cx - 2, y, T_RGB[2] if is_top_k else V_RGB[2])
            put(cx - 1, y, S_RGB[5] if is_top_k else S_RGB[3])
            put(cx, y, S_RGB[4] if is_top_k else T_RGB[3])
            put(cx + 1, y, T_RGB[2] if is_top_k else T_RGB[0])
            put(cx + 2, y, T_RGB[0] if is_top_k else V_RGB[1])

        # Hardy desert ivy / turquoise-sage leaves sprouting alternately every 8px (zero orphans!)
        if py32 in (1, 9, 17, 25) and y < 55:
            side = -1 if (py32 in (1, 17)) else 1
            if side < 0:
                put(cx - 2, y, A_RGB[3])
                put(cx - 3, y, A_RGB[2])
                put(cx - 4, y + 1, A_RGB[2])
                put(cx - 3, y + 1, A_RGB[1])
                put(cx - 2, y + 1, A_RGB[0])
                put(cx - 3, y + 2, V_RGB[1])
            else:
                put(cx + 2, y, A_RGB[3])
                put(cx + 3, y, A_RGB[2])
                put(cx + 3, y + 1, A_RGB[1])
                put(cx + 4, y + 1, A_RGB[1])
                put(cx + 2, y + 1, A_RGB[0])
                put(cx + 3, y + 2, V_RGB[1])

    return rgba


def render_bridge_piece() -> np.ndarray:
    """Render bridge.png (80x48 RGBA): Gerudo wooden slat & rope canyon suspension bridge.

    Exact sheerPaint.ts coordinates:
      - x = 0..31:  Left carved sandstone/timber bollard posts (x=5..12) + left transition span
      - x = 32..47: Center 16px horizontally repeating suspension bridge span
      - x = 48..79: Right transition span + right bollard posts (x=67..74)
      - y = 18..37: Walkable wooden slat deck (20px tall)
    """
    W, H = 80, 48
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    def put(x: int, y: int, c: tuple[int, int, int]) -> None:
        if 0 <= x < W and 0 <= y < H:
            rgba[y, x, :3] = c
            rgba[y, x, 3] = 255

    def rope_catenary_y(x: int, base_y: float) -> int:
        # Flat periodic catenary in center x=24..55 so x=32..47 repeats with 0px seam; rises to posts at ends!
        if x < 24:
            t = (24 - x) / 14.0
            return int(round(base_y - min(1.3, max(0.0, t)) * 3.2))
        elif x > 55:
            t = (x - 55) / 14.0
            return int(round(base_y - min(1.3, max(0.0, t)) * 3.2))
        else:
            # Subtle 16px-periodic wave across x=24..55
            return int(round(base_y + 0.45 * math.cos(2.0 * math.pi * (x - 32) / 16.0)))

    # 1. Back suspension handrail rope (around y=7..10) & vertical suspender cords (every 8px)
    for x in range(10, 70):
        ry = rope_catenary_y(x, 9.0)
        put(x, ry - 1, S_RGB[4] if (x % 2 == 0) else S_RGB[3])
        put(x, ry, T_RGB[2])
        put(x, ry + 1, V_RGB[2])

        # Vertical rope suspenders tying handrail down to deck stringer (x % 8 == 3 -> periodic mod 16!)
        if 14 <= x <= 65 and (x % 8 == 3):
            for sy in range(ry + 1, 18):
                put(x, sy, T_RGB[3] if sy % 2 == 0 else T_RGB[2])
                put(x + 1, sy, V_RGB[2])

    # 2. Walkable Gerudo wooden slat deck (y = 18..37, x = 8..71)
    # Center x=32..47 has 4 planks of 4px each (4 * 4 = 16px exact period!)
    for x in range(8, 72):
        on_plateau = (x < 13) or (x > 66)
        plank_idx = x // 4
        px_in_plank = x % 4  # 0=gap/dark bevel, 1=sunlit left plank edge, 2=plank body, 3=right plank bevel

        # Longitudinal underside rope/timber stringer beams at y=20..21 and y=34..35
        for sy in (20, 21, 34, 35):
            put(x, sy, T_RGB[0] if sy in (20, 34) else V_RGB[1])

        if px_in_plank == 0 and not on_plateau:
            # 1px gap between slats showing dark stringers & chasm shadow lines
            for y in (19, 20, 21, 34, 35, 36):
                put(x, y, V_RGB[1] if y in (20, 35) else V_RGB[2])
            continue

        # Subtle weathered plank length variation (+/- 1px at top/bottom ends, periodic mod 16!)
        len_var = ((plank_idx % 4) * 3) % 2
        y0 = 18 + (0 if on_plateau else len_var)
        y1 = 37 - (0 if on_plateau else ((plank_idx + 1) % 2))

        for y in range(y0, y1 + 1):
            gr = hash2(plank_idx % 4, y // 3, 1307)
            is_footpath = (24 <= y <= 31)

            if y == y0:
                col = T_RGB[4] if px_in_plank == 1 else T_RGB[3]
            elif y == y1:
                col = T_RGB[0]
            elif px_in_plank == 1:
                col = S_RGB[4] if (is_footpath and gr > 0.55) else T_RGB[4]
            elif px_in_plank == 2:
                if is_footpath:
                    col = T_RGB[4] if gr > 0.45 else T_RGB[3]
                else:
                    col = T_RGB[3] if gr > 0.42 else T_RGB[2]
            else:
                col = T_RGB[2] if (is_footpath and gr > 0.48) else T_RGB[1]

            put(x, y, col)

        # Crisp 2px underside plank thickness & shadow (y = y1+1 .. y1+2)
        if y1 + 1 < H:
            put(x, y1 + 1, T_RGB[0] if px_in_plank in (1, 2) else V_RGB[1])
        if y1 + 2 < H:
            put(x, y1 + 2, V_RGB[1])

    # 3. Foreground front suspension handrail rope & lashings (around y = 34..39)
    for x in range(10, 70):
        fy = rope_catenary_y(x, 36.0)
        put(x, fy, S_RGB[4] if (x % 2 == 0) else S_RGB[3])
        put(x, fy + 1, T_RGB[2])
        put(x, fy + 2, V_RGB[1])
        if 14 <= x <= 65 and (x % 8 == 7):
            put(x, fy - 1, S_RGB[3])
            put(x, fy + 3, V_RGB[1])

    # 4. Monumental Gerudo sandstone & timber mooring posts at both canyon rims!
    #    Back posts (y=2..20) and Front posts (y=27..45) at x=6..11 (left) and x=68..73 (right)
    for px0 in (6, 68):
        for py0, py1 in ((3, 20), (27, 45)):
            for y in range(py0, py1 + 1):
                for dx in range(6):
                    x = px0 + dx
                    if dx in (0, 5) and y == py0:
                        continue
                    if y == py0:
                        col = S_RGB[4] if dx <= 2 else S_RGB[2]
                    elif y == py0 + 1:
                        col = T_RGB[4] if dx <= 2 else T_RGB[2]
                    elif y in (py0 + 3, py0 + 4) and dx in (2, 3):
                        # Carved Gerudo turquoise relic jewel on bollard cap!
                        col = A_RGB[3] if (y == py0 + 3 and dx == 2) else A_RGB[1]
                    elif y in (py0 + 7, py0 + 8) and 1 <= dx <= 4:
                        # Thick hemp rope wrap coiled around bollard post
                        col = S_RGB[4] if dx <= 2 else S_RGB[2]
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
    # name: (w, h, must_be_fully_opaque)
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
    """Build a crisp 2x pixel-art contact sheet showcasing seamless 192px canyon walls + all 19 pieces."""
    CW, CH = 980, 816
    sheet = Image.new("RGBA", (CW, CH), (26, 18, 24, 255))
    draw = ImageDraw.Draw(sheet)

    def paste_2x(arr: np.ndarray, x: int, y: int, label: str | None = None, checker: bool = True) -> None:
        h, w, _ = arr.shape
        w2, h2 = w * 2, h * 2
        if checker:
            chk = np.zeros((h2, w2, 4), dtype=np.uint8)
            yy, xx = np.indices((h2, w2))
            c_mask = ((xx // 8) + (yy // 8)) % 2 == 0
            chk[c_mask] = (46, 33, 40, 255)
            chk[~c_mask] = (34, 23, 30, 255)
            bg = Image.fromarray(chk, "RGBA")
            sheet.paste(bg, (x, y))
        im2 = Image.fromarray(arr, "RGBA").resize((w2, h2), Image.Resampling.NEAREST)
        sheet.paste(im2, (x, y), im2)
        draw.rectangle([x - 1, y - 1, x + w2, y + h2], outline=(94, 62, 54, 255), width=1)
        if label:
            draw.text((x, y - 13), label, fill=(240, 201, 141, 255))

    draw.text(
        (16, 10),
        "BoTW Biome #1: GERUDO RED SANDSTONE CANYON (sheer-gerudo) - 19-Piece Fable-DNA Kit (2x)",
        fill=(246, 228, 184, 255),
    )

    # Palette swatch bar
    sx = 16
    for ramp_name, ramp in [("V", VIOLET), ("R", STRATA), ("S", SAND), ("A", ACCENT), ("T", STAIR)]:
        draw.text((sx, 28), ramp_name, fill=(220, 182, 124, 255))
        sx += 12
        for c in ramp:
            rgb = hx(c)
            draw.rectangle([sx, 28, sx + 12, 40], fill=(*rgb, 255), outline=(18, 10, 20, 255))
            sx += 13
        sx += 10

    # Row 1: Seamless 256px Canyon Wall + individual face-96-a, b, c
    pano_96 = np.concatenate(
        [pieces["face-96-a"], pieces["face-96-b"], pieces["face-96-c"], pieces["face-96-a"]], axis=1
    )
    paste_2x(pano_96, 16, 62, "Seamless 256px Canyon Wall: [face-96-a | face-96-b | face-96-c | face-96-a]", checker=False)
    paste_2x(pieces["face-96-a"], 552, 62, "face-96-a", checker=False)
    paste_2x(pieces["face-96-b"], 692, 62, "face-96-b", checker=False)
    paste_2x(pieces["face-96-c"], 832, 62, "face-96-c", checker=False)

    # Row 2: face-48 seamless strip + drop + falls (4-frame)
    pano_48 = np.concatenate([pieces["face-48-a"], pieces["face-48-b"], pieces["face-48-a"]], axis=1)
    paste_2x(pano_48, 16, 276, "Seamless 1-Tier Bluff: [face-48-a | face-48-b | face-48-a]", checker=False)
    paste_2x(pieces["drop"], 418, 276, "drop (64x48)")
    paste_2x(pieces["falls"], 568, 276, "falls (192x64 - 4-frame oasis waterfall)")

    # Row 3: lobe, lobe-96 (128*2=256px tall: y=428..684), corner, side, stairs-1, stairs-2 (160*2=320px: y=428..748), cave, ladder, vine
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

    # Bottom row (y = 706..802, zero overlap with lobe-96!): bridge, extended bridge, rim, face-48-a, face-48-b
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

    # 1. face-96-a, face-96-b, face-96-c (64x96 opaque, mutually seamless, staggered desert agave tufts!)
    pieces["face-96-a"] = render_face_panel(
        64, 96, build_slabs_96_a(),
        agave_specs=[(20, 26, 7), (24, 48, 8)],
        variant=0, seed=1101,
    )
    pieces["face-96-b"] = render_face_panel(
        64, 96, build_slabs_96_b(),
        agave_specs=[(45, 27, 7), (33, 52, 9)],
        variant=1, seed=1209,
    )
    pieces["face-96-c"] = render_face_panel(
        64, 96, build_slabs_96_c(),
        agave_specs=[(21, 26, 7), (41, 54, 8), (18, 56, 6)],
        variant=2, seed=1317,
    )

    # 2. face-48-a, face-48-b (64x48 opaque, mutually seamless!)
    pieces["face-48-a"] = render_face_panel(
        64, 48, build_slabs_48_a(),
        agave_specs=[(23, 27, 7)],
        variant=0, seed=1403,
    )
    pieces["face-48-b"] = render_face_panel(
        64, 48, build_slabs_48_b(),
        agave_specs=[(42, 28, 7)],
        variant=1, seed=1511,
    )

    # 3. lobe.png (64x96 RGBA) & lobe-96.png (64x128 RGBA) — transparent top plateau cap!
    pieces["lobe"] = render_lobe_piece(H=96, rock_span=62, seed=1607)
    pieces["lobe-96"] = render_lobe_piece(H=128, rock_span=96, seed=1709)

    # 4. corner.png (64x96 RGBA), side.png (32x96 RGBA), rim.png (48x16 RGBA), drop.png (64x48 RGBA)
    pieces["corner"] = render_corner_piece(seed=1801)
    pieces["side"] = render_side_piece(pieces["face-96-a"], seed=1847)
    pieces["rim"] = render_rim_piece(seed=1879)
    pieces["drop"] = render_drop_piece(seed=1907)

    # 5. stairs-1.png (32x80 opaque) & stairs-2.png (32x160 opaque)
    pieces["stairs-1"] = render_gerudo_stairs(80, pieces["face-96-a"], seed=1951)
    pieces["stairs-2"] = render_gerudo_stairs(160, pieces["face-96-b"], seed=1993)

    # 6. falls.png (192x64 RGBA — 4-frame turquoise desert oasis waterfall)
    pieces["falls"] = render_falls_piece(seed=2027)

    # 7. cave-upper.png (32x32 RGBA) & cave-lower.png (32x48 RGBA)
    cave_up, cave_lo = render_cave_pieces(seed=2063)
    pieces["cave-upper"] = cave_up
    pieces["cave-lower"] = cave_lo

    # 8. ladder.png (32x64 RGBA), vine.png (16x64 RGBA), bridge.png (80x48 RGBA)
    pieces["ladder"] = render_ladder_piece()
    pieces["vine"] = render_vine_piece()
    pieces["bridge"] = render_bridge_piece()

    # Save all 19 PNGs & verify strict Fable-DNA metrics
    print(f"=== Gerudo Sheer Cliff 19-Piece Kit Gate ({OUT_DIR.relative_to(ROOT)}) ===")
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

    # Save ramps.json (11-step dark-to-light canyon rock ramp V + R)
    rock_ramp = VIOLET + STRATA
    ramps_doc = {
        "style": "sheer-gerudo",
        "rock": rock_ramp,
        "ramps": {
            "rock": rock_ramp,
            "dark": VIOLET,
            "strata": STRATA,
            "sand": SAND,
            "accent": ACCENT,
            "stair": STAIR,
        },
    }
    ramps_path = BIOME_DIR / "ramps.json"
    ramps_path.write_text(json.dumps(ramps_doc, indent=2) + "\n", encoding="utf-8")
    print(f"  [SAVE] {ramps_path.relative_to(ROOT)} (rock={len(rock_ramp)} steps)")

    # Save 2x contact sheet
    sheet_path = OUT_DIR / "gerudo_kit_2x.png"
    build_contact_sheet_2x(pieces, sheet_path)
    print(f"  [SAVE] {sheet_path.relative_to(ROOT)}")

    if not all_ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
