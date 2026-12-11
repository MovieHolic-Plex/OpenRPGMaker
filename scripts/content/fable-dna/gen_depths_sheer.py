#!/usr/bin/env python3
"""100% Original Fable-DNA 64x96 Monumental Sheer Cliff 19-Piece Kit — TotK Biome #8:
The Depths — Abyssal Slate, Bioluminescent Spores & Gloom Fissures (`sheer-depths`).

Authors all 19 sheer terrain PNGs from scratch in `tiledata/fable-dna-depths/sheer/`,
plus `tiledata/fable-dna-depths/ramps.json` and a 2x contact sheet `depths_kit_2x.png`.

Strictly locked to the 27-color Depths Fable-DNA palette:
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
BIOME_DIR = ROOT / "tiledata" / "fable-dna-depths"
OUT_DIR = BIOME_DIR / "sheer"

# ---------------------------------------------------------------------------
# STRICT LOCKED DEPTHS FABLE-DNA PALETTE (27 colors, #000000 forbidden)
# All colors have B >= G (cool twilight-indigo / teal / aqua / plum harmony)
# so sheerPaint.ts lobeEdge() never confuses fungal caps with green grass.
# ---------------------------------------------------------------------------
ABYSS_VOID = [
    "#0c0a16",  # V0 deepest abyssal-violet chasm void (luma ~12.0)
    "#161326",  # V1 deep subterranean crevice & overhang cast shadow (luma ~22.1)
    "#221d38",  # V2 core plum-indigo fissure shadow (luma ~33.6)
    "#322b4d",  # V3 dark abyssal-violet penumbra (luma ~49.0)
]
SLATE_ROCK = [
    "#383654",  # R0 dark undercut plum-indigo slate (luma ~58.0)
    "#444b66",  # R1 shaded cool twilight slate-indigo (luma ~76.0)
    "#535d7a",  # R2 subterranean indigo-slate body (luma ~93.3)
    "#64708e",  # R3 mid cool blue-grey mineral column facet (luma ~111.8)
    "#7784a2",  # R4 lit twilight slate-indigo rock plane (luma ~131.5)
    "#8c96b2",  # R5 upper pale twilight-slate terrace bevel (luma ~150.2)
    "#a6b0ca",  # R6 crisp subterranean mineral crown arris (luma ~176.0)
]
FUNGAL_CAP = [
    "#1c333f",  # S0 shaded nocturnal twilight-teal fungal crust underside (luma ~45.5)
    "#294957",  # S1 deep mossy spore-cap crust bevel (luma ~65.0)
    "#3b6574",  # S2 mid nocturnal teal-indigo fungal plateau rim (luma ~90.2)
    "#548592",  # S3 lit soft mossy spore-cap brow (luma ~119.8)
    "#78adb6",  # S4 misty bioluminescent teal-moss lip highlight (luma ~158.2)
]
SPORE_GLOW = [
    "#226b78",  # A0 deep bioluminescent teal spore shadow / cascade trough (luma ~86.7)
    "#359ea8",  # A1 shaded brightbloom cyan-teal / mineral cascade body (luma ~127.7)
    "#5fd0d6",  # A2 glowing brightbloom cyan-teal / poe spore core (luma ~174.9)
    "#a0e4ea",  # A3 radiant pale cyan-aqua spore bloom & bright cascade ribbon (luma ~208.4)
    "#dce6f8",  # A4 eerie pale lavender-aqua luminous mist & cascade crest (luma ~229.1)
]
GLOOM = [
    "#4a1830",  # G0 deep abyssal-crimson gloom fissure lip (luma ~41.7)
    "#7a2548",  # G1 dark crimson-magenta gloom vein body (luma ~66.4)
    "#b53d64",  # G2 muted smoldering crimson-magenta gloom core (luma ~101.3)
]
ROOT_BARK = [
    "#4d3b46",  # T0 dark gnarled subterranean root-bark shadow (luma ~65.6)
    "#705c64",  # T1 weathered dusty-plum subterranean root body (luma ~98.9)
    "#9e8c8c",  # T2 pale ghostly subterranean root highlight (luma ~145.4)
]

ALL_HEX = ABYSS_VOID + SLATE_ROCK + FUNGAL_CAP + SPORE_GLOW + GLOOM + ROOT_BARK
assert len(ALL_HEX) == 27 and len(set(ALL_HEX)) == 27


def hx(c: str) -> tuple[int, int, int]:
    c = c.lstrip("#")
    return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16))


V_RGB = [hx(c) for c in ABYSS_VOID]
R_RGB = [hx(c) for c in SLATE_ROCK]
S_RGB = [hx(c) for c in FUNGAL_CAP]
A_RGB = [hx(c) for c in SPORE_GLOW]
G_RGB = [hx(c) for c in GLOOM]
T_RGB = [hx(c) for c in ROOT_BARK]
ROCK11_RGB = V_RGB + R_RGB  # 11-step dark-to-light abyssal slate ramp
PALETTE_SET = {hx(c) for c in ALL_HEX}


# ---------------------------------------------------------------------------
# DETERMINISTIC NOISE & TWISTED SUBTERRANEAN GEOMETRY PRIMITIVES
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


def ridge_fold(v: float) -> float:
    return abs(v - 0.5) * 2.0 - 0.5


def wrap_dx(x: float, cx: float, w: int = 64) -> float:
    d = (x - cx) % w
    if d > w * 0.5:
        d -= w
    return d


# ---------------------------------------------------------------------------
# MONUMENTAL TWISTED SUBTERRANEAN INDIGO-SLATE COLUMN & BOULDER MODEL
# ---------------------------------------------------------------------------
@dataclass
class DepthsColumn:
    cx: float                 # center x in [0, 64)
    cy: float                 # center y
    rx: float                 # half-width (massive knotted slate monoliths 20..30px wide)
    ry: float                 # half-height (tall twisted vertical-leaning mineral pillars 16..34px)
    z: float                  # protrusion / overhang priority
    twist: float              # sinuous subterranean column twist (-0.30..0.30)
    tilt: float               # bedding shelf cant (-0.24..0.24)
    ridge_x: float            # primary fluted vertical mineral crest (-0.24..0.24)
    ledge_y: float            # upper overhanging shelf shoulder (-0.50..-0.26)
    tone_bias: float = 0.0    # exposure shift
    cavity: float = 0.0       # >0 recessed subterranean mineral pocket
    seam_shared: bool = False


def depths_slate_field(
    x: int,
    y: int,
    columns: list[DepthsColumn],
    seed: int,
    period_x: int = 64,
    periodic: bool = True,
) -> tuple[int, float, float, float, int, float, float]:
    """Evaluate interlocking twisted subterranean slate-indigo columns & knotted rock shoulders."""
    if periodic:
        d_seam = min(x, period_x - x)
        var_mix = smoothstep(2.5, 9.5, float(d_seam))

        # Sinuous subterranean mineral distortion: organic twisted curves + crisp fractured slate kinks
        swx = (
            (value_noise_periodic_x(x, y, period_x, 10.5, 9.0, 8101) - 0.5) * 3.4
            + ridge_fold(value_noise_periodic_x(x + y * 0.18, y, period_x, 6.8, 6.2, 8111)) * 1.45
        )
        swy = (
            (value_noise_periodic_x(x, y, period_x, 11.5, 8.0, 8123) - 0.5) * 2.8
            + ridge_fold(value_noise_periodic_x(x - y * 0.16, y, period_x, 6.8, 5.4, 8147)) * 1.25
        )

        vwx = (
            (value_noise_periodic_x(x, y, period_x, 10.5, 9.0, seed + 19) - 0.5) * 3.6
            + ridge_fold(value_noise_periodic_x(x + y * 0.18, y, period_x, 6.8, 6.2, seed + 43)) * 1.55
        )
        vwy = (
            (value_noise_periodic_x(x, y, period_x, 11.5, 8.0, seed + 31) - 0.5) * 3.0
            + ridge_fold(value_noise_periodic_x(x - y * 0.16, y, period_x, 6.8, 5.4, seed + 61)) * 1.30
        )

        wx = (1.0 - var_mix) * swx + var_mix * vwx
        wy = (1.0 - var_mix) * swy + var_mix * vwy
    else:
        d_seam = 999
        var_mix = 1.0
        wx = (
            (value_noise_2d(x, y, 10.2, 8.8, seed + 19) - 0.5) * 3.4
            + ridge_fold(value_noise_2d(x + y * 0.18, y, 6.6, 6.0, seed + 43)) * 1.45
        )
        wy = (
            (value_noise_2d(x, y, 11.2, 7.8, seed + 31) - 0.5) * 2.8
            + ridge_fold(value_noise_2d(x - y * 0.16, y, 6.6, 5.2, seed + 61)) * 1.25
        )

    best_i = 0
    best_s = -1e9
    sec_s = -1e9
    sec_i = 0

    for i, c in enumerate(columns):
        dx = wrap_dx(x + wx, c.cx, period_x) if periodic else ((x + wx) - c.cx)
        dy = (y + wy) - c.cy

        # Twisted subterranean mineral column transform: subtle S-curve column sway + bulbous crown flare
        ny_raw = dy / max(6.0, c.ry)
        s_twist = math.sin(max(-1.4, min(1.4, ny_raw)) * 1.85) * c.twist * c.rx * 0.65
        flare = 1.0 + max(-0.20, min(0.24, -ny_raw * 0.15))
        tx = (dx + s_twist + dy * c.twist * 0.35) / flare
        ty = dy + dx * (c.tilt * 0.44)
        nx = tx / c.rx
        ny = ty / (c.ry * (0.90 if ty < 0 else 1.06))

        # Sculpted hexagonal-pillowed slate column norm (blends chiseled vertical ribs & organic bulbous shelves)
        p_top = -ny * 1.08 + abs(nx + 0.06) * 0.18
        p_bot = ny * 1.04 + abs(nx - 0.08) * 0.26
        p_west = -nx * 0.98 + max(0.0, ny) * 0.15
        p_east = nx * 0.98 + max(0.0, -ny) * 0.14
        p_diag1 = abs(nx * 0.72 + ny * 0.71) * 1.01
        p_diag2 = abs(nx * 0.68 - ny * 0.74) * 1.00
        poly_d = max(p_top, p_bot, p_west, p_east, p_diag1, p_diag2)
        l2_d = math.sqrt(nx * nx + ny * ny)
        dist = 0.74 * poly_d + 0.26 * l2_d

        score = (1.0 - dist) * 14.5 + c.z * 1.62
        if periodic and not c.seam_shared and d_seam < 7:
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

    # Broad painterly slate mineral brushwork (4-9px vertical-swept strokes, zero 1px static!)
    if periodic:
        s_gr1 = value_noise_periodic_x(x + y * 0.14, y * 0.85, period_x, 5.2, 4.4, 8161)
        s_gr2 = value_noise_periodic_x(x - y * 0.20, y * 1.05, period_x, 9.0, 5.8, 8179)
        s_pit = value_noise_periodic_x(x, y, period_x, 3.4, 3.0, 8191)

        v_gr1 = value_noise_periodic_x(x + y * 0.14, y * 0.85, period_x, 5.2, 4.4, seed + 109)
        v_gr2 = value_noise_periodic_x(x - y * 0.20, y * 1.05, period_x, 9.0, 5.8, seed + 137)
        v_pit = value_noise_periodic_x(x, y, period_x, 3.4, 3.0, seed + 167)

        gr1 = (1.0 - var_mix) * s_gr1 + var_mix * v_gr1
        gr2 = (1.0 - var_mix) * s_gr2 + var_mix * v_gr2
        pit = (1.0 - var_mix) * s_pit + var_mix * v_pit
    else:
        gr1 = value_noise_2d(x + y * 0.14, y * 0.85, 5.2, 4.4, seed + 109)
        gr2 = value_noise_2d(x - y * 0.20, y * 1.05, 9.0, 5.8, seed + 137)
        pit = value_noise_2d(x, y, 3.4, 3.0, seed + 167)

    grain = (gr1 - 0.5) * 1.04 + (gr2 - 0.5) * 0.82
    micro = (pit - 0.5) * 0.50
    return best_i, best_s, sec_s, margin, sec_i, grain, micro


def build_shared_seam_columns_96() -> list[DepthsColumn]:
    """4 monumental seam-straddling twisted Depths indigo-slate columns shared across face-96-a/b/c."""
    return [
        DepthsColumn(cx=1.0,  cy=19.0, rx=12.4, ry=9.6,  z=1.26, twist=-0.16, tilt=0.12,  ridge_x=-0.10, ledge_y=-0.42, seam_shared=True),
        DepthsColumn(cx=62.5, cy=39.0, rx=12.6, ry=12.2, z=1.40, twist=0.20,  tilt=-0.14, ridge_x=-0.14, ledge_y=-0.44, seam_shared=True),
        DepthsColumn(cx=1.5,  cy=60.5, rx=12.8, ry=11.0, z=1.30, twist=-0.18, tilt=0.10,  ridge_x=-0.09, ledge_y=-0.43, seam_shared=True),
        DepthsColumn(cx=62.0, cy=82.0, rx=12.4, ry=14.8, z=1.16, twist=0.14,  tilt=-0.10, ridge_x=-0.12, ledge_y=-0.44, seam_shared=True),
    ]


def build_columns_96_a() -> list[DepthsColumn]:
    """face-96-a: Towering twisted left-center slate pillar + recessed mid-right gloom cleft & spore shelf."""
    return build_shared_seam_columns_96() + [
        DepthsColumn(cx=23.0, cy=18.0, rx=13.4, ry=9.2,  z=1.34, twist=0.16,  tilt=-0.10, ridge_x=-0.12, ledge_y=-0.44, tone_bias=0.18),
        DepthsColumn(cx=46.5, cy=19.5, rx=12.0, ry=9.8,  z=1.14, twist=-0.18, tilt=0.16,  ridge_x=-0.08, ledge_y=-0.38),
        # Tall twisted subterranean mineral pillar (cx=23.0, cy=42.0, ry=16.5!)
        DepthsColumn(cx=23.0, cy=42.0, rx=13.8, ry=16.5, z=1.56, twist=0.24,  tilt=-0.14, ridge_x=-0.08, ledge_y=-0.46, tone_bias=0.22),
        # Recessed abyssal pocket on mid-right (hosts subtle gloom fissure!)
        DepthsColumn(cx=46.0, cy=38.5, rx=11.6, ry=11.2, z=0.98, twist=-0.22, tilt=0.16,  ridge_x=-0.14, ledge_y=-0.36, cavity=0.46),
        # Broad lower-right slate shelf (hosts bioluminescent brightbloom cluster!) + left buttress
        DepthsColumn(cx=42.0, cy=61.0, rx=14.4, ry=11.4, z=1.46, twist=-0.16, tilt=0.08,  ridge_x=-0.12, ledge_y=-0.45, tone_bias=0.16),
        DepthsColumn(cx=19.0, cy=64.5, rx=11.4, ry=10.4, z=1.18, twist=0.18,  tilt=-0.12, ridge_x=-0.10, ledge_y=-0.42),
        # Abyssal base slate roots
        DepthsColumn(cx=21.0, cy=81.5, rx=13.0, ry=14.6, z=1.22, twist=0.14,  tilt=0.09,  ridge_x=-0.12, ledge_y=-0.44),
        DepthsColumn(cx=43.5, cy=81.0, rx=13.4, ry=15.0, z=1.30, twist=-0.16, tilt=-0.09, ridge_x=-0.14, ledge_y=-0.45),
    ]


def build_columns_96_b() -> list[DepthsColumn]:
    """face-96-b: Sweeping upper-right overhanging slate boss + wide lower-center spore ledge."""
    return build_shared_seam_columns_96() + [
        DepthsColumn(cx=18.5, cy=18.5, rx=11.2, ry=9.0,  z=1.10, twist=-0.18, tilt=0.14,  ridge_x=-0.10, ledge_y=-0.38),
        DepthsColumn(cx=41.0, cy=23.5, rx=14.8, ry=13.4, z=1.54, twist=0.22,  tilt=0.10,  ridge_x=-0.10, ledge_y=-0.46, tone_bias=0.24),
        DepthsColumn(cx=21.5, cy=41.5, rx=13.6, ry=13.0, z=1.44, twist=-0.22, tilt=-0.14, ridge_x=-0.08, ledge_y=-0.45, tone_bias=0.18),
        DepthsColumn(cx=45.5, cy=45.5, rx=11.8, ry=10.6, z=1.02, twist=0.20,  tilt=-0.12, ridge_x=-0.12, ledge_y=-0.38, cavity=0.48),
        # Broad 30px-wide subterranean mineral shelf across lower-center
        DepthsColumn(cx=31.5, cy=63.0, rx=15.4, ry=11.4, z=1.48, twist=0.14,  tilt=-0.06, ridge_x=-0.12, ledge_y=-0.46, tone_bias=0.18),
        DepthsColumn(cx=23.5, cy=82.0, rx=13.6, ry=14.4, z=1.24, twist=0.16,  tilt=-0.10, ridge_x=-0.14, ledge_y=-0.45),
        DepthsColumn(cx=46.5, cy=81.0, rx=11.8, ry=15.0, z=1.14, twist=-0.15, tilt=0.11,  ridge_x=-0.10, ledge_y=-0.43),
    ]


def build_columns_96_c() -> list[DepthsColumn]:
    """face-96-c: Bold upper-left knotted slate terrace + towering right-center twisted monolith."""
    return build_shared_seam_columns_96() + [
        DepthsColumn(cx=24.0, cy=21.0, rx=14.4, ry=11.8, z=1.50, twist=-0.20, tilt=-0.12, ridge_x=-0.10, ledge_y=-0.46, tone_bias=0.24),
        DepthsColumn(cx=47.5, cy=18.5, rx=11.4, ry=9.2,  z=1.12, twist=0.18,  tilt=0.14,  ridge_x=-0.12, ledge_y=-0.40),
        DepthsColumn(cx=19.5, cy=43.5, rx=11.8, ry=10.8, z=1.00, twist=0.22,  tilt=0.16,  ridge_x=-0.08, ledge_y=-0.36, cavity=0.50),
        # Towering twisted right-center indigo-slate monolith (spans y=29..61!)
        DepthsColumn(cx=42.5, cy=45.0, rx=14.2, ry=16.0, z=1.54, twist=-0.24, tilt=0.12,  ridge_x=-0.10, ledge_y=-0.47, tone_bias=0.20),
        DepthsColumn(cx=23.5, cy=63.5, rx=13.6, ry=11.0, z=1.42, twist=0.16,  tilt=-0.10, ridge_x=-0.12, ledge_y=-0.45, tone_bias=0.16),
        DepthsColumn(cx=48.0, cy=65.5, rx=10.8, ry=10.2, z=1.16, twist=-0.16, tilt=0.12,  ridge_x=-0.10, ledge_y=-0.42),
        DepthsColumn(cx=19.5, cy=82.0, rx=12.6, ry=14.2, z=1.20, twist=-0.14, tilt=0.08,  ridge_x=-0.12, ledge_y=-0.44),
        DepthsColumn(cx=42.5, cy=81.5, rx=13.6, ry=14.8, z=1.28, twist=0.16,  tilt=-0.08, ridge_x=-0.14, ledge_y=-0.45),
    ]


def build_shared_seam_columns_48() -> list[DepthsColumn]:
    """Seam-straddling slate columns for 1-tier 64x48 Depths ledges (face-48-a/b)."""
    return [
        DepthsColumn(cx=1.0,  cy=17.5, rx=12.4, ry=9.0,  z=1.28, twist=-0.16, tilt=0.10,  ridge_x=-0.10, ledge_y=-0.43, seam_shared=True),
        DepthsColumn(cx=62.5, cy=36.0, rx=12.6, ry=12.8, z=1.18, twist=0.16,  tilt=-0.10, ridge_x=-0.14, ledge_y=-0.44, seam_shared=True),
    ]


def build_columns_48_a() -> list[DepthsColumn]:
    return build_shared_seam_columns_48() + [
        DepthsColumn(cx=23.5, cy=19.0, rx=14.2, ry=9.8,  z=1.44, twist=0.18,  tilt=-0.10, ridge_x=-0.12, ledge_y=-0.46, tone_bias=0.20),
        DepthsColumn(cx=47.0, cy=18.0, rx=11.6, ry=9.0,  z=1.12, twist=-0.18, tilt=0.14,  ridge_x=-0.10, ledge_y=-0.40),
        DepthsColumn(cx=19.0, cy=36.5, rx=12.2, ry=12.4, z=1.20, twist=-0.14, tilt=0.10,  ridge_x=-0.12, ledge_y=-0.44),
        DepthsColumn(cx=41.0, cy=35.5, rx=14.0, ry=13.2, z=1.36, twist=0.16,  tilt=-0.09, ridge_x=-0.14, ledge_y=-0.45, tone_bias=0.14),
    ]


def build_columns_48_b() -> list[DepthsColumn]:
    return build_shared_seam_columns_48() + [
        DepthsColumn(cx=19.5, cy=18.0, rx=11.8, ry=9.0,  z=1.08, twist=-0.18, tilt=0.14,  ridge_x=-0.10, ledge_y=-0.38, cavity=0.38),
        DepthsColumn(cx=42.5, cy=19.5, rx=14.6, ry=10.2, z=1.48, twist=0.18,  tilt=0.09,  ridge_x=-0.12, ledge_y=-0.46, tone_bias=0.22),
        DepthsColumn(cx=26.5, cy=36.0, rx=14.4, ry=12.8, z=1.38, twist=-0.16, tilt=-0.10, ridge_x=-0.14, ledge_y=-0.45, tone_bias=0.14),
        DepthsColumn(cx=48.5, cy=37.0, rx=10.6, ry=12.2, z=1.10, twist=0.14,  tilt=0.10,  ridge_x=-0.10, ledge_y=-0.42),
    ]


# ---------------------------------------------------------------------------
# NOCTURNAL TWILIGHT-TEAL FUNGAL CRUST & MOSSY SPORE-CAP LIP (y=0..11)
# ---------------------------------------------------------------------------
# Broad 15-24px organic rounded fungal shelf cushions (seam-identical at x=0/64!)
CAP_SHELVES_A = [
    (-8, 11, 8.5, 1, False),  # seam-spanning fungal shelf (matches 56..75 mod 64)
    (8,  27, 7.6, 0, True),   # mossy spore-cap cushion with subtle brightbloom flecks
    (24, 43, 9.1, 2, False),  # plump overhanging twilight-teal fungal crust lobe
    (40, 59, 7.5, 0, True),   # tucked mossy spore rim
    (56, 75, 8.5, 1, False),  # seam partner
]

CAP_SHELVES_B = [
    (-8, 11, 8.5, 1, False),  # identical seam!
    (8,  25, 8.9, 2, False),  # jutting left-center fungal cap overhang
    (22, 41, 7.3, 0, True),   # soft mossy spore-cap pocket
    (38, 59, 8.6, 1, False),  # broad right fungal crust rim
    (56, 75, 8.5, 1, False),  # identical seam!
]

CAP_SHELVES_C = [
    (-8, 11, 8.5, 1, False),  # identical seam!
    (8,  28, 7.6, 0, True),   # soft nocturnal moss-spore cushion
    (25, 46, 9.0, 2, False),  # wide overhanging fungal cap cornice
    (43, 59, 7.4, 0, False),  # tucked right crust shelf
    (56, 75, 8.5, 1, False),  # identical seam!
]


def eval_fungal_cap_lip(
    x: int, variant: int, seed: int, max_lip: float = 9.1
) -> tuple[int, float, int, bool]:
    """Evaluate organic rounded nocturnal fungal crust & mossy spore-cap lip along x."""
    shelves = CAP_SHELVES_A if variant == 0 else (CAP_SHELVES_B if variant == 1 else CAP_SHELVES_C)
    xm = x % 64
    best_d = -1e9
    best_u = 0.5
    best_idx = 0
    best_spore = False

    for idx, (x0, x1, depth, prio, has_spore) in enumerate(shelves):
        d_scaled = min(max_lip, depth)
        for xt in (xm, xm + 64, xm - 64):
            if x0 <= xt <= x1:
                u = (xt - x0) / max(1.0, float(x1 - x0))
                # Soft bulbous mushroom-shelf overhang profile (rounded arch, zero spiky teeth!)
                arch = math.sin(max(0.0, min(1.0, u)) * math.pi) ** 0.52
                d = 5.4 + (d_scaled - 5.4) * arch + prio * 0.08
                if d > best_d:
                    best_d = d
                    best_u = u
                    best_idx = idx
                    best_spore = has_spore

    lip_y = int(round(max(5.0, min(max_lip, best_d))))
    return lip_y, best_u, best_idx, best_spore


def paint_fungal_cap_lip(
    img: np.ndarray, variant: int, seed: int, max_lip: float = 9.1
) -> None:
    """Paint dark nocturnal twilight-teal/indigo fungal crust & soft mossy spore-cap overhanging lip,
    plus deep 2-3px abyssal-violet cast shadow beneath."""
    H, W, _ = img.shape
    lips = [eval_fungal_cap_lip(x, variant=variant, seed=seed, max_lip=max_lip) for x in range(W)]

    for x in range(W):
        lip_y, u, c_idx, has_spore = lips[x]
        lip_rt = lips[(x + 1) % W][0]
        idx_rt = lips[(x + 1) % W][2]
        idx_lt = lips[(x - 1) % W][2]

        d_seam = min(x, 64 - x)
        w_seed = 8311 if d_seam < 10 else (seed + 313)
        moss_drift = value_noise_periodic_x(x, 1.4, 64, 11.5, 4.0, w_seed)
        crust_grain = value_noise_periodic_x(x, 4.0, 64, 5.2, 2.8, w_seed + 31)

        for y in range(0, lip_y + 1):
            cl_n = hash2((x // 2) % 32, y, w_seed + 53)

            # Soft organic bioluminescent spore-cap moss patch nestled gently on select lip pockets
            sp_span = abs(u - 0.48) / 0.25
            sp_dome = max(0.0, 1.0 - sp_span * sp_span)
            sp_bot = int(round(1.6 + 2.1 * sp_dome + (moss_drift - 0.5) * 0.7))
            in_spore_moss = has_spore and (sp_span < 1.0) and (1 <= y <= min(sp_bot, lip_y - 2))
            if in_spore_moss:
                if y == 1 and sp_dome > 0.68 and u < 0.54:
                    # Tiny calm bioluminescent cyan-teal brightbloom spore bud on mossy crust
                    col = A_RGB[2] if cl_n > 0.48 else S_RGB[4]
                elif y == 1:
                    col = S_RGB[4] if sp_dome > 0.35 else S_RGB[3]
                elif y < sp_bot:
                    col = A_RGB[1] if (sp_dome > 0.55 and cl_n > 0.58) else S_RGB[3]
                else:
                    col = S_RGB[1] if u < 0.65 else S_RGB[0]
                img[y, x] = col
                continue

            if y <= 2:
                # Nocturnal twilight-teal/indigo fungal crust top plateau edge (S2..S4)
                lit = moss_drift * 0.60 + (1.0 - abs(u - 0.35)) * 0.32 + (cl_n - 0.5) * 0.20
                if y == 0:
                    col = S_RGB[4] if lit > 0.62 else (S_RGB[3] if lit > 0.30 else S_RGB[2])
                elif y == 1:
                    col = S_RGB[4] if (lit > 0.52 and u < 0.64) else (S_RGB[3] if lit > 0.26 else S_RGB[2])
                else:
                    # Soft misty-lit fungal brow rolling over the cliff edge
                    col = S_RGB[4] if (u < 0.54 and lit > 0.36) else (S_RGB[3] if u < 0.78 else S_RGB[2])
            elif y == lip_y:
                # Rounded mossy underside of overhanging fungal crust lip
                if u > 0.74 or lip_rt < lip_y:
                    col = V_RGB[3] if cl_n < 0.45 else S_RGB[0]
                else:
                    col = S_RGB[0] if cl_n > 0.30 else V_RGB[3]
            elif y == lip_y - 1:
                if (idx_rt != c_idx and u > 0.78) or u > 0.84:
                    col = S_RGB[0]
                elif u < 0.54 and crust_grain > 0.42:
                    col = S_RGB[2] if cl_n > 0.40 else S_RGB[1]
                else:
                    col = S_RGB[1] if cl_n > 0.36 else S_RGB[0]
            else:
                # Plump rounded fungal crust front overhang (y = 3 .. lip_y-2)
                joint_cleft = (idx_rt != c_idx and u > 0.80) or (idx_lt != c_idx and u < 0.07 and y >= 4)
                if joint_cleft:
                    col = S_RGB[0] if y <= 4 else V_RGB[3]
                elif y == 3 and u < 0.62:
                    col = S_RGB[4] if crust_grain > 0.54 else S_RGB[3]
                elif u < 0.54:
                    col = S_RGB[3] if (crust_grain > 0.46 and y <= 5) else S_RGB[2]
                elif u < 0.80:
                    col = S_RGB[2] if crust_grain > 0.48 else S_RGB[1]
                else:
                    col = S_RGB[1] if y <= 4 else S_RGB[0]

            img[y, x] = col

        # Deep 2-3px abyssal-violet (#0c0a16 / #161326 / #221d38) cast shadow beneath fungal overhang!
        if lip_y + 1 < H:
            img[lip_y + 1, x] = V_RGB[0] if (u > 0.32 or lip_y >= 8) else V_RGB[1]
        if lip_y + 2 < H:
            img[lip_y + 2, x] = V_RGB[1] if u > 0.28 else V_RGB[2]
        if lip_y + 3 < H and (lip_y >= 8 or u > 0.46):
            img[lip_y + 3, x] = V_RGB[2] if u > 0.56 else V_RGB[3]


# ---------------------------------------------------------------------------
# RESTRAINED BIOLUMINESCENT BRIGHTBLOOM SPORE CLUSTERS & GLOOM FISSURE POCKETS
# ---------------------------------------------------------------------------
def paint_spore_cluster(
    img: np.ndarray, b_idx: np.ndarray, cx: int, target_y: int, width: int, seed: int
) -> None:
    """Nestle a calm, tasteful bioluminescent cyan-teal brightbloom/poe spore cluster on a rock shelf."""
    H, W, _ = img.shape
    half = width // 2

    raw_ys: list[int] = []
    for dx in range(-half, width - half):
        px = (cx + dx) % W
        found_y = target_y
        for py in range(max(13, target_y - 4), min(H - 12, target_y + 5)):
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

        # Organic fungal mossy cushion base (2px tall) + 1-2 delicate glowing brightbloom spore caps
        dome = math.sin(u * math.pi)
        cap_h = 3 if (0.28 <= u <= 0.68 and width >= 6) else (2 if dome > 0.38 else 1)

        for dy in range(-cap_h, 1):
            py = sy + dy
            if not (13 <= py < H - 11):
                continue
            if dy == -cap_h:
                # Soft luminous cyan-teal brightbloom spore crown (restrained, calm glow!)
                if 0.34 <= u <= 0.56 and cap_h == 3:
                    col = A_RGB[3] if hash2(px, py, seed) > 0.45 else A_RGB[2]
                elif dome > 0.52:
                    col = A_RGB[2] if u < 0.60 else A_RGB[1]
                else:
                    col = S_RGB[3] if u < 0.55 else S_RGB[2]
            elif dy == -cap_h + 1 and cap_h >= 2:
                if 0.30 <= u <= 0.64:
                    col = A_RGB[1] if u < 0.52 else A_RGB[0]
                else:
                    col = S_RGB[2] if u < 0.55 else S_RGB[1]
            else:
                # Dark nocturnal teal-moss anchor root sitting cleanly on rock shelf
                col = S_RGB[1] if u < 0.45 else S_RGB[0]
            img[py, px] = col

        # Grounded abyssal cast shadow right under the fungal cluster
        if 14 <= sy + 1 < H - 10:
            img[sy + 1, px] = V_RGB[0] if 0.22 <= u <= 0.78 else V_RGB[1]


def paint_gloom_fissure(
    img: np.ndarray,
    b_idx: np.ndarray,
    b_margin: np.ndarray,
    cx: int,
    cy: int,
    span_x: int,
    intensity: int,
    seed: int,
) -> None:
    """Tuck a subtle dark-crimson-magenta gloom vein pocket deep inside an existing rock crevice.

    Strictly restricted to genuine dark rock-column crevices so it reads as eerie subterranean
    gloom seeping from deep fissures — never garish neon clutter.
    """
    H, W, _ = img.shape
    half = span_x // 2
    dark_crevice_set = {V_RGB[0], V_RGB[1], V_RGB[2], V_RGB[3], R_RGB[0]}

    path: list[tuple[int, int]] = []
    cur_y = cy
    for i, dx in enumerate(range(-half, span_x - half)):
        px = (cx + dx) % W
        best_y = cur_y
        best_m = 999.0
        y_lo = max(14, cur_y - 3 if i > 0 else cy - 6)
        y_hi = min(H - 13, cur_y + 4 if i > 0 else cy + 7)
        for py in range(y_lo, y_hi):
            m = float(b_margin[py, px])
            boundary_bonus = (
                -0.65
                if (b_idx[py, px] != b_idx[py - 1, px] or b_idx[py, px] != b_idx[py, (px + 1) % W])
                else 0.0
            )
            if m + boundary_bonus < best_m:
                best_m = m + boundary_bonus
                best_y = py
        if best_m < 1.35:
            path.append((px, best_y))
            cur_y = best_y

    if len(path) < 4:
        return

    n_pts = len(path)
    for idx, (px, py) in enumerate(path):
        u = (idx + 0.5) / float(n_pts)
        pulse = math.sin(u * math.pi)
        flicker = (hash2(px, py, seed) - 0.5) * 0.14
        g_val = pulse * (0.76 if intensity == 0 else 0.96) + flicker

        if g_val < 0.42:
            core_col = G_RGB[0]
        elif g_val < 0.78 or intensity == 0:
            core_col = G_RGB[1]
        else:
            core_col = G_RGB[2]  # restrained dark-magenta core only at deepest center

        img[py, px] = core_col

        # Dark-plum gloom stain (G0) ONLY on adjacent dark crevice shadow pixels
        for ny_off in (-1, 1):
            ny = py + ny_off
            if 13 <= ny < H - 11:
                cur_c = tuple(int(v) for v in img[ny, px])
                if cur_c in dark_crevice_set and pulse > 0.45:
                    img[ny, px] = G_RGB[0]


# ---------------------------------------------------------------------------
# CORE ABYSSAL SLATE-INDIGO & TWILIGHT MINERAL SHADING ENGINE
# ---------------------------------------------------------------------------
def shade_depths_slate_pixel(
    x: int,
    y: int,
    W: int,
    H: int,
    columns: list[DepthsColumn],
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
    """Compute locked 11-step (V0..V3 + R0..R6) Depths indigo-slate color at (x, y).

    Midtones & highlights stay readable in cool twilight slate-indigo (#444b66..#8c96b2),
    reserving luma < 40 (V0..V2) for deep crevices, overhangs, and abyssal foot shadows.
    """
    bi = int(b_idx[y, x])
    c = columns[bi]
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

    dx = (wrap_dx(x, c.cx, W) if periodic else (x - c.cx)) / c.rx
    dy = (y - c.cy) / c.ry

    if periodic:
        d_seam = min(x, W - x)
        var_mix = smoothstep(2.5, 9.5, float(d_seam))
        toe_s = foot_start + 1.5 * math.sin(2.0 * math.pi * x / W * 2.0 + 0.5)
        toe_v = foot_start - 0.3 + 1.8 * math.cos(2.0 * math.pi * x / W * 3.0 + seed * 0.1)
        toe_y = (1.0 - var_mix) * toe_s + var_mix * toe_v
    else:
        toe_y = foot_start + 1.4 * math.sin(x * 0.22 + seed * 0.1)
    base_depth = max(0.0, (y - toe_y) / max(1.0, foot_span))

    # Bold 2-3px deep abyssal-violet subterranean crevices & gnarled column undercuts
    fissure_thresh = 1.02
    if dy > 0.24:
        fissure_thresh = 1.44
    elif dx > 0.36:
        fissure_thresh = 1.24

    if margin < fissure_thresh:
        if margin < 0.48 or base_depth > 0.50:
            return V_RGB[0] if (margin < 0.24 or base_depth > 0.72) else V_RGB[1]
        elif margin < 0.84:
            return V_RGB[1] if (dy > -0.06 or base_depth > 0.24) else V_RGB[2]
        else:
            return V_RGB[2] if (dy > 0.12 or dx > 0.22 or base_depth > 0.15) else V_RGB[3]

    # Overhang cast shadow from upper slate column onto lower block
    overhang_shadow = 0
    if bi_up1 != bi and columns[bi_up1].z >= c.z - 0.04:
        overhang_shadow = 3
    elif bi_up2 != bi and columns[bi_up2].z > c.z + 0.02:
        overhang_shadow = 2
    elif bi_up3 != bi and columns[bi_up3].z > c.z + 0.14:
        overhang_shadow = 1

    protruding_ledge = (
        (bi_up1 != bi or bi_up2 != bi)
        and c.z > columns[bi_up2].z + 0.04
        and overhang_shadow == 0
    )

    if overhang_shadow == 3:
        return V_RGB[0] if base_depth > 0.38 else V_RGB[1]
    if overhang_shadow == 2:
        return V_RGB[1] if (dx > 0.18 or base_depth > 0.28) else V_RGB[2]
    if overhang_shadow == 1 and base_depth < 0.45:
        return V_RGB[2] if dx > 0.32 else (V_RGB[3] if dx > 0.06 else R_RGB[0])

    # Twisted subterranean mineral fluting & curved slate column ribs
    twist_curve = math.sin(dy * 2.1 + c.cx * 0.14) * c.twist * 0.75
    ridge_line = c.ridge_x + twist_curve - dy * c.twist * 0.30
    east_cleave = ridge_line + 0.44 - max(0.0, dy) * 0.10
    ledge_line = c.ledge_y - dx * c.tilt * 0.45 + 0.09 * (dx * dx)

    # Subtle vertical-twisted mineral rib fluting across tall columns
    flute_phase = (dx - twist_curve) * 6.2 + dy * 1.1 + c.cy * 0.12
    flute = math.sin(flute_phase) * 0.44 if c.ry >= 10.0 else math.sin(flute_phase * 0.7) * 0.26

    # Diagonal subterranean bedding cleavage shelf on tall pillars
    step_facet = 0.0
    if c.ry >= 10.6:
        scarp = dy - 0.05 + dx * (0.24 if c.twist >= 0 else -0.24)
        if -0.07 < scarp < 0.01 and -0.58 < dx < 0.50:
            step_facet = -1.18  # dark recessed subterranean cleavage step
        elif 0.01 <= scarp < 0.13 and -0.56 < dx < 0.48:
            step_facet = 0.85   # pale twilight-lit lower mineral shelf

    if dy < ledge_line:
        # Pale twilight-lit upper mineral column shelf (#a6b0ca / #8c96b2 / #7784a2)
        shelf_t = (ledge_line - dy) / max(0.18, abs(ledge_line + 0.95))
        shade = 5.10 + shelf_t * 1.25 - max(0.0, dx - 0.18) * 1.40 + flute * 0.40
    elif dx < ridge_line:
        # Cool lit NW slate-indigo face (#8c96b2 -> #7784a2 -> #64708e -> #535d7a)
        plane_u = (ridge_line - dx) / max(0.35, ridge_line + 1.0)
        shade = 4.30 - (dy - ledge_line) * 1.38 - plane_u * 0.36 + flute * 0.72 + step_facet
    elif dx < east_cleave:
        # Central-east twisted slate-indigo plane (#64708e -> #535d7a -> #444b66)
        mid_t = (dx - ridge_line) / max(0.25, east_cleave - ridge_line)
        shade = 3.22 - mid_t * 1.12 - max(0.0, dy - ledge_line) * 1.26 + flute * 0.65 + step_facet * 0.75
    else:
        # Shaded SE plum-indigo steep column flank (#444b66 -> #383654 -> #322b4d -> #221d38)
        flank_t = (dx - east_cleave) / max(0.28, 1.0 - east_cleave)
        shade = 1.90 - flank_t * 1.60 - max(0.0, dy) * 1.32 + flute * 0.45 + step_facet * 0.50

    # Recessed subterranean pocket hollow
    if c.cavity > 0.1:
        cav_d = math.sqrt((dx * 1.12) ** 2 + ((dy - 0.04) * 1.26) ** 2)
        if cav_d < 0.70:
            shade -= c.cavity * (1.0 - cav_d / 0.70) * 2.55

    # Crisp twilight-lit mineral column rib highlight along twisted crest
    if abs(dx - ridge_line) < 0.10 and ledge_line <= dy < 0.42 and base_depth < 0.16 and c.cavity < 0.2:
        shade += 0.78

    shade += c.tone_bias * 1.20 + global_bias + grain * 0.94 + micro * 0.40

    # Crisp rim highlights & deep bottom/east undercuts
    if protruding_ledge and dy < -0.25:
        shade = max(shade, 5.35 + global_bias + grain * 0.52 + micro * 0.22)
    if bi_lt1 != bi and margin < 2.0 and dx < -0.06 and base_depth < 0.20:
        shade += 0.65
    if (bi_dn1 != bi or bi_dn2 != bi) and dy > 0.32:
        shade = min(shade, 0.85 + global_bias * 0.45 + grain * 0.36)
    if bi_rt1 != bi and margin < 1.9 and dx > 0.20:
        shade = min(shade, 1.04 + global_bias * 0.45 + grain * 0.30)

    # Grounded abyssal foot plunging into deep violet chasm shadow (#221d38 -> #161326 -> #0c0a16)
    if base_depth > 0.0:
        shade = shade * max(0.0, 1.0 - base_depth * 0.90) - base_depth * 4.55

    if shade < -1.00:
        return V_RGB[0]
    elif shade < -0.36:
        return V_RGB[1]
    elif shade < 0.12:
        return V_RGB[2]
    elif shade < 0.54:
        return V_RGB[3]
    else:
        ri = int(round(max(0.0, min(6.0, shade - 0.48))))
        return R_RGB[ri]


def render_face_panel(
    W: int,
    H: int,
    columns: list[DepthsColumn],
    spore_specs: list[tuple[int, int, int]],
    gloom_specs: list[tuple[int, int, int, int]],
    variant: int,
    seed: int,
) -> np.ndarray:
    """Render an opaque 64x96 or 64x48 horizontally seamless Depths sheer cliff panel."""
    rgba = np.zeros((H, W, 4), dtype=np.uint8)
    rgb = np.zeros((H, W, 3), dtype=np.uint8)

    b_idx = np.zeros((H, W), dtype=np.int32)
    b_margin = np.zeros((H, W), dtype=np.float32)
    b_grain = np.zeros((H, W), dtype=np.float32)
    b_micro = np.zeros((H, W), dtype=np.float32)

    for y in range(H):
        for x in range(W):
            bi, _, _, margin, _, gr, mc = depths_slate_field(
                x, y, columns, seed, period_x=W, periodic=True
            )
            b_idx[y, x] = bi
            b_margin[y, x] = margin
            b_grain[y, x] = gr
            b_micro[y, x] = mc

    foot_start = 83.0 if H == 96 else 37.6
    foot_span = 11.4 if H == 96 else 9.5

    for y in range(H):
        for x in range(W):
            rgb[y, x] = shade_depths_slate_pixel(
                x, y, W, H, columns, b_idx, b_margin, b_grain, b_micro,
                foot_start=foot_start, foot_span=foot_span, seed=seed, periodic=True,
            )

    paint_fungal_cap_lip(rgb, variant=variant, seed=seed, max_lip=9.1 if H == 96 else 7.8)

    for idx, (gx, gy, gw, intensity) in enumerate(gloom_specs):
        paint_gloom_fissure(rgb, b_idx, b_margin, gx, gy, gw, intensity, seed + idx * 67)

    for idx, (sx, sy, sw) in enumerate(spore_specs):
        paint_spore_cluster(rgb, b_idx, sx, sy, sw, seed + idx * 53)

    rgba[:, :, :3] = rgb
    rgba[:, :, 3] = 255
    return rgba


# ---------------------------------------------------------------------------
# LOBE (64x96 RGBA) & LOBE-96 (64x128 RGBA) — STRICT TRANSPARENT TOP CAP!
# ---------------------------------------------------------------------------
def render_lobe_piece(H: int, rock_span: int, seed: int) -> np.ndarray:
    """Render lobe.png (64x96, rock_span=62) or lobe-96.png (64x128, rock_span=96).

    CRITICAL ENGINE CONTRACT:
      - Semi-circular top plateau cap ABOVE curved fungal rim `rim_top[x]` MUST be
        strictly TRANSPARENT (alpha = 0, arr[0:3,:,3] == 0) so `sheerPaint.ts`
        `lobeEdge()` detects the exact curved cliff start!
      - Left half x=0..31 is cool twilight-lit slate; right half x=32..63 curves into deep shadow.
    """
    W = 64
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    # Smooth curved subterranean headland rim: outer wings at y=5..6 curving down to y=25 at center
    rim_top: list[int] = []
    for x in range(W):
        nx = (x - 31.5) / 31.5
        arc = math.sqrt(max(0.0, 1.0 - nx * nx * 0.92))
        swell = math.sin(x * 0.26 + seed * 0.1) * 0.60
        ry = int(round(5.0 + 20.0 * arc + swell))
        rim_top.append(max(4, min(26, ry)))

    columns: list[DepthsColumn] = []
    n_tiers = 4 if rock_span <= 66 else 5
    for tier in range(n_tiers):
        ty_base = 22.0 + tier * (rock_span / float(n_tiers))
        if tier % 2 == 0:
            columns.extend([
                DepthsColumn(cx=12.5, cy=ty_base - 2.5, rx=13.8, ry=10.0, z=1.36, twist=0.18,  tilt=-0.18, ridge_x=0.04,  ledge_y=-0.43, tone_bias=0.22),
                DepthsColumn(cx=32.0, cy=ty_base + 2.0, rx=14.6, ry=10.8, z=1.48, twist=-0.14, tilt=0.04,  ridge_x=-0.12, ledge_y=-0.44, tone_bias=0.06),
                DepthsColumn(cx=51.5, cy=ty_base - 2.5, rx=13.8, ry=10.0, z=1.20, twist=-0.22, tilt=0.20,  ridge_x=-0.26, ledge_y=-0.39, tone_bias=-0.28),
            ])
        else:
            columns.extend([
                DepthsColumn(cx=7.5,  cy=ty_base - 4.0, rx=10.4, ry=9.4,  z=1.24, twist=0.20,  tilt=-0.22, ridge_x=0.06,  ledge_y=-0.42, tone_bias=0.24),
                DepthsColumn(cx=23.5, cy=ty_base + 1.0, rx=13.4, ry=10.4, z=1.46, twist=0.16,  tilt=-0.08, ridge_x=-0.08, ledge_y=-0.44, tone_bias=0.16),
                DepthsColumn(cx=41.5, cy=ty_base + 1.5, rx=13.4, ry=10.4, z=1.36, twist=-0.16, tilt=0.10,  ridge_x=-0.20, ledge_y=-0.42, tone_bias=-0.14),
                DepthsColumn(cx=56.5, cy=ty_base - 4.0, rx=10.4, ry=9.4,  z=1.14, twist=-0.22, tilt=0.22,  ridge_x=-0.28, ledge_y=-0.37, tone_bias=-0.32),
            ])

    b_idx = np.zeros((H, W), dtype=np.int32)
    b_margin = np.zeros((H, W), dtype=np.float32)
    b_grain = np.zeros((H, W), dtype=np.float32)
    b_micro = np.zeros((H, W), dtype=np.float32)

    for y in range(H):
        for x in range(W):
            bi, _, _, margin, _, gr, mc = depths_slate_field(
                x, y, columns, seed, period_x=W, periodic=False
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

        turn_bias = -1.14 * nx - 0.38 * max(0.0, nx)
        lip_h = 6 if abs(nx) < 0.80 else 5

        for y in range(y0, y1):
            rel_y = y - y0
            foot_d = max(0.0, (rel_y - (rock_span - 13.5)) / 12.5)

            if rel_y < lip_h:
                cl = hash2(x // 2, rel_y, seed + 97)
                if rel_y == 0:
                    col = S_RGB[4] if nx < 0.14 else (S_RGB[3] if nx < 0.55 else S_RGB[2])
                elif rel_y <= 2:
                    if rel_y == 1 and (-0.44 <= nx <= -0.22) and cl > 0.56:
                        col = A_RGB[2]  # subtle glowing brightbloom speck on fungal lip
                    elif nx < -0.14:
                        col = S_RGB[4] if cl > 0.42 else S_RGB[3]
                    elif nx < 0.35:
                        col = S_RGB[3] if cl > 0.44 else S_RGB[2]
                    else:
                        col = S_RGB[2] if cl > 0.48 else S_RGB[1]
                elif rel_y < lip_h - 1:
                    col = S_RGB[2] if nx < 0.0 else (S_RGB[1] if nx < 0.45 else S_RGB[0])
                else:
                    col = S_RGB[0] if nx < 0.25 else V_RGB[3]
            elif rel_y < lip_h + 2:
                col = V_RGB[0] if (rel_y == lip_h or nx > 0.12) else V_RGB[1]
            else:
                col = shade_depths_slate_pixel(
                    x, y, W, H, columns, b_idx, b_margin, b_grain, b_micro,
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

    # One subtle gloom vein + one tiny brightbloom cluster on lobe-96
    if rock_span >= 90:
        rgb_view = rgba[:, :, :3].copy()
        paint_gloom_fissure(rgb_view, b_idx, b_margin, 36, 74, 9, 1, seed + 333)
        paint_spore_cluster(rgb_view, b_idx, 20, 52, 6, seed + 389)
        op_mask = rgba[:, :, 3] == 255
        rgba[:, :, :3][op_mask] = rgb_view[op_mask]

    return rgba


# ---------------------------------------------------------------------------
# CORNER (64x96 RGBA) — 45° SUBTERRANEAN ABYSSAL SLATE BLUFF CORNER
# ---------------------------------------------------------------------------
def render_corner_piece(seed: int = 8503) -> np.ndarray:
    """Render corner.png (64x96 RGBA): monumental 45° Depths indigo-slate corner prow."""
    W, H = 64, 96
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    columns = [
        DepthsColumn(cx=20.0, cy=21.5, rx=17.0, ry=10.2, z=1.48, twist=0.20,  tilt=-0.20, ridge_x=0.32,  ledge_y=-0.44, tone_bias=0.22),
        DepthsColumn(cx=48.0, cy=19.5, rx=14.8, ry=9.6,  z=1.22, twist=-0.22, tilt=0.24,  ridge_x=-0.26, ledge_y=-0.39, tone_bias=-0.28),
        DepthsColumn(cx=13.5, cy=41.5, rx=12.8, ry=11.0, z=1.34, twist=0.20,  tilt=-0.22, ridge_x=0.10,  ledge_y=-0.43, tone_bias=0.24),
        DepthsColumn(cx=34.0, cy=42.5, rx=14.6, ry=12.2, z=1.58, twist=-0.16, tilt=0.06,  ridge_x=-0.08, ledge_y=-0.45, tone_bias=0.10),
        DepthsColumn(cx=53.5, cy=40.5, rx=11.4, ry=10.4, z=1.16, twist=-0.24, tilt=0.26,  ridge_x=-0.28, ledge_y=-0.37, tone_bias=-0.34),
        DepthsColumn(cx=22.0, cy=63.0, rx=16.4, ry=11.0, z=1.50, twist=0.18,  tilt=-0.16, ridge_x=0.28,  ledge_y=-0.44, tone_bias=0.18),
        DepthsColumn(cx=47.5, cy=61.5, rx=15.0, ry=10.8, z=1.26, twist=-0.20, tilt=0.22,  ridge_x=-0.26, ledge_y=-0.39, tone_bias=-0.30),
        DepthsColumn(cx=18.5, cy=82.5, rx=14.2, ry=13.5, z=1.24, twist=0.14,  tilt=-0.14, ridge_x=0.08,  ledge_y=-0.43),
        DepthsColumn(cx=35.5, cy=83.5, rx=13.2, ry=13.8, z=1.38, twist=-0.14, tilt=0.05,  ridge_x=-0.08, ledge_y=-0.44),
        DepthsColumn(cx=51.0, cy=81.0, rx=12.4, ry=13.0, z=1.12, twist=-0.20, tilt=0.20,  ridge_x=-0.26, ledge_y=-0.37, tone_bias=-0.34),
    ]

    b_idx = np.zeros((H, W), dtype=np.int32)
    b_margin = np.zeros((H, W), dtype=np.float32)
    b_grain = np.zeros((H, W), dtype=np.float32)
    b_micro = np.zeros((H, W), dtype=np.float32)

    for y in range(H):
        for x in range(W):
            bi, _, _, margin, _, gr, mc = depths_slate_field(
                x, y, columns, seed, period_x=W, periodic=False
            )
            b_idx[y, x] = bi
            b_margin[y, x] = margin
            b_grain[y, x] = gr
            b_micro[y, x] = mc

    for x in range(W):
        dx_c = abs(x - 31.5)
        chamfer = max(0.0, dx_c - 5.5) * 0.46
        swell = int(round(math.sin(x * 0.28 + 0.6) * 0.7))
        y_top = max(3, int(round(16.5 - chamfer)) + swell)
        y_bot = min(H, int(round(95.0 - chamfer * 0.81)) + swell)

        x_trim = 2 if (x in (0, 63) and hash2(x, 23, seed) > 0.35) else 0
        is_east = x >= 33
        bias = 0.24 if x < 29 else (-0.52 if x > 35 else (0.24 - (x - 29) * 0.125))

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
                    col = S_RGB[0] if not is_east else V_RGB[3]
            elif rel_y < 8:
                col = V_RGB[0] if (rel_y == 6 or is_east) else V_RGB[1]
            else:
                col = shade_depths_slate_pixel(
                    x, y, W, H, columns, b_idx, b_margin, b_grain, b_micro,
                    foot_start=y_bot - 12.0,
                    foot_span=11.5,
                    seed=seed,
                    periodic=False,
                    global_bias=bias,
                )

            rgba[y, x, :3] = col
            rgba[y, x, 3] = 255

    # One delicate brightbloom spore cluster tucked onto the lit west corner shelf
    rgb_view = rgba[:, :, :3].copy()
    paint_spore_cluster(rgb_view, b_idx, 20, 52, 6, seed + 411)
    op_mask = rgba[:, :, 3] == 255
    rgba[:, :, :3][op_mask] = rgb_view[op_mask]

    return rgba


# ---------------------------------------------------------------------------
# SIDE (32x96 RGBA) — 0..15 LIT WEST FLANK, 16..31 SHADED EAST FLANK
# ---------------------------------------------------------------------------
def render_side_piece(face_ref: np.ndarray, seed: int = 8609) -> np.ndarray:
    """Render side.png (32x96 RGBA): x=0..15 lit west slate flank, x=16..31 shaded east flank."""
    W, H = 32, 96
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    rock_index = {c: i for i, c in enumerate(ROCK11_RGB)}
    cap_index = {c: i for i, c in enumerate(S_RGB)}
    spore_index = {c: i for i, c in enumerate(A_RGB)}

    def shift_col(c: tuple[int, int, int], step: int) -> tuple[int, int, int]:
        if c in G_RGB:
            return V_RGB[2] if step < 0 else R_RGB[0]
        if c in rock_index:
            return ROCK11_RGB[max(0, min(len(ROCK11_RGB) - 1, rock_index[c] + step))]
        if c in cap_index:
            return S_RGB[max(0, min(len(S_RGB) - 1, cap_index[c] + (1 if step > 0 else -1 if step < 0 else 0)))]
        if c in spore_index:
            return A_RGB[max(0, min(len(A_RGB) - 1, spore_index[c] + (1 if step > 0 else -1 if step < 0 else 0)))]
        return c

    for y in range(H):
        w_jut = 0 if (value_noise_2d(1.0, y, 4.5, 8.5, seed) >= 0.30) else 1
        e_jut = 0 if (value_noise_2d(29.0, y, 4.5, 8.5, seed + 37) >= 0.30) else 1

        # West lit slate flank (x = w_jut .. 15)
        for x in range(w_jut, 16):
            src_x = (x + 14) % 64
            base_c = tuple(int(v) for v in face_ref[y, src_x, :3])
            if x == w_jut:
                c = V_RGB[2] if y > 80 else (S_RGB[3] if y <= 6 else R_RGB[1])
            elif x == w_jut + 1 and 8 < y < 80:
                c = shift_col(base_c, +2)
            else:
                c = shift_col(base_c, +1)
            rgba[y, x, :3] = c
            rgba[y, x, 3] = 255

        # East shaded abyssal flank (x = 16 .. 31 - e_jut)
        for x in range(16, 32 - e_jut):
            src_x = (38 + (x - 16)) % 64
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
# RIM (48x16 RGBA) — 0..15 NORTH, 16..31 WEST, 32..47 EAST FUNGAL CRUST RIM
# ---------------------------------------------------------------------------
def render_rim_piece(seed: int = 8711) -> np.ndarray:
    """Render rim.png (48x16 RGBA): nocturnal twilight-teal fungal crust rim matching sheerPaint.ts."""
    W, H = 48, 16
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    # 1) North fungal crust rim (x=0..15, y=0 outer north cliff edge, fading inward)
    for x in range(16):
        wave = value_noise_periodic_x(x, 1.0, 16, 4.5, 4.0, seed)
        reach = 5 + int(round(wave * 2.2))  # 5..7px
        for y in range(reach):
            if y == 0:
                col = S_RGB[0] if wave < 0.38 else S_RGB[1]
            elif y == 1:
                col = S_RGB[4] if wave > 0.36 else S_RGB[3]
            elif y == 2:
                if 6 <= x <= 8:
                    col = A_RGB[2] if x == 7 else A_RGB[1]  # tiny calm brightbloom spore fleck
                else:
                    col = S_RGB[3] if wave > 0.44 else S_RGB[2]
            elif y == 3:
                col = S_RGB[2] if ((x // 2) % 3 != 0) else S_RGB[1]
            else:
                if hash2(x // 2, y, seed + 13) < 0.34 and y == reach - 1:
                    continue
                col = S_RGB[1] if y == 4 else S_RGB[2]
            rgba[y, x, :3] = col
            rgba[y, x, 3] = 255

    # 2) West lit fungal rim (x=16..31, dx=x-16=0 outer west edge)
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

    # 3) East shaded fungal rim (x=32..47, de=47-x=0 outer east edge)
    for y in range(16):
        wave = value_noise_periodic_x(y, 3.0, 16, 4.5, 4.0, seed + 61)
        reach = 5 + int(round(wave * 2.2))
        for de in range(reach):
            x = 47 - de
            if de == 0:
                col = V_RGB[3] if wave < 0.45 else S_RGB[0]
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
# DROP (64x48 RGBA) — ABYSSAL SLATE STALACTITE CHASM UNDERSIDE TO #0c0a16 & ALPHA 0
# ---------------------------------------------------------------------------
def render_drop_piece(seed: int = 8803) -> np.ndarray:
    """Render drop.png (64x48 RGBA): stalactite-like Depths slate underside fading to #0c0a16 & alpha 0."""
    W, H = 64, 48
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    for x in range(W):
        rib1 = math.sin(2.0 * math.pi * x / 64.0 * 3.0 + 0.4)
        rib2 = math.cos(2.0 * math.pi * x / 64.0 * 5.0 + 1.1)
        nw = ridge_fold(value_noise_periodic_x(x, 6.0, 64, 5.5, 6.0, seed))
        max_y = int(round(35.5 + 6.4 * rib1 + 3.0 * rib2 + nw * 5.2))
        max_y = max(25, min(47, max_y))

        for y in range(max_y):
            t = y / float(max(1, max_y))
            gn = value_noise_periodic_x(x, y, 64, 4.5, 5.5, seed + 23)
            score = (1.0 - t) * 3.25 + rib1 * 0.44 + (gn - 0.5) * 0.84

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
                col = V_RGB[0]  # #0c0a16 deepest abyssal-violet void

            rgba[y, x, :3] = col
            rgba[y, x, 3] = 255

    return rgba


# ---------------------------------------------------------------------------
# STAIRS-1 (32x80 OPAQUE) & STAIRS-2 (32x160 OPAQUE) — ANCIENT SUBTERRANEAN STONE STAIRS
# ---------------------------------------------------------------------------
def render_depths_stairs(H: int, face_ref: np.ndarray, seed: int = 8909) -> np.ndarray:
    """Render stairs-1.png (32x80 opaque) or stairs-2.png (32x160 opaque).

    Dark ancient subterranean carved slate stone staircase with:
      - Outer Depths indigo-slate cliff shoulders (x=0..4, x=27..31)
      - Carved subterranean slate cheek balustrades (x=5..7, x=24..26) with subtle
        glowing cyan brightbloom marker stones set into landing pedestals!
      - Weathered ancient carved slate treads (x=8..23) + carved brightbloom landing marker on stairs-2.
    """
    W = 32
    rgba = np.zeros((H, W, 4), dtype=np.uint8)
    rgb = np.zeros((H, W, 3), dtype=np.uint8)

    # 1. Outer Depths slate cliff shoulders mapped from face_ref (strip any gloom/spore flecks near edge)
    for y in range(H):
        fy = int(round(y * 95.0 / max(1, H - 1))) if H == 80 else (
            y if y < 80 else 16 + ((y - 16) % 64) if y < H - 16 else 96 - (H - y)
        )
        fy = max(0, min(95, fy))
        for x in range(0, 6):
            c = tuple(int(v) for v in face_ref[fy, x, :3])
            rgb[y, x] = R_RGB[0] if (c in G_RGB or c in A_RGB) else c
        for x in range(26, 32):
            c = tuple(int(v) for v in face_ref[fy, 64 - (32 - x), :3])
            rgb[y, x] = R_RGB[0] if (c in G_RGB or c in A_RGB) else c

    # 2. Ancient carved subterranean slate cheek walls (x=5..7, x=24..26)
    for y in range(5, H):
        foot_dark = max(0.0, (y - (H - 12.0)) / 11.0)
        tier_mod = (y - 5) % 16

        jut_l = 1 if (19 <= (y % 48) <= 29) else 0
        jut_r = 1 if (31 <= (y % 48) <= 41) else 0
        rgb[y, 4 + jut_l] = V_RGB[0] if foot_dark > 0.38 else V_RGB[1]
        rgb[y, 27 - jut_r] = V_RGB[0] if foot_dark > 0.38 else V_RGB[1]

        is_mid_marker = (H == 160 and 76 <= y <= 79)
        is_low_marker = (H == 80 and 38 <= y <= 40)

        # Left carved slate cheek wall (x=5..7)
        for bx in (5, 6, 7):
            if bx <= 4 + jut_l:
                continue
            if (is_mid_marker or is_low_marker) and bx == 6:
                ly_off = (y - 76) if is_mid_marker else (y - 38)
                col = A_RGB[3] if ly_off == 1 else (A_RGB[2] if ly_off == 0 else A_RGB[0])
            elif (is_mid_marker or is_low_marker) and bx in (5, 7):
                col = V_RGB[3]  # carved stone marker bezel
            elif tier_mod == 0:
                col = V_RGB[1]  # ancient masonry course seam
            elif tier_mod == 1:
                col = R_RGB[5] if bx == 5 else R_RGB[4]
            elif tier_mod == 2:
                col = R_RGB[4] if bx == 5 else R_RGB[2]
            elif tier_mod == 8 and bx == 6 and y < H - 16:
                col = R_RGB[3]  # carved geometric chevron relief
            else:
                col = R_RGB[2] if bx == 5 else (R_RGB[1] if bx == 6 else R_RGB[0])

            if foot_dark > 0.62:
                col = V_RGB[1] if foot_dark > 0.84 else V_RGB[2]
            elif foot_dark > 0.30 and col not in V_RGB:
                col = V_RGB[3] if bx != 6 else A_RGB[0] if (is_mid_marker or is_low_marker) else V_RGB[3]
            rgb[y, bx] = col

        # Right carved slate cheek wall (x=24..26)
        for bx in (24, 25, 26):
            if bx >= 27 - jut_r:
                continue
            if (is_mid_marker or is_low_marker) and bx == 25:
                ly_off = (y - 76) if is_mid_marker else (y - 38)
                col = A_RGB[2] if ly_off == 1 else (A_RGB[1] if ly_off == 0 else A_RGB[0])
            elif (is_mid_marker or is_low_marker) and bx in (24, 26):
                col = V_RGB[2]
            elif tier_mod == 0:
                col = V_RGB[1]
            elif tier_mod == 1:
                col = R_RGB[4] if bx == 24 else R_RGB[3]
            elif tier_mod == 2:
                col = R_RGB[3] if bx == 24 else R_RGB[1]
            else:
                col = R_RGB[1] if bx == 24 else (R_RGB[0] if bx == 25 else V_RGB[3])

            if foot_dark > 0.62:
                col = V_RGB[1] if foot_dark > 0.84 else V_RGB[2]
            elif foot_dark > 0.30 and col not in V_RGB:
                col = V_RGB[2]
            rgb[y, bx] = col

    # 3. Top fungal-rim threshold landing & brightbloom marker newel stones (y = 0..7, x = 5..26)
    for y in range(0, 8):
        for x in range(5, 27):
            if x in (5, 26) and y <= 4:
                rgb[y, x] = S_RGB[4] if y <= 1 else (S_RGB[2] if y <= 3 else V_RGB[2])
                continue
            if x in (6, 7, 24, 25) and y >= 2:
                # Carved subterranean newel stones with subtle glowing cyan brightbloom marker core!
                if y == 2:
                    rgb[y, x] = R_RGB[5] if x in (6, 24) else R_RGB[3]
                elif y in (3, 4) and x in (6, 25):
                    rgb[y, x] = (A_RGB[3] if y == 3 else A_RGB[1]) if x == 6 else (A_RGB[2] if y == 3 else A_RGB[0])
                elif y in (3, 4):
                    rgb[y, x] = V_RGB[3]
                elif y == 5:
                    rgb[y, x] = R_RGB[2] if x in (6, 24) else R_RGB[0]
                else:
                    rgb[y, x] = V_RGB[2] if y == 6 else V_RGB[1]
                continue

            gr = hash2(x // 2, y, seed + 31)
            if y <= 1:
                col = S_RGB[4] if (9 <= x <= 22 and gr > 0.36) else S_RGB[3]
            elif y in (2, 3):
                # Subtle cyan brightbloom threshold dot centered at x=15..16
                if y == 3 and x in (15, 16):
                    col = A_RGB[2] if x == 15 else A_RGB[1]
                else:
                    col = R_RGB[4] if (10 <= x <= 21 and gr > 0.38) else R_RGB[3]
            elif y == 4:
                col = R_RGB[5] if 10 <= x <= 21 else R_RGB[4]
            elif y == 5:
                col = R_RGB[1] if 9 <= x <= 22 else R_RGB[0]
            elif y == 6:
                col = V_RGB[3]
            else:
                col = V_RGB[1] if x <= 9 else V_RGB[2]
            rgb[y, x] = col

    # 4. Dark ancient subterranean carved stone treads (y = 8..H-1, x = 8..23, 6px per heavy step)
    step_h = 6
    for y in range(8, H):
        foot_dark = max(0.0, (y - (H - 11.0)) / 10.5)

        # Mid-stair ancient carved landing with subtle glowing brightbloom marker stone on stairs-2 (y = 74..85)!
        if H == 160 and 74 <= y <= 85:
            ly = y - 74
            for x in range(8, 24):
                dx_c = abs(x - 15.5)
                gr = hash2(x // 2, ly, seed + 99)
                if ly == 0:
                    col = R_RGB[5] if 10 <= x <= 21 else R_RGB[4]
                elif ly <= 7:
                    # Subtle carved ancient diamond brightbloom marker stone at center of landing
                    md = dx_c * 0.90 + abs(ly - 4.0) * 1.35
                    if md <= 1.2:
                        col = A_RGB[3] if ly <= 4 else A_RGB[2]
                    elif md <= 2.3:
                        col = A_RGB[1] if ly <= 4 else A_RGB[0]
                    elif md <= 3.4:
                        col = V_RGB[3]
                    elif x in (8, 23):
                        col = A_RGB[0] if (2 <= ly <= 4) else V_RGB[3]
                    elif x == 9:
                        col = R_RGB[0]
                    else:
                        col = R_RGB[3] if gr > 0.38 else R_RGB[2]
                elif ly == 8:
                    col = R_RGB[5] if 10 <= x <= 21 else R_RGB[4]
                elif ly == 9:
                    col = R_RGB[1]
                elif ly == 10:
                    col = V_RGB[3]
                else:
                    col = V_RGB[1]
                rgb[y, x] = col
            continue

        adj_y = (y - 8) if (H < 160 or y < 74) else (y - 86)
        step_idx = adj_y // step_h
        ry = adj_y % step_h
        has_joint = (step_idx % 2 == 1)
        joint_x = 12 + ((step_idx * 3) % 7)

        for x in range(8, 24):
            gr = hash2(x // 2, step_idx * 7 + ry, seed + 103)
            in_left_cast = (x == 8) or (x == 9 and ry >= 2)

            if ry == 0:
                # Chiseled pale-slate tread nosing
                if x == 8:
                    col = R_RGB[1]
                elif has_joint and x == joint_x:
                    col = R_RGB[2]
                elif 10 <= x <= 21:
                    col = R_RGB[5] if gr > 0.36 else R_RGB[4]
                else:
                    col = R_RGB[4] if gr > 0.42 else R_RGB[3]
            elif ry == 1:
                # Carved subterranean stone tread plane
                if x == 8:
                    col = R_RGB[0]
                elif x == 9:
                    col = R_RGB[1]
                elif has_joint and x == joint_x:
                    col = R_RGB[0]
                elif 10 <= x <= 21:
                    col = R_RGB[3] if gr > 0.42 else R_RGB[2]
                else:
                    col = R_RGB[2] if x < 23 else R_RGB[1]
            elif ry == 2:
                if in_left_cast or (has_joint and x == joint_x):
                    col = V_RGB[3]
                elif 10 <= x <= 21:
                    col = R_RGB[2] if gr > 0.40 else R_RGB[1]
                else:
                    col = R_RGB[1] if x < 23 else R_RGB[0]
            elif ry == 3:
                col = V_RGB[2] if x == 8 else (R_RGB[0] if (11 <= x <= 20 and gr > 0.50) else V_RGB[3])
            elif ry == 4:
                col = V_RGB[1] if (x <= 9 or x == 23 or gr < 0.36) else V_RGB[2]
            else:
                col = V_RGB[1] if (x <= 9 or x == 23) else (V_RGB[3] if gr > 0.42 else V_RGB[2])

            if foot_dark > 0.70:
                col = V_RGB[0] if (ry >= 4 or x in (8, 23)) else V_RGB[1]
            elif foot_dark > 0.36:
                if col in (R_RGB[5], R_RGB[4]):
                    col = R_RGB[1]
                elif col in (R_RGB[3], R_RGB[2]):
                    col = R_RGB[0]
                elif col in (R_RGB[1], R_RGB[0]):
                    col = V_RGB[3]
                elif col in (V_RGB[3], V_RGB[2]):
                    col = V_RGB[1]

            rgb[y, x] = col

    rgba[:, :, :3] = rgb
    rgba[:, :, 3] = 255
    return rgba


# ---------------------------------------------------------------------------
# FALLS (192x64 RGBA) — 4-FRAME BIOLUMINESCENT CYAN-TEAL & LAVENDER-AQUA CASCADE
# ---------------------------------------------------------------------------
def render_falls_piece(seed: int = 9011) -> np.ndarray:
    """Render falls.png (192x64 RGBA): 4 animated 48x64 frames of eerie bioluminescent
    subterranean cyan-teal & pale lavender-aqua mineral spore-water cascade.

    Exact sheerPaint.ts contract:
      - x_local = 7..40: 34px glowing cascade column width
      - y = 0..15:  Luminous cyan-lavender crest spilling over nocturnal fungal lip
      - y = 16..47: Exact 32px vertical periodic loop; top 5 most frequent colors are
                    A0..A4 so `fallsRamp()` extracts `[A0, A1, A2, A3, A4]` in luma order!
      - y = 48..63: Luminous lavender-aqua & cyan mist plunge-pool splash (x_local=2..45)
    """
    W, H = 192, 64
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    for frame in range(4):
        ox = frame * 48
        phase_y = frame * 8  # exact 8px shift per frame over 32px vertical repeat!

        for lx in range(48):
            x = ox + lx

            # 1) Eerie Glowing Spore-Water Crest (y = 0..15, x_local = 7..40)
            if 7 <= lx <= 40:
                u = (lx - 7) / 33.0
                lip_curve = int(round(1.9 + 1.3 * math.sin(u * math.pi) + 0.55 * math.cos(lx * 0.52)))
                edge_l = lx - 7
                edge_r = 40 - lx
                for y in range(lip_curve, 16):
                    py_crest = (y - 16 - phase_y) % 32
                    s1 = value_noise_periodic_x(py_crest, lx * 1.45, 32, 7.2, 2.2, seed + 13)
                    s2 = value_noise_periodic_x(py_crest, lx * 0.80 + 7.0, 32, 12.8, 3.0, seed + 31)
                    flow_c = s1 * 0.66 + s2 * 0.34
                    rip = math.sin(y * 0.80 - frame * math.pi * 0.5 + math.sin(lx * 0.44) * 0.85)

                    if y < lip_curve + 2:
                        col = S_RGB[0] if (edge_l < 2 or edge_r < 3 or flow_c < 0.36) else A_RGB[0]
                    elif y < 8:
                        if edge_r == 0:
                            col = A_RGB[0]
                        elif edge_r <= 2:
                            col = A_RGB[1] if flow_c > 0.48 else A_RGB[0]
                        elif rip > 0.34 and flow_c > 0.56:
                            col = A_RGB[4]  # #dce6f8 eerie pale lavender-aqua crest gleam
                        elif rip > 0.10 or flow_c > 0.48:
                            col = A_RGB[3]
                        else:
                            col = A_RGB[2] if flow_c > 0.30 else A_RGB[1]
                    else:
                        if edge_r == 0:
                            col = A_RGB[0]
                        elif edge_r <= 2:
                            col = A_RGB[1] if flow_c > 0.46 else A_RGB[0]
                        elif edge_l == 0:
                            col = A_RGB[2] if flow_c > 0.44 else A_RGB[1]
                        elif (flow_c > 0.60 and 8 <= y <= 13) or (9 <= y <= 11 and rip > 0.16):
                            col = A_RGB[4]  # luminous lavender-aqua breaking mist crest
                        elif flow_c > 0.40 or rip > -0.18:
                            col = A_RGB[3]
                        elif flow_c > 0.25:
                            col = A_RGB[2]
                        else:
                            col = A_RGB[1]

                    rgba[y, x, :3] = col
                    rgba[y, x, 3] = 255

            # 2) Cascading Bioluminescent Cyan-Teal & Lavender-Aqua Body (y = 16..47, x_local = 7..40)
            # Strictly uses A0..A4 so fallsRamp() extracts exact 5-step ramp [A0, A1, A2, A3, A4]!
            if 7 <= lx <= 40:
                edge_l = lx - 7
                edge_r = 40 - lx
                for y in range(16, 48):
                    py = (y - 16 - phase_y) % 32
                    s1 = value_noise_periodic_x(py, lx * 1.45, 32, 7.2, 2.2, seed + 13)
                    s2 = value_noise_periodic_x(py, lx * 0.80 + 7.0, 32, 12.8, 3.0, seed + 31)
                    flow = s1 * 0.66 + s2 * 0.34

                    # Gentle luminous spore-wisp wave blending smoothly into y=48 mist splash
                    if y >= 45 and 2 <= edge_l and 3 <= edge_r:
                        flow += 0.10 * ((y - 44) / 3.0) * (0.5 + 0.5 * math.sin(lx * 0.42 + frame * math.pi * 0.5))

                    if edge_r == 0:
                        col = A_RGB[0]
                    elif edge_r <= 2:
                        col = A_RGB[1] if flow > 0.46 else A_RGB[0]
                    elif edge_l == 0:
                        col = A_RGB[3] if flow > 0.50 else A_RGB[2]
                    else:
                        if flow > 0.67:
                            col = A_RGB[4]  # #dce6f8 pale lavender-aqua glowing filament
                        elif flow > 0.52:
                            col = A_RGB[3]  # #a0e4ea radiant cyan-aqua streak
                        elif flow > 0.36:
                            col = A_RGB[2]  # #5fd0d6 brightbloom cyan-teal body
                        elif flow > 0.21:
                            col = A_RGB[1]  # #359ea8 deep bioluminescent teal channel
                        else:
                            col = A_RGB[0]  # #226b78 abyssal teal trough

                    rgba[y, x, :3] = col
                    rgba[y, x, 3] = 255

            # 3) Billowing Luminous Mist & Spore-Water Splash (y = 48..63, x_local = 2..45)
            if 2 <= lx <= 45:
                u_sp = (lx - 23.5) / 22.0
                puff = (
                    0.56 * math.cos(u_sp * math.pi * 0.85)
                    + 0.26 * math.sin(lx * 0.42 + frame * math.pi * 0.5)
                    + 0.20 * math.cos(lx * 0.74 - frame * math.pi * 0.5)
                )
                y_max = int(round(57.0 + puff * 6.0))
                y_min = 48 if (7 <= lx <= 40) else int(round(51.2 + abs(u_sp) * 3.5 - puff * 1.4))

                py_end = (32 - phase_y) % 32
                s_end = value_noise_periodic_x(py_end, max(7, min(40, lx)) * 1.45, 32, 7.2, 2.2, seed + 13)

                for y in range(max(48, y_min), min(64, y_max)):
                    dy_sp = (y - 48) / 15.0
                    bub = value_noise_2d(lx * 0.85 + frame * 2.1, y * 0.85 - frame * 1.6, 3.0, 2.6, seed + 79)
                    dome_arch = 0.18 * math.sin(lx * 0.44 + frame * math.pi * 0.5) + 0.14 * math.cos(lx * 0.80 - frame * math.pi * 0.5)
                    stream_blend = max(0.0, 1.0 - dy_sp * 2.3) * (s_end - 0.45) * 0.52
                    glow_sp = (1.0 - dy_sp * 0.86) * (1.0 - abs(u_sp) * 0.42) + (bub - 0.5) * 0.50 + dome_arch * 0.42 + stream_blend

                    if abs(u_sp) > 0.84 and bub < 0.36:
                        continue

                    if y >= y_max - 2:
                        col = A_RGB[0] if (y == y_max - 1 or bub < 0.46) else A_RGB[1]
                    elif glow_sp > 0.72:
                        col = A_RGB[4]  # luminous lavender-aqua mist cloud
                    elif glow_sp > 0.52:
                        col = A_RGB[3]
                    elif glow_sp > 0.34:
                        col = A_RGB[2]
                    elif glow_sp > 0.18:
                        col = A_RGB[1]
                    else:
                        col = A_RGB[0]

                    rgba[y, x, :3] = col
                    rgba[y, x, 3] = 255

    return rgba


# ---------------------------------------------------------------------------
# CAVE-UPPER (32x32 RGBA) & CAVE-LOWER (32x48 RGBA) — ABYSSAL FUNGAL CAVERN ARCH
# ---------------------------------------------------------------------------
def render_cave_pieces(seed: int = 9109) -> tuple[np.ndarray, np.ndarray]:
    """Render cave-upper.png (32x32 RGBA) & cave-lower.png (32x48 RGBA):
    Deep abyssal fungal-framed subterranean cavern arch draped with nocturnal teal fungal
    shelves, gnarled subterranean roots, subtle cyan brightbloom spore clusters & #0c0a16 void.
    """
    W = 32
    upper = np.zeros((32, W, 4), dtype=np.uint8)
    lower = np.zeros((48, W, 4), dtype=np.uint8)

    # --- CAVE-UPPER (32x32): Fungal-cap hood, tangled gnarled roots & glowing spore keystone ---
    for y in range(32):
        for x in range(W):
            dx = abs(x - 15.5)
            dome_env = 15.5 - max(0.0, (10.5 - y) * 0.82) - (dx * dx) * 0.007 + (hash2(x // 2, y // 2, seed) - 0.5) * 1.0
            if y < 2 or dx > dome_env:
                continue

            is_right = x >= 16
            gr = hash2(x // 2, y // 2, seed + 19)

            arch_rx_in = 8.8
            arch_ry_in = 14.5
            r_in = math.sqrt((dx / arch_rx_in) ** 2 + ((max(0.0, 31.5 - y)) / arch_ry_in) ** 2)

            arch_rx_out = 12.2
            arch_ry_out = 20.8
            r_out = math.sqrt((dx / arch_rx_out) ** 2 + ((max(0.0, 31.5 - y)) / arch_ry_out) ** 2)

            # Soft overhanging nocturnal fungal shelf cap crowning the cavern brow (y=4..9, dx<=12.8)
            cap_y_bot = 8.5 + 1.4 * math.cos(dx / 13.0 * math.pi * 0.5)
            in_fungal_brow = (4 <= y <= int(round(cap_y_bot))) and (dx <= 13.0)

            # Subtle glowing brightbloom spore cluster tucked beneath the fungal keystone (x=13..18, y=10..15)
            sp_d = dx * 1.12 + abs(y - 12.5) * 0.95

            if sp_d <= 3.2 and 10 <= y <= 15:
                if sp_d <= 1.1:
                    col = A_RGB[4] if not is_right else A_RGB[3]
                elif sp_d <= 2.1:
                    col = A_RGB[2] if not is_right else A_RGB[1]
                else:
                    col = S_RGB[1] if y >= 13 else S_RGB[3]
            elif in_fungal_brow:
                if y == 4:
                    col = S_RGB[4] if not is_right else S_RGB[3]
                elif y <= 6:
                    col = (S_RGB[4] if gr > 0.55 else S_RGB[3]) if not is_right else (S_RGB[2] if gr > 0.45 else S_RGB[1])
                elif y == int(round(cap_y_bot)):
                    col = S_RGB[0] if not is_right else V_RGB[3]
                else:
                    col = S_RGB[2] if not is_right else S_RGB[1]
            elif y >= 18 and r_in < 1.0:
                # Deep abyssal-violet subterranean cavern void (#0c0a16)
                if r_in > 0.85:
                    col = V_RGB[1] if is_right else V_RGB[2]
                else:
                    col = V_RGB[0]
            elif r_out <= 1.04 and y >= 9:
                # Gnarled subterranean root-and-slate arch collar framing the cavern mouth
                root_rib = math.sin(y * 0.55 + (1.0 if is_right else -1.0) * dx * 0.45)
                if y == int(round(cap_y_bot)) + 1:
                    col = V_RGB[1]  # crisp fungal brow cast shadow
                elif r_out > 0.94 and root_rib > 0.15:
                    col = T_RGB[2] if not is_right else T_RGB[0]  # gnarled pale subterranean root clasp
                elif 0.80 <= r_out <= 0.94 and root_rib > 0.25:
                    col = T_RGB[1] if not is_right else T_RGB[0]
                elif r_in < 1.12 and y >= 17:
                    col = V_RGB[3] if is_right else R_RGB[1]
                else:
                    col = (R_RGB[4] if gr > 0.44 else R_RGB[3]) if not is_right else (R_RGB[1] if gr > 0.44 else R_RGB[0])
            else:
                # Outer indigo-slate rock surround
                if dx > dome_env - 1.2:
                    col = V_RGB[2] if is_right else R_RGB[0]
                elif not is_right:
                    col = R_RGB[5] if (y <= 5 and gr > 0.45) else (R_RGB[4] if gr > 0.42 else R_RGB[3])
                else:
                    col = R_RGB[2] if gr > 0.48 else R_RGB[0]

            upper[y, x, :3] = col
            upper[y, x, 3] = 255

    # --- CAVE-LOWER (32x48): Fungal-moss & root-wrapped slate jambs, damp sill & deep #0c0a16 void ---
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
                # Damp nocturnal fungal-moss & slate cavern threshold sill (y = 45..47)
                if y == 45:
                    col = S_RGB[2] if dx < 5.5 else R_RGB[1]
                elif y == 46:
                    col = S_RGB[0] if dx < 6.5 else V_RGB[3]
                else:
                    col = V_RGB[1] if dx < 8.5 else V_RGB[0]
            elif dx < open_half_w:
                # Deep abyssal cavern interior (#0c0a16)
                if not is_right and (open_half_w - dx) <= 1.3 and y < 42:
                    col = V_RGB[2] if (y % 12 < 8) else V_RGB[1]
                elif is_right and (open_half_w - dx) <= 1.0:
                    col = V_RGB[1]
                elif y >= 42:
                    col = V_RGB[1] if (y >= 43 and dx < 5.8) else V_RGB[0]
                else:
                    col = V_RGB[0]
            elif dx <= 12.4:
                # Gnarled root-wrapped indigo-slate jamb columns with tiny glowing brightbloom accents
                root_twine = math.sin(y * 0.42 + (0.9 if is_right else 0.0))
                is_spore_dot = (y in (13, 14, 29, 30)) and (10.0 <= dx <= 11.0)
                if is_spore_dot:
                    col = (A_RGB[3] if y in (13, 29) else A_RGB[1]) if not is_right else (A_RGB[2] if y in (13, 29) else A_RGB[0])
                elif abs(dx - (10.5 + root_twine * 0.9)) <= 0.85 and y < 41:
                    # Twisting subterranean gnarled root clutching the cavern jamb
                    col = (T_RGB[2] if root_twine > 0.1 else T_RGB[1]) if not is_right else T_RGB[0]
                elif y % 12 == 0:
                    col = V_RGB[2]
                elif not is_right:
                    col = R_RGB[4] if (dx < 9.8 and gr > 0.36) else (R_RGB[3] if gr > 0.34 else R_RGB[2])
                else:
                    col = R_RGB[1] if (dx < 9.8 and gr > 0.46) else R_RGB[0]
            else:
                foot_d = max(0.0, (y - 36.5) / 10.5)
                if dx > max_dx - 1.1:
                    col = V_RGB[1] if (is_right or foot_d > 0.35) else R_RGB[0]
                elif foot_d > 0.65:
                    col = V_RGB[0] if foot_d > 0.85 else V_RGB[1]
                elif not is_right:
                    col = R_RGB[3] if gr > 0.42 else R_RGB[2]
                else:
                    col = R_RGB[1] if gr > 0.46 else R_RGB[0]

            lower[y, x, :3] = col
            lower[y, x, 3] = 255

    return upper, lower


# ---------------------------------------------------------------------------
# LADDER (32x64 RGBA), VINE (16x64 RGBA), BRIDGE (80x48 RGBA)
# ---------------------------------------------------------------------------
def render_ladder_piece() -> np.ndarray:
    """Render ladder.png (32x64 RGBA): dark forged-iron & pale-root climbing ladder.

    Zones (sheerPaint.ts contract):
      - y = 0..15:  Dark forged-iron plateau anchor hooks curving over fungal rim (y=0..3 transparent)
      - y = 16..47: Exact 32px vertical repeat (dark forged-iron rails x=8..10 & x=21..23,
                    pale subterranean root rungs every 8px lashed with iron collars)
      - y = 48..63: Bottom 16px iron stanchion prongs anchored into cliff base
    """
    W, H = 32, 64
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    def put(x: int, y: int, c: tuple[int, int, int]) -> None:
        if 0 <= x < W and 0 <= y < H:
            rgba[y, x, :3] = c
            rgba[y, x, 3] = 255

    # 1. Forged-iron plateau anchor brackets & curved gooseneck hooks (y = 5..15)
    for rx0 in (8, 21):
        put(rx0, 5, R_RGB[3])
        put(rx0 + 1, 5, R_RGB[5])  # forged-iron anchor bolt head
        put(rx0 + 2, 5, R_RGB[1])
        for y in range(6, 10):
            put(rx0 - 1, y, V_RGB[1])
            put(rx0, y, R_RGB[3] if y != 8 else R_RGB[4])
            put(rx0 + 1, y, R_RGB[1])
            put(rx0 + 2, y, V_RGB[3])
            put(rx0 + 3, y, V_RGB[0])
        for y in range(10, 16):
            put(rx0 - 1, y, V_RGB[1])
            put(rx0, y, R_RGB[4] if y in (10, 11) else R_RGB[3])
            put(rx0 + 1, y, R_RGB[2] if y in (10, 11) else R_RGB[1])
            put(rx0 + 2, y, V_RGB[3])
            put(rx0 + 3, y, V_RGB[0])

    # 2. Dark forged-iron vertical rails & cliff cast shadow (y = 16..61)
    for y in range(16, 62):
        for rx0 in (8, 21):
            if y == 61:
                put(rx0 - 1, y, V_RGB[1])
                put(rx0, y, V_RGB[1])
                put(rx0 + 1, y, V_RGB[0])
                put(rx0 + 2, y, V_RGB[0])
                continue
            if y in (59, 60):
                put(rx0 - 1, y, R_RGB[1] if y == 59 else V_RGB[3])
                put(rx0, y, R_RGB[4] if y == 59 else R_RGB[2])
                put(rx0 + 1, y, R_RGB[2] if y == 59 else R_RGB[0])
                put(rx0 + 2, y, V_RGB[2])
                put(rx0 + 3, y, V_RGB[0])
                continue

            sheen = ((y - 16) % 16) in (2, 3, 4)
            put(rx0 - 1, y, V_RGB[1])                         # crisp abyssal outline
            put(rx0, y, R_RGB[4] if sheen else R_RGB[3])      # dark forged-iron specular edge
            put(rx0 + 1, y, R_RGB[1] if sheen else R_RGB[0])  # blackened iron web
            put(rx0 + 2, y, V_RGB[3])                         # shaded iron edge
            put(rx0 + 3, y, V_RGB[0])                         # cast shadow on cliff

    # 3. Pale subterranean root rungs every 8px (y in 18, 26, 34, 42 [period 32!], 50, 58)
    for ry0 in (18, 26, 34, 42, 50, 58):
        for x in range(7, 25):
            if x in (7, 8, 9, 10, 21, 22, 23, 24):
                # Forged-iron collar & root lashing around rail
                if x in (8, 21):
                    put(x, ry0 - 1, R_RGB[3])
                    put(x, ry0, R_RGB[5])       # hammered iron rivet pin
                    put(x, ry0 + 1, R_RGB[0])
                elif x in (9, 22):
                    put(x, ry0 - 1, R_RGB[2])
                    put(x, ry0, T_RGB[1])       # root end-grain protruding through iron collar
                    put(x, ry0 + 1, V_RGB[3])
                elif x in (7, 24):
                    put(x, ry0, T_RGB[1] if x == 7 else T_RGB[0])
                    put(x, ry0 + 1, V_RGB[1])
            else:
                # Pale ghostly subterranean root rung (x = 11..20) with subtle knot & cliff drop-shadow
                knot = (x == 15 and ((ry0 - 18) % 16 == 0)) or (x == 17 and ((ry0 - 18) % 16 == 8))
                put(x, ry0 - 1, V_RGB[1])
                put(x, ry0, T_RGB[2] if not knot else T_RGB[1])
                put(x, ry0 + 1, T_RGB[1] if (x < 18 and not knot) else T_RGB[0])
                put(x, ry0 + 2, V_RGB[0])

    return rgba


def render_vine_piece() -> np.ndarray:
    """Render vine.png (16x64 RGBA): twisting bioluminescent cyan-tipped abyssal root vine.

    Zones (sheerPaint.ts contract):
      - y = 0..15:  Gnarled root-and-moss anchor knot clutching fungal cliff rim
      - y = 16..47: Exact 32px vertically periodic twisting abyssal root stalk + cyan spore-tipped tendrils
      - y = 48..63: Tapered hanging root tendril ending in a soft glowing cyan spore bud
    """
    W, H = 16, 64
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    def put(x: int, y: int, c: tuple[int, int, int]) -> None:
        if 0 <= x < W and 0 <= y < H:
            rgba[y, x, :3] = c
            rgba[y, x, 3] = 255

    # 1. Top fungal-rim gnarled root anchor knot (y = 5..15)
    for y in range(6, 16):
        cx = 7 + int(round(math.sin((y - 16) * 2.0 * math.pi / 16.0) * 1.4))
        if y == 6:
            put(cx, y, S_RGB[3])
            put(cx + 1, y, S_RGB[2])
        elif y <= 9:
            put(cx - 1, y, T_RGB[1])
            put(cx, y, T_RGB[2] if y == 7 else T_RGB[1])
            put(cx + 1, y, T_RGB[0])
            put(cx + 2, y, V_RGB[1])
        else:
            put(cx - 1, y, V_RGB[2])
            put(cx, y, T_RGB[2] if y % 2 == 0 else T_RGB[1])
            put(cx + 1, y, T_RGB[0])
            put(cx + 2, y, V_RGB[0])

    # Small cyan-tipped rootlets near top knot
    for dx, dy, c in (
        (-3, 11, A_RGB[2]), (-2, 10, T_RGB[2]), (-2, 11, T_RGB[1]), (-1, 12, T_RGB[0]),
        (2, 11, T_RGB[1]), (3, 12, A_RGB[2]), (2, 12, T_RGB[0]), (3, 13, V_RGB[1]),
    ):
        put(7 + dx, dy, c)

    # 2. Seamless 32px periodic twisting abyssal root stalk (y = 16..47) + tapered glowing tip (y = 48..62)
    for y in range(16, 63):
        phase = ((y - 16) % 32) * (2.0 * math.pi / 16.0)
        cx = 7 + int(round(math.sin(phase) * 1.5))

        if y >= 57:
            if y <= 59:
                put(cx, y, T_RGB[1] if y == 57 else T_RGB[0])
                put(cx + 1, y, V_RGB[1])
            elif y == 60:
                put(cx, y, A_RGB[2])
                put(cx + 1, y, A_RGB[0])
            elif y == 61:
                put(cx, y, A_RGB[3])  # glowing cyan-tipped hanging root droplet!
                put(cx + 1, y, A_RGB[1])
            else:
                put(cx, y, A_RGB[1])
            continue

        # Twisting gnarled subterranean root body + abyssal shadow
        twist_hl = ((y - 16) % 4) < 2
        put(cx - 1, y, V_RGB[1])
        put(cx, y, T_RGB[2] if twist_hl else T_RGB[1])
        put(cx + 1, y, T_RGB[1] if twist_hl else T_RGB[0])
        put(cx + 2, y, V_RGB[0])

        # Knotted root joints every 8px (period-32 aligned!)
        py32 = (y - 16) % 32
        if py32 in (4, 5, 12, 13, 20, 21, 28, 29) and y < 55:
            is_top = (py32 % 8 == 4)
            put(cx - 1, y, T_RGB[1] if is_top else T_RGB[0])
            put(cx, y, T_RGB[2] if is_top else T_RGB[1])
            put(cx + 1, y, T_RGB[0])
            put(cx + 2, y, V_RGB[0])

        # Alternating curling root offshoots tipped with bioluminescent cyan brightbloom buds!
        if py32 in (1, 9, 17, 25) and y < 54:
            side = -1 if (py32 in (1, 17)) else 1
            if side < 0:
                put(cx - 2, y, T_RGB[2])
                put(cx - 3, y, T_RGB[1])
                put(cx - 2, y + 1, T_RGB[0])
                put(cx - 3, y + 1, A_RGB[1])
                put(cx - 4, y + 1, A_RGB[3])  # glowing cyan tip!
                put(cx - 4, y + 2, A_RGB[1])
                put(cx - 3, y + 2, V_RGB[1])
            else:
                put(cx + 2, y, T_RGB[1])
                put(cx + 3, y, T_RGB[0])
                put(cx + 2, y + 1, T_RGB[0])
                put(cx + 3, y + 1, A_RGB[1])
                put(cx + 4, y + 1, A_RGB[3])  # glowing cyan tip!
                put(cx + 4, y + 2, A_RGB[0])
                put(cx + 3, y + 2, V_RGB[1])

    return rgba


def render_bridge_piece() -> np.ndarray:
    """Render bridge.png (80x48 RGBA): dark gnarled subterranean root-and-slate suspension bridge.

    Exact sheerPaint.ts coordinates:
      - x = 0..31:  Left root-bound slate mooring pylons (x=6..11) + left root cable & slate deck span
      - x = 32..47: Center 16px horizontally repeating gnarled root-cable & carved slate deck
      - x = 48..79: Right span + right root-bound slate mooring pylons (x=68..73)
      - y = 18..37: Walkable subterranean root-lashed slate deck (20px tall)
    """
    W, H = 80, 48
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    def put(x: int, y: int, c: tuple[int, int, int]) -> None:
        if 0 <= x < W and 0 <= y < H:
            rgba[y, x, :3] = c
            rgba[y, x, 3] = 255

    def root_catenary_y(x: int, base_y: float) -> int:
        # Exact mod-16 periodicity across x=24..55 so x=32..47 tiles seamlessly!
        if x < 24:
            t = (24 - x) / 14.0
            return int(round(base_y - min(1.3, max(0.0, t)) * 3.2))
        elif x > 55:
            t = (x - 55) / 14.0
            return int(round(base_y - min(1.3, max(0.0, t)) * 3.2))
        else:
            return int(round(base_y + 0.50 * math.cos(2.0 * math.pi * (x - 32) / 16.0)))

    # 1. Back braided gnarled subterranean root suspension cable (y ~ 7..10) & vertical root-tendril hangers
    for x in range(10, 70):
        cy = root_catenary_y(x, 9.0)
        braid = ((x % 4) in (1, 2))
        put(x, cy - 1, T_RGB[2] if braid else T_RGB[1])
        put(x, cy, T_RGB[1] if braid else T_RGB[0])
        put(x, cy + 1, V_RGB[2] if braid else T_RGB[0])
        if braid:
            put(x, cy + 2, V_RGB[1])

        # Vertical twisted root hanger cords every 8px (x % 8 == 3 -> divides 16!)
        if 14 <= x <= 65 and (x % 8 == 3):
            for sy in range(cy + 2, 18):
                put(x, sy, T_RGB[2] if sy % 3 == 0 else T_RGB[1])
                put(x + 1, sy, T_RGB[0])

    # 2. Walkable gnarled root-and-slate bridge deck (y = 18..37, x = 8..71)
    # Center x=32..47 repeats 4 carved slate planks of 4px each (4 * 4 = 16px exact repeat!)
    for x in range(8, 72):
        on_plateau = (x < 13) or (x > 66)
        slab_idx = x // 4
        px_in_slab = x % 4  # 0=narrow chasm gap/cross-root, 1=lit slate edge, 2=slate slab face, 3=shaded slate edge

        # Thick gnarled subterranean root stringer beams along north (y=18..20) & south (y=35..37) deck edges
        braid_top = ((x % 4) in (1, 2))
        put(x, 18, T_RGB[2] if braid_top else T_RGB[1])
        put(x, 19, T_RGB[1] if braid_top else T_RGB[0])
        put(x, 20, V_RGB[2])

        put(x, 35, T_RGB[2] if braid_top else T_RGB[1])
        put(x, 36, T_RGB[0])
        put(x, 37, V_RGB[2])
        put(x, 38, V_RGB[1])
        put(x, 39, V_RGB[0] if (x % 4 != 0) else V_RGB[1])

        if px_in_slab == 0 and not on_plateau:
            # Narrow 1px gap between root-lashed slate slats, held by pale subterranean under-roots at y=24,31
            for y in range(21, 35):
                if y in (24, 31):
                    put(x, y, T_RGB[1])  # under-deck braided root tie
                elif y in (21, 25, 32, 34):
                    put(x, y, V_RGB[1])
            continue

        for y in range(21, 35):
            gr = hash2(slab_idx % 4, y // 2, 9307)
            is_center_walk = (24 <= y <= 31)
            is_lashing = (y in (21, 34)) and px_in_slab == 2

            if is_lashing:
                col = T_RGB[2]  # pale root cord lashing slate slab to root side-beam
            elif px_in_slab == 1:
                col = R_RGB[5] if (is_center_walk and gr > 0.48) else R_RGB[4]
            elif px_in_slab == 2:
                if is_center_walk:
                    col = R_RGB[4] if ((y + slab_idx) % 3 == 0 or gr > 0.50) else R_RGB[3]
                else:
                    col = R_RGB[3] if gr > 0.36 else R_RGB[2]
            else:
                col = R_RGB[2] if (is_center_walk and gr > 0.44) else R_RGB[1]

            put(x, y, col)

    # 3. Foreground braided subterranean root suspension cable (y ~ 29..32) & front root stanchions
    for x in range(10, 70):
        fy = root_catenary_y(x, 31.2)
        braid = ((x % 4) in (1, 2))
        put(x, fy - 1, T_RGB[2])
        put(x, fy, T_RGB[1] if braid else T_RGB[0])
        put(x, fy + 1, V_RGB[2])
        put(x, fy + 2, V_RGB[0])  # cast shadow onto slate deck
        if 14 <= x <= 65 and (x % 8 == 7):
            for sy in range(fy + 1, 36):
                put(x, sy, T_RGB[2] if sy == 35 else T_RGB[1])
                put(x + 1, sy, V_RGB[1])

    # 4. Gnarled root-wrapped carved slate mooring pylons at both chasm rims (with soft cyan spore bulbs!)
    #    Back pylons (y=3..20) & Front pylons (y=26..45) at x=6..11 (left) and x=68..73 (right)
    for px0 in (6, 68):
        for py0, py1 in ((3, 20), (26, 45)):
            for y in range(py0, py1 + 1):
                for dx in range(6):
                    x = px0 + dx
                    if dx in (0, 5) and y == py0:
                        continue
                    if y == py0:
                        col = S_RGB[3] if dx <= 2 else S_RGB[1]  # mossy fungal cap atop mooring post
                    elif y == py0 + 1:
                        col = R_RGB[4] if dx <= 2 else R_RGB[2]
                    elif y in (py0 + 3, py0 + 4) and dx in (2, 3):
                        # Soft bioluminescent cyan brightbloom lantern bulb cradled in root pylon!
                        col = A_RGB[3] if (y == py0 + 3 and dx == 2) else (A_RGB[2] if dx == 2 else A_RGB[1])
                    elif y in (py0 + 2, py0 + 5) and 1 <= dx <= 4:
                        col = T_RGB[0]
                    elif y in (py0 + 8, py0 + 9) and 1 <= dx <= 4:
                        # Gnarled pale subterranean root wrap mooring the suspension cable
                        col = T_RGB[2] if dx <= 2 else T_RGB[0]
                    elif y == py1:
                        col = V_RGB[1]
                    else:
                        if dx == 0:
                            col = V_RGB[2]
                        elif dx == 1:
                            col = R_RGB[3]
                        elif dx in (2, 3):
                            col = R_RGB[2] if dx == 2 else R_RGB[1]
                        elif dx == 4:
                            col = R_RGB[0]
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
    """Build a crisp 2x pixel-art contact sheet showcasing seamless 256px Depths slate walls + all 19 pieces."""
    CW, CH = 1004, 816
    sheet = Image.new("RGBA", (CW, CH), (12, 10, 22, 255))
    draw = ImageDraw.Draw(sheet)

    def paste_2x(arr: np.ndarray, x: int, y: int, label: str | None = None, checker: bool = True) -> None:
        h, w, _ = arr.shape
        w2, h2 = w * 2, h * 2
        if checker:
            chk = np.zeros((h2, w2, 4), dtype=np.uint8)
            yy, xx = np.indices((h2, w2))
            c_mask = ((xx // 8) + (yy // 8)) % 2 == 0
            chk[c_mask] = (30, 26, 48, 255)
            chk[~c_mask] = (20, 17, 34, 255)
            bg = Image.fromarray(chk, "RGBA")
            sheet.paste(bg, (x, y))
        im2 = Image.fromarray(arr, "RGBA").resize((w2, h2), Image.Resampling.NEAREST)
        sheet.paste(im2, (x, y), im2)
        draw.rectangle([x - 1, y - 1, x + w2, y + h2], outline=(83, 93, 122, 255), width=1)
        if label:
            draw.text((x, y - 13), label, fill=(160, 228, 234, 255))

    draw.text(
        (16, 10),
        "TotK Biome #8: THE DEPTHS - ABYSSAL SLATE, SPORES & GLOOM (sheer-depths) - 19-Piece Fable-DNA Kit (2x)",
        fill=(220, 230, 248, 255),
    )

    # Palette swatch bar
    sx = 16
    for ramp_name, ramp in [
        ("V", ABYSS_VOID),
        ("R", SLATE_ROCK),
        ("S", FUNGAL_CAP),
        ("A", SPORE_GLOW),
        ("G", GLOOM),
        ("T", ROOT_BARK),
    ]:
        draw.text((sx, 28), ramp_name, fill=(166, 176, 202, 255))
        sx += 12
        for c in ramp:
            rgb = hx(c)
            draw.rectangle([sx, 28, sx + 12, 40], fill=(*rgb, 255), outline=(12, 10, 22, 255))
            sx += 13
        sx += 10

    # Row 1: Seamless 256px Depths Wall + individual face-96-a, b, c
    pano_96 = np.concatenate(
        [pieces["face-96-a"], pieces["face-96-b"], pieces["face-96-c"], pieces["face-96-a"]], axis=1
    )
    paste_2x(pano_96, 16, 62, "Seamless 256px Depths Slate Wall: [face-96-a | face-96-b | face-96-c | face-96-a]", checker=False)
    paste_2x(pieces["face-96-a"], 552, 62, "face-96-a", checker=False)
    paste_2x(pieces["face-96-b"], 692, 62, "face-96-b", checker=False)
    paste_2x(pieces["face-96-c"], 832, 62, "face-96-c", checker=False)

    # Row 2: face-48 seamless strip + drop + falls (4-frame bioluminescent cascade)
    pano_48 = np.concatenate([pieces["face-48-a"], pieces["face-48-b"], pieces["face-48-a"]], axis=1)
    paste_2x(pano_48, 16, 276, "Seamless 1-Tier Depths Ledge: [face-48-a | face-48-b | face-48-a]", checker=False)
    paste_2x(pieces["drop"], 418, 276, "drop (64x48)")
    paste_2x(pieces["falls"], 568, 276, "falls (192x64 - 4-frame bioluminescent cascade)")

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
    paste_2x(pieces["vine"], 932, 428, "vine (root)")

    # Bottom row: root-and-slate bridge, extended bridge, rim, face-48-a, face-48-b
    paste_2x(pieces["bridge"], 16, 706, "bridge (80x48 root+slate)")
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

    # 1. face-96-a, face-96-b, face-96-c (64x96 opaque, mutually seamless, staggered spores & gloom crevices!)
    pieces["face-96-a"] = render_face_panel(
        64, 96, build_columns_96_a(),
        spore_specs=[(22, 26, 7), (41, 51, 7)],
        gloom_specs=[(44, 48, 10, 1)],
        variant=0, seed=8101,
    )
    pieces["face-96-b"] = render_face_panel(
        64, 96, build_columns_96_b(),
        spore_specs=[(31, 53, 8)],
        gloom_specs=[(42, 36, 9, 1), (19, 71, 7, 0)],
        variant=1, seed=8211,
    )
    pieces["face-96-c"] = render_face_panel(
        64, 96, build_columns_96_c(),
        spore_specs=[(23, 30, 7), (43, 60, 6)],
        gloom_specs=[(21, 54, 10, 1)],
        variant=2, seed=8327,
    )

    # 2. face-48-a, face-48-b (64x48 opaque, mutually seamless!)
    pieces["face-48-a"] = render_face_panel(
        64, 48, build_columns_48_a(),
        spore_specs=[(23, 27, 7)],
        gloom_specs=[(43, 27, 8, 1)],
        variant=0, seed=8409,
    )
    pieces["face-48-b"] = render_face_panel(
        64, 48, build_columns_48_b(),
        spore_specs=[(42, 28, 7)],
        gloom_specs=[(20, 26, 8, 1)],
        variant=1, seed=8517,
    )

    # 3. lobe.png (64x96 RGBA) & lobe-96.png (64x128 RGBA) — strictly transparent top plateau cap!
    pieces["lobe"] = render_lobe_piece(H=96, rock_span=62, seed=8603)
    pieces["lobe-96"] = render_lobe_piece(H=128, rock_span=96, seed=8721)

    # 4. corner.png (64x96 RGBA), side.png (32x96 RGBA), rim.png (48x16 RGBA), drop.png (64x48 RGBA)
    pieces["corner"] = render_corner_piece(seed=8801)
    pieces["side"] = render_side_piece(pieces["face-96-a"], seed=8847)
    pieces["rim"] = render_rim_piece(seed=8879)
    pieces["drop"] = render_drop_piece(seed=8909)

    # 5. stairs-1.png (32x80 opaque) & stairs-2.png (32x160 opaque)
    pieces["stairs-1"] = render_depths_stairs(80, pieces["face-96-a"], seed=8951)
    pieces["stairs-2"] = render_depths_stairs(160, pieces["face-96-b"], seed=8993)

    # 6. falls.png (192x64 RGBA — 4-frame bioluminescent cyan-teal & lavender-aqua mineral cascade)
    pieces["falls"] = render_falls_piece(seed=9027)

    # 7. cave-upper.png (32x32 RGBA) & cave-lower.png (32x48 RGBA)
    cave_up, cave_lo = render_cave_pieces(seed=9063)
    pieces["cave-upper"] = cave_up
    pieces["cave-lower"] = cave_lo

    # 8. ladder.png (32x64 RGBA), vine.png (16x64 RGBA), bridge.png (80x48 RGBA)
    pieces["ladder"] = render_ladder_piece()
    pieces["vine"] = render_vine_piece()
    pieces["bridge"] = render_bridge_piece()

    # Save all 19 PNGs & verify strict Fable-DNA metrics
    print(f"=== Depths Sheer Cliff 19-Piece Kit Gate ({OUT_DIR.relative_to(ROOT)}) ===")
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

    # Verify falls.png y=16..47 frame 0 top-5 color ramp matches A0..A4 for sheerPaint.ts fallsRamp()
    f0_body = pieces["falls"][16:48, 0:48]
    op_f0 = f0_body[f0_body[:, :, 3] == 255][:, :3]
    vals, counts = np.unique(op_f0.reshape(-1, 3), axis=0, return_counts=True)
    top5 = [tuple(int(v) for v in vals[i]) for i in np.argsort(-counts)[:5]]
    expected_a = set(A_RGB)
    if set(top5) != expected_a:
        print(f"  [WARN] fallsRamp top-5 {top5} != A0..A4 {A_RGB}")

    # Save ramps.json (11-step dark-to-light abyssal slate rock ramp V + R)
    rock_ramp = ABYSS_VOID + SLATE_ROCK
    ramps_doc = {
        "style": "sheer-depths",
        "rock": rock_ramp,
        "ramps": {
            "rock": rock_ramp,
            "dark": ABYSS_VOID,
            "slate": SLATE_ROCK,
            "fungal": FUNGAL_CAP,
            "spore": SPORE_GLOW,
            "gloom": GLOOM,
            "root": ROOT_BARK,
        },
    }
    ramps_path = BIOME_DIR / "ramps.json"
    ramps_path.write_text(json.dumps(ramps_doc, indent=2) + "\n", encoding="utf-8")
    print(f"  [SAVE] {ramps_path.relative_to(ROOT)} (rock={len(rock_ramp)} steps)")

    # Save 2x contact sheet
    sheet_path = OUT_DIR / "depths_kit_2x.png"
    build_contact_sheet_2x(pieces, sheet_path)
    print(f"  [SAVE] {sheet_path.relative_to(ROOT)}")

    if not all_ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
