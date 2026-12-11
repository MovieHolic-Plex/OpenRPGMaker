#!/usr/bin/env python3
"""100% Original Fable-DNA 64x96 Monumental Sheer Cliff 19-Piece Kit — BoTW Biome #2: Eldin Volcanic Basalt & Magma Cliffs (`sheer-eldin`).

Authors all 19 sheer terrain PNGs from scratch in `tiledata/fable-dna-eldin/sheer/`,
plus `tiledata/fable-dna-eldin/ramps.json` and a 2x contact sheet `eldin_kit_2x.png`.

Strictly locked to the 27-color Eldin Fable-DNA palette:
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
BIOME_DIR = ROOT / "tiledata" / "fable-dna-eldin"
OUT_DIR = BIOME_DIR / "sheer"

# ---------------------------------------------------------------------------
# STRICT LOCKED ELDIN FABLE-DNA PALETTE (27 colors, #000000 forbidden)
# ---------------------------------------------------------------------------
VOID_INK = [
    "#0e0a12",  # V0 deepest obsidian-violet tectonic void (luma ~11.0)
    "#181220",  # V1 deep crevice / overhang cast shadow (luma ~19.4)
    "#241b2c",  # V2 volcanic core fissure shadow (luma ~28.6)
    "#34293d",  # V3 dark obsidian-plum penumbra (luma ~41.6)
]
BASALT = [
    "#38303f",  # R0 dark undercut volcanic basalt
    "#483f4f",  # R1 shaded obsidian-basalt cleavage plane
    "#5a5061",  # R2 cool-slate volcanic basalt body
    "#6d6272",  # R3 mid fractured basalt facet
    "#817584",  # R4 sunlit angular basalt plane
    "#968a96",  # R5 upper volcanic terrace bevel
    "#afa4ad",  # R6 crisp sky-lit basalt arris / crown highlight
]
ASH_CAP = [
    "#433c48",  # S0 shaded volcanic ash caprock underside
    "#58505d",  # S1 compacted ash caprock bevel
    "#6f6673",  # S2 mid volcanic ash-tuff cornice
    "#887e8a",  # S3 sunlit compacted volcanic ash plateau lip
    "#a399a3",  # S4 bright wind-packed volcanic ash brow highlight
]
MAGMA = [
    "#6e1d18",  # M0 deep cooling magma crust / heated crevice rim
    "#a8321c",  # M1 dark crimson smoldering magma
    "#d85824",  # M2 rich molten vermilion lava flow
    "#f08832",  # M3 glowing orange molten magma stream
    "#f8be4c",  # M4 golden-amber magma core
    "#fff098",  # M5 incandescent yellow-white lava crest
]
GORON_IRON = [
    "#2c242e",  # T0 dark forged iron shadow / soot-blackened steel
    "#463b45",  # T1 shaded hammered iron / dark carved basalt tread
    "#645760",  # T2 mid Goron forged iron plate / carved basalt
    "#85777e",  # T3 lit forged iron bevel / chiseled stair nosing
    "#a89b9f",  # T4 specular hammered iron rivet / ridge gleam
]

ALL_HEX = VOID_INK + BASALT + ASH_CAP + MAGMA + GORON_IRON


def hx(c: str) -> tuple[int, int, int]:
    c = c.lstrip("#")
    return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16))


V_RGB = [hx(c) for c in VOID_INK]
R_RGB = [hx(c) for c in BASALT]
S_RGB = [hx(c) for c in ASH_CAP]
M_RGB = [hx(c) for c in MAGMA]
T_RGB = [hx(c) for c in GORON_IRON]
ROCK11_RGB = V_RGB + R_RGB  # 11-step dark-to-light volcanic basalt ramp
PALETTE_SET = {hx(c) for c in ALL_HEX}


# ---------------------------------------------------------------------------
# DETERMINISTIC NOISE & ANGULAR FRACTURE PRIMITIVES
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
    """2D value noise periodic in x with period `period_x`."""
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
    """Fold smooth [0,1] value noise into crisp angular ridge/fracture kinks in [-0.5, 0.5]."""
    return abs(v - 0.5) * 2.0 - 0.5


def wrap_dx(x: float, cx: float, w: int = 64) -> float:
    d = (x - cx) % w
    if d > w * 0.5:
        d -= w
    return d


# ---------------------------------------------------------------------------
# MONUMENTAL VOLCANIC BASALT CRAG & FRACTURED OBSIDIAN SLAB MODEL
# ---------------------------------------------------------------------------
@dataclass
class BasaltCrag:
    cx: float                # center x in [0, 64)
    cy: float                # center y
    rx: float                # half-width (total width 2*rx ~ 18..32px: massive angular chunks!)
    ry: float                # half-height (total height 2*ry ~ 16..34px)
    z: float                 # protrusion / overhang priority
    tilt: float              # angular volcanic terrace tilt (-0.28..0.28)
    shear: float             # diagonal obsidian fracture shear (-0.34..0.34)
    ridge_x: float           # primary chiseled vertical-diagonal arris (-0.26..0.24)
    ledge_y: float           # angular stepped volcanic top terrace (-0.52..-0.24)
    tone_bias: float = 0.0   # exposure brightness shift
    cavity: float = 0.0      # >0 creates fractured volcanic caldera/pocket hollow
    seam_shared: bool = False


def basalt_crag_field(
    x: int,
    y: int,
    crags: list[BasaltCrag],
    seed: int,
    period_x: int = 64,
    periodic: bool = True,
) -> tuple[int, float, float, float, int, float, float]:
    """Evaluate interlocking angular volcanic basalt crags & fractured obsidian slabs."""
    if periodic:
        d_seam = min(x, period_x - x)
        var_mix = smoothstep(2.5, 9.5, float(d_seam))

        # Angular ridge-folded tectonic fracture warp (crisp igneous doglegs, zero bubbly blobs!)
        swx = (
            (value_noise_periodic_x(x, y, period_x, 10.5, 8.0, 3101) - 0.5) * 3.1
            + ridge_fold(value_noise_periodic_x(x + y * 0.25, y, period_x, 6.4, 5.2, 3109)) * 1.65
        )
        swy = (
            (value_noise_periodic_x(x, y, period_x, 11.0, 7.5, 3119) - 0.5) * 2.6
            + ridge_fold(value_noise_periodic_x(x - y * 0.20, y, period_x, 6.4, 4.8, 3127)) * 1.45
        )

        vwx = (
            (value_noise_periodic_x(x, y, period_x, 10.5, 8.0, seed + 17) - 0.5) * 3.3
            + ridge_fold(value_noise_periodic_x(x + y * 0.25, y, period_x, 6.4, 5.2, seed + 41)) * 1.75
        )
        vwy = (
            (value_noise_periodic_x(x, y, period_x, 11.0, 7.5, seed + 29) - 0.5) * 2.8
            + ridge_fold(value_noise_periodic_x(x - y * 0.20, y, period_x, 6.4, 4.8, seed + 59)) * 1.50
        )

        wx = (1.0 - var_mix) * swx + var_mix * vwx
        wy = (1.0 - var_mix) * swy + var_mix * vwy
    else:
        d_seam = 999
        var_mix = 1.0
        wx = (
            (value_noise_2d(x, y, 10.2, 8.0, seed + 17) - 0.5) * 3.1
            + ridge_fold(value_noise_2d(x + y * 0.25, y, 6.2, 5.0, seed + 41)) * 1.65
        )
        wy = (
            (value_noise_2d(x, y, 10.8, 7.4, seed + 29) - 0.5) * 2.6
            + ridge_fold(value_noise_2d(x - y * 0.20, y, 6.2, 4.8, seed + 59)) * 1.40
        )

    best_i = 0
    best_s = -1e9
    sec_s = -1e9
    sec_i = 0

    for i, b in enumerate(crags):
        dx = wrap_dx(x + wx, b.cx, period_x) if periodic else ((x + wx) - b.cx)
        dy = (y + wy) - b.cy

        # Angular fractured basalt block coordinates with tectonic shear & stepped overhang taper
        taper = 1.0 + max(-0.22, min(0.24, -dy / max(7.0, b.ry) * 0.16))
        tx = (dx + dy * b.shear) / taper
        ty = dy + dx * (b.tilt * 0.48)
        nx = tx / b.rx
        ny = ty / (b.ry * (0.88 if ty < 0 else 1.06))

        # Sharp 7-plane crystalline basalt polyhedron norm (angular crag shoulders + diagonal cleavage!)
        p_top = -ny * 1.14 + abs(nx + 0.08) * 0.14
        p_bot = ny * 1.05 + abs(nx - 0.10) * 0.28
        p_west = -nx * 0.99 + max(0.0, ny) * 0.16
        p_east = nx * 0.97 + max(0.0, -ny) * 0.12
        p_diag1 = abs(nx * 0.72 + ny * 0.73) * 1.02
        p_diag2 = abs(nx * 0.67 - ny * 0.77) * 1.01
        p_chamfer = (-ny * 0.80 + abs(nx) * 0.62)
        poly_d = max(p_top, p_bot, p_west, p_east, p_diag1, p_diag2, p_chamfer)
        l2_d = math.sqrt(nx * nx + ny * ny)
        dist = 0.92 * poly_d + 0.08 * l2_d

        score = (1.0 - dist) * 14.8 + b.z * 1.65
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

    # Crystalline volcanic basalt surface brushwork (broad 4-8px diagonal-angular facets, zero 1px noise!)
    if periodic:
        s_gr1 = value_noise_periodic_x(x + y * 0.35, y * 0.95, period_x, 5.4, 3.8, 3163)
        s_gr2 = value_noise_periodic_x(x - y * 0.28, y * 1.05, period_x, 9.2, 5.5, 3181)
        s_pit = value_noise_periodic_x(x, y, period_x, 3.2, 2.8, 3191)

        v_gr1 = value_noise_periodic_x(x + y * 0.35, y * 0.95, period_x, 5.4, 3.8, seed + 107)
        v_gr2 = value_noise_periodic_x(x - y * 0.28, y * 1.05, period_x, 9.2, 5.5, seed + 139)
        v_pit = value_noise_periodic_x(x, y, period_x, 3.2, 2.8, seed + 167)

        gr1 = (1.0 - var_mix) * s_gr1 + var_mix * v_gr1
        gr2 = (1.0 - var_mix) * s_gr2 + var_mix * v_gr2
        pit = (1.0 - var_mix) * s_pit + var_mix * v_pit
    else:
        gr1 = value_noise_2d(x + y * 0.35, y * 0.95, 5.4, 3.8, seed + 107)
        gr2 = value_noise_2d(x - y * 0.28, y * 1.05, 9.2, 5.5, seed + 139)
        pit = value_noise_2d(x, y, 3.2, 2.8, seed + 167)

    grain = (gr1 - 0.5) * 1.05 + (gr2 - 0.5) * 0.85
    micro = (pit - 0.5) * 0.52
    return best_i, best_s, sec_s, margin, sec_i, grain, micro


def build_shared_seam_crags_96() -> list[BasaltCrag]:
    """4 monumental seam-straddling Eldin volcanic basalt crags shared across face-96-a/b/c!"""
    return [
        # Upper seam angular basalt shoulder (x=52..0..13, 25px wide)
        BasaltCrag(cx=1.0,  cy=18.5, rx=12.4, ry=9.2,  z=1.26, tilt=0.14,  shear=-0.18, ridge_x=-0.10, ledge_y=-0.42, seam_shared=True),
        # Upper-mid jutting obsidian-basalt crag prow (cx=62.5, 25px wide)
        BasaltCrag(cx=62.5, cy=38.0, rx=12.8, ry=11.4, z=1.40, tilt=-0.16, shear=0.22,  ridge_x=-0.14, ledge_y=-0.44, seam_shared=True),
        # Lower-mid heavy terraced volcanic ledge (cx=1.5, 26px wide)
        BasaltCrag(cx=1.5,  cy=59.5, rx=13.0, ry=10.8, z=1.30, tilt=0.10,  shear=-0.16, ridge_x=-0.08, ledge_y=-0.43, seam_shared=True),
        # Grounded base volcanic buttress plunging into y=82..95 obsidian-violet foot shade
        BasaltCrag(cx=62.0, cy=81.5, rx=12.6, ry=15.0, z=1.16, tilt=-0.12, shear=0.18,  ridge_x=-0.12, ledge_y=-0.44, seam_shared=True),
    ]


def build_crags_96_a() -> list[BasaltCrag]:
    """face-96-a: Towering diagonal obsidian fault monolith on left-center + stepped volcanic crag terrace right."""
    return build_shared_seam_crags_96() + [
        # Broad angular upper-left basalt crag + tucked right sub-caprock slab
        BasaltCrag(cx=22.5, cy=18.0, rx=13.6, ry=9.0,  z=1.34, tilt=-0.12, shear=0.18,  ridge_x=-0.12, ledge_y=-0.44, tone_bias=0.16),
        BasaltCrag(cx=46.5, cy=19.5, rx=12.2, ry=9.8,  z=1.14, tilt=0.18,  shear=-0.20, ridge_x=-0.08, ledge_y=-0.40),
        # Massive 28px-wide diagonal volcanic basalt monolith (cx=23.5, cy=40.5, ry=15.8 -> spans y=25..56!)
        BasaltCrag(cx=23.5, cy=40.5, rx=14.2, ry=15.8, z=1.56, tilt=-0.18, shear=0.24,  ridge_x=-0.06, ledge_y=-0.46, tone_bias=0.22),
        # Recessed tectonic fracture pocket on mid-right (hosts a deep smoldering magma hairline!)
        BasaltCrag(cx=46.0, cy=38.5, rx=11.6, ry=11.0, z=0.98, tilt=0.16,  shear=-0.22, ridge_x=-0.14, ledge_y=-0.36, cavity=0.45),
        # Broad terraced volcanic stone ledge on lower-right (29px wide!) + sturdy left crag step
        BasaltCrag(cx=41.5, cy=60.5, rx=14.6, ry=11.4, z=1.46, tilt=0.08,  shear=-0.15, ridge_x=-0.12, ledge_y=-0.45, tone_bias=0.16),
        BasaltCrag(cx=19.0, cy=64.0, rx=11.4, ry=10.2, z=1.16, tilt=-0.14, shear=0.16,  ridge_x=-0.10, ledge_y=-0.42),
        # Grounded volcanic root buttresses
        BasaltCrag(cx=21.0, cy=81.5, rx=13.2, ry=14.6, z=1.22, tilt=0.10,  shear=0.16,  ridge_x=-0.12, ledge_y=-0.44),
        BasaltCrag(cx=43.5, cy=81.0, rx=13.4, ry=15.0, z=1.30, tilt=-0.10, shear=-0.18, ridge_x=-0.14, ledge_y=-0.45),
    ]


def build_crags_96_b() -> list[BasaltCrag]:
    """face-96-b: Overhanging central volcanic caldera shelf + massive interlocking obsidian crag wedges."""
    return build_shared_seam_crags_96() + [
        # Recessed upper-left ash pocket + massive 30px-wide upper-center/right overhanging basalt crag!
        BasaltCrag(cx=18.5, cy=18.5, rx=11.2, ry=8.8,  z=1.08, tilt=0.16,  shear=-0.18, ridge_x=-0.10, ledge_y=-0.38),
        BasaltCrag(cx=41.0, cy=22.5, rx=15.0, ry=12.8, z=1.52, tilt=0.12,  shear=0.22,  ridge_x=-0.10, ledge_y=-0.47, tone_bias=0.24),
        # Interlocking fractured obsidian wedge on mid-left (27px wide) + mid-center tectonic cleft
        BasaltCrag(cx=21.5, cy=41.0, rx=13.6, ry=12.6, z=1.44, tilt=-0.16, shear=-0.22, ridge_x=-0.08, ledge_y=-0.45, tone_bias=0.16),
        BasaltCrag(cx=45.5, cy=45.0, rx=11.8, ry=10.4, z=1.02, tilt=-0.14, shear=0.20,  ridge_x=-0.12, ledge_y=-0.38, cavity=0.48),
        # Monumental 31px-wide terraced volcanic basalt shelf across lower-center (cx=31.0, cy=63.0)
        BasaltCrag(cx=31.0, cy=63.0, rx=15.6, ry=11.2, z=1.48, tilt=-0.07, shear=0.14,  ridge_x=-0.12, ledge_y=-0.46, tone_bias=0.18),
        # Grounded Death Mountain foot crags
        BasaltCrag(cx=23.5, cy=82.0, rx=13.8, ry=14.4, z=1.24, tilt=-0.10, shear=0.18,  ridge_x=-0.14, ledge_y=-0.45),
        BasaltCrag(cx=46.5, cy=81.0, rx=11.8, ry=15.2, z=1.14, tilt=0.12,  shear=-0.16, ridge_x=-0.10, ledge_y=-0.43),
    ]


def build_crags_96_c() -> list[BasaltCrag]:
    """face-96-c: Bold stepped volcanic ridge stepping NW-to-SE + towering east obsidian buttress."""
    return build_shared_seam_crags_96() + [
        # Bold jutting upper-left volcanic crag table (29px wide!) + upper-right fractured shoulder
        BasaltCrag(cx=24.0, cy=21.0, rx=14.6, ry=11.8, z=1.50, tilt=-0.14, shear=-0.20, ridge_x=-0.10, ledge_y=-0.46, tone_bias=0.24),
        BasaltCrag(cx=47.5, cy=18.5, rx=11.4, ry=9.0,  z=1.12, tilt=0.15,  shear=0.18,  ridge_x=-0.12, ledge_y=-0.40),
        # Deep mid-left tectonic fissure chamber + towering right-center angular basalt crag (y=28..61!)
        BasaltCrag(cx=19.5, cy=43.5, rx=11.8, ry=10.6, z=1.00, tilt=0.18,  shear=0.22,  ridge_x=-0.08, ledge_y=-0.36, cavity=0.50),
        BasaltCrag(cx=42.5, cy=44.5, rx=14.4, ry=15.6, z=1.54, tilt=0.14,  shear=-0.24, ridge_x=-0.10, ledge_y=-0.47, tone_bias=0.20),
        # Lower-left jutting basalt terrace (27px wide) + lower-right obsidian step
        BasaltCrag(cx=23.5, cy=63.5, rx=13.8, ry=10.8, z=1.42, tilt=-0.10, shear=0.16,  ridge_x=-0.12, ledge_y=-0.45, tone_bias=0.14),
        BasaltCrag(cx=48.0, cy=65.5, rx=10.8, ry=10.2, z=1.16, tilt=0.12,  shear=-0.16, ridge_x=-0.10, ledge_y=-0.42),
        # Grounded base pillars
        BasaltCrag(cx=19.5, cy=82.0, rx=12.6, ry=14.2, z=1.20, tilt=0.09,  shear=-0.16, ridge_x=-0.12, ledge_y=-0.44),
        BasaltCrag(cx=42.5, cy=81.5, rx=13.8, ry=14.8, z=1.28, tilt=-0.09, shear=0.18,  ridge_x=-0.14, ledge_y=-0.45),
    ]


def build_shared_seam_crags_48() -> list[BasaltCrag]:
    """Seam-straddling volcanic basalt crags for 1-tier 64x48 bluffs (face-48-a/b)."""
    return [
        BasaltCrag(cx=1.0,  cy=17.5, rx=12.6, ry=8.8,  z=1.28, tilt=0.12,  shear=-0.18, ridge_x=-0.10, ledge_y=-0.43, seam_shared=True),
        BasaltCrag(cx=62.5, cy=36.0, rx=12.8, ry=12.8, z=1.18, tilt=-0.12, shear=0.18,  ridge_x=-0.14, ledge_y=-0.44, seam_shared=True),
    ]


def build_crags_48_a() -> list[BasaltCrag]:
    return build_shared_seam_crags_48() + [
        BasaltCrag(cx=23.5, cy=19.0, rx=14.4, ry=9.6,  z=1.44, tilt=-0.12, shear=0.20,  ridge_x=-0.12, ledge_y=-0.46, tone_bias=0.20),
        BasaltCrag(cx=47.0, cy=18.0, rx=11.6, ry=8.8,  z=1.12, tilt=0.16,  shear=-0.18, ridge_x=-0.10, ledge_y=-0.40),
        BasaltCrag(cx=19.0, cy=36.5, rx=12.4, ry=12.4, z=1.20, tilt=0.10,  shear=-0.16, ridge_x=-0.12, ledge_y=-0.44),
        BasaltCrag(cx=41.0, cy=35.5, rx=14.2, ry=13.2, z=1.36, tilt=-0.10, shear=0.18,  ridge_x=-0.14, ledge_y=-0.45, tone_bias=0.12),
    ]


def build_crags_48_b() -> list[BasaltCrag]:
    return build_shared_seam_crags_48() + [
        BasaltCrag(cx=19.5, cy=18.0, rx=11.8, ry=8.8,  z=1.08, tilt=0.16,  shear=-0.20, ridge_x=-0.10, ledge_y=-0.38, cavity=0.38),
        BasaltCrag(cx=42.5, cy=19.5, rx=14.8, ry=10.0, z=1.48, tilt=0.10,  shear=0.20,  ridge_x=-0.12, ledge_y=-0.46, tone_bias=0.22),
        BasaltCrag(cx=26.5, cy=36.0, rx=14.6, ry=12.8, z=1.38, tilt=-0.12, shear=-0.18, ridge_x=-0.14, ledge_y=-0.45, tone_bias=0.14),
        BasaltCrag(cx=48.5, cy=37.0, rx=10.6, ry=12.2, z=1.10, tilt=0.12,  shear=0.16,  ridge_x=-0.10, ledge_y=-0.42),
    ]


# ---------------------------------------------------------------------------
# COMPACTED VOLCANIC ASH & FRACTURED BASALT CAPROCK LIP (y=0..11)
# ---------------------------------------------------------------------------
# Broad 15-23px wide angular volcanic ash/basalt caprock blocks (NO 1-2px comb teeth!)
CAP_BLOCKS_A = [
    (-7, 11, 8.2, 1),   # seam-spanning ash/basalt cornice (matches 57..75 mod 64)
    (9,  26, 7.1, 0),   # broad compacted volcanic ash shelf
    (24, 43, 8.9, 2),   # jutting angular basalt caprock overhang
    (41, 59, 7.4, 0),   # right ash-tuff shelf
    (57, 75, 8.2, 1),   # seam partner
]

CAP_BLOCKS_B = [
    (-7, 11, 8.2, 1),   # identical seam!
    (9,  24, 8.7, 2),   # jutting left-center volcanic cornice
    (22, 40, 7.0, 0),   # wind-swept ash caldera notch
    (38, 59, 8.5, 1),   # broad right basalt caprock block
    (57, 75, 8.2, 1),   # identical seam!
]

CAP_BLOCKS_C = [
    (-7, 11, 8.2, 1),   # identical seam!
    (9,  28, 7.5, 0),   # wide compacted volcanic ash rim
    (26, 45, 8.8, 2),   # heavy overhanging basalt caprock lintel
    (43, 59, 7.1, 0),   # tucked right ash shelf
    (57, 75, 8.2, 1),   # identical seam!
]


def eval_ash_caprock_lip(x: int, variant: int, seed: int, max_lip: float = 8.9) -> tuple[int, float, int]:
    """Evaluate broad angular volcanic ash/basalt caprock lip along x."""
    blocks = CAP_BLOCKS_A if variant == 0 else (CAP_BLOCKS_B if variant == 1 else CAP_BLOCKS_C)
    xm = x % 64
    best_d = -1e9
    best_u = 0.5
    best_idx = 0

    for idx, (x0, x1, depth, prio) in enumerate(blocks):
        d_scaled = min(max_lip, depth)
        for xt in (xm, xm + 64, xm - 64):
            if x0 <= xt <= x1:
                u = (xt - x0) / max(1.0, float(x1 - x0))
                # Angular chamfered basalt cornice profile (crisp 45° corner bevels, flat chiseled bottom)
                bevel = min(1.0, min(u * 4.6, (1.0 - u) * 5.0))
                d = 5.4 + (d_scaled - 5.4) * bevel + prio * 0.08
                if d > best_d:
                    best_d = d
                    best_u = u
                    best_idx = idx

    d_seam = min(xm, 64 - xm)
    j_seed = 3313 if d_seam < 10 else seed
    # 3-4px wide angular basalt fracture step along caprock underside (never 1px barcode teeth!)
    step_chip = (hash2((xm // 4) % 16, best_idx, j_seed) - 0.5) * 1.1
    lip_y = int(round(max(5.0, min(max_lip, best_d + step_chip))))
    return lip_y, best_u, best_idx


def paint_ash_caprock_lip(
    img: np.ndarray, variant: int, seed: int, max_lip: float = 8.9
) -> None:
    """Paint compacted volcanic ash plateau lip (S0..S4) + chiseled basalt rim + 2-3px V0..V2 overhang shadow."""
    H, W, _ = img.shape
    lips = [eval_ash_caprock_lip(x, variant=variant, seed=seed, max_lip=max_lip) for x in range(W)]

    for x in range(W):
        lip_y, u, c_idx = lips[x]
        lip_rt = lips[(x + 1) % W][0]
        idx_rt = lips[(x + 1) % W][2]
        idx_lt = lips[(x - 1) % W][2]

        d_seam = min(x, 64 - x)
        s_seed = 3407 if d_seam < 10 else (seed + 311)
        ash_drift = value_noise_periodic_x(
            x, 1.0, 64, 13.0, 4.0, 3433 if d_seam < 10 else (seed + 421)
        )
        tuff_facet = value_noise_periodic_x(
            x, 4.2, 64, 5.5, 2.8, 3449 if d_seam < 10 else (seed + 439)
        )

        for y in range(0, lip_y + 1):
            cl_n = hash2((x // 3) % 22, y, s_seed)
            if y <= 2:
                # Compacted volcanic ash plateau top transition (S2..S4, broad calm drifts!)
                lit = ash_drift * 0.62 + (1.0 - abs(u - 0.34)) * 0.28 + (cl_n - 0.5) * 0.22
                if y == 0:
                    col = S_RGB[4] if lit > 0.58 else (S_RGB[3] if lit > 0.32 else S_RGB[2])
                elif y == 1:
                    col = S_RGB[4] if (lit > 0.52 and u < 0.66) else (S_RGB[3] if lit > 0.28 else S_RGB[2])
                else:
                    # Sharp sky-lit volcanic ash/basalt brow arris
                    col = S_RGB[4] if (u < 0.56 and lit > 0.34) else (S_RGB[3] if u < 0.78 else S_RGB[2])
            elif y == lip_y:
                # Chiseled undercut bottom edge of the basalt-ash caprock block
                if u > 0.72 or lip_rt < lip_y:
                    col = V_RGB[3] if cl_n < 0.45 else R_RGB[0]
                else:
                    col = S_RGB[0] if cl_n > 0.35 else R_RGB[0]
            elif y == lip_y - 1:
                if (idx_rt != c_idx and u > 0.76) or u > 0.84:
                    col = S_RGB[0]
                elif u < 0.52 and tuff_facet > 0.44:
                    col = S_RGB[2] if cl_n > 0.42 else S_RGB[1]
                else:
                    col = S_RGB[1] if cl_n > 0.40 else S_RGB[0]
            else:
                # Angular fractured vertical front of the volcanic ash-tuff cornice (y = 3 .. lip_y-2)
                joint_seam = (idx_rt != c_idx and u > 0.80) or (idx_lt != c_idx and u < 0.08 and y >= 4)
                if joint_seam:
                    col = S_RGB[0] if y <= 4 else V_RGB[3]
                elif y == 3 and u < 0.64:
                    col = S_RGB[4] if tuff_facet > 0.54 else S_RGB[3]
                elif u < 0.52:
                    col = S_RGB[3] if (tuff_facet > 0.48 and y <= 5) else S_RGB[2]
                elif u < 0.78:
                    col = S_RGB[2] if tuff_facet > 0.50 else S_RGB[1]
                else:
                    col = S_RGB[1] if y <= 4 else S_RGB[0]

            img[y, x] = col

        # Deep 2-3px obsidian-violet overhang cast shadow onto upper volcanic basalt crags!
        if lip_y + 1 < H:
            img[lip_y + 1, x] = V_RGB[0] if (u > 0.36 or lip_y >= 8) else V_RGB[1]
        if lip_y + 2 < H:
            img[lip_y + 2, x] = V_RGB[1] if u > 0.30 else V_RGB[2]
        if lip_y + 3 < H and (lip_y >= 8 or u > 0.46):
            img[lip_y + 3, x] = V_RGB[2] if u > 0.58 else V_RGB[3]


# ---------------------------------------------------------------------------
# SUBTLE SMOLDERING MAGMA HAIRLINE VEINS IN DEEP TECTONIC CREVICES
# ---------------------------------------------------------------------------
def paint_magma_crevice_vein(
    img: np.ndarray,
    b_idx: np.ndarray,
    b_margin: np.ndarray,
    cx: int,
    cy: int,
    span_x: int,
    hot_level: int,
    seed: int,
) -> None:
    """Tuck a restrained, smoldering magma hairline vein deep inside an existing dark tectonic crevice.

    Follows the actual boundary between two massive basalt crags around `(cx, cy)` so the glowing
    ember seam looks genuinely recessed inside the fractured volcanic rock (never pasted on flat rock
    and never neon garish!).
    """
    H, W, _ = img.shape
    half = span_x // 2
    dark_crevice_set = {V_RGB[0], V_RGB[1], V_RGB[2], V_RGB[3], R_RGB[0]}

    # Trace the actual tectonic crevice y along x in [cx - half .. cx + half]
    path: list[tuple[int, int]] = []
    cur_y = cy
    for i, dx in enumerate(range(-half, span_x - half)):
        px = (cx + dx) % W
        best_y = cur_y
        best_m = 999.0
        y_lo = max(13, cur_y - 3 if i > 0 else cy - 6)
        y_hi = min(H - 12, cur_y + 4 if i > 0 else cy + 7)
        for py in range(y_lo, y_hi):
            m = float(b_margin[py, px])
            # Prefer true crag boundaries with dark shadow pixels
            boundary_bonus = -0.65 if (b_idx[py, px] != b_idx[py - 1, px] or b_idx[py, px] != b_idx[py, (px + 1) % W]) else 0.0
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
        # Taper smoothly from deep cooling crust (M0) at tips to smoldering ember core at center
        heat = math.sin(u * math.pi)
        flicker = (hash2(px, py, seed) - 0.5) * 0.16
        h_val = (heat * (0.72 if hot_level == 0 else (0.90 if hot_level == 1 else 1.04))) + flicker

        if h_val < 0.30:
            core_col = M_RGB[0]
        elif h_val < 0.56:
            core_col = M_RGB[1]
        elif h_val < 0.78:
            core_col = M_RGB[2]
        elif h_val < 0.95 or hot_level <= 1:
            core_col = M_RGB[3]
        else:
            core_col = M_RGB[4]  # rare tiny golden ember pinpoint at deepest center!

        img[py, px] = core_col

        # Warm dark-crimson heated basalt lip (M0/M1) ONLY on adjacent dark crevice pixels
        for ny_off in (-1, 1):
            ny = py + ny_off
            if 12 <= ny < H - 10:
                cur_c = tuple(int(v) for v in img[ny, px])
                if cur_c in dark_crevice_set:
                    if heat > 0.74 and ny_off == -1 and hot_level >= 2:
                        img[ny, px] = M_RGB[1]
                    elif heat > 0.32 and hot_level >= 1:
                        img[ny, px] = M_RGB[0]


# ---------------------------------------------------------------------------
# CORE VOLCANIC BASALT & OBSIDIAN SHADING ENGINE
# ---------------------------------------------------------------------------
def shade_basalt_pixel(
    x: int,
    y: int,
    W: int,
    H: int,
    crags: list[BasaltCrag],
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
    """Compute locked 11-step (V0..V3 + R0..R6) Eldin volcanic basalt color at (x, y)."""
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
        toe_s = foot_start + 1.5 * math.sin(2.0 * math.pi * x / W * 2.0 + 0.5)
        toe_v = foot_start - 0.3 + 1.9 * math.cos(2.0 * math.pi * x / W * 3.0 + seed * 0.1)
        toe_y = (1.0 - var_mix) * toe_s + var_mix * toe_v
    else:
        toe_y = foot_start + 1.5 * math.sin(x * 0.22 + seed * 0.1)
    base_depth = max(0.0, (y - toe_y) / max(1.0, foot_span))

    # Bold 2-3px deep obsidian-violet tectonic crevices & sharp crag undercuts
    fissure_thresh = 1.00
    if dy > 0.24:
        fissure_thresh = 1.42
    elif dx > 0.36:
        fissure_thresh = 1.22

    if margin < fissure_thresh:
        if margin < 0.46 or base_depth > 0.52:
            return V_RGB[0] if (margin < 0.22 or base_depth > 0.74) else V_RGB[1]
        elif margin < 0.82:
            return V_RGB[1] if (dy > -0.05 or base_depth > 0.26) else V_RGB[2]
        else:
            return V_RGB[2] if (dy > 0.12 or dx > 0.22 or base_depth > 0.16) else V_RGB[3]

    # Overhang cast shadow from upper basalt crag onto lower fractured block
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
        return V_RGB[0] if base_depth > 0.40 else V_RGB[1]
    if overhang_shadow == 2:
        return V_RGB[1] if (dx > 0.18 or base_depth > 0.30) else V_RGB[2]
    if overhang_shadow == 1 and base_depth < 0.45:
        return V_RGB[2] if dx > 0.32 else (V_RGB[3] if dx > 0.05 else R_RGB[0])

    # Angular multi-planar igneous basalt facets (NO sinusoidal horizontal sandstone waves!)
    # Piecewise-linear angular arris lines:
    aris_kink = abs(dy + 0.10) * 0.22 - 0.08
    ridge_line = b.ridge_x - dy * b.shear * 0.55 + aris_kink
    east_cleave = ridge_line + 0.44 - max(0.0, dy) * 0.12
    ledge_line = b.ledge_y - dx * b.tilt * 0.45 + abs(dx - ridge_line) * 0.14

    # Discrete stepped conchoidal / obsidian cleavage planes inside massive crags
    diag_coord = dx * 0.85 + dy * 1.15 + b.shear * 0.8
    step_facet = 0.0
    if b.ry >= 10.2:
        # Sharp planar step scarp cutting diagonally across large volcanic blocks
        scarp = dy - 0.04 + dx * (0.28 if b.shear >= 0 else -0.28)
        if -0.08 < scarp < 0.01 and -0.62 < dx < 0.54:
            step_facet = -1.35  # sharp dark obsidian fracture step riser
        elif 0.01 <= scarp < 0.14 and -0.60 < dx < 0.50:
            step_facet = 0.92   # crisp sky-lit lower sub-terrace plane
        elif diag_coord > 0.42:
            step_facet = -0.45  # secondary tilted lower-right planar facet
        elif diag_coord < -0.35:
            step_facet = 0.35   # upper-left sky-facing basalt plane

    if dy < ledge_line:
        # Sky-lit angular volcanic terrace shelf (#afa4ad / #968a96 / #817584)
        shelf_t = (ledge_line - dy) / max(0.18, abs(ledge_line + 0.95))
        shade = 5.15 + shelf_t * 1.30 - max(0.0, dx - 0.18) * 1.45
    elif dx < ridge_line:
        # Sunlit NW planar basalt face (#968a96 -> #817584 -> #6d6272 -> #5a5061)
        plane_u = (ridge_line - dx) / max(0.35, ridge_line + 1.0)
        shade = 4.35 - (dy - ledge_line) * 1.42 - plane_u * 0.42 + step_facet
    elif dx < east_cleave:
        # Central-east cleaved obsidian-basalt facet (#6d6272 -> #5a5061 -> #483f4f)
        mid_t = (dx - ridge_line) / max(0.25, east_cleave - ridge_line)
        shade = 3.25 - mid_t * 1.15 - max(0.0, dy - ledge_line) * 1.30 + step_facet * 0.75
    else:
        # Deeply shaded SE steep basalt flank (#483f4f -> #38303f -> #34293d -> #241b2c)
        flank_t = (dx - east_cleave) / max(0.28, 1.0 - east_cleave)
        shade = 1.85 - flank_t * 1.65 - max(0.0, dy) * 1.35 + step_facet * 0.50

    # Recessed tectonic caldera/fracture pocket hollow
    if b.cavity > 0.1:
        cav_d = max(abs(dx * 1.10), abs((dy - 0.04) * 1.25))  # angular diamond/polygonal pocket
        if cav_d < 0.68:
            shade -= b.cavity * (1.0 - cav_d / 0.68) * 2.65

    # Razor-crisp sky-lit basalt arris along the primary chiseled fracture ridge!
    if abs(dx - ridge_line) < 0.09 and ledge_line <= dy < 0.44 and base_depth < 0.16 and b.cavity < 0.2:
        shade += 0.85

    shade += b.tone_bias * 1.22 + global_bias + grain * 0.96 + micro * 0.42

    # Crisp angular rim highlights & deep bottom/east undercuts
    if protruding_ledge and dy < -0.26:
        shade = max(shade, 5.40 + global_bias + grain * 0.55 + micro * 0.25)
    if bi_lt1 != bi and margin < 2.0 and dx < -0.06 and base_depth < 0.20:
        shade += 0.68
    if (bi_dn1 != bi or bi_dn2 != bi) and dy > 0.32:
        shade = min(shade, 0.82 + global_bias * 0.45 + grain * 0.38)
    if bi_rt1 != bi and margin < 1.9 and dx > 0.20:
        shade = min(shade, 1.02 + global_bias * 0.45 + grain * 0.32)

    # Grounded volcanic foot plunging into deep obsidian-violet (#241b2c -> #181220 -> #0e0a12)
    if base_depth > 0.0:
        shade = shade * max(0.0, 1.0 - base_depth * 0.90) - base_depth * 4.55

    if shade < -1.02:
        return V_RGB[0]
    elif shade < -0.38:
        return V_RGB[1]
    elif shade < 0.10:
        return V_RGB[2]
    elif shade < 0.54:
        return V_RGB[3]
    else:
        ri = int(round(max(0.0, min(6.0, shade - 0.48))))
        return R_RGB[ri]


def render_face_panel(
    W: int,
    H: int,
    crags: list[BasaltCrag],
    magma_specs: list[tuple[int, int, int, int]],
    variant: int,
    seed: int,
) -> np.ndarray:
    """Render an opaque 64x96 or 64x48 horizontally seamless Eldin volcanic basalt cliff face."""
    rgba = np.zeros((H, W, 4), dtype=np.uint8)
    rgb = np.zeros((H, W, 3), dtype=np.uint8)

    b_idx = np.zeros((H, W), dtype=np.int32)
    b_margin = np.zeros((H, W), dtype=np.float32)
    b_grain = np.zeros((H, W), dtype=np.float32)
    b_micro = np.zeros((H, W), dtype=np.float32)

    for y in range(H):
        for x in range(W):
            bi, _, _, margin, _, gr, mc = basalt_crag_field(
                x, y, crags, seed, period_x=W, periodic=True
            )
            b_idx[y, x] = bi
            b_margin[y, x] = margin
            b_grain[y, x] = gr
            b_micro[y, x] = mc

    foot_start = 83.0 if H == 96 else 37.6
    foot_span = 11.4 if H == 96 else 9.5

    for y in range(H):
        for x in range(W):
            rgb[y, x] = shade_basalt_pixel(
                x, y, W, H, crags, b_idx, b_margin, b_grain, b_micro,
                foot_start=foot_start, foot_span=foot_span, seed=seed, periodic=True,
            )

    paint_ash_caprock_lip(rgb, variant=variant, seed=seed, max_lip=8.9 if H == 96 else 7.6)

    for idx, (mx, my, mw, hot) in enumerate(magma_specs):
        paint_magma_crevice_vein(rgb, b_idx, b_margin, mx, my, mw, hot, seed + idx * 61)

    rgba[:, :, :3] = rgb
    rgba[:, :, 3] = 255
    return rgba


# ---------------------------------------------------------------------------
# LOBE (64x96 RGBA) & LOBE-96 (64x128 RGBA) — TRANSPARENT TOP PLATEAU CAP!
# ---------------------------------------------------------------------------
def render_lobe_piece(H: int, rock_span: int, seed: int) -> np.ndarray:
    """Render lobe.png (64x96, rock_span=62) or lobe-96.png (64x128, rock_span=96).

    CRITICAL ENGINE CONTRACT:
      - Semi-circular top plateau cap ABOVE the curved ash/basalt rim line `rim_top[x]`
        is strictly TRANSPARENT (alpha = 0) so `sheerPaint.ts` `lobeEdge()` detects
        the exact top pixel of the volcanic basalt cliff start!
      - Left half x=0..31 is sunlit west-facing basalt bluff; right half x=32..63 is
        darker curving east obsidian flank.
      - Center seams around x=22..41 carry deep dark tectonic crevices (`luma < 46`)
        so `lobeAt` weaves invisibly into adjacent face-96 / face-48 panels.
    """
    W = 64
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    # Curved volcanic promontory rim line: outer wings high at y=5..6, curving down to y=25 at center
    rim_top: list[int] = []
    for x in range(W):
        nx = (x - 31.5) / 31.5
        arc = math.sqrt(max(0.0, 1.0 - nx * nx * 0.92))
        chip = (hash2(x // 4, 9, seed) - 0.5) * 1.2
        ry = int(round(5.0 + 20.0 * arc + chip))
        rim_top.append(max(4, min(26, ry)))

    # Staggered interlocking angular basalt crags wrapping around the volcanic headland
    crags: list[BasaltCrag] = []
    n_tiers = 4 if rock_span <= 66 else 5
    for tier in range(n_tiers):
        ty_base = 22.0 + tier * (rock_span / float(n_tiers))
        if tier % 2 == 0:
            crags.extend([
                BasaltCrag(cx=12.5, cy=ty_base - 3.0, rx=14.0, ry=10.0, z=1.36, tilt=-0.20, shear=0.20,  ridge_x=0.04,  ledge_y=-0.44, tone_bias=0.22),
                BasaltCrag(cx=32.0, cy=ty_base + 2.0, rx=14.8, ry=10.8, z=1.48, tilt=0.04,  shear=-0.16, ridge_x=-0.12, ledge_y=-0.45, tone_bias=0.06),
                BasaltCrag(cx=51.5, cy=ty_base - 3.0, rx=14.0, ry=10.0, z=1.20, tilt=0.22,  shear=-0.24, ridge_x=-0.26, ledge_y=-0.40, tone_bias=-0.28),
            ])
        else:
            crags.extend([
                BasaltCrag(cx=7.5,  cy=ty_base - 4.5, rx=10.5, ry=9.4,  z=1.24, tilt=-0.24, shear=0.22,  ridge_x=0.06,  ledge_y=-0.43, tone_bias=0.24),
                BasaltCrag(cx=23.5, cy=ty_base + 1.0, rx=13.5, ry=10.4, z=1.46, tilt=-0.08, shear=0.18,  ridge_x=-0.08, ledge_y=-0.45, tone_bias=0.16),
                BasaltCrag(cx=41.5, cy=ty_base + 1.5, rx=13.5, ry=10.4, z=1.36, tilt=0.10,  shear=-0.18, ridge_x=-0.20, ledge_y=-0.43, tone_bias=-0.14),
                BasaltCrag(cx=56.5, cy=ty_base - 4.5, rx=10.5, ry=9.4,  z=1.14, tilt=0.24,  shear=-0.24, ridge_x=-0.28, ledge_y=-0.38, tone_bias=-0.32),
            ])

    b_idx = np.zeros((H, W), dtype=np.int32)
    b_margin = np.zeros((H, W), dtype=np.float32)
    b_grain = np.zeros((H, W), dtype=np.float32)
    b_micro = np.zeros((H, W), dtype=np.float32)

    for y in range(H):
        for x in range(W):
            bi, _, _, margin, _, gr, mc = basalt_crag_field(
                x, y, crags, seed, period_x=W, periodic=False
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

        turn_bias = -1.15 * nx - 0.38 * max(0.0, nx)
        lip_h = 6 if abs(nx) < 0.80 else 5

        for y in range(y0, y1):
            rel_y = y - y0
            foot_d = max(0.0, (rel_y - (rock_span - 13.5)) / 12.5)

            if rel_y < lip_h:
                cl = hash2(x // 3, rel_y, seed + 97)
                if rel_y == 0:
                    col = S_RGB[4] if nx < 0.15 else (S_RGB[3] if nx < 0.55 else S_RGB[2])
                elif rel_y <= 2:
                    if nx < -0.15:
                        col = S_RGB[4] if cl > 0.42 else S_RGB[3]
                    elif nx < 0.35:
                        col = S_RGB[3] if cl > 0.45 else S_RGB[2]
                    else:
                        col = S_RGB[2] if cl > 0.48 else S_RGB[1]
                elif rel_y < lip_h - 1:
                    col = S_RGB[2] if nx < 0.0 else (S_RGB[1] if nx < 0.45 else S_RGB[0])
                else:
                    col = S_RGB[0] if nx < 0.25 else R_RGB[0]
            elif rel_y < lip_h + 2:
                col = V_RGB[0] if (rel_y == lip_h or nx > 0.12) else V_RGB[1]
            else:
                col = shade_basalt_pixel(
                    x, y, W, H, crags, b_idx, b_margin, b_grain, b_micro,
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

    # One subtle smoldering magma hairline tucked deep inside a central-right crevice on lobe-96
    if rock_span >= 90:
        rgb_view = rgba[:, :, :3].copy()
        paint_magma_crevice_vein(rgb_view, b_idx, b_margin, 35, 72, 9, 1, seed + 333)
        op_mask = rgba[:, :, 3] == 255
        rgba[:, :, :3][op_mask] = rgb_view[op_mask]

    return rgba


# ---------------------------------------------------------------------------
# CORNER (64x96 RGBA) — 45° ANGULAR VOLCANIC BASALT BLUFF CORNER
# ---------------------------------------------------------------------------
def render_corner_piece(seed: int = 2503) -> np.ndarray:
    """Render corner.png (64x96 RGBA): monumental 45° angular volcanic basalt corner prow."""
    W, H = 64, 96
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    crags = [
        # Upper tier: broad sunlit west basalt shelf wrapping around x=34 onto shaded east obsidian face
        BasaltCrag(cx=20.0, cy=21.5, rx=17.4, ry=10.0, z=1.48, tilt=-0.22, shear=0.22,  ridge_x=0.34,  ledge_y=-0.45, tone_bias=0.22),
        BasaltCrag(cx=48.0, cy=19.5, rx=15.0, ry=9.4,  z=1.22, tilt=0.26,  shear=-0.24, ridge_x=-0.26, ledge_y=-0.40, tone_bias=-0.28),
        # Upper-mid tier: massive angular central corner prow crag overlapping x=21..47
        BasaltCrag(cx=13.5, cy=41.0, rx=13.0, ry=10.8, z=1.34, tilt=-0.24, shear=0.20,  ridge_x=0.12,  ledge_y=-0.44, tone_bias=0.24),
        BasaltCrag(cx=34.0, cy=42.5, rx=14.8, ry=12.0, z=1.58, tilt=0.06,  shear=-0.16, ridge_x=-0.08, ledge_y=-0.46, tone_bias=0.10),
        BasaltCrag(cx=53.5, cy=40.0, rx=11.5, ry=10.4, z=1.16, tilt=0.28,  shear=-0.26, ridge_x=-0.28, ledge_y=-0.38, tone_bias=-0.34),
        # Lower-mid tier: wide sunlit west-prow volcanic terrace jutting to x=37 + shaded east step
        BasaltCrag(cx=22.0, cy=63.0, rx=16.8, ry=11.0, z=1.50, tilt=-0.18, shear=0.18,  ridge_x=0.30,  ledge_y=-0.45, tone_bias=0.18),
        BasaltCrag(cx=47.5, cy=61.5, rx=15.2, ry=10.8, z=1.26, tilt=0.24,  shear=-0.22, ridge_x=-0.26, ledge_y=-0.40, tone_bias=-0.30),
        # Grounded base corner buttresses
        BasaltCrag(cx=18.5, cy=82.5, rx=14.5, ry=13.5, z=1.24, tilt=-0.16, shear=0.16,  ridge_x=0.10,  ledge_y=-0.44),
        BasaltCrag(cx=35.5, cy=83.5, rx=13.4, ry=13.8, z=1.38, tilt=0.05,  shear=-0.14, ridge_x=-0.08, ledge_y=-0.45),
        BasaltCrag(cx=51.0, cy=81.0, rx=12.5, ry=13.0, z=1.12, tilt=0.22,  shear=-0.22, ridge_x=-0.26, ledge_y=-0.38, tone_bias=-0.34),
    ]

    b_idx = np.zeros((H, W), dtype=np.int32)
    b_margin = np.zeros((H, W), dtype=np.float32)
    b_grain = np.zeros((H, W), dtype=np.float32)
    b_micro = np.zeros((H, W), dtype=np.float32)

    for y in range(H):
        for x in range(W):
            bi, _, _, margin, _, gr, mc = basalt_crag_field(
                x, y, crags, seed, period_x=W, periodic=False
            )
            b_idx[y, x] = bi
            b_margin[y, x] = margin
            b_grain[y, x] = gr
            b_micro[y, x] = mc

    for x in range(W):
        dx_c = abs(x - 31.5)
        chamfer = max(0.0, dx_c - 5.0) * 0.47
        step_chip = int(round((hash2(x // 4, 15, seed) - 0.5) * 1.3))
        y_top = max(3, int(round(16.5 - chamfer)) + step_chip)
        y_bot = min(H, int(round(95.0 - chamfer * 0.82)) + step_chip)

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
                    col = S_RGB[0] if not is_east else R_RGB[0]
            elif rel_y < 8:
                col = V_RGB[0] if (rel_y == 6 or is_east) else V_RGB[1]
            else:
                col = shade_basalt_pixel(
                    x, y, W, H, crags, b_idx, b_margin, b_grain, b_micro,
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
def render_side_piece(face_ref: np.ndarray, seed: int = 2609) -> np.ndarray:
    """Render side.png (32x96 RGBA): x=0..15 sunlit west basalt flank, x=16..31 shaded east flank."""
    W, H = 32, 96
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    rock_index = {c: i for i, c in enumerate(ROCK11_RGB)}
    ash_index = {c: i for i, c in enumerate(S_RGB)}

    def shift_col(c: tuple[int, int, int], step: int) -> tuple[int, int, int]:
        if c in M_RGB:
            # Replace any magma seam pixel with dark basalt/crevice on narrow side strips
            return V_RGB[2] if step < 0 else R_RGB[1]
        if c in rock_index:
            return ROCK11_RGB[max(0, min(len(ROCK11_RGB) - 1, rock_index[c] + step))]
        if c in ash_index:
            return S_RGB[max(0, min(len(S_RGB) - 1, ash_index[c] + (1 if step > 0 else -1 if step < 0 else 0)))]
        return c

    for y in range(H):
        w_jut = 0 if (int(value_noise_2d(1.0, y, 4.0, 8.0, seed) * 10) >= 3) else 1
        e_jut = 0 if (int(value_noise_2d(29.0, y, 4.0, 8.0, seed + 37) * 10) >= 3) else 1

        # West sunlit basalt flank (x = w_jut .. 15)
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

        # East shaded obsidian flank (x = 16 .. 31 - e_jut)
        for x in range(16, 32 - e_jut):
            src_x = (36 + (x - 16)) % 64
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
# RIM (48x16 RGBA) — 0..15 NORTH, 16..31 WEST, 32..47 EAST VOLCANIC ASH/CRAG RIM
# ---------------------------------------------------------------------------
def render_rim_piece(seed: int = 2711) -> np.ndarray:
    """Render rim.png (48x16 RGBA) matching sheerPaint.ts exact edge distance lookups!"""
    W, H = 48, 16
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    # 1) North volcanic ash/crag rim (x=0..15, y=dn where y=0 is outer north cliff edge, fading inward)
    for x in range(16):
        wave = value_noise_periodic_x(x, 1.0, 16, 4.5, 4.0, seed)
        reach = 5 + int(round(wave * 2.2))  # 5..7px deep
        for y in range(reach):
            if y == 0:
                col = S_RGB[0] if wave < 0.38 else S_RGB[1]
            elif y == 1:
                col = S_RGB[4] if wave > 0.36 else S_RGB[3]
            elif y == 2:
                col = S_RGB[3] if wave > 0.44 else S_RGB[2]
            elif y == 3:
                col = S_RGB[2] if ((x // 2) % 3 != 0) else S_RGB[1]
            else:
                if hash2(x // 2, y, seed + 13) < 0.34 and y == reach - 1:
                    continue
                col = S_RGB[1] if y == 4 else S_RGB[2]
            rgba[y, x, :3] = col
            rgba[y, x, 3] = 255

    # 2) West sunlit basalt/ash rim (x=16..31, dx=x-16=dw where dx=0 is outer west edge)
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

    # 3) East shaded obsidian/ash rim (x=32..47, de=47-x where x=47 is outer east edge)
    for y in range(16):
        wave = value_noise_periodic_x(y, 3.0, 16, 4.5, 4.0, seed + 61)
        reach = 5 + int(round(wave * 2.2))
        for de in range(reach):
            x = 47 - de
            if de == 0:
                col = V_RGB[3] if wave < 0.45 else R_RGB[0]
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
# DROP (64x48 RGBA) — VOLCANIC CHASM UNDERSIDE FADING TO #0e0a12 & ALPHA 0
# ---------------------------------------------------------------------------
def render_drop_piece(seed: int = 2803) -> np.ndarray:
    """Render drop.png (64x48 RGBA): jagged basalt chasm underside fading into #0e0a12 & transparent bottom."""
    W, H = 64, 48
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    for x in range(W):
        # Angular periodic volcanic basalt crag roots plunging into the caldera abyss
        rib1 = math.sin(2.0 * math.pi * x / 64.0 * 3.0 + 0.3)
        rib2 = math.cos(2.0 * math.pi * x / 64.0 * 6.0 + 0.9)
        nw = ridge_fold(value_noise_periodic_x(x, 6.0, 64, 5.5, 6.0, seed))
        max_y = int(round(35.5 + 6.5 * rib1 + 3.0 * rib2 + nw * 5.5))
        max_y = max(25, min(47, max_y))

        for y in range(max_y):
            t = y / float(max(1, max_y))
            gn = value_noise_periodic_x(x, y, 64, 4.5, 5.5, seed + 23)
            score = (1.0 - t) * 3.25 + rib1 * 0.45 + (gn - 0.5) * 0.85

            if y >= max_y - 3 and hash2(x // 2, y, seed + 41) < 0.36:
                continue

            if score > 2.50 and y < 11:
                col = R_RGB[0] if gn > 0.46 else V_RGB[3]
            elif score > 1.78 and y < 19:
                col = V_RGB[3] if gn > 0.50 else V_RGB[2]
            elif score > 1.06 and y < 28:
                col = V_RGB[2] if gn > 0.42 else V_RGB[1]
            elif y < 24 and score > 0.76:
                col = V_RGB[1]
            else:
                col = V_RGB[0]  # #0e0a12 deepest obsidian-violet abyss

            rgba[y, x, :3] = col
            rgba[y, x, 3] = 255

    return rgba


# ---------------------------------------------------------------------------
# STAIRS-1 (32x80 OPAQUE) & STAIRS-2 (32x160 OPAQUE) — GORON BASALT & IRON STAIRCASE
# ---------------------------------------------------------------------------
def render_goron_stairs(H: int, face_ref: np.ndarray, seed: int = 2909) -> np.ndarray:
    """Render stairs-1.png (32x80 opaque) or stairs-2.png (32x160 opaque).

    Heavy Goron carved basalt & iron-bolted mountain staircase with:
      - Outer volcanic basalt cliff shoulders (x=0..4, x=27..31) matching canyon crags
      - Heavy forged-iron & basalt cheek girders (x=5..7, x=24..26) with riveted iron plates
        and subtle warm ember-lit iron side lanterns/inlays at the threshold & mid-landing!
      - Massive chiseled basalt & iron-nosed treads (x=8..23)
    """
    W = 32
    rgba = np.zeros((H, W, 4), dtype=np.uint8)
    rgb = np.zeros((H, W, 3), dtype=np.uint8)

    # 1. Outer volcanic basalt cliff shoulders (mapped from face_ref, stripping any magma pixels near edge)
    for y in range(H):
        fy = int(round(y * 95.0 / max(1, H - 1))) if H == 80 else (
            y if y < 80 else 16 + ((y - 16) % 64) if y < H - 16 else 96 - (H - y)
        )
        fy = max(0, min(95, fy))
        for x in range(0, 6):
            c = tuple(int(v) for v in face_ref[fy, x, :3])
            rgb[y, x] = R_RGB[0] if c in M_RGB else c
        for x in range(26, 32):
            c = tuple(int(v) for v in face_ref[fy, 64 - (32 - x), :3])
            rgb[y, x] = R_RGB[0] if c in M_RGB else c

    # 2. Goron forged-iron & carved basalt cheek balustrades (x=5..7, x=24..26)
    for y in range(5, H):
        foot_dark = max(0.0, (y - (H - 12.0)) / 11.0)
        tier_mod = (y - 5) % 16

        # Deep rock-cut slot separating volcanic cliff wall from forged iron girder
        jut_l = 1 if (18 <= (y % 48) <= 29) else 0
        jut_r = 1 if (30 <= (y % 48) <= 41) else 0
        rgb[y, 4 + jut_l] = V_RGB[0] if foot_dark > 0.4 else V_RGB[1]
        rgb[y, 27 - jut_r] = V_RGB[0] if foot_dark > 0.4 else V_RGB[1]

        # Is this row adjacent to a landing ember lantern? (Top landing y=5..9, mid-landing y=74..85 on H=160, or bottom post)
        is_mid_lantern = (H == 160 and 76 <= y <= 79)
        is_low_lantern = (H == 80 and 38 <= y <= 40)

        # Left iron-strapped balustrade (x=5..7)
        for bx in (5, 6, 7):
            if bx <= 4 + jut_l:
                continue
            if (is_mid_lantern or is_low_lantern) and bx == 6:
                # Subtle warm ember-lit iron side lantern slit on landing balustrade!
                ly_off = (y - 76) if is_mid_lantern else (y - 38)
                col = M_RGB[4] if ly_off == 1 else (M_RGB[3] if ly_off == 0 else M_RGB[1])
            elif (is_mid_lantern or is_low_lantern) and bx in (5, 7):
                col = T_RGB[0]  # dark forged iron lantern housing frame
            elif tier_mod == 0:
                col = V_RGB[1]  # bolted girder joint seam
            elif tier_mod == 1:
                col = T_RGB[4] if bx == 6 else T_RGB[3]  # specular iron cap plate + rivet gleam
            elif tier_mod == 2:
                col = T_RGB[3] if bx == 5 else T_RGB[2]
            elif tier_mod == 8 and bx == 6 and y < H - 14:
                col = T_RGB[4]  # hammered iron bolt head
            else:
                col = T_RGB[2] if bx == 5 else (T_RGB[1] if bx == 6 else T_RGB[0])

            if foot_dark > 0.60:
                col = V_RGB[1] if foot_dark > 0.82 else V_RGB[2]
            elif foot_dark > 0.28 and col not in V_RGB:
                col = T_RGB[0]
            rgb[y, bx] = col

        # Right iron-strapped balustrade (x=24..26)
        for bx in (24, 25, 26):
            if bx >= 27 - jut_r:
                continue
            if (is_mid_lantern or is_low_lantern) and bx == 25:
                ly_off = (y - 76) if is_mid_lantern else (y - 38)
                col = M_RGB[3] if ly_off == 1 else (M_RGB[2] if ly_off == 0 else M_RGB[0])
            elif (is_mid_lantern or is_low_lantern) and bx in (24, 26):
                col = T_RGB[0]
            elif tier_mod == 0:
                col = V_RGB[1]
            elif tier_mod == 1:
                col = T_RGB[4] if bx == 24 else T_RGB[3]
            elif tier_mod == 2:
                col = T_RGB[3] if bx == 24 else T_RGB[2]
            elif tier_mod == 8 and bx == 25 and y < H - 14:
                col = T_RGB[3]  # shaded side iron bolt head
            else:
                col = T_RGB[2] if bx == 24 else (T_RGB[1] if bx == 25 else T_RGB[0])

            if foot_dark > 0.60:
                col = V_RGB[1] if foot_dark > 0.82 else V_RGB[2]
            elif foot_dark > 0.28 and col not in V_RGB:
                col = T_RGB[0]
            rgb[y, bx] = col

    # 3. Top volcanic ash & Goron iron-riveted threshold landing (y = 0..7, x = 5..26)
    for y in range(0, 8):
        for x in range(5, 27):
            if x in (5, 26) and y <= 4:
                rgb[y, x] = S_RGB[4] if y <= 1 else (S_RGB[2] if y <= 3 else V_RGB[2])
                continue
            if x in (6, 7, 24, 25) and y >= 2:
                # Forged iron top newel lantern posts with subtle glowing forge-ember core!
                if y == 2:
                    rgb[y, x] = T_RGB[4] if x in (6, 24) else T_RGB[3]
                elif y in (3, 4) and x in (6, 25):
                    rgb[y, x] = (M_RGB[4] if y == 3 else M_RGB[2]) if x == 6 else (M_RGB[3] if y == 3 else M_RGB[1])
                elif y in (3, 4):
                    rgb[y, x] = T_RGB[0]
                elif y == 5:
                    rgb[y, x] = T_RGB[2] if x in (6, 24) else T_RGB[1]
                else:
                    rgb[y, x] = T_RGB[0] if y == 6 else V_RGB[1]
                continue

            gr = hash2(x // 2, y, seed + 31)
            if y <= 1:
                col = S_RGB[4] if (9 <= x <= 22 and gr > 0.36) else S_RGB[3]
            elif y in (2, 3):
                if y == 3 and x in (11, 20):
                    col = T_RGB[4]  # iron threshold bolts
                else:
                    col = T_RGB[3] if (10 <= x <= 21 and gr > 0.35) else T_RGB[2]
            elif y == 4:
                col = T_RGB[4] if 10 <= x <= 21 else T_RGB[3]  # forged iron nosing bar
            elif y == 5:
                col = T_RGB[1] if 9 <= x <= 22 else T_RGB[0]
            elif y == 6:
                col = T_RGB[0]
            else:
                col = V_RGB[1] if x <= 9 else V_RGB[2]
            rgb[y, x] = col

    # 4. Heavy Goron carved basalt & iron-nosed treads (y = 8..H-1, x = 8..23, 6px per step)
    step_h = 6
    for y in range(8, H):
        foot_dark = max(0.0, (y - (H - 11.0)) / 10.5)

        # Mid-stair Goron forge-inlaid landing platform on stairs-2 (y = 74..85)!
        if H == 160 and 74 <= y <= 85:
            ly = y - 74
            for x in range(8, 24):
                gr = hash2(x // 2, ly, seed + 99)
                if ly == 0:
                    col = T_RGB[4] if 10 <= x <= 21 else T_RGB[3]
                elif ly <= 7:
                    # Subtle recessed iron forge-grate inlay with warm ember gleam at center of mid-landing!
                    if ly in (3, 4) and 12 <= x <= 19:
                        if x in (12, 15, 16, 19):
                            col = T_RGB[0]  # heavy iron grate bars
                        else:
                            col = M_RGB[3] if ly == 3 else M_RGB[1]  # warm ember glow beneath iron grate!
                    elif ly in (2, 5) and 11 <= x <= 20:
                        col = T_RGB[1] if ly == 2 else T_RGB[3]
                    elif x in (8, 23):
                        # Subtle warm lantern bounce at x=8,23 next to side lanterns (ly=2..5)
                        col = M_RGB[0] if (2 <= ly <= 4) else T_RGB[0]
                    elif x == 9:
                        col = T_RGB[1]
                    else:
                        col = T_RGB[3] if gr > 0.38 else T_RGB[2]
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
        has_joint = (step_idx % 2 == 1)
        joint_x = 13 + ((step_idx * 3) % 6)

        for x in range(8, 24):
            gr = hash2(x // 2, step_idx * 7 + ry, seed + 103)
            in_left_cast = (x == 8) or (x == 9 and ry >= 2)

            if ry == 0:
                # Forged iron nosing bar with bright rivet heads at x=10, 21!
                if x == 8:
                    col = T_RGB[1]
                elif x in (10, 21):
                    col = T_RGB[4]
                elif has_joint and x == joint_x:
                    col = T_RGB[2]
                elif 10 <= x <= 21:
                    col = T_RGB[4] if gr > 0.34 else T_RGB[3]
                else:
                    col = T_RGB[3] if gr > 0.42 else T_RGB[2]
            elif ry == 1:
                # Carved basalt tread top plane
                if x == 8:
                    col = T_RGB[0]
                elif x == 9:
                    col = T_RGB[1]
                elif has_joint and x == joint_x:
                    col = T_RGB[1]
                elif 10 <= x <= 21:
                    col = R_RGB[4] if gr > 0.44 else T_RGB[2]
                else:
                    col = T_RGB[2] if x < 23 else T_RGB[1]
            elif ry == 2:
                if in_left_cast or (has_joint and x == joint_x):
                    col = T_RGB[0]
                elif 10 <= x <= 21:
                    col = T_RGB[2] if gr > 0.38 else R_RGB[1]
                else:
                    col = T_RGB[1] if x < 23 else T_RGB[0]
            elif ry == 3:
                col = V_RGB[3] if x == 8 else (T_RGB[1] if (11 <= x <= 20 and gr > 0.54) else T_RGB[0])
            elif ry == 4:
                col = V_RGB[1] if (x <= 9 or x == 23 or gr < 0.34) else V_RGB[2]
            else:
                col = V_RGB[1] if (x <= 9 or x == 23) else (V_RGB[3] if gr > 0.40 else V_RGB[2])

            if foot_dark > 0.70:
                col = V_RGB[0] if (ry >= 4 or x in (8, 23)) else V_RGB[1]
            elif foot_dark > 0.36:
                if col in (T_RGB[4], T_RGB[3], R_RGB[4]):
                    col = T_RGB[1]
                elif col in (T_RGB[2], T_RGB[1], R_RGB[1]):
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
# FALLS (192x64 RGBA) — 4-FRAME MOLTEN LAVA CASCADE
# ---------------------------------------------------------------------------
def render_falls_piece(seed: int = 3011) -> np.ndarray:
    """Render falls.png (192x64 RGBA): 4 animated 48x64 frames of molten Eldin lava cascade.

    Exact sheerPaint.ts contracts:
      - x_local = 7..40: 34px lava column width
      - y = 0..15:  Glowing magma crest spilling over dark cooled slag lip
      - y = 16..47: 32px periodic flowing golden-orange-crimson lava streaks.
                    Top 5 most frequent colors in y=16..47 are M1..M5 so `fallsRamp()`
                    in `sheerPaint.ts` extracts `[M1, M2, M3, M4, M5]` in luma order!
      - y = 48..63: Bubbling magma plunge-pool splash & glowing lava billows (x_local=2..45)
    """
    W, H = 192, 64
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    for frame in range(4):
        ox = frame * 48
        phase_y = frame * 8  # exact 8px shift per frame over 32px vertical repeat!

        for lx in range(48):
            x = ox + lx

            # 1) Glowing Magma Crest (y = 0..15, x_local = 7..40) — seamless organic rollover into y=16!
            if 7 <= lx <= 40:
                u = (lx - 7) / 33.0
                lip_curve = int(round(2.2 + 1.3 * math.sin(u * math.pi) + 0.6 * math.cos(lx * 0.55)))
                edge_l = lx - 7
                edge_r = 40 - lx
                for y in range(lip_curve, 16):
                    py_crest = (y - 16 - phase_y) % 32
                    s1 = value_noise_periodic_x(py_crest, lx * 1.15, 32, 6.4, 2.8, seed + 13)
                    s2 = value_noise_periodic_x(py_crest, lx * 0.70 + 9.0, 32, 10.6, 3.8, seed + 31)
                    flow_c = s1 * 0.64 + s2 * 0.36
                    rollover = smoothstep(lip_curve + 1.5, 11.5, float(y))
                    crest_swell = math.sin((y - lip_curve) * 0.55 - frame * math.pi * 0.5 + math.sin(lx * 0.38)) * 0.12 * (1.0 - smoothstep(11.0, 15.5, float(y)))
                    f_val = flow_c * (0.65 + 0.35 * rollover) + rollover * 0.16 + crest_swell

                    if y < lip_curve + 2:
                        # Dark cooling obsidian-magma crust rim at upper caldera spillover
                        col = M_RGB[0] if (edge_l < 2 or edge_r < 3 or flow_c < 0.38) else M_RGB[1]
                    elif edge_r == 0:
                        col = M_RGB[0]
                    elif edge_r <= 2:
                        col = M_RGB[2] if f_val > 0.54 else M_RGB[1]
                    elif edge_l == 0:
                        col = M_RGB[3] if (y >= 9 and f_val > 0.48) else (M_RGB[2] if y >= 7 else M_RGB[1])
                    else:
                        if f_val > 0.69 and y >= 7:
                            col = M_RGB[5]
                        elif f_val > 0.53:
                            col = M_RGB[4]
                        elif f_val > 0.37:
                            col = M_RGB[3]
                        elif f_val > 0.22:
                            col = M_RGB[2]
                        else:
                            col = M_RGB[1]

                    rgba[y, x, :3] = col
                    rgba[y, x, 3] = 255

            # 2) Flowing Golden-Orange-Crimson Lava Body (y = 16..47, x_local = 7..40)
            if 7 <= lx <= 40:
                edge_l = lx - 7
                edge_r = 40 - lx
                for y in range(16, 48):
                    py = (y - 16 - phase_y) % 32
                    # Viscous braided molten lava channels (wider, ropier ribbons than water!)
                    s1 = value_noise_periodic_x(py, lx * 1.15, 32, 6.4, 2.8, seed + 13)
                    s2 = value_noise_periodic_x(py, lx * 0.70 + 9.0, 32, 10.6, 3.8, seed + 31)
                    flow = s1 * 0.64 + s2 * 0.36

                    # Feather bottom 3 rows (y=45..47) smoothly into the churning plunge-pool domes!
                    if y >= 45 and 2 <= edge_l and 3 <= edge_r:
                        pool_swell = 0.10 * ((y - 44) / 3.0) * (0.5 + 0.5 * math.sin(lx * 0.42 + frame * math.pi * 0.5))
                        flow += pool_swell

                    if edge_r == 0 and (py % 4 != 0):
                        # Thin intermittent cooled dark-slag crust on shaded right margin (keeps M0 6th in count!)
                        col = M_RGB[0]
                    elif edge_r <= 2:
                        col = M_RGB[2] if flow > 0.52 else M_RGB[1]
                    elif edge_l == 0:
                        col = M_RGB[3] if flow > 0.45 else M_RGB[2]
                    else:
                        if flow > 0.68:
                            col = M_RGB[5]  # incandescent yellow-white molten core filament
                        elif flow > 0.54:
                            col = M_RGB[4]  # golden-amber molten lava ribbon
                        elif flow > 0.37:
                            col = M_RGB[3]  # rich glowing orange magma body
                        elif flow > 0.22:
                            col = M_RGB[2]  # deep vermilion lava channel
                        else:
                            col = M_RGB[1]  # dark crimson cooling magma trough

                    rgba[y, x, :3] = col
                    rgba[y, x, 3] = 255

            # 3) Bubbling Magma Splash & Molten Surge Billows (y = 48..63, x_local = 2..45)
            if 2 <= lx <= 45:
                u_sp = (lx - 23.5) / 22.0
                lobe_wave = (
                    0.54 * math.cos(u_sp * math.pi * 0.85)
                    + 0.28 * math.sin(lx * 0.38 + frame * math.pi * 0.5)
                    + 0.20 * math.cos(lx * 0.72 - frame * math.pi * 0.5)
                )
                y_max = int(round(56.8 + lobe_wave * 6.0))
                y_min = 48 if (7 <= lx <= 40) else int(round(51.5 + abs(u_sp) * 3.8 - lobe_wave * 1.4))

                # Sample y=47 stream column so vertical lava ribbons plunge organically into the splash!
                py_end = (32 - phase_y) % 32
                s_end = value_noise_periodic_x(py_end, max(7, min(40, lx)) * 1.15, 32, 6.4, 2.8, seed + 13)

                for y in range(max(48, y_min), min(64, y_max)):
                    dy_sp = (y - 48) / 15.0
                    # Curved billowing magma bubble domes (eliminates any flat horizontal y=48 shelf!)
                    dome_arch = 0.20 * math.sin(lx * 0.44 + frame * math.pi * 0.5) + 0.14 * math.cos(lx * 0.82 - frame * math.pi * 0.5)
                    bub = value_noise_2d(lx * 0.85 + frame * 2.3, y * 0.85 - frame * 1.7, 3.2, 2.8, seed + 79)
                    stream_blend = max(0.0, 1.0 - dy_sp * 2.4) * (s_end - 0.45) * 0.55
                    heat_sp = (1.0 - dy_sp * 0.88) * (1.0 - abs(u_sp) * 0.42) + (bub - 0.5) * 0.52 + dome_arch * 0.45 + stream_blend

                    if abs(u_sp) > 0.84 and bub < 0.36:
                        continue

                    if y >= y_max - 2:
                        # Cooling dark crimson-slag crust ringing the bottom of the molten pool!
                        col = M_RGB[0] if (y == y_max - 1 or bub < 0.48) else M_RGB[1]
                    elif heat_sp > 0.76:
                        col = M_RGB[5]
                    elif heat_sp > 0.56:
                        col = M_RGB[4]
                    elif heat_sp > 0.38:
                        col = M_RGB[3]
                    elif heat_sp > 0.20:
                        col = M_RGB[2]
                    else:
                        col = M_RGB[1]

                    rgba[y, x, :3] = col
                    rgba[y, x, 3] = 255

    return rgba


# ---------------------------------------------------------------------------
# CAVE-UPPER (32x32 RGBA) & CAVE-LOWER (32x48 RGBA) — GORON VOLCANIC MINE ARCH
# ---------------------------------------------------------------------------
def render_cave_pieces(seed: int = 3109) -> tuple[np.ndarray, np.ndarray]:
    """Render cave-upper.png (32x32 RGBA) & cave-lower.png (32x48 RGBA).

    Goron mine / volcanic cavern arch carved in angular basalt with heavy riveted iron
    arch band, forged iron keystone with subtle smoldering forge-ember slit, and deep #0e0a12 void.
    """
    W = 32
    upper = np.zeros((32, W, 4), dtype=np.uint8)
    lower = np.zeros((48, W, 4), dtype=np.uint8)

    # --- CAVE-UPPER (32x32): Battered basalt header, forged-iron keystone & riveted iron arch ring ---
    for y in range(32):
        for x in range(W):
            dx = abs(x - 15.5)
            max_dx = 15.5 - max(0.0, (8.0 - y) * 0.78) + (hash2(x // 2, y // 2, seed) - 0.5) * 1.1
            if y < 2 or dx > max_dx:
                continue

            is_right = x >= 16
            gr = hash2(x // 2, y // 2, seed + 19)

            # Heavy Goron forged-iron keystone shield centered at x=12..19, y=8..18!
            in_keystone = (dx <= 3.6 - max(0.0, (y - 11) * 0.22)) and (8 <= y <= 18)

            if in_keystone:
                if y == 8:
                    col = T_RGB[4] if not is_right else T_RGB[3]
                elif y == 18 or dx >= 2.7:
                    col = T_RGB[0]
                elif 12 <= y <= 14 and dx <= 1.2:
                    # Subtle smoldering Goron forge-ember vertical slit inside iron keystone!
                    col = M_RGB[4] if y == 13 else M_RGB[2]
                elif 11 <= y <= 15 and dx <= 1.9:
                    col = M_RGB[0] if y in (11, 15) else T_RGB[0]
                else:
                    col = T_RGB[3] if not is_right else T_RGB[2]
            elif 5 <= y <= 7 and dx <= 12.6:
                # Heavy chiseled basalt & iron lintel cap
                col = R_RGB[5] if (not is_right and y == 5) else (T_RGB[3] if y <= 6 else T_RGB[1])
            elif y == 8 and dx <= 12.6:
                col = V_RGB[1]  # crisp overhang shadow under brow lintel
            elif 9 <= y <= 15 and dx <= 11.8:
                # Battered Goron basalt header blocks with forged iron corner bolts
                if y == 12 and int(round(dx)) == 9:
                    col = T_RGB[4] if not is_right else T_RGB[3]  # iron header rivet
                elif y == 9:
                    col = T_RGB[3] if not is_right else T_RGB[2]
                elif y == 15:
                    col = T_RGB[0]
                else:
                    col = (R_RGB[3] if gr > 0.38 else R_RGB[2]) if not is_right else (R_RGB[1] if gr > 0.42 else R_RGB[0])
            elif y >= 16:
                # Octagonal/arched Goron mine tunnel opening framed by riveted iron arch band
                arch_half_w = max(0.0, 9.0 - max(0.0, (25.0 - y) * 0.78))
                if y >= 19 and dx < arch_half_w:
                    # Deep obsidian-violet cavern void (#0e0a12) with subtle receding inner basalt rib
                    if arch_half_w - dx <= 1.2 or y <= 20:
                        col = V_RGB[1] if is_right else V_RGB[2]
                    else:
                        col = V_RGB[0]
                elif dx <= arch_half_w + 3.2 and y >= 16:
                    # Forged iron arch collar with bright rivets!
                    is_rivet = (y in (18, 24, 29)) and (abs(dx - (arch_half_w + 1.6)) <= 0.6)
                    if y == 16:
                        col = V_RGB[1]
                    elif is_rivet:
                        col = T_RGB[4] if not is_right else T_RGB[3]
                    elif abs(dx - arch_half_w) <= 0.9:
                        col = T_RGB[0]
                    elif not is_right:
                        col = T_RGB[3] if gr > 0.42 else T_RGB[2]
                    else:
                        col = T_RGB[1] if gr > 0.38 else T_RGB[0]
                else:
                    # Rugged outer volcanic basalt crag surround
                    if dx > max_dx - 1.3:
                        col = V_RGB[2] if is_right else R_RGB[0]
                    elif not is_right:
                        col = R_RGB[4] if gr > 0.48 else R_RGB[3]
                    else:
                        col = R_RGB[1] if gr > 0.46 else R_RGB[0]
            else:
                # Upper volcanic basalt brow above lintel (y = 2..4)
                col = (R_RGB[5] if y <= 3 else R_RGB[3]) if not is_right else (R_RGB[3] if y <= 3 else R_RGB[1])

            upper[y, x, :3] = col
            upper[y, x, 3] = 255

    # --- CAVE-LOWER (32x48): Iron-strapped basalt mine jambs, iron sill & deep #0e0a12 cavern void ---
    for y in range(48):
        for x in range(W):
            dx = abs(x - 15.5)
            max_dx = 15.2 - (0.6 if (hash2(x, y // 4, seed + 53) > 0.72) else 0.0)
            if dx > max_dx:
                continue

            is_right = x >= 16
            gr = hash2(x // 2, y // 2, seed + 71)
            open_half_w = 8.8 if y < 44 else 9.2

            if y >= 45 and dx <= 11.5:
                # Heavy basalt & iron mine-cart sill threshold at ground level (y = 45..47)
                if y == 45:
                    if int(round(dx)) == 5:
                        col = T_RGB[4]  # subtle iron rail tie glint at threshold!
                    else:
                        col = S_RGB[1] if dx < 6.5 else T_RGB[1]
                elif y == 46:
                    col = T_RGB[1] if dx < 7.5 else T_RGB[0]
                else:
                    col = V_RGB[1] if dx < 8.5 else V_RGB[0]
            elif dx < open_half_w:
                # Deep pitch-dark #0e0a12 volcanic mine interior
                if not is_right and (open_half_w - dx) <= 1.3 and y < 42:
                    col = V_RGB[2] if (y % 12 < 8) else V_RGB[1]
                elif is_right and (open_half_w - dx) <= 1.0:
                    col = V_RGB[1]
                elif y >= 42:
                    col = V_RGB[1] if (y >= 43 and dx < 6.0) else V_RGB[0]
                else:
                    col = V_RGB[0]
            elif dx <= 12.2:
                # Heavy iron-strapped basalt jamb pillars (x=4..7 left sunlit, x=24..27 right shaded)
                if y in (11, 12, 27, 28) and 9.2 <= dx <= 12.0:
                    # Forged iron horizontal reinforcing strap + rivet!
                    if abs(dx - 10.5) <= 0.6 and y in (11, 27):
                        col = T_RGB[4] if not is_right else T_RGB[3]
                    else:
                        col = (T_RGB[3] if y in (11, 27) else T_RGB[1]) if not is_right else (T_RGB[1] if y in (11, 27) else T_RGB[0])
                elif y % 12 == 0:
                    col = V_RGB[2]  # heavy basalt block joint
                elif abs(dx - open_half_w) <= 0.8:
                    col = T_RGB[2] if not is_right else T_RGB[0]  # vertical iron inner flange
                elif not is_right:
                    col = T_RGB[3] if (dx < 10.0 and gr > 0.36) else (T_RGB[2] if gr > 0.30 else T_RGB[1])
                else:
                    col = T_RGB[1] if (dx < 10.0 and gr > 0.48) else T_RGB[0]
            else:
                # Outer volcanic basalt cliff surround + grounded foot shadow
                foot_d = max(0.0, (y - 37.0) / 10.0)
                if dx > max_dx - 1.1:
                    col = V_RGB[1] if (is_right or foot_d > 0.4) else R_RGB[0]
                elif foot_d > 0.65:
                    col = V_RGB[1] if foot_d > 0.85 else V_RGB[2]
                elif not is_right:
                    col = R_RGB[3] if gr > 0.44 else R_RGB[2]
                else:
                    col = R_RGB[1] if gr > 0.46 else R_RGB[0]

            lower[y, x, :3] = col
            lower[y, x, 3] = 255

    return upper, lower


# ---------------------------------------------------------------------------
# LADDER (32x64 RGBA), VINE / IRON CHAIN (16x64 RGBA), BRIDGE (80x48 RGBA)
# ---------------------------------------------------------------------------
def render_ladder_piece() -> np.ndarray:
    """Render ladder.png (32x64 RGBA): Goron forged iron-rung volcanic cliff ladder.

    Zones (sheerPaint.ts contract):
      - y = 0..15:  Bolted forged-iron plateau anchor brackets curving over cliff lip (y=0..3 transparent)
      - y = 16..47: Exact 32px seamless vertical repeat (forged iron side rails x=8..10 & x=21..23, rungs every 8px)
      - y = 48..63: Bottom 16px iron stanchion feet anchored into cliff base
    """
    W, H = 32, 64
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    def put(x: int, y: int, c: tuple[int, int, int]) -> None:
        if 0 <= x < W and 0 <= y < H:
            rgba[y, x, :3] = c
            rgba[y, x, 3] = 255

    # 1. Bolted forged-iron plateau anchor plates & curved iron gooseneck hooks (y = 5..15)
    for rx0 in (8, 21):
        # Flat iron anchor plate bolted into volcanic ash/basalt plateau (y = 5..9)
        put(rx0, 5, T_RGB[3])
        put(rx0 + 1, 5, T_RGB[4])  # bright anchor bolt head!
        put(rx0 + 2, 5, T_RGB[2])
        for y in range(6, 10):
            put(rx0 - 1, y, V_RGB[2])
            put(rx0, y, T_RGB[3] if y != 8 else T_RGB[4])
            put(rx0 + 1, y, T_RGB[2])
            put(rx0 + 2, y, T_RGB[0])
            put(rx0 + 3, y, V_RGB[1])
        # Curved forged-iron rail strap bending over cliff rim (y = 10..15)
        for y in range(10, 16):
            put(rx0 - 1, y, V_RGB[2])
            put(rx0, y, T_RGB[4] if y in (10, 11) else T_RGB[3])
            put(rx0 + 1, y, T_RGB[3] if y in (10, 11) else T_RGB[2])
            put(rx0 + 2, y, T_RGB[0])
            put(rx0 + 3, y, V_RGB[1])

    # 2. Heavy forged-iron vertical side rails & cliff drop-shadow (y = 16..61)
    for y in range(16, 62):
        for rx0 in (8, 21):
            if y == 61:
                # Heavy iron foot pad shadow
                put(rx0 - 1, y, V_RGB[1])
                put(rx0, y, V_RGB[1])
                put(rx0 + 1, y, V_RGB[0])
                put(rx0 + 2, y, V_RGB[0])
                continue
            if y in (59, 60):
                # Flared forged-iron base shoe bolted at cliff foot
                put(rx0 - 1, y, T_RGB[2] if y == 59 else T_RGB[0])
                put(rx0, y, T_RGB[4] if y == 59 else T_RGB[2])
                put(rx0 + 1, y, T_RGB[2] if y == 59 else T_RGB[1])
                put(rx0 + 2, y, T_RGB[0])
                put(rx0 + 3, y, V_RGB[1])
                continue

            sheen = ((y - 16) % 16) in (2, 3, 4)
            put(rx0 - 1, y, V_RGB[2] if y < 56 else V_RGB[1])  # crisp dark iron outline
            put(rx0, y, T_RGB[4] if sheen else T_RGB[3])       # metallic left rail bevel
            put(rx0 + 1, y, T_RGB[2] if sheen else T_RGB[1])   # hammered iron rail web
            put(rx0 + 2, y, T_RGB[0])                          # dark right rail edge
            put(rx0 + 3, y, V_RGB[1])                          # cast shadow on basalt cliff

    # 3. Riveted horizontal forged-iron rungs every 8px (y in 18, 26, 34, 42 [period 32!], plus 50, 58)
    for ry0 in (18, 26, 34, 42, 50, 58):
        for x in range(7, 25):
            if x in (7, 8, 9, 10, 21, 22, 23, 24):
                # Riveted iron flange collar where rung bolts through side rail!
                if x in (8, 21):
                    put(x, ry0 - 1, T_RGB[3])
                    put(x, ry0, T_RGB[4])      # bright hammered iron rivet head!
                    put(x, ry0 + 1, T_RGB[1])
                elif x in (9, 22):
                    put(x, ry0 - 1, T_RGB[2])
                    put(x, ry0, T_RGB[3])
                    put(x, ry0 + 1, T_RGB[0])
                elif x in (7, 24):
                    put(x, ry0, T_RGB[2] if x == 7 else T_RGB[0])
                    put(x, ry0 + 1, V_RGB[1])
            else:
                # Solid forged iron bar rung spanning x = 11..20 + cliff cast shadow
                center_gleam = (13 <= x <= 17)
                put(x, ry0 - 1, V_RGB[2])
                put(x, ry0, T_RGB[4] if center_gleam else T_RGB[3])
                put(x, ry0 + 1, T_RGB[1] if x < 18 else T_RGB[0])
                put(x, ry0 + 2, V_RGB[1])

    return rgba


def render_vine_piece() -> np.ndarray:
    """Render vine.png (16x64 RGBA): heavy Goron forged iron climbing chain!

    Zones (sheerPaint.ts contract):
      - y = 0..15:  Heavy forged-iron ring-bolt & anchor shackle driven into basalt plateau rim
      - y = 16..47: Exact 32px vertically periodic interlocking forged-iron chain links
                    (4 full link pairs of 8px each: 5px open-oval face link + 3px edge-on connector link!)
      - y = 48..63: Lower chain links terminating in a heavy forged-iron anchor weight / hook
    """
    W, H = 16, 64
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    def put(x: int, y: int, c: tuple[int, int, int]) -> None:
        if 0 <= x < W and 0 <= y < H:
            rgba[y, x, :3] = c
            rgba[y, x, 3] = 255

    # 1. Top plateau forged-iron ring-bolt & mooring plate (y = 5..15)
    # Bolted iron base plate (y=5..8, x=4..11)
    for x in range(5, 11):
        put(x, 5, T_RGB[3] if x < 9 else T_RGB[1])
    for y in range(6, 9):
        put(4, y, V_RGB[2])
        put(5, y, T_RGB[4] if y == 6 else T_RGB[3])
        put(6, y, T_RGB[3] if y == 6 else T_RGB[2])
        put(7, y, T_RGB[4] if y == 7 else T_RGB[2])  # center bolt head
        put(8, y, T_RGB[2] if y == 6 else T_RGB[1])
        put(9, y, T_RGB[1] if y == 6 else T_RGB[0])
        put(10, y, T_RGB[0])
        put(11, y, V_RGB[1])

    # Heavy iron anchor ring hanging over the rim (y=9..15, x=4..11)
    for y in range(9, 16):
        ry = y - 9
        if ry in (0, 5):
            for x in range(5, 11):
                put(x, y, T_RGB[4] if (ry == 0 and x <= 8) else (T_RGB[2] if x <= 8 else T_RGB[0]))
            put(11, y, V_RGB[1])
        elif ry == 6:
            # Connector link neck entering y=16 seamlessly!
            put(6, y, V_RGB[2])
            put(7, y, T_RGB[4])
            put(8, y, T_RGB[2])
            put(9, y, T_RGB[0])
            put(10, y, V_RGB[1])
        else:
            # Ring left & right bars with dark open center (x=7..8)
            put(4, y, V_RGB[2])
            put(5, y, T_RGB[4] if ry <= 2 else T_RGB[3])
            put(6, y, T_RGB[2])
            put(7, y, V_RGB[1])  # dark aperture inside heavy iron ring
            put(8, y, V_RGB[0])
            put(9, y, T_RGB[3] if ry <= 2 else T_RGB[2])
            put(10, y, T_RGB[0])
            put(11, y, V_RGB[1])

    # 2. Seamless 32px periodic interlocking forged-iron chain (y = 16..47) + lower span (y = 48..55)
    for y in range(16, 56):
        m8 = (y - 16) % 8  # 8px per link pair -> 4 exact pairs in 32px!
        # Subtle 1px alternating sway every 16px (divides 32!) so chain feels weighty, not robotic
        sway = 0 if (((y - 16) % 32) < 16) else 0

        if m8 in (0, 7):
            # Edge-on vertical connector link pinching between oval links (x = 6..10)
            put(6 + sway, y, V_RGB[2])
            put(7 + sway, y, T_RGB[4])  # bright metallic spine of edge-on link
            put(8 + sway, y, T_RGB[2] if m8 == 0 else T_RGB[1])
            put(9 + sway, y, T_RGB[0])
            put(10 + sway, y, V_RGB[1])
        elif m8 == 1:
            # Top shoulder of broad face-on oval iron link (x = 5..11)
            put(5 + sway, y, T_RGB[3])
            put(6 + sway, y, T_RGB[4])
            put(7 + sway, y, T_RGB[4])
            put(8 + sway, y, T_RGB[3])
            put(9 + sway, y, T_RGB[1])
            put(10 + sway, y, T_RGB[0])
            put(11 + sway, y, V_RGB[1])
        elif m8 in (2, 3, 4):
            # Broad sides of face-on oval iron link with hollow dark center!
            put(4 + sway, y, V_RGB[2])
            put(5 + sway, y, T_RGB[4] if m8 <= 3 else T_RGB[3])
            put(6 + sway, y, T_RGB[2] if m8 == 2 else T_RGB[1])
            put(7 + sway, y, V_RGB[1])  # hollow chain link interior + cliff shadow
            put(8 + sway, y, V_RGB[0])
            put(9 + sway, y, T_RGB[3] if m8 == 2 else T_RGB[2])
            put(10 + sway, y, T_RGB[0])
            put(11 + sway, y, V_RGB[1])
        else:  # m8 in (5, 6)
            if m8 == 5:
                # Bottom shoulder of broad face-on oval iron link
                put(5 + sway, y, T_RGB[2])
                put(6 + sway, y, T_RGB[3])
                put(7 + sway, y, T_RGB[2])
                put(8 + sway, y, T_RGB[1])
                put(9 + sway, y, T_RGB[0])
                put(10 + sway, y, V_RGB[1])
                put(11 + sway, y, V_RGB[1])
            else:
                # m8 == 6: upper half of edge-on vertical connector link overlapping!
                put(6 + sway, y, V_RGB[2])
                put(7 + sway, y, T_RGB[4])
                put(8 + sway, y, T_RGB[2])
                put(9 + sway, y, T_RGB[0])
                put(10 + sway, y, V_RGB[1])

    # 3. Heavy forged-iron hexagonal pendulum weight / anchor shackle at chain bottom (y = 56..61)
    for y, row_spec in (
        (56, [(6, V_RGB[2]), (7, T_RGB[4]), (8, T_RGB[2]), (9, T_RGB[0]), (10, V_RGB[1])]),
        (57, [(5, T_RGB[3]), (6, T_RGB[4]), (7, T_RGB[3]), (8, T_RGB[2]), (9, T_RGB[0]), (10, V_RGB[1])]),
        (58, [(5, T_RGB[2]), (6, T_RGB[3]), (7, T_RGB[2]), (8, T_RGB[1]), (9, T_RGB[0]), (10, V_RGB[1])]),
        (59, [(5, T_RGB[1]), (6, T_RGB[2]), (7, T_RGB[1]), (8, T_RGB[0]), (9, V_RGB[1]), (10, V_RGB[1])]),
        (60, [(6, T_RGB[1]), (7, T_RGB[0]), (8, V_RGB[1]), (9, V_RGB[1])]),
        (61, [(7, V_RGB[1]), (8, V_RGB[0])]),
    ):
        for px, col in row_spec:
            put(px, y, col)

    return rgba


def render_bridge_piece() -> np.ndarray:
    """Render bridge.png (80x48 RGBA): Goron bolted iron-grate & chain suspension bridge.

    Exact sheerPaint.ts coordinates:
      - x = 0..31:  Left Goron forged-iron & basalt mooring pylons (x=6..11) + left chain/deck span
      - x = 32..47: Center 16px horizontally repeating bolted iron-grate deck & suspension chains
      - x = 48..79: Right chain/deck span + right Goron mooring pylons (x=68..73)
      - y = 18..37: Walkable bolted iron-plate & grate deck (20px tall)
    """
    W, H = 80, 48
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    def put(x: int, y: int, c: tuple[int, int, int]) -> None:
        if 0 <= x < W and 0 <= y < H:
            rgba[y, x, :3] = c
            rgba[y, x, 3] = 255

    def chain_catenary_y(x: int, base_y: float) -> int:
        # Periodic mod 16 in x=24..55 so x=32..47 repeats with 0px seam; rises steeply to iron pylons!
        if x < 24:
            t = (24 - x) / 14.0
            return int(round(base_y - min(1.3, max(0.0, t)) * 3.4))
        elif x > 55:
            t = (x - 55) / 14.0
            return int(round(base_y - min(1.3, max(0.0, t)) * 3.4))
        else:
            return int(round(base_y + 0.45 * math.cos(2.0 * math.pi * (x - 32) / 16.0)))

    # 1. Back heavy forged-iron suspension chain (around y=7..10) & vertical iron hanger rods (every 8px)
    for x in range(10, 70):
        cy = chain_catenary_y(x, 9.0)
        # Alternating thick/thin iron chain link silhouette every 4px (divides 16!)
        link_open = ((x % 4) in (1, 2))
        put(x, cy - 1, T_RGB[4] if link_open else T_RGB[3])
        put(x, cy, T_RGB[1] if link_open else T_RGB[2])
        put(x, cy + 1, T_RGB[2] if link_open else V_RGB[1])
        if link_open:
            put(x, cy + 2, V_RGB[2])

        # Rigid forged-iron hanger rods bolting suspension chain down to deck girder (x % 8 == 3 -> mod 16!)
        if 14 <= x <= 65 and (x % 8 == 3):
            for sy in range(cy + 2, 18):
                put(x, sy, T_RGB[3] if sy % 3 != 0 else T_RGB[4])
                put(x + 1, sy, T_RGB[0])

    # 2. Walkable Goron bolted iron-plate & grate deck (y = 18..37, x = 8..71)
    # Center x=32..47 repeats 4 heavy iron deck plates of 4px each (4 * 4 = 16px exact period!)
    for x in range(8, 72):
        on_plateau = (x < 13) or (x > 66)
        plate_idx = x // 4
        px_in_plate = x % 4  # 0=grate slot, 1=lit left iron bevel, 2=iron plate face, 3=shaded right iron edge

        # Heavy longitudinal riveted iron I-beam side girders at y=18..20 (north) and y=35..37 (south)
        put(x, 18, T_RGB[4] if (x % 4 == 2) else T_RGB[3])  # upper girder flange + rivets every 4px!
        put(x, 19, T_RGB[2])
        put(x, 20, T_RGB[0])

        put(x, 35, T_RGB[3] if (x % 4 == 2) else T_RGB[2])  # front girder top flange + rivets!
        put(x, 36, T_RGB[1])
        put(x, 37, T_RGB[0])
        put(x, 38, V_RGB[1])  # crisp 2px iron I-beam underside shadow
        put(x, 39, V_RGB[0] if (x % 4 != 0) else V_RGB[1])

        # Interior deck area between girders (y = 21..34)
        if px_in_plate == 0 and not on_plateau:
            # Open 1px volcanic vent-grate slot showing cross-bars at y=25,30 & dark chasm between!
            for y in range(21, 35):
                if y in (25, 30):
                    put(x, y, T_RGB[1])  # welded iron under-crossbar
                elif y in (21, 26, 31, 34):
                    put(x, y, V_RGB[1])  # dark grate shadow
                # other rows stay transparent (alpha=0) so chasm/lava glows through the iron grate slots!
            continue

        for y in range(21, 35):
            gr = hash2(plate_idx % 4, y // 2, 3307)
            is_footpath = (24 <= y <= 31)
            is_rivet_row = y in (22, 33) and px_in_plate == 2

            if is_rivet_row:
                col = T_RGB[4]  # crisp hammered iron deck rivets securing each plate to the side girders!
            elif px_in_plate == 1:
                col = T_RGB[4] if (is_footpath and gr > 0.48) else T_RGB[3]
            elif px_in_plate == 2:
                if is_footpath:
                    # Subtle cross-tread diamond plate sheen in middle walkway
                    col = T_RGB[3] if ((y + plate_idx) % 3 == 0 or gr > 0.50) else T_RGB[2]
                else:
                    col = T_RGB[2] if gr > 0.36 else T_RGB[1]
            else:
                col = T_RGB[1] if (is_footpath and gr > 0.44) else T_RGB[0]

            put(x, y, col)

    # 3. Foreground heavy forged-iron suspension chain (around y = 28..32, cleanly elevated above front girder!)
    for x in range(10, 70):
        fy = chain_catenary_y(x, 31.0)
        link_open = ((x % 4) in (1, 2))
        put(x, fy - 1, T_RGB[4])
        put(x, fy, T_RGB[3] if link_open else T_RGB[2])
        put(x, fy + 1, T_RGB[0])
        put(x, fy + 2, V_RGB[0])  # crisp dark cast shadow separating front chain from iron deck plates!
        if 14 <= x <= 65 and (x % 8 == 7):
            # Vertical front forged-iron stanchion post bolting front chain down to front girder (y=35)
            for sy in range(fy + 1, 36):
                put(x, sy, T_RGB[4] if sy == 35 else T_RGB[3])
                put(x + 1, sy, V_RGB[1])

    # 4. Monumental Goron forged-iron & basalt mooring pylons at both volcanic rims!
    #    Back pylons (y=3..20) and Front pylons (y=26..45) at x=6..11 (left) and x=68..73 (right)
    for px0 in (6, 68):
        for py0, py1 in ((3, 20), (26, 45)):
            for y in range(py0, py1 + 1):
                for dx in range(6):
                    x = px0 + dx
                    if dx in (0, 5) and y == py0:
                        continue
                    if y == py0:
                        col = T_RGB[4] if dx <= 2 else T_RGB[2]
                    elif y == py0 + 1:
                        col = T_RGB[3] if dx <= 2 else T_RGB[1]
                    elif y in (py0 + 3, py0 + 4) and dx in (2, 3):
                        # Subtle smoldering Goron forge-ember brazier slit inside iron pylon head!
                        col = M_RGB[4] if (y == py0 + 3 and dx == 2) else (M_RGB[2] if dx == 2 else M_RGB[1])
                    elif y in (py0 + 2, py0 + 5) and 1 <= dx <= 4:
                        col = T_RGB[0]  # dark forged-iron brazier collar
                    elif y in (py0 + 8, py0 + 9) and 1 <= dx <= 4:
                        # Heavy forged-iron chain shackle collar wrapped around pylon
                        col = T_RGB[4] if dx == 1 else (T_RGB[3] if dx == 2 else T_RGB[1])
                    elif y == py1:
                        col = V_RGB[1]
                    else:
                        if dx == 0:
                            col = V_RGB[2]
                        elif dx == 1:
                            col = T_RGB[3]
                        elif dx in (2, 3):
                            col = T_RGB[2] if dx == 2 else T_RGB[1]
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
    """Build a crisp 2x pixel-art contact sheet showcasing seamless 256px Eldin basalt walls + all 19 pieces."""
    CW, CH = 1004, 816
    sheet = Image.new("RGBA", (CW, CH), (18, 14, 24, 255))
    draw = ImageDraw.Draw(sheet)

    def paste_2x(arr: np.ndarray, x: int, y: int, label: str | None = None, checker: bool = True) -> None:
        h, w, _ = arr.shape
        w2, h2 = w * 2, h * 2
        if checker:
            chk = np.zeros((h2, w2, 4), dtype=np.uint8)
            yy, xx = np.indices((h2, w2))
            c_mask = ((xx // 8) + (yy // 8)) % 2 == 0
            chk[c_mask] = (38, 30, 46, 255)
            chk[~c_mask] = (26, 20, 34, 255)
            bg = Image.fromarray(chk, "RGBA")
            sheet.paste(bg, (x, y))
        im2 = Image.fromarray(arr, "RGBA").resize((w2, h2), Image.Resampling.NEAREST)
        sheet.paste(im2, (x, y), im2)
        draw.rectangle([x - 1, y - 1, x + w2, y + h2], outline=(90, 80, 97, 255), width=1)
        if label:
            draw.text((x, y - 13), label, fill=(248, 190, 76, 255))

    draw.text(
        (16, 10),
        "BoTW Biome #2: ELDIN VOLCANIC BASALT & MAGMA CLIFFS (sheer-eldin) - 19-Piece Fable-DNA Kit (2x)",
        fill=(255, 240, 152, 255),
    )

    # Palette swatch bar
    sx = 16
    for ramp_name, ramp in [("V", VOID_INK), ("R", BASALT), ("S", ASH_CAP), ("M", MAGMA), ("T", GORON_IRON)]:
        draw.text((sx, 28), ramp_name, fill=(175, 164, 173, 255))
        sx += 12
        for c in ramp:
            rgb = hx(c)
            draw.rectangle([sx, 28, sx + 12, 40], fill=(*rgb, 255), outline=(14, 10, 18, 255))
            sx += 13
        sx += 10

    # Row 1: Seamless 256px Volcanic Wall + individual face-96-a, b, c
    pano_96 = np.concatenate(
        [pieces["face-96-a"], pieces["face-96-b"], pieces["face-96-c"], pieces["face-96-a"]], axis=1
    )
    paste_2x(pano_96, 16, 62, "Seamless 256px Volcanic Basalt Wall: [face-96-a | face-96-b | face-96-c | face-96-a]", checker=False)
    paste_2x(pieces["face-96-a"], 552, 62, "face-96-a", checker=False)
    paste_2x(pieces["face-96-b"], 692, 62, "face-96-b", checker=False)
    paste_2x(pieces["face-96-c"], 832, 62, "face-96-c", checker=False)

    # Row 2: face-48 seamless strip + drop + falls (4-frame molten lava cascade)
    pano_48 = np.concatenate([pieces["face-48-a"], pieces["face-48-b"], pieces["face-48-a"]], axis=1)
    paste_2x(pano_48, 16, 276, "Seamless 1-Tier Volcanic Bluff: [face-48-a | face-48-b | face-48-a]", checker=False)
    paste_2x(pieces["drop"], 418, 276, "drop (64x48)")
    paste_2x(pieces["falls"], 568, 276, "falls (192x64 - 4-frame molten lava cascade)")

    # Row 3: lobe, lobe-96, corner, side, stairs-1, stairs-2, cave, ladder, vine (iron chain)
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

    paste_2x(pieces["ladder"], 856, 428, "ladder (iron)")
    paste_2x(pieces["vine"], 932, 428, "vine (chain)")

    # Bottom row: Goron iron bridge, extended bridge, rim, face-48-a, face-48-b
    paste_2x(pieces["bridge"], 16, 706, "bridge (80x48 Goron iron)")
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

    # 1. face-96-a, face-96-b, face-96-c (64x96 opaque, mutually seamless, staggered restrained magma crevice veins!)
    pieces["face-96-a"] = render_face_panel(
        64, 96, build_crags_96_a(),
        magma_specs=[(43, 49, 11, 2), (18, 72, 7, 0)],
        variant=0, seed=4101,
    )
    pieces["face-96-b"] = render_face_panel(
        64, 96, build_crags_96_b(),
        magma_specs=[(41, 35, 10, 2)],
        variant=1, seed=4211,
    )
    pieces["face-96-c"] = render_face_panel(
        64, 96, build_crags_96_c(),
        magma_specs=[(22, 54, 10, 1), (48, 28, 7, 0)],
        variant=2, seed=4327,
    )

    # 2. face-48-a, face-48-b (64x48 opaque, mutually seamless!)
    pieces["face-48-a"] = render_face_panel(
        64, 48, build_crags_48_a(),
        magma_specs=[(34, 28, 8, 1)],
        variant=0, seed=4409,
    )
    pieces["face-48-b"] = render_face_panel(
        64, 48, build_crags_48_b(),
        magma_specs=[(20, 27, 8, 1)],
        variant=1, seed=4517,
    )

    # 3. lobe.png (64x96 RGBA) & lobe-96.png (64x128 RGBA) — transparent top plateau cap!
    pieces["lobe"] = render_lobe_piece(H=96, rock_span=62, seed=4603)
    pieces["lobe-96"] = render_lobe_piece(H=128, rock_span=96, seed=4721)

    # 4. corner.png (64x96 RGBA), side.png (32x96 RGBA), rim.png (48x16 RGBA), drop.png (64x48 RGBA)
    pieces["corner"] = render_corner_piece(seed=4801)
    pieces["side"] = render_side_piece(pieces["face-96-a"], seed=4847)
    pieces["rim"] = render_rim_piece(seed=4879)
    pieces["drop"] = render_drop_piece(seed=4909)

    # 5. stairs-1.png (32x80 opaque) & stairs-2.png (32x160 opaque)
    pieces["stairs-1"] = render_goron_stairs(80, pieces["face-96-a"], seed=4951)
    pieces["stairs-2"] = render_goron_stairs(160, pieces["face-96-b"], seed=4993)

    # 6. falls.png (192x64 RGBA — 4-frame molten lava cascade)
    pieces["falls"] = render_falls_piece(seed=5027)

    # 7. cave-upper.png (32x32 RGBA) & cave-lower.png (32x48 RGBA)
    cave_up, cave_lo = render_cave_pieces(seed=5063)
    pieces["cave-upper"] = cave_up
    pieces["cave-lower"] = cave_lo

    # 8. ladder.png (32x64 RGBA), vine.png (16x64 RGBA — heavy iron chain!), bridge.png (80x48 RGBA)
    pieces["ladder"] = render_ladder_piece()
    pieces["vine"] = render_vine_piece()
    pieces["bridge"] = render_bridge_piece()

    # Save all 19 PNGs & verify strict Fable-DNA metrics
    print(f"=== Eldin Sheer Cliff 19-Piece Kit Gate ({OUT_DIR.relative_to(ROOT)}) ===")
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

    # Verify falls.png y=16..47 frame 0 top-5 color ramp matches M1..M5 for sheerPaint.ts fallsRamp()
    f0_body = pieces["falls"][16:48, 0:48]
    op_f0 = f0_body[f0_body[:, :, 3] == 255][:, :3]
    vals, counts = np.unique(op_f0.reshape(-1, 3), axis=0, return_counts=True)
    top5 = [tuple(int(v) for v in vals[i]) for i in np.argsort(-counts)[:5]]
    expected_m = set(M_RGB[1:6])
    if set(top5) != expected_m:
        print(f"  [WARN] fallsRamp top-5 {top5} != M1..M5 {M_RGB[1:6]}")

    # Save ramps.json (11-step dark-to-light volcanic basalt ramp V + R)
    rock_ramp = VOID_INK + BASALT
    ramps_doc = {
        "style": "sheer-eldin",
        "rock": rock_ramp,
        "ramps": {
            "rock": rock_ramp,
            "dark": VOID_INK,
            "basalt": BASALT,
            "ash": ASH_CAP,
            "magma": MAGMA,
            "iron": GORON_IRON,
        },
    }
    ramps_path = BIOME_DIR / "ramps.json"
    ramps_path.write_text(json.dumps(ramps_doc, indent=2) + "\n", encoding="utf-8")
    print(f"  [SAVE] {ramps_path.relative_to(ROOT)} (rock={len(rock_ramp)} steps)")

    # Save 2x contact sheet
    sheet_path = OUT_DIR / "eldin_kit_2x.png"
    build_contact_sheet_2x(pieces, sheet_path)
    print(f"  [SAVE] {sheet_path.relative_to(ROOT)}")

    if not all_ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
