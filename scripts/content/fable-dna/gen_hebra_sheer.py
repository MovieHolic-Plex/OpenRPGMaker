#!/usr/bin/env python3
"""100% Original Fable-DNA 64x96 Monumental Sheer Cliff 19-Piece Kit — BoTW Biome #3:
Hebra Alpine Glacier & Snow-Capped Ice Cliffs (`sheer-hebra`).

Authors all 19 sheer terrain PNGs from scratch in `tiledata/fable-dna-hebra/sheer/`,
plus `tiledata/fable-dna-hebra/ramps.json` and a 2x contact sheet `hebra_kit_2x.png`.

Strictly locked to the 27-color Hebra Fable-DNA palette:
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
BIOME_DIR = ROOT / "tiledata" / "fable-dna-hebra"
OUT_DIR = BIOME_DIR / "sheer"

# ---------------------------------------------------------------------------
# STRICT LOCKED HEBRA FABLE-DNA PALETTE (27 colors, #000000 forbidden)
# ---------------------------------------------------------------------------
FROST_INK = [
    "#111424",  # V0 deepest frost-indigo glacial crevice void (luma ~20.9)
    "#1c233a",  # V1 deep alpine shadow / snow-overhang cast ink (luma ~35.5)
    "#283452",  # V2 indigo-violet core rock fissure shadow (luma ~51.8)
    "#38486b",  # V3 cool slate-indigo penumbra (luma ~71.2)
]
SLATE_ROCK = [
    "#3c4b69",  # R0 dark undercut alpine blue-slate
    "#4c5f80",  # R1 shaded east mountain slate facet
    "#5e7599",  # R2 cool blue-grey alpine rock body
    "#748eb0",  # R3 mid sunlit slate cleavage plane
    "#8da7c6",  # R4 bright sunlit NW alpine slate face
    "#aac2db",  # R5 frosted slate ridge bevel
    "#c8daec",  # R6 high sunlit frost-slate arris highlight
]
SNOW_CAP = [
    "#7b95b5",  # S0 deep overhanging snowdrift underside shadow
    "#9db6d2",  # S1 cool sky-shaded snowdrift lower roll
    "#bfd4e8",  # S2 soft blue-tinted snow pillow shadow
    "#d8e7f4",  # S3 mid sunlit alpine snowfield plane
    "#eaf3fa",  # S4 bright sunlit snowdrift brow
    "#f7fbff",  # S5 crisp zenith sunlit snow crest & icicle glint
]
GLACIER_ICE = [
    "#2f5d80",  # I0 deep glacial crevasse cyan-blue
    "#4984ad",  # I1 shaded translucent glacier ice facet
    "#6eaed4",  # I2 mid crystalline glacial cyan ice
    "#9ed4f0",  # I3 bright sunlit glacial ice plane / cascade
    "#d6f2fc",  # I4 specular ice arris / frost spray gleam
]
CEDAR_TIMBER = [
    "#3e2b26",  # T0 dark weathered Rito cedar shadow
    "#5e4237",  # T1 shaded alpine cedar plank / stair riser
    "#825e4c",  # T2 mid warm Rito cedar timber / hemp rope
    "#a88068",  # T3 sunlit cedar slat / carved frost-stone tread edge
    "#cba88c",  # T4 bright sunlit timber nosing & rope highlight
]

ALL_HEX = FROST_INK + SLATE_ROCK + SNOW_CAP + GLACIER_ICE + CEDAR_TIMBER


def hx(c: str) -> tuple[int, int, int]:
    c = c.lstrip("#")
    return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16))


V_RGB = [hx(c) for c in FROST_INK]
R_RGB = [hx(c) for c in SLATE_ROCK]
S_RGB = [hx(c) for c in SNOW_CAP]
I_RGB = [hx(c) for c in GLACIER_ICE]
T_RGB = [hx(c) for c in CEDAR_TIMBER]
ROCK11_RGB = V_RGB + R_RGB  # 11-step dark-to-light alpine slate ramp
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
# MONUMENTAL HEBRA ALPINE BLUE-SLATE CRAG & FACETED GLACIAL SERAC MODEL
# ---------------------------------------------------------------------------
@dataclass
class AlpineCrag:
    cx: float                # center x in [0, 64)
    cy: float                # center y
    rx: float                # half-width (2*rx ~ 15..29px interlocking alpine boulders)
    ry: float                # half-height (2*ry ~ 14..30px steep mountain crags)
    z: float                 # protrusion depth / overhang priority
    tilt: float              # steep diagonal alpine cleavage angle (-0.30..+0.30)
    ridge_x: float           # sharp faceted ridge arris offset (-0.28..+0.26)
    shelf_y: float           # upper facet plane (-0.52..-0.26)
    tone_bias: float = 0.0   # brightness offset
    is_glacier: bool = False # True -> crystalline faceted glacial cyan ice shelf/serac!
    couloir: float = 0.0     # >0 -> recessed frost-shadowed ice couloir pocket
    seam_shared: bool = False


def alpine_crag_field(
    x: int,
    y: int,
    crags: list[AlpineCrag],
    seed: int,
    period_x: int = 64,
    periodic: bool = True,
) -> tuple[int, float, float, float, int, float, float]:
    """Evaluate interlocking fractured alpine blue-slate boulders & faceted glacier seracs."""
    if periodic:
        d_seam = min(x, period_x - x)
        var_mix = smoothstep(2.5, 9.5, float(d_seam))

        # Angular frost-shattered slate domain warp (crisp diagonal fractures, zero melted mush)
        swx = (value_noise_periodic_x(x, y, period_x, 9.0, 8.5, 3101) - 0.5) * 3.5 + (
            value_noise_periodic_x(x, y, period_x, 4.2, 4.0, 3109) - 0.5
        ) * 1.15
        swy = (value_noise_periodic_x(x, y, period_x, 9.5, 8.0, 3119) - 0.5) * 3.1 + (
            value_noise_periodic_x(x, y, period_x, 4.5, 3.8, 3127) - 0.5
        ) * 1.05

        vwx = (value_noise_periodic_x(x, y, period_x, 9.0, 8.5, seed + 17) - 0.5) * 3.6 + (
            value_noise_periodic_x(x, y, period_x, 4.2, 4.0, seed + 41) - 0.5
        ) * 1.20
        vwy = (value_noise_periodic_x(x, y, period_x, 9.5, 8.0, seed + 31) - 0.5) * 3.2 + (
            value_noise_periodic_x(x, y, period_x, 4.5, 3.8, seed + 59) - 0.5
        ) * 1.10

        wx = (1.0 - var_mix) * swx + var_mix * vwx
        wy = (1.0 - var_mix) * swy + var_mix * vwy
    else:
        d_seam = 999
        var_mix = 1.0
        wx = (value_noise_2d(x, y, 9.0, 8.5, seed + 17) - 0.5) * 3.5 + (
            value_noise_2d(x, y, 4.2, 4.0, seed + 41) - 0.5
        ) * 1.15
        wy = (value_noise_2d(x, y, 9.5, 8.0, seed + 31) - 0.5) * 3.1 + (
            value_noise_2d(x, y, 4.5, 3.8, seed + 59) - 0.5
        ) * 1.05

    best_i = 0
    best_s = -1e9
    sec_s = -1e9
    sec_i = 0

    for i, b in enumerate(crags):
        dx = wrap_dx(x + wx, b.cx, period_x) if periodic else ((x + wx) - b.cx)
        dy = (y + wy) - b.cy

        # Angular diamond/hexagonal alpine slate cleavage geometry (steep faceted peaks & wedges)
        taper = 1.0 + max(-0.22, min(0.24, dy / max(7.0, b.ry) * 0.12))
        tx = (dx - dy * b.tilt * 0.72) / taper
        ty = dy + dx * (b.tilt * 0.34)
        nx = tx / b.rx
        ny = ty / (b.ry * (0.92 if ty < 0 else 1.06))

        # Sharp 6-plane crystalline slate/glacier polyhedral norm
        p_top = -ny * 1.08 + abs(nx - 0.08) * 0.24
        p_bot = ny * 1.05 + abs(nx + 0.06) * 0.28
        p_sides = abs(nx) * 0.98 + abs(ny) * 0.16
        p_diag1 = abs(nx * 0.76 + ny * 0.72)
        p_diag2 = abs(nx * 0.72 - ny * 0.76)
        poly_d = max(p_top, p_bot, p_sides, p_diag1, p_diag2)
        l2_d = math.sqrt(nx * nx + ny * ny)
        dist = 0.88 * poly_d + 0.12 * l2_d

        score = (1.0 - dist) * 14.8 + b.z * 1.62
        if periodic and not b.seam_shared and d_seam < 7:
            score -= (1.0 - var_mix) * 7.5

        if score > best_s:
            sec_s = best_s
            sec_i = best_i
            best_s = score
            best_i = i
        elif score > sec_s:
            sec_s = score
            sec_i = i

    margin = best_s - sec_s

    # Diagonal alpine slate cleavage brushwork (broad 3.5-7px painterly strokes, zero 1px noise!)
    if periodic:
        s_gr1 = value_noise_periodic_x(x + y * 0.28, y * 1.10, period_x, 4.6, 3.2, 3163)
        s_gr2 = value_noise_periodic_x(x - y * 0.22, y, period_x, 8.2, 5.0, 3181)
        s_pit = value_noise_periodic_x(x, y, period_x, 2.8, 2.4, 3191)

        v_gr1 = value_noise_periodic_x(x + y * 0.28, y * 1.10, period_x, 4.6, 3.2, seed + 107)
        v_gr2 = value_noise_periodic_x(x - y * 0.22, y, period_x, 8.2, 5.0, seed + 137)
        v_pit = value_noise_periodic_x(x, y, period_x, 2.8, 2.4, seed + 163)

        gr1 = (1.0 - var_mix) * s_gr1 + var_mix * v_gr1
        gr2 = (1.0 - var_mix) * s_gr2 + var_mix * v_gr2
        pit = (1.0 - var_mix) * s_pit + var_mix * v_pit
    else:
        gr1 = value_noise_2d(x + y * 0.28, y * 1.10, 4.6, 3.2, seed + 107)
        gr2 = value_noise_2d(x - y * 0.22, y, 8.2, 5.0, seed + 137)
        pit = value_noise_2d(x, y, 2.8, 2.4, seed + 163)

    grain = (gr1 - 0.5) * 1.12 + (gr2 - 0.5) * 0.84
    micro = (pit - 0.5) * 0.56
    return best_i, best_s, sec_s, margin, sec_i, grain, micro


def build_shared_seam_crags_96() -> list[AlpineCrag]:
    """4 monumental seam-straddling Hebra slate & ice crags shared across face-96-a/b/c!"""
    return [
        # Upper seam overhanging slate crag under the snow cornice (x=52..0..13, 24px wide)
        AlpineCrag(cx=1.0,  cy=19.0, rx=12.2, ry=9.2,  z=1.26, tilt=0.14,  ridge_x=-0.10, shelf_y=-0.44, seam_shared=True),
        # Upper-mid jutting blue-slate shoulder (cx=62.0, 25px wide)
        AlpineCrag(cx=62.0, cy=38.5, rx=12.6, ry=11.0, z=1.38, tilt=-0.16, ridge_x=-0.14, shelf_y=-0.45, seam_shared=True),
        # Lower-mid crystalline glacier-slate buttress (cx=1.5, 24px wide)
        AlpineCrag(cx=1.5,  cy=59.5, rx=12.2, ry=10.8, z=1.28, tilt=0.12,  ridge_x=-0.12, shelf_y=-0.44, seam_shared=True),
        # Grounded base mountain root plunging into y=82..95 deep frost-indigo shade
        AlpineCrag(cx=62.5, cy=81.5, rx=12.4, ry=14.8, z=1.16, tilt=-0.12, ridge_x=-0.14, shelf_y=-0.45, seam_shared=True),
    ]


def build_crags_96_a() -> list[AlpineCrag]:
    """face-96-a: Massive sunlit NW alpine slate peak-monolith + gleaming faceted glacial ice shelf mid-right."""
    return build_shared_seam_crags_96() + [
        AlpineCrag(cx=22.0, cy=18.5, rx=13.8, ry=9.2,  z=1.34, tilt=-0.14, ridge_x=-0.12, shelf_y=-0.45, tone_bias=0.16),
        AlpineCrag(cx=46.5, cy=19.0, rx=11.6, ry=9.0,  z=1.10, tilt=0.16,  ridge_x=-0.10, shelf_y=-0.40),
        # Towering fractured blue-slate monolith on left-center (27px wide, 31px tall!) + faceted glacier ice serac on right!
        AlpineCrag(cx=23.5, cy=41.0, rx=13.6, ry=15.4, z=1.54, tilt=0.15,  ridge_x=-0.14, shelf_y=-0.48, tone_bias=0.22),
        AlpineCrag(cx=45.5, cy=38.5, rx=12.4, ry=11.6, z=1.42, tilt=-0.18, ridge_x=-0.08, shelf_y=-0.46, is_glacier=True, tone_bias=0.18),
        # Broad lower-mid slate shelf + deep frost couloir pocket
        AlpineCrag(cx=20.0, cy=63.0, rx=12.6, ry=10.4, z=1.18, tilt=-0.14, ridge_x=-0.10, shelf_y=-0.42, couloir=0.40),
        AlpineCrag(cx=42.5, cy=61.0, rx=14.0, ry=11.2, z=1.46, tilt=0.12,  ridge_x=-0.16, shelf_y=-0.47, tone_bias=0.18),
        # Grounded alpine base buttresses
        AlpineCrag(cx=19.5, cy=81.5, rx=12.6, ry=14.5, z=1.20, tilt=0.10,  ridge_x=-0.12, shelf_y=-0.44),
        AlpineCrag(cx=42.5, cy=81.5, rx=13.4, ry=14.8, z=1.30, tilt=-0.11, ridge_x=-0.15, shelf_y=-0.45),
    ]


def build_crags_96_b() -> list[AlpineCrag]:
    """face-96-b: Diagonal glacier-ice fault vein cutting between twin monumental Hebra slate crags."""
    return build_shared_seam_crags_96() + [
        # Upper-left faceted glacial ice serac + upper-right steep alpine slate brow
        AlpineCrag(cx=21.5, cy=21.5, rx=13.2, ry=11.4, z=1.46, tilt=0.18,  ridge_x=-0.10, shelf_y=-0.47, is_glacier=True, tone_bias=0.20),
        AlpineCrag(cx=45.5, cy=19.0, rx=12.6, ry=9.4,  z=1.20, tilt=-0.14, ridge_x=-0.12, shelf_y=-0.43, tone_bias=0.08),
        # Central-right towering 28px-wide blue-slate escarpment + mid-left recessed frost couloir
        AlpineCrag(cx=18.5, cy=44.0, rx=11.4, ry=10.6, z=1.04, tilt=-0.16, ridge_x=-0.08, shelf_y=-0.38, couloir=0.48),
        AlpineCrag(cx=41.0, cy=40.5, rx=14.2, ry=13.2, z=1.52, tilt=-0.18, ridge_x=-0.16, shelf_y=-0.48, tone_bias=0.22),
        # Lower-center crystalline glacial ice ledge flanked by massive slate crag
        AlpineCrag(cx=29.5, cy=61.5, rx=13.4, ry=10.8, z=1.44, tilt=0.16,  ridge_x=-0.12, shelf_y=-0.46, is_glacier=True, tone_bias=0.16),
        AlpineCrag(cx=49.0, cy=63.5, rx=10.6, ry=10.2, z=1.18, tilt=-0.14, ridge_x=-0.10, shelf_y=-0.42),
        # Grounded base pillars
        AlpineCrag(cx=24.0, cy=81.5, rx=13.8, ry=14.4, z=1.26, tilt=-0.12, ridge_x=-0.14, shelf_y=-0.45),
        AlpineCrag(cx=47.0, cy=81.0, rx=11.4, ry=14.8, z=1.12, tilt=0.12,  ridge_x=-0.10, shelf_y=-0.44),
    ]


def build_crags_96_c() -> list[AlpineCrag]:
    """face-96-c: Deep vertical glacial couloir splitting an overhanging west slate cliff from an east ice-crowned buttress."""
    return build_shared_seam_crags_96() + [
        AlpineCrag(cx=19.5, cy=18.0, rx=11.8, ry=8.8,  z=1.16, tilt=-0.12, ridge_x=-0.12, shelf_y=-0.42),
        # Monumental upper-right alpine slate crag (29px wide!)
        AlpineCrag(cx=42.5, cy=23.0, rx=14.6, ry=12.6, z=1.50, tilt=0.16,  ridge_x=-0.16, shelf_y=-0.48, tone_bias=0.24),
        # Bold jutting mid-left blue-slate boulder + mid-right recessed ice-rimmed couloir
        AlpineCrag(cx=21.5, cy=40.5, rx=13.8, ry=12.8, z=1.48, tilt=-0.15, ridge_x=-0.15, shelf_y=-0.47, tone_bias=0.18),
        AlpineCrag(cx=47.0, cy=45.5, rx=11.6, ry=10.8, z=1.00, tilt=0.18,  ridge_x=-0.08, shelf_y=-0.38, couloir=0.52),
        # Lower-left faceted glacier ice wedge + lower-right broad sunlit slate ledge
        AlpineCrag(cx=19.0, cy=64.0, rx=11.8, ry=10.4, z=1.34, tilt=0.14,  ridge_x=-0.10, shelf_y=-0.45, is_glacier=True, tone_bias=0.14),
        AlpineCrag(cx=41.5, cy=63.0, rx=14.4, ry=10.8, z=1.42, tilt=-0.12, ridge_x=-0.16, shelf_y=-0.46, tone_bias=0.16),
        # Grounded base crags
        AlpineCrag(cx=20.5, cy=82.0, rx=12.4, ry=14.2, z=1.22, tilt=0.10,  ridge_x=-0.14, shelf_y=-0.45),
        AlpineCrag(cx=43.5, cy=81.5, rx=13.4, ry=14.6, z=1.28, tilt=-0.10, ridge_x=-0.15, shelf_y=-0.46),
    ]


def build_shared_seam_crags_48() -> list[AlpineCrag]:
    """Seam-straddling alpine slate crags for 1-tier 64x48 snowy bluffs (face-48-a/b)."""
    return [
        AlpineCrag(cx=1.0,  cy=18.0, rx=12.2, ry=8.8,  z=1.26, tilt=0.14,  ridge_x=-0.10, shelf_y=-0.44, seam_shared=True),
        AlpineCrag(cx=62.5, cy=36.0, rx=12.6, ry=12.4, z=1.18, tilt=-0.12, ridge_x=-0.14, shelf_y=-0.45, seam_shared=True),
    ]


def build_crags_48_a() -> list[AlpineCrag]:
    return build_shared_seam_crags_48() + [
        AlpineCrag(cx=22.5, cy=19.5, rx=13.8, ry=9.4,  z=1.44, tilt=-0.14, ridge_x=-0.15, shelf_y=-0.46, tone_bias=0.20),
        AlpineCrag(cx=46.5, cy=18.5, rx=11.8, ry=8.8,  z=1.32, tilt=0.16,  ridge_x=-0.10, shelf_y=-0.44, is_glacier=True, tone_bias=0.14),
        AlpineCrag(cx=18.5, cy=36.5, rx=12.2, ry=12.2, z=1.20, tilt=0.12,  ridge_x=-0.12, shelf_y=-0.45),
        AlpineCrag(cx=40.5, cy=35.5, rx=13.8, ry=12.8, z=1.36, tilt=-0.14, ridge_x=-0.15, shelf_y=-0.46, tone_bias=0.12),
    ]


def build_crags_48_b() -> list[AlpineCrag]:
    return build_shared_seam_crags_48() + [
        AlpineCrag(cx=20.0, cy=18.5, rx=11.8, ry=9.0,  z=1.28, tilt=0.18,  ridge_x=-0.10, shelf_y=-0.44, is_glacier=True, tone_bias=0.16),
        AlpineCrag(cx=43.0, cy=19.5, rx=14.4, ry=9.6,  z=1.46, tilt=-0.12, ridge_x=-0.16, shelf_y=-0.47, tone_bias=0.22),
        AlpineCrag(cx=26.0, cy=36.0, rx=14.2, ry=12.6, z=1.38, tilt=-0.12, ridge_x=-0.15, shelf_y=-0.46, tone_bias=0.14),
        AlpineCrag(cx=48.5, cy=37.0, rx=10.6, ry=12.0, z=1.08, tilt=0.14,  ridge_x=-0.10, shelf_y=-0.42, couloir=0.35),
    ]


# ---------------------------------------------------------------------------
# PILLOWY SCALLOPED OVERHANGING ALPINE SNOWDRIFT + CRISP HANGING ICICLES (y=0..12)
# ---------------------------------------------------------------------------
# Overlapping pillowy snow billows: (x0, x1, max_depth, prio) — identical at seam (-8..11 / 56..75)!
SNOW_DRIFTS_A = [
    (-8, 11, 9.4, 1),   # seam-spanning snow pillow (matches 56..75 mod 64)
    (8,  27, 10.6, 2),  # plump sunlit left-center overhanging snowdrift
    (24, 43, 8.8, 0),   # wind-sculpted center snow saddle
    (40, 59, 10.2, 2),  # thick overhanging right snow cornice
    (56, 75, 9.4, 1),   # seam partner
]

SNOW_DRIFTS_B = [
    (-8, 11, 9.4, 1),   # identical seam!
    (8,  24, 8.6, 0),   # high wind-scoured snow brow
    (21, 43, 10.8, 2),  # massive central overhanging snowdrift pillow
    (40, 59, 9.2, 1),   # right snowdrift roll
    (56, 75, 9.4, 1),   # identical seam!
]

SNOW_DRIFTS_C = [
    (-8, 11, 9.4, 1),   # identical seam!
    (8,  29, 10.5, 2),  # broad sweeping west snow cornice
    (26, 42, 8.5, 0),   # recessed couloir snow notch
    (39, 59, 10.7, 2),  # heavy east overhanging snow pillow
    (56, 75, 9.4, 1),   # identical seam!
]

# Hand-placed crisp hanging icicles: (center_x, width_px, drop_len_px)
# Notice x=3 is shared across all 3 variants near the seam so cross-panel rhythm is seamless!
ICICLES_96_A = [(3, 2, 4), (17, 3, 5), (26, 2, 3), (42, 3, 6), (52, 2, 4)]
ICICLES_96_B = [(3, 2, 4), (13, 2, 3), (28, 3, 6), (34, 2, 4), (49, 3, 5)]
ICICLES_96_C = [(3, 2, 4), (19, 3, 6), (24, 2, 3), (44, 3, 5), (50, 2, 4)]

ICICLES_48_A = [(3, 2, 3), (18, 3, 4), (44, 2, 4)]
ICICLES_48_B = [(3, 2, 3), (25, 3, 4), (49, 2, 3)]


def eval_snowdrift_lip(x: int, variant: int, max_lip: float = 10.8) -> tuple[int, float, int]:
    """Evaluate smooth scalloped overhanging alpine snowdrift pillow depth along x."""
    drifts = SNOW_DRIFTS_A if variant == 0 else (SNOW_DRIFTS_B if variant == 1 else SNOW_DRIFTS_C)
    xm = x % 64
    best_d = -1e9
    best_u = 0.5
    best_idx = 0

    for idx, (x0, x1, depth, prio) in enumerate(drifts):
        d_scaled = min(max_lip, depth * (max_lip / 10.8))
        base_d = 5.8 * (max_lip / 10.8)
        for xt in (xm, xm + 64, xm - 64):
            if x0 <= xt <= x1:
                u = (xt - x0) / max(1.0, float(x1 - x0))
                # Rounded pillowy snow scallop curve (soft dome belly, tucked cusps!)
                dome = math.sin(max(0.0, min(1.0, u)) * math.pi) ** 0.62
                d = base_d + (d_scaled - base_d) * dome + prio * 0.06
                if d > best_d:
                    best_d = d
                    best_u = u
                    best_idx = idx

    lip_y = int(round(max(5.0, min(max_lip, best_d))))
    return lip_y, best_u, best_idx


def paint_hanging_icicle(
    img: np.ndarray, cx: int, y_root: int, width: int, length: int, periodic: bool = True
) -> None:
    """Paint a crisp tapered crystalline glacial icicle + deep frost-indigo cast shadow."""
    H, W, _ = img.shape
    for dy in range(length):
        py = y_root + dy
        if py >= H - 4:
            break
        t = dy / max(1.0, float(length - 1))

        if width >= 3:
            # 3px root -> 2px mid shaft -> 1px gleaming tip
            if dy == 0:
                cols = [S_RGB[5], I_RGB[3], I_RGB[1]]
                xs = [cx - 1, cx, cx + 1]
            elif t < 0.62:
                cols = [I_RGB[4], I_RGB[2]]
                xs = [cx - 1, cx]
            else:
                cols = [I_RGB[4] if dy < length - 1 else I_RGB[3]]
                xs = [cx]
        else:
            # 2px root -> 1px crystalline tip
            if dy < max(1, length - 2):
                cols = [S_RGB[5] if dy == 0 else I_RGB[4], I_RGB[2] if dy == 0 else I_RGB[1]]
                xs = [cx, cx + 1]
            else:
                cols = [I_RGB[4] if dy < length - 1 else I_RGB[3]]
                xs = [cx]

        for px_raw, col in zip(xs, cols):
            px = (px_raw % W) if periodic else px_raw
            if 0 <= px < W:
                img[py, px] = col

        # Crisp 1px frost-indigo shadow directly to the right of the icicle shaft
        sh_x_raw = xs[-1] + 1
        sh_x = (sh_x_raw % W) if periodic else sh_x_raw
        if 0 <= sh_x < W and dy >= 1:
            img[py, sh_x] = V_RGB[0] if dy <= 2 else V_RGB[1]

    # Tip drop-shadow pixel directly below icicle tip
    tip_y = y_root + length
    if tip_y < H - 3:
        tx = (cx % W) if periodic else cx
        if 0 <= tx < W:
            img[tip_y, tx] = V_RGB[1]


def paint_snowdrift_and_icicles_lip(
    img: np.ndarray,
    variant: int,
    seed: int,
    icicles: list[tuple[int, int, int]],
    max_lip: float = 10.8,
) -> None:
    """Paint thick scalloped overhanging alpine snowdrift + hanging icicles + deep indigo cast shadow."""
    H, W, _ = img.shape
    lips = [eval_snowdrift_lip(x, variant=variant, max_lip=max_lip) for x in range(W)]

    for x in range(W):
        lip_y, u, c_idx = lips[x]
        lip_rt = lips[(x + 1) % W][0]
        idx_rt = lips[(x + 1) % W][2]

        d_seam = min(x, 64 - x)
        s_seed = 3301 if d_seam < 10 else (seed + 307)
        snow_swirl = value_noise_periodic_x(
            x, 1.8, 64, 11.0, 4.0, 3319 if d_seam < 10 else (seed + 419)
        )

        # Bold 2-3px deep frost-indigo overhang shadow cast onto the upper blue-slate cliff!
        if lip_y + 1 < H:
            img[lip_y + 1, x] = V_RGB[0]
        if lip_y + 2 < H:
            img[lip_y + 2, x] = V_RGB[0] if (u > 0.42 or lip_y >= 9) else V_RGB[1]
        if lip_y + 3 < H and (lip_y >= 9 or u > 0.52):
            img[lip_y + 3, x] = V_RGB[1] if u > 0.62 else V_RGB[2]

        for y in range(0, lip_y + 1):
            cl_n = hash2((x // 2) % 32, y, s_seed)
            rel = y / max(1.0, float(lip_y))

            # Sunlit top-left snow pillow volume shading (zenith + NW sun, cool sky-blue belly)
            pillow_lit = (1.0 - u * 0.55) * 0.52 + (1.0 - rel) * 0.48 + (snow_swirl - 0.5) * 0.28
            cusp_crease = (idx_rt != c_idx and u > 0.80 and y >= 3)

            if y <= 2:
                if y == 0:
                    col = S_RGB[5] if pillow_lit > 0.62 else (S_RGB[4] if pillow_lit > 0.38 else S_RGB[3])
                elif y == 1:
                    col = S_RGB[5] if (pillow_lit > 0.56 and u < 0.72) else S_RGB[4]
                else:
                    col = S_RGB[5] if (u < 0.62 and snow_swirl > 0.36) else (S_RGB[4] if u < 0.84 else S_RGB[3])
            elif y == lip_y:
                # Overhanging snow-ice underside rim
                if u > 0.72 or lip_rt < lip_y:
                    col = S_RGB[0] if cl_n > 0.35 else I_RGB[1]
                else:
                    col = S_RGB[1] if (u < 0.42 and cl_n > 0.40) else S_RGB[0]
            elif y == lip_y - 1:
                if cusp_crease or u > 0.82:
                    col = S_RGB[0]
                elif u < 0.52:
                    col = S_RGB[2] if cl_n > 0.38 else S_RGB[1]
                else:
                    col = S_RGB[1] if cl_n > 0.42 else S_RGB[0]
            else:
                # Plump rounded snowdrift front belly (y = 3 .. lip_y - 2)
                if cusp_crease:
                    col = S_RGB[1] if y <= 5 else S_RGB[0]
                elif rel < 0.46:
                    col = S_RGB[5] if (u < 0.46 and snow_swirl > 0.48) else (S_RGB[4] if u < 0.76 else S_RGB[3])
                elif rel < 0.72:
                    col = S_RGB[4] if (u < 0.38 and snow_swirl > 0.52) else (S_RGB[3] if u < 0.70 else S_RGB[2])
                else:
                    col = S_RGB[3] if (u < 0.35 and cl_n > 0.50) else S_RGB[2]

            img[y, x] = col

    # Sculpt crisp hanging glacial icicles along the overhanging snowdrift lip!
    for ic_x, ic_w, ic_len in icicles:
        root_y = lips[ic_x % W][0]
        paint_hanging_icicle(img, ic_x, root_y, ic_w, ic_len, periodic=True)


# ---------------------------------------------------------------------------
# SNOW-DUSTED HORIZONTAL ROCK SHELVES MID-WALL (+ TINY ICICLE DRIPS)
# ---------------------------------------------------------------------------
def paint_midwall_snow_shelf(
    img: np.ndarray, b_idx: np.ndarray, cx: int, target_y: int, width: int, seed: int
) -> None:
    """Paint a pillowy snow-dusted horizontal rock shelf tucked along a mid-wall boulder ledge."""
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

        # Broad snow-dusted horizontal rock shelf (2-3px pillowy snow drift tapering to 1px frosty edges)
        dome = math.sin(u * math.pi)
        if i in (0, width - 1):
            thick = 1
        elif i in (1, width - 2):
            thick = 2 if dome > 0.32 else 1
        else:
            thick = 3 if (0.28 <= u <= 0.68 and dome > 0.72) else 2

        for dy in range(-thick + 1, 1):
            py = sy + dy
            if not (14 <= py < H - 11):
                continue
            if thick == 1:
                col = S_RGB[3] if u < 0.5 else S_RGB[2]
            elif dy == -thick + 1:
                col = S_RGB[5] if u < 0.60 else S_RGB[4]
            elif dy == 0:
                col = S_RGB[2] if u < 0.48 else S_RGB[1]
            else:
                col = S_RGB[4] if u < 0.52 else S_RGB[3]
            img[py, px] = col

        # Crisp dark frost-crevice shadow directly under the snow-dusted shelf
        if 15 <= sy + 1 < H - 10 and 1 <= i <= width - 2:
            img[sy + 1, px] = V_RGB[0] if 0.20 <= u <= 0.80 else V_RGB[1]

    # Delicate 2px crystalline cyan icicle glint dripping from wider snow shelves
    if width >= 13:
        ic_i = int(round(width * 0.64))
        ic_x = (cx - half + ic_i) % W
        ic_y = shelf_ys[ic_i] + 1
        if ic_y + 2 < H - 8:
            img[ic_y, ic_x] = I_RGB[4]
            img[ic_y + 1, ic_x] = I_RGB[2]
            img[ic_y + 1, (ic_x + 1) % W] = V_RGB[1]


# ---------------------------------------------------------------------------
# CORE ALPINE BLUE-SLATE & GLACIAL ICE SHADING ENGINE
# ---------------------------------------------------------------------------
def shade_alpine_crag_pixel(
    x: int,
    y: int,
    W: int,
    H: int,
    crags: list[AlpineCrag],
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
    """Compute locked Hebra palette color (V + R slate or I glacier ice) at (x, y)."""
    bi = int(b_idx[y, x])
    b = crags[bi]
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

    # Bold 2-3px deep frost-indigo crevices (`V0` #111424 & `V1` #1c233a give crisp Fable dark anchor!)
    fissure_thresh = 1.12
    if dy > 0.22:
        fissure_thresh = 1.52
    elif dx > 0.34:
        fissure_thresh = 1.32

    if margin < fissure_thresh:
        if margin < 0.56 or base_depth > 0.46:
            return V_RGB[0] if (margin < 0.30 or base_depth > 0.70) else V_RGB[1]
        elif margin < 0.94:
            return V_RGB[1] if (dy > -0.10 or dx > 0.18 or base_depth > 0.22) else V_RGB[2]
        else:
            if b.is_glacier and base_depth < 0.20 and dy < 0.15:
                return I_RGB[0]
            return V_RGB[1] if (dy > 0.28 or base_depth > 0.30) else V_RGB[2]

    # Overhang cast shadow from upper crag onto lower rock/ice brow
    overhang_shadow = 0
    if bi_up1 != bi and crags[bi_up1].z >= b.z - 0.04:
        overhang_shadow = 3
    elif bi_up2 != bi and crags[bi_up2].z > b.z + 0.02:
        overhang_shadow = 2
    elif bi_up3 != bi and crags[bi_up3].z > b.z + 0.14:
        overhang_shadow = 1

    protruding_ledge = (
        (bi_up1 != bi or bi_up2 != bi)
        and b.z > crags[bi_up2].z + 0.04
        and overhang_shadow == 0
    )

    if overhang_shadow == 3:
        return V_RGB[0] if (base_depth > 0.32 or dx > 0.10) else V_RGB[1]
    if overhang_shadow == 2:
        return V_RGB[1] if (dx > 0.05 or base_depth > 0.24) else V_RGB[2]
    if overhang_shadow == 1 and base_depth < 0.45:
        return I_RGB[0] if b.is_glacier else V_RGB[2]

    # Angular alpine cleavage planes + diagonal slate fracture striations
    ridge_curve = b.ridge_x + 0.14 * math.sin(dy * 2.3 + b.cx * 0.15) + dy * b.tilt * 0.45
    shelf_curve = b.shelf_y + 0.08 * math.cos(dx * 2.5 + b.cy * 0.12) + dx * 0.12

    # Steeply angled alpine metamorphic slate cleavage planes (distinct from horizontal desert strata!)
    cleave_phase = (x * 0.32 * (1.0 if b.tilt >= 0 else -1.0)) + (y * 0.40) + b.cx * 0.21
    cleave_wave = (
        math.sin(cleave_phase) * 0.72
        + math.cos(cleave_phase * 2.05 - dx * 1.15) * 0.36
    )

    # --- FACETED GLACIAL CYAN ICE SERAC SHADING (`I` ramp + crisp ridge glint) ---
    if b.is_glacier and base_depth < 0.58:
        if dy < shelf_curve:
            ice_s = 3.30 - max(0.0, dx - 0.15) * 1.15 + cleave_wave * 0.48
        elif dx < ridge_curve:
            ice_s = 2.75 - (dy - shelf_curve) * 1.12 - (ridge_curve - dx) * 0.28 + cleave_wave * 0.68
        else:
            flank_t = (dx - ridge_curve) / max(0.35, 1.0 - ridge_curve)
            ice_s = 1.85 - flank_t * 1.70 - max(0.0, dy) * 1.20 + cleave_wave * 0.58

        # Crisp crystalline specular arris along the glacial facet ridge!
        on_ice_arris = abs(dx - ridge_curve) < 0.09 and shelf_curve - 0.05 <= dy < 0.42 and base_depth < 0.18
        if on_ice_arris:
            ice_s += 1.05
        if protruding_ledge and dy < -0.26:
            ice_s = max(ice_s, 3.45)

        ice_s += b.tone_bias * 0.85 + global_bias * 0.85 + grain * 0.85 + micro * 0.42
        if (bi_dn1 != bi or bi_dn2 != bi) and dy > 0.34:
            ice_s = min(ice_s, 0.50)
        if base_depth > 0.0:
            ice_s -= base_depth * 3.4

        if ice_s < -0.35:
            return V_RGB[1] if ice_s > -0.95 else V_RGB[0]
        elif ice_s < 0.25:
            return V_RGB[2]
        elif on_ice_arris and ice_s > 4.05:
            return S_RGB[5]  # crisp 1-2px specular snow-white glint strictly on the ice facet ridge!
        else:
            ii = int(round(max(0.0, min(4.0, ice_s - 0.15))))
            return I_RGB[ii]

    # --- FRACTURED ALPINE BLUE-SLATE BOULDER SHADING (`V` + `R` 11-step ramp) ---
    if dy < shelf_curve:
        # Frosted sunlit upper boulder plane (#c8daec / #aac2db / #8da7c6)
        shelf_t = (shelf_curve - dy) / max(0.18, abs(shelf_curve + 0.95))
        shade = 5.15 + shelf_t * 1.25 - max(0.0, dx - 0.20) * 1.35 + cleave_wave * 0.45
    elif dx < ridge_curve:
        # Sunlit NW/west cleaved slate face (#aac2db -> #8da7c6 -> #748eb0 -> #5e7599)
        shade = 4.25 - (dy - shelf_curve) * 1.42 - (ridge_curve - dx) * 0.32 + cleave_wave * 0.85
    else:
        # Cool shaded SE/east blue-slate flank (#5e7599 -> #4c5f80 -> #3c4b69 -> #38486b -> #283452)
        flank_t = (dx - ridge_curve) / max(0.35, 1.0 - ridge_curve)
        shade = 3.05 - flank_t * 2.25 - max(0.0, dy) * 1.55 + cleave_wave * 0.78

    if b.couloir > 0.1:
        alc_d = math.sqrt((dx * 1.15) ** 2 + ((dy - 0.04) * 1.30) ** 2)
        if alc_d < 0.70:
            shade -= b.couloir * (1.0 - alc_d / 0.70) * 2.85

    # Crisp frost-kissed sunlit arris along the slate cleavage ridge
    if abs(dx - ridge_curve) < 0.10 and shelf_curve <= dy < 0.40 and base_depth < 0.15:
        shade += 0.78

    # Secondary internal diagonal fracture step inside tall alpine monoliths
    frac_line = (dy - 0.06) + dx * (0.34 if b.tilt >= 0 else -0.34) + 0.06 * math.sin(dx * 3.0 + b.cx)
    if -0.07 < frac_line < 0.02 and -0.58 < dx < 0.50 and b.ry >= 10.2 and base_depth < 0.18:
        shade -= 1.45  # crisp diagonal frost crack
    elif 0.02 <= frac_line < 0.12 and -0.56 < dx < 0.46 and b.ry >= 10.2 and base_depth < 0.18:
        shade += 0.90  # sunlit lower sub-facet bevel

    shade += b.tone_bias * 1.25 + global_bias + grain * 1.25 + micro * 0.58

    if protruding_ledge and dy < -0.26:
        shade = max(shade, 5.45 + global_bias + grain * 0.55 + micro * 0.25)
    if bi_lt1 != bi and margin < 2.1 and dx < -0.05 and base_depth < 0.20:
        shade += 0.68
    if (bi_dn1 != bi or bi_dn2 != bi) and dy > 0.32:
        shade = min(shade, 0.45 + global_bias * 0.4 + grain * 0.38)
    if bi_rt1 != bi and margin < 1.9 and dx > 0.20:
        shade = min(shade, 0.75 + global_bias * 0.4 + grain * 0.32)

    # Deep frost-indigo cliff foot shade (`y=82..95` -> #283452 -> #1c233a -> #111424)
    if base_depth > 0.0:
        shade = shade * max(0.0, 1.0 - base_depth * 0.92) - base_depth * 4.85

    if shade < -1.15:
        return V_RGB[0]
    elif shade < -0.32:
        return V_RGB[1]
    elif shade < 0.22:
        return V_RGB[2]
    elif shade < 0.68:
        return V_RGB[3]
    else:
        ri = int(round(max(0.0, min(6.0, shade - 0.60))))
        return R_RGB[ri]


def render_face_panel(
    W: int,
    H: int,
    crags: list[AlpineCrag],
    snow_shelves: list[tuple[int, int, int]],
    icicles: list[tuple[int, int, int]],
    variant: int,
    seed: int,
) -> np.ndarray:
    """Render an opaque 64x96 or 64x48 horizontally seamless Hebra alpine glacier cliff face."""
    rgba = np.zeros((H, W, 4), dtype=np.uint8)
    rgb = np.zeros((H, W, 3), dtype=np.uint8)

    b_idx = np.zeros((H, W), dtype=np.int32)
    b_margin = np.zeros((H, W), dtype=np.float32)
    b_grain = np.zeros((H, W), dtype=np.float32)
    b_micro = np.zeros((H, W), dtype=np.float32)

    for y in range(H):
        for x in range(W):
            bi, _, _, margin, _, gr, mc = alpine_crag_field(
                x, y, crags, seed, period_x=W, periodic=True
            )
            b_idx[y, x] = bi
            b_margin[y, x] = margin
            b_grain[y, x] = gr
            b_micro[y, x] = mc

    foot_start = 81.8 if H == 96 else 36.8
    foot_span = 11.8 if H == 96 else 9.6

    for y in range(H):
        for x in range(W):
            rgb[y, x] = shade_alpine_crag_pixel(
                x, y, W, H, crags, b_idx, b_margin, b_grain, b_micro,
                foot_start=foot_start, foot_span=foot_span, seed=seed, periodic=True,
            )

    # Subtle snow-dusted horizontal rock shelves mid-wall
    for idx, (sx, sy, sw) in enumerate(snow_shelves):
        paint_midwall_snow_shelf(rgb, b_idx, sx, sy, sw, seed + idx * 59)

    # Thick scalloped overhanging alpine snowdrift + crisp hanging icicles along y=0..12!
    paint_snowdrift_and_icicles_lip(
        rgb, variant=variant, seed=seed, icicles=icicles, max_lip=10.8 if H == 96 else 8.8
    )

    rgba[:, :, :3] = rgb
    rgba[:, :, 3] = 255
    return rgba


# ---------------------------------------------------------------------------
# LOBE (64x96 RGBA) & LOBE-96 (64x128 RGBA) — TRANSPARENT TOP SNOWFIELD CAP!
# ---------------------------------------------------------------------------
def render_lobe_piece(H: int, rock_span: int, seed: int) -> np.ndarray:
    """Render lobe.png (64x96, rock_span=62) or lobe-96.png (64x128, rock_span=96).

    CRITICAL ENGINE CONTRACT:
      - Semi-circular top snowfield cap ABOVE the curved overhanging snow-lip line `rim_top[x]`
        is strictly TRANSPARENT (alpha = 0) so `sheerPaint.ts` `lobeEdge()` detects
        the exact cliff start!
      - Left half x=0..31 is sunlit west-curving promontory; right half x=32..63 is
        shaded darker east-curving flank.
    """
    W = 64
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    # Curved U-shaped promontory snow-lip line: outer tips (x=0, 63) at y=5, curving smoothly to y=24 at center
    rim_top: list[int] = []
    for x in range(W):
        nx = (x - 31.5) / 31.5  # -1.0 .. +1.0
        arc = math.sqrt(max(0.0, 1.0 - nx * nx * 0.92))
        scallop = math.sin(x * 0.36 + 0.8) * 0.75
        ry = int(round(5.0 + 19.5 * arc + scallop))
        rim_top.append(max(4, min(26, ry)))

    # Staggered interlocking alpine blue-slate crags & sunlit glacial ice facet wrapping the promontory
    crags: list[AlpineCrag] = []
    n_tiers = 4 if rock_span <= 66 else 5
    for tier in range(n_tiers):
        ty_base = 23.0 + tier * (rock_span / float(n_tiers))
        if tier % 2 == 0:
            crags.extend([
                AlpineCrag(cx=12.5, cy=ty_base - 3.0, rx=13.8, ry=10.0, z=1.38, tilt=-0.18, ridge_x=0.05,  shelf_y=-0.45, tone_bias=0.22, is_glacier=(tier == 2)),
                AlpineCrag(cx=32.0, cy=ty_base + 2.0, rx=14.6, ry=10.6, z=1.50, tilt=0.08,  ridge_x=-0.12, shelf_y=-0.46, tone_bias=0.08),
                AlpineCrag(cx=51.5, cy=ty_base - 3.0, rx=13.8, ry=10.0, z=1.20, tilt=0.20,  ridge_x=-0.28, shelf_y=-0.42, tone_bias=-0.28),
            ])
        else:
            crags.extend([
                AlpineCrag(cx=7.5,  cy=ty_base - 4.5, rx=10.5, ry=9.4,  z=1.24, tilt=-0.22, ridge_x=0.08,  shelf_y=-0.44, tone_bias=0.24),
                AlpineCrag(cx=23.5, cy=ty_base + 1.0, rx=13.4, ry=10.4, z=1.46, tilt=-0.10, ridge_x=-0.08, shelf_y=-0.46, tone_bias=0.18, is_glacier=(tier == 1)),
                AlpineCrag(cx=41.5, cy=ty_base + 1.5, rx=13.4, ry=10.4, z=1.36, tilt=0.12,  ridge_x=-0.22, shelf_y=-0.44, tone_bias=-0.14),
                AlpineCrag(cx=56.5, cy=ty_base - 4.5, rx=10.5, ry=9.4,  z=1.14, tilt=0.24,  ridge_x=-0.30, shelf_y=-0.40, tone_bias=-0.32),
            ])

    b_idx = np.zeros((H, W), dtype=np.int32)
    b_margin = np.zeros((H, W), dtype=np.float32)
    b_grain = np.zeros((H, W), dtype=np.float32)
    b_micro = np.zeros((H, W), dtype=np.float32)

    for y in range(H):
        for x in range(W):
            bi, _, _, margin, _, gr, mc = alpine_crag_field(
                x, y, crags, seed, period_x=W, periodic=False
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
        turn_bias = -1.20 * nx - 0.40 * max(0.0, nx)
        pillow_wave = int(round(math.sin(x * 0.42 + 0.4) * 0.8))
        lip_h = (8 if abs(nx) < 0.72 else 6) + pillow_wave
        lip_bot_ys[x] = y0 + lip_h - 1

        for y in range(y0, y1):
            rel_y = y - y0
            foot_d = max(0.0, (rel_y - (rock_span - 14.0)) / 12.8)

            if rel_y < lip_h:
                # Curved pillowy overhanging alpine snowdrift lip starting cleanly at y0 (alpha=0 above y0!)
                cl = hash2(x // 2, rel_y, seed + 91)
                if rel_y == 0:
                    col = S_RGB[5] if nx < 0.12 else (S_RGB[4] if nx < 0.52 else S_RGB[2])
                elif rel_y <= 2:
                    if nx < -0.10:
                        col = S_RGB[5] if cl > 0.35 else S_RGB[4]
                    elif nx < 0.36:
                        col = S_RGB[4] if cl > 0.42 else S_RGB[3]
                    else:
                        col = S_RGB[2] if cl > 0.42 else S_RGB[1]
                elif rel_y < lip_h - 2:
                    col = S_RGB[3] if nx < -0.05 else (S_RGB[2] if nx < 0.42 else S_RGB[1])
                elif rel_y == lip_h - 2:
                    col = S_RGB[2] if nx < -0.15 else (S_RGB[1] if nx < 0.35 else S_RGB[0])
                else:
                    col = S_RGB[0] if nx < 0.28 else I_RGB[0]
            elif rel_y < lip_h + 2:
                # Deep frost-indigo overhang shadow directly beneath the curved snowdrift lip
                col = V_RGB[0] if (rel_y == lip_h or nx > 0.10) else V_RGB[1]
            else:
                col = shade_alpine_crag_pixel(
                    x, y, W, H, crags, b_idx, b_margin, b_grain, b_micro,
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

    # Hanging icicles along the curved overhanging snow-lip!
    for ic_x, ic_w, ic_len in [(14, 2, 4), (24, 3, 5), (36, 2, 5), (47, 2, 4)]:
        ry = lip_bot_ys[ic_x]
        if ry > 0:
            paint_hanging_icicle(rgba[:, :, :3], ic_x, ry, ic_w, ic_len, periodic=False)

    return rgba


# ---------------------------------------------------------------------------
# CORNER (64x96 RGBA) — 45° SNOW-DRAPED ALPINE RIDGE CORNER
# ---------------------------------------------------------------------------
def render_corner_piece(seed: int = 505) -> np.ndarray:
    """Render corner.png (64x96 RGBA): monumental 45° snow-draped alpine ridge corner."""
    W, H = 64, 96
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    crags = [
        # Upper tier wrapping around x=33 prow
        AlpineCrag(cx=20.0, cy=22.0, rx=17.0, ry=10.0, z=1.48, tilt=-0.22, ridge_x=0.32,  shelf_y=-0.46, tone_bias=0.22),
        AlpineCrag(cx=48.0, cy=20.0, rx=15.0, ry=9.4,  z=1.22, tilt=0.26,  ridge_x=-0.28, shelf_y=-0.42, tone_bias=-0.28),
        # Upper-mid tier: sunlit glacial ice facet on west + massive central ridge crag + shaded east flank
        AlpineCrag(cx=14.0, cy=41.5, rx=13.0, ry=10.8, z=1.38, tilt=-0.24, ridge_x=0.14,  shelf_y=-0.45, is_glacier=True, tone_bias=0.20),
        AlpineCrag(cx=34.0, cy=43.0, rx=14.6, ry=11.8, z=1.56, tilt=0.08,  ridge_x=-0.10, shelf_y=-0.47, tone_bias=0.10),
        AlpineCrag(cx=53.5, cy=40.5, rx=11.5, ry=10.4, z=1.16, tilt=0.28,  ridge_x=-0.30, shelf_y=-0.40, tone_bias=-0.34),
        # Lower-mid tier: wide sunlit west slate shelf + shaded east escarpment
        AlpineCrag(cx=22.0, cy=63.5, rx=16.5, ry=11.0, z=1.50, tilt=-0.18, ridge_x=0.30,  shelf_y=-0.46, tone_bias=0.18),
        AlpineCrag(cx=47.5, cy=62.0, rx=15.0, ry=10.8, z=1.26, tilt=0.24,  ridge_x=-0.28, shelf_y=-0.42, tone_bias=-0.30),
        # Grounded base corner buttresses
        AlpineCrag(cx=18.5, cy=82.5, rx=14.5, ry=13.5, z=1.24, tilt=-0.16, ridge_x=0.10,  shelf_y=-0.44),
        AlpineCrag(cx=35.5, cy=83.5, rx=13.2, ry=13.8, z=1.38, tilt=0.05,  ridge_x=-0.10, shelf_y=-0.45),
        AlpineCrag(cx=51.0, cy=81.0, rx=12.5, ry=13.0, z=1.12, tilt=0.22,  ridge_x=-0.28, shelf_y=-0.40, tone_bias=-0.34),
    ]

    b_idx = np.zeros((H, W), dtype=np.int32)
    b_margin = np.zeros((H, W), dtype=np.float32)
    b_grain = np.zeros((H, W), dtype=np.float32)
    b_micro = np.zeros((H, W), dtype=np.float32)

    for y in range(H):
        for x in range(W):
            bi, _, _, margin, _, gr, mc = alpine_crag_field(
                x, y, crags, seed, period_x=W, periodic=False
            )
            b_idx[y, x] = bi
            b_margin[y, x] = margin
            b_grain[y, x] = gr
            b_micro[y, x] = mc

    lip_bot_ys: list[int] = [0] * W

    for x in range(W):
        dx_c = abs(x - 31.5)
        chamfer = max(0.0, dx_c - 5.5) * 0.46
        scallop = int(round(math.sin(x * 0.38 + 0.5) * 0.8))
        y_top = max(3, int(round(16.0 - chamfer)) + scallop)
        y_bot = min(H, int(round(95.0 - chamfer * 0.82)) + scallop)

        x_trim = 2 if (x in (0, 63) and hash2(x, 19, seed) > 0.35) else 0
        is_east = x >= 33
        bias = 0.26 if x < 29 else (-0.54 if x > 35 else (0.26 - (x - 29) * 0.13))
        lip_h = 7 if dx_c < 20 else 6
        lip_bot_ys[x] = y_top + x_trim + lip_h - 1

        for y in range(y_top + x_trim, y_bot - x_trim):
            rel_y = y - (y_top + x_trim)
            if rel_y < lip_h:
                if rel_y == 0:
                    col = S_RGB[5] if not is_east else S_RGB[3]
                elif rel_y <= 2:
                    col = S_RGB[5] if (not is_east and rel_y == 1) else (S_RGB[4] if not is_east else S_RGB[2])
                elif rel_y < lip_h - 1:
                    col = S_RGB[3] if not is_east else S_RGB[1]
                else:
                    col = S_RGB[1] if not is_east else S_RGB[0]
            elif rel_y < lip_h + 2:
                col = V_RGB[0] if (rel_y == lip_h or is_east) else V_RGB[1]
            else:
                col = shade_alpine_crag_pixel(
                    x, y, W, H, crags, b_idx, b_margin, b_grain, b_micro,
                    foot_start=y_bot - 12.5,
                    foot_span=12.0,
                    seed=seed,
                    periodic=False,
                    global_bias=bias,
                )

            rgba[y, x, :3] = col
            rgba[y, x, 3] = 255

    # Crisp hanging icicles on the 45° snow-draped ridge prow!
    for ic_x, ic_w, ic_len in [(18, 2, 4), (29, 3, 5), (42, 2, 4)]:
        ry = lip_bot_ys[ic_x]
        if ry > 0:
            paint_hanging_icicle(rgba[:, :, :3], ic_x, ry, ic_w, ic_len, periodic=False)

    return rgba


# ---------------------------------------------------------------------------
# SIDE (32x96 RGBA) — 0..15 SUNLIT WEST FLANK, 16..31 SHADED EAST FLANK
# ---------------------------------------------------------------------------
def render_side_piece(face_ref: np.ndarray, seed: int = 607) -> np.ndarray:
    """Render side.png (32x96 RGBA): x=0..15 sunlit west flank, x=16..31 shaded east flank."""
    W, H = 32, 96
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    rock_index = {c: i for i, c in enumerate(ROCK11_RGB)}
    snow_index = {c: i for i, c in enumerate(S_RGB)}
    ice_index = {c: i for i, c in enumerate(I_RGB)}

    def shift_col(c: tuple[int, int, int], step: int) -> tuple[int, int, int]:
        if c in rock_index:
            return ROCK11_RGB[max(0, min(len(ROCK11_RGB) - 1, rock_index[c] + step))]
        if c in snow_index:
            s_step = 1 if step > 0 else (-1 if step < 0 else 0)
            return S_RGB[max(0, min(len(S_RGB) - 1, snow_index[c] + s_step))]
        if c in ice_index:
            i_step = 1 if step > 0 else (-1 if step < 0 else 0)
            return I_RGB[max(0, min(len(I_RGB) - 1, ice_index[c] + i_step))]
        return c

    for y in range(H):
        w_jut = 0 if (int(value_noise_2d(1.0, y, 4.0, 7.5, seed) * 10) >= 3) else 1
        e_jut = 0 if (int(value_noise_2d(29.0, y, 4.0, 7.5, seed + 31) * 10) >= 3) else 1

        # West sunlit alpine flank (x = w_jut .. 15)
        for x in range(w_jut, 16):
            src_x = (x + 18) % 64
            base_c = tuple(int(v) for v in face_ref[y, src_x, :3])
            if x == w_jut:
                c = V_RGB[1] if y > 80 else (S_RGB[4] if y <= 8 else R_RGB[1])
            elif x == w_jut + 1 and 10 < y < 80:
                c = shift_col(base_c, +2)
            else:
                c = shift_col(base_c, +1)
            rgba[y, x, :3] = c
            rgba[y, x, 3] = 255

        # East shaded alpine flank (x = 16 .. 31 - e_jut)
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
# RIM (48x16 RGBA) — 0..15 NORTH, 16..31 WEST, 32..47 EAST SNOWDRIFT RIM
# ---------------------------------------------------------------------------
def render_rim_piece(seed: int = 709) -> np.ndarray:
    """Render rim.png (48x16 RGBA): 0..15 north snowdrift rim, 16..31 west, 32..47 east."""
    W, H = 48, 16
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    # 1) North snowdrift rim (x=0..15, y=0 outer north edge, fading inward to transparent)
    for x in range(16):
        wave = value_noise_periodic_x(x, 1.0, 16, 4.5, 4.0, seed)
        reach = 5 + int(round(wave * 2.4))
        for y in range(reach):
            if y == 0:
                col = S_RGB[1] if wave < 0.35 else S_RGB[2]
            elif y == 1:
                col = S_RGB[5]
            elif y == 2:
                col = S_RGB[5] if wave > 0.42 else S_RGB[4]
            elif y == 3:
                col = S_RGB[4] if ((x // 2) % 3 != 0) else S_RGB[3]
            else:
                if hash2(x // 2, y, seed + 11) < 0.32 and y == reach - 1:
                    continue
                col = S_RGB[3] if y == 4 else S_RGB[2]
            rgba[y, x, :3] = col
            rgba[y, x, 3] = 255

    # 2) West sunlit snowdrift rim (x=16..31, dx=x-16=0 outer west edge, fading inward to transparent)
    for y in range(16):
        wave = value_noise_periodic_x(y, 2.0, 16, 4.5, 4.0, seed + 29)
        reach = 5 + int(round(wave * 2.4))
        for dx in range(reach):
            x = 16 + dx
            if dx == 0:
                col = S_RGB[2]
            elif dx in (1, 2):
                col = S_RGB[5] if (dx == 1 or wave > 0.42) else S_RGB[4]
            elif dx == 3:
                col = S_RGB[4]
            else:
                if hash2(dx, y // 2, seed + 41) < 0.32 and dx == reach - 1:
                    continue
                col = S_RGB[3] if dx == 4 else S_RGB[2]
            rgba[y, x, :3] = col
            rgba[y, x, 3] = 255

    # 3) East shaded snowdrift rim (x=32..47, de=47-x=0 outer east edge, fading inward to transparent)
    for y in range(16):
        wave = value_noise_periodic_x(y, 3.0, 16, 4.5, 4.0, seed + 59)
        reach = 5 + int(round(wave * 2.4))
        for de in range(reach):
            x = 47 - de
            if de == 0:
                col = S_RGB[0] if wave > 0.38 else R_RGB[1]
            elif de == 1:
                col = S_RGB[1] if wave < 0.5 else S_RGB[2]
            elif de == 2:
                col = S_RGB[2]
            elif de == 3:
                col = S_RGB[3] if wave > 0.45 else S_RGB[2]
            else:
                if hash2(de, y // 2, seed + 73) < 0.35 and de == reach - 1:
                    continue
                col = S_RGB[3]
            rgba[y, x, :3] = col
            rgba[y, x, 3] = 255

    return rgba


# ---------------------------------------------------------------------------
# DROP (64x48 RGBA) — DEEP GLACIAL RAVINE UNDERSIDE FADING TO #111424 & ALPHA 0
# ---------------------------------------------------------------------------
def render_drop_piece(seed: int = 811) -> np.ndarray:
    """Render drop.png (64x48 RGBA): glacial ravine underside fading cleanly to #111424 & transparent bottom."""
    W, H = 64, 48
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    for x in range(W):
        # Periodic jagged slate & frozen ice root columns plunging into the glacial crevasse
        rib1 = math.sin(2.0 * math.pi * x / 64.0 * 3.0 + 0.5)
        rib2 = math.cos(2.0 * math.pi * x / 64.0 * 5.0 + 1.1)
        nw = value_noise_periodic_x(x, 6.0, 64, 5.0, 6.0, seed)
        max_y = int(round(35.0 + 6.5 * rib1 + 3.6 * rib2 + (nw - 0.5) * 4.8))
        max_y = max(26, min(47, max_y))

        # Organic tapered glacial-ice root veins tucked inside the 3 main overhanging ravine ribs
        ice_reach = max(0.0, (rib1 - 0.25) * 16.0 + (nw - 0.4) * 4.0)

        for y in range(max_y):
            t = y / float(max(1, max_y))
            gn = value_noise_periodic_x(x, y, 64, 4.0, 5.0, seed + 19)
            score = (1.0 - t) * 3.2 + rib1 * 0.45 + (gn - 0.5) * 0.85

            if y >= max_y - 2 and (y == max_y - 1 and rib2 < -0.2):
                continue

            if y < ice_reach and score > 2.05:
                col = I_RGB[1] if (y < ice_reach * 0.45 and gn > 0.48) else I_RGB[0]
            elif score > 2.45 and y < 11:
                col = R_RGB[0] if gn > 0.45 else V_RGB[3]
            elif score > 1.75 and y < 19:
                col = V_RGB[3] if gn > 0.52 else V_RGB[2]
            elif score > 1.05 and y < 28:
                col = V_RGB[2] if gn > 0.45 else V_RGB[1]
            elif y < 24 and score > 0.72:
                col = V_RGB[1]
            else:
                col = V_RGB[0]  # #111424 deepest frost-indigo void

            rgba[y, x, :3] = col
            rgba[y, x, 3] = 255

    return rgba


# ---------------------------------------------------------------------------
# STAIRS-1 (32x80 OPAQUE) & STAIRS-2 (32x160 OPAQUE) — RITO CEDAR & FROST-STONE STAIRS
# ---------------------------------------------------------------------------
def render_hebra_stairs(H: int, face_ref: np.ndarray, seed: int = 907) -> np.ndarray:
    """Render stairs-1.png (32x80 opaque) or stairs-2.png (32x160 opaque).

    Rito alpine cedar timber & carved frost-stone mountain stairs featuring:
      - Outer snow-capped blue-slate cliff shoulders (x=0..4, x=27..31)
      - Rito cedar timber balustrade posts & rails (x=5..7, x=24..26) topped with pillowy snow caps!
      - Frost-stone & cedar-edged mountain treads (x=8..23) with crisp snow-dusted tread corners!
    """
    W = 32
    rgba = np.zeros((H, W, 4), dtype=np.uint8)
    rgb = np.zeros((H, W, 3), dtype=np.uint8)

    # 1. Outer blue-slate & snow cliff shoulders mapped from face_ref
    for y in range(H):
        fy = int(round(y * 95.0 / max(1, H - 1))) if H == 80 else (
            y if y < 80 else 16 + ((y - 16) % 64) if y < H - 16 else 96 - (H - y)
        )
        fy = max(0, min(95, fy))
        for x in range(0, 6):
            rgb[y, x] = face_ref[fy, x, :3]
        for x in range(26, 32):
            rgb[y, x] = face_ref[fy, 64 - (32 - x), :3]

    # 2. Rito cedar timber balustrades (x=5..7, x=24..26) with pillowy snow caps every 16px!
    for y in range(5, H):
        foot_dark = max(0.0, (y - (H - 12.5)) / 11.5)
        tier_mod = (y - 5) % 16

        jut_l = 1 if (20 <= (y % 48) <= 30) else 0
        jut_r = 1 if (32 <= (y % 48) <= 42) else 0
        rgb[y, 4 + jut_l] = V_RGB[0] if foot_dark > 0.35 else V_RGB[1]
        rgb[y, 27 - jut_r] = V_RGB[0] if foot_dark > 0.35 else V_RGB[1]

        # Left cedar balustrade (x=5..7)
        for bx in (5, 6, 7):
            if bx <= 4 + jut_l:
                continue
            if tier_mod == 0:
                col = V_RGB[1]
            elif tier_mod in (1, 2) and y < H - 14:
                # Pillowy snow cap perched atop each Rito cedar post!
                if tier_mod == 1:
                    col = S_RGB[5] if bx <= 6 else S_RGB[4]
                else:
                    col = S_RGB[3] if bx == 5 else (S_RGB[2] if bx == 6 else S_RGB[0])
            elif tier_mod == 3:
                col = T_RGB[4] if bx == 5 else (T_RGB[3] if bx == 6 else T_RGB[1])
            elif tier_mod in (6, 7) and y < H - 14:
                # Lashed cedar cross-binding band
                col = T_RGB[4] if (tier_mod == 6 and bx == 6) else T_RGB[2]
            else:
                col = T_RGB[3] if bx == 5 else (T_RGB[2] if bx == 6 else T_RGB[0])

            if foot_dark > 0.60:
                col = V_RGB[0] if foot_dark > 0.84 else V_RGB[1]
            elif foot_dark > 0.28 and col not in V_RGB:
                col = T_RGB[0]
            rgb[y, bx] = col

        # Right cedar balustrade (x=24..26)
        for bx in (24, 25, 26):
            if bx >= 27 - jut_r:
                continue
            if tier_mod == 0:
                col = V_RGB[1]
            elif tier_mod in (1, 2) and y < H - 14:
                if tier_mod == 1:
                    col = S_RGB[5] if bx == 24 else S_RGB[3]
                else:
                    col = S_RGB[2] if bx == 24 else S_RGB[0]
            elif tier_mod == 3:
                col = T_RGB[3] if bx == 24 else T_RGB[1]
            elif tier_mod in (6, 7) and y < H - 14:
                col = T_RGB[3] if (tier_mod == 6 and bx == 24) else T_RGB[1]
            else:
                col = T_RGB[2] if bx == 24 else (T_RGB[1] if bx == 25 else T_RGB[0])

            if foot_dark > 0.60:
                col = V_RGB[0] if foot_dark > 0.84 else V_RGB[1]
            elif foot_dark > 0.28 and col not in V_RGB:
                col = T_RGB[0]
            rgb[y, bx] = col

    # 3. Top snow-dusted threshold & Rito cedar head-beam landing (y = 0..7, x = 5..26)
    for y in range(0, 8):
        for x in range(5, 27):
            if x in (5, 6, 7, 24, 25, 26):
                # Snow-capped top cedar newel posts
                if y <= 2:
                    rgb[y, x] = S_RGB[5] if (y <= 1 and x not in (7, 26)) else S_RGB[3]
                elif y == 3:
                    rgb[y, x] = S_RGB[1]
                elif y <= 6:
                    rgb[y, x] = T_RGB[3] if x in (5, 24) else (T_RGB[2] if x in (6, 25) else T_RGB[0])
                else:
                    rgb[y, x] = V_RGB[1]
                continue

            gr = hash2(x // 2, y, seed + 31)
            if y <= 2:
                # Compacted alpine snow path leading onto top stair
                col = S_RGB[5] if (y == 0 or (10 <= x <= 21 and gr > 0.35)) else S_RGB[4]
            elif y == 3:
                # Snow overhang onto top Rito cedar nosing beam
                col = S_RGB[4] if x in (8, 9, 22, 23) else (S_RGB[2] if gr > 0.45 else T_RGB[4])
            elif y == 4:
                col = T_RGB[4] if 10 <= x <= 21 else T_RGB[3]
            elif y == 5:
                col = T_RGB[2] if 9 <= x <= 22 else T_RGB[1]
            elif y == 6:
                col = T_RGB[0]
            else:
                col = V_RGB[0] if x <= 9 else V_RGB[1]
            rgb[y, x] = col

    # 4. Rito cedar-nosed & frost-stone mountain steps with snow-dusted tread corners (y = 8..H-1, x = 8..23)
    step_h = 6
    for y in range(8, H):
        foot_dark = max(0.0, (y - (H - 11.5)) / 10.5)

        # Mid-cliff Rito cedar & frost-stone scenic landing on stairs-2 (y = 74..85)!
        if H == 160 and 74 <= y <= 85:
            ly = y - 74
            for x in range(8, 24):
                gr = hash2(x // 2, ly, seed + 99)
                in_snow_corner = (x <= 10 and ly <= 4) or (x >= 21 and 3 <= ly <= 7)
                if ly == 0:
                    col = S_RGB[5] if x in (8, 9, 22, 23) else (T_RGB[4] if 10 <= x <= 21 else T_RGB[3])
                elif ly <= 7:
                    if in_snow_corner and (x in (8, 9, 22, 23) or gr > 0.38):
                        col = S_RGB[5] if ly <= 2 else (S_RGB[4] if x <= 10 else S_RGB[3])
                    elif ly in (3, 4):
                        # Carved frost-stone slab band across center of mid-landing
                        col = R_RGB[5] if (11 <= x <= 20 and gr > 0.40) else R_RGB[4]
                    else:
                        # Warm Rito cedar planks framing the frost-stone center
                        col = T_RGB[3] if (10 <= x <= 21 and gr > 0.35) else T_RGB[2]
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

        # Alternate generous snow-dusted corners along left (x=8..10) & right (x=21..23) tread edges!
        snow_l_w = 3 if (step_idx % 2 == 0) else 2
        snow_r_w = 3 if (step_idx % 2 == 1) else 2

        for x in range(8, 24):
            gr = hash2(x // 2, step_idx * 7 + ry, seed + 103)
            is_snow_l = (x < 8 + snow_l_w) and (ry <= 2) and (foot_dark < 0.35)
            is_snow_r = (x >= 24 - snow_r_w) and (ry <= 2) and (foot_dark < 0.35)

            if is_snow_l or is_snow_r:
                # Crisp snow-dusted tread corners banked against the cedar balustrades!
                if ry == 0:
                    col = S_RGB[5] if is_snow_l else S_RGB[4]
                elif ry == 1:
                    col = S_RGB[4] if is_snow_l else S_RGB[3]
                else:
                    col = S_RGB[2] if is_snow_l else S_RGB[1]
            elif ry == 0:
                # Warm Rito cedar timber front nosing beam (#cba88c / #a88068)
                if x == 8:
                    col = T_RGB[2]
                elif 10 <= x <= 21:
                    col = T_RGB[4] if gr > 0.25 else T_RGB[3]
                else:
                    col = T_RGB[3] if gr > 0.40 else T_RGB[2]
            elif ry in (1, 2):
                # Chiseled blue-grey frost-stone tread surface behind the cedar nosing!
                if has_joint and x == joint_x:
                    col = R_RGB[1] if ry == 1 else R_RGB[0]
                elif ry == 1:
                    col = R_RGB[5] if (11 <= x <= 20 and gr > 0.38) else R_RGB[4]
                else:
                    col = R_RGB[4] if (11 <= x <= 20 and gr > 0.48) else R_RGB[3]
            elif ry == 3:
                # Cedar timber under-nosing riser
                col = T_RGB[1] if (11 <= x <= 20 and gr > 0.45) else T_RGB[0]
            elif ry == 4:
                col = V_RGB[0] if (x <= 9 or x == 23 or gr < 0.36) else V_RGB[1]
            else:
                col = V_RGB[1] if (x <= 9 or x == 23) else (V_RGB[2] if gr > 0.38 else V_RGB[1])

            if foot_dark > 0.70:
                col = V_RGB[0] if (ry >= 3 or x in (8, 23)) else V_RGB[1]
            elif foot_dark > 0.36:
                if col in S_RGB:
                    col = R_RGB[2]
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
# FALLS (192x64 RGBA) — 4-FRAME ICY MOUNTAIN MELTWATER WATERFALL
# ---------------------------------------------------------------------------
def render_falls_piece(seed: int = 1009) -> np.ndarray:
    """Render falls.png (192x64 RGBA): 4-frame crisp icy mountain meltwater waterfall.

    Zones per 48x64 frame:
      - x_local = 7..40, y = 0..15:  White foaming snow-rimmed glacial crest + flanking ice/icicles
      - x_local = 7..40, y = 16..47: Shimmering 32px-periodic glacial-cyan cascade
      - x_local = 2..45, y = 48..63: Frosty mist & ice-spray plunge billows
    """
    W, H = 192, 64
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    for frame in range(4):
        ox = frame * 48
        phase_y = frame * 8  # exact 8px shift per frame over 32px vertical repeat!

        for lx in range(48):
            x = ox + lx

            # 1) White foaming snow-rimmed crest (y = 0..15, x_local = 7..40)
            if 7 <= lx <= 40:
                u = (lx - 7) / 33.0
                lip_curve = int(round(1.8 + 1.4 * math.sin(u * math.pi) + 0.5 * math.cos(lx * 0.6)))
                edge_l = lx - 7
                edge_r = 40 - lx

                for y in range(lip_curve, 16):
                    py_crest = (y - 16 - phase_y) % 32
                    s_col = value_noise_periodic_x(py_crest, lx * 1.4, 32, 5.5, 2.4, seed + 11)
                    rip = math.sin(y * 0.85 - frame * math.pi * 0.5 + math.sin(lx * 0.5) * 0.8)

                    # Snow-rimmed ice shelves pinching the left & right waterfall lip (edge_l <= 3 or edge_r <= 3)
                    if y <= lip_curve + 5 and (edge_l <= 3 or edge_r <= 3):
                        if y <= lip_curve + 2:
                            col = S_RGB[5] if edge_l <= 3 else S_RGB[4]
                        elif y <= lip_curve + 4:
                            col = S_RGB[3] if edge_l <= 3 else S_RGB[2]
                        else:
                            col = I_RGB[3] if edge_l <= 3 else I_RGB[1]
                    elif y < lip_curve + 2:
                        col = I_RGB[1] if (edge_l < 5 or edge_r < 5) else I_RGB[2]
                    elif y < 8:
                        if edge_r == 0:
                            col = I_RGB[0]
                        elif edge_r <= 2:
                            col = I_RGB[1]
                        elif rip > 0.18 or s_col > 0.54:
                            col = S_RGB[5] if y >= 5 else I_RGB[4]
                        else:
                            col = I_RGB[3] if s_col > 0.36 else I_RGB[2]
                    else:
                        # White foaming snow-melt crest plunging over the glacial drop (y = 8..15)
                        if edge_r == 0:
                            col = I_RGB[0]
                        elif edge_r <= 2:
                            col = I_RGB[2] if s_col > 0.50 else I_RGB[1]
                        elif edge_l == 0:
                            col = I_RGB[4]
                        elif s_col > 0.52 or (8 <= y <= 12 and rip > -0.20):
                            col = S_RGB[5] if (y <= 11 and rip > 0.15) else I_RGB[4]
                        elif s_col > 0.30:
                            col = I_RGB[3]
                        else:
                            col = I_RGB[2]

                    rgba[y, x, :3] = col
                    rgba[y, x, 3] = 255

            # 2) Shimmering glacial-cyan cascade (y = 16..47, x_local = 7..40, seamless 32px period!)
            if 7 <= lx <= 40:
                edge_l = lx - 7
                edge_r = 40 - lx
                for y in range(16, 48):
                    py = (y - 16 - phase_y) % 32
                    s1 = value_noise_periodic_x(py, lx * 1.4, 32, 5.5, 2.4, seed + 11)
                    s2 = value_noise_periodic_x(py, lx * 0.8 + 7.0, 32, 10.5, 3.5, seed + 29)
                    flow = s1 * 0.62 + s2 * 0.38

                    if edge_r == 0:
                        col = I_RGB[0]
                    elif edge_r <= 2:
                        col = I_RGB[1] if flow > 0.45 else I_RGB[0]
                    elif edge_l == 0:
                        col = I_RGB[4] if flow > 0.45 else I_RGB[3]
                    else:
                        if flow > 0.72:
                            col = S_RGB[5]  # crisp white meltwater foam streak
                        elif flow > 0.58:
                            col = I_RGB[4]  # sparkling ice-cyan ribbon
                        elif flow > 0.42:
                            col = I_RGB[3]  # bright glacial cyan stream
                        elif flow > 0.27:
                            col = I_RGB[2]  # mid glacial water body
                        elif flow > 0.16:
                            col = I_RGB[1]  # deep sapphire-cyan trough
                        else:
                            col = I_RGB[0]  # deep glacial shadow streak

                    rgba[y, x, :3] = col
                    rgba[y, x, 3] = 255

            # 3) Frosty mist splash & ice-foam billows (y = 48..63, x_local = 4..43, 100% cohesive silhouette!)
            if 4 <= lx <= 43:
                u_sp = (lx - 23.5) / 20.5  # -1..+1
                dome = math.cos(max(-1.0, min(1.0, u_sp)) * math.pi * 0.5)
                puff = (
                    0.58 * dome
                    + 0.24 * math.sin(lx * 0.42 + frame * math.pi * 0.5) * dome
                    + 0.16 * math.cos(lx * 0.72 - frame * math.pi * 0.5) * dome
                )
                y_max = int(round(53.0 + puff * 9.5))
                y_min = 48 if (7 <= lx <= 40) else int(round(49.5 + (len_out := (7 - lx if lx < 7 else lx - 40)) * 1.1))
                if y_max <= y_min:
                    continue

                for y in range(max(48, y_min), min(64, y_max)):
                    dy_sp = (y - y_min) / max(1.0, float(y_max - y_min))
                    bub = hash2((lx + frame * 3) // 2, (y + frame) // 2, seed + 71)
                    if dy_sp < 0.38 and abs(u_sp) < 0.78:
                        col = S_RGB[5] if (bub > 0.30 or dy_sp < 0.20) else I_RGB[4]
                    elif dy_sp < 0.70:
                        col = S_RGB[4] if (bub > 0.60 and u_sp < 0.35) else (I_RGB[4] if bub > 0.30 else I_RGB[3])
                    else:
                        col = I_RGB[2] if bub > 0.45 else (I_RGB[1] if bub > 0.20 else S_RGB[1])

                    rgba[y, x, :3] = col
                    rgba[y, x, 3] = 255

    return rgba


# ---------------------------------------------------------------------------
# CAVE-UPPER (32x32 RGBA) & CAVE-LOWER (32x48 RGBA) — ICE-RIMMED GLACIAL CAVERN ARCH
# ---------------------------------------------------------------------------
def render_cave_pieces(seed: int = 1103) -> tuple[np.ndarray, np.ndarray]:
    """Render cave-upper.png (32x32 RGBA) & cave-lower.png (32x48 RGBA):
    ice-rimmed glacial cavern arch with snowdrift brow, hanging icicles & deep #111424 indigo interior.
    """
    W = 32
    upper = np.zeros((32, W, 4), dtype=np.uint8)
    lower = np.zeros((48, W, 4), dtype=np.uint8)

    # --- CAVE-UPPER (32x32): Pillowy snowdrift arch crown + faceted glacial cyan ice arch + hanging icicles ---
    for y in range(32):
        for x in range(W):
            dx = abs(x - 15.5)
            max_dx = 15.5 - max(0.0, (9.0 - y) * 0.72) + (hash2(x // 2, y // 2, seed) - 0.5) * 1.1
            if y < 2 or dx > max_dx:
                continue

            is_right = x >= 16
            gr = hash2(x // 2, y // 2, seed + 17)

            # Pillowy snowdrift cap draping the cavern brow (y = 2..9)
            snow_brow_bot = int(round(8.5 + 1.8 * math.cos((x - 15.5) / 15.5 * math.pi * 0.8)))
            if y <= snow_brow_bot:
                if y <= 4:
                    col = S_RGB[5] if not is_right else S_RGB[4]
                elif y < snow_brow_bot - 1:
                    col = S_RGB[4] if not is_right else S_RGB[3]
                elif y == snow_brow_bot - 1:
                    col = S_RGB[2] if not is_right else S_RGB[1]
                else:
                    col = S_RGB[0]
            elif y >= 15:
                # Rounded glacial ice arch opening (y = 15..31)
                arch_half_w = max(0.0, 9.2 - max(0.0, (24.0 - y) * 0.68))
                if y >= 18 and dx < arch_half_w:
                    # Deep frost-indigo cavern interior (#111424 / #1c233a receding inner ice wall)
                    if arch_half_w - dx <= 1.3 or y <= 19:
                        col = V_RGB[1] if is_right else V_RGB[2]
                    else:
                        col = V_RGB[0]
                elif dx <= arch_half_w + 3.6:
                    # Faceted translucent glacial cyan ice arch ring (`I` ramp)!
                    if y == 15:
                        col = V_RGB[1]
                    elif not is_right:
                        col = I_RGB[4] if (arch_half_w + 1.6 >= dx and gr > 0.35) else (I_RGB[3] if gr > 0.35 else I_RGB[2])
                    else:
                        col = I_RGB[2] if gr > 0.45 else (I_RGB[1] if gr > 0.25 else I_RGB[0])
                else:
                    # Fractured alpine blue-slate cliff surround
                    if dx > max_dx - 1.2:
                        col = V_RGB[1] if is_right else R_RGB[1]
                    elif not is_right:
                        col = R_RGB[4] if gr > 0.42 else R_RGB[3]
                    else:
                        col = R_RGB[1] if gr > 0.42 else R_RGB[0]
            else:
                # Blue-slate & ice keystone lintel between snow cap and arch ring (y = snow_brow_bot+1 .. 14)
                if y == snow_brow_bot + 1:
                    col = V_RGB[1]
                elif dx <= 4.5:
                    # Crystalline glacial ice keystone!
                    col = I_RGB[4] if (not is_right and dx <= 2.2) else (I_RGB[3] if not is_right else I_RGB[1])
                else:
                    col = (R_RGB[4] if gr > 0.40 else R_RGB[3]) if not is_right else (R_RGB[2] if gr > 0.45 else R_RGB[1])

            upper[y, x, :3] = col
            upper[y, x, 3] = 255

    # Crisp hanging icicles dangling from the glacial arch ceiling into the dark #111424 cavern mouth!
    arch_icicles = [(10, 21, 2, 5), (13, 19, 2, 7), (16, 18, 3, 6), (19, 19, 2, 5), (21, 21, 2, 4)]
    for ix, iy0, iw, ilen in arch_icicles:
        for dy in range(ilen):
            py = iy0 + dy
            if py >= 32:
                break
            if iw == 3 and dy <= 1:
                pts = [(ix - 1, S_RGB[5]), (ix, I_RGB[3]), (ix + 1, I_RGB[1])]
            elif dy < ilen - 2:
                pts = [(ix, S_RGB[5] if dy == 0 else I_RGB[4]), (ix + 1, I_RGB[2] if dy == 0 else I_RGB[1])]
            else:
                pts = [(ix, I_RGB[4] if dy < ilen - 1 else I_RGB[3])]
            for px, c in pts:
                if 0 <= px < W:
                    upper[py, px, :3] = c
                    upper[py, px, 3] = 255

    # --- CAVE-LOWER (32x48): Faceted glacial-ice jamb pillars, banked snowdrifts & #111424 indigo void ---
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
                # Frosted snow-and-ice cavern threshold sill at ground level (y = 44..47)
                if y == 44 and (6.2 <= dx <= 11.8):
                    col = S_RGB[5] if not is_right else S_RGB[3]
                elif y == 45:
                    col = S_RGB[3] if dx >= 5.5 else I_RGB[1]
                elif y == 46:
                    col = S_RGB[1] if dx >= 6.5 else V_RGB[2]
                else:
                    col = V_RGB[1] if dx < 8.5 else V_RGB[0]
            elif dx < open_half_w:
                # Deep frost-indigo cavern interior (#111424) with subtle icy inner rib on left wall
                if not is_right and (open_half_w - dx) <= 1.4 and y < 42:
                    col = I_RGB[0] if (y % 11 < 6) else V_RGB[2]
                elif is_right and (open_half_w - dx) <= 1.1:
                    col = V_RGB[1]
                elif y >= 42:
                    col = V_RGB[1] if (y >= 43 and dx < 6.0) else V_RGB[0]
                else:
                    col = V_RGB[0]
            elif dx <= 12.2:
                # Faceted glacial-cyan ice jamb pillars (`I` ramp) with snow banked at foot (y >= 39)
                if y >= 39:
                    col = (S_RGB[4] if y <= 41 else S_RGB[2]) if not is_right else (S_RGB[2] if y <= 41 else S_RGB[0])
                elif y % 12 == 0:
                    col = I_RGB[0] if not is_right else V_RGB[2]  # horizontal ice fracture joint
                elif not is_right:
                    col = I_RGB[4] if (dx < 9.8 and gr > 0.35) else (I_RGB[3] if gr > 0.32 else I_RGB[2])
                else:
                    col = I_RGB[2] if (dx < 9.8 and gr > 0.48) else (I_RGB[1] if gr > 0.30 else I_RGB[0])
            else:
                # Outer alpine blue-slate cliff surround + deep frost-indigo foot shadow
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
    """Render ladder.png (32x64 RGBA): Rito alpine cedar-and-rope mountain ladder with frost/snow touches.

    Zones (sheerPaint.ts contract):
      - y = 0..15:  Snow-dusted plateau cedar mooring pegs & rope hooks (y=0..3 transparent)
      - y = 16..47: 32px seamless vertical repeat (rails x=8..10 & x=21..23, rungs every 8px)
      - y = 48..63: Bottom 16px resting cleanly at snowy cliff foot
    """
    W, H = 32, 64
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    def put(x: int, y: int, c: tuple[int, int, int]) -> None:
        if 0 <= x < W and 0 <= y < H:
            rgba[y, x, :3] = c
            rgba[y, x, 3] = 255

    # 1. Snow-capped top Rito cedar mooring stakes & rope hooks (y = 5..15)
    for rx0 in (8, 21):
        # Pillowy snow tuft atop mooring stake (y = 5..6)
        put(rx0, 5, S_RGB[5])
        put(rx0 + 1, 5, S_RGB[5])
        put(rx0 + 2, 5, S_RGB[3])
        put(rx0, 6, S_RGB[4])
        put(rx0 + 1, 6, S_RGB[3])
        put(rx0 + 2, 6, S_RGB[1])
        for y in range(7, 10):
            put(rx0, y, T_RGB[3])
            put(rx0 + 1, y, T_RGB[2])
            put(rx0 + 2, y, T_RGB[0])
            put(rx0 + 3, y, V_RGB[1])
        # Frosted rope & cedar rail curving over snow lip (y = 10..15)
        for y in range(10, 16):
            put(rx0, y, S_RGB[4] if y in (10, 11) else T_RGB[3])
            put(rx0 + 1, y, T_RGB[4] if y in (11, 12) else T_RGB[2])
            put(rx0 + 2, y, T_RGB[1])
            put(rx0 + 3, y, V_RGB[1])

    # 2. Vertical Rito cedar timber side rails & cliff drop-shadow (y = 16..61)
    for y in range(16, 62):
        for rx0 in (8, 21):
            if y == 61:
                put(rx0, y, V_RGB[1])
                put(rx0 + 1, y, V_RGB[0])
                put(rx0 + 2, y, V_RGB[0])
                continue
            gr = hash2(rx0, y // 3, 3501)
            put(rx0 - 1, y, V_RGB[1])
            put(rx0, y, T_RGB[4] if gr > 0.45 else T_RGB[3])
            put(rx0 + 1, y, T_RGB[2] if gr > 0.35 else T_RGB[1])
            put(rx0 + 2, y, T_RGB[0])
            put(rx0 + 3, y, V_RGB[0] if y > 52 else V_RGB[1])

    # 3. Lashed cedar rungs every 8px (y_rung in 18, 26, 34, 42 [exact 32px period!], plus 50, 58)
    for ry0 in (18, 26, 34, 42, 50, 58):
        for x in range(7, 25):
            if x in (7, 8, 9, 10, 21, 22, 23, 24):
                # Frosted hemp-rope lashing knots around rail + rung joints!
                if x in (8, 9, 21, 22):
                    put(x, ry0 - 1, S_RGB[4] if x in (8, 21) else S_RGB[2])
                    put(x, ry0, T_RGB[4] if x in (8, 21) else T_RGB[3])
                    put(x, ry0 + 1, T_RGB[2])
                    put(x, ry0 + 2, T_RGB[0])
                elif x in (7, 24):
                    put(x, ry0, T_RGB[2] if x == 7 else T_RGB[0])
                    put(x, ry0 + 1, V_RGB[1])
            else:
                # Rito cedar rung spanning x = 11..20 with light snow/frost dust at outer rung corners (x=11,12,19,20)
                frost_corner = x in (11, 12, 19, 20)
                put(x, ry0 - 1, S_RGB[3] if frost_corner else V_RGB[2])
                put(x, ry0, S_RGB[5] if (x in (11, 20)) else T_RGB[4])
                put(x, ry0 + 1, T_RGB[2] if x < 18 else T_RGB[1])
                put(x, ry0 + 2, V_RGB[1])

    return rgba


def render_vine_piece() -> np.ndarray:
    """Render vine.png (16x64 RGBA): frosted climbing rope intertwined with snow-tipped alpine pine sprigs.

    Zones (sheerPaint.ts contract):
      - y = 0..15:  Snow-dusted mooring stake & frosted pine anchor cluster on plateau rim
      - y = 16..47: Exact 32px vertical periodic frosted climbing rope + knots + snow-dusted pine sprigs
      - y = 48..63: Tapered rope tassel & frozen icicle tip
    """
    W, H = 16, 64
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    def put(x: int, y: int, c: tuple[int, int, int]) -> None:
        if 0 <= x < W and 0 <= y < H:
            rgba[y, x, :3] = c
            rgba[y, x, 3] = 255

    # 1. Top snow-dusted cedar mooring peg & frosted pine sprig tuft (y = 5..15)
    for y in range(6, 16):
        cx = 7 + int(round(math.sin((y - 16) * 2.0 * math.pi / 16.0) * 1.2))
        if y == 6:
            put(cx, y, S_RGB[5])
            put(cx + 1, y, S_RGB[4])
        elif y <= 9:
            put(cx - 1, y, S_RGB[3] if y == 7 else T_RGB[2])
            put(cx, y, T_RGB[4] if y == 7 else T_RGB[3])
            put(cx + 1, y, T_RGB[1])
            put(cx + 2, y, V_RGB[1])
        else:
            put(cx - 1, y, V_RGB[2])
            put(cx, y, S_RGB[4] if y % 3 == 0 else T_RGB[3])
            put(cx + 1, y, T_RGB[1])
            put(cx + 2, y, V_RGB[1])

    # Snow-tipped evergreen alpine pine sprigs at cliff lip (y = 11..14)
    for dx, dy, c in (
        (-2, 11, S_RGB[5]), (-3, 12, S_RGB[4]), (-2, 12, I_RGB[1]), (-3, 13, I_RGB[0]), (-1, 13, V_RGB[2]),
        (2, 11, S_RGB[4]), (2, 12, I_RGB[1]), (3, 12, I_RGB[0]), (2, 13, V_RGB[1]),
    ):
        put(7 + dx, dy, c)

    # 2. Seamless 32px periodic frosted climbing rope & pine sprigs (y = 16..47) + tail (y = 48..61)
    for y in range(16, 62):
        phase = ((y - 16) % 32) * (2.0 * math.pi / 16.0)
        cx = 7 + int(round(math.sin(phase) * 1.4))

        if y >= 58:
            # Frosted rope tassel & tiny frozen ice tip (y = 58..61)
            if y <= 59:
                put(cx, y, T_RGB[3] if y == 58 else S_RGB[4])
                put(cx + 1, y, T_RGB[1])
                put(cx + 2, y, V_RGB[1])
            else:
                put(cx, y, I_RGB[4] if y == 60 else I_RGB[2])
                put(cx + 1, y, V_RGB[1])
            continue

        # Braided cedar-hemp climbing rope dusted with frost (`S4`/`T4`)
        frost_twist = (y % 3 == 0)
        put(cx - 1, y, V_RGB[2])
        put(cx, y, S_RGB[4] if frost_twist else T_RGB[4])
        put(cx + 1, y, T_RGB[2] if frost_twist else T_RGB[1])
        put(cx + 2, y, V_RGB[1])

        # Bulky frosted foothold knots every 8px (py32 in 4,5, 12,13, 20,21, 28,29)
        py32 = (y - 16) % 32
        if py32 in (4, 5, 12, 13, 20, 21, 28, 29) and y < 56:
            is_top_k = (py32 % 8 == 4)
            put(cx - 2, y, S_RGB[3] if is_top_k else V_RGB[2])
            put(cx - 1, y, S_RGB[5] if is_top_k else T_RGB[3])
            put(cx, y, T_RGB[4] if is_top_k else T_RGB[2])
            put(cx + 1, y, T_RGB[2] if is_top_k else T_RGB[0])
            put(cx + 2, y, T_RGB[0] if is_top_k else V_RGB[1])

        # Hardy alpine pine sprigs dusted with crisp white snow (`S5`/`S4` over `I1`/`I0`/`V2`)
        if py32 in (1, 9, 17, 25) and y < 55:
            side = -1 if (py32 in (1, 17)) else 1
            if side < 0:
                put(cx - 2, y, S_RGB[5])
                put(cx - 3, y, S_RGB[4])
                put(cx - 4, y + 1, I_RGB[1])
                put(cx - 3, y + 1, I_RGB[0])
                put(cx - 2, y + 1, V_RGB[2])
                put(cx - 3, y + 2, V_RGB[1])
            else:
                put(cx + 2, y, S_RGB[5])
                put(cx + 3, y, S_RGB[3])
                put(cx + 3, y + 1, I_RGB[1])
                put(cx + 4, y + 1, I_RGB[0])
                put(cx + 2, y + 1, V_RGB[2])
                put(cx + 3, y + 2, V_RGB[1])

    return rgba


def render_bridge_piece() -> np.ndarray:
    """Render bridge.png (80x48 RGBA): Rito cedar plank & rope suspension bridge with snow-dusted posts.

    Exact sheerPaint.ts coordinates:
      - x = 0..31:  Left snow-capped Rito cedar bollard posts (x=6..11) + left transition span
      - x = 32..47: Center 16px horizontally repeating suspension bridge span
      - x = 48..79: Right transition span + right snow-capped cedar bollard posts (x=68..73)
      - y = 18..37: Walkable Rito cedar plank deck (20px tall)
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

    # 1. Frosted back suspension handrail rope (around y=7..10) & vertical suspender cords (every 8px)
    for x in range(10, 70):
        ry = rope_catenary_y(x, 9.0)
        put(x, ry - 1, S_RGB[5] if (x % 3 == 0) else T_RGB[4])
        put(x, ry, T_RGB[2])
        put(x, ry + 1, V_RGB[2])

        if 14 <= x <= 65 and (x % 8 == 3):
            for sy in range(ry + 1, 18):
                put(x, sy, T_RGB[3] if sy % 2 == 0 else T_RGB[2])
                put(x + 1, sy, V_RGB[2])

    # 2. Walkable Rito cedar plank deck (y = 18..37, x = 8..71; 4 planks * 4px = 16px exact center repeat!)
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
            gr = hash2(plank_idx % 4, y // 3, 3709)
            is_footpath = (23 <= y <= 32)

            # Light alpine snow dusting accumulated on the unwalked north/south plank tips!
            if y == y0 and px_in_plank in (1, 2):
                col = S_RGB[5] if px_in_plank == 1 else S_RGB[4]
            elif y == y0 + 1 and px_in_plank == 1 and (plank_idx % 2 == 0):
                col = S_RGB[3]
            elif y == y1 - 1 and px_in_plank == 1 and (plank_idx % 2 == 1):
                col = S_RGB[3]
            elif y == y0:
                col = T_RGB[3]
            elif y == y1:
                col = T_RGB[0]
            elif px_in_plank == 1:
                col = T_RGB[4]
            elif px_in_plank == 2:
                if is_footpath:
                    col = T_RGB[4] if gr > 0.45 else T_RGB[3]
                else:
                    col = T_RGB[3] if gr > 0.40 else T_RGB[2]
            else:
                col = T_RGB[2] if (is_footpath and gr > 0.48) else T_RGB[1]

            put(x, y, col)

        # Crisp 2px underside cedar plank thickness & shadow (+ periodic tiny icicle every 16px at x%16==6!)
        if y1 + 1 < H:
            put(x, y1 + 1, T_RGB[0] if px_in_plank in (1, 2) else V_RGB[1])
        if y1 + 2 < H:
            put(x, y1 + 2, V_RGB[1])
        if not on_plateau and (x % 16 == 6):
            put(x, y1 + 2, I_RGB[4])
            if y1 + 3 < H:
                put(x, y1 + 3, I_RGB[2])

    # 3. Frosted foreground front suspension handrail rope & lashings (around y = 34..39)
    for x in range(10, 70):
        fy = rope_catenary_y(x, 36.0)
        put(x, fy, S_RGB[5] if (x % 3 == 0) else T_RGB[4])
        put(x, fy + 1, T_RGB[2])
        put(x, fy + 2, V_RGB[1])
        if 14 <= x <= 65 and (x % 8 == 7):
            put(x, fy - 1, S_RGB[4])
            put(x, fy + 3, V_RGB[1])

    # 4. Rito alpine cedar mooring posts with thick pillowy snow-dusted caps!
    for px0 in (6, 68):
        for py0, py1 in ((3, 20), (27, 45)):
            for y in range(py0, py1 + 1):
                for dx in range(6):
                    x = px0 + dx
                    if dx in (0, 5) and y == py0:
                        continue
                    if y == py0:
                        col = S_RGB[5] if dx <= 3 else S_RGB[4]
                    elif y == py0 + 1:
                        col = S_RGB[5] if dx <= 2 else (S_RGB[4] if dx <= 4 else S_RGB[2])
                    elif y == py0 + 2:
                        col = S_RGB[3] if dx <= 2 else (S_RGB[2] if dx <= 4 else S_RGB[0])
                    elif y == py0 + 3 and dx == 4:
                        # Tiny icicle glint dripping off the snow-capped cedar post!
                        col = I_RGB[4]
                    elif y in (py0 + 7, py0 + 8) and 1 <= dx <= 4:
                        # Frosted rope binding coiled around cedar post
                        col = S_RGB[3] if (y == py0 + 7 and dx == 1) else (T_RGB[4] if dx <= 2 else T_RGB[2])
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
    """Build a crisp 2x pixel-art contact sheet showcasing seamless 256px glacier walls + all 19 pieces."""
    CW, CH = 980, 816
    sheet = Image.new("RGBA", (CW, CH), (15, 20, 34, 255))
    draw = ImageDraw.Draw(sheet)

    def paste_2x(arr: np.ndarray, x: int, y: int, label: str | None = None, checker: bool = True) -> None:
        h, w, _ = arr.shape
        w2, h2 = w * 2, h * 2
        if checker:
            chk = np.zeros((h2, w2, 4), dtype=np.uint8)
            yy, xx = np.indices((h2, w2))
            c_mask = ((xx // 8) + (yy // 8)) % 2 == 0
            chk[c_mask] = (30, 40, 62, 255)
            chk[~c_mask] = (21, 28, 46, 255)
            bg = Image.fromarray(chk, "RGBA")
            sheet.paste(bg, (x, y))
        im2 = Image.fromarray(arr, "RGBA").resize((w2, h2), Image.Resampling.NEAREST)
        sheet.paste(im2, (x, y), im2)
        draw.rectangle([x - 1, y - 1, x + w2, y + h2], outline=(76, 95, 128, 255), width=1)
        if label:
            draw.text((x, y - 13), label, fill=(216, 231, 244, 255))

    draw.text(
        (16, 10),
        "BoTW Biome #3: HEBRA ALPINE GLACIER & SNOW CLIFFS (sheer-hebra) - 19-Piece Fable-DNA Kit (2x)",
        fill=(247, 251, 255, 255),
    )

    # Palette swatch bar
    sx = 16
    for ramp_name, ramp in [("V", FROST_INK), ("R", SLATE_ROCK), ("S", SNOW_CAP), ("I", GLACIER_ICE), ("T", CEDAR_TIMBER)]:
        draw.text((sx, 28), ramp_name, fill=(191, 212, 232, 255))
        sx += 12
        for c in ramp:
            rgb = hx(c)
            draw.rectangle([sx, 28, sx + 12, 40], fill=(*rgb, 255), outline=(17, 20, 36, 255))
            sx += 13
        sx += 10

    # Row 1: Seamless 256px Alpine Glacier Wall + individual face-96-a, b, c
    pano_96 = np.concatenate(
        [pieces["face-96-a"], pieces["face-96-b"], pieces["face-96-c"], pieces["face-96-a"]], axis=1
    )
    paste_2x(pano_96, 16, 62, "Seamless 256px Glacier Wall: [face-96-a | face-96-b | face-96-c | face-96-a]", checker=False)
    paste_2x(pieces["face-96-a"], 552, 62, "face-96-a", checker=False)
    paste_2x(pieces["face-96-b"], 692, 62, "face-96-b", checker=False)
    paste_2x(pieces["face-96-c"], 832, 62, "face-96-c", checker=False)

    # Row 2: face-48 seamless strip + drop + falls (4-frame)
    pano_48 = np.concatenate([pieces["face-48-a"], pieces["face-48-b"], pieces["face-48-a"]], axis=1)
    paste_2x(pano_48, 16, 276, "Seamless 1-Tier Snowy Bluff: [face-48-a | face-48-b | face-48-a]", checker=False)
    paste_2x(pieces["drop"], 418, 276, "drop (64x48)")
    paste_2x(pieces["falls"], 568, 276, "falls (192x64 - 4-frame glacial meltwater)")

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

    # 1. face-96-a, face-96-b, face-96-c (64x96 opaque, mutually seamless, snowdrifts + icicles + mid-wall snow shelves!)
    pieces["face-96-a"] = render_face_panel(
        64, 96, build_crags_96_a(),
        snow_shelves=[(23, 26, 15), (42, 50, 16)],
        icicles=ICICLES_96_A,
        variant=0, seed=4101,
    )
    pieces["face-96-b"] = render_face_panel(
        64, 96, build_crags_96_b(),
        snow_shelves=[(41, 27, 16), (29, 51, 15)],
        icicles=ICICLES_96_B,
        variant=1, seed=4219,
    )
    pieces["face-96-c"] = render_face_panel(
        64, 96, build_crags_96_c(),
        snow_shelves=[(21, 28, 15), (41, 53, 16)],
        icicles=ICICLES_96_C,
        variant=2, seed=4337,
    )

    # 2. face-48-a, face-48-b (64x48 opaque, mutually seamless!)
    pieces["face-48-a"] = render_face_panel(
        64, 48, build_crags_48_a(),
        snow_shelves=[(22, 26, 14)],
        icicles=ICICLES_48_A,
        variant=0, seed=4409,
    )
    pieces["face-48-b"] = render_face_panel(
        64, 48, build_crags_48_b(),
        snow_shelves=[(43, 26, 14)],
        icicles=ICICLES_48_B,
        variant=1, seed=4517,
    )

    # 3. lobe.png (64x96 RGBA) & lobe-96.png (64x128 RGBA) — transparent top snowfield cap!
    pieces["lobe"] = render_lobe_piece(H=96, rock_span=62, seed=4603)
    pieces["lobe-96"] = render_lobe_piece(H=128, rock_span=96, seed=4721)

    # 4. corner.png (64x96 RGBA), side.png (32x96 RGBA), rim.png (48x16 RGBA), drop.png (64x48 RGBA)
    pieces["corner"] = render_corner_piece(seed=4801)
    pieces["side"] = render_side_piece(pieces["face-96-a"], seed=4847)
    pieces["rim"] = render_rim_piece(seed=4879)
    pieces["drop"] = render_drop_piece(seed=4909)

    # 5. stairs-1.png (32x80 opaque) & stairs-2.png (32x160 opaque)
    pieces["stairs-1"] = render_hebra_stairs(80, pieces["face-96-a"], seed=4951)
    pieces["stairs-2"] = render_hebra_stairs(160, pieces["face-96-b"], seed=4993)

    # 6. falls.png (192x64 RGBA — 4-frame icy mountain meltwater waterfall)
    pieces["falls"] = render_falls_piece(seed=5027)

    # 7. cave-upper.png (32x32 RGBA) & cave-lower.png (32x48 RGBA)
    cave_up, cave_lo = render_cave_pieces(seed=5063)
    pieces["cave-upper"] = cave_up
    pieces["cave-lower"] = cave_lo

    # 8. ladder.png (32x64 RGBA), vine.png (16x64 RGBA), bridge.png (80x48 RGBA)
    pieces["ladder"] = render_ladder_piece()
    pieces["vine"] = render_vine_piece()
    pieces["bridge"] = render_bridge_piece()

    # Save all 19 PNGs & verify strict Fable-DNA metrics
    print(f"=== Hebra Sheer Cliff 19-Piece Kit Gate ({OUT_DIR.relative_to(ROOT)}) ===")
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

        # Verify transparent top snowfield cap on lobe / lobe-96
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

    # Save ramps.json (11-step dark-to-light alpine slate ramp V + R)
    rock_ramp = FROST_INK + SLATE_ROCK
    ramps_doc = {
        "style": "sheer-hebra",
        "rock": rock_ramp,
        "ramps": {
            "rock": rock_ramp,
            "dark": FROST_INK,
            "slate": SLATE_ROCK,
            "snow": SNOW_CAP,
            "ice": GLACIER_ICE,
            "timber": CEDAR_TIMBER,
        },
    }
    ramps_path = BIOME_DIR / "ramps.json"
    ramps_path.write_text(json.dumps(ramps_doc, indent=2) + "\n", encoding="utf-8")
    print(f"  [SAVE] {ramps_path.relative_to(ROOT)} (rock={len(rock_ramp)} steps)")

    # Save 2x contact sheet
    sheet_path = OUT_DIR / "hebra_kit_2x.png"
    build_contact_sheet_2x(pieces, sheet_path)
    print(f"  [SAVE] {sheet_path.relative_to(ROOT)}")

    if not all_ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
