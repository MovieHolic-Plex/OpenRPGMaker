#!/usr/bin/env python3
"""100% Original Fable-DNA 64x96 Monumental Sheer Cliff 19-Piece Kit — BoTW Biome #4:
Zora's Domain Azure Luminous Stone Cliffs (`sheer-zora`).

Authors all 19 sheer terrain PNGs from scratch in `tiledata/fable-dna-zora/sheer/`,
plus `tiledata/fable-dna-zora/ramps.json` and a 2x contact sheet `zora_kit_2x.png`.

Strictly locked to the 27-color Zora Fable-DNA palette:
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
BIOME_DIR = ROOT / "tiledata" / "fable-dna-zora"
OUT_DIR = BIOME_DIR / "sheer"

# ---------------------------------------------------------------------------
# STRICT LOCKED ZORA FABLE-DNA PALETTE (27 colors, #000000 forbidden)
# ---------------------------------------------------------------------------
ABYSS = [
    "#0c1522",  # V0 deepest abyssal-teal crevice void (luma ~19.8)
    "#132234",  # V1 deep wet overhang & fissure shadow (luma ~31.6)
    "#1c3248",  # V2 core slate-indigo river gorge shadow (luma ~45.9)
    "#28455e",  # V3 cool marine slate penumbra (luma ~63.2)
]
ROCK = [
    "#2d4c63",  # R0 dark water-worn undercut slate
    "#395e76",  # R1 shaded azure-slate boulder flank
    "#48728a",  # R2 deep river-polished blue-slate body
    "#5b889e",  # R3 mid water-smoothed Lanayru slate
    "#729fb2",  # R4 sunlit damp azure-teal boulder face
    "#8eb8c8",  # R5 upper wet mineral boulder shoulder
    "#b0d2de",  # R6 glistening wet azure crown highlight
]
SILVER_CAP = [
    "#557c8c",  # S0 shaded wet mineral lip underside
    "#6f9aa8",  # S1 cool silver-blue mineral bevel
    "#8cb8c4",  # S2 mid water-polished mineral cap
    "#acd2dc",  # S3 sunlit pale silver-blue plateau rim
    "#cde6ec",  # S4 glistening wet pearl-silver mineral highlight
]
AQUA = [
    "#20596e",  # A0 deep sea-moss & luminous-stone socket teal
    "#308094",  # A1 shaded aquamarine crystal & wet river-kelp
    "#4cb0ba",  # A2 rich Zora turquoise cascade & luminous vein body
    "#7ed8d8",  # A3 glowing aquamarine crystal core & bright water ribbon
    "#baf2ec",  # A4 brilliant luminous-stone gleam & waterfall seafoam
    "#ebfcfa",  # A5 sparkling pearl-white waterfall crest & crystal star-glint
]
TRIM = [
    "#3a5568",  # T0 dark carved Zora silver-slate shadow
    "#58788c",  # T1 shaded Zora silver-stone riser & arch bevel
    "#7c9eb0",  # T2 mid carved Zora silver-pearl stonework
    "#a5c4d2",  # T3 sunlit polished silver-pearl tread & balustrade
    "#d2e8f0",  # T4 gleaming pearl-silver Zora crest & nosing highlight
]

ALL_HEX = ABYSS + ROCK + SILVER_CAP + AQUA + TRIM


def hx(c: str) -> tuple[int, int, int]:
    c = c.lstrip("#")
    return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16))


V_RGB = [hx(c) for c in ABYSS]
R_RGB = [hx(c) for c in ROCK]
S_RGB = [hx(c) for c in SILVER_CAP]
A_RGB = [hx(c) for c in AQUA]
T_RGB = [hx(c) for c in TRIM]
ROCK11_RGB = V_RGB + R_RGB  # 11-step dark-to-light Zora azure-slate ramp
PALETTE_SET = {hx(c) for c in ALL_HEX}


# ---------------------------------------------------------------------------
# DETERMINISTIC NOISE & FLUID WATER-SCULPTED GEOMETRY PRIMITIVES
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
# WATER-WORN LANAYRU / ZORA AZURE-SLATE BOULDER MODEL
# ---------------------------------------------------------------------------
@dataclass
class RiverBoulder:
    cx: float                # center x in [0, 64)
    cy: float                # center y
    rx: float                # half-width (total width 2*rx ~ 15..29px: massive water-worn boulders!)
    ry: float                # half-height (total height 2*ry ~ 14..26px)
    z: float                 # protrusion depth / overhang priority
    tilt: float              # fluid river-flow bedding cant (-0.28..0.28)
    ridge_x: float           # water-polished facet ridge x offset (-0.28..0.24)
    crown_y: float           # rounded wet upper dome shoulder (-0.48..-0.24)
    tone_bias: float = 0.0   # brightness shift (+0.25 for wet glistening brow)
    hollow: float = 0.0      # >0 creates water-eddied concave pool pocket
    luminous_seam: bool = False  # if True, lower/side cleft carries glowing aquamarine vein!
    seam_shared: bool = False


def zora_boulder_field(
    x: int,
    y: int,
    boulders: list[RiverBoulder],
    seed: int,
    period_x: int = 64,
    periodic: bool = True,
) -> tuple[int, float, float, float, int, float, float]:
    """Evaluate interlocking water-smoothed Zora azure-slate river boulders."""
    if periodic:
        d_seam = min(x, period_x - x)
        var_mix = smoothstep(2.5, 9.5, float(d_seam))

        # Smooth, fluid river-current domain warp (rounded organic curves, zero jagged static!)
        swx = (value_noise_periodic_x(x, y, period_x, 10.5, 8.0, 4101) - 0.5) * 3.8 + (
            value_noise_periodic_x(x, y, period_x, 5.2, 4.4, 4111) - 0.5
        ) * 1.15
        swy = (value_noise_periodic_x(x, y, period_x, 11.5, 7.5, 4127) - 0.5) * 3.2 + (
            value_noise_periodic_x(x, y, period_x, 5.4, 4.0, 4139) - 0.5
        ) * 1.05

        vwx = (value_noise_periodic_x(x, y, period_x, 10.5, 8.0, seed + 17) - 0.5) * 4.0 + (
            value_noise_periodic_x(x, y, period_x, 5.2, 4.4, seed + 41) - 0.5
        ) * 1.20
        vwy = (value_noise_periodic_x(x, y, period_x, 11.5, 7.5, seed + 29) - 0.5) * 3.3 + (
            value_noise_periodic_x(x, y, period_x, 5.4, 4.0, seed + 59) - 0.5
        ) * 1.05

        wx = (1.0 - var_mix) * swx + var_mix * vwx
        wy = (1.0 - var_mix) * swy + var_mix * vwy
    else:
        d_seam = 999
        var_mix = 1.0
        wx = (value_noise_2d(x, y, 10.2, 7.8, seed + 17) - 0.5) * 3.8 + (
            value_noise_2d(x, y, 5.0, 4.2, seed + 41) - 0.5
        ) * 1.15
        wy = (value_noise_2d(x, y, 11.0, 7.2, seed + 29) - 0.5) * 3.1 + (
            value_noise_2d(x, y, 5.2, 3.8, seed + 59) - 0.5
        ) * 1.00

    best_i = 0
    best_s = -1e9
    sec_s = -1e9
    sec_i = 0

    for i, b in enumerate(boulders):
        dx = wrap_dx(x + wx, b.cx, period_x) if periodic else ((x + wx) - b.cx)
        dy = (y + wy) - b.cy

        # Water-smoothed oval/teardrop pillow-slate transformation: plump rounded top, tapered base
        dome_swell = 1.0 + max(-0.18, min(0.20, -dy / max(7.0, b.ry) * 0.12))
        tx = (dx + dy * b.tilt * 0.65) / dome_swell
        ty = dy - dx * (b.tilt * 0.35)
        nx = tx / b.rx
        ny = ty / (b.ry * (0.94 if ty < 0 else 1.06))

        # Blended smooth rounded river-boulder L2 norm + soft water-planed slate facets!
        p_top = -ny * 1.02 + abs(nx) * 0.24
        p_bot = ny * 1.02 + abs(nx) * 0.28
        p_sides = abs(nx) * 0.98 + abs(ny) * 0.18
        p_diag1 = abs(nx * 0.72 + ny * 0.72)
        p_diag2 = abs(nx * 0.70 - ny * 0.74)
        poly_d = max(p_top, p_bot, p_sides, p_diag1, p_diag2)
        l2_d = math.sqrt(nx * nx + ny * ny)
        # Higher L2 weight (0.52) than Gerudo (0.14) gives genuinely rounded water-smoothed boulders!
        dist = 0.48 * poly_d + 0.52 * l2_d

        score = (1.0 - dist) * 14.2 + b.z * 1.55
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

    # Smooth painterly water-flow sheen brushwork (4-8px fluid strokes, zero 1px noise!)
    if periodic:
        s_gr1 = value_noise_periodic_x(x + y * 0.18, y * 1.05, period_x, 4.8, 3.2, 4153)
        s_gr2 = value_noise_periodic_x(x - y * 0.22, y, period_x, 8.5, 4.5, 4177)
        s_pit = value_noise_periodic_x(x, y, period_x, 3.0, 2.5, 4199)

        v_gr1 = value_noise_periodic_x(x + y * 0.18, y * 1.05, period_x, 4.8, 3.2, seed + 107)
        v_gr2 = value_noise_periodic_x(x - y * 0.22, y, period_x, 8.5, 4.5, seed + 139)
        v_pit = value_noise_periodic_x(x, y, period_x, 3.0, 2.5, seed + 163)

        gr1 = (1.0 - var_mix) * s_gr1 + var_mix * v_gr1
        gr2 = (1.0 - var_mix) * s_gr2 + var_mix * v_gr2
        pit = (1.0 - var_mix) * s_pit + var_mix * v_pit
    else:
        gr1 = value_noise_2d(x + y * 0.18, y * 1.05, 4.8, 3.2, seed + 107)
        gr2 = value_noise_2d(x - y * 0.22, y, 8.5, 4.5, seed + 139)
        pit = value_noise_2d(x, y, 3.0, 2.5, seed + 163)

    grain = (gr1 - 0.5) * 1.08 + (gr2 - 0.5) * 0.84
    micro = (pit - 0.5) * 0.52
    return best_i, best_s, sec_s, margin, sec_i, grain, micro


def build_shared_seam_boulders_96() -> list[RiverBoulder]:
    """4 massive seam-straddling water-smoothed Zora boulders shared across face-96-a/b/c!"""
    return [
        RiverBoulder(cx=1.0,  cy=18.5, rx=11.8, ry=8.8,  z=1.24, tilt=-0.10, ridge_x=-0.12, crown_y=-0.38, seam_shared=True),
        RiverBoulder(cx=62.2, cy=38.0, rx=12.4, ry=11.0, z=1.38, tilt=0.14,  ridge_x=-0.15, crown_y=-0.40, seam_shared=True),
        RiverBoulder(cx=1.5,  cy=59.5, rx=12.2, ry=10.8, z=1.28, tilt=-0.11, ridge_x=-0.10, crown_y=-0.38, seam_shared=True),
        RiverBoulder(cx=62.5, cy=82.0, rx=12.0, ry=14.6, z=1.15, tilt=0.10,  ridge_x=-0.14, crown_y=-0.40, seam_shared=True),
    ]


def build_boulders_96_a() -> list[RiverBoulder]:
    """face-96-a: Plump sunlit upper-left dome + massive central-right Lanayru monolith with luminous vein."""
    return build_shared_seam_boulders_96() + [
        RiverBoulder(cx=22.5, cy=18.0, rx=13.6, ry=9.2,  z=1.34, tilt=0.08,  ridge_x=-0.14, crown_y=-0.40, tone_bias=0.16),
        RiverBoulder(cx=46.5, cy=18.5, rx=11.2, ry=8.8,  z=1.10, tilt=-0.12, ridge_x=-0.10, crown_y=-0.36),
        # Deep water-carved pocket left + massive rounded Lanayru luminous-veined boulder right-center
        RiverBoulder(cx=19.0, cy=37.5, rx=11.6, ry=10.6, z=1.04, tilt=-0.14, ridge_x=-0.08, crown_y=-0.34, hollow=0.40, luminous_seam=True),
        RiverBoulder(cx=40.5, cy=41.5, rx=13.8, ry=14.8, z=1.52, tilt=0.10,  ridge_x=-0.16, crown_y=-0.42, tone_bias=0.22),
        # Lower-mid broad water-worn river boulder + luminous right cleft
        RiverBoulder(cx=23.5, cy=59.5, rx=13.8, ry=10.8, z=1.40, tilt=0.07,  ridge_x=-0.15, crown_y=-0.40, tone_bias=0.14),
        RiverBoulder(cx=48.5, cy=63.5, rx=10.8, ry=9.8,  z=1.14, tilt=-0.14, ridge_x=-0.10, crown_y=-0.36, luminous_seam=True),
        # Submerged-foot abyssal river boulders
        RiverBoulder(cx=19.5, cy=82.0, rx=12.4, ry=14.2, z=1.20, tilt=-0.08, ridge_x=-0.12, crown_y=-0.38),
        RiverBoulder(cx=42.0, cy=81.5, rx=13.2, ry=14.8, z=1.30, tilt=0.09,  ridge_x=-0.15, crown_y=-0.40),
    ]


def build_boulders_96_b() -> list[RiverBoulder]:
    """face-96-b: Cascading diagonal river-polished pillow boulders + glowing central luminous cleft."""
    return build_shared_seam_boulders_96() + [
        RiverBoulder(cx=23.0, cy=22.5, rx=13.8, ry=12.6, z=1.46, tilt=-0.12, ridge_x=-0.15, crown_y=-0.42, tone_bias=0.22),
        RiverBoulder(cx=46.5, cy=18.5, rx=11.8, ry=9.2,  z=1.14, tilt=0.10,  ridge_x=-0.10, crown_y=-0.36),
        RiverBoulder(cx=42.5, cy=38.5, rx=13.8, ry=11.6, z=1.44, tilt=-0.16, ridge_x=-0.16, crown_y=-0.40, tone_bias=0.18, luminous_seam=True),
        RiverBoulder(cx=19.0, cy=46.0, rx=11.4, ry=10.4, z=1.06, tilt=0.14,  ridge_x=-0.08, crown_y=-0.34, hollow=0.44),
        # Broad 28px-wide rounded central river boulder
        RiverBoulder(cx=33.0, cy=62.5, rx=14.6, ry=11.2, z=1.44, tilt=0.06,  ridge_x=-0.16, crown_y=-0.42, tone_bias=0.16, luminous_seam=True),
        RiverBoulder(cx=24.5, cy=82.0, rx=13.4, ry=14.0, z=1.22, tilt=0.09,  ridge_x=-0.14, crown_y=-0.38),
        RiverBoulder(cx=47.0, cy=81.0, rx=11.2, ry=14.8, z=1.12, tilt=-0.10, ridge_x=-0.10, crown_y=-0.36),
    ]


def build_boulders_96_c() -> list[RiverBoulder]:
    """face-96-c: High gleaming east azure dome + cascading west boulder cluster & luminous lower seam."""
    return build_shared_seam_boulders_96() + [
        RiverBoulder(cx=18.5, cy=17.5, rx=11.2, ry=8.6,  z=1.12, tilt=0.10,  ridge_x=-0.10, crown_y=-0.36),
        RiverBoulder(cx=41.5, cy=22.0, rx=14.2, ry=12.0, z=1.48, tilt=-0.09, ridge_x=-0.16, crown_y=-0.42, tone_bias=0.24),
        RiverBoulder(cx=22.0, cy=39.5, rx=13.6, ry=12.6, z=1.46, tilt=0.08,  ridge_x=-0.15, crown_y=-0.40, tone_bias=0.18, luminous_seam=True),
        RiverBoulder(cx=46.5, cy=45.5, rx=11.4, ry=10.8, z=1.02, tilt=-0.14, ridge_x=-0.08, crown_y=-0.34, hollow=0.46),
        RiverBoulder(cx=38.5, cy=63.5, rx=14.2, ry=10.8, z=1.38, tilt=-0.08, ridge_x=-0.16, crown_y=-0.40, tone_bias=0.14),
        RiverBoulder(cx=18.0, cy=65.5, rx=10.8, ry=10.6, z=1.18, tilt=0.10,  ridge_x=-0.12, crown_y=-0.38, luminous_seam=True),
        RiverBoulder(cx=20.5, cy=82.0, rx=12.2, ry=14.0, z=1.22, tilt=-0.08, ridge_x=-0.14, crown_y=-0.38),
        RiverBoulder(cx=43.0, cy=81.5, rx=13.0, ry=14.4, z=1.28, tilt=0.08,  ridge_x=-0.15, crown_y=-0.40),
    ]


def build_shared_seam_boulders_48() -> list[RiverBoulder]:
    """Seam-straddling water-worn boulders for 1-tier 64x48 Zora river bluffs (face-48-a/b)."""
    return [
        RiverBoulder(cx=1.0,  cy=17.5, rx=12.0, ry=8.8,  z=1.26, tilt=-0.09, ridge_x=-0.12, crown_y=-0.38, seam_shared=True),
        RiverBoulder(cx=62.5, cy=36.0, rx=12.2, ry=12.4, z=1.18, tilt=0.10,  ridge_x=-0.14, crown_y=-0.40, seam_shared=True),
    ]


def build_boulders_48_a() -> list[RiverBoulder]:
    return build_shared_seam_boulders_48() + [
        RiverBoulder(cx=23.0, cy=18.5, rx=13.6, ry=9.4,  z=1.42, tilt=0.08,  ridge_x=-0.15, crown_y=-0.40, tone_bias=0.20, luminous_seam=True),
        RiverBoulder(cx=46.5, cy=18.0, rx=11.4, ry=8.8,  z=1.12, tilt=-0.11, ridge_x=-0.10, crown_y=-0.36),
        RiverBoulder(cx=18.5, cy=36.5, rx=11.8, ry=12.2, z=1.20, tilt=-0.08, ridge_x=-0.12, crown_y=-0.38),
        RiverBoulder(cx=40.5, cy=35.5, rx=13.4, ry=12.8, z=1.34, tilt=0.09,  ridge_x=-0.15, crown_y=-0.40, tone_bias=0.12),
    ]


def build_boulders_48_b() -> list[RiverBoulder]:
    return build_shared_seam_boulders_48() + [
        RiverBoulder(cx=20.0, cy=18.0, rx=11.4, ry=9.0,  z=1.10, tilt=-0.12, ridge_x=-0.10, crown_y=-0.36, hollow=0.36),
        RiverBoulder(cx=42.5, cy=19.0, rx=13.8, ry=9.6,  z=1.46, tilt=-0.07, ridge_x=-0.16, crown_y=-0.42, tone_bias=0.22, luminous_seam=True),
        RiverBoulder(cx=26.5, cy=36.0, rx=13.8, ry=12.6, z=1.36, tilt=0.08,  ridge_x=-0.15, crown_y=-0.40, tone_bias=0.14),
        RiverBoulder(cx=48.5, cy=37.0, rx=10.4, ry=12.0, z=1.08, tilt=-0.10, ridge_x=-0.10, crown_y=-0.36),
    ]


# ---------------------------------------------------------------------------
# WET PALE SILVER-BLUE MINERAL & SEA-MOSS OVERHANG LIP (y=0..11)
# ---------------------------------------------------------------------------
# Smooth rounded 15-24px water-polished mineral lobes (seam-identical at x=0/64!)
CAP_LOBES_A = [
    (-8, 11, 8.4, 1, False),  # seam-spanning wet silver-blue lobe (matches 56..75 mod 64)
    (8,  27, 7.5, 0, True),   # damp mineral shelf with lush sea-moss cushion
    (24, 43, 9.0, 2, False),  # plump overhanging pearl-silver mineral brow
    (40, 59, 7.6, 0, True),   # moist sea-moss & mineral pocket
    (56, 75, 8.4, 1, False),  # seam partner
]

CAP_LOBES_B = [
    (-8, 11, 8.4, 1, False),  # identical seam!
    (8,  24, 8.8, 2, False),  # gleaming left-center silver mineral lobe
    (21, 41, 7.3, 0, True),   # broad moist sea-moss rim cushion
    (38, 59, 8.5, 1, False),  # smooth water-worn right mineral overhang
    (56, 75, 8.4, 1, False),  # identical seam!
]

CAP_LOBES_C = [
    (-8, 11, 8.4, 1, False),  # identical seam!
    (8,  28, 7.5, 0, True),   # damp sea-moss & silver-slate rim
    (25, 46, 8.9, 2, False),  # wide rounded pearl-blue mineral cornice
    (43, 59, 7.4, 0, False),  # tucked right mineral shelf
    (56, 75, 8.4, 1, False),  # identical seam!
]


def eval_mineral_lip(
    x: int, variant: int, seed: int, max_lip: float = 9.0
) -> tuple[int, float, int, bool]:
    """Evaluate smooth curved water-polished silver-blue mineral lip along x."""
    lobes = CAP_LOBES_A if variant == 0 else (CAP_LOBES_B if variant == 1 else CAP_LOBES_C)
    xm = x % 64
    best_d = -1e9
    best_u = 0.5
    best_idx = 0
    best_moss = False

    for idx, (x0, x1, depth, prio, has_moss) in enumerate(lobes):
        d_scaled = min(max_lip, depth)
        for xt in (xm, xm + 64, xm - 64):
            if x0 <= xt <= x1:
                u = (xt - x0) / max(1.0, float(x1 - x0))
                # Smooth rounded water-worn dome curve (sinusoidal arch, zero jagged teeth!)
                arch = math.sin(max(0.0, min(1.0, u)) * math.pi) ** 0.55
                d = 5.4 + (d_scaled - 5.4) * arch + prio * 0.08
                if d > best_d:
                    best_d = d
                    best_u = u
                    best_idx = idx
                    best_moss = has_moss

    lip_y = int(round(max(5.0, min(max_lip, best_d))))
    return lip_y, best_u, best_idx, best_moss


def paint_wet_mineral_lip(
    img: np.ndarray, variant: int, seed: int, max_lip: float = 9.0
) -> None:
    """Paint wet pale silver-blue mineral rim + sea-moss cushions + deep abyssal overhang shadow."""
    H, W, _ = img.shape
    lips = [eval_mineral_lip(x, variant=variant, seed=seed, max_lip=max_lip) for x in range(W)]

    for x in range(W):
        lip_y, u, c_idx, has_moss = lips[x]
        lip_rt = lips[(x + 1) % W][0]
        idx_rt = lips[(x + 1) % W][2]

        d_seam = min(x, 64 - x)
        w_seed = 4311 if d_seam < 10 else (seed + 313)
        sheen_wave = value_noise_periodic_x(x, 1.5, 64, 11.0, 4.0, w_seed)
        min_grain = value_noise_periodic_x(x, 4.2, 64, 5.0, 2.8, w_seed + 29)

        for y in range(0, lip_y + 1):
            cl_n = hash2((x // 2) % 32, y, w_seed + 47)

            # Organic curved damp sea-moss cushion draped over upper mineral pocket (zero boxy bar!)
            moss_span = abs(u - 0.50) / 0.30
            moss_dome = max(0.0, 1.0 - moss_span * moss_span)
            moss_bot = int(round(1.4 + 2.6 * moss_dome + (sheen_wave - 0.5) * 0.8))
            moss_top = 0 if (moss_dome > 0.55 and sheen_wave > 0.42) else 1
            in_moss = has_moss and (moss_span < 1.0) and (moss_top <= y <= min(moss_bot, lip_y - 2))
            if in_moss:
                if y == moss_top:
                    col = A_RGB[3] if (u < 0.56 and moss_dome > 0.38) else A_RGB[2]
                elif y < moss_bot:
                    col = A_RGB[2] if (u < 0.54 and cl_n > 0.36) else A_RGB[1]
                else:
                    col = A_RGB[0]
                img[y, x] = col
                continue
            elif has_moss and (moss_span < 0.92) and y == min(moss_bot, lip_y - 2) + 1 and y < lip_y:
                # Soft damp shadow under organic moss cushion
                img[y, x] = S_RGB[0]
                continue

            if y <= 2:
                # Wet glistening pale silver-blue mineral plateau rim (S2..S4)
                lit = sheen_wave * 0.62 + (1.0 - abs(u - 0.36)) * 0.32 + (cl_n - 0.5) * 0.20
                if y == 0:
                    col = S_RGB[4] if lit > 0.58 else (S_RGB[3] if lit > 0.30 else S_RGB[2])
                elif y == 1:
                    col = S_RGB[4] if (lit > 0.48 and u < 0.68) else (S_RGB[3] if lit > 0.24 else S_RGB[2])
                else:
                    # Specular wet mineral brow catching sky light!
                    col = S_RGB[4] if (u < 0.58 and lit > 0.34) else (S_RGB[3] if u < 0.80 else S_RGB[2])
            elif y == lip_y:
                # Smooth wet undercut underside of mineral lip
                if u > 0.72 or lip_rt < lip_y:
                    col = R_RGB[0] if cl_n > 0.38 else V_RGB[3]
                else:
                    col = S_RGB[0] if cl_n > 0.35 else R_RGB[1]
            elif y == lip_y - 1:
                if (idx_rt != c_idx and u > 0.78) or u > 0.84:
                    col = S_RGB[0]
                elif u < 0.55 and min_grain > 0.44:
                    col = S_RGB[2] if cl_n > 0.42 else S_RGB[1]
                else:
                    col = S_RGB[1] if cl_n > 0.38 else S_RGB[0]
            else:
                # Rounded front face of wet silver-blue mineral cap (y = 3..lip_y-2)
                joint_cleft = idx_rt != c_idx and u > 0.82
                if joint_cleft:
                    col = S_RGB[0] if y <= 4 else R_RGB[0]
                elif y == 3 and u < 0.66:
                    col = S_RGB[4] if min_grain > 0.52 else S_RGB[3]
                elif u < 0.56:
                    col = S_RGB[3] if (min_grain > 0.46 and y <= 5) else S_RGB[2]
                elif u < 0.80:
                    col = S_RGB[2] if min_grain > 0.48 else S_RGB[1]
                else:
                    col = S_RGB[1] if y <= 4 else S_RGB[0]

            img[y, x] = col

        # Bold 2-3px deep abyssal-teal (#0c1522 / #132234) overhang cast shadow!
        if lip_y + 1 < H:
            img[lip_y + 1, x] = V_RGB[0]
        if lip_y + 2 < H:
            img[lip_y + 2, x] = V_RGB[0] if (u > 0.45 or lip_y >= 8) else V_RGB[1]
        if lip_y + 3 < H and (lip_y >= 8 or u > 0.50):
            img[lip_y + 3, x] = V_RGB[1] if u > 0.62 else V_RGB[2]


# ---------------------------------------------------------------------------
# MOIST SEA-MOSS CUSHIONS & LUMINOUS AQUAMARINE CRYSTAL VEINS
# ---------------------------------------------------------------------------
def paint_sea_moss_cushion(
    img: np.ndarray, b_idx: np.ndarray, cx: int, target_y: int, width: int, seed: int
) -> None:
    """Paint a plush, damp river/sea-moss cushion nestled cleanly along a boulder shelf."""
    H, W, _ = img.shape
    half = width // 2

    raw_ys: list[int] = []
    for dx in range(-half, width - half):
        px = (cx + dx) % W
        found_y = target_y
        for py in range(max(13, target_y - 4), min(H - 11, target_y + 5)):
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

        # Rounded plump moss cushion dome (smooth 2-3px tall pillow, zero spiky 1px thorns!)
        dome = math.sin(u * math.pi)
        top_h = 3 if (dome > 0.78 and width >= 7) else (2 if dome > 0.34 else 1)

        for dy in range(-top_h, 1):
            py = sy + dy
            if not (12 <= py < H - 10):
                continue
            if dy == -top_h:
                col = A_RGB[3] if (u < 0.54 and top_h >= 2) else A_RGB[2]
            elif dy == -1 and top_h >= 2:
                col = A_RGB[2] if u < 0.48 else A_RGB[1]
            else:
                col = A_RGB[1] if u < 0.32 else A_RGB[0]
            img[py, px] = col

        if 13 <= sy + 1 < H - 9:
            img[sy + 1, px] = V_RGB[0] if 0.25 <= u <= 0.75 else V_RGB[1]


# ---------------------------------------------------------------------------
# CORE ZORA WATER-WORN AZURE-SLATE & LUMINOUS VEIN SHADING ENGINE
# ---------------------------------------------------------------------------
def shade_zora_rock_pixel(
    x: int,
    y: int,
    W: int,
    H: int,
    boulders: list[RiverBoulder],
    b_idx: np.ndarray,
    b_sec: np.ndarray,
    b_margin: np.ndarray,
    b_grain: np.ndarray,
    b_micro: np.ndarray,
    foot_start: float,
    foot_span: float,
    seed: int,
    periodic: bool = True,
    global_bias: float = 0.0,
) -> tuple[int, int, int]:
    """Compute locked Zora azure-slate rock color (V0..V3, R0..R6) + subtle luminous crystal seams."""
    bi = int(b_idx[y, x])
    si = int(b_sec[y, x])
    b = boulders[bi]
    b_other = boulders[si]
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
        toe_v = foot_start - 0.3 + 1.8 * math.cos(2.0 * math.pi * x / W * 3.0 + seed * 0.1)
        toe_y = (1.0 - var_mix) * toe_s + var_mix * toe_v
    else:
        toe_y = foot_start + 1.4 * math.sin(x * 0.22 + seed * 0.1)
    base_depth = max(0.0, (y - toe_y) / max(1.0, foot_span))

    # Deep abyssal-teal water-carved boulder clefts & glowing Lanayru luminous-stone veins!
    fissure_thresh = 1.04
    if dy > 0.24:
        fissure_thresh = 1.44
    elif dx > 0.36:
        fissure_thresh = 1.24

    if margin < fissure_thresh:
        # Check if this rock cleft hosts a tucked Lanayru luminous-stone aquamarine vein!
        has_vein = (b.luminous_seam or b_other.luminous_seam) and (15 <= y <= H - 15) and (base_depth < 0.15)
        if has_vein:
            # Continuous sinuous vein window along the cleft so it forms a sleek glowing seam, not dots!
            vein_wave = math.sin(x * 0.24 + y * 0.19 + (bi + si) * 1.7)
            if vein_wave > 0.18 and (not periodic or (8 <= x <= W - 9)):
                if margin < 0.28:
                    return A_RGB[4] if (vein_wave > 0.72 and grain > 0.10) else A_RGB[3]
                elif margin < 0.62:
                    return A_RGB[2] if vein_wave > 0.42 else A_RGB[1]
                elif margin < 0.96:
                    return A_RGB[0]

        # Crisp deep abyssal-teal crevice ink (V0 #0c1522 & V1 #132234 ensure rich Fable-DNA dark_pct!)
        if margin < 0.64 or base_depth > 0.42:
            return V_RGB[0] if (margin < 0.34 or base_depth > 0.68) else V_RGB[1]
        elif margin < 1.02:
            return V_RGB[1] if (dy > -0.14 or dx > 0.12 or base_depth > 0.18) else V_RGB[2]
        else:
            return V_RGB[2] if (dy > 0.10 or dx > 0.20 or base_depth > 0.12) else V_RGB[3]

    # Overhang cast shadow from upper rounded boulder onto lower rock shoulder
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
        return V_RGB[0] if (base_depth > 0.30 or dx > 0.10) else V_RGB[1]
    if overhang_shadow == 2:
        return V_RGB[1] if (dx > 0.12 or base_depth > 0.24) else V_RGB[2]
    if overhang_shadow == 1 and base_depth < 0.45:
        return V_RGB[2] if dx > 0.28 else V_RGB[3]

    # Smooth water-polished 3D dome & fluid river-current mineral banding
    ridge_curve = b.ridge_x + 0.14 * math.sin(dy * 2.2 + b.cx * 0.16) - dy * b.tilt * 0.35
    crown_curve = b.crown_y + 0.12 * (dx * dx) + 0.06 * math.cos(dx * 2.2 + b.cy * 0.14) + dx * 0.10

    # Gentle curving water-worn mineral flow veins inside the azure-slate boulder
    flow_phase = (y * 0.34) + dx * (0.75 + b.tilt * 1.2) - (dx * dx) * 0.45 + b.cx * 0.19
    mineral_flow = (
        math.sin(flow_phase) * 0.58
        + math.sin(flow_phase * 1.9 + dy * 0.8) * 0.26
    )

    # Spherical wet specular reflection peak on upper-left rounded boulder dome
    spec_d = math.sqrt(((dx + 0.28) * 1.05) ** 2 + ((dy + 0.38) * 1.25) ** 2)
    wet_sheen = max(0.0, 1.0 - spec_d / 0.72) * 1.15

    if dy < crown_curve:
        # Glistening wet upper boulder dome (#b0d2de / #8eb8c8 / #729fb2)
        dome_t = (crown_curve - dy) / max(0.20, abs(crown_curve + 0.95))
        shade = 4.95 + dome_t * 1.15 - max(0.0, dx - 0.18) * 1.35 + wet_sheen * 0.75 + mineral_flow * 0.40
    elif dx < ridge_curve:
        # Sunlit water-smoothed west/front boulder face (#8eb8c8 -> #729fb2 -> #5b889e -> #48728a)
        shade = 4.15 - (dy - crown_curve) * 1.42 - (ridge_curve - dx) * 0.26 + wet_sheen * 0.85 + mineral_flow * 0.74
    else:
        # Cool shaded east/riverward boulder flank (#48728a -> #395e76 -> #2d4c63 -> #28455e)
        flank_t = (dx - ridge_curve) / max(0.35, 1.0 - ridge_curve)
        shade = 3.20 - flank_t * 2.15 - max(0.0, dy) * 1.50 + wet_sheen * 0.35 + mineral_flow * 0.68

    # Water-eddied concave hollow pocket inside recessed boulders
    if b.hollow > 0.1:
        hol_d = math.sqrt((dx * 1.12) ** 2 + ((dy - 0.04) * 1.30) ** 2)
        if hol_d < 0.70:
            shade -= b.hollow * (1.0 - hol_d / 0.70) * 2.65

    # Soft water-polished wet highlight along facet ridge
    if abs(dx - ridge_curve) < 0.11 and crown_curve <= dy < 0.38 and base_depth < 0.15:
        shade += 0.62

    # Subtle pearl-silver wet mineral band across large river boulders
    pearl_band = dy + 0.10 + 0.10 * math.sin(dx * 2.6 + b.cx) + dx * (b.tilt * 0.38)
    if -0.06 < pearl_band < 0.05 and -0.56 < dx < 0.42 and b.ry >= 10.4 and base_depth < 0.12:
        shade += 0.82

    shade += b.tone_bias * 1.22 + global_bias + grain * 1.02 + micro * 0.42

    # Wet rim bevels & smooth deep undercuts at boulder boundaries
    if protruding_brow and dy < -0.24:
        shade = max(shade, 5.35 + global_bias + grain * 0.55 + micro * 0.25)
    if bi_lt1 != bi and margin < 2.1 and dx < -0.05 and base_depth < 0.20:
        shade += 0.65
    if (bi_dn1 != bi or bi_dn2 != bi) and dy > 0.32:
        shade = min(shade, 0.75 + global_bias * 0.5 + grain * 0.38)
    if bi_rt1 != bi and margin < 1.9 and dx > 0.22:
        shade = min(shade, 0.95 + global_bias * 0.5 + grain * 0.32)

    # Deep abyssal-teal river foot shade (y=81..95 plunges smoothly into #132234 & #0c1522!)
    if base_depth > 0.0:
        shade = shade * max(0.0, 1.0 - base_depth * 0.92) - base_depth * 4.95

    if shade < -0.88:
        return V_RGB[0]
    elif shade < -0.14:
        return V_RGB[1]
    elif shade < 0.20:
        return V_RGB[2]
    elif shade < 0.56:
        return V_RGB[3]
    else:
        ri = int(round(max(0.0, min(6.0, shade - 0.50))))
        return R_RGB[ri]


def render_face_panel(
    W: int,
    H: int,
    boulders: list[RiverBoulder],
    moss_specs: list[tuple[int, int, int]],
    variant: int,
    seed: int,
) -> np.ndarray:
    """Render an opaque 64x96 or 64x48 horizontally seamless Zora cliff face panel."""
    rgba = np.zeros((H, W, 4), dtype=np.uint8)
    rgb = np.zeros((H, W, 3), dtype=np.uint8)

    b_idx = np.zeros((H, W), dtype=np.int32)
    b_sec = np.zeros((H, W), dtype=np.int32)
    b_margin = np.zeros((H, W), dtype=np.float32)
    b_grain = np.zeros((H, W), dtype=np.float32)
    b_micro = np.zeros((H, W), dtype=np.float32)

    for y in range(H):
        for x in range(W):
            bi, _, _, margin, si, gr, mc = zora_boulder_field(
                x, y, boulders, seed, period_x=W, periodic=True
            )
            b_idx[y, x] = bi
            b_sec[y, x] = si
            b_margin[y, x] = margin
            b_grain[y, x] = gr
            b_micro[y, x] = mc

    foot_start = 82.0 if H == 96 else 36.8
    foot_span = 11.8 if H == 96 else 9.8

    for y in range(H):
        for x in range(W):
            rgb[y, x] = shade_zora_rock_pixel(
                x, y, W, H, boulders, b_idx, b_sec, b_margin, b_grain, b_micro,
                foot_start=foot_start, foot_span=foot_span, seed=seed, periodic=True,
            )

    paint_wet_mineral_lip(rgb, variant=variant, seed=seed, max_lip=9.0 if H == 96 else 7.8)

    for idx, (mx, my, mw) in enumerate(moss_specs):
        paint_sea_moss_cushion(rgb, b_idx, mx, my, mw, seed + idx * 59)

    rgba[:, :, :3] = rgb
    rgba[:, :, 3] = 255
    return rgba


# ---------------------------------------------------------------------------
# LOBE (64x96 RGBA) & LOBE-96 (64x128 RGBA) — TRANSPARENT TOP PLATEAU CAP!
# ---------------------------------------------------------------------------
def render_lobe_piece(H: int, rock_span: int, seed: int) -> np.ndarray:
    """Render lobe.png (64x96, rock_span=62) or lobe-96.png (64x128, rock_span=96).

    CRITICAL ENGINE CONTRACT:
      - Semi-circular top plateau cap ABOVE the curved silver-blue mineral rim `rim_top[x]`
        is strictly TRANSPARENT (alpha = 0) so `sheerPaint.ts` `lobeEdge()` detects
        the exact cliff start!
      - Sunlit left (x=0..31), shaded darker right curving flank (x=32..63).
    """
    W = 64
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    # Smooth water-carved U-shaped promontory rim: outer wings at y=5..6 curving down to y=25 at center
    rim_top: list[int] = []
    for x in range(W):
        nx = (x - 31.5) / 31.5
        arc = math.sqrt(max(0.0, 1.0 - nx * nx * 0.92))
        swell = math.sin(x * 0.25 + seed * 0.1) * 0.55
        ry = int(round(5.0 + 20.0 * arc + swell))
        rim_top.append(max(4, min(26, ry)))

    boulders: list[RiverBoulder] = []
    n_tiers = 4 if rock_span <= 66 else 5
    for tier in range(n_tiers):
        ty_base = 22.0 + tier * (rock_span / float(n_tiers))
        if tier % 2 == 0:
            boulders.extend([
                RiverBoulder(cx=12.5, cy=ty_base - 2.5, rx=13.8, ry=9.8,  z=1.36, tilt=0.18,  ridge_x=0.04,  crown_y=-0.40, tone_bias=0.22),
                RiverBoulder(cx=32.0, cy=ty_base + 2.0, rx=14.4, ry=10.6, z=1.48, tilt=-0.04, ridge_x=-0.14, crown_y=-0.42, tone_bias=0.08, luminous_seam=(tier == 2)),
                RiverBoulder(cx=51.5, cy=ty_base - 2.5, rx=13.8, ry=9.8,  z=1.20, tilt=-0.20, ridge_x=-0.28, crown_y=-0.38, tone_bias=-0.28),
            ])
        else:
            boulders.extend([
                RiverBoulder(cx=7.5,  cy=ty_base - 4.0, rx=10.4, ry=9.2,  z=1.24, tilt=0.22,  ridge_x=0.06,  crown_y=-0.38, tone_bias=0.24),
                RiverBoulder(cx=23.5, cy=ty_base + 1.0, rx=13.2, ry=10.4, z=1.46, tilt=0.08,  ridge_x=-0.10, crown_y=-0.40, tone_bias=0.16, luminous_seam=(tier == 1)),
                RiverBoulder(cx=41.5, cy=ty_base + 1.5, rx=13.2, ry=10.4, z=1.36, tilt=-0.10, ridge_x=-0.22, crown_y=-0.38, tone_bias=-0.14),
                RiverBoulder(cx=56.5, cy=ty_base - 4.0, rx=10.4, ry=9.2,  z=1.14, tilt=-0.22, ridge_x=-0.30, crown_y=-0.36, tone_bias=-0.32),
            ])

    b_idx = np.zeros((H, W), dtype=np.int32)
    b_sec = np.zeros((H, W), dtype=np.int32)
    b_margin = np.zeros((H, W), dtype=np.float32)
    b_grain = np.zeros((H, W), dtype=np.float32)
    b_micro = np.zeros((H, W), dtype=np.float32)

    for y in range(H):
        for x in range(W):
            bi, _, _, margin, si, gr, mc = zora_boulder_field(
                x, y, boulders, seed, period_x=W, periodic=False
            )
            b_idx[y, x] = bi
            b_sec[y, x] = si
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

        # Smooth cylindrical wrap lighting: sunlit wet azure left (x=0..31), deep shaded right (x=32..63)
        turn_bias = -1.18 * nx - 0.38 * max(0.0, nx)
        lip_h = 6 if abs(nx) < 0.80 else 5

        for y in range(y0, y1):
            rel_y = y - y0
            foot_d = max(0.0, (rel_y - (rock_span - 13.8)) / 12.6)

            if rel_y < lip_h:
                cl = hash2(x // 2, rel_y, seed + 97)
                # Subtle damp sea-moss tuft on sunlit left curve of rim
                if 1 <= rel_y <= 2 and (-0.58 <= nx <= -0.24):
                    col = A_RGB[3] if rel_y == 1 else A_RGB[1]
                elif rel_y == 0:
                    col = S_RGB[4] if nx < 0.15 else (S_RGB[3] if nx < 0.55 else S_RGB[1])
                elif rel_y <= 2:
                    if nx < -0.12:
                        col = S_RGB[4] if cl > 0.38 else S_RGB[3]
                    elif nx < 0.35:
                        col = S_RGB[3] if cl > 0.42 else S_RGB[2]
                    else:
                        col = S_RGB[1] if cl > 0.42 else S_RGB[0]
                elif rel_y < lip_h - 1:
                    col = S_RGB[2] if nx < -0.05 else (S_RGB[1] if nx < 0.42 else S_RGB[0])
                else:
                    col = S_RGB[0] if nx < 0.22 else R_RGB[0]
            elif rel_y < lip_h + 2:
                col = V_RGB[0] if (rel_y == lip_h or nx > 0.12) else V_RGB[1]
            else:
                col = shade_zora_rock_pixel(
                    x, y, W, H, boulders, b_idx, b_sec, b_margin, b_grain, b_micro,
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
# CORNER (64x96 RGBA) — 45° WATER-WORN AZURE BLUFF CORNER
# ---------------------------------------------------------------------------
def render_corner_piece(seed: int = 509) -> np.ndarray:
    """Render corner.png (64x96 RGBA): water-smoothed 45° Zora azure-slate bluff corner."""
    W, H = 64, 96
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    boulders = [
        RiverBoulder(cx=20.0, cy=21.5, rx=16.8, ry=10.0, z=1.48, tilt=0.22,  ridge_x=0.32,  crown_y=-0.42, tone_bias=0.22),
        RiverBoulder(cx=48.0, cy=19.5, rx=14.6, ry=9.4,  z=1.22, tilt=-0.24, ridge_x=-0.26, crown_y=-0.38, tone_bias=-0.28),
        RiverBoulder(cx=13.5, cy=41.5, rx=12.8, ry=10.8, z=1.34, tilt=0.24,  ridge_x=0.10,  crown_y=-0.40, tone_bias=0.24),
        RiverBoulder(cx=34.0, cy=42.5, rx=14.4, ry=11.8, z=1.56, tilt=-0.06, ridge_x=-0.10, crown_y=-0.42, tone_bias=0.10, luminous_seam=True),
        RiverBoulder(cx=53.5, cy=40.5, rx=11.4, ry=10.4, z=1.16, tilt=-0.26, ridge_x=-0.28, crown_y=-0.36, tone_bias=-0.34),
        RiverBoulder(cx=22.0, cy=63.0, rx=16.0, ry=11.0, z=1.50, tilt=0.18,  ridge_x=0.28,  crown_y=-0.40, tone_bias=0.18, luminous_seam=True),
        RiverBoulder(cx=47.5, cy=61.5, rx=14.8, ry=10.8, z=1.26, tilt=-0.24, ridge_x=-0.26, crown_y=-0.38, tone_bias=-0.32),
        RiverBoulder(cx=18.5, cy=82.5, rx=14.2, ry=13.4, z=1.24, tilt=0.16,  ridge_x=0.08,  crown_y=-0.38),
        RiverBoulder(cx=35.5, cy=83.5, rx=13.0, ry=13.8, z=1.38, tilt=-0.05, ridge_x=-0.10, crown_y=-0.40),
        RiverBoulder(cx=51.0, cy=81.0, rx=12.4, ry=13.0, z=1.12, tilt=-0.20, ridge_x=-0.26, crown_y=-0.36, tone_bias=-0.36),
    ]

    b_idx = np.zeros((H, W), dtype=np.int32)
    b_sec = np.zeros((H, W), dtype=np.int32)
    b_margin = np.zeros((H, W), dtype=np.float32)
    b_grain = np.zeros((H, W), dtype=np.float32)
    b_micro = np.zeros((H, W), dtype=np.float32)

    for y in range(H):
        for x in range(W):
            bi, _, _, margin, si, gr, mc = zora_boulder_field(
                x, y, boulders, seed, period_x=W, periodic=False
            )
            b_idx[y, x] = bi
            b_sec[y, x] = si
            b_margin[y, x] = margin
            b_grain[y, x] = gr
            b_micro[y, x] = mc

    for x in range(W):
        dx_c = abs(x - 31.5)
        chamfer = max(0.0, dx_c - 6.0) * 0.45
        swell = int(round(math.sin(x * 0.3 + 0.7) * 0.7))
        y_top = max(3, int(round(16.5 - chamfer)) + swell)
        y_bot = min(H, int(round(95.0 - chamfer * 0.80)) + swell)

        x_trim = 2 if (x in (0, 63) and hash2(x, 19, seed) > 0.35) else 0
        is_east = x >= 33
        bias = 0.24 if x < 29 else (-0.54 if x > 35 else (0.24 - (x - 29) * 0.13))

        for y in range(y_top + x_trim, y_bot - x_trim):
            rel_y = y - y_top
            if rel_y < 6:
                if rel_y == 0:
                    col = S_RGB[4] if not is_east else S_RGB[2]
                elif rel_y <= 2:
                    col = S_RGB[3] if not is_east else S_RGB[1]
                elif rel_y <= 4:
                    col = S_RGB[2] if not is_east else S_RGB[0]
                else:
                    col = S_RGB[0] if not is_east else R_RGB[0]
            elif rel_y < 8:
                col = V_RGB[0] if (rel_y == 6 or is_east) else V_RGB[1]
            else:
                col = shade_zora_rock_pixel(
                    x, y, W, H, boulders, b_idx, b_sec, b_margin, b_grain, b_micro,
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
def render_side_piece(face_ref: np.ndarray, seed: int = 613) -> np.ndarray:
    """Render side.png (32x96 RGBA): x=0..15 sunlit west flank, x=16..31 shaded east flank."""
    W, H = 32, 96
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    rock_index = {c: i for i, c in enumerate(ROCK11_RGB)}
    cap_index = {c: i for i, c in enumerate(S_RGB)}
    aqua_index = {c: i for i, c in enumerate(A_RGB)}

    def shift_col(c: tuple[int, int, int], step: int) -> tuple[int, int, int]:
        if c in rock_index:
            return ROCK11_RGB[max(0, min(len(ROCK11_RGB) - 1, rock_index[c] + step))]
        if c in cap_index:
            return S_RGB[max(0, min(len(S_RGB) - 1, cap_index[c] + (1 if step > 0 else -1 if step < 0 else 0)))]
        if c in aqua_index:
            return A_RGB[max(0, min(len(A_RGB) - 1, aqua_index[c] + (1 if step > 0 else -1 if step < 0 else 0)))]
        return c

    for y in range(H):
        # Smooth water-worn outer contour (1px gentle river-carved undulation)
        w_jut = 0 if (value_noise_2d(1.0, y, 5.0, 9.5, seed) >= 0.30) else 1
        e_jut = 0 if (value_noise_2d(29.0, y, 5.0, 9.5, seed + 37) >= 0.30) else 1

        # West sunlit flank (x = w_jut .. 15)
        for x in range(w_jut, 16):
            src_x = (x + 14) % 64
            base_c = tuple(int(v) for v in face_ref[y, src_x, :3])
            if x == w_jut:
                c = V_RGB[1] if y > 80 else (S_RGB[3] if y <= 6 else R_RGB[1])
            elif x == w_jut + 1 and 8 < y < 80:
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
# RIM (48x16 RGBA) — 0..15 NORTH, 16..31 WEST, 32..47 EAST WET MINERAL RIM
# ---------------------------------------------------------------------------
def render_rim_piece(seed: int = 719) -> np.ndarray:
    """Render rim.png (48x16 RGBA): 0..15 north, 16..31 west, 32..47 east wet mineral rim."""
    W, H = 48, 16
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    # 1) North wet silver-blue mineral & sea-moss rim (x=0..15, y=0 outer cliff lip, fading transparent inside)
    for x in range(16):
        wave = value_noise_periodic_x(x, 1.0, 16, 4.5, 4.0, seed)
        reach = 5 + int(round(wave * 2.2))  # 5..7px deep
        for y in range(reach):
            if y == 0:
                col = S_RGB[0] if wave < 0.35 else S_RGB[1]
            elif y == 1:
                col = S_RGB[4] if wave > 0.38 else S_RGB[3]
            elif y == 2:
                # Subtle moist sea-moss cushion fleck on north mineral lip
                if 5 <= x <= 9:
                    col = A_RGB[2] if x in (6, 7) else A_RGB[1]
                else:
                    col = S_RGB[3] if wave > 0.44 else S_RGB[2]
            elif y == 3:
                col = A_RGB[0] if (6 <= x <= 8) else (S_RGB[2] if ((x // 2) % 3 != 0) else S_RGB[1])
            else:
                if hash2(x // 2, y, seed + 13) < 0.34 and y == reach - 1:
                    continue
                col = S_RGB[1] if y == 4 else S_RGB[2]
            rgba[y, x, :3] = col
            rgba[y, x, 3] = 255

    # 2) West sunlit wet mineral rim (x=16..31, dx=x-16=0 outer west edge, fading inward to transparent)
    for y in range(16):
        wave = value_noise_periodic_x(y, 2.0, 16, 4.5, 4.0, seed + 29)
        reach = 5 + int(round(wave * 2.2))
        for dx in range(reach):
            x = 16 + dx
            if dx == 0:
                col = S_RGB[1]
            elif dx == 1:
                col = S_RGB[4]
            elif dx == 2:
                col = S_RGB[4] if wave > 0.46 else S_RGB[3]
            elif dx == 3:
                col = S_RGB[2]
            else:
                if hash2(dx, y // 2, seed + 43) < 0.34 and dx == reach - 1:
                    continue
                col = S_RGB[2] if dx == 4 else S_RGB[1]
            rgba[y, x, :3] = col
            rgba[y, x, 3] = 255

    # 3) East shaded wet mineral rim (x=32..47, de=47-x=0 outer east edge, fading inward to transparent)
    for y in range(16):
        wave = value_noise_periodic_x(y, 3.0, 16, 4.5, 4.0, seed + 61)
        reach = 5 + int(round(wave * 2.2))
        for de in range(reach):
            x = 47 - de
            if de == 0:
                col = V_RGB[3] if wave < 0.42 else R_RGB[0]
            elif de == 1:
                col = S_RGB[1] if wave > 0.45 else S_RGB[0]
            elif de == 2:
                col = S_RGB[1]
            elif de == 3:
                col = S_RGB[2] if wave > 0.50 else S_RGB[1]
            else:
                if hash2(de, y // 2, seed + 79) < 0.36 and de == reach - 1:
                    continue
                col = S_RGB[1]
            rgba[y, x, :3] = col
            rgba[y, x, 3] = 255

    return rgba


# ---------------------------------------------------------------------------
# DROP (64x48 RGBA) — DEEP MISTY WATERFALL GORGE UNDERSIDE TO #0c1522 & ALPHA 0
# ---------------------------------------------------------------------------
def render_drop_piece(seed: int = 823) -> np.ndarray:
    """Render drop.png (64x48 RGBA): water-carved gorge underside fading to #0c1522 & transparent bottom."""
    W, H = 64, 48
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    for x in range(W):
        # Smooth water-streamed basal buttresses plunging into misty abyss (horizontally periodic over 64px)
        rib1 = math.sin(2.0 * math.pi * x / 64.0 * 3.0 + 0.5)
        rib2 = math.cos(2.0 * math.pi * x / 64.0 * 4.0 + 1.3)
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
                col = V_RGB[0]  # #0c1522 deepest abyssal-teal void

            rgba[y, x, :3] = col
            rgba[y, x, 3] = 255

    return rgba


# ---------------------------------------------------------------------------
# STAIRS-1 (32x80 OPAQUE) & STAIRS-2 (32x160 OPAQUE) — ZORA SILVER-PEARL STAIRS
# ---------------------------------------------------------------------------
def render_zora_stairs(H: int, face_ref: np.ndarray, seed: int = 919) -> np.ndarray:
    """Render stairs-1.png (32x80 opaque) or stairs-2.png (32x160 opaque).

    Elegant Zora's Domain silver-pearl carved stone staircase featuring:
      - Water-worn azure-slate cliff shoulders (x=0..4, x=27..31) fusing cleanly into cliff walls
      - Sculpted silver-pearl Zora fin balustrades (x=5..7, x=24..26) with continuous luminous
        aquamarine crystal side channel inlays!
      - Graceful curved-nosing silver-pearl treads (x=8..23) + luminous Zora crest mid-landing on stairs-2!
    """
    W = 32
    rgba = np.zeros((H, W, 4), dtype=np.uint8)
    rgb = np.zeros((H, W, 3), dtype=np.uint8)

    # 1. Outer azure-slate cliff shoulders mapped from face_ref
    for y in range(H):
        fy = int(round(y * 95.0 / max(1, H - 1))) if H == 80 else (
            y if y < 80 else 16 + ((y - 16) % 64) if y < H - 16 else 96 - (H - y)
        )
        fy = max(0, min(95, fy))
        for x in range(0, 6):
            rgb[y, x] = face_ref[fy, x, :3]
        for x in range(26, 32):
            rgb[y, x] = face_ref[fy, 64 - (32 - x), :3]

    # 2. Sleek carved silver-pearl Zora balustrades (x=5..7, x=24..26) with aquamarine crystal inlays!
    for y in range(5, H):
        foot_dark = max(0.0, (y - (H - 12.0)) / 11.0)
        fin_mod = (y - 5) % 16

        # Crisp abyssal-teal rock-cut groove separating boulder wall from sculpted Zora silver rail
        jut_l = 1 if (20 <= (y % 48) <= 30) else 0
        jut_r = 1 if (32 <= (y % 48) <= 42) else 0
        rgb[y, 4 + jut_l] = V_RGB[0] if foot_dark > 0.35 else V_RGB[1]
        rgb[y, 27 - jut_r] = V_RGB[0] if foot_dark > 0.35 else V_RGB[1]

        # Left Zora balustrade (x=5..7): silver-pearl outer molding + glowing aqua crystal channel at x=6!
        for bx in (5, 6, 7):
            if bx <= 4 + jut_l:
                continue
            if fin_mod == 0:
                col = T_RGB[1] if bx == 6 else T_RGB[0]
            elif fin_mod in (1, 2):
                # Sweeping silver-pearl Zora fin cap every 16px
                col = T_RGB[4] if (fin_mod == 1 and bx in (5, 6)) else T_RGB[3]
            elif bx == 6 and 4 <= fin_mod <= 13 and y < H - 13:
                # Sleek continuous luminous aquamarine crystal side inlay!
                pulse = math.sin(y * 0.25)
                col = A_RGB[4] if (fin_mod in (6, 7) and pulse > -0.2) else (A_RGB[3] if fin_mod <= 10 else A_RGB[2])
            else:
                col = T_RGB[3] if bx == 5 else (T_RGB[2] if bx == 6 else T_RGB[0])

            if foot_dark > 0.62:
                col = V_RGB[0] if foot_dark > 0.84 else V_RGB[1]
            elif foot_dark > 0.30 and col not in V_RGB:
                col = T_RGB[0] if bx != 6 else A_RGB[0]
            rgb[y, bx] = col

        # Right Zora balustrade (x=24..26): shaded silver-pearl + glowing aqua crystal channel at x=25!
        for bx in (24, 25, 26):
            if bx >= 27 - jut_r:
                continue
            if fin_mod == 0:
                col = T_RGB[1] if bx == 24 else T_RGB[0]
            elif fin_mod in (1, 2):
                col = T_RGB[4] if (fin_mod == 1 and bx == 24) else T_RGB[2]
            elif bx == 25 and 4 <= fin_mod <= 13 and y < H - 13:
                col = A_RGB[3] if fin_mod in (6, 7) else (A_RGB[2] if fin_mod <= 10 else A_RGB[1])
            else:
                col = T_RGB[2] if bx == 24 else (T_RGB[1] if bx == 25 else T_RGB[0])

            if foot_dark > 0.62:
                col = V_RGB[0] if foot_dark > 0.84 else V_RGB[1]
            elif foot_dark > 0.30 and col not in V_RGB:
                col = T_RGB[0] if bx != 25 else A_RGB[0]
            rgb[y, bx] = col

    # 3. Top silver-pearl & wet mineral threshold + Zora fin newel finials (y = 0..7, x = 5..26)
    for y in range(0, 8):
        for x in range(5, 27):
            if x in (5, 26) and y <= 3:
                rgb[y, x] = S_RGB[4] if y <= 1 else S_RGB[2]
                continue
            if x in (6, 7, 24, 25) and y >= 1:
                # Sculpted Zora fin newel posts with glowing pearl-aqua orb finials!
                if y == 1:
                    rgb[y, x] = T_RGB[4] if x in (6, 24) else T_RGB[3]
                elif y in (2, 3) and x in (6, 25):
                    rgb[y, x] = A_RGB[4] if y == 2 else A_RGB[3]
                elif y <= 5:
                    rgb[y, x] = T_RGB[3] if x in (6, 24) else T_RGB[1]
                else:
                    rgb[y, x] = T_RGB[0] if y == 6 else V_RGB[1]
                continue

            gr = hash2(x // 2, y, seed + 37)
            if y <= 1:
                col = S_RGB[4] if (9 <= x <= 22 and gr > 0.32) else S_RGB[3]
            elif y in (2, 3):
                # Luminous Zora wave-crest inlay centered on top threshold (x=14..17)
                if y == 2 and 14 <= x <= 17:
                    col = A_RGB[4] if x in (15, 16) else A_RGB[2]
                elif y == 3 and x in (15, 16):
                    col = A_RGB[3]
                else:
                    col = T_RGB[4] if (10 <= x <= 21 and gr > 0.36) else T_RGB[3]
            elif y == 4:
                col = T_RGB[4] if 10 <= x <= 21 else T_RGB[3]
            elif y == 5:
                col = T_RGB[2] if 9 <= x <= 22 else T_RGB[1]
            elif y == 6:
                col = T_RGB[0]
            else:
                col = V_RGB[1]
            rgb[y, x] = col

    # 4. Graceful curved-nosing silver-pearl steps (y = 8..H-1, x = 8..23, 5px per elegant Zora step)
    step_h = 5
    for y in range(8, H):
        foot_dark = max(0.0, (y - (H - 11.0)) / 10.5)

        # Grand Zora silver-pearl & aquamarine medallion mid-landing on stairs-2 (y = 74..85)!
        if H == 160 and 74 <= y <= 85:
            ly = y - 74
            for x in range(8, 24):
                dx_c = abs(x - 15.5)
                gr = hash2(x // 2, ly, seed + 99)
                if ly == 0:
                    col = T_RGB[4] if 10 <= x <= 21 else T_RGB[3]
                elif ly <= 7:
                    # Glowing Zora diamond-wave aquamarine medallion in center of mid-landing!
                    med_d = dx_c * 0.85 + abs(ly - 4.0) * 1.35
                    if med_d <= 1.8:
                        col = A_RGB[5] if med_d <= 0.9 else A_RGB[4]
                    elif med_d <= 3.1:
                        col = A_RGB[3] if ly <= 4 else A_RGB[2]
                    elif med_d <= 4.1:
                        col = A_RGB[1]
                    elif x in (8, 23):
                        col = T_RGB[1]
                    else:
                        col = T_RGB[3] if gr > 0.30 else T_RGB[2]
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

        for x in range(8, 24):
            dx_c = abs(x - 15.5)
            gr = hash2(x // 2, step_idx * 7 + ry, seed + 109)

            if ry == 0:
                # Gleaming pearl-silver nosing (#d2e8f0 / #a5c4d2) with subtle curved center sheen
                if x == 8:
                    col = T_RGB[1]
                elif dx_c <= 5.6:
                    col = T_RGB[4]
                elif dx_c <= 7.0:
                    col = T_RGB[3] if gr > 0.30 else T_RGB[2]
                else:
                    col = T_RGB[2]
            elif ry == 1:
                if x == 8:
                    col = T_RGB[0]
                elif x in (10, 21) and step_idx % 2 == 0:
                    # Delicate aquamarine side runner pearls along tread edges!
                    col = A_RGB[3] if x == 10 else A_RGB[2]
                elif dx_c <= 5.6:
                    col = T_RGB[3] if gr > 0.34 else T_RGB[2]
                else:
                    col = T_RGB[2] if x < 23 else T_RGB[1]
            elif ry == 2:
                if x in (8, 9, 23):
                    col = T_RGB[0]
                else:
                    col = T_RGB[2] if (dx_c <= 4.5 and gr > 0.42) else T_RGB[1]
            elif ry == 3:
                col = V_RGB[2] if x in (8, 23) else T_RGB[0]
            else:
                col = V_RGB[1] if (x <= 9 or x == 23 or gr < 0.40) else V_RGB[2]

            if foot_dark > 0.70:
                col = V_RGB[0] if (ry >= 3 or x in (8, 23)) else V_RGB[1]
            elif foot_dark > 0.36:
                if col in (T_RGB[4], T_RGB[3], A_RGB[3], A_RGB[2]):
                    col = T_RGB[1]
                elif col in (T_RGB[2], T_RGB[1]):
                    col = T_RGB[0]
                elif col == T_RGB[0]:
                    col = V_RGB[2]
                elif col == V_RGB[2]:
                    col = V_RGB[1]

            rgb[y, x] = col

    rgba[:, :, :3] = rgb
    rgba[:, :, 3] = 255
    return rgba


# ---------------------------------------------------------------------------
# FALLS (192x64 RGBA) — 4-FRAME LUMINOUS ZORA DOMAIN TURQUOISE-PEARL WATERFALL
# ---------------------------------------------------------------------------
def render_falls_piece(seed: int = 1013) -> np.ndarray:
    """Render falls.png (192x64 RGBA): 4 animated 48x64 frames of Zora turquoise-pearl waterfall.

    Contract:
      - x_local = 7..40: sparkling white-aqua crest y=0..15, cascading turquoise-silver streaks y=16..47
      - billowing misty splash y=48..63 (x_local = 2..45)
    """
    W, H = 192, 64
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    for frame in range(4):
        ox = frame * 48
        phase_y = frame * 8  # exact 8px shift per frame over 32px vertical repeat!

        for lx in range(48):
            x = ox + lx

            # 1) Sparkling white-aqua Zora crest (y = 0..15, x_local = 7..40)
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
                        col = A_RGB[0] if (edge_l < 2 or edge_r < 3) else A_RGB[1]
                    elif y < 8:
                        if edge_r == 0:
                            col = A_RGB[0]
                        elif edge_r <= 2:
                            col = A_RGB[1]
                        elif rip > 0.36 and s_col > 0.58:
                            col = A_RGB[5]  # #ebfcfa pearl-white crest sparkle!
                        elif rip > 0.12 or s_col > 0.48:
                            col = A_RGB[4]
                        else:
                            col = A_RGB[3] if s_col > 0.32 else A_RGB[2]
                    else:
                        # Brilliant white-aqua breaking waterfall lip (y = 8..15)
                        if edge_r == 0:
                            col = A_RGB[0]
                        elif edge_r <= 2:
                            col = A_RGB[2] if s_col > 0.50 else A_RGB[1]
                        elif edge_l == 0:
                            col = A_RGB[3]
                        elif (s_col > 0.58 and 8 <= y <= 13) or (9 <= y <= 11 and rip > 0.15):
                            col = A_RGB[5]  # #ebfcfa sparkling crest foam
                        elif s_col > 0.38 or rip > -0.20:
                            col = A_RGB[4]
                        elif s_col > 0.24:
                            col = A_RGB[3]
                        else:
                            col = A_RGB[2]
                    rgba[y, x, :3] = col
                    rgba[y, x, 3] = 255

            # 2) Cascading turquoise-silver water streaks (y = 16..47, x_local = 7..40, seamless 32px loop!)
            if 7 <= lx <= 40:
                edge_l = lx - 7
                edge_r = 40 - lx
                for y in range(16, 48):
                    py = (y - 16 - phase_y) % 32
                    s1 = value_noise_periodic_x(py, lx * 1.35, 32, 5.2, 2.3, seed + 13)
                    s2 = value_noise_periodic_x(py, lx * 0.75 + 6.0, 32, 10.0, 3.4, seed + 31)
                    flow = s1 * 0.64 + s2 * 0.36

                    if edge_r == 0:
                        col = A_RGB[0]
                    elif edge_r <= 2:
                        col = A_RGB[1] if flow > 0.45 else A_RGB[0]
                    elif edge_l == 0:
                        col = A_RGB[4] if flow > 0.52 else A_RGB[3]
                    else:
                        if flow > 0.73:
                            col = A_RGB[5]  # #ebfcfa sparkling pearl-white water ribbon
                        elif flow > 0.58:
                            col = A_RGB[4]  # #baf2ec luminous seafoam streak
                        elif flow > 0.42:
                            col = A_RGB[3]  # #7ed8d8 glowing aquamarine stream
                        elif flow > 0.28:
                            col = A_RGB[2]  # #4cb0ba rich Zora turquoise body
                        elif flow > 0.17:
                            col = A_RGB[1]  # #308094 deep teal water trough
                        else:
                            col = A_RGB[0]  # #20596e deep shadow streak

                    rgba[y, x, :3] = col
                    rgba[y, x, 3] = 255

            # 3) Billowing misty pearl-aqua plunge-pool splash (y = 48..63, x_local = 2..45)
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
                    if dy_sp < 0.34 and abs(u_sp) < 0.70:
                        col = A_RGB[5] if (bub > 0.42 or dy_sp < 0.16) else A_RGB[4]
                    elif dy_sp < 0.66:
                        col = A_RGB[5] if (bub > 0.72 and abs(u_sp) < 0.40) else (
                            A_RGB[4] if bub > 0.36 else A_RGB[3]
                        )
                    else:
                        col = A_RGB[3] if bub > 0.56 else (A_RGB[2] if bub > 0.28 else A_RGB[1])

                    rgba[y, x, :3] = col
                    rgba[y, x, 3] = 255

    return rgba


# ---------------------------------------------------------------------------
# CAVE-UPPER (32x32 RGBA) & CAVE-LOWER (32x48 RGBA) — ZORA STONE GROTTO ARCH
# ---------------------------------------------------------------------------
def render_cave_pieces(seed: int = 1109) -> tuple[np.ndarray, np.ndarray]:
    """Render cave-upper.png (32x32 RGBA) & cave-lower.png (32x48 RGBA):
    Graceful curved Zora silver-stone grotto arch with luminous aqua keystone & deep dark interior.
    """
    W = 32
    upper = np.zeros((32, W, 4), dtype=np.uint8)
    lower = np.zeros((48, W, 4), dtype=np.uint8)

    # --- CAVE-UPPER (32x32): Sweeping curved Zora silver-pearl arch & luminous aquamarine keystone! ---
    for y in range(32):
        for x in range(W):
            dx = abs(x - 15.5)
            # Rounded water-worn azure rock hood embedding smoothly into cliff boulders
            dome_env = 15.5 - max(0.0, (11.0 - y) * 0.85) - (dx * dx) * 0.008 + (hash2(x // 2, y // 2, seed) - 0.5) * 0.9
            if y < 2 or dx > dome_env:
                continue

            is_right = x >= 16
            gr = hash2(x // 2, y // 2, seed + 19)

            # Elliptical Zora grotto arch geometry centered at (15.5, 31.5) — exact pixel join with cave-lower!
            arch_rx_in = 8.8
            arch_ry_in = 14.5
            r_in = math.sqrt((dx / arch_rx_in) ** 2 + ((max(0.0, 31.5 - y)) / arch_ry_in) ** 2)

            arch_rx_out = 12.0
            arch_ry_out = 20.5
            r_out = math.sqrt((dx / arch_rx_out) ** 2 + ((max(0.0, 31.5 - y)) / arch_ry_out) ** 2)

            # Sculpted luminous aquamarine Zora tear/fin keystone at the arch crown (x=12..19, y=7..17)!
            key_d = dx * 1.15 + abs(y - 12.0) * 0.82
            if key_d <= 3.9 and 6 <= y <= 17:
                if key_d <= 1.2:
                    col = A_RGB[5] if not is_right else A_RGB[4]
                elif key_d <= 2.3:
                    col = A_RGB[4] if not is_right else A_RGB[3]
                elif key_d <= 3.1:
                    col = A_RGB[2] if not is_right else A_RGB[1]
                else:
                    col = T_RGB[4] if (y <= 11 and not is_right) else T_RGB[0]
            elif y >= 18 and r_in < 1.0:
                # Deep abyssal-teal grotto interior (#0c1522) with curved inner stone soffit
                if r_in > 0.84:
                    col = V_RGB[1] if is_right else V_RGB[2]
                else:
                    col = V_RGB[0]
            elif r_out <= 1.035 and y >= 7:
                # Graceful curved Zora silver-pearl arch ring with glowing aqua inlay rib aligned to dx=10.1..10.9!
                if 0.84 <= r_out <= 0.91 and y >= 13:
                    col = A_RGB[3] if not is_right else A_RGB[1]
                elif r_out > 0.95 and y < 25:
                    col = T_RGB[4] if not is_right else T_RGB[1]
                elif r_in < 1.12 and y >= 17:
                    col = T_RGB[1] if is_right else T_RGB[3]
                else:
                    col = (T_RGB[4] if gr > 0.35 else T_RGB[3]) if not is_right else (T_RGB[2] if gr > 0.45 else T_RGB[1])
            else:
                # Water-smoothed azure-slate rock hood surrounding the carved Zora arch
                if dx > dome_env - 1.2:
                    col = V_RGB[2] if is_right else R_RGB[1]
                elif not is_right:
                    col = R_RGB[5] if (y <= 8 and gr > 0.45) else (R_RGB[4] if gr > 0.38 else R_RGB[3])
                else:
                    col = R_RGB[2] if gr > 0.48 else R_RGB[1]

            upper[y, x, :3] = col
            upper[y, x, 3] = 255

    # --- CAVE-LOWER (32x48): Curved Zora silver-pearl jamb columns, aqua crystal ribs & deep interior ---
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
                # Wet silver-pearl & shallow water-sheen grotto threshold sill (y = 45..47)
                if y == 45:
                    col = S_RGB[3] if dx < 5.5 else T_RGB[2]
                elif y == 46:
                    col = A_RGB[1] if dx < 6.0 else T_RGB[0]
                else:
                    col = V_RGB[1] if dx < 8.5 else V_RGB[0]
            elif dx < open_half_w:
                # Deep dark grotto void (#0c1522) with subtle inner rock reflection at base
                if not is_right and (open_half_w - dx) <= 1.3 and y < 42:
                    col = V_RGB[2] if (y % 14 < 9) else V_RGB[1]
                elif is_right and (open_half_w - dx) <= 1.1:
                    col = V_RGB[1]
                elif y >= 42:
                    col = V_RGB[1] if (y >= 43 and dx < 5.8) else V_RGB[0]
                else:
                    col = V_RGB[0]
            elif dx <= 12.4:
                # Fluted silver-pearl Zora jamb pillars with glowing aquamarine vertical inlay channel!
                if 10.1 <= dx <= 10.9 and 4 <= y <= 40:
                    if y in (14, 15, 28, 29):
                        col = A_RGB[4] if not is_right else A_RGB[3]
                    else:
                        col = A_RGB[3] if not is_right else A_RGB[1]
                elif y in (14, 29):
                    col = T_RGB[1] if not is_right else T_RGB[0]
                elif not is_right:
                    col = T_RGB[4] if (dx < 9.8 and gr > 0.30) else T_RGB[3]
                else:
                    col = T_RGB[2] if (dx < 9.8 and gr > 0.45) else T_RGB[1]
            else:
                # Outer water-worn azure-slate cliff rock surround + abyssal foot shade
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

    return upper, lower


# ---------------------------------------------------------------------------
# LADDER (32x64 RGBA), VINE (16x64 RGBA), BRIDGE (80x48 RGBA)
# ---------------------------------------------------------------------------
def render_ladder_piece() -> np.ndarray:
    """Render ladder.png (32x64 RGBA): sleek silver-frame Zora climb ladder with aqua crystal joints.

    Zones (sheerPaint.ts contract):
      - y = 0..15:  Curved silver-pearl Zora fin anchor hooks on plateau rim (y=0..3 transparent)
      - y = 16..47: Exact 32px vertical repeat (silver rails x=8..10 & x=21..23, rungs every 8px)
      - y = 48..63: Bottom 16px tapered silver feet anchored at cliff base
    """
    W, H = 32, 64
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    def put(x: int, y: int, c: tuple[int, int, int]) -> None:
        if 0 <= x < W and 0 <= y < H:
            rgba[y, x, :3] = c
            rgba[y, x, 3] = 255

    # 1. Top plateau curved Zora silver-fin anchor brackets (y = 5..15)
    for rx0 in (8, 21):
        put(rx0 + 1, 5, T_RGB[4])
        put(rx0 + 2, 5, T_RGB[3])
        for y in range(6, 10):
            put(rx0, y, T_RGB[2])
            put(rx0 + 1, y, A_RGB[4] if y == 7 else T_RGB[4])
            put(rx0 + 2, y, T_RGB[1])
            put(rx0 + 3, y, V_RGB[1])
        # Graceful arched silver rail curving over the wet mineral cliff lip (y = 10..15)
        for y in range(10, 16):
            put(rx0 - 1, y, V_RGB[2])
            put(rx0, y, T_RGB[4] if y in (10, 11, 12) else T_RGB[3])
            put(rx0 + 1, y, T_RGB[3] if y <= 12 else T_RGB[2])
            put(rx0 + 2, y, T_RGB[0])
            put(rx0 + 3, y, V_RGB[1])

    # 2. Polished silver-pearl vertical side rails & abyssal drop shadow (y = 16..61)
    for y in range(16, 62):
        for rx0 in (8, 21):
            if y == 61:
                put(rx0, y, V_RGB[1])
                put(rx0 + 1, y, V_RGB[0])
                put(rx0 + 2, y, V_RGB[0])
                continue
            sheen = ((y - 16) % 16) < 6
            put(rx0 - 1, y, V_RGB[2] if y < 56 else V_RGB[1])
            put(rx0, y, T_RGB[4] if sheen else T_RGB[3])
            put(rx0 + 1, y, T_RGB[2] if sheen else T_RGB[1])
            put(rx0 + 2, y, T_RGB[0])
            put(rx0 + 3, y, V_RGB[1])

    # 3. Sleek silver-pearl Zora rungs every 8px (y = 18, 26, 34, 42 [period 32!], 50, 58)
    for ry0 in (18, 26, 34, 42, 50, 58):
        for x in range(7, 25):
            if x in (8, 9, 21, 22):
                # Luminous aquamarine crystal collar rings joining rungs to silver rails!
                put(x, ry0 - 1, T_RGB[3])
                put(x, ry0, A_RGB[4] if x in (8, 21) else A_RGB[2])
                put(x, ry0 + 1, A_RGB[1])
                put(x, ry0 + 2, T_RGB[0])
            elif x in (7, 10, 23, 24):
                if x in (7, 24):
                    put(x, ry0, T_RGB[2] if x == 7 else T_RGB[0])
                    put(x, ry0 + 1, V_RGB[1])
            else:
                # Gleaming sculpted silver-pearl rung (x = 11..20)
                is_center = 14 <= x <= 17
                put(x, ry0 - 1, V_RGB[2])
                put(x, ry0, T_RGB[4] if not is_center else S_RGB[4])
                put(x, ry0 + 1, A_RGB[2] if is_center else T_RGB[2])
                put(x, ry0 + 2, V_RGB[1])

    return rgba


def render_vine_piece() -> np.ndarray:
    """Render vine.png (16x64 RGBA): lush wet river-kelp / Zora water-vine with luminous dew fronds.

    Zones (sheerPaint.ts contract):
      - y = 0..15:  Lush river-kelp crown cushion rooted at wet cliff rim
      - y = 16..47: Exact 32px vertical periodic braided kelp stem + broad frilled aqua fronds
      - y = 48..63: Tapered trailing river-kelp tendril tip
    """
    W, H = 16, 64
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    def put(x: int, y: int, c: tuple[int, int, int]) -> None:
        if 0 <= x < W and 0 <= y < H:
            rgba[y, x, :3] = c
            rgba[y, x, 3] = 255

    # 1. Top wet cliff-rim river-kelp rosette & anchor stem (y = 5..15)
    for y in range(6, 16):
        cx = 7 + int(round(math.sin((y - 16) * 2.0 * math.pi / 16.0) * 1.3))
        if y == 6:
            put(cx, y, A_RGB[3])
            put(cx + 1, y, A_RGB[2])
        elif y <= 9:
            put(cx - 1, y, A_RGB[2])
            put(cx, y, A_RGB[4] if y == 7 else A_RGB[3])
            put(cx + 1, y, A_RGB[1])
            put(cx + 2, y, V_RGB[1])
        else:
            put(cx - 1, y, V_RGB[2])
            put(cx, y, A_RGB[2] if y % 2 == 0 else A_RGB[1])
            put(cx + 1, y, A_RGB[0])
            put(cx + 2, y, V_RGB[1])

    for dx, dy, c in (
        (-3, 11, A_RGB[3]), (-2, 10, A_RGB[4]), (-2, 11, A_RGB[2]), (-1, 12, A_RGB[1]), (-2, 12, A_RGB[0]),
        (2, 11, A_RGB[3]), (3, 12, A_RGB[2]), (2, 12, A_RGB[1]), (3, 13, V_RGB[1]),
    ):
        put(7 + dx, dy, c)

    # 2. Seamless 32px periodic river-kelp vine body (y = 16..47) + tapered trailing tip (y = 48..62)
    for y in range(16, 63):
        phase = ((y - 16) % 32) * (2.0 * math.pi / 16.0)
        cx = 7 + int(round(math.sin(phase) * 1.4))

        if y >= 58:
            if y <= 60:
                put(cx, y, A_RGB[2] if y == 58 else A_RGB[1])
                put(cx + 1, y, A_RGB[0])
                put(cx + 2, y, V_RGB[1])
            else:
                put(cx, y, A_RGB[1] if y == 61 else A_RGB[0])
                put(cx + 1, y, V_RGB[1])
            continue

        # Thick wet braided kelp stalk + abyssal contact shadow
        rib = (y % 4 < 2)
        put(cx - 1, y, V_RGB[2])
        put(cx, y, A_RGB[2] if rib else A_RGB[1])
        put(cx + 1, y, A_RGB[1] if rib else A_RGB[0])
        put(cx + 2, y, V_RGB[1])

        # Glistening kelp nodes every 8px (period-32 aligned!)
        py32 = (y - 16) % 32
        if py32 in (4, 5, 12, 13, 20, 21, 28, 29) and y < 56:
            is_top = (py32 % 8 == 4)
            put(cx - 1, y, A_RGB[3] if is_top else A_RGB[1])
            put(cx, y, A_RGB[4] if is_top else A_RGB[2])
            put(cx + 1, y, A_RGB[1] if is_top else A_RGB[0])
            put(cx + 2, y, V_RGB[1])

        # Broad frilled river-kelp fronds & luminous water-pearls alternating left/right!
        if py32 in (1, 9, 17, 25) and y < 55:
            side = -1 if (py32 in (1, 17)) else 1
            if side < 0:
                put(cx - 2, y - 1, A_RGB[4])
                put(cx - 2, y, A_RGB[3])
                put(cx - 3, y, A_RGB[3])
                put(cx - 4, y + 1, A_RGB[2])
                put(cx - 3, y + 1, A_RGB[2])
                put(cx - 2, y + 1, A_RGB[0])
                put(cx - 4, y + 2, A_RGB[1])
                put(cx - 3, y + 2, V_RGB[1])
            else:
                put(cx + 2, y - 1, A_RGB[4])
                put(cx + 2, y, A_RGB[3])
                put(cx + 3, y, A_RGB[2])
                put(cx + 3, y + 1, A_RGB[2])
                put(cx + 4, y + 1, A_RGB[1])
                put(cx + 2, y + 1, A_RGB[0])
                put(cx + 4, y + 2, A_RGB[0])
                put(cx + 3, y + 2, V_RGB[1])

    return rgba


def render_bridge_piece() -> np.ndarray:
    """Render bridge.png (80x48 RGBA): sleek silver-stone & aqua-ornamented Zora footbridge.

    Exact sheerPaint.ts coordinates:
      - x = 0..31:  Left sculpted Zora silver-fin spire posts (x=5..12) + left arch transition
      - x = 32..47: Center 16px horizontally repeating silver-pearl & aquamarine bridge span
      - x = 48..79: Right arch transition + right Zora silver-fin spire posts (x=67..74)
      - y = 18..37: Polished silver-pearl walkable stone deck (20px tall)
    """
    W, H = 80, 48
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    def put(x: int, y: int, c: tuple[int, int, int]) -> None:
        if 0 <= x < W and 0 <= y < H:
            rgba[y, x, :3] = c
            rgba[y, x, 3] = 255

    def rail_arch_y(x: int, base_y: float) -> int:
        # Smooth sweeping Zora silver rail: periodic over x=24..55 (16px repeat!), rising gracefully to spire posts!
        if x < 24:
            t = (24 - x) / 14.0
            return int(round(base_y - min(1.3, max(0.0, t)) * 3.0))
        elif x > 55:
            t = (x - 55) / 14.0
            return int(round(base_y - min(1.3, max(0.0, t)) * 3.0))
        else:
            return int(round(base_y - 0.55 * math.cos(2.0 * math.pi * (x - 32) / 16.0)))

    # 1. Back sculpted silver-pearl Zora handrail & open fin-tracery balusters (y ~ 6..17)
    for x in range(10, 70):
        ry = rail_arch_y(x, 8.8)
        put(x, ry - 1, T_RGB[4])
        put(x, ry, A_RGB[3] if (x % 4 in (1, 2)) else T_RGB[3])
        put(x, ry + 1, T_RGB[1])

        # Graceful carved silver-pearl Zora balusters every 8px (x % 8 in (3, 4) -> periodic mod 16!)
        xm8 = x % 8
        if 14 <= x <= 65 and xm8 in (3, 4):
            for sy in range(ry + 2, 18):
                if sy == ry + 3 and xm8 == 3:
                    col = A_RGB[4]  # luminous aqua jewel in each baluster!
                else:
                    col = T_RGB[3] if xm8 == 3 else T_RGB[1]
                put(x, sy, col)
            if xm8 == 4:
                for sy in range(ry + 2, 18):
                    put(x + 1, sy, V_RGB[2])

    # 2. Walkable Zora silver-pearl carved stone deck (y = 18..37, x = 8..71)
    # Center x=32..47 has two 8px carved silver-stone slabs (2 * 8 = 16px exact repeat!)
    for x in range(8, 72):
        xm8 = x % 8
        xm16 = (x - 32) % 16
        is_joint = (xm8 == 0) and (14 <= x <= 66)

        for y in range(18, 38):
            gr = hash2((x // 2) % 8, y // 2, 1409)
            if y == 18:
                col = T_RGB[4] if not is_joint else T_RGB[2]
            elif y == 19:
                col = T_RGB[3] if not is_joint else T_RGB[1]
            elif y in (20, 35):
                # Continuous luminous aquamarine inlay border strips framing the silver walkway!
                if is_joint:
                    col = A_RGB[1]
                else:
                    col = A_RGB[4] if (xm8 in (3, 4, 5)) else A_RGB[3]
            elif y == 21:
                col = T_RGB[1]
            elif 27 <= y <= 28 and (xm16 in (7, 8)):
                # Subtle diamond luminous-stone crest inlaid in the center of each 16px span!
                col = A_RGB[4] if y == 27 else A_RGB[2]
            elif y == 36:
                col = T_RGB[4] if not is_joint else T_RGB[2]
            elif y == 37:
                col = T_RGB[1] if not is_joint else T_RGB[0]
            else:
                if is_joint:
                    col = T_RGB[1] if (23 <= y <= 33) else T_RGB[0]
                elif 24 <= y <= 32:
                    col = T_RGB[4] if (gr > 0.56 and xm8 in (2, 3, 4, 5)) else T_RGB[3]
                else:
                    col = T_RGB[3] if gr > 0.45 else T_RGB[2]
            put(x, y, col)

        # Sculpted silver-stone arch fascia & rib vaulting underneath the deck (y = 38..42, periodic mod 16!)
        arch_sag = int(round(1.6 + 1.4 * math.cos(2.0 * math.pi * (x - 32) / 16.0)))
        for dy in range(1, arch_sag + 2):
            uy = 37 + dy
            if uy >= H:
                break
            if dy == 1:
                col = T_RGB[1] if not is_joint else T_RGB[0]
            elif dy == arch_sag + 1:
                col = V_RGB[1]
            else:
                col = A_RGB[2] if (dy == 2 and xm16 in (0, 1, 15)) else T_RGB[0]
            put(x, uy, col)

    # 3. Foreground front sculpted silver-pearl handrail & luminous crystal trim (y ~ 33..37)
    for x in range(10, 70):
        fy = rail_arch_y(x, 33.8)
        put(x, fy - 1, T_RGB[4])
        put(x, fy, A_RGB[4] if (x % 8 in (3, 4)) else T_RGB[3])
        put(x, fy + 1, T_RGB[1])
        if 14 <= x <= 65 and (x % 8 in (3, 4)):
            for sy in range(fy + 2, 37):
                put(x, sy, T_RGB[3] if (x % 8 == 3) else T_RGB[1])

    # 4. Graceful Zora silver-fin spire pillars with glowing pearl-aqua orbs at both cliff rims!
    #    Back spires (y=2..20) and Front spires (y=26..45) at x=6..11 (left) and x=68..73 (right)
    for px0 in (6, 68):
        for py0, py1 in ((2, 20), (26, 45)):
            for y in range(py0, py1 + 1):
                rel = y - py0
                for dx in range(6):
                    x = px0 + dx
                    # Fin-tapered spire crown at top 3 rows!
                    if rel == 0 and dx not in (2, 3):
                        continue
                    if rel == 1 and dx in (0, 5):
                        continue

                    if rel == 0:
                        col = T_RGB[4] if dx == 2 else T_RGB[3]
                    elif rel == 1:
                        col = T_RGB[4] if dx <= 2 else T_RGB[2]
                    elif rel in (3, 4, 5) and dx in (2, 3):
                        # Glowing Zora aquamarine orb set into each silver spire!
                        col = A_RGB[5] if (rel == 3 and dx == 2) else (A_RGB[4] if rel <= 4 else A_RGB[2])
                    elif rel in (9, 10) and 1 <= dx <= 4:
                        col = A_RGB[3] if dx <= 2 else A_RGB[1]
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
    """Build a crisp 2x pixel-art contact sheet showcasing seamless 256px Zora cliff walls + all 19 pieces."""
    CW, CH = 980, 816
    sheet = Image.new("RGBA", (CW, CH), (12, 22, 34, 255))
    draw = ImageDraw.Draw(sheet)

    def paste_2x(arr: np.ndarray, x: int, y: int, label: str | None = None, checker: bool = True) -> None:
        h, w, _ = arr.shape
        w2, h2 = w * 2, h * 2
        if checker:
            chk = np.zeros((h2, w2, 4), dtype=np.uint8)
            yy, xx = np.indices((h2, w2))
            c_mask = ((xx // 8) + (yy // 8)) % 2 == 0
            chk[c_mask] = (24, 42, 60, 255)
            chk[~c_mask] = (16, 30, 44, 255)
            bg = Image.fromarray(chk, "RGBA")
            sheet.paste(bg, (x, y))
        im2 = Image.fromarray(arr, "RGBA").resize((w2, h2), Image.Resampling.NEAREST)
        sheet.paste(im2, (x, y), im2)
        draw.rectangle([x - 1, y - 1, x + w2, y + h2], outline=(58, 94, 118, 255), width=1)
        if label:
            draw.text((x, y - 13), label, fill=(186, 242, 236, 255))

    draw.text(
        (16, 10),
        "BoTW Biome #4: ZORA'S DOMAIN AZURE LUMINOUS STONE CLIFFS (sheer-zora) - 19-Piece Fable-DNA Kit (2x)",
        fill=(235, 252, 250, 255),
    )

    # Palette swatch bar
    sx = 16
    for ramp_name, ramp in [("V", ABYSS), ("R", ROCK), ("S", SILVER_CAP), ("A", AQUA), ("T", TRIM)]:
        draw.text((sx, 28), ramp_name, fill=(172, 210, 220, 255))
        sx += 12
        for c in ramp:
            rgb = hx(c)
            draw.rectangle([sx, 28, sx + 12, 40], fill=(*rgb, 255), outline=(12, 21, 34, 255))
            sx += 13
        sx += 10

    # Row 1: Seamless 256px Zora Luminous Cliff Wall + individual face-96-a, b, c
    pano_96 = np.concatenate(
        [pieces["face-96-a"], pieces["face-96-b"], pieces["face-96-c"], pieces["face-96-a"]], axis=1
    )
    paste_2x(pano_96, 16, 62, "Seamless 256px Zora Cliff Wall: [face-96-a | face-96-b | face-96-c | face-96-a]", checker=False)
    paste_2x(pieces["face-96-a"], 552, 62, "face-96-a", checker=False)
    paste_2x(pieces["face-96-b"], 692, 62, "face-96-b", checker=False)
    paste_2x(pieces["face-96-c"], 832, 62, "face-96-c", checker=False)

    # Row 2: face-48 seamless river bluff + drop + falls (4-frame)
    pano_48 = np.concatenate([pieces["face-48-a"], pieces["face-48-b"], pieces["face-48-a"]], axis=1)
    paste_2x(pano_48, 16, 276, "Seamless 1-Tier River Bluff: [face-48-a | face-48-b | face-48-a]", checker=False)
    paste_2x(pieces["drop"], 418, 276, "drop (64x48)")
    paste_2x(pieces["falls"], 568, 276, "falls (192x64 - 4-frame Zora luminous waterfall)")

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

    # 1. face-96-a, face-96-b, face-96-c (64x96 opaque, mutually seamless, luminous veins + sea-moss cushions!)
    pieces["face-96-a"] = render_face_panel(
        64, 96, build_boulders_96_a(),
        moss_specs=[(22, 27, 8), (24, 49, 7)],
        variant=0, seed=4101,
    )
    pieces["face-96-b"] = render_face_panel(
        64, 96, build_boulders_96_b(),
        moss_specs=[(45, 28, 7), (32, 51, 9)],
        variant=1, seed=4211,
    )
    pieces["face-96-c"] = render_face_panel(
        64, 96, build_boulders_96_c(),
        moss_specs=[(20, 26, 7), (39, 53, 8)],
        variant=2, seed=4327,
    )

    # 2. face-48-a, face-48-b (64x48 opaque, mutually seamless!)
    pieces["face-48-a"] = render_face_panel(
        64, 48, build_boulders_48_a(),
        moss_specs=[(22, 27, 7)],
        variant=0, seed=4409,
    )
    pieces["face-48-b"] = render_face_panel(
        64, 48, build_boulders_48_b(),
        moss_specs=[(42, 28, 7)],
        variant=1, seed=4517,
    )

    # 3. lobe.png (64x96 RGBA) & lobe-96.png (64x128 RGBA) — transparent top plateau cap!
    pieces["lobe"] = render_lobe_piece(H=96, rock_span=62, seed=4603)
    pieces["lobe-96"] = render_lobe_piece(H=128, rock_span=96, seed=4721)

    # 4. corner.png (64x96 RGBA), side.png (32x96 RGBA), rim.png (48x16 RGBA), drop.png (64x48 RGBA)
    pieces["corner"] = render_corner_piece(seed=4801)
    pieces["side"] = render_side_piece(pieces["face-96-a"], seed=4861)
    pieces["rim"] = render_rim_piece(seed=4903)
    pieces["drop"] = render_drop_piece(seed=4957)

    # 5. stairs-1.png (32x80 opaque) & stairs-2.png (32x160 opaque)
    pieces["stairs-1"] = render_zora_stairs(80, pieces["face-96-a"], seed=5009)
    pieces["stairs-2"] = render_zora_stairs(160, pieces["face-96-b"], seed=5051)

    # 6. falls.png (192x64 RGBA — 4-frame luminous Zora Domain waterfall)
    pieces["falls"] = render_falls_piece(seed=5107)

    # 7. cave-upper.png (32x32 RGBA) & cave-lower.png (32x48 RGBA)
    cave_up, cave_lo = render_cave_pieces(seed=5171)
    pieces["cave-upper"] = cave_up
    pieces["cave-lower"] = cave_lo

    # 8. ladder.png (32x64 RGBA), vine.png (16x64 RGBA), bridge.png (80x48 RGBA)
    pieces["ladder"] = render_ladder_piece()
    pieces["vine"] = render_vine_piece()
    pieces["bridge"] = render_bridge_piece()

    # Save all 19 PNGs & verify strict Fable-DNA metrics
    print(f"=== Zora's Domain Sheer Cliff 19-Piece Kit Gate ({OUT_DIR.relative_to(ROOT)}) ===")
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

    # Save ramps.json (11-step dark-to-light azure-slate rock ramp V + R)
    rock_ramp = ABYSS + ROCK
    ramps_doc = {
        "style": "sheer-zora",
        "rock": rock_ramp,
        "ramps": {
            "rock": rock_ramp,
            "dark": ABYSS,
            "strata": ROCK,
            "cap": SILVER_CAP,
            "aqua": AQUA,
            "trim": TRIM,
        },
    }
    ramps_path = BIOME_DIR / "ramps.json"
    ramps_path.write_text(json.dumps(ramps_doc, indent=2) + "\n", encoding="utf-8")
    print(f"  [SAVE] {ramps_path.relative_to(ROOT)} (rock={len(rock_ramp)} steps)")

    # Save 2x contact sheet
    sheet_path = OUT_DIR / "zora_kit_2x.png"
    build_contact_sheet_2x(pieces, sheet_path)
    print(f"  [SAVE] {sheet_path.relative_to(ROOT)}")

    if not all_ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
