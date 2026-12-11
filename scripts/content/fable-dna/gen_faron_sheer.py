#!/usr/bin/env python3
"""100% Original Fable-DNA 64x96 Monumental Sheer Cliff 19-Piece Kit — BoTW/TotK Biome #5:
Faron Tropical Jungle & Ancient Zonai Ruins (`sheer-faron`).

Authors all 19 sheer terrain PNGs from scratch in `tiledata/fable-dna-faron/sheer/`,
plus `tiledata/fable-dna-faron/ramps.json` and a 2x contact sheet `faron_kit_2x.png`.

Strictly locked to the 27-color Faron Fable-DNA palette:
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
BIOME_DIR = ROOT / "tiledata" / "fable-dna-faron"
OUT_DIR = BIOME_DIR / "sheer"

# ---------------------------------------------------------------------------
# STRICT LOCKED FARON FABLE-DNA PALETTE (27 colors, #000000 forbidden)
# ---------------------------------------------------------------------------
CREVICE = [
    "#0e101c",  # V0 deepest cool forest-violet crevice void (luma ~16.8)
    "#181f2c",  # V1 deep damp rainforest overhang & fissure shadow (luma ~30.4)
    "#243038",  # V2 core cool forest-slate crevice shadow (luma ~45.3)
    "#334344",  # V3 damp mossy-slate penumbra (luma ~62.3)
]
STONE = [
    "#3d4c46",  # R0 dark wet undercut jungle granite
    "#4e5e50",  # R1 shaded damp moss-stained stone flank
    "#61705a",  # R2 weathered jungle olive-grey granite body
    "#778467",  # R3 mid warm mossy rainforest boulder face
    "#8f9a76",  # R4 sunlit humid olive-stone plane
    "#aab088",  # R5 warm weathered granite upper ledge bevel
    "#c8c9a2",  # R6 bright sun-dappled tropical boulder crown highlight
]
CANOPY = [
    "#153b2c",  # C0 deep rainforest canopy underside / dark emerald leaf base
    "#1f5a38",  # C1 rich deep tropical emerald foliage shade
    "#2f7d42",  # C2 lush jungle frond emerald body
    "#4ca34b",  # C3 vibrant sunlit jungle fern green
    "#7ac655",  # C4 sunlit lime-fern overhanging leaf cluster
    "#b4e36d",  # C5 bright zenith-lit tropical lime-fern frond tip
]
JADE = [
    "#185952",  # J0 deep emerald-jade waterfall trough / dark Zonai jade recess
    "#258774",  # J1 lush rainforest emerald-jade cascade & carved Zonai stone
    "#42b898",  # J2 bright tropical jade-emerald water ribbon & Zonai motif
    "#8ce0c2",  # J3 luminous seafoam-jade splash & sunlit Zonai jade gleam
    "#dcfaf0",  # J4 sparkling bright white-seafoam waterfall crest & spray
]
BAMBOO = [
    "#4a3824",  # B0 dark bamboo node / damp hemp rope shadow
    "#735834",  # B1 shaded bamboo culm / weathered jungle rope
    "#9d7e48",  # B2 mid golden-olive tropical bamboo & braided rope
    "#c5a662",  # B3 sunlit warm yellow-ochre bamboo stalk & slat
    "#e6cf8e",  # B4 bright sun-bleached bamboo node crest & rope highlight
]

ALL_HEX = CREVICE + STONE + CANOPY + JADE + BAMBOO
assert len(ALL_HEX) == 27 and len(set(ALL_HEX)) == 27, "Palette must have 27 unique colors"
assert "#000000" not in ALL_HEX, "Pure black #000000 forbidden"


def hx(c: str) -> tuple[int, int, int]:
    c = c.lstrip("#")
    return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16))


V_RGB = [hx(c) for c in CREVICE]
R_RGB = [hx(c) for c in STONE]
C_RGB = [hx(c) for c in CANOPY]
J_RGB = [hx(c) for c in JADE]
B_RGB = [hx(c) for c in BAMBOO]
ROCK11_RGB = V_RGB + R_RGB  # 11-step dark-to-light rainforest granite ramp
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
# MASSIVE MOSS-DRAPED RAINFOREST GRANITE BOULDER & STEPPED LEDGE MODEL
# ---------------------------------------------------------------------------
@dataclass
class JungleBoulder:
    cx: float                 # center x in [0, 64)
    cy: float                 # center y
    rx: float                 # half-width (total width 2*rx ~ 18..32px)
    ry: float                 # half-height (total height 2*ry ~ 15..28px)
    z: float                  # protrusion depth / overhang priority
    tilt: float               # organic bedding cant (-0.22..0.22)
    ridge_x: float            # granite cleavage ridge offset (-0.26..0.24)
    ledge_y: float            # stepped mossy upper shelf plane (-0.50..-0.26)
    tone_bias: float = 0.0    # brightness shift
    moss_cap: float = 0.0     # >0 drapes thick rainforest moss over upper boulder brow
    hollow: float = 0.0       # >0 creates shaded mossy undercut hollow
    zonai_carving: bool = False  # if True, subtle weathered Zonai carved jade relief inset
    seam_shared: bool = False


def faron_boulder_field(
    x: int,
    y: int,
    boulders: list[JungleBoulder],
    seed: int,
    period_x: int = 64,
    periodic: bool = True,
) -> tuple[int, float, float, float, int, float, float]:
    """Evaluate interlocking damp moss-draped Faron rainforest granite boulders."""
    if periodic:
        d_seam = min(x, period_x - x)
        var_mix = smoothstep(2.5, 9.5, float(d_seam))

        swx = (value_noise_periodic_x(x, y, period_x, 10.2, 7.6, 5101) - 0.5) * 3.9 + (
            value_noise_periodic_x(x, y, period_x, 4.8, 3.8, 5113) - 0.5
        ) * 1.25
        swy = (value_noise_periodic_x(x, y, period_x, 11.8, 7.0, 5129) - 0.5) * 3.0 + (
            value_noise_periodic_x(x, y, period_x, 5.2, 3.6, 5147) - 0.5
        ) * 1.05

        vwx = (value_noise_periodic_x(x, y, period_x, 10.2, 7.6, seed + 17) - 0.5) * 4.1 + (
            value_noise_periodic_x(x, y, period_x, 4.8, 3.8, seed + 41) - 0.5
        ) * 1.30
        vwy = (value_noise_periodic_x(x, y, period_x, 11.8, 7.0, seed + 29) - 0.5) * 3.1 + (
            value_noise_periodic_x(x, y, period_x, 5.2, 3.6, seed + 53) - 0.5
        ) * 1.05

        wx = (1.0 - var_mix) * swx + var_mix * vwx
        wy = (1.0 - var_mix) * swy + var_mix * vwy
    else:
        d_seam = 999
        var_mix = 1.0
        wx = (value_noise_2d(x, y, 10.0, 7.4, seed + 17) - 0.5) * 3.9 + (
            value_noise_2d(x, y, 4.6, 3.6, seed + 41) - 0.5
        ) * 1.20
        wy = (value_noise_2d(x, y, 11.4, 6.8, seed + 29) - 0.5) * 2.9 + (
            value_noise_2d(x, y, 5.0, 3.5, seed + 53) - 0.5
        ) * 1.00

    best_i = 0
    best_s = -1e9
    sec_s = -1e9
    sec_i = 0

    for i, b in enumerate(boulders):
        dx = wrap_dx(x + wx, b.cx, period_x) if periodic else ((x + wx) - b.cx)
        dy = (y + wy) - b.cy

        # Stepped mossy rainforest granite block: broad mossy shoulder, heavy undercut base
        taper = 1.0 + max(-0.18, min(0.20, -dy / max(7.5, b.ry) * 0.13))
        tx = (dx + dy * b.tilt * 0.72) / taper
        ty = dy - dx * (b.tilt * 0.30)
        nx = tx / b.rx
        ny = ty / (b.ry * (0.90 if ty < 0 else 1.07))

        # Hybrid faceted granite ledge + water-weathered boulder norm (chunky & organic!)
        p_top = -ny * 1.08 + abs(nx) * 0.16
        p_bot = ny * 1.03 + abs(nx) * 0.24
        p_sides = abs(nx) * 0.97 + max(0.0, ny) * 0.15
        p_diag1 = abs(nx * 0.71 + ny * 0.75)
        p_diag2 = abs(nx * 0.69 - ny * 0.76)
        poly_d = max(p_top, p_bot, p_sides, p_diag1, p_diag2)
        l2_d = math.sqrt(nx * nx + ny * ny)
        dist = 0.66 * poly_d + 0.34 * l2_d

        score = (1.0 - dist) * 14.3 + b.z * 1.58
        if periodic and not b.seam_shared and d_seam < 7:
            score -= (1.0 - var_mix) * 7.3

        if score > best_s:
            sec_s = best_s
            sec_i = best_i
            best_s = score
            best_i = i
        elif score > sec_s:
            sec_s = score
            sec_i = i

    margin = best_s - sec_s

    # Painterly damp granite brushwork (4-7px chunky strokes, zero 1px static!)
    if periodic:
        s_gr1 = value_noise_periodic_x(x + y * 0.14, y * 1.15, period_x, 4.4, 2.8, 5171)
        s_gr2 = value_noise_periodic_x(x - y * 0.18, y, period_x, 8.0, 4.0, 5189)
        s_pit = value_noise_periodic_x(x, y, period_x, 2.8, 2.2, 5209)

        v_gr1 = value_noise_periodic_x(x + y * 0.14, y * 1.15, period_x, 4.4, 2.8, seed + 103)
        v_gr2 = value_noise_periodic_x(x - y * 0.18, y, period_x, 8.0, 4.0, seed + 137)
        v_pit = value_noise_periodic_x(x, y, period_x, 2.8, 2.2, seed + 163)

        gr1 = (1.0 - var_mix) * s_gr1 + var_mix * v_gr1
        gr2 = (1.0 - var_mix) * s_gr2 + var_mix * v_gr2
        pit = (1.0 - var_mix) * s_pit + var_mix * v_pit
    else:
        gr1 = value_noise_2d(x + y * 0.14, y * 1.15, 4.4, 2.8, seed + 103)
        gr2 = value_noise_2d(x - y * 0.18, y, 8.0, 4.0, seed + 137)
        pit = value_noise_2d(x, y, 2.8, 2.2, seed + 163)

    grain = (gr1 - 0.5) * 1.12 + (gr2 - 0.5) * 0.84
    micro = (pit - 0.5) * 0.54
    return best_i, best_s, sec_s, margin, sec_i, grain, micro


def build_shared_seam_boulders_96() -> list[JungleBoulder]:
    """4 monumental seam-straddling mossy rainforest boulders shared across face-96-a/b/c."""
    return [
        JungleBoulder(cx=1.0,  cy=19.0, rx=12.4, ry=9.0,  z=1.24, tilt=-0.09, ridge_x=-0.12, ledge_y=-0.42, moss_cap=0.55, seam_shared=True),
        JungleBoulder(cx=62.2, cy=38.0, rx=12.8, ry=10.8, z=1.38, tilt=0.12,  ridge_x=-0.15, ledge_y=-0.44, moss_cap=0.0,  seam_shared=True),
        JungleBoulder(cx=1.5,  cy=59.5, rx=12.6, ry=10.6, z=1.28, tilt=-0.09, ridge_x=-0.10, ledge_y=-0.42, moss_cap=0.50, seam_shared=True),
        JungleBoulder(cx=62.5, cy=82.0, rx=12.4, ry=14.8, z=1.15, tilt=0.09,  ridge_x=-0.14, ledge_y=-0.44, seam_shared=True),
    ]


def build_boulders_96_a() -> list[JungleBoulder]:
    """face-96-a: Moss-draped upper terrace + towering right-center rainforest monolith & weathered Zonai relief."""
    return build_shared_seam_boulders_96() + [
        JungleBoulder(cx=23.5, cy=18.5, rx=14.4, ry=9.0,  z=1.34, tilt=0.06,  ridge_x=-0.14, ledge_y=-0.44, tone_bias=0.14, moss_cap=0.75),
        JungleBoulder(cx=47.0, cy=19.0, rx=11.4, ry=8.8,  z=1.10, tilt=-0.11, ridge_x=-0.10, ledge_y=-0.40, moss_cap=0.0),
        # Recessed mossy cleft with weathered ancient Zonai carved stone relief left + huge granite monolith right-center
        JungleBoulder(cx=19.0, cy=37.5, rx=12.2, ry=10.4, z=1.04, tilt=-0.10, ridge_x=-0.08, ledge_y=-0.38, hollow=0.35, zonai_carving=True),
        JungleBoulder(cx=41.5, cy=42.5, rx=14.0, ry=15.6, z=1.54, tilt=0.07,  ridge_x=-0.16, ledge_y=-0.46, tone_bias=0.18, moss_cap=0.80),
        # Broad weathered lower-mid stepped granite shelf (bare damp stone for contrast!)
        JungleBoulder(cx=23.0, cy=59.5, rx=14.8, ry=10.4, z=1.40, tilt=0.06,  ridge_x=-0.15, ledge_y=-0.44, tone_bias=0.12, moss_cap=0.40),
        JungleBoulder(cx=49.5, cy=64.0, rx=10.6, ry=9.4,  z=1.14, tilt=-0.11, ridge_x=-0.10, ledge_y=-0.40, moss_cap=0.65),
        # Grounded rainforest gorge base pillars
        JungleBoulder(cx=19.5, cy=82.0, rx=12.8, ry=14.4, z=1.20, tilt=-0.07, ridge_x=-0.12, ledge_y=-0.44),
        JungleBoulder(cx=42.0, cy=81.5, rx=13.6, ry=15.0, z=1.30, tilt=0.08,  ridge_x=-0.15, ledge_y=-0.45),
    ]


def build_boulders_96_b() -> list[JungleBoulder]:
    """face-96-b: Overhanging west jungle boulder + diagonal stepped mossy terrace & monumental granite slab."""
    return build_shared_seam_boulders_96() + [
        JungleBoulder(cx=23.0, cy=23.5, rx=14.4, ry=13.2, z=1.48, tilt=-0.10, ridge_x=-0.15, ledge_y=-0.46, tone_bias=0.20, moss_cap=0.85),
        JungleBoulder(cx=46.5, cy=19.0, rx=12.0, ry=9.2,  z=1.14, tilt=0.09,  ridge_x=-0.10, ledge_y=-0.40, moss_cap=0.0),
        JungleBoulder(cx=43.0, cy=38.5, rx=14.4, ry=11.4, z=1.44, tilt=-0.14, ridge_x=-0.16, ledge_y=-0.44, tone_bias=0.16, moss_cap=0.60),
        JungleBoulder(cx=19.0, cy=46.5, rx=11.6, ry=10.2, z=1.04, tilt=0.12,  ridge_x=-0.08, ledge_y=-0.38, hollow=0.42),
        # Broad 32px-wide central damp granite boulder (clean monumental stonework, zero repeated stamp!)
        JungleBoulder(cx=33.0, cy=63.0, rx=16.2, ry=10.8, z=1.44, tilt=0.04,  ridge_x=-0.16, ledge_y=-0.45, tone_bias=0.14, moss_cap=0.55),
        JungleBoulder(cx=24.5, cy=82.0, rx=13.8, ry=14.2, z=1.22, tilt=0.08,  ridge_x=-0.14, ledge_y=-0.44),
        JungleBoulder(cx=47.5, cy=81.0, rx=11.2, ry=15.0, z=1.12, tilt=-0.09, ridge_x=-0.10, ledge_y=-0.42),
    ]


def build_boulders_96_c() -> list[JungleBoulder]:
    """face-96-c: Towering moss-crowned east granite bastion + recessed rainforest alcove & weathered Zonai relief."""
    return build_shared_seam_boulders_96() + [
        JungleBoulder(cx=18.5, cy=18.0, rx=11.6, ry=8.4,  z=1.12, tilt=0.09,  ridge_x=-0.11, ledge_y=-0.40, moss_cap=0.0),
        JungleBoulder(cx=42.0, cy=23.0, rx=15.0, ry=12.4, z=1.50, tilt=-0.08, ridge_x=-0.16, ledge_y=-0.46, tone_bias=0.22, moss_cap=0.85),
        JungleBoulder(cx=21.5, cy=40.0, rx=14.2, ry=12.8, z=1.46, tilt=0.06,  ridge_x=-0.15, ledge_y=-0.44, tone_bias=0.16, moss_cap=0.65),
        JungleBoulder(cx=46.5, cy=46.0, rx=11.6, ry=10.6, z=1.00, tilt=-0.12, ridge_x=-0.08, ledge_y=-0.38, hollow=0.45, zonai_carving=True),
        JungleBoulder(cx=39.0, cy=64.0, rx=15.0, ry=10.4, z=1.38, tilt=-0.07, ridge_x=-0.16, ledge_y=-0.44, tone_bias=0.12, moss_cap=0.0),
        JungleBoulder(cx=17.5, cy=66.0, rx=11.0, ry=10.6, z=1.18, tilt=0.09,  ridge_x=-0.12, ledge_y=-0.42, moss_cap=0.60),
        JungleBoulder(cx=20.0, cy=82.0, rx=12.4, ry=14.0, z=1.22, tilt=-0.07, ridge_x=-0.14, ledge_y=-0.44),
        JungleBoulder(cx=43.0, cy=81.5, rx=13.4, ry=14.6, z=1.28, tilt=0.07,  ridge_x=-0.15, ledge_y=-0.45),
    ]


def build_shared_seam_boulders_48() -> list[JungleBoulder]:
    """Seam-straddling mossy rainforest boulders for 1-tier 64x48 jungle bluffs (face-48-a/b)."""
    return [
        JungleBoulder(cx=1.0,  cy=18.0, rx=12.4, ry=8.8,  z=1.26, tilt=-0.08, ridge_x=-0.12, ledge_y=-0.42, moss_cap=0.55, seam_shared=True),
        JungleBoulder(cx=62.5, cy=36.0, rx=12.6, ry=12.6, z=1.18, tilt=0.09,  ridge_x=-0.14, ledge_y=-0.44, moss_cap=0.0,  seam_shared=True),
    ]


def build_boulders_48_a() -> list[JungleBoulder]:
    return build_shared_seam_boulders_48() + [
        JungleBoulder(cx=23.0, cy=19.0, rx=14.2, ry=9.4,  z=1.42, tilt=0.07,  ridge_x=-0.15, ledge_y=-0.44, tone_bias=0.18, moss_cap=0.75),
        JungleBoulder(cx=46.5, cy=18.5, rx=11.6, ry=8.6,  z=1.12, tilt=-0.10, ridge_x=-0.11, ledge_y=-0.40, moss_cap=0.0),
        JungleBoulder(cx=18.5, cy=36.5, rx=12.2, ry=12.4, z=1.20, tilt=-0.07, ridge_x=-0.12, ledge_y=-0.42),
        JungleBoulder(cx=40.5, cy=35.5, rx=13.8, ry=13.0, z=1.34, tilt=0.08,  ridge_x=-0.15, ledge_y=-0.44, tone_bias=0.10, moss_cap=0.55),
    ]


def build_boulders_48_b() -> list[JungleBoulder]:
    return build_shared_seam_boulders_48() + [
        JungleBoulder(cx=20.0, cy=18.5, rx=11.6, ry=9.0,  z=1.10, tilt=-0.11, ridge_x=-0.10, ledge_y=-0.40, hollow=0.36, moss_cap=0.0),
        JungleBoulder(cx=42.5, cy=19.5, rx=14.4, ry=9.6,  z=1.46, tilt=-0.06, ridge_x=-0.16, ledge_y=-0.45, tone_bias=0.20, moss_cap=0.80),
        JungleBoulder(cx=26.5, cy=36.0, rx=14.4, ry=12.8, z=1.36, tilt=0.07,  ridge_x=-0.15, ledge_y=-0.44, tone_bias=0.12, moss_cap=0.50, zonai_carving=True),
        JungleBoulder(cx=48.5, cy=37.0, rx=10.4, ry=12.0, z=1.08, tilt=-0.09, ridge_x=-0.10, ledge_y=-0.40),
    ]


# ---------------------------------------------------------------------------
# LUSH TROPICAL FARON JUNGLE CANOPY OVERHANG LIP (y=0..10)
# ---------------------------------------------------------------------------
# Overlapping plump tropical foliage clusters (13-20px wide, billowing fronds, ZERO straight grass teeth!)
# Seam clusters at (-6..10) and (58..74) are 100% identical across variants A/B/C!
CANOPY_CLUSTERS_A = [
    (-6, 10, 9.2, 1),   # seam-spanning lush tropical fern bush (matches 58..74 mod 64)
    (7,  23, 8.0, 0),   # broad sunlit lime-fern overhang shelf
    (20, 35, 9.8, 2),   # deep drooping emerald canopy bough
    (32, 48, 8.2, 0),   # wide tropical foliage cluster
    (45, 60, 9.4, 2),   # plump hanging fern cluster
    (58, 74, 9.2, 1),   # seam partner
]

CANOPY_CLUSTERS_B = [
    (-6, 10, 9.2, 1),   # identical seam!
    (7,  21, 9.6, 2),   # bold overhanging left-center fern canopy
    (18, 36, 7.9, 0),   # sweeping mid canopy scallop
    (33, 49, 9.5, 2),   # plump central-right jungle leaf cluster
    (46, 60, 8.1, 0),   # tucked emerald shrub lobe
    (58, 74, 9.2, 1),   # identical seam!
]

CANOPY_CLUSTERS_C = [
    (-6, 10, 9.2, 1),   # identical seam!
    (7,  25, 8.3, 0),   # wide sunlit tropical leaf shelf
    (22, 39, 9.9, 2),   # massive central drooping jungle canopy bough
    (36, 51, 8.0, 0),   # tucked emerald fern nook
    (48, 60, 9.0, 1),   # overhanging east leaf cluster
    (58, 74, 9.2, 1),   # identical seam!
]


def eval_jungle_canopy_lip(
    x: int, variant: int, seed: int, max_lip: float = 9.8
) -> tuple[int, float, int]:
    """Evaluate billowing overlapping tropical jungle foliage clusters along x."""
    clusters = (
        CANOPY_CLUSTERS_A if variant == 0
        else (CANOPY_CLUSTERS_B if variant == 1 else CANOPY_CLUSTERS_C)
    )
    xm = x % 64
    best_d = -1e9
    best_u = 0.5
    best_idx = 0

    for idx, (x0, x1, depth, prio) in enumerate(clusters):
        d_scaled = min(max_lip, depth)
        for xt in (xm, xm + 64, xm - 64):
            if x0 <= xt <= x1:
                u = (xt - x0) / max(1.0, float(x1 - x0))
                # Plump billowing rainforest leaf cluster silhouette with soft dual-frond sub-lobes!
                main_dome = math.sin(math.pi * max(0.0, min(1.0, u ** 0.85))) ** 0.72
                sub_frond = 0.14 * math.sin(3.0 * math.pi * u) * math.sin(math.pi * u)
                d = 5.4 + (d_scaled - 5.4) * max(0.0, main_dome + sub_frond) + prio * 0.08
                if d > best_d:
                    best_d = d
                    best_u = u
                    best_idx = idx

    d_seam = min(xm, 64 - xm)
    j_seed = 5303 if d_seam < 10 else seed
    # Soft 2-3px wide leafy frond scallop (never 1px comb teeth!)
    leaf_notch = (hash2((xm // 2) % 32, best_idx, j_seed) - 0.48) * 0.85
    lip_y = int(round(max(5.0, min(max_lip, best_d + leaf_notch))))
    return lip_y, best_u, best_idx


def paint_jungle_canopy_lip(
    img: np.ndarray, variant: int, seed: int, max_lip: float = 9.8
) -> None:
    """Paint lush Faron tropical jungle canopy overhang lip + 2-3px cool-forest-violet cast shadow."""
    H, W, _ = img.shape
    lips = [eval_jungle_canopy_lip(x, variant=variant, seed=seed, max_lip=max_lip) for x in range(W)]

    for x in range(W):
        lip_y, u, c_idx = lips[x]
        lip_rt = lips[(x + 1) % W][0]
        idx_rt = lips[(x + 1) % W][2]
        idx_lt = lips[(x - 1) % W][2]

        d_seam = min(x, 64 - x)
        f_seed = 5413 if d_seam < 10 else (seed + 317)
        sun_wave = value_noise_periodic_x(x, 1.5, 64, 11.5, 4.0, f_seed)
        leaf_tex = value_noise_periodic_x(x, 4.5, 64, 4.2, 2.8, f_seed + 41)

        for y in range(0, lip_y + 1):
            cl_n = hash2((x // 2) % 32, y, f_seed + 79)
            # Normalized vertical position inside foliage cluster
            vy = y / max(1.0, float(lip_y))
            # Soft spherical cluster lighting: bright sunlit lime-fern on upper-left of each foliage bunch!
            cluster_lit = (
                (1.0 - vy) * 0.62
                + (1.0 - max(0.0, u - 0.25)) * 0.34
                + sun_wave * 0.28
                + (leaf_tex - 0.5) * 0.34
                + (cl_n - 0.5) * 0.14
            )

            # Deep leafy pocket shadow right at cluster overlap seams
            at_cleft = (idx_rt != c_idx and u > 0.84 and y >= 2) or (idx_lt != c_idx and u < 0.08 and y >= 3)

            if y == lip_y:
                # Underside of drooping tropical canopy fronds (deep emerald C0..C1)
                if u > 0.68 or lip_rt < lip_y or at_cleft:
                    col = C_RGB[0]
                elif cluster_lit > 0.48:
                    col = C_RGB[2] if cl_n > 0.55 else C_RGB[1]
                else:
                    col = C_RGB[1] if cl_n > 0.40 else C_RGB[0]
            elif y == lip_y - 1:
                if at_cleft or u > 0.82:
                    col = C_RGB[0]
                elif cluster_lit > 0.60 and u < 0.60:
                    col = C_RGB[3] if cl_n > 0.42 else C_RGB[2]
                elif cluster_lit > 0.42:
                    col = C_RGB[2] if cl_n > 0.36 else C_RGB[1]
                else:
                    col = C_RGB[1]
            elif y <= 2:
                # Sun-dappled lush tropical lime-fern canopy crown (C3..C5)
                if y == 0:
                    col = C_RGB[5] if cluster_lit > 0.90 else (C_RGB[4] if cluster_lit > 0.68 else C_RGB[3])
                elif y == 1:
                    col = C_RGB[5] if (cluster_lit > 0.84 and u < 0.62) else (C_RGB[4] if cluster_lit > 0.60 else C_RGB[3])
                else:
                    if at_cleft:
                        col = C_RGB[1]
                    elif cluster_lit > 0.82 and u < 0.58:
                        col = C_RGB[5]
                    elif cluster_lit > 0.62:
                        col = C_RGB[4]
                    elif cluster_lit > 0.44:
                        col = C_RGB[3]
                    else:
                        col = C_RGB[2]
            else:
                # Billowing mid-body of hanging emerald & lime-fern clusters (y = 3 .. lip_y-2)
                if at_cleft:
                    col = C_RGB[0] if y >= 5 else C_RGB[1]
                elif cluster_lit > 0.78 and y <= 4 and u < 0.55:
                    col = C_RGB[4]
                elif cluster_lit > 0.58:
                    col = C_RGB[3] if (leaf_tex > 0.42 or y <= 4) else C_RGB[2]
                elif cluster_lit > 0.40:
                    col = C_RGB[2] if cl_n > 0.32 else C_RGB[1]
                else:
                    col = C_RGB[1] if y < lip_y - 1 else C_RGB[0]

            img[y, x] = col

        # Bold 2-3px deep cool-forest-violet cast shadow beneath jungle canopy overhang!
        if lip_y + 1 < H:
            img[lip_y + 1, x] = V_RGB[0]
        if lip_y + 2 < H:
            img[lip_y + 2, x] = V_RGB[0] if (u > 0.40 or lip_y >= 8) else V_RGB[1]
        if lip_y + 3 < H and (lip_y >= 8 or u > 0.45):
            img[lip_y + 3, x] = V_RGB[1] if u > 0.55 else V_RGB[2]


# ---------------------------------------------------------------------------
# TROPICAL FERN TUFTS TUCKED INTO CLIFF SHELVES
# ---------------------------------------------------------------------------
def paint_tropical_fern_tuft(
    img: np.ndarray, b_idx: np.ndarray, cx: int, target_y: int, width: int, seed: int
) -> None:
    """Paint a lush arching tropical jungle fern rosette tucked cleanly onto a cliff shelf."""
    H, W, _ = img.shape
    half = width // 2

    raw_ys: list[int] = []
    for dx in range(-half, width - half):
        px = (cx + dx) % W
        found_y = target_y
        for py in range(max(14, target_y - 4), min(H - 12, target_y + 5)):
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

        # Multi-frond arching tropical fern cluster (plump center + sweeping arching side fronds)
        cd = abs(u - 0.5) * 2.0
        if i == 0 or i == width - 1:
            top_h = 1
            droop = 1  # outer fern frond tips droop 1px over the granite ledge!
        elif cd < 0.28:
            top_h = 3
            droop = 0
        elif cd < 0.65:
            top_h = 2
            droop = 0
        else:
            top_h = 2
            droop = 1

        for dy in range(-top_h, 1 + droop):
            py = sy + dy
            if not (12 <= py < H - 10):
                continue
            if dy == -top_h:
                col = C_RGB[5] if (u < 0.50 and top_h >= 2) else (C_RGB[4] if u < 0.72 else C_RGB[3])
            elif dy == -top_h + 1 and top_h >= 2:
                col = C_RGB[4] if u < 0.45 else C_RGB[3]
            elif dy <= 0:
                col = C_RGB[2] if u < 0.58 else C_RGB[1]
            else:
                col = C_RGB[1] if u < 0.50 else C_RGB[0]
            img[py, px] = col

        # Crisp cool-forest-violet shadow directly under fern rosette
        sh_y = sy + 1 + droop
        if 13 <= sh_y < H - 9:
            img[sh_y, px] = V_RGB[0] if 0.20 <= u <= 0.80 else V_RGB[1]


# ---------------------------------------------------------------------------
# CORE FARON MOSS-DRAPED GRANITE & ZONAI CARVED MOTIF SHADING ENGINE
# ---------------------------------------------------------------------------
def shade_faron_rock_pixel(
    x: int,
    y: int,
    W: int,
    H: int,
    boulders: list[JungleBoulder],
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
    """Compute locked Faron rainforest granite (V0..V3, R0..R6) + moss drapes (C0..C4) + Zonai jade carvings (J0..J3)."""
    bi = int(b_idx[y, x])
    b = boulders[bi]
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
        toe_s = foot_start + 1.5 * math.sin(2.0 * math.pi * x / W * 2.0 + 0.5)
        toe_v = foot_start - 0.2 + 1.8 * math.cos(2.0 * math.pi * x / W * 3.0 + seed * 0.1)
        toe_y = (1.0 - var_mix) * toe_s + var_mix * toe_v
    else:
        toe_y = foot_start + 1.4 * math.sin(x * 0.22 + seed * 0.1)
    base_depth = max(0.0, (y - toe_y) / max(1.0, foot_span))

    # 1. Deep cool-forest-violet crevices & boulder fissures (never #000000!)
    fissure_thresh = 1.05
    if dy > 0.24:
        fissure_thresh = 1.46
    elif dx > 0.36:
        fissure_thresh = 1.24

    if margin < fissure_thresh:
        if margin < 0.62 or base_depth > 0.42:
            return V_RGB[0] if (margin < 0.32 or base_depth > 0.68) else V_RGB[1]
        elif margin < 1.00:
            return V_RGB[1] if (dy > -0.14 or dx > 0.10 or base_depth > 0.18) else V_RGB[2]
        else:
            return V_RGB[2] if (dy > 0.10 or dx > 0.20 or base_depth > 0.12) else V_RGB[3]

    # 2. Overhang cast shadow from upper granite boulder onto lower shelf
    overhang_shadow = 0
    if bi_up1 != bi and boulders[bi_up1].z >= b.z - 0.04:
        overhang_shadow = 3
    elif bi_up2 != bi and boulders[bi_up2].z > b.z + 0.02:
        overhang_shadow = 2
    elif bi_up3 != bi and boulders[bi_up3].z > b.z + 0.14:
        overhang_shadow = 1

    protruding_brow = (
        (bi_up1 != bi or bi_up2 != bi)
        and b.z > boulders[bi_up2].z + 0.04
        and overhang_shadow == 0
    )

    if overhang_shadow == 3:
        return V_RGB[0] if (base_depth > 0.28 or dx > 0.08) else V_RGB[1]
    if overhang_shadow == 2:
        return V_RGB[1] if (dx > 0.12 or base_depth > 0.22) else V_RGB[2]
    if overhang_shadow == 1 and base_depth < 0.45:
        return V_RGB[2] if dx > 0.24 else V_RGB[3]

    # 3. Damp rainforest moss draped asymmetrically over protruding upper boulder shoulders!
    if b.moss_cap > 0.25 and base_depth < 0.10 and 12 <= y <= H - 15:
        # Asymmetric organic cascading moss curtain (deeper on one shoulder, tapering naturally to bare granite!)
        moss_bias = 0.28 if (int(b.cx) % 2 == 0) else -0.22
        moss_span = max(0.0, 1.0 - ((dx - moss_bias) / 0.72) ** 2)
        moss_wave = math.sin(dx * 6.0 + b.cx * 0.55) * 0.11 + grain * 0.10
        moss_bot = b.ledge_y - 0.12 + 0.34 * b.moss_cap * moss_span + moss_wave
        if moss_span > 0.14 and dy < moss_bot and margin > 1.30:
            # Organic moss blanket: sunlit lime-emerald brow on left, deep forest emerald on right/underside
            m_lit = (moss_bot - dy) * 2.7 - max(0.0, dx - 0.08) * 1.45 + global_bias * 0.55 + grain * 0.45
            if dy > moss_bot - 0.08:
                return C_RGB[0] if dx > 0.08 else C_RGB[1]
            elif m_lit > 0.88:
                return C_RGB[4]
            elif m_lit > 0.54:
                return C_RGB[3]
            elif m_lit > 0.24:
                return C_RGB[2]
            else:
                return C_RGB[1]

    # 4. Subtle weathered Ancient Zonai carved jade-emerald geometric stone relief tucked into cliff shelf!
    if b.zonai_carving and base_depth < 0.12 and margin > 1.8 and (not periodic or 10 <= x <= W - 11):
        # Local integer pixel coordinates relative to boulder center
        lx = int(round((wrap_dx(x, b.cx, W) if periodic else (x - b.cx))))
        ly = int(round(y - b.cy))
        # Ancient weathered 11x5 stepped Zonai carved frieze band (subtle patina, half-eroded stone!)
        if -5 <= lx <= 5 and -2 <= ly <= 2:
            ax, ay = abs(lx), abs(ly)
            # Top/bottom horizontal carved stone groove framing the ancient frieze
            if ay == 2:
                if ly == -2:
                    return V_RGB[1] if ax <= 4 else R_RGB[0]
                return R_RGB[4] if (ax <= 4 and global_bias >= -0.2) else R_RGB[2]
            # Ancient Zonai interlocking stepped meander / spiral carved into weathered granite
            is_groove = (
                (ay == 1 and lx in (-4, -3, -2, 0, 2, 3, 4))
                or (ly == 0 and lx in (-4, -1, 0, 1, 4))
            )
            if is_groove:
                # Subtle ancient weathered jade-emerald patina sitting deep in the carved stone channels
                if ly == 0 and abs(lx) <= 1:
                    return J_RGB[2] if lx == 0 else J_RGB[1]
                elif lx in (-3, 3) and ly == -1:
                    return J_RGB[1]
                elif lx in (-2, 2) and ly == 1:
                    return J_RGB[0]
                else:
                    return V_RGB[2]  # eroded dark stone channel
            else:
                # Raised carved granite fretwork stone (weathered olive-grey, seamlessly integrated!)
                return R_RGB[3] if (ly <= 0 and lx <= 1) else R_RGB[1]

    # 5. Stepped mossy granite planes + cleaved vertical arris
    ridge_curve = b.ridge_x + 0.13 * math.sin(dy * 2.3 + b.cx * 0.17) - dy * b.tilt * 0.36
    ledge_curve = b.ledge_y + 0.08 * math.cos(dx * 2.4 + b.cy * 0.15) + dx * 0.10

    bed_phase = (y * 0.36) + dx * (0.62 + b.tilt * 1.1) + b.cx * 0.19
    granite_vein = (
        math.sin(bed_phase) * 0.56
        + math.sin(bed_phase * 2.05 + dx * 0.85) * 0.28
    )

    if dy < ledge_curve:
        shelf_t = (ledge_curve - dy) / max(0.20, abs(ledge_curve + 0.95))
        shade = 5.05 + shelf_t * 1.18 - max(0.0, dx - 0.20) * 1.32 + granite_vein * 0.42
    elif dx < ridge_curve:
        shade = 4.20 - (dy - ledge_curve) * 1.40 - (ridge_curve - dx) * 0.28 + granite_vein * 0.78
    else:
        flank_t = (dx - ridge_curve) / max(0.35, 1.0 - ridge_curve)
        shade = 3.22 - flank_t * 2.18 - max(0.0, dy) * 1.48 + granite_vein * 0.72

    # Shaded mossy concave hollow in recessed boulders
    if b.hollow > 0.1:
        hol_d = math.sqrt((dx * 1.12) ** 2 + ((dy - 0.04) * 1.32) ** 2)
        if hol_d < 0.70:
            shade -= b.hollow * (1.0 - hol_d / 0.70) * 2.55

    # Sunlit vertical granite cleavage arris
    if abs(dx - ridge_curve) < 0.10 and ledge_curve <= dy < 0.40 and base_depth < 0.15:
        shade += 0.65

    # Internal stepped terrace ledge inside monumental jungle granite boulders
    step_line = dy - 0.04 + 0.08 * math.sin(dx * 2.9 + b.cx) + dx * (b.tilt * 0.38)
    if -0.07 < step_line < 0.02 and -0.58 < dx < 0.50 and b.ry >= 10.0 and base_depth < 0.15:
        shade -= 1.25
    elif 0.02 <= step_line < 0.12 and -0.56 < dx < 0.46 and b.ry >= 10.0 and base_depth < 0.15:
        shade += 0.88

    shade += b.tone_bias * 1.22 + global_bias + grain * 1.05 + micro * 0.44

    # Rim bevels & deep undercuts at boulder boundaries
    if protruding_brow and dy < -0.24:
        shade = max(shade, 5.35 + global_bias + grain * 0.55 + micro * 0.25)
    if bi_lt1 != bi and margin < 2.1 and dx < -0.05 and base_depth < 0.20:
        shade += 0.68
    if (bi_dn1 != bi or bi_dn2 != bi) and dy > 0.32:
        shade = min(shade, 0.78 + global_bias * 0.5 + grain * 0.38)
    if bi_rt1 != bi and margin < 1.9 and dx > 0.22:
        shade = min(shade, 0.96 + global_bias * 0.5 + grain * 0.34)

    # Grounded rainforest canyon foot plunging into cool forest-violet (#243038 -> #181f2c -> #0e101c)
    if base_depth > 0.0:
        shade = shade * max(0.0, 1.0 - base_depth * 0.90) - base_depth * 4.85

    if shade < -0.78:
        return V_RGB[0]
    elif shade < -0.05:
        return V_RGB[1]
    elif shade < 0.28:
        return V_RGB[2]
    elif shade < 0.62:
        return V_RGB[3]
    else:
        ri = int(round(max(0.0, min(6.0, shade - 0.56))))
        return R_RGB[ri]


def render_face_panel(
    W: int,
    H: int,
    boulders: list[JungleBoulder],
    fern_specs: list[tuple[int, int, int]],
    variant: int,
    seed: int,
) -> np.ndarray:
    """Render an opaque 64x96 or 64x48 horizontally seamless Faron jungle cliff face panel."""
    rgba = np.zeros((H, W, 4), dtype=np.uint8)
    rgb = np.zeros((H, W, 3), dtype=np.uint8)

    b_idx = np.zeros((H, W), dtype=np.int32)
    b_margin = np.zeros((H, W), dtype=np.float32)
    b_grain = np.zeros((H, W), dtype=np.float32)
    b_micro = np.zeros((H, W), dtype=np.float32)

    for y in range(H):
        for x in range(W):
            bi, _, _, margin, _, gr, mc = faron_boulder_field(
                x, y, boulders, seed, period_x=W, periodic=True
            )
            b_idx[y, x] = bi
            b_margin[y, x] = margin
            b_grain[y, x] = gr
            b_micro[y, x] = mc

    foot_start = 82.0 if H == 96 else 36.8
    foot_span = 11.6 if H == 96 else 9.6

    for y in range(H):
        for x in range(W):
            rgb[y, x] = shade_faron_rock_pixel(
                x, y, W, H, boulders, b_idx, b_margin, b_grain, b_micro,
                foot_start=foot_start, foot_span=foot_span, seed=seed, periodic=True,
            )

    paint_jungle_canopy_lip(rgb, variant=variant, seed=seed, max_lip=9.6 if H == 96 else 8.2)

    for idx, (fx, fy, fw) in enumerate(fern_specs):
        paint_tropical_fern_tuft(rgb, b_idx, fx, fy, fw, seed + idx * 59)

    rgba[:, :, :3] = rgb
    rgba[:, :, 3] = 255
    return rgba


# ---------------------------------------------------------------------------
# LOBE (64x96 RGBA) & LOBE-96 (64x128 RGBA) — STRICT TRANSPARENT TOP CAP!
# ---------------------------------------------------------------------------
def render_lobe_piece(H: int, rock_span: int, seed: int) -> np.ndarray:
    """Render lobe.png (64x96, rock_span=62) or lobe-96.png (64x128, rock_span=96).

    CRITICAL ENGINE CONTRACT:
      - Semi-circular top plateau cap ABOVE the curved canopy rim `rim_top[x]`
        is strictly TRANSPARENT (alpha = 0, arr[0:3,:,3] == 0) so `sheerPaint.ts`
        `lobeEdge()` detects the exact curved rim!
      - Sunlit west-curving promontory (x=0..31), shaded east-curving flank (x=32..63).
    """
    W = 64
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    # Curved U-shaped jungle promontory rim: outer wings at y=5..6 curving down to y=25 at center
    rim_top: list[int] = []
    for x in range(W):
        nx = (x - 31.5) / 31.5
        arc = math.sqrt(max(0.0, 1.0 - nx * nx * 0.92))
        swell = math.sin(x * 0.34 + seed * 0.1) * 0.70
        ry = int(round(5.0 + 20.0 * arc + swell))
        rim_top.append(max(4, min(26, ry)))

    boulders: list[JungleBoulder] = []
    n_tiers = 4 if rock_span <= 66 else 5
    for tier in range(n_tiers):
        ty_base = 22.0 + tier * (rock_span / float(n_tiers))
        if tier % 2 == 0:
            boulders.extend([
                JungleBoulder(cx=12.5, cy=ty_base - 2.5, rx=14.0, ry=9.8,  z=1.36, tilt=0.18,  ridge_x=0.04,  ledge_y=-0.42, tone_bias=0.22, moss_cap=0.70 if tier == 0 else 0.0),
                JungleBoulder(cx=32.0, cy=ty_base + 2.0, rx=14.6, ry=10.6, z=1.48, tilt=-0.04, ridge_x=-0.14, ledge_y=-0.44, tone_bias=0.08, moss_cap=0.65 if tier != 0 else 0.0),
                JungleBoulder(cx=51.5, cy=ty_base - 2.5, rx=14.0, ry=9.8,  z=1.20, tilt=-0.20, ridge_x=-0.28, ledge_y=-0.40, tone_bias=-0.28, moss_cap=0.45 if tier == 0 else 0.0),
            ])
        else:
            boulders.extend([
                JungleBoulder(cx=7.5,  cy=ty_base - 4.0, rx=10.4, ry=9.2,  z=1.24, tilt=0.22,  ridge_x=0.06,  ledge_y=-0.40, tone_bias=0.24, moss_cap=0.55),
                JungleBoulder(cx=23.5, cy=ty_base + 1.0, rx=13.4, ry=10.4, z=1.46, tilt=0.08,  ridge_x=-0.10, ledge_y=-0.44, tone_bias=0.16, moss_cap=0.70 if tier == 1 else 0.0),
                JungleBoulder(cx=41.5, cy=ty_base + 1.5, rx=13.4, ry=10.4, z=1.36, tilt=-0.10, ridge_x=-0.22, ledge_y=-0.42, tone_bias=-0.14, moss_cap=0.45 if tier == 3 else 0.0),
                JungleBoulder(cx=56.5, cy=ty_base - 4.0, rx=10.4, ry=9.2,  z=1.14, tilt=-0.22, ridge_x=-0.30, ledge_y=-0.38, tone_bias=-0.32, moss_cap=0.0),
            ])

    b_idx = np.zeros((H, W), dtype=np.int32)
    b_margin = np.zeros((H, W), dtype=np.float32)
    b_grain = np.zeros((H, W), dtype=np.float32)
    b_micro = np.zeros((H, W), dtype=np.float32)

    for y in range(H):
        for x in range(W):
            bi, _, _, margin, _, gr, mc = faron_boulder_field(
                x, y, boulders, seed, period_x=W, periodic=False
            )
            b_idx[y, x] = bi
            b_margin[y, x] = margin
            b_grain[y, x] = gr
            b_micro[y, x] = mc

    for x in range(W):
        y0 = rim_top[x]
        nx = (x - 31.5) / 31.5
        taper_cut = int(round(max(0.0, (abs(nx) - 0.86) * 24.0)))
        y1 = min(H, y0 + rock_span - taper_cut)
        if y1 <= y0 + 8:
            continue

        # Cylindrical wrap lighting: sunlit west promontory left, cool deep rainforest shade right
        turn_bias = -1.16 * nx - 0.36 * max(0.0, nx)
        # Billowing organic canopy overhang height along curved rim
        cluster_wave = math.sin(x * 0.42 + 0.6) * 1.15
        lip_h = int(round((7.2 if abs(nx) < 0.78 else 5.8) + cluster_wave))
        lip_h = max(5, min(9, lip_h))

        for y in range(y0, y1):
            rel_y = y - y0
            foot_d = max(0.0, (rel_y - (rock_span - 13.8)) / 12.6)

            if rel_y < lip_h:
                cl = hash2(x // 2, rel_y, seed + 97)
                vy = rel_y / max(1.0, float(lip_h - 1))
                # Plump tropical foliage cluster light across curved jungle rim
                lit = (1.0 - vy) * 0.70 - nx * 0.38 + (cl - 0.5) * 0.22
                if rel_y == 0:
                    col = C_RGB[5] if nx < 0.08 else (C_RGB[4] if nx < 0.52 else C_RGB[2])
                elif rel_y <= 2:
                    if nx < -0.10:
                        col = C_RGB[5] if (lit > 0.72 and rel_y == 1) else (C_RGB[4] if lit > 0.48 else C_RGB[3])
                    elif nx < 0.38:
                        col = C_RGB[4] if lit > 0.54 else C_RGB[3]
                    else:
                        col = C_RGB[2] if lit > 0.28 else C_RGB[1]
                elif rel_y < lip_h - 1:
                    col = C_RGB[3] if (nx < -0.10 and lit > 0.36) else (C_RGB[2] if nx < 0.36 else C_RGB[1])
                else:
                    col = C_RGB[1] if nx < 0.12 else C_RGB[0]
            elif rel_y < lip_h + 2:
                col = V_RGB[0] if (rel_y == lip_h or nx > 0.14) else V_RGB[1]
            else:
                col = shade_faron_rock_pixel(
                    x, y, W, H, boulders, b_idx, b_margin, b_grain, b_micro,
                    foot_start=y0 + rock_span - 13.8,
                    foot_span=12.6,
                    seed=seed,
                    periodic=False,
                    global_bias=turn_bias,
                )
                if foot_d > 0.72:
                    col = V_RGB[0] if foot_d > 0.86 else V_RGB[1]

            rgba[y, x, :3] = col
            rgba[y, x, 3] = 255

    return rgba


# ---------------------------------------------------------------------------
# CORNER (64x96 RGBA) — 45° MOSS-DRAPED RAINFOREST GRANITE BLUFF CORNER
# ---------------------------------------------------------------------------
def render_corner_piece(seed: int = 5509) -> np.ndarray:
    """Render corner.png (64x96 RGBA): 45° moss-draped Faron jungle cliff bluff corner."""
    W, H = 64, 96
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    boulders = [
        JungleBoulder(cx=20.0, cy=21.5, rx=16.8, ry=10.0, z=1.48, tilt=0.20,  ridge_x=0.30,  ledge_y=-0.42, tone_bias=0.22, moss_cap=0.80),
        JungleBoulder(cx=48.0, cy=19.5, rx=14.6, ry=9.4,  z=1.22, tilt=-0.22, ridge_x=-0.26, ledge_y=-0.38, tone_bias=-0.28, moss_cap=0.50),
        JungleBoulder(cx=13.5, cy=41.5, rx=12.8, ry=10.8, z=1.34, tilt=0.22,  ridge_x=0.10,  ledge_y=-0.40, tone_bias=0.24, moss_cap=0.70),
        JungleBoulder(cx=34.0, cy=42.5, rx=14.4, ry=11.8, z=1.56, tilt=-0.06, ridge_x=-0.10, ledge_y=-0.44, tone_bias=0.10, moss_cap=0.75, zonai_carving=True),
        JungleBoulder(cx=53.5, cy=40.5, rx=11.4, ry=10.4, z=1.16, tilt=-0.24, ridge_x=-0.28, ledge_y=-0.38, tone_bias=-0.34, moss_cap=0.40),
        JungleBoulder(cx=22.0, cy=63.0, rx=16.0, ry=11.0, z=1.50, tilt=0.16,  ridge_x=0.26,  ledge_y=-0.42, tone_bias=0.18, moss_cap=0.65),
        JungleBoulder(cx=47.5, cy=61.5, rx=14.8, ry=10.8, z=1.26, tilt=-0.22, ridge_x=-0.26, ledge_y=-0.40, tone_bias=-0.32, moss_cap=0.40),
        JungleBoulder(cx=18.5, cy=82.5, rx=14.2, ry=13.4, z=1.24, tilt=0.15,  ridge_x=0.08,  ledge_y=-0.40),
        JungleBoulder(cx=35.5, cy=83.5, rx=13.0, ry=13.8, z=1.38, tilt=-0.05, ridge_x=-0.10, ledge_y=-0.42),
        JungleBoulder(cx=51.0, cy=81.0, rx=12.4, ry=13.0, z=1.12, tilt=-0.18, ridge_x=-0.26, ledge_y=-0.38, tone_bias=-0.36),
    ]

    b_idx = np.zeros((H, W), dtype=np.int32)
    b_margin = np.zeros((H, W), dtype=np.float32)
    b_grain = np.zeros((H, W), dtype=np.float32)
    b_micro = np.zeros((H, W), dtype=np.float32)

    for y in range(H):
        for x in range(W):
            bi, _, _, margin, _, gr, mc = faron_boulder_field(
                x, y, boulders, seed, period_x=W, periodic=False
            )
            b_idx[y, x] = bi
            b_margin[y, x] = margin
            b_grain[y, x] = gr
            b_micro[y, x] = mc

    for x in range(W):
        dx_c = abs(x - 31.5)
        chamfer = max(0.0, dx_c - 6.0) * 0.45
        swell = int(round(math.sin(x * 0.34 + 0.8) * 0.9))
        y_top = max(3, int(round(16.5 - chamfer)) + swell)
        y_bot = min(H, int(round(95.0 - chamfer * 0.80)) + swell)

        x_trim = 2 if (x in (0, 63) and hash2(x, 19, seed) > 0.35) else 0
        is_east = x >= 33
        bias = 0.24 if x < 29 else (-0.54 if x > 35 else (0.24 - (x - 29) * 0.13))
        lip_h = 7 if abs(x - 31.5) < 22 else 6

        for y in range(y_top + x_trim, y_bot - x_trim):
            rel_y = y - y_top
            if rel_y < lip_h:
                cl = hash2(x // 2, rel_y, seed + 43)
                if rel_y == 0:
                    col = C_RGB[5] if not is_east else C_RGB[3]
                elif rel_y <= 2:
                    col = (C_RGB[4] if cl > 0.35 else C_RGB[3]) if not is_east else (C_RGB[2] if cl > 0.40 else C_RGB[1])
                elif rel_y < lip_h - 1:
                    col = C_RGB[3] if (not is_east and cl > 0.45) else (C_RGB[2] if not is_east else C_RGB[1])
                else:
                    col = C_RGB[1] if not is_east else C_RGB[0]
            elif rel_y < lip_h + 2:
                col = V_RGB[0] if (rel_y == lip_h or is_east) else V_RGB[1]
            else:
                col = shade_faron_rock_pixel(
                    x, y, W, H, boulders, b_idx, b_margin, b_grain, b_micro,
                    foot_start=y_bot - 12.2,
                    foot_span=11.6,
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
def render_side_piece(face_ref: np.ndarray, seed: int = 5613) -> np.ndarray:
    """Render side.png (32x96 RGBA): x=0..15 sunlit west flank, x=16..31 shaded east flank."""
    W, H = 32, 96
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    rock_index = {c: i for i, c in enumerate(ROCK11_RGB)}
    canopy_index = {c: i for i, c in enumerate(C_RGB)}
    jade_index = {c: i for i, c in enumerate(J_RGB)}

    def shift_col(c: tuple[int, int, int], step: int) -> tuple[int, int, int]:
        if c in rock_index:
            return ROCK11_RGB[max(0, min(len(ROCK11_RGB) - 1, rock_index[c] + step))]
        if c in canopy_index:
            return C_RGB[max(0, min(len(C_RGB) - 1, canopy_index[c] + (1 if step > 0 else -1 if step < 0 else 0)))]
        if c in jade_index:
            return J_RGB[max(0, min(len(J_RGB) - 1, jade_index[c] + (1 if step > 0 else -1 if step < 0 else 0)))]
        return c

    for y in range(H):
        w_jut = 0 if (value_noise_2d(1.0, y, 5.0, 9.5, seed) >= 0.30) else 1
        e_jut = 0 if (value_noise_2d(29.0, y, 5.0, 9.5, seed + 37) >= 0.30) else 1

        # West sunlit flank (x = w_jut .. 15)
        for x in range(w_jut, 16):
            src_x = (x + 14) % 64
            base_c = tuple(int(v) for v in face_ref[y, src_x, :3])
            if x == w_jut:
                c = V_RGB[1] if y > 80 else (C_RGB[3] if y <= 7 else R_RGB[1])
            elif x == w_jut + 1 and 9 < y < 80:
                c = shift_col(base_c, +2)
            else:
                c = shift_col(base_c, +1)
            rgba[y, x, :3] = c
            rgba[y, x, 3] = 255

        # East shaded flank (x = 16 .. 31 - e_jut)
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
# RIM (48x16 RGBA) — 0..15 NORTH, 16..31 WEST, 32..47 EAST JUNGLE CANOPY RIM
# ---------------------------------------------------------------------------
def render_rim_piece(seed: int = 5719) -> np.ndarray:
    """Render rim.png (48x16 RGBA): 0..15 north, 16..31 west, 32..47 east tropical foliage rim."""
    W, H = 48, 16
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    # 1) North lush canopy foliage rim (x=0..15, y=0 outer cliff lip, fading inward)
    for x in range(16):
        wave = value_noise_periodic_x(x, 1.0, 16, 4.5, 4.0, seed)
        reach = 5 + int(round(wave * 2.4))
        for y in range(reach):
            if y == 0:
                col = C_RGB[0] if wave < 0.36 else C_RGB[1]
            elif y == 1:
                col = C_RGB[4] if wave > 0.42 else C_RGB[3]
            elif y == 2:
                col = C_RGB[5] if (wave > 0.56 and (x % 5 in (1, 2, 3))) else C_RGB[4]
            elif y == 3:
                col = C_RGB[3] if wave > 0.38 else C_RGB[2]
            else:
                if hash2(x // 2, y, seed + 13) < 0.35 and y == reach - 1:
                    continue
                col = C_RGB[2] if y == 4 else C_RGB[3]
            rgba[y, x, :3] = col
            rgba[y, x, 3] = 255

    # 2) West sunlit canopy foliage rim (x=16..31, dx=x-16=0 outer west edge)
    for y in range(16):
        wave = value_noise_periodic_x(y, 2.0, 16, 4.5, 4.0, seed + 29)
        reach = 5 + int(round(wave * 2.4))
        for dx in range(reach):
            x = 16 + dx
            if dx == 0:
                col = C_RGB[1]
            elif dx == 1:
                col = C_RGB[4]
            elif dx == 2:
                col = C_RGB[5] if wave > 0.48 else C_RGB[4]
            elif dx == 3:
                col = C_RGB[3]
            else:
                if hash2(dx, y // 2, seed + 43) < 0.35 and dx == reach - 1:
                    continue
                col = C_RGB[3] if dx == 4 else C_RGB[2]
            rgba[y, x, :3] = col
            rgba[y, x, 3] = 255

    # 3) East shaded jungle canopy rim (x=32..47, de=47-x=0 outer east edge)
    for y in range(16):
        wave = value_noise_periodic_x(y, 3.0, 16, 4.5, 4.0, seed + 61)
        reach = 5 + int(round(wave * 2.4))
        for de in range(reach):
            x = 47 - de
            if de == 0:
                col = V_RGB[1] if wave < 0.42 else C_RGB[0]
            elif de == 1:
                col = C_RGB[1] if wave > 0.42 else C_RGB[0]
            elif de == 2:
                col = C_RGB[2]
            elif de == 3:
                col = C_RGB[3] if wave > 0.50 else C_RGB[2]
            else:
                if hash2(de, y // 2, seed + 79) < 0.36 and de == reach - 1:
                    continue
                col = C_RGB[2]
            rgba[y, x, :3] = col
            rgba[y, x, 3] = 255

    return rgba


# ---------------------------------------------------------------------------
# DROP (64x48 RGBA) — DEEP RAINFOREST RAVINE UNDERSIDE TO #0e101c & ALPHA 0
# ---------------------------------------------------------------------------
def render_drop_piece(seed: int = 5823) -> np.ndarray:
    """Render drop.png (64x48 RGBA): rainforest gorge underside fading to #0e101c & transparent bottom."""
    W, H = 64, 48
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    for x in range(W):
        rib1 = math.sin(2.0 * math.pi * x / 64.0 * 3.0 + 0.4)
        rib2 = math.cos(2.0 * math.pi * x / 64.0 * 4.0 + 1.5)
        nw = value_noise_periodic_x(x, 6.0, 64, 6.0, 6.5, seed)
        max_y = int(round(35.5 + 6.0 * rib1 + 3.2 * rib2 + (nw - 0.5) * 4.6))
        max_y = max(26, min(47, max_y))

        for y in range(max_y):
            t = y / float(max(1, max_y))
            gn = value_noise_periodic_x(x, y, 64, 4.5, 5.5, seed + 23)
            score = (1.0 - t) * 3.25 + rib1 * 0.42 + (gn - 0.5) * 0.80

            if y >= max_y - 3 and hash2(x // 2, y, seed + 41) < 0.36:
                continue

            if score > 2.48 and y < 11:
                col = R_RGB[0] if gn > 0.46 else V_RGB[3]
            elif score > 1.78 and y < 19:
                col = V_RGB[3] if gn > 0.48 else V_RGB[2]
            elif score > 1.06 and y < 28:
                col = V_RGB[2] if gn > 0.44 else V_RGB[1]
            elif y < 24 and score > 0.74:
                col = V_RGB[1]
            else:
                col = V_RGB[0]  # #0e101c deepest forest-violet void

            rgba[y, x, :3] = col
            rgba[y, x, 3] = 255

    return rgba


# ---------------------------------------------------------------------------
# STAIRS-1 (32x80 OPAQUE) & STAIRS-2 (32x160 OPAQUE) — MOSS-EDGED ZONAI STAIRS
# ---------------------------------------------------------------------------
def render_zonai_stairs(H: int, face_ref: np.ndarray, seed: int = 5919) -> np.ndarray:
    """Render stairs-1.png (32x80 opaque) or stairs-2.png (32x160 opaque).

    Moss-edged ancient Zonai carved jungle temple stairs:
      - Outer rainforest cliff shoulders (x=0..4, x=27..31) seamlessly matching cliff walls
      - Weathered carved temple stone balustrades (x=5..7, x=24..26) draped with lush jungle
        moss cushions & carved jade-emerald Zonai glyph slots
      - Moss-edged ancient carved temple steps (x=8..23) + carved Zonai jade-inlay medallion
        on top threshold and grand mid-landing on stairs-2!
    """
    W = 32
    rgba = np.zeros((H, W, 4), dtype=np.uint8)
    rgb = np.zeros((H, W, 3), dtype=np.uint8)

    # 1. Outer mossy rainforest cliff shoulders from face_ref
    for y in range(H):
        fy = int(round(y * 95.0 / max(1, H - 1))) if H == 80 else (
            y if y < 80 else 16 + ((y - 16) % 64) if y < H - 16 else 96 - (H - y)
        )
        fy = max(0, min(95, fy))
        for x in range(0, 6):
            rgb[y, x] = face_ref[fy, x, :3]
        for x in range(26, 32):
            rgb[y, x] = face_ref[fy, 64 - (32 - x), :3]

    # 2. Carved Zonai temple balustrades (x=5..7, x=24..26) with creeping moss & jade inlay glyphs
    for y in range(5, H):
        foot_dark = max(0.0, (y - (H - 12.0)) / 11.0)
        blk_mod = (y - 5) % 16

        jut_l = 1 if (18 <= (y % 48) <= 28) else 0
        jut_r = 1 if (30 <= (y % 48) <= 40) else 0
        rgb[y, 4 + jut_l] = V_RGB[0] if foot_dark > 0.35 else V_RGB[1]
        rgb[y, 27 - jut_r] = V_RGB[0] if foot_dark > 0.35 else V_RGB[1]

        # Periodic creeping moss cushions hugging outer balustrade caps!
        moss_l = (2 <= (y % 24) <= 7) and y < H - 16
        moss_r = (14 <= (y % 24) <= 19) and y < H - 16

        # Left carved Zonai balustrade (x=5..7)
        for bx in (5, 6, 7):
            if bx <= 4 + jut_l:
                continue
            if moss_l and bx in (5, 6):
                my = (y % 24) - 2
                col = C_RGB[4] if (my <= 1 and bx == 5) else (C_RGB[3] if my <= 3 else C_RGB[1])
            elif blk_mod == 0:
                col = R_RGB[1] if bx == 6 else V_RGB[2]
            elif blk_mod in (1, 2):
                # Stepped ancient Zonai carved stone capstone
                col = R_RGB[5] if (blk_mod == 1 and bx in (5, 6)) else R_RGB[4]
            elif bx == 6 and blk_mod in (6, 7, 8, 9) and y < H - 14:
                # Subtle carved Zonai jade-emerald geometric inlay slot!
                col = J_RGB[2] if blk_mod in (7, 8) else J_RGB[1]
            else:
                col = R_RGB[4] if bx == 5 else (R_RGB[2] if bx == 6 else R_RGB[0])

            if foot_dark > 0.62:
                col = V_RGB[0] if foot_dark > 0.84 else V_RGB[1]
            elif foot_dark > 0.30 and col not in V_RGB:
                col = R_RGB[0] if bx != 6 else J_RGB[0]
            rgb[y, bx] = col

        # Right carved Zonai balustrade (x=24..26)
        for bx in (24, 25, 26):
            if bx >= 27 - jut_r:
                continue
            if moss_r and bx in (25, 26):
                my = (y % 24) - 14
                col = C_RGB[3] if (my <= 1 and bx == 25) else (C_RGB[2] if my <= 3 else C_RGB[0])
            elif blk_mod == 0:
                col = R_RGB[0] if bx == 24 else V_RGB[2]
            elif blk_mod in (1, 2):
                col = R_RGB[4] if (blk_mod == 1 and bx == 24) else R_RGB[2]
            elif bx == 25 and blk_mod in (6, 7, 8, 9) and y < H - 14:
                col = J_RGB[2] if blk_mod in (7, 8) else J_RGB[0]
            else:
                col = R_RGB[2] if bx == 24 else (R_RGB[1] if bx == 25 else V_RGB[3])

            if foot_dark > 0.62:
                col = V_RGB[0] if foot_dark > 0.84 else V_RGB[1]
            elif foot_dark > 0.30 and col not in V_RGB:
                col = V_RGB[3] if bx != 25 else J_RGB[0]
            rgb[y, bx] = col

    # 3. Top moss-framed Zonai temple threshold + carved stone dragon-head newel blocks (y=0..7, x=5..26)
    for y in range(0, 8):
        for x in range(5, 27):
            if x in (5, 26) and y <= 3:
                rgb[y, x] = C_RGB[4] if y <= 1 else C_RGB[2]
                continue
            if x in (6, 7, 24, 25) and y >= 1:
                if y == 1:
                    rgb[y, x] = R_RGB[6] if x in (6, 24) else R_RGB[4]
                elif y in (2, 3) and x in (6, 25):
                    # Glowing carved Zonai jade jewel set in each temple newel pillar
                    rgb[y, x] = J_RGB[3] if y == 2 else J_RGB[2]
                elif y <= 5:
                    rgb[y, x] = R_RGB[4] if x in (6, 24) else R_RGB[1]
                else:
                    rgb[y, x] = R_RGB[0] if y == 6 else V_RGB[1]
                continue

            gr = hash2(x // 2, y, seed + 37)
            if y <= 1:
                # Lush mossy top rim transitioning cleanly from jungle floor!
                if x in (8, 9, 22, 23):
                    col = C_RGB[4] if y == 0 else C_RGB[3]
                else:
                    col = R_RGB[5] if (10 <= x <= 21 and gr > 0.36) else R_RGB[4]
            elif y in (2, 3):
                # Carved Zonai jade-emerald inlay strip centered on top threshold landing!
                if y == 2 and 13 <= x <= 18:
                    col = J_RGB[3] if 15 <= x <= 16 else J_RGB[2]
                elif y == 3 and 14 <= x <= 17:
                    col = J_RGB[1]
                elif x in (8, 23):
                    col = C_RGB[2]
                else:
                    col = R_RGB[5] if (10 <= x <= 21 and gr > 0.38) else R_RGB[4]
            elif y == 4:
                col = R_RGB[6] if 10 <= x <= 21 else R_RGB[4]
            elif y == 5:
                col = R_RGB[3] if 9 <= x <= 22 else R_RGB[2]
            elif y == 6:
                col = R_RGB[0]
            else:
                col = V_RGB[1]
            rgb[y, x] = col

    # 4. Moss-edged ancient carved Zonai stone steps (y=8..H-1, x=8..23, 5px per step)
    step_h = 5
    for y in range(8, H):
        foot_dark = max(0.0, (y - (H - 11.0)) / 10.5)

        # Grand ancient Zonai jade-inlay medallion mid-landing on stairs-2 (y = 74..85)!
        if H == 160 and 74 <= y <= 85:
            ly = y - 74
            for x in range(8, 24):
                dx_c = abs(x - 15.5)
                gr = hash2(x // 2, ly, seed + 99)
                if ly == 0:
                    col = R_RGB[6] if 10 <= x <= 21 else R_RGB[4]
                elif ly <= 7:
                    # Stepped Zonai square-spiral jade inlay medallion framed by warm ochre-stone & moss corners!
                    ax = int(abs(x - 15.5))
                    ay = abs(ly - 4)
                    if (ax <= 1 and ay <= 1) and not (ax == 1 and ay == 1):
                        col = J_RGB[3] if (ly <= 4) else J_RGB[2]
                    elif (ax == 3 and ay <= 2) or (ay == 2 and ax <= 3):
                        col = J_RGB[2] if (ly <= 3 or x < 16) else J_RGB[1]
                    elif (ax == 4 and ay <= 3) or (ay == 3 and ax <= 4):
                        col = B_RGB[2] if (ly <= 3) else B_RGB[1]
                    elif x in (8, 9) and ly in (1, 2, 5, 6):
                        col = C_RGB[3] if ly in (1, 5) else C_RGB[1]
                    elif x in (22, 23) and ly in (2, 3, 6):
                        col = C_RGB[2] if ly <= 3 else C_RGB[0]
                    else:
                        col = R_RGB[4] if gr > 0.34 else R_RGB[3]
                elif ly == 8:
                    col = R_RGB[5] if 10 <= x <= 21 else R_RGB[4]
                elif ly == 9:
                    col = R_RGB[2]
                elif ly == 10:
                    col = R_RGB[0]
                else:
                    col = V_RGB[1]
                rgb[y, x] = col
            continue

        adj_y = (y - 8) if (H < 160 or y < 74) else (y - 86)
        step_idx = adj_y // step_h
        ry = adj_y % step_h

        for x in range(8, 24):
            dx_c = abs(x - 15.5)
            gr = hash2(x // 2, step_idx * 7 + ry, seed + 109)
            # Creeping moss tufts tucked into alternating outer step corners
            moss_left = (x in (8, 9)) and (step_idx % 3 == 0) and (ry <= 2) and foot_dark < 0.3
            moss_right = (x in (22, 23)) and (step_idx % 3 == 1) and (ry <= 2) and foot_dark < 0.3

            if moss_left:
                col = C_RGB[4] if ry == 0 else (C_RGB[3] if ry == 1 else C_RGB[1])
            elif moss_right:
                col = C_RGB[3] if ry == 0 else (C_RGB[2] if ry == 1 else C_RGB[0])
            elif ry == 0:
                # Weathered sunlit carved granite step nosing
                if x == 8:
                    col = R_RGB[2]
                elif dx_c <= 5.4:
                    col = R_RGB[6] if (gr > 0.42) else R_RGB[5]
                elif dx_c <= 7.0:
                    col = R_RGB[4] if gr > 0.32 else R_RGB[3]
                else:
                    col = R_RGB[3]
            elif ry == 1:
                if x == 8:
                    col = R_RGB[1]
                elif x in (10, 21) and step_idx % 3 == 2:
                    # Subtle weathered Zonai jade inlay pip on every 3rd step edge!
                    col = J_RGB[2] if x == 10 else J_RGB[1]
                elif dx_c <= 5.6:
                    col = R_RGB[4] if gr > 0.35 else R_RGB[3]
                else:
                    col = R_RGB[3] if x < 23 else R_RGB[2]
            elif ry == 2:
                if x in (8, 9, 23):
                    col = R_RGB[0]
                else:
                    col = R_RGB[3] if (dx_c <= 4.5 and gr > 0.44) else R_RGB[2]
            elif ry == 3:
                col = V_RGB[2] if x in (8, 23) else R_RGB[0]
            else:
                col = V_RGB[1] if (x <= 9 or x == 23 or gr < 0.40) else V_RGB[2]

            if foot_dark > 0.70:
                col = V_RGB[0] if (ry >= 3 or x in (8, 23)) else V_RGB[1]
            elif foot_dark > 0.36:
                if col in (R_RGB[6], R_RGB[5], R_RGB[4], J_RGB[2], J_RGB[1]):
                    col = R_RGB[1]
                elif col in (R_RGB[3], R_RGB[2], R_RGB[1]):
                    col = R_RGB[0]
                elif col == R_RGB[0]:
                    col = V_RGB[2]
                elif col == V_RGB[2]:
                    col = V_RGB[1]

            rgb[y, x] = col

    rgba[:, :, :3] = rgb
    rgba[:, :, 3] = 255
    return rgba


# ---------------------------------------------------------------------------
# FALLS (192x64 RGBA) — 4-FRAME LUSH EMERALD-JADE TROPICAL RAINFOREST WATERFALL
# ---------------------------------------------------------------------------
def render_falls_piece(seed: int = 6013) -> np.ndarray:
    """Render falls.png (192x64 RGBA): 4 animated 48x64 frames of Faron emerald-jade waterfall.

    Contract:
      - x_local = 7..40: bright seafoam crest y=0..15, lush emerald-jade streaks y=16..47
      - billowing tropical seafoam splash y=48..63 (x_local = 2..45)
    """
    W, H = 192, 64
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    for frame in range(4):
        ox = frame * 48
        phase_y = frame * 8  # exact 8px shift per frame over 32px vertical repeat!

        for lx in range(48):
            x = ox + lx

            # 1) Vibrant emerald-jade & bright seafoam rainforest waterfall crest (y=0..15, x_local=7..40)
            if 7 <= lx <= 40:
                u = (lx - 7) / 33.0
                lip_curve = int(round(1.8 + 1.3 * math.sin(u * math.pi) + 0.5 * math.cos(lx * 0.55)))
                edge_l = lx - 7
                edge_r = 40 - lx
                for y in range(lip_curve, 16):
                    py_crest = (y - 16 - phase_y) % 32
                    s_col = value_noise_periodic_x(py_crest, lx * 1.35, 32, 5.2, 2.3, seed + 13)
                    rip = math.sin(y * 0.85 - frame * math.pi * 0.5 + math.sin(lx * 0.48) * 0.85)

                    if y < lip_curve + 2:
                        col = J_RGB[0] if (edge_l < 2 or edge_r < 3) else J_RGB[1]
                    elif y < 8:
                        if edge_r == 0:
                            col = J_RGB[0]
                        elif edge_r <= 2:
                            col = J_RGB[1]
                        elif rip > 0.34 and s_col > 0.56:
                            col = J_RGB[4]  # #dcfaf0 sparkling bright seafoam crest!
                        elif rip > 0.10 or s_col > 0.46:
                            col = J_RGB[3]  # #8ce0c2 luminous seafoam-jade
                        else:
                            col = J_RGB[2] if s_col > 0.30 else J_RGB[1]
                    else:
                        # Foaming white-seafoam breaking rainforest lip (y = 8..15)
                        if edge_r == 0:
                            col = J_RGB[0]
                        elif edge_r <= 2:
                            col = J_RGB[1] if s_col > 0.48 else J_RGB[0]
                        elif edge_l == 0:
                            col = J_RGB[2]
                        elif (s_col > 0.56 and 8 <= y <= 13) or (9 <= y <= 11 and rip > 0.12):
                            col = J_RGB[4]  # #dcfaf0 bright seafoam crest
                        elif s_col > 0.36 or rip > -0.18:
                            col = J_RGB[3]
                        elif s_col > 0.22:
                            col = J_RGB[2]
                        else:
                            col = J_RGB[1]
                    rgba[y, x, :3] = col
                    rgba[y, x, 3] = 255

            # 2) Cascading lush emerald-jade water ribbons (y=16..47, x_local=7..40, seamless 32px loop!)
            if 7 <= lx <= 40:
                edge_l = lx - 7
                edge_r = 40 - lx
                for y in range(16, 48):
                    py = (y - 16 - phase_y) % 32
                    s1 = value_noise_periodic_x(py, lx * 1.35, 32, 5.2, 2.3, seed + 13)
                    s2 = value_noise_periodic_x(py, lx * 0.75 + 6.0, 32, 10.0, 3.4, seed + 31)
                    flow = s1 * 0.64 + s2 * 0.36

                    if edge_r == 0:
                        col = J_RGB[0]
                    elif edge_r <= 2:
                        col = J_RGB[1] if flow > 0.44 else J_RGB[0]
                    elif edge_l == 0:
                        col = J_RGB[3] if flow > 0.50 else J_RGB[2]
                    else:
                        if flow > 0.72:
                            col = J_RGB[4]  # #dcfaf0 sparkling seafoam ribbon
                        elif flow > 0.55:
                            col = J_RGB[3]  # #8ce0c2 bright seafoam-jade streak
                        elif flow > 0.38:
                            col = J_RGB[2]  # #42b898 vibrant emerald-jade stream
                        elif flow > 0.22:
                            col = J_RGB[1]  # #258774 rich rainforest emerald body
                        else:
                            col = J_RGB[0]  # #185952 deep emerald-jade trough

                    rgba[y, x, :3] = col
                    rgba[y, x, 3] = 255

            # 3) Billowing tropical misty seafoam-jade plunge-pool splash (y=48..63, x_local=2..45)
            if 2 <= lx <= 45:
                u_sp = (lx - 23.5) / 22.0
                puff = (
                    0.56 * math.cos(u_sp * math.pi * 0.85)
                    + 0.26 * math.sin(lx * 0.44 + frame * math.pi * 0.5)
                    + 0.20 * math.cos(lx * 0.76 - frame * math.pi * 0.5)
                )
                y_max = int(round(57.0 + puff * 6.0))
                y_min = 48 if (7 <= lx <= 40) else int(round(51.0 + abs(u_sp) * 3.4 - puff * 1.5))

                for y in range(max(48, y_min), min(64, y_max)):
                    dy_sp = (y - 48) / 15.0
                    bub = hash2((lx + frame * 3) // 2, (y + frame) // 2, seed + 73)
                    if abs(u_sp) > 0.82 and bub < 0.34:
                        continue
                    if dy_sp < 0.34 and abs(u_sp) < 0.72:
                        col = J_RGB[4] if (bub > 0.40 or dy_sp < 0.16) else J_RGB[3]
                    elif dy_sp < 0.66:
                        col = J_RGB[4] if (bub > 0.70 and abs(u_sp) < 0.42) else (
                            J_RGB[3] if bub > 0.36 else J_RGB[2]
                        )
                    else:
                        col = J_RGB[2] if bub > 0.52 else (J_RGB[1] if bub > 0.26 else J_RGB[0])

                    rgba[y, x, :3] = col
                    rgba[y, x, 3] = 255

    return rgba


# ---------------------------------------------------------------------------
# CAVE-UPPER (32x32 RGBA) & CAVE-LOWER (32x48 RGBA) — MOSSY VINE-FRAMED TEMPLE CAVERN
# ---------------------------------------------------------------------------
def render_cave_pieces(seed: int = 6109) -> tuple[np.ndarray, np.ndarray]:
    """Render cave-upper.png (32x32 RGBA) & cave-lower.png (32x48 RGBA):
    Mossy vine-framed ancient Zonai temple cavern entrance with carved jade keystone lintel.
    """
    W = 32
    upper = np.zeros((32, W, 4), dtype=np.uint8)
    lower = np.zeros((48, W, 4), dtype=np.uint8)

    # --- CAVE-UPPER (32x32): Stepped ancient Zonai carved stone lintel + overhanging canopy & hanging vines ---
    for y in range(32):
        for x in range(W):
            dx = abs(x - 15.5)
            dome_env = 15.5 - max(0.0, (9.0 - y) * 0.75) + (hash2(x // 2, y // 2, seed) - 0.5) * 0.9
            if y < 2 or dx > dome_env:
                continue

            is_right = x >= 16
            gr = hash2(x // 2, y // 2, seed + 19)

            # Stepped corbeled ancient Zonai temple opening: flat stone lintel at y=18, curved/stepped corners
            in_cavern = (y >= 18 and dx < 8.8) and not (y == 18 and dx >= 7.2) and not (y == 19 and dx >= 8.2)
            # Carved stone temple arch/lintel surround
            in_lintel = (11 <= y <= 17 and dx <= 12.6) or (y >= 18 and 8.8 <= dx <= 12.2)

            # Lush tropical canopy moss drape crowning the top of the temple cavern (y = 2..11)
            canopy_bot = 9.0 + 1.8 * math.sin(x * 0.38 + 0.5) + (hash2(x // 2, 3, seed + 31) - 0.5) * 1.4
            in_canopy = y <= canopy_bot

            # Carved Zonai jade-emerald emblem set cleanly in center of temple lintel (x=13..18, y=12..16)
            in_keystone = (12 <= y <= 16 and 13 <= x <= 18)

            if in_canopy and not in_keystone:
                cy_t = (y - 2) / max(1.0, canopy_bot - 2.0)
                if y == int(round(canopy_bot)):
                    col = C_RGB[0] if is_right else C_RGB[1]
                elif cy_t < 0.35:
                    col = (C_RGB[5] if gr > 0.45 else C_RGB[4]) if not is_right else C_RGB[3]
                elif cy_t < 0.70:
                    col = C_RGB[4] if (not is_right and gr > 0.42) else (C_RGB[3] if not is_right else C_RGB[2])
                else:
                    col = C_RGB[2] if not is_right else C_RGB[1]
            elif in_keystone:
                kx, ky = abs(x - 15.5), abs(y - 14.0)
                if kx <= 0.8 and ky <= 0.8:
                    col = J_RGB[3] if not is_right else J_RGB[2]
                elif kx <= 1.8 and ky <= 1.2:
                    col = J_RGB[2] if not is_right else J_RGB[1]
                elif y == 12 or x == 13:
                    col = R_RGB[5] if not is_right else R_RGB[3]
                else:
                    col = J_RGB[0] if ky <= 1.5 else V_RGB[2]
            elif in_cavern:
                # Deep dark rainforest temple cavern interior (#0e101c) with recessed corbel shadow
                if y == 18 or (dx >= 7.6 and y <= 21):
                    col = V_RGB[1] if is_right else V_RGB[2]
                else:
                    col = V_RGB[0]
            elif in_lintel:
                # Carved ancient Zonai stone lintel & jamb shoulders
                if y == 11:
                    col = V_RGB[1]  # shadow cast by overhanging canopy moss
                elif y == 17:
                    col = R_RGB[0] if is_right else R_RGB[1]
                elif y == 12 and dx <= 11.8:
                    col = R_RGB[5] if not is_right else R_RGB[3]
                elif 10.1 <= dx <= 10.9 and y >= 19:
                    col = J_RGB[2] if not is_right else J_RGB[1]
                else:
                    col = (R_RGB[4] if gr > 0.38 else R_RGB[3]) if not is_right else (R_RGB[2] if gr > 0.45 else R_RGB[1])
            else:
                # Outer mossy granite cliff rock surround
                if dx > dome_env - 1.2:
                    col = V_RGB[2] if is_right else R_RGB[1]
                elif not is_right:
                    col = R_RGB[4] if gr > 0.42 else R_RGB[3]
                else:
                    col = R_RGB[2] if gr > 0.46 else R_RGB[1]

            upper[y, x, :3] = col
            upper[y, x, 3] = 255

    # Hanging tropical vine tendrils draping gracefully down the corners of the cavern opening!
    for vx, vlen, is_l in ((7, 15, True), (9, 10, True), (22, 11, False), (24, 17, False)):
        for dy in range(vlen):
            vy = 9 + dy
            if vy >= 32:
                break
            ox = vx + int(round(math.sin(dy * 0.52) * 0.65))
            if 0 <= ox < W:
                upper[vy, ox, :3] = C_RGB[3] if (is_l and dy % 3 == 0) else (C_RGB[2] if is_l else C_RGB[1])
                upper[vy, ox, 3] = 255
                if dy % 3 == 1 and 0 <= ox + (1 if is_l else -1) < W:
                    lx = ox + (1 if is_l else -1)
                    upper[vy, lx, :3] = C_RGB[4] if is_l else C_RGB[2]
                    upper[vy, lx, 3] = 255
                if dy % 5 == 3 and 0 <= ox - (1 if is_l else -1) < W:
                    lx2 = ox - (1 if is_l else -1)
                    upper[vy, lx2, :3] = C_RGB[2] if is_l else C_RGB[0]
                    upper[vy, lx2, 3] = 255

    # --- CAVE-LOWER (32x48): Carved Zonai stone jamb pillars, creeping moss/vines & dark cavern interior ---
    for y in range(48):
        for x in range(W):
            dx = abs(x - 15.5)
            max_dx = 15.2 - (0.6 if (hash2(x, y // 4, seed + 53) > 0.72) else 0.0)
            if dx > max_dx:
                continue

            is_right = x >= 16
            gr = hash2(x // 2, y // 2, seed + 71)
            open_half_w = 8.8 if y < 44 else 9.2

            if y >= 45 and dx <= 11.8:
                # Weathered mossy ancient temple flagstone cavern threshold sill (y = 45..47)
                if y == 45:
                    col = C_RGB[2] if (7.0 <= dx <= 9.5) else (R_RGB[4] if dx < 5.5 else R_RGB[2])
                elif y == 46:
                    col = R_RGB[1] if dx < 6.5 else R_RGB[0]
                else:
                    col = V_RGB[1] if dx < 8.5 else V_RGB[0]
            elif dx < open_half_w:
                # Deep dark rainforest temple cavern void (#0e101c)
                if not is_right and (open_half_w - dx) <= 1.3 and y < 42:
                    col = V_RGB[2] if (y % 14 < 9) else V_RGB[1]
                elif is_right and (open_half_w - dx) <= 1.1:
                    col = V_RGB[1]
                elif y >= 42:
                    col = V_RGB[1] if (y >= 43 and dx < 5.8) else V_RGB[0]
                else:
                    col = V_RGB[0]
            elif dx <= 12.2:
                # Carved Zonai temple stone jamb pillars with recessed jade vertical motif & creeping moss!
                if 10.1 <= dx <= 10.9 and 4 <= y <= 38 and (y % 12 not in (0, 1)):
                    col = J_RGB[2] if (not is_right and y % 12 in (5, 6)) else (J_RGB[1] if not is_right else J_RGB[0])
                elif y in (13, 27, 40):
                    col = V_RGB[2] if is_right else R_RGB[0]
                elif (not is_right and 6 <= y <= 14 and dx >= 10.8) or (is_right and 18 <= y <= 27 and dx >= 10.8):
                    # Creeping lush jungle moss hugging stone jamb blocks
                    col = C_RGB[3] if (not is_right and gr > 0.45) else (C_RGB[2] if not is_right else C_RGB[1])
                elif not is_right:
                    col = R_RGB[5] if (dx < 9.8 and gr > 0.34) else R_RGB[4]
                else:
                    col = R_RGB[2] if (dx < 9.8 and gr > 0.45) else R_RGB[1]
            else:
                # Outer mossy granite cliff rock surround + cool forest-violet foot shade
                foot_d = max(0.0, (y - 36.5) / 10.5)
                if dx > max_dx - 1.1:
                    col = V_RGB[1] if (is_right or foot_d > 0.35) else R_RGB[0]
                elif foot_d > 0.65:
                    col = V_RGB[0] if foot_d > 0.85 else V_RGB[1]
                elif not is_right:
                    col = R_RGB[3] if gr > 0.40 else R_RGB[2]
                else:
                    col = R_RGB[1] if gr > 0.45 else R_RGB[0]

            lower[y, x, :3] = col
            lower[y, x, 3] = 255

    # Trailing vines continuing from cave-upper down the inner edge of the temple pillars
    for vx, vlen, is_l in ((7, 14, True), (24, 18, False)):
        for y in range(vlen):
            ox = vx + int(round(math.sin((y + 23) * 0.55) * 0.6))
            if 0 <= ox < W:
                lower[y, ox, :3] = C_RGB[3] if (is_l and y % 3 == 0) else (C_RGB[2] if is_l else C_RGB[1])
                lower[y, ox, 3] = 255

    return upper, lower


# ---------------------------------------------------------------------------
# LADDER (32x64 RGBA), VINE (16x64 RGBA), BRIDGE (80x48 RGBA)
# ---------------------------------------------------------------------------
def render_ladder_piece() -> np.ndarray:
    """Render ladder.png (32x64 RGBA): bamboo-rung jungle rope ladder.

    Zones (sheerPaint.ts contract):
      - y = 0..15:  Lashed bamboo stakes & knotted hemp rope anchors on mossy rim (y=0..3 transparent)
      - y = 16..47: Exact 32px vertical repeat (braided hemp side ropes x=8..10 & x=21..23, bamboo rungs every 8px)
      - y = 48..63: Bottom 16px knotted trailing rope ends anchored at cliff base
    """
    W, H = 32, 64
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    def put(x: int, y: int, c: tuple[int, int, int]) -> None:
        if 0 <= x < W and 0 <= y < H:
            rgba[y, x, :3] = c
            rgba[y, x, 3] = 255

    # 1. Top plateau bamboo anchor stakes & coiled hemp rope knots (y = 4..15)
    for rx0 in (8, 21):
        # Rounded sunlit bamboo anchor peg top (y=4..8)
        put(rx0 + 1, 4, B_RGB[4])
        put(rx0 + 2, 4, B_RGB[3])
        for y in range(5, 10):
            put(rx0, y, B_RGB[3] if y <= 7 else B_RGB[2])
            put(rx0 + 1, y, B_RGB[4] if y in (5, 6) else B_RGB[1])
            put(rx0 + 2, y, B_RGB[1] if y <= 7 else B_RGB[0])
            put(rx0 + 3, y, V_RGB[1])
        # Knotted braided rope loop wrapping over the jungle cliff lip (y = 10..15)
        for y in range(10, 16):
            twist = (y % 4 < 2)
            put(rx0 - 1, y, V_RGB[1])
            put(rx0, y, B_RGB[3] if twist else B_RGB[2])
            put(rx0 + 1, y, B_RGB[2] if twist else B_RGB[1])
            put(rx0 + 2, y, B_RGB[0])
            put(rx0 + 3, y, V_RGB[1])

    # Small mossy leaf tuft tucked beside left anchor stake for lush jungle feel
    for lx, ly, lc in ((6, 8, C_RGB[3]), (7, 7, C_RGB[4]), (7, 8, C_RGB[2]), (6, 9, C_RGB[1])):
        put(lx, ly, lc)

    # 2. Vertical braided jungle hemp side ropes (y = 16..61, exact 32px periodic in y=16..47!)
    for y in range(16, 62):
        for rx0 in (8, 21):
            if y >= 60:
                # Frayed knotted rope ends at cliff base
                put(rx0, y, B_RGB[1] if y == 60 else B_RGB[0])
                put(rx0 + 1, y, B_RGB[0] if y == 60 else V_RGB[1])
                if y == 60:
                    put(rx0 + 2, y, V_RGB[1])
                continue
            # Braided diagonal hemp rope twist (period 4 -> divides 32 cleanly!)
            tw = (y - 16) % 4
            put(rx0 - 1, y, V_RGB[2] if y < 56 else V_RGB[1])
            if tw == 0:
                put(rx0, y, B_RGB[3])
                put(rx0 + 1, y, B_RGB[1])
                put(rx0 + 2, y, B_RGB[0])
            elif tw == 1:
                put(rx0, y, B_RGB[2])
                put(rx0 + 1, y, B_RGB[3])
                put(rx0 + 2, y, B_RGB[0])
            elif tw == 2:
                put(rx0, y, B_RGB[1])
                put(rx0 + 1, y, B_RGB[2])
                put(rx0 + 2, y, B_RGB[0])
            else:
                put(rx0, y, B_RGB[2])
                put(rx0 + 1, y, B_RGB[1])
                put(rx0 + 2, y, B_RGB[0])
            put(rx0 + 3, y, V_RGB[1])

    # 3. Cylindrical golden-olive bamboo rungs lashed to hemp ropes every 8px (y = 18, 26, 34, 42, 50, 58)
    for ry0 in (18, 26, 34, 42, 50, 58):
        for x in range(7, 25):
            if x in (8, 9, 21, 22):
                # Criss-cross dark hemp rope lashing collar securing each bamboo rung!
                put(x, ry0 - 1, B_RGB[2] if x in (8, 21) else B_RGB[1])
                put(x, ry0, B_RGB[1] if x in (8, 21) else B_RGB[0])
                put(x, ry0 + 1, B_RGB[0])
                put(x, ry0 + 2, V_RGB[1])
            elif x in (7, 24):
                # Protruding cut bamboo pole end cap
                put(x, ry0, B_RGB[3] if x == 7 else B_RGB[1])
                put(x, ry0 + 1, B_RGB[1] if x == 7 else B_RGB[0])
                put(x, ry0 + 2, V_RGB[1])
            elif x in (10, 23):
                put(x, ry0, B_RGB[2] if x == 10 else B_RGB[1])
                put(x, ry0 + 1, B_RGB[0])
                put(x, ry0 + 2, V_RGB[1])
            else:
                # Rounded bamboo pole rung (x=11..20) with raised bamboo joint node at x=15!
                is_node = (x == 15)
                put(x, ry0 - 1, V_RGB[2])
                if is_node:
                    put(x, ry0, B_RGB[3])
                    put(x, ry0 + 1, B_RGB[0])
                else:
                    put(x, ry0, B_RGB[4] if 12 <= x <= 19 else B_RGB[3])
                    put(x, ry0 + 1, B_RGB[2] if 12 <= x <= 18 else B_RGB[1])
                put(x, ry0 + 2, V_RGB[1])

    return rgba


def render_vine_piece() -> np.ndarray:
    """Render vine.png (16x64 RGBA): thick leafy tropical jungle liana vine.

    Zones (sheerPaint.ts contract):
      - y = 0..15:  Lush overhanging tropical foliage crown rooted at canopy rim
      - y = 16..47: Exact 32px vertical periodic braided liana stem + broad lush tropical leaves
      - y = 48..63: Tapered trailing leafy jungle liana tendril tip
    """
    W, H = 16, 64
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    def put(x: int, y: int, c: tuple[int, int, int]) -> None:
        if 0 <= x < W and 0 <= y < H:
            rgba[y, x, :3] = c
            rgba[y, x, 3] = 255

    # 1. Lush tropical foliage crown rooted at jungle cliff lip (y = 5..15)
    for y in range(5, 16):
        cx = 7 + int(round(math.sin((y - 16) * 2.0 * math.pi / 16.0) * 1.4))
        if y == 5:
            put(cx - 1, y, C_RGB[4])
            put(cx, y, C_RGB[5])
            put(cx + 1, y, C_RGB[3])
        elif y <= 9:
            put(cx - 2, y, C_RGB[3])
            put(cx - 1, y, C_RGB[4])
            put(cx, y, C_RGB[5] if y == 6 else C_RGB[3])
            put(cx + 1, y, C_RGB[2])
            put(cx + 2, y, C_RGB[1])
            put(cx + 3, y, V_RGB[1])
        else:
            put(cx - 1, y, V_RGB[2])
            put(cx, y, B_RGB[1] if y % 3 == 0 else C_RGB[2])
            put(cx + 1, y, C_RGB[1] if y % 2 == 0 else C_RGB[0])
            put(cx + 2, y, V_RGB[1])

    # Arching crown leaves sprouting from the root rosette (y=9..14)
    for dx, dy, c in (
        (-4, 10, C_RGB[4]), (-3, 10, C_RGB[4]), (-3, 11, C_RGB[3]), (-2, 11, C_RGB[2]), (-4, 11, C_RGB[2]),
        (-3, 12, C_RGB[0]), (-2, 12, V_RGB[1]),
        (2, 11, C_RGB[4]), (3, 11, C_RGB[3]), (4, 12, C_RGB[2]), (3, 12, C_RGB[1]), (2, 12, C_RGB[0]), (3, 13, V_RGB[1]),
    ):
        put(7 + dx, dy, c)

    # 2. Seamless 32px periodic thick braided tropical liana vine (y=16..47) + trailing tip (y=48..62)
    for y in range(16, 63):
        phase = ((y - 16) % 32) * (2.0 * math.pi / 16.0)
        cx = 7 + int(round(math.sin(phase) * 1.4))

        if y >= 58:
            if y <= 60:
                put(cx, y, C_RGB[3] if y == 58 else C_RGB[2])
                put(cx + 1, y, C_RGB[0])
                put(cx + 2, y, V_RGB[1])
            else:
                put(cx, y, C_RGB[2] if y == 61 else C_RGB[1])
                put(cx + 1, y, V_RGB[1])
            continue

        # Thick woody-green braided jungle liana stalk + cool forest-violet shadow
        tw = (y - 16) % 4
        put(cx - 1, y, V_RGB[2])
        if tw in (0, 1):
            put(cx, y, C_RGB[2] if tw == 0 else B_RGB[2])
            put(cx + 1, y, C_RGB[1] if tw == 0 else B_RGB[0])
        else:
            put(cx, y, C_RGB[3] if tw == 2 else C_RGB[1])
            put(cx + 1, y, B_RGB[1] if tw == 2 else C_RGB[0])
        put(cx + 2, y, V_RGB[1])

        # Broad lush tropical jungle leaves alternating left & right every 8px (period-32 aligned!)
        py32 = (y - 16) % 32
        if py32 in (1, 9, 17, 25) and y < 55:
            side = -1 if (py32 in (1, 17)) else 1
            if side < 0:
                # Lush broad tropical leaf fanning left-downward with sunlit lime highlight!
                put(cx - 2, y - 1, C_RGB[5])
                put(cx - 3, y - 1, C_RGB[4])
                put(cx - 2, y, C_RGB[4])
                put(cx - 3, y, C_RGB[3])
                put(cx - 4, y, C_RGB[3])
                put(cx - 5, y + 1, C_RGB[3])
                put(cx - 4, y + 1, C_RGB[2])
                put(cx - 3, y + 1, C_RGB[2])
                put(cx - 2, y + 1, C_RGB[1])
                put(cx - 5, y + 2, C_RGB[1])
                put(cx - 4, y + 2, C_RGB[0])
                put(cx - 3, y + 2, V_RGB[1])
            else:
                # Lush broad tropical leaf fanning right-downward!
                put(cx + 2, y - 1, C_RGB[4])
                put(cx + 3, y - 1, C_RGB[3])
                put(cx + 2, y, C_RGB[3])
                put(cx + 3, y, C_RGB[3])
                put(cx + 4, y, C_RGB[2])
                put(cx + 2, y + 1, C_RGB[1])
                put(cx + 3, y + 1, C_RGB[2])
                put(cx + 4, y + 1, C_RGB[1])
                put(cx + 5, y + 1, C_RGB[1])
                put(cx + 3, y + 2, C_RGB[0])
                put(cx + 4, y + 2, C_RGB[0])
                put(cx + 5, y + 2, V_RGB[1])

        # Smaller secondary emerald bud leaf on opposite side at mid-interval (py32 = 5, 13, 21, 29)
        if py32 in (5, 13, 21, 29) and y < 56:
            side = 1 if (py32 in (5, 21)) else -1
            if side < 0:
                put(cx - 2, y, C_RGB[4])
                put(cx - 3, y + 1, C_RGB[3])
                put(cx - 2, y + 1, C_RGB[1])
                put(cx - 3, y + 2, V_RGB[1])
            else:
                put(cx + 2, y, C_RGB[3])
                put(cx + 3, y + 1, C_RGB[2])
                put(cx + 2, y + 1, C_RGB[0])
                put(cx + 3, y + 2, V_RGB[1])

    return rgba


def render_bridge_piece() -> np.ndarray:
    """Render bridge.png (80x48 RGBA): lashed bamboo-and-rope jungle suspension bridge.

    Exact sheerPaint.ts coordinates:
      - x = 0..31:  Left lashed bamboo anchor posts (x=6..11) + left suspension approach
      - x = 32..47: Center 16px horizontally repeating lashed bamboo-and-rope span
      - x = 48..79: Right suspension approach + right bamboo anchor posts (x=68..73)
      - y = 18..37: Lashed bamboo walkable deck (20px tall)
    """
    W, H = 80, 48
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    def put(x: int, y: int, c: tuple[int, int, int]) -> None:
        if 0 <= x < W and 0 <= y < H:
            rgba[y, x, :3] = c
            rgba[y, x, 3] = 255

    def rope_catenary_y(x: int, base_y: float) -> int:
        # Catenary braided hemp rope: periodic mod 16 across x=24..55, sweeping upward to end posts!
        if x < 24:
            t = (24 - x) / 14.0
            return int(round(base_y - min(1.3, max(0.0, t)) * 3.1))
        elif x > 55:
            t = (x - 55) / 14.0
            return int(round(base_y - min(1.3, max(0.0, t)) * 3.1))
        else:
            return int(round(base_y - 0.55 * math.cos(2.0 * math.pi * (x - 32) / 16.0)))

    # 1. Back braided jungle hemp rope handrail & vertical suspender ropes (y ~ 6..17)
    for x in range(10, 70):
        ry = rope_catenary_y(x, 8.8)
        tw = (x % 4 < 2)
        put(x, ry - 1, B_RGB[4] if tw else B_RGB[3])
        put(x, ry, B_RGB[2] if tw else B_RGB[1])
        put(x, ry + 1, B_RGB[0])

        # Vertical braided hemp suspender ropes every 8px (x % 8 in (3, 4) -> periodic mod 16!)
        xm8 = x % 8
        if 14 <= x <= 65 and xm8 in (3, 4):
            for sy in range(ry + 2, 18):
                stw = ((sy + x) % 2 == 0)
                col = (B_RGB[3] if stw else B_RGB[2]) if xm8 == 3 else (B_RGB[1] if stw else B_RGB[0])
                put(x, sy, col)
            if xm8 == 4:
                for sy in range(ry + 2, 18):
                    put(x + 1, sy, V_RGB[1])

    # 2. Walkable lashed tropical bamboo pole deck (y = 18..37, x = 8..71)
    #    4 vertical bamboo poles per 16px span (each pole 4px wide: 1px gap + 3px rounded bamboo culm!)
    for x in range(8, 72):
        xm4 = x % 4
        xm16 = (x - 32) % 16
        pole_id = xm16 // 4  # 0..3 periodic across center span!
        is_gap = (xm4 == 0) and (12 <= x <= 68)
        # Bamboo ring node height varies naturally per pole (periodic mod 16!)
        node_y = (24, 30, 26, 29)[pole_id]

        for y in range(18, 38):
            if y in (20, 21, 34, 35):
                # Continuous horizontal braided hemp rope lashing cords binding all bamboo poles!
                is_knot = (xm4 in (1, 2))
                if y in (20, 34):
                    col = B_RGB[3] if is_knot else B_RGB[1]
                else:
                    col = B_RGB[1] if is_knot else B_RGB[0]
            elif is_gap:
                # Deep forest-violet shadow slit between lashed bamboo poles
                col = V_RGB[0] if (22 <= y <= 33) else V_RGB[1]
            else:
                # Rounded cylindrical bamboo culm shading across xm4 in (1, 2, 3)
                # Slight per-pole warm/olive hue variation so deck feels hand-lashed!
                warm_pole = (pole_id in (0, 2))
                if y == 18:
                    col = B_RGB[4] if xm4 in (1, 2) else B_RGB[2]
                elif y == 19:
                    col = B_RGB[3] if xm4 in (1, 2) else B_RGB[1]
                elif y == node_y:
                    # Raised dark-ringed bamboo culm node!
                    col = B_RGB[1] if xm4 != 3 else B_RGB[0]
                elif y == node_y + 1:
                    col = B_RGB[4] if xm4 == 1 else (B_RGB[3] if xm4 == 2 else B_RGB[1])
                elif y == 36:
                    col = B_RGB[3] if xm4 in (1, 2) else B_RGB[1]
                elif y == 37:
                    col = B_RGB[1] if xm4 == 1 else B_RGB[0]
                else:
                    if xm4 == 1:
                        col = B_RGB[4] if (warm_pole and 22 <= y <= 31) else B_RGB[3]
                    elif xm4 == 2:
                        col = B_RGB[3] if warm_pole else B_RGB[2]
                    else:
                        col = B_RGB[1] if (22 <= y <= 32) else B_RGB[0]
            put(x, y, col)

        # Shadowed bamboo cross-runner beams & drooping rope loops underneath the deck (y=38..41, periodic mod 16!)
        put(x, 38, B_RGB[0] if not is_gap else V_RGB[1])
        put(x, 39, V_RGB[1] if not is_gap else V_RGB[0])
        # Knotted rope lashing hanging under every 8px suspender point
        if (x % 8 in (3, 4)) and 14 <= x <= 65:
            put(x, 40, B_RGB[1] if (x % 8 == 3) else B_RGB[0])
            put(x, 41, V_RGB[1])

    # 3. Foreground front braided hemp rope handrail & short vertical lashings (y ~ 33..37)
    for x in range(10, 70):
        fy = rope_catenary_y(x, 33.8)
        tw = ((x + 1) % 4 < 2)
        put(x, fy - 1, B_RGB[4] if tw else B_RGB[3])
        put(x, fy, B_RGB[2] if tw else B_RGB[1])
        put(x, fy + 1, B_RGB[0])
        if 14 <= x <= 65 and (x % 8 in (3, 4)):
            for sy in range(fy + 2, 37):
                put(x, sy, B_RGB[2] if (x % 8 == 3) else B_RGB[0])

    # 4. Sturdy lashed thick bamboo anchor posts with hemp cross-lashings & jungle leaf sprouts at both cliff rims!
    #    Back posts (y=3..20) and Front posts (y=26..45) at x=6..11 (left) and x=68..73 (right)
    for px0 in (6, 68):
        for py0, py1 in ((3, 20), (26, 45)):
            for y in range(py0, py1 + 1):
                rel = y - py0
                for dx in range(6):
                    x = px0 + dx
                    if rel == 0 and dx in (0, 5):
                        continue

                    if rel == 0:
                        # Cut hollow bamboo post top cap
                        col = B_RGB[4] if dx <= 2 else B_RGB[3]
                    elif rel == 1:
                        col = B_RGB[3] if dx == 1 else (B_RGB[1] if dx in (2, 3) else B_RGB[2])
                    elif rel in (4, 5, 6) and 1 <= dx <= 4:
                        # Tight braided hemp rope collar binding handrail to bamboo post!
                        col = B_RGB[3] if (rel == 4 and dx <= 2) else (B_RGB[1] if dx <= 3 else B_RGB[0])
                    elif rel in (11, 12) and 1 <= dx <= 4:
                        # Raised bamboo segment node ring
                        col = B_RGB[1] if rel == 11 else B_RGB[3]
                    elif y == py1:
                        col = V_RGB[1]
                    else:
                        if dx == 0:
                            col = V_RGB[1]
                        elif dx == 1:
                            col = B_RGB[4]
                        elif dx == 2:
                            col = B_RGB[3]
                        elif dx == 3:
                            col = B_RGB[2]
                        elif dx == 4:
                            col = B_RGB[0]
                        else:
                            col = V_RGB[1]
                    put(x, y, col)

        # Small tropical fern-vine sprout hugging the base of each front bamboo anchor post!
        lx0 = px0 - 1 if px0 < 40 else px0 + 4
        for dx, dy, lc in (
            (0, 41, C_RGB[4]), (1, 41, C_RGB[3]), (0, 42, C_RGB[3]), (1, 42, C_RGB[2]), (2, 42, C_RGB[1]),
            (1, 43, C_RGB[1]), (2, 43, C_RGB[0]),
        ):
            put(lx0 + dx, dy, lc)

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
    """Build a crisp 2x pixel-art contact sheet showcasing seamless 256px Faron cliff walls + all 19 pieces."""
    CW, CH = 980, 816
    sheet = Image.new("RGBA", (CW, CH), (14, 18, 26, 255))
    draw = ImageDraw.Draw(sheet)

    def paste_2x(arr: np.ndarray, x: int, y: int, label: str | None = None, checker: bool = True) -> None:
        h, w, _ = arr.shape
        w2, h2 = w * 2, h * 2
        if checker:
            chk = np.zeros((h2, w2, 4), dtype=np.uint8)
            yy, xx = np.indices((h2, w2))
            c_mask = ((xx // 8) + (yy // 8)) % 2 == 0
            chk[c_mask] = (26, 38, 38, 255)
            chk[~c_mask] = (18, 28, 30, 255)
            bg = Image.fromarray(chk, "RGBA")
            sheet.paste(bg, (x, y))
        im2 = Image.fromarray(arr, "RGBA").resize((w2, h2), Image.Resampling.NEAREST)
        sheet.paste(im2, (x, y), im2)
        draw.rectangle([x - 1, y - 1, x + w2, y + h2], outline=(61, 76, 70, 255), width=1)
        if label:
            draw.text((x, y - 13), label, fill=(180, 227, 109, 255))

    draw.text(
        (16, 10),
        "BoTW/TotK Biome #5: FARON TROPICAL JUNGLE & ANCIENT ZONAI RUINS (sheer-faron) - 19-Piece Fable-DNA Kit (2x)",
        fill=(220, 250, 240, 255),
    )

    # Palette swatch bar
    sx = 16
    for ramp_name, ramp in [("V", CREVICE), ("R", STONE), ("C", CANOPY), ("J", JADE), ("B", BAMBOO)]:
        draw.text((sx, 28), ramp_name, fill=(170, 176, 136, 255))
        sx += 12
        for c in ramp:
            rgb = hx(c)
            draw.rectangle([sx, 28, sx + 12, 40], fill=(*rgb, 255), outline=(14, 16, 28, 255))
            sx += 13
        sx += 10

    # Row 1: Seamless 256px Faron Jungle Cliff Wall + individual face-96-a, b, c
    pano_96 = np.concatenate(
        [pieces["face-96-a"], pieces["face-96-b"], pieces["face-96-c"], pieces["face-96-a"]], axis=1
    )
    paste_2x(pano_96, 16, 62, "Seamless 256px Faron Jungle Cliff Wall: [face-96-a | face-96-b | face-96-c | face-96-a]", checker=False)
    paste_2x(pieces["face-96-a"], 552, 62, "face-96-a", checker=False)
    paste_2x(pieces["face-96-b"], 692, 62, "face-96-b", checker=False)
    paste_2x(pieces["face-96-c"], 832, 62, "face-96-c", checker=False)

    # Row 2: face-48 seamless jungle bluff + drop + falls (4-frame)
    pano_48 = np.concatenate([pieces["face-48-a"], pieces["face-48-b"], pieces["face-48-a"]], axis=1)
    paste_2x(pano_48, 16, 276, "Seamless 1-Tier Jungle Bluff: [face-48-a | face-48-b | face-48-a]", checker=False)
    paste_2x(pieces["drop"], 418, 276, "drop (64x48)")
    paste_2x(pieces["falls"], 568, 276, "falls (192x64 - 4-frame Faron emerald-jade waterfall)")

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

    # 1. face-96-a, face-96-b, face-96-c (64x96 opaque, mutually seamless, moss drapes + fern tufts + Zonai carvings!)
    pieces["face-96-a"] = render_face_panel(
        64, 96, build_boulders_96_a(),
        fern_specs=[(25, 28, 8), (47, 57, 7)],
        variant=0, seed=5101,
    )
    pieces["face-96-b"] = render_face_panel(
        64, 96, build_boulders_96_b(),
        fern_specs=[(45, 28, 7), (19, 55, 8)],
        variant=1, seed=5211,
    )
    pieces["face-96-c"] = render_face_panel(
        64, 96, build_boulders_96_c(),
        fern_specs=[(20, 27, 8), (38, 54, 8)],
        variant=2, seed=5327,
    )

    # 2. face-48-a, face-48-b (64x48 opaque, mutually seamless!)
    pieces["face-48-a"] = render_face_panel(
        64, 48, build_boulders_48_a(),
        fern_specs=[(22, 27, 8)],
        variant=0, seed=5409,
    )
    pieces["face-48-b"] = render_face_panel(
        64, 48, build_boulders_48_b(),
        fern_specs=[(43, 28, 8)],
        variant=1, seed=5517,
    )

    # 3. lobe.png (64x96 RGBA) & lobe-96.png (64x128 RGBA) — strictly transparent top plateau cap!
    pieces["lobe"] = render_lobe_piece(H=96, rock_span=62, seed=5603)
    pieces["lobe-96"] = render_lobe_piece(H=128, rock_span=96, seed=5721)

    # 4. corner.png (64x96 RGBA), side.png (32x96 RGBA), rim.png (48x16 RGBA), drop.png (64x48 RGBA)
    pieces["corner"] = render_corner_piece(seed=5801)
    pieces["side"] = render_side_piece(pieces["face-96-b"], seed=5861)
    pieces["rim"] = render_rim_piece(seed=5903)
    pieces["drop"] = render_drop_piece(seed=5957)

    # 5. stairs-1.png (32x80 opaque) & stairs-2.png (32x160 opaque)
    pieces["stairs-1"] = render_zonai_stairs(80, pieces["face-96-a"], seed=6009)
    pieces["stairs-2"] = render_zonai_stairs(160, pieces["face-96-b"], seed=6051)

    # 6. falls.png (192x64 RGBA — 4-frame lush emerald-jade rainforest waterfall)
    pieces["falls"] = render_falls_piece(seed=6107)

    # 7. cave-upper.png (32x32 RGBA) & cave-lower.png (32x48 RGBA)
    cave_up, cave_lo = render_cave_pieces(seed=6171)
    pieces["cave-upper"] = cave_up
    pieces["cave-lower"] = cave_lo

    # 8. ladder.png (32x64 RGBA), vine.png (16x64 RGBA), bridge.png (80x48 RGBA)
    pieces["ladder"] = render_ladder_piece()
    pieces["vine"] = render_vine_piece()
    pieces["bridge"] = render_bridge_piece()

    # Save all 19 PNGs & verify strict Fable-DNA metrics
    print(f"=== Faron Tropical Jungle Sheer Cliff 19-Piece Kit Gate ({OUT_DIR.relative_to(ROOT)}) ===")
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

    # Save ramps.json (11-step dark-to-light mossy granite rock ramp V + R)
    rock_ramp = CREVICE + STONE
    ramps_doc = {
        "style": "sheer-faron",
        "rock": rock_ramp,
        "ramps": {
            "rock": rock_ramp,
            "dark": CREVICE,
            "strata": STONE,
            "canopy": CANOPY,
            "jade": JADE,
            "bamboo": BAMBOO,
        },
    }
    ramps_path = BIOME_DIR / "ramps.json"
    ramps_path.write_text(json.dumps(ramps_doc, indent=2) + "\n", encoding="utf-8")
    print(f"  [SAVE] {ramps_path.relative_to(ROOT)} (rock={len(rock_ramp)} steps)")

    # Save 2x contact sheet
    sheet_path = OUT_DIR / "faron_kit_2x.png"
    build_contact_sheet_2x(pieces, sheet_path)
    print(f"  [SAVE] {sheet_path.relative_to(ROOT)}")

    if not all_ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
