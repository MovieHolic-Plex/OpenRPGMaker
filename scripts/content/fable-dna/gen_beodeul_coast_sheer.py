#!/usr/bin/env python3
"""100% Original Fable-DNA 64x96 Monumental Sheer Cliff 19-Piece Kit — Beodeul Sheer Biome #2:
Beodeul Harbor Coastal Chalk & Sea-Limestone Cliffs (`sheer-beodeul-coast`).

Authors all 19 sheer terrain PNGs from scratch in `tiledata/fable-dna-beodeul-coast/sheer/`,
plus `tiledata/fable-dna-beodeul-coast/ramps.json` and a 2x contact sheet
`tiledata/fable-dna-beodeul-coast/beodeul_coast_kit_2x.png`.

Strictly locked to the 27-color Beodeul Coast Fable-DNA palette:
  - pv = 0 (zero off-palette pixels)
  - av = 0 (strictly binary alpha 0 | 255)
  - #000000 = 0px (pure black forbidden)
  - Fable-DNA contrast & seamlessness (dark_pct 18..36%, adj_dl 8.5..20.0, wrap_dl <= 20.0)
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
BIOME_DIR = ROOT / "tiledata" / "fable-dna-beodeul-coast"
OUT_DIR = BIOME_DIR / "sheer"

# ---------------------------------------------------------------------------
# STRICT LOCKED BEODEUL COAST FABLE-DNA PALETTE (27 colors, #000000 forbidden)
# ---------------------------------------------------------------------------
MARINE_VOID = [
    "#121324",  # V0 deepest marine purple-navy crevice & sea-cave void (luma ~20.6)
    "#1b1e33",  # V1 deep marine undercut & vertical fissure shadow (luma ~31.5)
    "#262b42",  # V2 cool harbor slate-navy overhang & tidal base shadow (luma ~44.1)
    "#30374e",  # V3 sea-washed indigo-slate penumbra & wet rock base (luma ~55.5)
]
CHALK_STONE = [
    "#394158",  # R0 wet tidal sea-slate undercut & dark cliff mass
    "#434c63",  # R1 grounded dark harbor limestone flank
    "#4e586f",  # R2 calm weathered sea-limestone body
    "#5b667d",  # R3 mid harbor slate-limestone cleavage plane
    "#69758b",  # R4 upper rock bevel & crisp vertical arris edge
    "#79869b",  # R5 lit coastal limestone brow ledge
    "#8b98ac",  # R6 restrained weathered crest highlight (zero white glare)
]
DUNE_TURF = [
    "#6c6248",  # D0 shaded sandy root-mat & overhanging dune-turf underside
    "#8a7d5b",  # D1 coastal marram-turf & damp dune-sand shadow
    "#a89972",  # D2 mid wind-swept coastal dune grass & warm sand-turf
    "#c9b98c",  # D3 sunlit harbor sand-dune shelf & dry marram grass
    "#e0d1a6",  # D4 bright warm coastal sand brow
    "#f0e6c8",  # D5 sun-bleached coastal shell-sand crown highlight
]
SEA_SPRAY = [
    "#165466",  # W0 deep harbor teal-emerald trough & coastal kelp shadow
    "#227d8f",  # W1 rich marine turquoise-teal cascade & sea-kelp body
    "#3caab8",  # W2 vibrant sunlit turquoise sea-cascade ribbon & frond highlight
    "#7fd9de",  # W3 sparkling pale seafoam-aqua crest & splash
    "#d9fbfb",  # W4 crisp white-aqua breaking surf & sea-spray foam
]
DRIFTWOOD = [
    "#3d332c",  # B0 tarred hemp rope shadow & wet harbor piling base
    "#5e4f43",  # B1 weathered harbor timber & braided tarred hemp rope
    "#82705f",  # B2 mid salt-seasoned driftwood plank & rope twist
    "#a89580",  # B3 sunlit salt-bleached harbor driftwood beam
    "#cfc0ab",  # B4 bright sun-bleached driftwood highlight & dry hemp crest
]

ALL_HEX = MARINE_VOID + CHALK_STONE + DUNE_TURF + SEA_SPRAY + DRIFTWOOD
assert len(ALL_HEX) == 27 and len(set(ALL_HEX)) == 27, "Palette must have 27 unique colors"
assert "#000000" not in ALL_HEX, "Pure black #000000 forbidden"


def hx(c: str) -> tuple[int, int, int]:
    c = c.lstrip("#")
    return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16))


V_RGB = [hx(c) for c in MARINE_VOID]
R_RGB = [hx(c) for c in CHALK_STONE]
D_RGB = [hx(c) for c in DUNE_TURF]
W_RGB = [hx(c) for c in SEA_SPRAY]
B_RGB = [hx(c) for c in DRIFTWOOD]
ROCK11_RGB = V_RGB + R_RGB  # 11-step dark-to-light coastal chalk & marine-limestone ramp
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
# DOVER-STYLE COASTAL CHALK & SEA-LIMESTONE SLAB / BUTTRESS MODEL
# ---------------------------------------------------------------------------
@dataclass
class ChalkButtress:
    cx: float                 # center x in [0, 64)
    cy: float                 # center y
    rx: float                 # half-width (broad irregular chalk slabs, zero brick grid!)
    ry: float                 # half-height (tall vertical fractured sea-cliff pillars & ledges)
    z: float                  # protrusion depth / overhang priority
    tilt: float               # coastal strata dip / fracture lean (-0.18..0.18)
    arris_x: float            # vertical fractured chalk cleavage ridge (-0.28..0.24)
    ledge_y: float            # upper eroded chalk shelf plane (-0.50..-0.28)
    tone_bias: float = 0.0    # brightness shift (+0.20 for bright sun-bleached Dover chalk pillar)
    sea_hollow: float = 0.0   # >0 carves wave-eroded concave sea-arch / cove hollow
    flint_band: bool = False  # if True, natural weathered flint-nodule & marl sedimentary seam
    sand_drift: float = 0.0   # >0 drapes wind-blown dune sand cap along upper chalk shoulder
    seam_shared: bool = False


def _periodic_seam_x(x: int, W: int = 64) -> float:
    """Smooth monotonic coordinate spacing across the x=W-1 | x=0 tile seam so wrap_dl <= 3.5 with zero vertical cut."""
    if x == 0:
        return float(W) - 0.38
    elif x == 1:
        return 0.74
    elif x == 2:
        return 1.87
    elif x == W - 1:
        return float(W) - 0.62
    elif x == W - 2:
        return float(W) - 1.74
    elif x == W - 3:
        return float(W) - 2.87
    return float(x)


def chalk_slab_field(
    x: float,
    y: float,
    slabs: list[ChalkButtress],
    seed: int,
    period_x: int = 64,
    periodic: bool = True,
) -> tuple[int, float, float, float, int, float, float]:
    """Evaluate interlocking fractured coastal chalk buttresses & eroded sea-limestone slabs."""
    if periodic:
        d_seam = abs(wrap_dx(x, -0.5, period_x))
        var_mix = smoothstep(7.0, 15.0, float(d_seam))

        # Vertically fractured chalk-cliff warp (100% locked across d_seam <= 7.0 so all panels share exact edge geometry!)
        swx = (value_noise_periodic_x(x, y, period_x, 10.6, 8.8, 9103) - 0.5) * 3.5 + (
            value_noise_periodic_x(x, y, period_x, 5.0, 4.4, 9127) - 0.5
        ) * 1.10
        swy = (value_noise_periodic_x(x, y, period_x, 12.2, 7.2, 9137) - 0.5) * 2.5 + (
            value_noise_periodic_x(x, y, period_x, 5.4, 3.6, 9151) - 0.5
        ) * 0.90

        vwx = (value_noise_periodic_x(x, y, period_x, 10.6, 8.8, seed + 17) - 0.5) * 3.7 + (
            value_noise_periodic_x(x, y, period_x, 5.0, 4.4, seed + 41) - 0.5
        ) * 1.15
        vwy = (value_noise_periodic_x(x, y, period_x, 12.2, 7.2, seed + 29) - 0.5) * 2.6 + (
            value_noise_periodic_x(x, y, period_x, 5.4, 3.6, seed + 59) - 0.5
        ) * 0.95

        wx = (1.0 - var_mix) * swx + var_mix * vwx
        wy = (1.0 - var_mix) * swy + var_mix * vwy
    else:
        d_seam = 999.0
        var_mix = 1.0
        wx = (value_noise_2d(x, y, 10.4, 8.6, seed + 17) - 0.5) * 3.5 + (
            value_noise_2d(x, y, 4.8, 4.2, seed + 41) - 0.5
        ) * 1.10
        wy = (value_noise_2d(x, y, 11.8, 7.0, seed + 29) - 0.5) * 2.5 + (
            value_noise_2d(x, y, 5.2, 3.5, seed + 59) - 0.5
        ) * 0.90

    best_i = 0
    best_s = -1e9
    sec_s = -1e9
    sec_i = 0

    for i, b in enumerate(slabs):
        dx = wrap_dx(x + wx, b.cx, period_x) if periodic else ((x + wx) - b.cx)
        dy = (y + wy) - b.cy

        taper = 1.0 + max(-0.19, min(0.21, -dy / max(7.5, b.ry) * 0.14))
        tx = (dx + dy * b.tilt * 0.68) / taper
        ty = dy - dx * (b.tilt * 0.24)
        nx = tx / b.rx
        ny = ty / (b.ry * (0.91 if ty < 0 else 1.07))

        p_top = -ny * 1.08 + abs(nx) * 0.14
        p_bot = ny * 1.04 + abs(nx) * 0.25
        p_sides = abs(nx) * 1.01 + max(0.0, ny) * 0.14
        p_cleave1 = abs(nx * 0.72 + ny * 0.73)
        p_cleave2 = abs(nx * 0.68 - ny * 0.75)
        poly_d = max(p_top, p_bot, p_sides, p_cleave1, p_cleave2)
        l2_d = math.sqrt(nx * nx + ny * ny)
        dist = 0.76 * poly_d + 0.24 * l2_d

        score = (1.0 - dist) * 14.4 + b.z * 1.60
        if periodic and (not b.seam_shared) and d_seam < 14.0:
            score -= (1.0 - var_mix) * 9.5

        if score > best_s:
            sec_s = best_s
            sec_i = best_i
            best_s = score
            best_i = i
        elif score > sec_s:
            sec_s = score
            sec_i = i

    margin = best_s - sec_s

    if periodic:
        s_gr1 = value_noise_periodic_x(x + y * 0.10, y * 1.25, period_x, 5.2, 2.7, 9173)
        s_gr2 = value_noise_periodic_x(x - y * 0.14, y, period_x, 9.2, 4.2, 9187)
        s_pit = value_noise_periodic_x(x, y, period_x, 3.2, 2.4, 9203)

        v_gr1 = value_noise_periodic_x(x + y * 0.10, y * 1.25, period_x, 5.2, 2.7, seed + 103)
        v_gr2 = value_noise_periodic_x(x - y * 0.14, y, period_x, 9.2, 4.2, seed + 137)
        v_pit = value_noise_periodic_x(x, y, period_x, 3.2, 2.4, seed + 163)

        gr1 = (1.0 - var_mix) * s_gr1 + var_mix * v_gr1
        gr2 = (1.0 - var_mix) * s_gr2 + var_mix * v_gr2
        pit = (1.0 - var_mix) * s_pit + var_mix * v_pit
    else:
        gr1 = value_noise_2d(x + y * 0.10, y * 1.25, 5.2, 2.7, seed + 103)
        gr2 = value_noise_2d(x - y * 0.14, y, 9.2, 4.2, seed + 137)
        pit = value_noise_2d(x, y, 3.2, 2.4, seed + 163)

    grain = (gr1 - 0.5) * 0.94 + (gr2 - 0.5) * 0.72
    micro = (pit - 0.5) * 0.40
    return best_i, best_s, sec_s, margin, sec_i, grain, micro


def build_shared_seam_slabs_96() -> list[ChalkButtress]:
    """3 tall seam-straddling Dover-chalk buttresses shared across face-96-a/b/c (locks x<14 & x>50!)."""
    return [
        ChalkButtress(cx=0.6,  cy=20.0, rx=13.0, ry=13.2, z=1.28, tilt=-0.05, arris_x=-0.12, ledge_y=-0.45, seam_shared=True),
        ChalkButtress(cx=62.6, cy=48.5, rx=13.2, ry=16.8, z=1.38, tilt=0.06,  arris_x=-0.15, ledge_y=-0.46, flint_band=True, seam_shared=True),
        ChalkButtress(cx=1.0,  cy=79.5, rx=13.2, ry=17.2, z=1.20, tilt=-0.05, arris_x=-0.13, ledge_y=-0.44, seam_shared=True),
    ]


def build_slabs_96_a() -> list[ChalkButtress]:
    """face-96-a: Interior chalk buttresses strictly inside 18 <= cx <= 46."""
    return build_shared_seam_slabs_96() + [
        ChalkButtress(cx=22.0, cy=24.0, rx=13.4, ry=16.2, z=1.44, tilt=0.04,  arris_x=-0.14, ledge_y=-0.47, tone_bias=0.18, flint_band=True),
        ChalkButtress(cx=45.0, cy=16.5, rx=12.0, ry=9.6,  z=1.12, tilt=-0.08, arris_x=-0.11, ledge_y=-0.41),
        ChalkButtress(cx=41.5, cy=48.0, rx=13.4, ry=21.5, z=1.56, tilt=0.05,  arris_x=-0.16, ledge_y=-0.48, tone_bias=0.22, flint_band=True),
        ChalkButtress(cx=19.0, cy=51.5, rx=11.4, ry=12.2, z=1.02, tilt=-0.09, arris_x=-0.08, ledge_y=-0.38, sea_hollow=0.48),
        ChalkButtress(cx=23.5, cy=76.5, rx=13.6, ry=16.5, z=1.34, tilt=0.05,  arris_x=-0.15, ledge_y=-0.45, tone_bias=0.10),
        ChalkButtress(cx=44.5, cy=82.5, rx=12.6, ry=14.5, z=1.24, tilt=0.06,  arris_x=-0.14, ledge_y=-0.44),
    ]


def build_slabs_96_b() -> list[ChalkButtress]:
    """face-96-b: Interior chalk buttresses strictly inside 18 <= cx <= 46."""
    return build_shared_seam_slabs_96() + [
        ChalkButtress(cx=24.0, cy=30.0, rx=13.8, ry=20.0, z=1.52, tilt=-0.06, arris_x=-0.15, ledge_y=-0.48, tone_bias=0.22, flint_band=True),
        ChalkButtress(cx=45.5, cy=19.5, rx=12.4, ry=11.4, z=1.18, tilt=0.06,  arris_x=-0.11, ledge_y=-0.42, tone_bias=0.08),
        ChalkButtress(cx=43.5, cy=45.5, rx=13.6, ry=14.8, z=1.44, tilt=-0.09, arris_x=-0.16, ledge_y=-0.46, tone_bias=0.16, flint_band=True),
        ChalkButtress(cx=18.8, cy=61.0, rx=10.8, ry=10.8, z=1.02, tilt=0.09,  arris_x=-0.08, ledge_y=-0.38, sea_hollow=0.50),
        ChalkButtress(cx=34.5, cy=68.5, rx=15.4, ry=13.5, z=1.42, tilt=0.03,  arris_x=-0.16, ledge_y=-0.46, tone_bias=0.14),
        ChalkButtress(cx=23.0, cy=83.5, rx=13.2, ry=13.8, z=1.20, tilt=0.06,  arris_x=-0.14, ledge_y=-0.44),
        ChalkButtress(cx=45.5, cy=82.0, rx=11.6, ry=14.8, z=1.12, tilt=-0.07, arris_x=-0.10, ledge_y=-0.42),
    ]


def build_slabs_96_c() -> list[ChalkButtress]:
    """face-96-c: Interior chalk buttresses strictly inside 18 <= cx <= 46."""
    return build_shared_seam_slabs_96() + [
        ChalkButtress(cx=19.5, cy=15.5, rx=11.4, ry=9.5,  z=1.12, tilt=0.06,  arris_x=-0.11, ledge_y=-0.40),
        ChalkButtress(cx=42.0, cy=27.5, rx=14.2, ry=18.2, z=1.52, tilt=-0.05, arris_x=-0.16, ledge_y=-0.48, tone_bias=0.22, flint_band=True),
        ChalkButtress(cx=22.0, cy=46.5, rx=13.4, ry=18.2, z=1.48, tilt=0.04,  arris_x=-0.15, ledge_y=-0.47, tone_bias=0.18, flint_band=True),
        ChalkButtress(cx=45.5, cy=54.5, rx=11.4, ry=11.2, z=0.98, tilt=-0.10, arris_x=-0.08, ledge_y=-0.38, sea_hollow=0.52),
        ChalkButtress(cx=38.5, cy=73.5, rx=14.4, ry=15.8, z=1.38, tilt=-0.04, arris_x=-0.16, ledge_y=-0.45, tone_bias=0.12),
        ChalkButtress(cx=19.5, cy=81.5, rx=12.0, ry=14.8, z=1.22, tilt=-0.05, arris_x=-0.14, ledge_y=-0.44),
    ]


def build_shared_seam_slabs_48() -> list[ChalkButtress]:
    """2 shared seam-straddling Dover-chalk slabs for face-48-a & face-48-b (locks x<14 & x>50!)."""
    return [
        ChalkButtress(cx=0.6,  cy=18.0, rx=13.0, ry=9.8,  z=1.28, tilt=-0.05, arris_x=-0.11, ledge_y=-0.43, seam_shared=True),
        ChalkButtress(cx=62.6, cy=36.0, rx=13.2, ry=12.6, z=1.22, tilt=0.06,  arris_x=-0.13, ledge_y=-0.44, seam_shared=True),
    ]


def build_slabs_48_a() -> list[ChalkButtress]:
    """face-48-a: Shared edge slabs + tall west-center Dover-chalk buttress (interior 18 <= cx <= 46)."""
    return build_shared_seam_slabs_48() + [
        ChalkButtress(cx=23.5, cy=22.0, rx=13.8, ry=13.6, z=1.44, tilt=0.05,  arris_x=-0.15, ledge_y=-0.46, tone_bias=0.20, flint_band=True),
        ChalkButtress(cx=44.5, cy=18.0, rx=11.2, ry=9.0,  z=1.12, tilt=-0.08, arris_x=-0.11, ledge_y=-0.41),
        ChalkButtress(cx=22.0, cy=38.0, rx=12.0, ry=11.4, z=1.18, tilt=-0.06, arris_x=-0.12, ledge_y=-0.43),
        ChalkButtress(cx=42.0, cy=34.0, rx=13.4, ry=14.2, z=1.36, tilt=0.06,  arris_x=-0.15, ledge_y=-0.46, tone_bias=0.14),
    ]


def build_slabs_48_b() -> list[ChalkButtress]:
    """face-48-b: Identical shared edge slabs + distinct east-center spire & west hollow (interior 18 <= cx <= 46)."""
    return build_shared_seam_slabs_48() + [
        ChalkButtress(cx=19.5, cy=18.0, rx=11.2, ry=9.6,  z=1.10, tilt=-0.09, arris_x=-0.10, ledge_y=-0.40, sea_hollow=0.38),
        ChalkButtress(cx=40.5, cy=23.5, rx=14.2, ry=14.4, z=1.48, tilt=-0.05, arris_x=-0.16, ledge_y=-0.47, tone_bias=0.22, flint_band=True),
        ChalkButtress(cx=27.5, cy=35.0, rx=14.0, ry=13.6, z=1.38, tilt=0.06,  arris_x=-0.15, ledge_y=-0.45, tone_bias=0.14),
        ChalkButtress(cx=45.5, cy=37.5, rx=10.4, ry=11.2, z=1.12, tilt=-0.08, arris_x=-0.10, ledge_y=-0.41),
    ]


def build_slabs_lobe_62() -> list[ChalkButtress]:
    """Staggered asymmetric 62px Dover-chalk slab layout for lobe.png (staggered top cy prevents any rim ring!)."""
    return [
        ChalkButtress(cx=3.0,  cy=13.0, rx=12.2, ry=9.2,  z=1.24, tilt=-0.06, arris_x=-0.12, ledge_y=-0.44),
        ChalkButtress(cx=24.5, cy=21.0, rx=15.4, ry=11.2, z=1.46, tilt=0.05,  arris_x=-0.15, ledge_y=-0.46, tone_bias=0.18, flint_band=True),
        ChalkButtress(cx=48.5, cy=14.5, rx=13.2, ry=9.4,  z=1.16, tilt=-0.08, arris_x=-0.11, ledge_y=-0.42),
        ChalkButtress(cx=14.5, cy=35.5, rx=13.2, ry=11.6, z=1.32, tilt=-0.06, arris_x=-0.13, ledge_y=-0.44),
        ChalkButtress(cx=39.5, cy=37.0, rx=15.6, ry=12.4, z=1.50, tilt=0.05,  arris_x=-0.16, ledge_y=-0.47, tone_bias=0.18, flint_band=True),
        ChalkButtress(cx=58.5, cy=35.5, rx=11.0, ry=11.0, z=1.14, tilt=-0.08, arris_x=-0.14, ledge_y=-0.42),
        ChalkButtress(cx=19.5, cy=53.0, rx=14.8, ry=11.8, z=1.24, tilt=0.05,  arris_x=-0.14, ledge_y=-0.44),
        ChalkButtress(cx=45.5, cy=53.5, rx=15.0, ry=12.0, z=1.28, tilt=-0.06, arris_x=-0.15, ledge_y=-0.45),
    ]


# ---------------------------------------------------------------------------
# COASTAL DUNE-SAND & SEA-GRASS OVERHANGING LIP (y=0..6) + UNDERCUT SHADOW (y=5..9)
# ---------------------------------------------------------------------------
# Shared seam clusters at (-10..13) and (54..77) across ALL variants A/B/C!
DUNE_CLUSTERS_A = [
    (-10, 13, 6.0, 2),  # wide shared seam-spanning sandy coastal turf overhang
    (11, 26, 5.1, 0),   # sunlit shell-sand & marram shelf exposing tall chalk face
    (23, 40, 6.4, 2),   # plump central overhanging dune-turf & root-mat lobe
    (37, 56, 5.3, 0),   # sweeping coastal sand-grass brow
    (54, 77, 6.0, 2),   # seam partner
]

DUNE_CLUSTERS_B = [
    (-10, 13, 6.0, 2),  # identical seam!
    (11, 25, 6.3, 1),   # overhanging west coastal dune-turf & sea-thrift mat
    (22, 41, 4.9, 0),   # wind-scoured sandy saddle revealing bright Dover chalk crown
    (38, 56, 6.1, 1),   # plump east sandy turf lobe
    (54, 77, 6.0, 2),   # identical seam!
]

DUNE_CLUSTERS_C = [
    (-10, 13, 6.0, 2),  # identical seam!
    (11, 27, 5.2, 0),   # sunlit sandy dune sweep
    (24, 44, 6.4, 2),   # bold cantilevered coastal turf & marram overhang
    (41, 56, 5.0, 0),   # tucked sandy cliff lip
    (54, 77, 6.0, 2),   # identical seam!
]


def eval_coastal_dune_lip(
    x: int, variant: int, seed: int, max_lip: float = 6.4
) -> tuple[int, float, int]:
    """Evaluate wind-sculpted coastal dune-sand & sea-thrift turf overhang lip (y=0..6)."""
    clusters = (
        DUNE_CLUSTERS_A
        if variant == 0
        else (DUNE_CLUSTERS_B if variant == 1 else DUNE_CLUSTERS_C)
    )
    xm = x % 64
    xf = _periodic_seam_x(xm, 64)
    best_d = -1e9
    best_u = 0.5
    best_idx = 0

    for idx, (x0, x1, depth, prio) in enumerate(clusters):
        d_scaled = min(max_lip, depth)
        for xt in (xf, xf + 64.0, xf - 64.0):
            if x0 <= xt <= x1:
                u = (xt - x0) / max(1.0, float(x1 - x0))
                dome = math.sin(max(0.0, min(1.0, u)) * math.pi) ** 0.65
                sub_swell = 0.22 * math.sin(u * math.pi * 2.0) ** 2
                d = 4.0 + (d_scaled - 4.0) * min(1.0, dome + sub_swell * 0.16) + prio * 0.06
                if d > best_d:
                    best_d = d
                    best_u = u
                    best_idx = idx

    d_seam = min(xm, 64 - 1 - xm)
    j_seed = 9311 if d_seam < 13 else seed
    tuft_cell = ((xm + 1) // 2) % 32
    turf_var = (hash2(tuft_cell, best_idx % 4, j_seed) - 0.5) * (0.28 if d_seam <= 2 else 0.62)
    lip_y = int(round(max(4.0, min(max_lip, best_d + turf_var))))
    return lip_y, best_u, best_idx


def paint_coastal_dune_lip(
    img: np.ndarray, variant: int, seed: int, max_lip: float = 6.4
) -> None:
    """Paint sandy coastal dune-turf & sea-grass lip (y=0..6) + 2-3px marine purple-navy undercut (y=5..9)."""
    H, W, _ = img.shape
    lips = [eval_coastal_dune_lip(x, variant=variant, seed=seed, max_lip=max_lip) for x in range(W)]

    for x in range(W):
        lip_y, u, c_idx = lips[x]
        lip_rt = lips[(x + 1) % W][0]
        idx_rt = lips[(x + 1) % W][2]

        d_seam = min(x, W - 1 - x)
        g_seed = 9419 if d_seam < 13 else (seed + 313)
        xf = _periodic_seam_x(x, W)
        dune_wave = value_noise_periodic_x(xf, 1.4, 64, 11.0, 4.0, g_seed)
        turf_grain = value_noise_periodic_x(xf, 4.2, 64, 4.8, 2.6, g_seed + 31)
        tuft_cell = ((x + 1) // 2) % 32

        for y in range(0, lip_y + 1):
            cl_n = hash2(tuft_cell, y, g_seed + 53)
            if y <= 1:
                # Sun-bleached Beodeul coastal shell-sand & warm dune-sand plateau top (D3..D5)
                lit = dune_wave * 0.58 + (1.0 - abs(u - 0.36)) * 0.32 + (cl_n - 0.5) * 0.20
                if y == 0:
                    col = D_RGB[5] if lit > 0.56 else (D_RGB[4] if lit > 0.26 else D_RGB[3])
                else:
                    col = D_RGB[5] if (lit > 0.52 and u < 0.64) else (D_RGB[4] if lit > 0.24 else D_RGB[3])
            elif y == lip_y:
                # Overhanging coastal root-mat & damp turf underside (D0 / D1)
                if u > 0.68 or lip_rt < lip_y:
                    col = D_RGB[0]
                else:
                    col = D_RGB[1] if (cl_n > 0.42 and u < 0.56) else D_RGB[0]
            elif y == lip_y - 1:
                if (idx_rt != c_idx and u > 0.78) or u > 0.82:
                    col = D_RGB[0]
                elif u < 0.56 and turf_grain > 0.40:
                    col = D_RGB[2] if cl_n > 0.38 else D_RGB[1]
                else:
                    col = D_RGB[1]
            else:
                # Wind-swept coastal dune sand & marram turf mid-lip (y = 2 .. lip_y-2)
                if y == 2 and u < 0.68:
                    col = D_RGB[4] if turf_grain > 0.42 else D_RGB[3]
                elif u < 0.58:
                    col = D_RGB[3] if turf_grain > 0.38 else D_RGB[2]
                else:
                    col = D_RGB[2] if turf_grain > 0.44 else D_RGB[1]

            img[y, x] = col

        # Crisp 2-3px deep marine purple-navy undercut shadow (y=5..9) cast onto white chalk!
        if lip_y + 1 < H:
            img[lip_y + 1, x] = V_RGB[0]  # #121324 deepest marine undercut
        if lip_y + 2 < H:
            img[lip_y + 2, x] = V_RGB[0] if (u > 0.42 or lip_y >= 6) else V_RGB[1]
        if lip_y + 3 < H:
            img[lip_y + 3, x] = V_RGB[1]
        if lip_y + 4 < H and (lip_y >= 6 or u > 0.45):
            img[lip_y + 4, x] = V_RGB[1] if u > 0.62 else V_RGB[2]


# ---------------------------------------------------------------------------
# COASTAL MARRAM-GRASS & SEA-THRIFT TUFTS TUCKED ON CHALK LEDGES
# ---------------------------------------------------------------------------
def paint_coastal_marram_tuft(
    img: np.ndarray, b_idx: np.ndarray, cx: int, target_y: int, width: int, seed: int
) -> None:
    """Paint a wind-swept sandy marram-grass & coastal kelp-herb tuft nestled on a chalk shelf."""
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

        dome = math.sin(u * math.pi)
        blade = 1 if (i % 2 == 1 and 0.20 < u < 0.80) else 0
        top_h = 2 + blade if dome > 0.44 else 1
        hang_d = 1 if (0.24 < u < 0.76 and (i + seed) % 2 == 0) else 0

        for dy in range(-top_h, hang_d + 1):
            py = sy + dy
            if not (12 <= py < H - 11):
                continue
            if dy == -top_h:
                col = D_RGB[5] if (u < 0.48 and top_h >= 2) else (D_RGB[4] if u < 0.72 else D_RGB[3])
            elif dy < 0:
                col = D_RGB[3] if u < 0.56 else D_RGB[2]
            elif dy == 0:
                col = D_RGB[2] if u < 0.50 else D_RGB[1]
            else:
                col = D_RGB[0]
            img[py, px] = col

        if 13 <= sy + hang_d + 1 < H - 10:
            img[sy + hang_d + 1, px] = V_RGB[1] if 0.20 <= u <= 0.80 else V_RGB[2]


# ---------------------------------------------------------------------------
# CORE BEODEUL COASTAL CHALK & SEA-LIMESTONE SHADING ENGINE
# ---------------------------------------------------------------------------
def shade_chalk_cliff_pixel(
    x: int,
    y: int,
    W: int,
    H: int,
    slabs: list[ChalkButtress],
    b_idx: np.ndarray,
    b_margin: np.ndarray,
    b_grain: np.ndarray,
    b_micro: np.ndarray,
    foot_start: float,
    foot_span: float,
    seed: int,
    periodic: bool = True,
    global_bias: float = 0.0,
    overhang_y: float = 8.0,
) -> tuple[int, int, int]:
    """Compute locked Beodeul coastal chalk (`R0..R6`) + marine purple-navy fissures & tidal base (`V0..V3`)."""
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

    xf = _periodic_seam_x(x, W) if periodic else float(x)
    dx = (wrap_dx(xf, b.cx, W) if periodic else (xf - b.cx)) / b.rx
    dy = (y - b.cy) / b.ry

    if periodic:
        d_seam = abs(wrap_dx(xf, -0.5, W))
        var_mix = smoothstep(7.0, 15.0, float(d_seam))
        toe_s = foot_start + 1.6 * math.sin(2.0 * math.pi * xf / W * 2.0 + 0.4)
        toe_v = foot_start - 0.3 + 1.9 * math.cos(2.0 * math.pi * xf / W * 3.0 + seed * 0.1)
        toe_y = (1.0 - var_mix) * toe_s + var_mix * toe_v
    else:
        toe_y = foot_start + 1.5 * math.sin(xf * 0.22 + seed * 0.1)
    base_depth = max(0.0, (y - toe_y) / max(1.0, foot_span))

    # 1. Crisp 1px vertical/diagonal rock cleavage joints (NO thick 4px cobble-mortar rings!)
    fissure_thresh = 1.48
    if dy > 0.22:
        fissure_thresh = 1.72
    elif dx > 0.25:
        fissure_thresh = 1.58

    if margin < fissure_thresh:
        if margin < 0.86:
            return V_RGB[0] if (margin < 0.48 and y < H - 2) else V_RGB[1]
        elif margin < 1.22:
            return V_RGB[1] if (dy > -0.25 or dx > -0.10 or base_depth > 0.06) else V_RGB[2]
        else:
            return V_RGB[2] if (dy > 0.04 or dx > 0.12 or base_depth > 0.08) else V_RGB[3]

    # 2. Crisp 1-2px ledge undercut shadow beneath upper rock shelves (EasyRPG style, zero thick black rings)
    overhang_shadow = 0
    if bi_up1 != bi and slabs[bi_up1].z >= b.z - 0.04:
        overhang_shadow = 2
    elif bi_up2 != bi and slabs[bi_up2].z > b.z + 0.02:
        overhang_shadow = 1

    protruding_brow = (
        (bi_up1 != bi or bi_up2 != bi)
        and b.z > slabs[bi_up2].z + 0.04
        and overhang_shadow == 0
    )

    if overhang_shadow == 2:
        return V_RGB[1] if (dx > -0.12 and y < H - 2) else V_RGB[2]
    if overhang_shadow == 1 and base_depth < 0.55:
        return V_RGB[2] if dx > 0.08 else V_RGB[3]

    # 3. Unified rock face (disabled floating mid-wall sand blotches for calm EasyRPG cliff mass)
    if False and b.sand_drift > 0.25 and base_depth < 0.08 and 15 <= y <= H - 18:
        sand_bias = -0.18 if (int(b.cx) % 2 == 0) else 0.20
        sand_span = max(0.0, 1.0 - ((dx - sand_bias) / 0.68) ** 2)
        sand_wave = math.sin(dx * 5.2 + b.cx * 0.45) * 0.09 + grain * 0.08
        sand_bot = b.ledge_y - 0.15 + 0.28 * b.sand_drift * sand_span + sand_wave
        if sand_span > 0.16 and dy < sand_bot and margin > 1.50:
            s_lit = (sand_bot - dy) * 2.8 - max(0.0, dx - 0.10) * 1.35 + global_bias * 0.55 + grain * 0.40
            if dy > sand_bot - 0.07:
                return D_RGB[0] if dx > 0.12 else D_RGB[1]
            elif s_lit > 0.80:
                return D_RGB[4]
            elif s_lit > 0.46:
                return D_RGB[3]
            else:
                return D_RGB[2]

    # 4. EasyRPG-inspired calm, grounded dark-mid rock mass with crisp upper brow highlights
    arris_curve = b.arris_x + 0.11 * math.sin(dy * 2.2 + b.cx * 0.16) - dy * b.tilt * 0.36
    ledge_curve = b.ledge_y + 0.07 * math.cos(dx * 2.3 + b.cy * 0.14) + dx * 0.09

    bed_phase = (y * 0.34) + dx * (0.46 + b.tilt * 1.05) + b.cx * 0.18
    strata_wave = (
        math.sin(bed_phase) * 0.64
        + math.sin(bed_phase * 2.05 + dx * 0.75) * 0.25
    )

    # Top overhang penumbra under dune lip: suppresses continuous concentric bright shelf ring!
    lip_pen = 1.0 - smoothstep(overhang_y, overhang_y + 7.5, float(y))

    # EasyRPG-style staggered V-arch / chevron rock scales (aperiodic row stagger -> zero vertical barcode!)
    row_band = int((y + 2) // 7)
    row_stagger = ((row_band * 3) % 5) * 1.2566  # staggered phase per 7px rock tier!
    if periodic:
        rp_s = (2.0 * math.pi * xf / W) * 6.0 + 1.57 + row_stagger + math.sin(y * 0.28) * 0.55
        rp_v = (2.0 * math.pi * xf / W) * 6.0 + 1.57 + row_stagger + math.sin(y * 0.29 + seed * 0.07) * 0.78 + b.tilt * (y - 32.0) * 0.14
        arch_x = (1.0 - var_mix) * math.cos(rp_s) + var_mix * math.cos(rp_v)
        rib_s = (1.0 - var_mix) * math.sin(rp_s) + var_mix * math.sin(rp_v)
    else:
        rp_np = xf * (2.0 * math.pi / 10.67) + 1.57 + row_stagger + math.sin(y * 0.28 + seed * 0.07) * 0.72
        arch_x = math.cos(rp_np)
        rib_s = math.sin(rp_np)

    # V-arch chevron terrace: each 10.6px scale dips 2.2px downward at its center, with crisp lit brow & dark undercut
    v_dip = (1.0 - arch_x) * 1.25
    local_y = (float(y) + v_dip + b.cy * 0.17) % 7.5
    if local_y < 1.20 and y > overhang_y + 2.0:
        arch_delta = -1.40  # dark V-arch undercut crease
    elif local_y < 2.40 and y > overhang_y + 2.0:
        arch_delta = 1.15 - max(0.0, rib_s) * 0.38  # crisp 1px EasyRPG lit rock brow right below undercut!
    else:
        arch_delta = (0.35 - (local_y / 7.5) * 0.88) - rib_s * 0.34

    if rib_s < -0.68 and local_y >= 1.8:
        arch_delta -= 1.42  # crisp vertical cleavage notch connecting staggered V-arches

    if dx < arris_curve:
        front_shade = 1.92 - max(0.0, dy - ledge_curve) * 0.78 - (arris_curve - dx) * 0.12 + strata_wave * 0.22 + arch_delta
    else:
        flank_t = (dx - arris_curve) / max(0.35, 1.0 - arris_curve)
        front_shade = 1.58 - flank_t * 0.92 - max(0.0, dy) * 0.82 + strata_wave * 0.18 + arch_delta * 0.92

    if dy < ledge_curve:
        shelf_t = (ledge_curve - dy) / max(0.20, abs(ledge_curve + 0.95))
        shelf_shade = 4.25 + shelf_t * 1.15 - max(0.0, dx - 0.18) * 0.95 + strata_wave * 0.14
        shade = front_shade * lip_pen + shelf_shade * (1.0 - lip_pen)
    else:
        shade = front_shade

    if lip_pen > 0.0:
        boulder_pen_var = 0.42 + 0.20 * (((bi * 37 + 1) % 3) * 0.5)
        shade -= lip_pen * boulder_pen_var

    if b.sea_hollow > 0.1:
        hol_d = math.sqrt((dx * 1.12) ** 2 + ((dy - 0.04) * 1.30) ** 2)
        if hol_d < 0.74:
            shade -= b.sea_hollow * (1.0 - hol_d / 0.74) * 0.22

    if abs(dx - arris_curve) < 0.11 and ledge_curve <= dy < 0.44 and base_depth < 0.16 and lip_pen < 0.45:
        shade += 0.78

    shade += b.tone_bias * 0.05 + global_bias + grain * 0.72 + micro * 0.32

    if protruding_brow and dy < -0.24 and lip_pen < 0.25:
        shade = max(shade, 4.65 + global_bias + grain * 0.45 + micro * 0.20)
    if bi_lt1 != bi and margin < 1.9 and dx < -0.04 and base_depth < 0.22 and lip_pen < 0.48:
        shade += 0.82
    if (bi_dn1 != bi or bi_dn2 != bi) and dy > 0.28:
        shade = min(shade, 0.10 + global_bias * 0.30 + grain * 0.22)
    if bi_rt1 != bi and margin < 1.9 and dx > 0.14:
        shade = min(shade, 0.12 + global_bias * 0.30 + grain * 0.22)

    if margin < fissure_thresh + 0.55 and shade > 2.0:
        shade -= (fissure_thresh + 0.55 - margin) * 0.85

    # Grounded coastal foot: smooth R0 -> V3 -> V2 transition on boulder bellies (NO pitch-black V0 foot bar!)
    if base_depth > 0.0:
        t_foot = min(1.0, base_depth)
        foot_floor = 0.06 + 0.34 * max(0.0, 1.0 - t_foot * 1.15)
        shade = max(foot_floor if y >= H - 2 else -0.22, shade * (1.0 - t_foot * 0.74) - t_foot * 1.80)

    if shade < -0.82:
        return V_RGB[0]
    elif shade < -0.08:
        return V_RGB[1]
    elif shade < 0.35:
        return V_RGB[2]
    elif shade < 0.82:
        return V_RGB[3]
    else:
        ri = int(round(max(0.0, min(6.0, shade - 0.76))))
        return R_RGB[ri]


def paint_subtle_shell_fleck(rgb: np.ndarray, cx: int = 37, cy: int = 54) -> None:
    """Paint ONE subtle asymmetric fossil-shell/mineral fleck (3x2px) on face-96-b only."""
    H, W, _ = rgb.shape
    for dx, dy, col in (
        (-1, 0, R_RGB[6]),
        (0,  0, D_RGB[5]),
        (0,  1, D_RGB[4]),
        (1,  1, R_RGB[3]),
    ):
        px, py = cx + dx, cy + dy
        if 0 <= px < W and 0 <= py < H:
            rgb[py, px] = col


def render_face_panel(
    W: int,
    H: int,
    slabs: list[ChalkButtress],
    tuft_specs: list[tuple[int, int, int]],
    variant: int,
    seed: int,
    shell_fleck: tuple[int, int] | None = None,
) -> np.ndarray:
    """Render an opaque 64x96 or 64x48 horizontally seamless Beodeul coastal chalk cliff face panel."""
    rgba = np.zeros((H, W, 4), dtype=np.uint8)
    rgb = np.zeros((H, W, 3), dtype=np.uint8)

    b_idx = np.zeros((H, W), dtype=np.int32)
    b_margin = np.zeros((H, W), dtype=np.float32)
    b_grain = np.zeros((H, W), dtype=np.float32)
    b_micro = np.zeros((H, W), dtype=np.float32)

    for y in range(H):
        for x in range(W):
            xf = _periodic_seam_x(x, W)
            bi, _, _, margin, _, gr, mc = chalk_slab_field(
                xf, y, slabs, seed, period_x=W, periodic=True
            )
            b_idx[y, x] = bi
            b_margin[y, x] = margin
            b_grain[y, x] = gr
            b_micro[y, x] = mc

    # Tide-darkened lower marine base zone (gentle on H==48 so drop merges with zero dark horizontal shelf!)
    foot_start = 86.0 if H == 96 else 38.8
    foot_span = 11.0 if H == 96 else 10.2

    for y in range(H):
        for x in range(W):
            rgb[y, x] = shade_chalk_cliff_pixel(
                x, y, W, H, slabs, b_idx, b_margin, b_grain, b_micro,
                foot_start=foot_start, foot_span=foot_span, seed=seed, periodic=True,
                overhang_y=8.0,
            )

    paint_coastal_dune_lip(rgb, variant=variant, seed=seed, max_lip=6.4 if H == 96 else 6.0)

    for idx, (tx, ty, tw) in enumerate(tuft_specs):
        paint_coastal_marram_tuft(rgb, b_idx, tx, ty, tw, seed + idx * 53)

    if shell_fleck is not None:
        paint_subtle_shell_fleck(rgb, shell_fleck[0], shell_fleck[1])

    rgba[:, :, :3] = rgb
    rgba[:, :, 3] = 255
    return rgba


def _cylinder_turn_bias(x: int, W: int = 64) -> float:
    """Cylindrical headland shading: subtle west boost ONLY for x<16, 0.0 across join x=16..38, shaded east x>38."""
    if x < 16:
        t = (16.0 - x) / 16.0
        return 0.24 * (t ** 1.10)
    elif x <= 38:
        return 0.0
    else:
        t = (x - 38.0) / max(1.0, float(W - 1 - 38))
        return -0.74 * (t ** 1.05)


# ---------------------------------------------------------------------------
# LOBE (64x96 RGBA) & LOBE-96 (64x128 RGBA) — STRICT TRANSPARENT TOP CAP!
# ---------------------------------------------------------------------------
def render_lobe_piece(H: int, rock_span: int, seed: int) -> np.ndarray:
    """Render lobe.png (64x96, rock_span=62) or lobe-96.png (64x128, rock_span=96).

    CRITICAL ENGINE CONTRACT:
      - Exact silhouette alpha mask & transparent top cap (`arr[0:3,:,3] == 0`) so `sheerPaint.ts`
        `hasTransparentCap()` & `lobeEdge()` preserve the entire sandy turf lip!
      - Full unclipped `rock_span` rows in every column (`e96[col] + 95 < 128` everywhere, reaching y=123 at center!)
        and `0.0` brightness bias across `x=16..38` so `lobeAt` joins `face-48`/`face-96` invisibly!
    """
    W = 64
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    rim_top: list[int] = []
    for x in range(W):
        nx = (x - 31.5) / 31.5
        arc = math.sqrt(max(0.0, 1.0 - nx * nx * 0.92))
        swell = math.sin(x * 0.34 + seed * 0.1) * 0.65
        ry = int(round(5.0 + 22.3 * arc + swell))
        rim_top.append(max(4, min(28, ry)))

    S = rock_span
    slabs = build_slabs_96_b() if S >= 90 else build_slabs_lobe_62()

    b_idx = np.zeros((S, W), dtype=np.int32)
    b_margin = np.zeros((S, W), dtype=np.float32)
    b_grain = np.zeros((S, W), dtype=np.float32)
    b_micro = np.zeros((S, W), dtype=np.float32)

    for ry in range(S):
        for x in range(W):
            bi, _, _, margin, _, gr, mc = chalk_slab_field(
                x, ry, slabs, seed, period_x=W, periodic=False
            )
            b_idx[ry, x] = bi
            b_margin[ry, x] = margin
            b_grain[ry, x] = gr
            b_micro[ry, x] = mc

    lips = [eval_coastal_dune_lip(x, variant=1, seed=seed, max_lip=6.0) for x in range(W)]

    for x in range(W):
        y0 = rim_top[x]
        nx = (x - 31.5) / 31.5
        y1 = min(H, y0 + rock_span)
        eff_span = y1 - y0
        if eff_span <= 8:
            continue

        turn_bias = _cylinder_turn_bias(x, W)
        raw_lip_y, u_lip, _ = lips[x]
        lip_h = max(4, min(6, raw_lip_y - (1 if abs(nx) > 0.82 else 0)))

        for y in range(y0, y1):
            rel_y = min(S - 1, y - y0)
            from_bot = (y1 - 1) - y

            if rel_y < lip_h:
                cl = hash2(x // 2, rel_y, seed + 91)
                vy = rel_y / max(1.0, float(lip_h - 1))
                lit = (1.0 - vy) * 0.62 + (1.0 - abs(u_lip - 0.36)) * 0.22 + turn_bias * 0.34 + (cl - 0.5) * 0.16
                if rel_y == lip_h - 1:
                    col = D_RGB[1] if (x < 30 and lit > 0.26) else D_RGB[0]
                elif rel_y == 0:
                    col = D_RGB[5] if (x < 18 and lit > 0.56) else (D_RGB[4] if x < 44 else D_RGB[3])
                elif rel_y == 1:
                    col = D_RGB[5] if (x < 16 and lit > 0.64) else (D_RGB[4] if lit > 0.42 else D_RGB[3])
                else:
                    col = D_RGB[3] if (x < 28 and lit > 0.44) else (D_RGB[2] if lit > 0.22 else D_RGB[1])
            elif rel_y == lip_h:
                col = V_RGB[0]
            elif rel_y == lip_h + 1:
                col = V_RGB[0] if (x > 36 or lip_h >= 6) else V_RGB[1]
            elif rel_y == lip_h + 2:
                col = V_RGB[1] if x > 40 else V_RGB[2]
            else:
                col = shade_chalk_cliff_pixel(
                    x, rel_y, W, S, slabs, b_idx, b_margin, b_grain, b_micro,
                    foot_start=max(float(lip_h + 6), float(eff_span - 9.5)),
                    foot_span=10.5,
                    seed=seed,
                    periodic=False,
                    global_bias=turn_bias,
                    overhang_y=float(lip_h + 2),
                )
                if from_bot == 0 and col not in (V_RGB[0], V_RGB[1]):
                    col = V_RGB[1] if x > 44 else V_RGB[2]
                elif from_bot == 1 and col not in (V_RGB[0], V_RGB[1], V_RGB[2]):
                    col = V_RGB[2] if x > 42 else V_RGB[3]

            rgba[y, x, :3] = col
            rgba[y, x, 3] = 255

    return rgba


# ---------------------------------------------------------------------------
# CORNER (64x96 RGBA) — 45° COASTAL CHALK HEADLAND PROW CORNER
# ---------------------------------------------------------------------------
def render_corner_piece(seed: int = 9511) -> np.ndarray:
    """Render corner.png (64x96 RGBA): monumental 45° Dover-chalk coastal headland corner prow."""
    W, H = 64, 96
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    S = 86
    slabs = build_slabs_96_c()

    b_idx = np.zeros((S, W), dtype=np.int32)
    b_margin = np.zeros((S, W), dtype=np.float32)
    b_grain = np.zeros((S, W), dtype=np.float32)
    b_micro = np.zeros((S, W), dtype=np.float32)

    for ry in range(S):
        for x in range(W):
            bi, _, _, margin, _, gr, mc = chalk_slab_field(
                x, ry, slabs, seed, period_x=W, periodic=False
            )
            b_idx[ry, x] = bi
            b_margin[ry, x] = margin
            b_grain[ry, x] = gr
            b_micro[ry, x] = mc

    lips = [eval_coastal_dune_lip(x, variant=2, seed=seed, max_lip=6.0) for x in range(W)]

    for x in range(W):
        dx_c = abs(x - 31.5)
        chamfer = max(0.0, dx_c - 5.8) * 0.45
        swell = int(round(math.sin(x * 0.34 + 0.7) * 0.85))
        y_top = max(3, int(round(16.5 - chamfer)) + swell)
        y_bot = min(H, int(round(95.0 - chamfer * 0.82)) + swell)

        x_trim = 2 if (x in (0, 63) and hash2(x, 19, seed) > 0.35) else 0
        y0 = y_top + x_trim
        y1 = y_bot - x_trim
        eff_span = y1 - y0
        if eff_span <= 8:
            continue

        bias = _cylinder_turn_bias(x, W)
        raw_lip_y, u_lip, _ = lips[x]
        lip_h = max(4, min(6, raw_lip_y - (1 if dx_c > 22 else 0)))

        for y in range(y0, y1):
            rel_y = min(S - 1, y - y0)
            from_bot = (y1 - 1) - y
            if rel_y < lip_h:
                cl = hash2(x // 2, rel_y, seed + 43)
                vy = rel_y / max(1.0, float(lip_h - 1))
                lit = (1.0 - vy) * 0.62 + (1.0 - abs(u_lip - 0.36)) * 0.20 + bias * 0.34 + (cl - 0.5) * 0.16
                if rel_y == lip_h - 1:
                    col = D_RGB[1] if x < 31 else D_RGB[0]
                elif rel_y == 0:
                    col = D_RGB[5] if x < 31 else (D_RGB[4] if x < 44 else D_RGB[3])
                elif rel_y == 1:
                    col = (D_RGB[4] if lit > 0.44 else D_RGB[3]) if x < 33 else (D_RGB[3] if lit > 0.24 else D_RGB[2])
                else:
                    col = D_RGB[3] if x < 30 else D_RGB[2]
            elif rel_y == lip_h:
                col = V_RGB[0]
            elif rel_y == lip_h + 1:
                col = V_RGB[0] if x >= 33 else V_RGB[1]
            elif rel_y == lip_h + 2:
                col = V_RGB[1] if x >= 37 else V_RGB[2]
            else:
                col = shade_chalk_cliff_pixel(
                    x, rel_y, W, S, slabs, b_idx, b_margin, b_grain, b_micro,
                    foot_start=max(float(lip_h + 6), float(eff_span - 11.5)),
                    foot_span=10.5,
                    seed=seed,
                    periodic=False,
                    global_bias=bias,
                    overhang_y=float(lip_h + 2),
                )
                if from_bot == 0 and col not in (V_RGB[0], V_RGB[1]):
                    col = V_RGB[1] if x >= 44 else V_RGB[2]
                elif from_bot == 1 and col not in (V_RGB[0], V_RGB[1], V_RGB[2]):
                    col = V_RGB[2] if x >= 42 else V_RGB[3]

            rgba[y, x, :3] = col
            rgba[y, x, 3] = 255

    return rgba


# ---------------------------------------------------------------------------
# SIDE (32x96 RGBA) — 0..15 SUNLIT WEST CHALK FLANK, 16..31 SHADED EAST FLANK
# ---------------------------------------------------------------------------
def render_side_piece(face_ref: np.ndarray, seed: int = 9613) -> np.ndarray:
    """Render side.png (32x96 RGBA): x=0..15 sunlit west flank, x=16..31 shaded east flank."""
    W, H = 32, 96
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    rock_index = {c: i for i, c in enumerate(ROCK11_RGB)}
    dune_index = {c: i for i, c in enumerate(D_RGB)}

    def shift_col(c: tuple[int, int, int], step: int) -> tuple[int, int, int]:
        if c in rock_index:
            return ROCK11_RGB[max(0, min(len(ROCK11_RGB) - 1, rock_index[c] + step))]
        if c in dune_index:
            return D_RGB[max(0, min(len(D_RGB) - 1, dune_index[c] + (1 if step > 0 else -1 if step < 0 else 0)))]
        return c

    for y in range(H):
        w_jut = 0 if (value_noise_2d(1.0, y, 5.0, 9.0, seed) >= 0.30) else 1
        e_jut = 0 if (value_noise_2d(29.0, y, 5.0, 9.0, seed + 37) >= 0.30) else 1

        # West sunlit coastal chalk flank (x = w_jut .. 15)
        for x in range(w_jut, 16):
            src_x = (x + 18) % 64
            base_c = tuple(int(v) for v in face_ref[y, src_x, :3])
            if x == w_jut:
                c = V_RGB[1] if y > 78 else (D_RGB[3] if y <= 5 else R_RGB[1])
            elif x == w_jut + 1 and 8 < y < 78:
                c = shift_col(base_c, +1)
            else:
                c = shift_col(base_c, +1)
            rgba[y, x, :3] = c
            rgba[y, x, 3] = 255

        # East shaded coastal limestone flank (x = 16 .. 31 - e_jut)
        for x in range(16, 32 - e_jut):
            src_x = (42 + (x - 16)) % 64
            base_c = tuple(int(v) for v in face_ref[y, src_x, :3])
            if x == 31 - e_jut:
                c = V_RGB[0] if y > 68 else V_RGB[1]
            elif x >= 29 - e_jut:
                c = shift_col(base_c, -2)
            else:
                c = shift_col(base_c, -1)
            rgba[y, x, :3] = c
            rgba[y, x, 3] = 255

    return rgba


# ---------------------------------------------------------------------------
# RIM (48x16 RGBA) — 0..15 NORTH, 16..31 WEST, 32..47 EAST COASTAL DUNE RIM
# ---------------------------------------------------------------------------
def render_rim_piece(seed: int = 9719) -> np.ndarray:
    """Render rim.png (48x16 RGBA): 0..15 north, 16..31 west, 32..47 east coastal sand-turf rim."""
    W, H = 48, 16
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    # 1) North coastal sand & dune-grass rim (x=0..15, y=0 outer north cliff edge fading inward)
    for x in range(16):
        wave = value_noise_periodic_x(x, 1.0, 16, 4.5, 4.0, seed)
        reach = 5 + int(round(wave * 2.2))
        for y in range(reach):
            if y == 0:
                col = D_RGB[0] if wave < 0.36 else D_RGB[1]
            elif y == 1:
                col = D_RGB[5] if wave > 0.40 else D_RGB[4]
            elif y == 2:
                col = D_RGB[4] if wave > 0.44 else D_RGB[3]
            elif y == 3:
                col = D_RGB[3] if ((x // 2) % 3 != 0) else D_RGB[2]
            else:
                col = D_RGB[2] if y == 4 else D_RGB[3]
            rgba[y, x, :3] = col
            rgba[y, x, 3] = 255

    # 2) West sunlit coastal dune rim (x=16..31, dx=x-16=0 outer west edge)
    for y in range(16):
        wave = value_noise_periodic_x(y, 2.0, 16, 4.5, 4.0, seed + 29)
        reach = 5 + int(round(wave * 2.2))
        for dx in range(reach):
            x = 16 + dx
            if dx == 0:
                col = D_RGB[1]
            elif dx == 1:
                col = D_RGB[5]
            elif dx == 2:
                col = D_RGB[5] if wave > 0.44 else D_RGB[4]
            elif dx == 3:
                col = D_RGB[3]
            else:
                col = D_RGB[3] if dx == 4 else D_RGB[2]
            rgba[y, x, :3] = col
            rgba[y, x, 3] = 255

    # 3) East shaded coastal dune rim (x=32..47, de=47-x=0 outer east edge)
    for y in range(16):
        wave = value_noise_periodic_x(y, 3.0, 16, 4.5, 4.0, seed + 59)
        reach = 5 + int(round(wave * 2.2))
        for de in range(reach):
            x = 47 - de
            if de == 0:
                col = V_RGB[2] if wave < 0.42 else D_RGB[0]
            elif de == 1:
                col = D_RGB[1] if wave > 0.38 else D_RGB[0]
            elif de == 2:
                col = D_RGB[2]
            elif de == 3:
                col = D_RGB[3] if wave > 0.48 else D_RGB[2]
            else:
                col = D_RGB[2]
            rgba[y, x, :3] = col
            rgba[y, x, 3] = 255

    return rgba


def _cleanup_binary_alpha(rgba: np.ndarray, y_start: int = 0) -> None:
    """Fill 1px pinholes and delete any isolated opaque pixel with <2 orthogonal opaque neighbors."""
    H, W, _ = rgba.shape
    op = rgba[:, :, 3] == 255
    for y in range(max(1, y_start), H - 1):
        for x in range(W):
            if not op[y, x]:
                xm = (x - 1) % W
                xp = (x + 1) % W
                if sum(int(v) for v in (op[y - 1, x], op[y + 1, x], op[y, xm], op[y, xp])) >= 3:
                    for ny, nx in ((y - 1, x), (y, xm), (y, xp), (y + 1, x)):
                        if op[ny, nx]:
                            rgba[y, x] = rgba[ny, nx]
                            op[y, x] = True
                            break
    for _ in range(6):
        op = rgba[:, :, 3] == 255
        changed = False
        for y in range(y_start, H):
            for x in range(W):
                if not op[y, x]:
                    continue
                n_orth = (
                    (1 if (y > 0 and op[y - 1, x]) else 0)
                    + (1 if (y + 1 < H and op[y + 1, x]) else 0)
                    + (1 if op[y, (x - 1) % W] else 0)
                    + (1 if op[y, (x + 1) % W] else 0)
                )
                if n_orth < 2:
                    rgba[y, x] = (0, 0, 0, 0)
                    changed = True
        if not changed:
            break


# ---------------------------------------------------------------------------
# DROP (64x48 RGBA) — ORGANIC SEA-CLIFF BOULDERS IN y=0..31 (y=32..47 ALPHA=0!)
# ---------------------------------------------------------------------------
def render_drop_piece(seed: int = 9817) -> np.ndarray:
    """Render drop.png (64x48 RGBA) satisfying S1 & S2:
      - `y = 30..47` is 100% transparent (`alpha = 0`, zero `(63,29)` 1px spur, zero `sheerPaint.ts` `r >= 32` speckle!).
      - Strictly monotonic luma decay from `face-48` row 47 (`~44..47`) -> `drop` row 0 (`V1/V2`, luma `<= 32`) ->
        `V1` (`y=5..15`) -> `V0` (`y=16..28`), ZERO bright horizontal sandwich band!
      - Asymmetric unequal diagonal cracks (`x ~ 12.5, 36.5, 52.0`, widths `24, 15.5, 24.5` — NOT a 20px grid!)
        and asymmetric gently undulating bottom outline (`y_end` in `21..28`, shallow `22` at `x=0/63`).
    """
    W, H = 64, 48
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    knots = [
        (0.0, 22.0),
        (9.0, 21.0),
        (17.5, 25.0),
        (24.5, 28.2),
        (32.0, 23.8),
        (38.5, 21.0),
        (47.0, 26.6),
        (56.0, 22.8),
        (64.0, 22.0),
    ]
    max_ys: list[int] = []
    for x in range(W):
        xf = float(x)
        ym = 22.0
        for i in range(len(knots) - 1):
            x0, y0 = knots[i]
            x1, y1 = knots[i + 1]
            if x0 <= xf <= x1:
                t = (xf - x0) / max(1e-6, x1 - x0)
                s = t * t * (3.0 - 2.0 * t)
                ym = y0 + (y1 - y0) * s
                break
        max_ys.append(max(21, min(29, int(round(ym)))))
    max_ys[0] = 22
    max_ys[W - 1] = 22

    crack_specs = [
        (12.5, 0.14, 1.35),
        (36.5, -0.16, 1.45),
        (52.0, 0.13, 1.25),
    ]

    for x in range(W):
        max_y = max_ys[x]
        xf = _periodic_seam_x(x, W)
        min_cd_top = min(abs(wrap_dx(xf, cx0, W)) for cx0, _, _ in crack_specs)
        belly = smoothstep(1.2, 4.5, min_cd_top)
        grain_x = (value_noise_periodic_x(xf, 2.5, W, 10.6, 4.0, seed + 17) - 0.5) * 0.22

        for y in range(max_y):
            crack_pen = 0.0
            for cx0, drift, cw in crack_specs:
                d_c = abs(wrap_dx(xf, cx0 + y * drift, W))
                if d_c < cw + 1.1:
                    crack_pen = max(crack_pen, (1.0 - d_c / (cw + 1.1)) * 1.35)

            dist_tip = max_y - 1 - y
            # Strictly monotonically decreasing function of y for every x (row-0 mean luma <= 32.0)!
            val = 0.14 + belly * 0.36 + grain_x - (y / 14.5) * 1.22 - crack_pen

            if dist_tip <= 2 or y >= 15:
                col = V_RGB[0]
            elif y == 0 and x == 24 and crack_pen == 0.0:
                col = V_RGB[3]
            elif val > 0.62 and y <= 2:
                col = V_RGB[2]
            elif val > -0.02 and y <= 14 and dist_tip >= 4:
                col = V_RGB[1]
            else:
                col = V_RGB[0]

            rgba[y, x, :3] = col
            rgba[y, x, 3] = 255

    _cleanup_binary_alpha(rgba, y_start=15)
    rgba[30:, :, :] = 0  # y=30..47 strictly 100% transparent!
    return rgba


# ---------------------------------------------------------------------------
# STAIRS-1 (32x80 OPAQUE) & STAIRS-2 (32x160 OPAQUE) — CARVED HARBOR LIMESTONE STEPS
# ---------------------------------------------------------------------------
def render_harbor_stairs(H: int, face_ref: np.ndarray, seed: int = 9907) -> np.ndarray:
    """Render stairs-1.png (32x80 opaque) or stairs-2.png (32x160 opaque).

    Carved Beodeul Harbor coastal chalk-limestone cliff steps:
      - Clean natural stone mid-landing on `stairs-2` (`y=75..84`) with ZERO teal gem/plaque/frame.
      - Clean sunlit bottom stone step (`y=H-5..H-2`) + crisp 1px dark contact shadow (`y=H-1`)
        with ZERO black trench at the foot!
    """
    W = 32
    rgba = np.zeros((H, W, 4), dtype=np.uint8)
    rgb = np.zeros((H, W, 3), dtype=np.uint8)

    # 1. Outer coastal chalk & dune-sand cliff shoulders from upper/mid face_ref (avoiding dark foot!)
    for y in range(H):
        fy = y if y < 66 else (20 + ((y - 20) % 46))
        fy = max(0, min(68, fy))
        for x in range(0, 6):
            rgb[y, x] = face_ref[fy, x, :3]
        for x in range(26, 32):
            rgb[y, x] = face_ref[fy, 64 - (32 - x), :3]
        if y == H - 1:
            for x in list(range(0, 6)) + list(range(26, 32)):
                rgb[y, x] = V_RGB[1]

    # 2. Carved harbor limestone seawall balustrades (x=5..7, x=24..26) — clean stone down to y=H-2!
    for y in range(5, H):
        if y == H - 1:
            for bx in (4, 5, 6, 7, 24, 25, 26, 27):
                rgb[y, bx] = V_RGB[1]
            continue

        blk_mod = (y - 5) % 16
        jut_l = 1 if (18 <= (y % 48) <= 28 and y < H - 6) else 0
        jut_r = 1 if (30 <= (y % 48) <= 40 and y < H - 6) else 0
        rgb[y, 4 + jut_l] = V_RGB[1]
        rgb[y, 27 - jut_r] = V_RGB[1]

        for bx in (5, 6, 7):
            if bx <= 4 + jut_l:
                continue
            if blk_mod == 0:
                col = R_RGB[1] if bx == 6 else V_RGB[2]
            elif blk_mod in (1, 2):
                col = R_RGB[6] if (blk_mod == 1 and bx in (5, 6)) else R_RGB[4]
            elif bx == 6 and blk_mod in (8, 9) and y < H - 14:
                col = B_RGB[3] if blk_mod == 8 else B_RGB[1]
            else:
                col = R_RGB[5] if bx == 5 else (R_RGB[3] if bx == 6 else R_RGB[1])
            rgb[y, bx] = col

        for bx in (24, 25, 26):
            if bx >= 27 - jut_r:
                continue
            if blk_mod == 0:
                col = R_RGB[0] if bx == 24 else V_RGB[2]
            elif blk_mod in (1, 2):
                col = R_RGB[4] if (blk_mod == 1 and bx == 24) else R_RGB[3]
            elif bx == 25 and blk_mod in (8, 9) and y < H - 14:
                col = B_RGB[2] if blk_mod == 8 else B_RGB[0]
            else:
                col = R_RGB[3] if bx == 24 else (R_RGB[2] if bx == 25 else R_RGB[1])
            rgb[y, bx] = col

    # 3. Top coastal dune-sand threshold & harbor driftwood newel posts (y=0..9, x=5..26)
    for y in range(0, 10):
        for x in range(5, 27):
            if x in (5, 26) and y <= 3:
                rgb[y, x] = D_RGB[4] if y <= 1 else D_RGB[2]
                continue
            if x in (6, 7, 24, 25):
                if y == 0:
                    rgb[y, x] = D_RGB[4] if x in (6, 24) else D_RGB[3]
                elif y == 1:
                    rgb[y, x] = B_RGB[4] if x in (6, 24) else B_RGB[3]
                elif y in (2, 3):
                    rgb[y, x] = B_RGB[3] if x in (6, 24) else B_RGB[1]
                elif y <= 7:
                    rgb[y, x] = R_RGB[4] if x in (6, 24) else R_RGB[2]
                else:
                    rgb[y, x] = R_RGB[1] if y == 8 else V_RGB[2]
                continue
            if x < 8 or x > 23:
                continue

            gr = hash2(x // 2, y, seed + 37)
            if y <= 1:
                if x in (8, 9, 22, 23):
                    col = D_RGB[4] if y == 0 else D_RGB[3]
                else:
                    col = D_RGB[5] if (10 <= x <= 21 and gr > 0.38) else D_RGB[4]
            elif y <= 5:
                if x in (8, 23) and y == 2:
                    col = D_RGB[2]
                elif x == 16 and y in (3, 4, 5):
                    col = R_RGB[3]
                else:
                    col = R_RGB[5] if (y <= 3 and gr > 0.36) else R_RGB[4]
            elif y == 6:
                col = R_RGB[6] if 10 <= x <= 21 else R_RGB[5]
            elif y == 7:
                col = R_RGB[3] if 9 <= x <= 22 else R_RGB[2]
            elif y == 8:
                col = R_RGB[1] if 9 <= x <= 22 else R_RGB[0]
            else:
                col = V_RGB[1]
            rgb[y, x] = col

    # 4. Carved harbor chalk-limestone steps (y=10..H-1, x=8..23, exact 5px per step!)
    step_h = 5
    for y in range(10, H):
        # Clean natural carved chalk-limestone mid-landing on stairs-2 (y = 75..84, ZERO teal gem/plaque!)
        if H == 160 and 75 <= y <= 84:
            ly = y - 75
            for x in range(8, 24):
                dx_c = abs(x - 15.5)
                gr = hash2(x // 2, ly + 31, seed + 99)
                is_joint = (x == 16 and 1 <= ly <= 7)
                if ly == 0:
                    col = R_RGB[3] if x == 8 else (R_RGB[6] if dx_c <= 5.6 else R_RGB[5])
                elif ly <= 3:
                    if x == 8:
                        col = R_RGB[2]
                    elif is_joint:
                        col = R_RGB[3]
                    else:
                        col = R_RGB[5] if (dx_c <= 5.5 and gr > 0.32) else R_RGB[4]
                elif ly <= 6:
                    if x in (8, 23) or is_joint:
                        col = R_RGB[2]
                    else:
                        col = R_RGB[4] if (dx_c <= 5.5 and gr > 0.32) else R_RGB[3]
                elif ly == 7:
                    col = R_RGB[6] if 10 <= x <= 21 else R_RGB[4]
                elif ly == 8:
                    col = R_RGB[1] if 9 <= x <= 22 else R_RGB[0]
                else:
                    col = V_RGB[1]
                rgb[y, x] = col
            continue

        # Clean sunlit bottom stone step (y = H-5 .. H-2) + crisp 1px dark contact shadow (y = H-1)
        if y >= H - 5:
            by = y - (H - 5)
            for x in range(8, 24):
                dx_c = abs(x - 15.5)
                gr = hash2(x // 2, by + 71, seed + 131)
                if by == 0:
                    col = R_RGB[3] if x == 8 else (R_RGB[6] if dx_c <= 5.6 else R_RGB[5])
                elif by == 1:
                    col = R_RGB[2] if x == 8 else (R_RGB[5] if (dx_c <= 5.6 and gr > 0.36) else R_RGB[4])
                elif by == 2:
                    col = R_RGB[2] if x in (8, 23) else (R_RGB[4] if (dx_c <= 5.0 and gr > 0.40) else R_RGB[3])
                elif by == 3:
                    col = R_RGB[1] if 9 <= x <= 22 else R_RGB[0]
                else:
                    col = V_RGB[1]
                rgb[y, x] = col
            continue

        adj_y = (y - 10) if (H < 160 or y < 75) else (y - 85)
        step_idx = adj_y // step_h
        ry = adj_y % step_h
        has_joint = (step_idx % 2 == 1)
        joint_x = 12 + ((step_idx * 5) % 8)

        for x in range(8, 24):
            dx_c = abs(x - 15.5)
            gr = hash2(x // 2, step_idx * 7 + ry, seed + 109)

            if ry == 0:
                if x == 8:
                    col = R_RGB[3]
                elif has_joint and x == joint_x:
                    col = R_RGB[3]
                elif dx_c <= 5.6:
                    col = R_RGB[6] if gr > 0.34 else R_RGB[5]
                else:
                    col = R_RGB[5] if gr > 0.42 else R_RGB[4]
            elif ry == 1:
                if x == 8:
                    col = R_RGB[2]
                elif has_joint and x == joint_x:
                    col = R_RGB[2]
                elif dx_c <= 5.6:
                    col = R_RGB[5] if gr > 0.46 else R_RGB[4]
                else:
                    col = R_RGB[3]
            elif ry == 2:
                if x in (8, 23):
                    col = R_RGB[1]
                else:
                    col = R_RGB[4] if (dx_c <= 4.8 and gr > 0.42) else R_RGB[3]
            elif ry == 3:
                col = R_RGB[0] if x in (8, 23) else R_RGB[1]
            else:
                col = V_RGB[1] if (x <= 9 or x == 23 or gr < 0.46) else V_RGB[2]

            rgb[y, x] = col

    rgba[:, :, :3] = rgb
    rgba[:, :, 3] = 255
    return rgba


# ---------------------------------------------------------------------------
# FALLS (192x64 RGBA) — 4-FRAME SPARKLING TURQUOISE-EMERALD SEA-CASCADE
# ---------------------------------------------------------------------------
def render_falls_piece(seed: int = 10013) -> np.ndarray:
    """Render falls.png (192x64 RGBA): 4 animated 48x64 frames of sparkling turquoise sea-cascade.

    Contract:
      - x_local = 7..40: foaming white-aqua surf crest y=0..15, turquoise-emerald cascade y=16..47
      - wide billowing sea-spray splash cloud y=48..63 across x_local = 1..46
        (overhanging the shaft by 6px on both left c=1..6 and right c=41..46!)
    """
    W, H = 192, 64
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    for frame in range(4):
        ox = frame * 48
        phase_y = frame * 8

        for lx in range(48):
            x = ox + lx

            # 1) Sparkling white-aqua & turquoise breaking sea-cascade crest (y=0..15, lx=7..40)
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
                        col = W_RGB[0] if (edge_l < 2 or edge_r < 3) else W_RGB[1]
                    elif y < 8:
                        if edge_r == 0:
                            col = W_RGB[0]
                        elif edge_r <= 2:
                            col = W_RGB[1]
                        elif rip > 0.30 and s_col > 0.54:
                            col = W_RGB[4]
                        elif rip > 0.08 or s_col > 0.44:
                            col = W_RGB[3]
                        else:
                            col = W_RGB[2] if s_col > 0.28 else W_RGB[1]
                    else:
                        if edge_r == 0:
                            col = W_RGB[0]
                        elif edge_r <= 2:
                            col = W_RGB[1] if s_col > 0.46 else W_RGB[0]
                        elif edge_l == 0:
                            col = W_RGB[2]
                        elif (s_col > 0.52 and 8 <= y <= 13) or (9 <= y <= 11 and rip > 0.08):
                            col = W_RGB[4]
                        elif s_col > 0.34 or rip > -0.18:
                            col = W_RGB[3]
                        elif s_col > 0.20:
                            col = W_RGB[2]
                        else:
                            col = W_RGB[1]
                    rgba[y, x, :3] = col
                    rgba[y, x, 3] = 255

            # 2) Cascading turquoise-emerald sea-water ribbons (y=16..47, lx=7..40, seamless 32px loop!)
            if 7 <= lx <= 40:
                edge_l = lx - 7
                edge_r = 40 - lx
                for y in range(16, 48):
                    py = (y - 16 - phase_y) % 32
                    s1 = value_noise_periodic_x(py, lx * 1.35, 32, 5.2, 2.3, seed + 13)
                    s2 = value_noise_periodic_x(py, lx * 0.75 + 6.0, 32, 10.0, 3.4, seed + 31)
                    flow = s1 * 0.64 + s2 * 0.36

                    if edge_r == 0:
                        col = W_RGB[0]
                    elif edge_r <= 2:
                        col = W_RGB[1] if flow > 0.44 else W_RGB[0]
                    elif edge_l == 0:
                        col = W_RGB[3] if flow > 0.48 else W_RGB[2]
                    else:
                        if flow > 0.69:
                            col = W_RGB[4]
                        elif flow > 0.53:
                            col = W_RGB[3]
                        elif flow > 0.36:
                            col = W_RGB[2]
                        elif flow > 0.21:
                            col = W_RGB[1]
                        else:
                            col = W_RGB[0]

                    rgba[y, x, :3] = col
                    rgba[y, x, 3] = 255

            # 3) Wide billowing turquoise surf & white sea-spray splash cloud across lx = 1..46!
            if 1 <= lx <= 46:
                u_sp = abs(lx - 23.5) / 22.5
                puff_wave = (
                    0.50 * math.sin(lx * 0.40 + frame * math.pi * 0.5)
                    + 0.35 * math.cos(lx * 0.74 - frame * math.pi * 0.5)
                )
                if 7 <= lx <= 40:
                    y_min = 48
                    y_max = int(round(61.6 + 1.5 * puff_wave - 1.2 * (u_sp ** 2)))
                else:
                    wing_d = (7 - lx) if lx < 7 else (lx - 40)  # 1..6
                    wt = (wing_d - 1.0) / 5.0
                    y_min = int(round(49.2 + 4.2 * (wt ** 1.15) - 0.6 * puff_wave * (1.0 - wt * 0.5)))
                    y_max = int(round(61.2 - 3.0 * (wt ** 1.10) + 0.8 * puff_wave * (1.0 - wt * 0.4)))

                y_min = max(48, y_min)
                y_max = min(64, max(y_min + 3, y_max))

                for y in range(y_min, y_max):
                    span = max(1.0, float(y_max - 1 - y_min))
                    dy_sp = (y - y_min) / span
                    bub = value_noise_2d(lx + frame * 3.5, y + frame * 1.5, 2.9, 2.4, seed + 73)
                    is_bot_rim = (y == y_max - 1)
                    is_outer_tip = (lx in (1, 46)) or (lx in (2, 45) and (y == y_min or is_bot_rim))

                    if is_bot_rim:
                        col = W_RGB[1] if (bub < 0.45 or lx <= 3 or lx >= 44) else W_RGB[2]
                    elif is_outer_tip:
                        col = W_RGB[2] if dy_sp > 0.55 else W_RGB[3]
                    elif y == y_min and (lx < 7 or lx > 40):
                        col = W_RGB[4] if bub > 0.34 else W_RGB[3]
                    elif dy_sp < 0.46:
                        col = W_RGB[4] if (bub > 0.28 or dy_sp < 0.24) else W_RGB[3]
                    elif dy_sp < 0.78:
                        col = W_RGB[4] if (bub > 0.54 and u_sp < 0.78) else (W_RGB[3] if bub > 0.26 else W_RGB[2])
                    else:
                        col = W_RGB[3] if (bub > 0.60 and u_sp < 0.65) else W_RGB[2]

                    rgba[y, x, :3] = col
                    rgba[y, x, 3] = 255

    return rgba


# ---------------------------------------------------------------------------
# CAVE-UPPER (32x32 RGBA) & CAVE-LOWER (32x48 RGBA) — NATURAL CRAGGY SEA GROTTO
# ---------------------------------------------------------------------------
def render_cave_pieces(seed: int = 10109) -> tuple[np.ndarray, np.ndarray]:
    """Render cave-upper.png (32x32 RGBA) & cave-lower.png (32x48 RGBA) satisfying S3:
      - NO bottom stone sill: dark sea-grotto mouth (`V0/V1`) stays open all the way down to `y=47` of `cave-lower`!
      - NO dark outer 1-2px rectangle border on `x=0..1` or `x=30..31`: outer chalk columns `x=0..7` & `x=24..31`
        use the exact same Dover-chalk boulder tones (`R4/R3/R2/R1/V3`) as `face-48`/`face-96` and transparent
        `alpha=0` above the irregular rocky arch top (`y=0..14` of `cave-upper`), blending onto cliff faces with zero frame!
      - Asymmetric uneven craggy jambs (`x_left` in `8..12`, `x_right` in `20..24`, `2..4px` boulder bulges) +
        4 curved interior depth zones (`V3 -> V2 -> V1 -> V0`).
    """
    W, H_FULL = 32, 80
    full = np.zeros((H_FULL, W, 4), dtype=np.uint8)

    cave_slabs = [
        ChalkButtress(cx=9.0,  cy=10.5, rx=7.0, ry=6.0, z=1.42, tilt=-0.06, arris_x=-0.10, ledge_y=-0.42, tone_bias=0.14),
        ChalkButtress(cx=16.5, cy=9.0,  rx=6.8, ry=5.8, z=1.48, tilt=0.05,  arris_x=-0.14, ledge_y=-0.44, tone_bias=0.12),
        ChalkButtress(cx=23.8, cy=11.0, rx=7.0, ry=6.2, z=1.28, tilt=-0.08, arris_x=-0.16, ledge_y=-0.40, tone_bias=-0.06),
        # Left craggy sea-grotto wall boulders (extend cleanly past x=0 with zero outer border!)
        ChalkButtress(cx=4.5,  cy=23.5, rx=7.8, ry=7.5, z=1.46, tilt=0.06,  arris_x=0.04,  ledge_y=-0.44, tone_bias=0.12, flint_band=True),
        ChalkButtress(cx=2.5,  cy=35.5, rx=7.4, ry=7.8, z=1.32, tilt=-0.06, arris_x=-0.05, ledge_y=-0.42, tone_bias=0.04),
        ChalkButtress(cx=5.5,  cy=48.5, rx=8.0, ry=8.4, z=1.50, tilt=0.06,  arris_x=0.06,  ledge_y=-0.45, tone_bias=0.10),
        ChalkButtress(cx=2.8,  cy=61.5, rx=7.4, ry=7.8, z=1.30, tilt=-0.05, arris_x=-0.06, ledge_y=-0.42, tone_bias=0.02),
        ChalkButtress(cx=4.5,  cy=73.5, rx=7.8, ry=7.2, z=1.38, tilt=0.05,  arris_x=0.02,  ledge_y=-0.42, tone_bias=0.04),
        # Right craggy sea-grotto wall boulders (extend cleanly past x=31 with zero outer border!)
        ChalkButtress(cx=27.2, cy=25.5, rx=7.8, ry=7.6, z=1.36, tilt=-0.06, arris_x=-0.16, ledge_y=-0.42, tone_bias=-0.04),
        ChalkButtress(cx=29.2, cy=38.5, rx=7.4, ry=7.8, z=1.24, tilt=0.06,  arris_x=-0.18, ledge_y=-0.40, tone_bias=-0.08),
        ChalkButtress(cx=26.2, cy=52.0, rx=8.0, ry=8.4, z=1.40, tilt=-0.06, arris_x=-0.14, ledge_y=-0.42, tone_bias=-0.02, flint_band=True),
        ChalkButtress(cx=29.0, cy=64.0, rx=7.4, ry=7.6, z=1.22, tilt=0.05,  arris_x=-0.18, ledge_y=-0.40, tone_bias=-0.08),
        ChalkButtress(cx=27.4, cy=74.0, rx=7.6, ry=7.0, z=1.28, tilt=-0.05, arris_x=-0.15, ledge_y=-0.40, tone_bias=-0.06),
    ]

    b_idx = np.zeros((H_FULL, W), dtype=np.int32)
    b_margin = np.zeros((H_FULL, W), dtype=np.float32)
    b_grain = np.zeros((H_FULL, W), dtype=np.float32)
    b_micro = np.zeros((H_FULL, W), dtype=np.float32)
    for yf in range(H_FULL):
        for x in range(W):
            bi, _, _, margin, _, gr_b, mc_b = chalk_slab_field(
                x, yf, cave_slabs, seed + 31, period_x=W, periodic=False
            )
            b_idx[yf, x] = bi
            b_margin[yf, x] = margin
            b_grain[yf, x] = gr_b
            b_micro[yf, x] = mc_b

    arch_top: list[int] = []
    for x in range(W):
        nx = (x - 15.5) / 16.0
        jag = 1.1 * math.sin(x * 0.64 + 0.5) + 0.7 * math.cos(x * 1.12 + 1.3)
        top_y = int(round(2.5 + 12.2 * (nx * nx) + jag))
        arch_top.append(max(1, min(15, top_y)))

    for yf in range(H_FULL):
        bulge_l = (
            1.45 * math.sin(yf * 0.21 + 0.5)
            + 0.85 * math.cos(yf * 0.39 + 1.5)
            + (value_noise_2d(8.0, yf, 3.8, 4.6, seed + 53) - 0.5) * 1.4
        )
        bulge_r = (
            1.45 * math.sin(yf * 0.19 + 2.6)
            + 0.85 * math.cos(yf * 0.36 + 0.6)
            + (value_noise_2d(23.0, yf, 3.8, 4.6, seed + 89) - 0.5) * 1.4
        )
        x_left_wall = 9.7 + max(-2.0, min(2.2, bulge_l))
        x_right_wall = 22.1 + max(-2.2, min(2.0, bulge_r))

        for x in range(W):
            if yf < arch_top[x]:
                continue

            is_right = x >= 16
            gr = value_noise_2d(x, yf, 3.4, 2.8, seed + 19)

            xc = (x - 15.8) / 7.8
            ceil_jag = (
                1.05 * math.sin(x * 0.60 + 0.8)
                + (value_noise_2d(x, 17.0, 3.0, 3.0, seed + 113) - 0.5) * 1.9
            )
            if abs(xc) < 1.18:
                y_ceil = 15.2 + 11.8 * (1.0 - math.sqrt(max(0.0, 1.0 - min(1.0, xc * xc)))) + ceil_jag * 0.75
            else:
                y_ceil = 29.5

            in_opening = (
                (yf >= y_ceil)
                and (x >= x_left_wall)
                and (x <= x_right_wall)
            )

            if in_opening:
                d_l = max(0.05, x - x_left_wall)
                d_r = max(0.05, x_right_wall - x)
                d_c = max(0.05, (yf - y_ceil) * 0.68)

                inv_d2 = (1.0 / ((d_l + 0.75) ** 2)) + (1.0 / ((d_r + 0.75) ** 2)) + (1.0 / ((d_c + 0.75) ** 2))
                d_vault = (1.0 / math.sqrt(inv_d2)) - 0.50
                wall_wave = (value_noise_2d(x * 0.85, yf * 0.80, 4.6, 4.4, seed + 151) - 0.5) * 1.35
                sun_reach = max(0.0, (16.5 - x) * 0.14 + (38.0 - yf) * 0.03)
                d_eff = d_vault + wall_wave - sun_reach

                fiss1 = abs((yf - 31.0) - (x - 9.0) * 0.60 - math.sin(x * 0.4) * 0.8)
                fiss2 = abs((yf - 56.0) + (x - 22.0) * 0.55 - math.cos(yf * 0.2) * 0.8)

                if d_eff < 0.92:
                    col = V_RGB[3] if (not is_right and yf < 72 and d_l <= d_r + 1.2) else V_RGB[2]
                elif d_eff < 1.95:
                    col = V_RGB[1] if (fiss1 < 0.65 and 25 <= yf <= 38) else V_RGB[2]
                elif d_eff < 3.15:
                    if (fiss1 < 0.70 and 25 <= yf <= 39) or (fiss2 < 0.70 and 49 <= yf <= 63):
                        col = V_RGB[0]
                    else:
                        col = V_RGB[1]
                else:
                    col = V_RGB[0]
            else:
                col = shade_chalk_cliff_pixel(
                    x, yf, W, H_FULL, cave_slabs, b_idx, b_margin, b_grain, b_micro,
                    foot_start=72.0, foot_span=10.0, seed=seed + 31, periodic=False,
                    global_bias=(0.06 if not is_right else -0.08),
                    overhang_y=2.0,
                )
                near_mouth_l = (x < x_left_wall) and (x_left_wall - x <= 1.6) and (yf >= y_ceil - 1.0)
                near_mouth_r = (x > x_right_wall) and (x - x_right_wall <= 1.5) and (yf >= y_ceil - 1.0)
                near_arch = (yf < y_ceil) and (y_ceil - yf <= 1.6) and (x_left_wall - 1.2 <= x <= x_right_wall + 1.2)
                if near_arch and col not in (V_RGB[0], V_RGB[1]):
                    col = V_RGB[1] if is_right else R_RGB[0]
                elif near_mouth_l and col not in (V_RGB[0], V_RGB[1], V_RGB[2]):
                    col = R_RGB[5] if gr > 0.44 else R_RGB[4]
                elif near_mouth_r and col not in (V_RGB[0], V_RGB[1]):
                    col = V_RGB[2] if gr < 0.45 else R_RGB[0]

            full[yf, x, :3] = col
            full[yf, x, 3] = 255

    _cleanup_binary_alpha(full, y_start=0)
    return full[:32].copy(), full[32:80].copy()


# ---------------------------------------------------------------------------
# LADDER (32x64 RGBA), VINE (16x64 RGBA), BRIDGE (80x48 RGBA)
# ---------------------------------------------------------------------------
def render_ladder_piece() -> np.ndarray:
    """Render ladder.png (32x64 RGBA): Beodeul harbor driftwood & tarred hemp rope ladder.

    Zones (sheerPaint.ts contract):
      - y = 0..15:  Harbor driftwood mooring pegs & coiled tarred hemp rope on rim (y=0..3 transparent)
      - y = 16..47: Exact 32px vertical repeat (tarred hemp side ropes x=8..10 & x=21..23, driftwood rungs every 8px)
      - y = 48..63: Bottom 16px rungs & knotted rope tails above tidal surf
    """
    W, H = 32, 64
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    def put(x: int, y: int, c: tuple[int, int, int]) -> None:
        if 0 <= x < W and 0 <= y < H:
            rgba[y, x, :3] = c
            rgba[y, x, 3] = 255

    # 1. Top harbor driftwood mooring stakes & tarred hemp rope coils (y = 4..15)
    for rx0 in (8, 21):
        put(rx0 + 1, 4, B_RGB[4])
        put(rx0 + 2, 4, B_RGB[3])
        for y in range(5, 10):
            put(rx0, y, B_RGB[3] if y <= 7 else B_RGB[2])
            put(rx0 + 1, y, B_RGB[4] if y in (5, 6) else B_RGB[1])
            put(rx0 + 2, y, B_RGB[1] if y <= 7 else B_RGB[0])
            put(rx0 + 3, y, V_RGB[1])
        # Braided tarred hemp rope curving over the sandy coastal cliff lip (y = 10..15)
        for y in range(10, 16):
            twist = (y % 4 < 2)
            put(rx0 - 1, y, V_RGB[2])
            put(rx0, y, B_RGB[3] if twist else B_RGB[2])
            put(rx0 + 1, y, B_RGB[1] if twist else B_RGB[0])
            put(rx0 + 2, y, B_RGB[0])
            put(rx0 + 3, y, V_RGB[1])

    # Small wind-blown sandy marram tuft beside left mooring stake
    for lx, ly, lc in ((6, 8, D_RGB[3]), (7, 7, D_RGB[4]), (7, 8, D_RGB[2]), (6, 9, D_RGB[1])):
        put(lx, ly, lc)

    # 2. Vertical braided tarred hemp side ropes (y = 16..61, exact 32px periodic in y=16..47!)
    for y in range(16, 62):
        for rx0 in (8, 21):
            if y >= 60:
                put(rx0, y, B_RGB[1] if y == 60 else B_RGB[0])
                put(rx0 + 1, y, B_RGB[0] if y == 60 else V_RGB[1])
                if y == 60:
                    put(rx0 + 2, y, V_RGB[1])
                continue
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

    # 3. Salt-bleached harbor driftwood rungs lashed every 8px (y = 18, 26, 34, 42, 50, 58)
    for ry0 in (18, 26, 34, 42, 50, 58):
        for x in range(7, 25):
            if x in (8, 9, 21, 22):
                # Dark tarred hemp seizing knot binding driftwood rung!
                put(x, ry0 - 1, B_RGB[2] if x in (8, 21) else B_RGB[1])
                put(x, ry0, B_RGB[1] if x in (8, 21) else B_RGB[0])
                put(x, ry0 + 1, B_RGB[0])
                put(x, ry0 + 2, V_RGB[1])
            elif x in (7, 24):
                # Protruding weathered driftwood rung tip
                put(x, ry0, B_RGB[3] if x == 7 else B_RGB[1])
                put(x, ry0 + 1, B_RGB[1] if x == 7 else B_RGB[0])
                put(x, ry0 + 2, V_RGB[1])
            elif x in (10, 23):
                put(x, ry0, B_RGB[3] if x == 10 else B_RGB[1])
                put(x, ry0 + 1, B_RGB[1] if x == 10 else B_RGB[0])
                put(x, ry0 + 2, V_RGB[1])
            else:
                # Sun-bleached salt-weathered driftwood stave (x=11..20)
                grain_dip = (x in (14, 17))
                put(x, ry0 - 1, V_RGB[2])
                put(x, ry0, B_RGB[3] if grain_dip else B_RGB[4])
                put(x, ry0 + 1, B_RGB[1] if grain_dip else B_RGB[2])
                put(x, ry0 + 2, V_RGB[1])

    return rgba


def render_vine_piece() -> np.ndarray:
    """Render vine.png (16x64 RGBA): thick Beodeul coastal kelp & sea-samphire cliff ivy.

    Zones (sheerPaint.ts contract):
      - y = 0..15:  Coastal dune-turf & sea-kelp holdfast rosette anchored at cliff rim
      - y = 16..47: Exact 32px vertical periodic braided kelp/ivy stalk + wavy sea-kelp fronds
      - y = 48..63: Tapered trailing sea-kelp frond tip
    """
    W, H = 16, 64
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    def put(x: int, y: int, c: tuple[int, int, int]) -> None:
        if 0 <= x < W and 0 <= y < H:
            rgba[y, x, :3] = c
            rgba[y, x, 3] = 255

    # 1. Coastal holdfast crown & sea-samphire rosette at dune rim (y = 5..15)
    for y in range(5, 16):
        cx = 7 + int(round(math.sin((y - 16) * 2.0 * math.pi / 16.0) * 1.3))
        if y == 5:
            put(cx - 1, y, D_RGB[3])
            put(cx, y, D_RGB[4])
            put(cx + 1, y, D_RGB[2])
        elif y <= 9:
            put(cx - 2, y, W_RGB[1])
            put(cx - 1, y, W_RGB[2] if y <= 7 else D_RGB[2])
            put(cx, y, D_RGB[3] if y == 6 else W_RGB[1])
            put(cx + 1, y, W_RGB[0])
            put(cx + 2, y, V_RGB[1])
        else:
            put(cx - 1, y, V_RGB[2])
            put(cx, y, D_RGB[1] if y % 3 == 0 else W_RGB[1])
            put(cx + 1, y, W_RGB[0])
            put(cx + 2, y, V_RGB[1])

    # Arching coastal sea-ivy / kelp collar blades at cliff lip (y = 9..13)
    for dx, dy, c in (
        (-3, 10, W_RGB[2]), (-2, 10, W_RGB[3]), (-3, 11, W_RGB[1]), (-2, 11, W_RGB[0]), (-2, 12, V_RGB[1]),
        (2, 11, W_RGB[2]), (3, 11, W_RGB[1]), (3, 12, W_RGB[0]), (2, 12, V_RGB[1]),
    ):
        put(7 + dx, dy, c)

    # 2. Seamless 32px periodic braided coastal kelp-ivy vine (y=16..47) + trailing frond tip (y=48..62)
    for y in range(16, 63):
        phase = ((y - 16) % 32) * (2.0 * math.pi / 16.0)
        cx = 7 + int(round(math.sin(phase) * 1.4))

        if y >= 58:
            if y <= 60:
                put(cx, y, W_RGB[2] if y == 58 else W_RGB[1])
                put(cx + 1, y, W_RGB[0])
                put(cx + 2, y, V_RGB[1])
            else:
                put(cx, y, W_RGB[1] if y == 61 else W_RGB[0])
                put(cx + 1, y, V_RGB[1])
            continue

        # Braided woody dune-stem & deep marine teal kelp stalk + cliff shadow
        tw = (y - 16) % 4
        put(cx - 1, y, V_RGB[2])
        if tw in (0, 1):
            put(cx, y, W_RGB[1] if tw == 0 else D_RGB[1])
            put(cx + 1, y, W_RGB[0] if tw == 0 else B_RGB[0])
        else:
            put(cx, y, W_RGB[2] if tw == 2 else D_RGB[0])
            put(cx + 1, y, W_RGB[0])
        put(cx + 2, y, V_RGB[1])

        # Ribbon-like coastal kelp / sea-ivy fronds alternating left & right every 8px (period-32 aligned!)
        py32 = (y - 16) % 32
        if py32 in (1, 9, 17, 25) and y < 55:
            side = -1 if (py32 in (1, 17)) else 1
            if side < 0:
                put(cx - 2, y - 1, W_RGB[3])
                put(cx - 3, y - 1, W_RGB[2])
                put(cx - 2, y, W_RGB[2])
                put(cx - 3, y, W_RGB[1])
                put(cx - 4, y + 1, W_RGB[2])
                put(cx - 3, y + 1, W_RGB[1])
                put(cx - 2, y + 1, W_RGB[0])
                put(cx - 4, y + 2, W_RGB[0])
                put(cx - 3, y + 2, V_RGB[1])
            else:
                put(cx + 2, y - 1, W_RGB[2])
                put(cx + 3, y, W_RGB[2])
                put(cx + 2, y, W_RGB[1])
                put(cx + 4, y + 1, W_RGB[1])
                put(cx + 3, y + 1, W_RGB[0])
                put(cx + 2, y + 1, W_RGB[0])
                put(cx + 4, y + 2, V_RGB[1])
                put(cx + 3, y + 2, V_RGB[1])

        # Golden-olive coastal samphire berry/leaf cluster on opposite nodes (py32 = 5, 13, 21, 29)
        if py32 in (5, 13, 21, 29) and y < 56:
            side = 1 if (py32 in (5, 21)) else -1
            if side < 0:
                put(cx - 2, y, D_RGB[3])
                put(cx - 3, y + 1, D_RGB[2])
                put(cx - 2, y + 1, D_RGB[0])
                put(cx - 3, y + 2, V_RGB[1])
            else:
                put(cx + 2, y, D_RGB[2])
                put(cx + 3, y + 1, D_RGB[1])
                put(cx + 2, y + 1, D_RGB[0])
                put(cx + 3, y + 2, V_RGB[1])

    return rgba


def render_bridge_piece() -> np.ndarray:
    """Render bridge.png (80x48 RGBA): Beodeul harbor salt-bleached driftwood & tarred hemp rope bridge.

    Exact sheerPaint.ts coordinates:
      - x = 0..31:  Left harbor pier driftwood pilings / mooring bollards (x=6..11) + left approach
      - x = 32..47: Center 16px horizontally repeating driftwood plank & rope suspension span
      - x = 48..79: Right approach + right harbor pier driftwood pilings (x=68..73)
      - y = 18..37: Salt-bleached harbor driftwood walkable plank deck (20px tall)
    """
    W, H = 80, 48
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    def put(x: int, y: int, c: tuple[int, int, int]) -> None:
        if 0 <= x < W and 0 <= y < H:
            rgba[y, x, :3] = c
            rgba[y, x, 3] = 255

    def rope_catenary_y(x: int, base_y: float) -> int:
        # Braided harbor hemp hawser rope: periodic mod 16 across x=24..55, sweeping up to pier bollards!
        if x < 24:
            t = (24 - x) / 14.0
            return int(round(base_y - min(1.3, max(0.0, t)) * 3.1))
        elif x > 55:
            t = (x - 55) / 14.0
            return int(round(base_y - min(1.3, max(0.0, t)) * 3.1))
        else:
            return int(round(base_y - 0.55 * math.cos(2.0 * math.pi * (x - 32) / 16.0)))

    # 1. Back braided harbor hemp hawser handrail & vertical suspender ropes (y ~ 6..17)
    for x in range(10, 70):
        ry = rope_catenary_y(x, 8.8)
        tw = (x % 4 < 2)
        put(x, ry - 1, B_RGB[4] if tw else B_RGB[3])
        put(x, ry, B_RGB[2] if tw else B_RGB[1])
        put(x, ry + 1, B_RGB[0])

        # Vertical tarred hemp suspender lines every 8px (x % 8 in (3, 4) -> periodic mod 16!)
        xm8 = x % 8
        if 14 <= x <= 65 and xm8 in (3, 4):
            for sy in range(ry + 2, 18):
                stw = ((sy + x) % 2 == 0)
                col = (B_RGB[3] if stw else B_RGB[2]) if xm8 == 3 else (B_RGB[1] if stw else B_RGB[0])
                put(x, sy, col)
            if xm8 == 4:
                for sy in range(ry + 2, 18):
                    put(x + 1, sy, V_RGB[1])

    # 2. Walkable salt-bleached harbor driftwood plank deck (y = 18..37, x = 8..71)
    #    4 vertical driftwood planks per 16px span (each 4px wide: 1px gap + 3px weathered plank!)
    for x in range(8, 72):
        xm4 = x % 4
        xm16 = (x - 32) % 16
        plank_id = xm16 // 4  # 0..3 periodic across 16px center span!
        is_gap = (xm4 == 0) and (12 <= x <= 68)
        grain_knot_y = (25, 30, 27, 24)[plank_id]

        for y in range(18, 38):
            if y in (20, 21, 34, 35):
                # Continuous horizontal tarred hemp rope stringers lashing all driftwood planks!
                is_knot = (xm4 in (1, 2))
                if y in (20, 34):
                    col = B_RGB[3] if is_knot else B_RGB[1]
                else:
                    col = B_RGB[1] if is_knot else B_RGB[0]
            elif is_gap:
                # Deep marine purple-navy abyss slit between driftwood deck planks
                col = V_RGB[0] if (22 <= y <= 33) else V_RGB[1]
            else:
                bleached_plank = (plank_id in (0, 2))
                if y == 18:
                    col = B_RGB[4] if xm4 in (1, 2) else B_RGB[2]
                elif y == 19:
                    col = B_RGB[3] if xm4 in (1, 2) else B_RGB[1]
                elif y == grain_knot_y and xm4 == 2:
                    # Subtle weathered driftwood knot/peg detail!
                    col = B_RGB[1]
                elif y == 36:
                    col = B_RGB[3] if xm4 in (1, 2) else B_RGB[1]
                elif y == 37:
                    col = B_RGB[1] if xm4 == 1 else B_RGB[0]
                else:
                    if xm4 == 1:
                        col = B_RGB[4] if (bleached_plank and 22 <= y <= 31) else B_RGB[3]
                    elif xm4 == 2:
                        col = B_RGB[3] if bleached_plank else B_RGB[2]
                    else:
                        col = B_RGB[1] if (22 <= y <= 32) else B_RGB[0]
            put(x, y, col)

        # Heavy tarred harbor stringer timber & knotted rope loops underneath deck (y=38..41, periodic mod 16!)
        put(x, 38, B_RGB[0] if not is_gap else V_RGB[1])
        put(x, 39, V_RGB[1] if not is_gap else V_RGB[0])
        if (x % 8 in (3, 4)) and 14 <= x <= 65:
            put(x, 40, B_RGB[1] if (x % 8 == 3) else B_RGB[0])
            put(x, 41, V_RGB[1])

    # 3. Foreground front braided hemp hawser handrail & short vertical lashings (y ~ 33..37)
    for x in range(10, 70):
        fy = rope_catenary_y(x, 33.8)
        tw = ((x + 1) % 4 < 2)
        put(x, fy - 1, B_RGB[4] if tw else B_RGB[3])
        put(x, fy, B_RGB[2] if tw else B_RGB[1])
        put(x, fy + 1, B_RGB[0])
        if 14 <= x <= 65 and (x % 8 in (3, 4)):
            for sy in range(fy + 2, 37):
                put(x, sy, B_RGB[2] if (x % 8 == 3) else B_RGB[0])

    # 4. Heavy harbor pier driftwood bollards with coiled hemp hawser collars & limestone base sockets!
    for px0 in (6, 68):
        for py0, py1 in ((3, 20), (26, 45)):
            for y in range(py0, py1 + 1):
                rel = y - py0
                for dx in range(6):
                    x = px0 + dx
                    if rel == 0 and dx in (0, 5):
                        continue

                    if rel == 0:
                        # Salt-bleached chamfered harbor bollard crown
                        col = B_RGB[4] if dx <= 2 else B_RGB[3]
                    elif rel == 1:
                        col = B_RGB[4] if dx == 1 else (B_RGB[3] if dx in (2, 3) else B_RGB[1])
                    elif rel in (4, 5, 6) and 1 <= dx <= 4:
                        # Coiled tarred hemp mooring hawser wrapped tight around bollard neck!
                        col = B_RGB[3] if (rel == 4 and dx <= 2) else (B_RGB[1] if dx <= 3 else B_RGB[0])
                    elif y >= py1 - 2 and 1 <= dx <= 4:
                        # Chiseled coastal chalk-limestone anchor collar at cliff rim
                        col = R_RGB[4] if dx <= 2 else R_RGB[1]
                    elif y == py1:
                        col = V_RGB[1]
                    else:
                        if dx == 0:
                            col = V_RGB[2]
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

        # Wind-blown sandy dune-grass tuft nestled against front harbor bollard base
        lx0 = px0 - 1 if px0 < 40 else px0 + 4
        for dx, dy, lc in (
            (0, 42, D_RGB[4]), (1, 42, D_RGB[3]), (0, 43, D_RGB[2]), (1, 43, D_RGB[1]),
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
    """Build a crisp 2x pixel-art contact sheet showcasing seamless 256px Beodeul coastal cliffs + all 19 pieces."""
    CW, CH = 980, 816
    sheet = Image.new("RGBA", (CW, CH), (18, 19, 36, 255))
    draw = ImageDraw.Draw(sheet)

    def paste_2x(arr: np.ndarray, x: int, y: int, label: str | None = None, checker: bool = True) -> None:
        h, w, _ = arr.shape
        w2, h2 = w * 2, h * 2
        if checker:
            chk = np.zeros((h2, w2, 4), dtype=np.uint8)
            yy, xx = np.indices((h2, w2))
            c_mask = ((xx // 8) + (yy // 8)) % 2 == 0
            chk[c_mask] = (38, 45, 68, 255)
            chk[~c_mask] = (26, 31, 50, 255)
            bg = Image.fromarray(chk, "RGBA")
            sheet.paste(bg, (x, y))
        im2 = Image.fromarray(arr, "RGBA").resize((w2, h2), Image.Resampling.NEAREST)
        sheet.paste(im2, (x, y), im2)
        draw.rectangle([x - 1, y - 1, x + w2, y + h2], outline=(81, 93, 117, 255), width=1)
        if label:
            draw.text((x, y - 13), label, fill=(224, 209, 166, 255))

    draw.text(
        (16, 10),
        "Beodeul Sheer Biome #2: BEODEUL HARBOR COASTAL CHALK & SEA-LIMESTONE CLIFFS (sheer-beodeul-coast) - 19-Piece Kit (2x)",
        fill=(240, 230, 200, 255),
    )

    # Palette swatch bar
    sx = 16
    for ramp_name, ramp in [
        ("V", MARINE_VOID),
        ("R", CHALK_STONE),
        ("D", DUNE_TURF),
        ("W", SEA_SPRAY),
        ("B", DRIFTWOOD),
    ]:
        draw.text((sx, 28), ramp_name, fill=(188, 196, 206, 255))
        sx += 12
        for c in ramp:
            rgb = hx(c)
            draw.rectangle([sx, 28, sx + 12, 40], fill=(*rgb, 255), outline=(18, 19, 36, 255))
            sx += 13
        sx += 10

    # Row 1: Seamless 256px Beodeul Coastal Chalk Wall + individual face-96-a, b, c
    pano_96 = np.concatenate(
        [pieces["face-96-a"], pieces["face-96-b"], pieces["face-96-c"], pieces["face-96-a"]], axis=1
    )
    paste_2x(pano_96, 16, 62, "Seamless 256px Beodeul Coastal Chalk Wall: [face-96-a | face-96-b | face-96-c | face-96-a]", checker=False)
    paste_2x(pieces["face-96-a"], 552, 62, "face-96-a", checker=False)
    paste_2x(pieces["face-96-b"], 692, 62, "face-96-b", checker=False)
    paste_2x(pieces["face-96-c"], 832, 62, "face-96-c", checker=False)

    # Row 2: face-48 seamless bluff + drop + falls (4-frame)
    pano_48 = np.concatenate([pieces["face-48-a"], pieces["face-48-b"], pieces["face-48-a"]], axis=1)
    paste_2x(pano_48, 16, 276, "Seamless 1-Tier Coastal Bluff: [face-48-a | face-48-b | face-48-a]", checker=False)
    paste_2x(pieces["drop"], 418, 276, "drop (64x48)")
    paste_2x(pieces["falls"], 568, 276, "falls (192x64 - 4-frame turquoise sea-cascade)")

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

    # 1. face-96-a, face-96-b, face-96-c (64x96 opaque, mutually seamless — zero copied gold barnacle stickers!)
    pieces["face-96-a"] = render_face_panel(
        64, 96, build_slabs_96_a(),
        tuft_specs=[],
        variant=0, seed=9101,
    )
    pieces["face-96-b"] = render_face_panel(
        64, 96, build_slabs_96_b(),
        tuft_specs=[],
        variant=1, seed=9211,
        shell_fleck=None,
    )
    pieces["face-96-c"] = render_face_panel(
        64, 96, build_slabs_96_c(),
        tuft_specs=[],
        variant=2, seed=9323,
    )

    # 2. face-48-a, face-48-b (64x48 opaque, mutually seamless with distinct edge slabs & zero barnacle stickers!)
    pieces["face-48-a"] = render_face_panel(
        64, 48, build_slabs_48_a(),
        tuft_specs=[],
        variant=0, seed=9419,
    )
    pieces["face-48-b"] = render_face_panel(
        64, 48, build_slabs_48_b(),
        tuft_specs=[],
        variant=1, seed=9521,
    )

    # 3. lobe.png (64x96 RGBA) & lobe-96.png (64x128 RGBA) — strictly transparent top plateau cap!
    pieces["lobe"] = render_lobe_piece(H=96, rock_span=62, seed=9607)
    pieces["lobe-96"] = render_lobe_piece(H=128, rock_span=96, seed=9721)

    # 4. corner.png (64x96 RGBA), side.png (32x96 RGBA), rim.png (48x16 RGBA), drop.png (64x48 RGBA)
    pieces["corner"] = render_corner_piece(seed=9803)
    pieces["side"] = render_side_piece(pieces["face-96-a"], seed=9857)
    pieces["rim"] = render_rim_piece(seed=9901)
    pieces["drop"] = render_drop_piece(seed=9953)

    # 5. stairs-1.png (32x80 opaque) & stairs-2.png (32x160 opaque)
    pieces["stairs-1"] = render_harbor_stairs(80, pieces["face-96-a"], seed=10009)
    pieces["stairs-2"] = render_harbor_stairs(160, pieces["face-96-b"], seed=10051)

    # 6. falls.png (192x64 RGBA — 4-frame sparkling turquoise sea-cascade)
    pieces["falls"] = render_falls_piece(seed=10111)

    # 7. cave-upper.png (32x32 RGBA) & cave-lower.png (32x48 RGBA)
    cave_up, cave_lo = render_cave_pieces(seed=10177)
    pieces["cave-upper"] = cave_up
    pieces["cave-lower"] = cave_lo

    # 8. ladder.png (32x64 RGBA), vine.png (16x64 RGBA), bridge.png (80x48 RGBA)
    pieces["ladder"] = render_ladder_piece()
    pieces["vine"] = render_vine_piece()
    pieces["bridge"] = render_bridge_piece()

    # Save all 19 PNGs & verify strict Beodeul Coast Fable-DNA metrics
    print(f"=== Beodeul Coast Sheer Cliff 19-Piece Kit Gate ({OUT_DIR.relative_to(ROOT)}) ===")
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
            if not (18.0 <= m["dark_pct"] <= 36.0):
                errs.append(f"dark_pct={m['dark_pct']}% out of [18,36]")
            if not (8.5 <= m["adj_dl"] <= 20.0):
                errs.append(f"adj_dl={m['adj_dl']} out of [8.5,20.0]")
            if m["wrap_dl"] > 3.5:
                errs.append(f"wrap_dl={m['wrap_dl']} > 3.5")

        if name == "drop":
            y32_opaque = int(np.sum(arr[32:, :, 3] > 0))
            if y32_opaque > 0:
                errs.append(f"drop_y32_not_transparent({y32_opaque}px)")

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
    if max(ab, bc, ca, ab48, ba48) > 3.5:
        print("  [FAIL] Cross-panel wrap_dl exceeded 3.5 threshold!")
        all_ok = False

    # Save ramps.json (11-step dark-to-light coastal chalk-limestone rock ramp V + R)
    rock_ramp = MARINE_VOID + CHALK_STONE
    ramps_doc = {
        "style": "sheer-beodeul-coast",
        "rock": rock_ramp,
        "ramps": {
            "rock": rock_ramp,
            "dark": MARINE_VOID,
            "chalk": CHALK_STONE,
            "dune": DUNE_TURF,
            "water": SEA_SPRAY,
            "driftwood": DRIFTWOOD,
        },
    }
    ramps_path = BIOME_DIR / "ramps.json"
    ramps_path.write_text(json.dumps(ramps_doc, indent=2) + "\n", encoding="utf-8")
    print(f"  [SAVE] {ramps_path.relative_to(ROOT)} (rock={len(rock_ramp)} steps)")

    # Save 2x contact sheet in BOTH BIOME_DIR and OUT_DIR ("sheer/")
    for sheet_path in (BIOME_DIR / "beodeul_coast_kit_2x.png", OUT_DIR / "beodeul_coast_kit_2x.png"):
        build_contact_sheet_2x(pieces, sheet_path)
        print(f"  [SAVE] {sheet_path.relative_to(ROOT)}")

    if not all_ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
