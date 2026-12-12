#!/usr/bin/env python3
"""100% Original Fable-DNA 64x96 Monumental Sheer Cliff 19-Piece Kit —
Beodeul Sheer Biome #3: Beodeul Willow-Forest & Clover-Moss Ravine (`sheer-beodeul-mosswood`).

Authors all 19 sheer terrain PNGs from scratch in `tiledata/fable-dna-beodeul-mosswood/sheer/`,
plus `tiledata/fable-dna-beodeul-mosswood/ramps.json` and a 2x contact sheet
`tiledata/fable-dna-beodeul-mosswood/beodeul_mosswood_kit_2x.png`.

Strictly locked to the 27-color Beodeul Mosswood Fable-DNA palette:
  - pv = 0 (zero off-palette pixels)
  - av = 0 (strictly binary alpha 0 | 255)
  - #000000 = 0px (pure black forbidden)
  - Fable-DNA contrast & smoothness (dark_pct 18..36%, adj_dl 8.5..20.0, wrap_dl <= 20.0)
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
BIOME_DIR = ROOT / "tiledata" / "fable-dna-beodeul-mosswood"
OUT_DIR = BIOME_DIR / "sheer"

# ---------------------------------------------------------------------------
# STRICT LOCKED BEODEUL MOSSWOOD FABLE-DNA PALETTE (27 colors, #000000=0px)
# ---------------------------------------------------------------------------
SHADOW = [
    "#101120",  # V0 deepest cool woodland violet-slate undercut & ravine void (luma ~18.4)
    "#191c2e",  # V1 deep damp forest overhang & slate fissure shadow (luma ~29.2)
    "#252a3e",  # V2 core cool violet-slate crevice shadow (luma ~42.8)
    "#2e3548",  # V3 damp woodland slate penumbra (luma ~53.1)
]
SLATE = [
    "#38414e",  # R0 dark wet undercut greywacke & slate base
    "#424d58",  # R1 grounded dark woodland greywacke flank
    "#4d5963",  # R2 calm weathered forest greywacke body
    "#596770",  # R3 mid cool grey-green woodland slate plane
    "#67767d",  # R4 upper greywacke bevel & crisp cleavage ridge
    "#77868b",  # R5 lit woodland slate brow ledge
    "#89989a",  # R6 restrained weathered slate highlight (zero pale glare)
]
CLOVER = [
    "#15302b",  # C0 deep cool pine-clover underside & velvet moss shadow (luma ~39.4)
    "#1e453e",  # C1 rich deep pine-emerald moss curtain shade
    "#2a5c50",  # C2 cool willow-woodland moss & ivy leaf body
    "#3b7348",  # C3 lush forest clover-moss turf mid-green
    "#538e52",  # C4 sunlit plush clover-leaf & willow-moss green
    "#78ad6a",  # C5 bright dappled clover trefoil & spring moss highlight
]
SPRING = [
    "#184e5e",  # W0 deep crystal forest spring trough
    "#247587",  # W1 cool woodland teal-spring stream body
    "#3fa0b0",  # W2 clear sunlit spring cascade ribbon
    "#7fd2dc",  # W3 sparkling crystal aqua spring crest & mist
    "#d8f7fa",  # W4 bright aerated forest spring foam highlight
]
TIMBER = [
    "#3d2c20",  # T0 dark damp forest bark, root crevice & rope shadow
    "#5c4330",  # T1 shaded weathered log, gnarled willow root & vine-rope
    "#7e5e43",  # T2 mid warm woodland timber plank & braided rope
    "#a37e5b",  # T3 sunlit hewn forest log & knotted rope strand
    "#c7a47e",  # T4 bright split timber grain & braided rope crest
]

ALL_HEX = SHADOW + SLATE + CLOVER + SPRING + TIMBER
assert len(ALL_HEX) == 27 and len(set(ALL_HEX)) == 27, "Palette must have 27 unique colors"
assert "#000000" not in ALL_HEX, "Pure black #000000 forbidden"


def hx(c: str) -> tuple[int, int, int]:
    c = c.lstrip("#")
    return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16))


V_RGB = [hx(c) for c in SHADOW]
R_RGB = [hx(c) for c in SLATE]
C_RGB = [hx(c) for c in CLOVER]
W_RGB = [hx(c) for c in SPRING]
T_RGB = [hx(c) for c in TIMBER]
ROCK11_RGB = V_RGB + R_RGB  # 11-step dark-to-light woodland greywacke-slate ramp
PALETTE_SET = {hx(c) for c in ALL_HEX}


# ---------------------------------------------------------------------------
# DETERMINISTIC NOISE & PERIODIC GEOMETRY PRIMITIVES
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


# ---------------------------------------------------------------------------
# MOSS-VEINED DIAGONAL WOODLAND GREYWACKE & SLATE BOULDER MODEL
# ---------------------------------------------------------------------------
@dataclass
class WoodlandBoulder:
    cx: float                 # center x in [0, 64)
    cy: float                 # center y
    rx: float                 # half-width (total width 2*rx ~ 18..34px)
    ry: float                 # half-height (total height 2*ry ~ 15..30px)
    z: float                  # protrusion depth / overhang priority
    tilt: float               # diagonal woodland bedding cant (-0.26..0.26)
    ridge_x: float            # slate cleavage arris offset (-0.26..0.22)
    ledge_y: float            # stepped mossy upper shelf plane (-0.50..-0.26)
    tone_bias: float = 0.0    # brightness shift
    moss_cap: float = 0.0     # >0 drapes velvet woodland moss over upper boulder shoulder
    moss_vein: bool = False   # diagonal damp moss vein running through cleavage crack
    hollow: float = 0.0       # >0 creates shaded damp slate undercut hollow
    seam_shared: bool = False


def mosswood_boulder_field(
    x: float,
    y: float,
    boulders: list[WoodlandBoulder],
    seed: int,
    period_x: int = 64,
    periodic: bool = True,
    independent_seam: bool = False,
) -> tuple[int, float, float, float, int, float, float]:
    """Evaluate interlocking diagonal woodland greywacke & slate boulder slabs."""
    if periodic:
        d_seam = abs(wrap_dx(x, -0.5, period_x))
        var_mix = 1.0 if independent_seam else smoothstep(7.0, 15.0, float(d_seam))

        swx = (value_noise_periodic_x(x, y, period_x, 10.6, 7.8, 7103) - 0.5) * 4.0 + (
            value_noise_periodic_x(x, y, period_x, 5.0, 3.9, 7121) - 0.5
        ) * 1.22
        swy = (value_noise_periodic_x(x, y, period_x, 11.4, 7.2, 7129) - 0.5) * 3.1 + (
            value_noise_periodic_x(x, y, period_x, 5.4, 3.7, 7151) - 0.5
        ) * 1.02

        vwx = (value_noise_periodic_x(x, y, period_x, 10.6, 7.8, seed + 19) - 0.5) * 4.2 + (
            value_noise_periodic_x(x, y, period_x, 5.0, 3.9, seed + 43) - 0.5
        ) * 1.25
        vwy = (value_noise_periodic_x(x, y, period_x, 11.4, 7.2, seed + 31) - 0.5) * 3.2 + (
            value_noise_periodic_x(x, y, period_x, 5.4, 3.7, seed + 59) - 0.5
        ) * 1.04

        wx = (1.0 - var_mix) * swx + var_mix * vwx
        wy = (1.0 - var_mix) * swy + var_mix * vwy
    else:
        d_seam = 999.0
        var_mix = 1.0
        wx = (value_noise_2d(x, y, 10.4, 7.6, seed + 19) - 0.5) * 4.0 + (
            value_noise_2d(x, y, 4.8, 3.8, seed + 43) - 0.5
        ) * 1.18
        wy = (value_noise_2d(x, y, 11.2, 7.0, seed + 31) - 0.5) * 3.0 + (
            value_noise_2d(x, y, 5.2, 3.6, seed + 59) - 0.5
        ) * 0.98

    best_i = 0
    best_s = -1e9
    sec_s = -1e9
    sec_i = 0

    for i, b in enumerate(boulders):
        dx = wrap_dx(x + wx, b.cx, period_x) if periodic else ((x + wx) - b.cx)
        dy = (y + wy) - b.cy

        # Diagonal cleaved woodland greywacke slab: canted bedding plane, broad upper brow
        taper = 1.0 + max(-0.18, min(0.22, -dy / max(7.5, b.ry) * 0.14))
        tx = (dx + dy * b.tilt * 0.85) / taper
        ty = dy - dx * (b.tilt * 0.38)
        nx = tx / b.rx
        ny = ty / (b.ry * (0.89 if ty < 0 else 1.08))

        # Angular cleaved greywacke-slate polygon blended with weathered stream-worn boulder roundness
        p_top = -ny * 1.07 + abs(nx) * 0.18
        p_bot = ny * 1.04 + abs(nx) * 0.25
        p_sides = abs(nx) * 0.96 + max(0.0, ny) * 0.16
        p_diag1 = abs(nx * 0.73 + ny * 0.73)
        p_diag2 = abs(nx * 0.67 - ny * 0.77)
        poly_d = max(p_top, p_bot, p_sides, p_diag1, p_diag2)
        l2_d = math.sqrt(nx * nx + ny * ny)
        dist = 0.68 * poly_d + 0.32 * l2_d

        score = (1.0 - dist) * 14.4 + b.z * 1.56
        if periodic and (not independent_seam) and (not b.seam_shared) and d_seam < 14.0:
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

    # Smooth painterly slate-and-lichen brushwork (chunky 4-8px planes, zero 1px noise!)
    if periodic:
        s_gr1 = value_noise_periodic_x(x + y * 0.22, y * 1.10, period_x, 4.8, 3.0, 7177)
        s_gr2 = value_noise_periodic_x(x - y * 0.24, y, period_x, 8.4, 4.2, 7193)
        s_pit = value_noise_periodic_x(x, y, period_x, 3.2, 2.5, 7211)

        v_gr1 = value_noise_periodic_x(x + y * 0.22, y * 1.10, period_x, 4.8, 3.0, seed + 107)
        v_gr2 = value_noise_periodic_x(x - y * 0.24, y, period_x, 8.4, 4.2, seed + 139)
        v_pit = value_noise_periodic_x(x, y, period_x, 3.2, 2.5, seed + 167)

        gr1 = (1.0 - var_mix) * s_gr1 + var_mix * v_gr1
        gr2 = (1.0 - var_mix) * s_gr2 + var_mix * v_gr2
        pit = (1.0 - var_mix) * s_pit + var_mix * v_pit
    else:
        gr1 = value_noise_2d(x + y * 0.22, y * 1.10, 4.8, 3.0, seed + 107)
        gr2 = value_noise_2d(x - y * 0.24, y, 8.4, 4.2, seed + 139)
        pit = value_noise_2d(x, y, 3.2, 2.5, seed + 167)

    grain = (gr1 - 0.5) * 1.08 + (gr2 - 0.5) * 0.82
    micro = (pit - 0.5) * 0.46
    return best_i, best_s, sec_s, margin, sec_i, grain, micro


def build_shared_seam_boulders_96() -> list[WoodlandBoulder]:
    """4 seam-straddling diagonal woodland greywacke boulders shared across face-96-a/b/c (locks x<14 & x>50!)."""
    return [
        WoodlandBoulder(cx=1.0,  cy=18.5, rx=13.0, ry=9.2,  z=1.26, tilt=-0.16, ridge_x=-0.12, ledge_y=-0.42, moss_cap=0.58, seam_shared=True),
        WoodlandBoulder(cx=62.4, cy=38.0, rx=13.2, ry=11.0, z=1.38, tilt=0.18,  ridge_x=-0.15, ledge_y=-0.44, moss_cap=0.0,  moss_vein=True, seam_shared=True),
        WoodlandBoulder(cx=1.4,  cy=59.5, rx=13.0, ry=10.8, z=1.28, tilt=-0.15, ridge_x=-0.11, ledge_y=-0.42, moss_cap=0.48, seam_shared=True),
        WoodlandBoulder(cx=62.5, cy=82.5, rx=13.0, ry=14.6, z=1.16, tilt=0.14,  ridge_x=-0.14, ledge_y=-0.44, seam_shared=True),
    ]


def build_boulders_96_a() -> list[WoodlandBoulder]:
    """face-96-a: Interior woodland greywacke boulders strictly inside 18 <= cx <= 46."""
    return build_shared_seam_boulders_96() + [
        WoodlandBoulder(cx=22.5, cy=18.0, rx=14.4, ry=9.2,  z=1.36, tilt=0.16,  ridge_x=-0.14, ledge_y=-0.44, tone_bias=0.16, moss_cap=0.72),
        WoodlandBoulder(cx=45.2, cy=19.5, rx=11.8, ry=8.8,  z=1.10, tilt=-0.19, ridge_x=-0.10, ledge_y=-0.40, moss_cap=0.0),
        WoodlandBoulder(cx=18.8, cy=37.5, rx=12.2, ry=10.8, z=1.04, tilt=-0.18, ridge_x=-0.08, ledge_y=-0.38, hollow=0.38, moss_vein=True),
        WoodlandBoulder(cx=41.5, cy=42.0, rx=14.4, ry=15.4, z=1.54, tilt=0.15,  ridge_x=-0.16, ledge_y=-0.46, tone_bias=0.20, moss_cap=0.76, moss_vein=True),
        WoodlandBoulder(cx=23.0, cy=59.5, rx=14.6, ry=10.6, z=1.40, tilt=0.14,  ridge_x=-0.15, ledge_y=-0.44, tone_bias=0.14, moss_cap=0.42),
        WoodlandBoulder(cx=45.6, cy=64.0, rx=11.2, ry=9.6,  z=1.14, tilt=-0.17, ridge_x=-0.10, ledge_y=-0.40, moss_cap=0.62),
        WoodlandBoulder(cx=19.5, cy=82.5, rx=13.0, ry=14.2, z=1.20, tilt=-0.13, ridge_x=-0.12, ledge_y=-0.44),
        WoodlandBoulder(cx=42.5, cy=82.0, rx=13.6, ry=14.8, z=1.30, tilt=0.14,  ridge_x=-0.15, ledge_y=-0.45),
    ]


def build_boulders_96_b() -> list[WoodlandBoulder]:
    """face-96-b: Interior woodland greywacke boulders strictly inside 18 <= cx <= 46."""
    return build_shared_seam_boulders_96() + [
        WoodlandBoulder(cx=23.0, cy=23.0, rx=14.6, ry=13.0, z=1.48, tilt=-0.18, ridge_x=-0.15, ledge_y=-0.46, tone_bias=0.22, moss_cap=0.80, moss_vein=True),
        WoodlandBoulder(cx=45.5, cy=18.5, rx=12.0, ry=9.0,  z=1.14, tilt=0.16,  ridge_x=-0.10, ledge_y=-0.40, moss_cap=0.0),
        WoodlandBoulder(cx=43.0, cy=38.5, rx=14.2, ry=11.6, z=1.44, tilt=-0.20, ridge_x=-0.16, ledge_y=-0.44, tone_bias=0.16, moss_cap=0.58),
        WoodlandBoulder(cx=18.8, cy=46.5, rx=11.8, ry=10.4, z=1.04, tilt=0.19,  ridge_x=-0.08, ledge_y=-0.38, hollow=0.42, moss_vein=True),
        WoodlandBoulder(cx=33.0, cy=63.0, rx=15.8, ry=11.0, z=1.44, tilt=0.11,  ridge_x=-0.16, ledge_y=-0.45, tone_bias=0.15, moss_cap=0.52, moss_vein=True),
        WoodlandBoulder(cx=24.0, cy=82.5, rx=13.6, ry=14.0, z=1.22, tilt=0.15,  ridge_x=-0.14, ledge_y=-0.44),
        WoodlandBoulder(cx=45.6, cy=81.5, rx=11.6, ry=14.8, z=1.12, tilt=-0.15, ridge_x=-0.10, ledge_y=-0.42),
    ]


def build_boulders_96_c() -> list[WoodlandBoulder]:
    """face-96-c: Interior woodland greywacke boulders strictly inside 18 <= cx <= 46."""
    return build_shared_seam_boulders_96() + [
        WoodlandBoulder(cx=18.8, cy=17.8, rx=11.8, ry=8.4,  z=1.12, tilt=0.17,  ridge_x=-0.11, ledge_y=-0.40, moss_cap=0.0),
        WoodlandBoulder(cx=42.0, cy=22.8, rx=14.6, ry=12.4, z=1.50, tilt=-0.16, ridge_x=-0.16, ledge_y=-0.46, tone_bias=0.22, moss_cap=0.82),
        WoodlandBoulder(cx=21.5, cy=40.0, rx=14.2, ry=12.8, z=1.46, tilt=0.14,  ridge_x=-0.15, ledge_y=-0.44, tone_bias=0.16, moss_cap=0.64, moss_vein=True),
        WoodlandBoulder(cx=45.4, cy=46.0, rx=11.8, ry=10.6, z=1.02, tilt=-0.18, ridge_x=-0.08, ledge_y=-0.38, hollow=0.44, moss_vein=True),
        WoodlandBoulder(cx=39.5, cy=64.0, rx=14.8, ry=10.6, z=1.38, tilt=-0.14, ridge_x=-0.16, ledge_y=-0.44, tone_bias=0.14, moss_cap=0.0),
        WoodlandBoulder(cx=18.8, cy=66.0, rx=11.4, ry=10.8, z=1.18, tilt=0.16,  ridge_x=-0.12, ledge_y=-0.42, moss_cap=0.58),
        WoodlandBoulder(cx=20.0, cy=82.5, rx=12.6, ry=14.0, z=1.22, tilt=-0.13, ridge_x=-0.14, ledge_y=-0.44),
        WoodlandBoulder(cx=43.0, cy=82.0, rx=13.6, ry=14.4, z=1.28, tilt=0.14,  ridge_x=-0.15, ledge_y=-0.45),
    ]


def build_shared_seam_boulders_48() -> list[WoodlandBoulder]:
    """2 shared seam-straddling woodland greywacke boulders for face-48-a & face-48-b (locks x<14 & x>50!)."""
    return [
        WoodlandBoulder(cx=0.8,  cy=18.0, rx=13.0, ry=9.4,  z=1.28, tilt=-0.15, ridge_x=-0.11, ledge_y=-0.42, moss_cap=0.46, seam_shared=True),
        WoodlandBoulder(cx=62.5, cy=36.0, rx=13.2, ry=12.4, z=1.22, tilt=0.16,  ridge_x=-0.14, ledge_y=-0.44, moss_cap=0.0,  seam_shared=True),
    ]


def build_boulders_48_a() -> list[WoodlandBoulder]:
    """face-48-a: Shared edge boulders + mossy west-center woodland shelf (interior 18 <= cx <= 46)."""
    return build_shared_seam_boulders_48() + [
        WoodlandBoulder(cx=23.5, cy=18.5, rx=14.2, ry=9.4,  z=1.42, tilt=0.15,  ridge_x=-0.15, ledge_y=-0.44, tone_bias=0.18, moss_cap=0.72, moss_vein=True),
        WoodlandBoulder(cx=44.5, cy=18.0, rx=11.2, ry=8.6,  z=1.12, tilt=-0.18, ridge_x=-0.11, ledge_y=-0.40, moss_cap=0.0),
        WoodlandBoulder(cx=22.0, cy=36.5, rx=12.4, ry=12.2, z=1.20, tilt=-0.14, ridge_x=-0.12, ledge_y=-0.42),
        WoodlandBoulder(cx=42.0, cy=35.5, rx=13.6, ry=12.8, z=1.34, tilt=0.15,  ridge_x=-0.15, ledge_y=-0.44, tone_bias=0.12, moss_cap=0.50),
    ]


def build_boulders_48_b() -> list[WoodlandBoulder]:
    """face-48-b: Identical shared edge boulders + distinct east-center mossy bastion (interior 18 <= cx <= 46)."""
    return build_shared_seam_boulders_48() + [
        WoodlandBoulder(cx=19.2, cy=18.0, rx=11.4, ry=9.0,  z=1.12, tilt=-0.18, ridge_x=-0.10, ledge_y=-0.40, hollow=0.30, moss_cap=0.52),
        WoodlandBoulder(cx=40.8, cy=19.0, rx=14.4, ry=9.6,  z=1.46, tilt=-0.14, ridge_x=-0.16, ledge_y=-0.45, tone_bias=0.20, moss_cap=0.78, moss_vein=True),
        WoodlandBoulder(cx=27.2, cy=36.0, rx=14.2, ry=12.6, z=1.36, tilt=0.15,  ridge_x=-0.15, ledge_y=-0.44, tone_bias=0.14, moss_cap=0.48),
        WoodlandBoulder(cx=45.5, cy=37.0, rx=10.4, ry=11.6, z=1.12, tilt=-0.16, ridge_x=-0.10, ledge_y=-0.40),
    ]


def build_boulders_lobe_62() -> list[WoodlandBoulder]:
    """Staggered asymmetric 62px woodland greywacke boulder layout for lobe.png (staggered top cy breaks rim ring!)."""
    return [
        WoodlandBoulder(cx=2.5,  cy=13.0, rx=12.0, ry=9.0,  z=1.24, tilt=-0.16, ridge_x=-0.12, ledge_y=-0.42, moss_cap=0.52),
        WoodlandBoulder(cx=25.0, cy=20.8, rx=15.6, ry=10.6, z=1.44, tilt=0.16,  ridge_x=-0.15, ledge_y=-0.44, tone_bias=0.18, moss_cap=0.70, moss_vein=True),
        WoodlandBoulder(cx=49.0, cy=14.5, rx=13.0, ry=9.2,  z=1.16, tilt=-0.18, ridge_x=-0.11, ledge_y=-0.40),
        WoodlandBoulder(cx=15.0, cy=35.5, rx=13.4, ry=11.4, z=1.32, tilt=-0.15, ridge_x=-0.12, ledge_y=-0.42, moss_cap=0.48),
        WoodlandBoulder(cx=39.5, cy=37.0, rx=15.6, ry=12.0, z=1.50, tilt=0.15,  ridge_x=-0.16, ledge_y=-0.45, tone_bias=0.16, moss_cap=0.62, moss_vein=True),
        WoodlandBoulder(cx=58.5, cy=35.5, rx=11.0, ry=10.8, z=1.14, tilt=-0.18, ridge_x=-0.14, ledge_y=-0.40),
        WoodlandBoulder(cx=19.5, cy=53.0, rx=14.8, ry=11.6, z=1.24, tilt=0.14,  ridge_x=-0.13, ledge_y=-0.44),
        WoodlandBoulder(cx=45.5, cy=53.5, rx=15.0, ry=11.8, z=1.28, tilt=-0.15, ridge_x=-0.15, ledge_y=-0.44),
    ]


# ---------------------------------------------------------------------------
# PLUSH CLOVER-MOSS OVERHANGING TURF LIP (y=0..7) + TRAILING MOSS CURTAINS
# ---------------------------------------------------------------------------
# Seam clusters (-10..13) and (54..77) are 100% identical across ALL variants A/B/C for zero-seam tiling!
CLOVER_CLUSTERS_A = [
    (-10, 13, 7.3, 2),  # wide shared seam-spanning plush clover-moss cushion
    (11, 24, 6.4, 0),   # sunlit clover trefoil turf shelf
    (21, 36, 8.4, 2),   # trailing velvet woodland moss curtain
    (33, 47, 6.6, 0),   # broad clover-moss turf pillow
    (44, 56, 8.0, 1),   # drooping pine-moss curtain
    (54, 77, 7.3, 2),   # seam partner
]

CLOVER_CLUSTERS_B = [
    (-10, 13, 7.3, 2),  # identical seam!
    (11, 23, 8.2, 1),   # west trailing woodland moss curtain
    (20, 36, 6.3, 0),   # wide sunlit clover-turf brow
    (33, 48, 8.2, 2),   # plush hanging moss drape
    (45, 56, 6.5, 0),   # tucked pine-clover turf lobe
    (54, 77, 7.3, 2),   # identical seam!
]

CLOVER_CLUSTERS_C = [
    (-10, 13, 7.3, 2),  # identical seam!
    (11, 26, 6.6, 0),   # wide sunlit clover-moss shelf
    (23, 39, 8.5, 2),   # central deep trailing moss curtain
    (36, 56, 6.4, 0),   # tucked clover cushion
    (54, 77, 7.3, 2),   # identical seam!
]


def eval_clover_moss_lip(
    x: int, variant: int, seed: int, max_lip: float = 8.6
) -> tuple[int, float, int]:
    """Evaluate plush clover-moss turf overhang + trailing moss curtains along x."""
    clusters = (
        CLOVER_CLUSTERS_A if variant == 0
        else (CLOVER_CLUSTERS_B if variant == 1 else CLOVER_CLUSTERS_C)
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
                main_dome = math.sin(math.pi * max(0.0, min(1.0, u ** 0.88))) ** 0.70
                trefoil_swell = 0.12 * math.sin(3.0 * math.pi * u) * math.sin(math.pi * u)
                d = 4.8 + (d_scaled - 4.8) * max(0.0, main_dome + trefoil_swell) + prio * 0.08
                if d > best_d:
                    best_d = d
                    best_u = u
                    best_idx = idx

    d_seam = min(xm, 64 - 1 - xm)
    j_seed = 7307 if d_seam < 13 else seed
    tuft_cell = ((xm + 1) // 2) % 32
    pad_notch = (hash2(tuft_cell, best_idx % 4, j_seed) - 0.48) * (0.28 if d_seam <= 2 else 0.72)
    lip_y = int(round(max(4.0, min(max_lip, best_d + pad_notch))))
    return lip_y, best_u, best_idx


def paint_clover_moss_lip(
    img: np.ndarray, variant: int, seed: int, max_lip: float = 8.6
) -> None:
    """Paint plush clover-moss overhanging turf lip (y=0..7+) + trailing moss tendrils & 2-3px violet-slate shadow."""
    H, W, _ = img.shape
    lips = [eval_clover_moss_lip(x, variant=variant, seed=seed, max_lip=max_lip) for x in range(W)]

    for x in range(W):
        lip_y, u, c_idx = lips[x]
        lip_rt = lips[(x + 1) % W][0]
        idx_rt = lips[(x + 1) % W][2]
        idx_lt = lips[(x - 1) % W][2]

        d_seam = min(x, W - 1 - x)
        f_seed = 7417 if d_seam < 13 else (seed + 313)
        xf = _periodic_seam_x(x, W)
        sun_wave = value_noise_periodic_x(xf, 1.5, 64, 11.0, 4.0, f_seed)
        moss_tex = value_noise_periodic_x(xf, 4.0, 64, 4.4, 2.8, f_seed + 43)
        tuft_cell = ((x + 1) // 2) % 32

        for y in range(0, lip_y + 1):
            cl_n = hash2(tuft_cell, y, f_seed + 83)
            vy = y / max(1.0, float(lip_y))
            cluster_lit = (
                (1.0 - vy) * 0.64
                + (1.0 - max(0.0, u - 0.24)) * 0.34
                + sun_wave * 0.26
                + (moss_tex - 0.5) * 0.32
                + (cl_n - 0.5) * 0.12
            )

            at_cleft = (idx_rt != c_idx and u > 0.84 and y >= 2) or (idx_lt != c_idx and u < 0.08 and y >= 3)

            if y == lip_y:
                # Cool pine-clover underside of overhanging moss turf (C0..C2)
                if u > 0.68 or lip_rt < lip_y or at_cleft:
                    col = C_RGB[0]
                elif cluster_lit > 0.50:
                    col = C_RGB[2] if cl_n > 0.52 else C_RGB[1]
                else:
                    col = C_RGB[1] if cl_n > 0.42 else C_RGB[0]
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
                # Plush sunlit clover-turf crown (C3..C5) with seam-paired 3-leaf clover trefoil highlights!
                trefoil = ((tuft_cell % 3 == 1) and y == 1) or ((tuft_cell % 4 == 2) and y in (0, 2))
                if y == 0:
                    col = C_RGB[5] if (cluster_lit > 0.88 or (trefoil and cluster_lit > 0.68)) else (
                        C_RGB[4] if cluster_lit > 0.64 else C_RGB[3]
                    )
                elif y == 1:
                    col = C_RGB[5] if ((cluster_lit > 0.82 or trefoil) and u < 0.64) else (
                        C_RGB[4] if cluster_lit > 0.58 else C_RGB[3]
                    )
                else:
                    if at_cleft:
                        col = C_RGB[1]
                    elif (cluster_lit > 0.80 or trefoil) and u < 0.56:
                        col = C_RGB[5]
                    elif cluster_lit > 0.60:
                        col = C_RGB[4]
                    elif cluster_lit > 0.42:
                        col = C_RGB[3]
                    else:
                        col = C_RGB[2]
            else:
                # Velvet woodland moss pillow body (y = 3 .. lip_y - 2)
                if at_cleft:
                    col = C_RGB[0] if y >= 5 else C_RGB[1]
                elif cluster_lit > 0.76 and y <= 4 and u < 0.55:
                    col = C_RGB[4]
                elif cluster_lit > 0.56:
                    col = C_RGB[3] if (moss_tex > 0.42 or y <= 4) else C_RGB[2]
                elif cluster_lit > 0.38:
                    col = C_RGB[2] if cl_n > 0.34 else C_RGB[1]
                else:
                    col = C_RGB[1] if y < lip_y - 1 else C_RGB[0]

            img[y, x] = col

        # 2-3px deep cool woodland violet-slate undercut shadow beneath clover-moss lip
        if lip_y + 1 < H:
            img[lip_y + 1, x] = V_RGB[0]
        if lip_y + 2 < H:
            img[lip_y + 2, x] = V_RGB[0] if (u > 0.44 or lip_y >= 8) else V_RGB[1]
        if lip_y + 3 < H:
            img[lip_y + 3, x] = V_RGB[1]

    # Soft trailing woodland moss curtains strictly inside interior columns (17 <= cx <= 46, away from x=0/63 seam!)
    if H >= 48:
        curtain_xs = (
            [(26, 3), (27, 4), (28, 2), (45, 3), (46, 2)]
            if variant == 0
            else ([(17, 3), (18, 4), (19, 2), (39, 3), (40, 4)] if variant == 1 else [(29, 3), (30, 4), (31, 3), (44, 2)])
        )
        for cx, clen in curtain_xs:
            if H == 48:
                clen = max(1, clen - 1)
            ly = lips[cx][0]
            for dy in range(1, clen + 1):
                py = ly + dy
                if py + 1 < H:
                    img[py, cx] = C_RGB[2] if (dy == 1 and cx % 2 == 1) else (C_RGB[1] if dy < clen else C_RGB[0])
            if ly + clen + 1 < H:
                img[ly + clen + 1, cx] = V_RGB[0]


# ---------------------------------------------------------------------------
# CLOVER-MOSS CUSHION TUFTS TUCKED ONTO GREYWACKE LEDGES
# ---------------------------------------------------------------------------
def paint_clover_shelf_tuft(
    img: np.ndarray, b_idx: np.ndarray, cx: int, target_y: int, width: int, seed: int
) -> None:
    """Paint a plush clover-moss & trailing willow-ivy tuft resting on a greywacke boulder shelf."""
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

        cd = abs(u - 0.48) * 2.0
        if i == 0 or i == width - 1:
            top_h = 1
            droop = 1
        elif cd < 0.30:
            top_h = 3
            droop = 1 if (i % 3 == 1) else 0
        elif cd < 0.68:
            top_h = 2
            droop = 0
        else:
            top_h = 2
            droop = 1

        for dy in range(-top_h, 1 + droop):
            py = sy + dy
            if not (11 <= py < H - 9):
                continue
            if dy == -top_h:
                col = C_RGB[5] if (u < 0.52 and top_h >= 2) else (C_RGB[4] if u < 0.74 else C_RGB[3])
            elif dy == -top_h + 1 and top_h >= 2:
                col = C_RGB[4] if u < 0.48 else C_RGB[3]
            elif dy <= 0:
                col = C_RGB[2] if u < 0.58 else C_RGB[1]
            else:
                col = C_RGB[1] if u < 0.50 else C_RGB[0]
            img[py, px] = col

        sh_y = sy + 1 + droop
        if 12 <= sh_y < H - 8:
            img[sh_y, px] = V_RGB[0] if 0.22 <= u <= 0.78 else V_RGB[1]


# ---------------------------------------------------------------------------
# CORE BEODEUL MOSSWOOD GREYWACKE, SLATE & MOSS-VEIN SHADING ENGINE
# ---------------------------------------------------------------------------
def shade_mosswood_rock_pixel(
    x: int,
    y: int,
    W: int,
    H: int,
    boulders: list[WoodlandBoulder],
    b_idx: np.ndarray,
    b_margin: np.ndarray,
    b_grain: np.ndarray,
    b_micro: np.ndarray,
    foot_start: float,
    foot_span: float,
    seed: int,
    periodic: bool = True,
    global_bias: float = 0.0,
    overhang_y: float = 9.0,
) -> tuple[int, int, int]:
    """Compute locked Beodeul Mosswood greywacke & slate (V0..V3, R0..R6) + moss drapes & diagonal moss veins (C0..C4)."""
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

    xf = _periodic_seam_x(x, W) if periodic else float(x)
    dx = (wrap_dx(xf, b.cx, W) if periodic else (xf - b.cx)) / b.rx
    dy = (y - b.cy) / b.ry

    if periodic:
        d_seam = abs(wrap_dx(xf, -0.5, W))
        var_mix = smoothstep(7.0, 15.0, float(d_seam))
        toe_s = foot_start + 1.4 * math.sin(2.0 * math.pi * xf / W * 2.0 + 0.5)
        toe_v = foot_start - 0.2 + 1.7 * math.cos(2.0 * math.pi * xf / W * 3.0 + seed * 0.1)
        toe_y = (1.0 - var_mix) * toe_s + var_mix * toe_v
    else:
        toe_y = foot_start + 1.3 * math.sin(xf * 0.22 + seed * 0.1)
    base_depth = max(0.0, (y - toe_y) / max(1.0, foot_span))

    # 1. Crisp 1px rock cleavage joints (EasyRPG style, zero thick 4px cobble rings or mid-wall moss blotches!)
    fissure_thresh = 1.48
    if dy > 0.20:
        fissure_thresh = 1.72
    elif dx > 0.22:
        fissure_thresh = 1.58

    if margin < fissure_thresh:
        if margin < 0.86:
            return V_RGB[0] if (margin < 0.48 and y < H - 2) else V_RGB[1]
        elif margin < 1.22:
            return V_RGB[1] if (dy > -0.25 or dx > -0.06 or base_depth > 0.12) else V_RGB[2]
        else:
            return V_RGB[2] if (dy > 0.04 or dx > 0.12 or base_depth > 0.08) else V_RGB[3]

    # 2. Crisp 1-2px overhang ledge shadow
    overhang_shadow = 0
    if bi_up1 != bi and boulders[bi_up1].z >= b.z - 0.04:
        overhang_shadow = 2
    elif bi_up2 != bi and boulders[bi_up2].z > b.z + 0.02:
        overhang_shadow = 1

    protruding_brow = (
        (bi_up1 != bi or bi_up2 != bi)
        and b.z > boulders[bi_up2].z + 0.04
        and overhang_shadow == 0
    )

    if overhang_shadow == 2:
        return V_RGB[1] if (dx > -0.10 and y < H - 2) else V_RGB[2]
    if overhang_shadow == 1 and base_depth < 0.55:
        return V_RGB[2] if dx > 0.08 else V_RGB[3]

    # 3. Unified dark woodland slate face (disabled floating mid-wall moss patches for calm EasyRPG cliff mass)
    if False and b.moss_cap > 0.25 and base_depth < 0.10 and 11 <= y <= H - 14:
        moss_bias = 0.26 if (int(b.cx) % 2 == 0) else -0.22
        moss_span = max(0.0, 1.0 - ((dx - moss_bias) / 0.72) ** 2)
        moss_wave = math.sin(dx * 5.8 + b.cx * 0.55) * 0.11 + grain * 0.10
        moss_bot = b.ledge_y - 0.12 + 0.33 * b.moss_cap * moss_span + moss_wave
        if moss_span > 0.14 and dy < moss_bot and margin > 1.28:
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

    # 5. EasyRPG-inspired calm dark-mid woodland slate mass with staggered V-arch chevron rock brows
    ridge_curve = b.ridge_x + 0.13 * math.sin(dy * 2.2 + b.cx * 0.17) - dy * b.tilt * 0.42
    ledge_curve = b.ledge_y + 0.08 * math.cos(dx * 2.4 + b.cy * 0.15) + dx * 0.11

    bed_phase = (y * 0.34) + dx * (0.85 + b.tilt * 1.35) + b.cx * 0.21
    slate_strata = (
        math.sin(bed_phase) * 0.54
        + math.sin(bed_phase * 2.0 + dx * 0.90) * 0.26
    )

    lip_pen = 1.0 - smoothstep(overhang_y, overhang_y + 7.5, float(y))

    row_band = int((y + 2) // 7)
    row_stagger = ((row_band * 3) % 5) * 1.2566
    if periodic:
        rp_s = (2.0 * math.pi * xf / W) * 6.0 + 1.57 + row_stagger + math.sin(y * 0.28) * 0.55
        rp_v = (2.0 * math.pi * xf / W) * 6.0 + 1.57 + row_stagger + math.sin(y * 0.29 + seed * 0.07) * 0.78 + b.tilt * (y - 32.0) * 0.14
        arch_x = (1.0 - var_mix) * math.cos(rp_s) + var_mix * math.cos(rp_v)
        rib_s = (1.0 - var_mix) * math.sin(rp_s) + var_mix * math.sin(rp_v)
    else:
        rp_np = xf * (2.0 * math.pi / 10.67) + 1.57 + row_stagger + math.sin(y * 0.28 + seed * 0.07) * 0.72
        arch_x = math.cos(rp_np)
        rib_s = math.sin(rp_np)

    v_dip = (1.0 - arch_x) * 1.25
    local_y = (float(y) + v_dip + b.cy * 0.17) % 7.5
    if local_y < 1.20 and y > overhang_y + 2.0:
        arch_delta = -1.38
    elif local_y < 2.40 and y > overhang_y + 2.0:
        arch_delta = 1.14 - max(0.0, rib_s) * 0.36
    else:
        arch_delta = (0.34 - (local_y / 7.5) * 0.86) - rib_s * 0.33

    if rib_s < -0.68 and local_y >= 1.8:
        arch_delta -= 1.40

    if dx < ridge_curve:
        front_shade = 1.76 - max(0.0, dy - ledge_curve) * 0.76 - (ridge_curve - dx) * 0.12 + slate_strata * 0.20 + arch_delta
    else:
        flank_t = (dx - ridge_curve) / max(0.35, 1.0 - ridge_curve)
        front_shade = 1.42 - flank_t * 0.90 - max(0.0, dy) * 0.80 + slate_strata * 0.16 + arch_delta * 0.92

    if dy < ledge_curve:
        shelf_t = (ledge_curve - dy) / max(0.20, abs(ledge_curve + 0.95))
        shelf_shade = 4.10 + shelf_t * 1.12 - max(0.0, dx - 0.20) * 0.92 + slate_strata * 0.14
        shade = front_shade * lip_pen + shelf_shade * (1.0 - lip_pen)
    else:
        shade = front_shade

    if lip_pen > 0.0:
        boulder_pen_var = 0.42 + 0.20 * (((bi * 37 + 1) % 3) * 0.5)
        shade -= lip_pen * boulder_pen_var

    if b.hollow > 0.1:
        hol_d = math.sqrt((dx * 1.12) ** 2 + ((dy - 0.04) * 1.32) ** 2)
        if hol_d < 0.70:
            shade -= b.hollow * (1.0 - hol_d / 0.70) * 0.22

    if abs(dx - ridge_curve) < 0.11 and ledge_curve <= dy < 0.44 and base_depth < 0.16 and lip_pen < 0.45:
        shade += 0.78

    shade += b.tone_bias * 0.05 + global_bias + grain * 0.72 + micro * 0.32

    if protruding_brow and dy < -0.24 and lip_pen < 0.25:
        shade = max(shade, 4.55 + global_bias + grain * 0.46 + micro * 0.20)
    if bi_lt1 != bi and margin < 1.9 and dx < -0.05 and base_depth < 0.22 and lip_pen < 0.48:
        shade += 0.82
    if (bi_dn1 != bi or bi_dn2 != bi) and dy > 0.28:
        shade = min(shade, 0.04 + global_bias * 0.30 + grain * 0.22)
    if bi_rt1 != bi and margin < 1.9 and dx > 0.16:
        shade = min(shade, 0.08 + global_bias * 0.30 + grain * 0.22)

    # Grounded woodland ravine foot: smooth R0 -> V3 -> V2 transition on boulder bellies (NO pitch-black V0 foot bar!)
    if base_depth > 0.0:
        t_foot = min(1.0, base_depth)
        foot_floor = 0.04 + 0.32 * max(0.0, 1.0 - t_foot * 1.15)  # ends at V2 (~0.04..0.28 -> V2) on boulder bellies!
        shade = max(foot_floor if y >= H - 2 else -0.20, shade * (1.0 - t_foot * 0.72) - t_foot * 1.75)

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
    boulders: list[WoodlandBoulder],
    tuft_specs: list[tuple[int, int, int]],
    variant: int,
    seed: int,
) -> np.ndarray:
    """Render an opaque 64x96 or 64x48 horizontally seamless Beodeul Mosswood cliff face panel."""
    rgba = np.zeros((H, W, 4), dtype=np.uint8)
    rgb = np.zeros((H, W, 3), dtype=np.uint8)

    b_idx = np.zeros((H, W), dtype=np.int32)
    b_margin = np.zeros((H, W), dtype=np.float32)
    b_grain = np.zeros((H, W), dtype=np.float32)
    b_micro = np.zeros((H, W), dtype=np.float32)

    for y in range(H):
        for x in range(W):
            xf = _periodic_seam_x(x, W)
            bi, _, _, margin, _, gr, mc = mosswood_boulder_field(
                xf, y, boulders, seed, period_x=W, periodic=True
            )
            b_idx[y, x] = bi
            b_margin[y, x] = margin
            b_grain[y, x] = gr
            b_micro[y, x] = mc

    foot_start = 86.2 if H == 96 else 38.8
    foot_span = 10.8 if H == 96 else 10.2

    for y in range(H):
        for x in range(W):
            rgb[y, x] = shade_mosswood_rock_pixel(
                x, y, W, H, boulders, b_idx, b_margin, b_grain, b_micro,
                foot_start=foot_start, foot_span=foot_span, seed=seed, periodic=True,
                overhang_y=9.0,
            )

    paint_clover_moss_lip(rgb, variant=variant, seed=seed, max_lip=8.4 if H == 96 else 7.4)

    for idx, (fx, fy, fw) in enumerate(tuft_specs):
        paint_clover_shelf_tuft(rgb, b_idx, fx, fy, fw, seed + idx * 61)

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
        return -0.72 * (t ** 1.05)


# ---------------------------------------------------------------------------
# LOBE (64x96 RGBA) & LOBE-96 (64x128 RGBA) — STRICT TRANSPARENT TOP CAP!
# ---------------------------------------------------------------------------
def render_lobe_piece(H: int, rock_span: int, seed: int) -> np.ndarray:
    """Render lobe.png (64x96, rock_span=62) or lobe-96.png (64x128, rock_span=96).

    CRITICAL ENGINE CONTRACT:
      - Exact silhouette alpha mask & transparent top cap (`arr[0:4,:,3] == 0`) so `sheerPaint.ts`
        `hasTransparentCap()` and `lobeEdge()` preserve the entire green clover-moss lip!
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
    boulders = build_boulders_96_b() if S >= 90 else build_boulders_lobe_62()

    b_idx = np.zeros((S, W), dtype=np.int32)
    b_margin = np.zeros((S, W), dtype=np.float32)
    b_grain = np.zeros((S, W), dtype=np.float32)
    b_micro = np.zeros((S, W), dtype=np.float32)

    for ry in range(S):
        for x in range(W):
            bi, _, _, margin, _, gr, mc = mosswood_boulder_field(
                x, ry, boulders, seed, period_x=W, periodic=False
            )
            b_idx[ry, x] = bi
            b_margin[ry, x] = margin
            b_grain[ry, x] = gr
            b_micro[ry, x] = mc

    lips = [eval_clover_moss_lip(x, variant=1, seed=seed, max_lip=7.2) for x in range(W)]

    for x in range(W):
        y0 = rim_top[x]
        nx = (x - 31.5) / 31.5
        y1 = min(H, y0 + rock_span)
        eff_span = y1 - y0
        if eff_span <= 8:
            continue

        turn_bias = _cylinder_turn_bias(x, W)
        raw_lip_y, u_lip, _ = lips[x]
        lip_h = max(5, min(7, raw_lip_y - (1 if abs(nx) > 0.82 else 0)))

        for y in range(y0, y1):
            rel_y = min(S - 1, y - y0)
            from_bot = (y1 - 1) - y

            if rel_y < lip_h:
                cl = hash2(x // 2, rel_y, seed + 97)
                vy = rel_y / max(1.0, float(lip_h - 1))
                lit = (1.0 - vy) * 0.64 + (1.0 - max(0.0, u_lip - 0.25)) * 0.22 + turn_bias * 0.34 + (cl - 0.5) * 0.18
                trefoil = ((x % 6 in (1, 2)) and rel_y == 1)
                if rel_y == lip_h - 1:
                    col = C_RGB[1] if (x < 30 and lit > 0.24) else C_RGB[0]
                elif rel_y == 0:
                    col = C_RGB[5] if (x < 18 and lit > 0.60) else (C_RGB[4] if x < 42 else C_RGB[3])
                elif rel_y <= 2:
                    col = C_RGB[5] if (x < 16 and (lit > 0.70 or trefoil) and rel_y == 1) else (
                        C_RGB[4] if lit > 0.44 else (C_RGB[3] if x < 46 else C_RGB[2])
                    )
                else:
                    col = C_RGB[3] if (x < 28 and lit > 0.44) else (C_RGB[2] if lit > 0.24 else C_RGB[1])
            elif rel_y == lip_h:
                col = V_RGB[0]
            elif rel_y == lip_h + 1:
                col = V_RGB[0] if (x > 36 or lip_h >= 7) else V_RGB[1]
            elif rel_y == lip_h + 2 and (x > 34 or lip_h >= 6):
                col = V_RGB[1] if x > 42 else V_RGB[2]
            else:
                col = shade_mosswood_rock_pixel(
                    x, rel_y, W, S, boulders, b_idx, b_margin, b_grain, b_micro,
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
# CORNER (64x96 RGBA) — 45° MOSSY GREYWACKE & CLOVER-TURF BLUFF CORNER
# ---------------------------------------------------------------------------
def render_corner_piece(seed: int = 7509) -> np.ndarray:
    """Render corner.png (64x96 RGBA): 45° moss-veined woodland greywacke cliff bluff corner.

    Preserves exact corner silhouette alpha mask while evaluating the exact same `face-96`
    woodland boulder & clover-moss lip generator in rim-relative coordinates (zero fish-scales or streak!).
    """
    W, H = 64, 96
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    S = 86
    boulders = build_boulders_96_c()

    b_idx = np.zeros((S, W), dtype=np.int32)
    b_margin = np.zeros((S, W), dtype=np.float32)
    b_grain = np.zeros((S, W), dtype=np.float32)
    b_micro = np.zeros((S, W), dtype=np.float32)

    for ry in range(S):
        for x in range(W):
            bi, _, _, margin, _, gr, mc = mosswood_boulder_field(
                x, ry, boulders, seed, period_x=W, periodic=False
            )
            b_idx[ry, x] = bi
            b_margin[ry, x] = margin
            b_grain[ry, x] = gr
            b_micro[ry, x] = mc

    lips = [eval_clover_moss_lip(x, variant=2, seed=seed, max_lip=7.0) for x in range(W)]

    for x in range(W):
        dx_c = abs(x - 31.5)
        chamfer = max(0.0, dx_c - 6.0) * 0.45
        swell = int(round(math.sin(x * 0.34 + 0.8) * 0.9))
        y_top = max(3, int(round(16.5 - chamfer)) + swell)
        y_bot = min(H, int(round(95.0 - chamfer * 0.80)) + swell)

        x_trim = 2 if (x in (0, 63) and hash2(x, 19, seed) > 0.35) else 0
        y0 = y_top + x_trim
        y1 = y_bot - x_trim
        eff_span = y1 - y0
        if eff_span <= 8:
            continue

        bias = _cylinder_turn_bias(x, W)
        raw_lip_y, u_lip, _ = lips[x]
        lip_h = max(5, min(7, raw_lip_y - (1 if dx_c > 22 else 0)))

        for y in range(y0, y1):
            rel_y = min(S - 1, y - y0)
            from_bot = (y1 - 1) - y
            if rel_y < lip_h:
                cl = hash2(x // 2, rel_y, seed + 43)
                vy = rel_y / max(1.0, float(lip_h - 1))
                lit = (1.0 - vy) * 0.64 + (1.0 - max(0.0, u_lip - 0.25)) * 0.20 + bias * 0.34 + (cl - 0.5) * 0.18
                if rel_y == lip_h - 1:
                    col = C_RGB[1] if x < 31 else C_RGB[0]
                elif rel_y == 0:
                    col = C_RGB[5] if x < 30 else (C_RGB[4] if x < 42 else C_RGB[3])
                elif rel_y <= 2:
                    col = (C_RGB[4] if lit > 0.46 else C_RGB[3]) if x < 33 else (C_RGB[2] if lit > 0.24 else C_RGB[1])
                else:
                    col = C_RGB[3] if (x < 28 and lit > 0.44) else (C_RGB[2] if x < 36 else C_RGB[1])
            elif rel_y == lip_h:
                col = V_RGB[0]
            elif rel_y == lip_h + 1:
                col = V_RGB[0] if x >= 33 else V_RGB[1]
            elif rel_y == lip_h + 2 and (x >= 31 or lip_h >= 6):
                col = V_RGB[1] if x >= 38 else V_RGB[2]
            else:
                col = shade_mosswood_rock_pixel(
                    x, rel_y, W, S, boulders, b_idx, b_margin, b_grain, b_micro,
                    foot_start=max(float(lip_h + 6), float(eff_span - 11.0)),
                    foot_span=10.0,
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
# SIDE (32x96 RGBA) — 0..15 SUNLIT WEST FLANK, 16..31 SHADED EAST FLANK
# ---------------------------------------------------------------------------
def render_side_piece(face_ref: np.ndarray, seed: int = 7613) -> np.ndarray:
    """Render side.png (32x96 RGBA): x=0..15 sunlit west flank, x=16..31 shaded east flank."""
    W, H = 32, 96
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    rock_index = {c: i for i, c in enumerate(ROCK11_RGB)}
    clover_index = {c: i for i, c in enumerate(C_RGB)}

    def shift_col(c: tuple[int, int, int], step: int) -> tuple[int, int, int]:
        if c in rock_index:
            return ROCK11_RGB[max(0, min(len(ROCK11_RGB) - 1, rock_index[c] + step))]
        if c in clover_index:
            return C_RGB[max(0, min(len(C_RGB) - 1, clover_index[c] + (1 if step > 0 else -1 if step < 0 else 0)))]
        return c

    for y in range(H):
        w_jut = 0 if (value_noise_2d(1.0, y, 5.0, 9.5, seed) >= 0.30) else 1
        e_jut = 0 if (value_noise_2d(29.0, y, 5.0, 9.5, seed + 37) >= 0.30) else 1

        # West sunlit flank (x = w_jut .. 15)
        for x in range(w_jut, 16):
            src_x = (x + 14) % 64
            base_c = tuple(int(v) for v in face_ref[y, src_x, :3])
            if x == w_jut:
                c = V_RGB[1] if y > 80 else (C_RGB[3] if y <= 6 else R_RGB[1])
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
# RIM (48x16 RGBA) — 0..15 NORTH, 16..31 WEST, 32..47 EAST CLOVER-MOSS RIM
# ---------------------------------------------------------------------------
def render_rim_piece(seed: int = 7719) -> np.ndarray:
    """Render rim.png (48x16 RGBA): 0..15 north, 16..31 west, 32..47 east clover-moss rim."""
    W, H = 48, 16
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    # 1) North plush clover-moss rim (x=0..15, y=0 outer cliff lip, scalloped inward)
    for x in range(16):
        wave = value_noise_periodic_x(x, 1.0, 16, 4.5, 4.0, seed)
        reach = 5 + int(round(wave * 2.2))
        for y in range(reach):
            if y == 0:
                col = C_RGB[0] if wave < 0.36 else C_RGB[1]
            elif y == 1:
                col = C_RGB[4] if wave > 0.42 else C_RGB[3]
            elif y == 2:
                col = C_RGB[5] if (wave > 0.52 and (x % 5 in (1, 2, 3))) else C_RGB[4]
            elif y == 3:
                col = C_RGB[3] if wave > 0.38 else C_RGB[2]
            else:
                col = C_RGB[2] if y == 4 else C_RGB[3]
            rgba[y, x, :3] = col
            rgba[y, x, 3] = 255

    # 2) West sunlit clover-moss rim (x=16..31, dx=x-16=0 outer west edge)
    for y in range(16):
        wave = value_noise_periodic_x(y, 2.0, 16, 4.5, 4.0, seed + 29)
        reach = 5 + int(round(wave * 2.2))
        for dx in range(reach):
            x = 16 + dx
            if dx == 0:
                col = C_RGB[1]
            elif dx == 1:
                col = C_RGB[4]
            elif dx == 2:
                col = C_RGB[5] if wave > 0.46 else C_RGB[4]
            elif dx == 3:
                col = C_RGB[3]
            else:
                col = C_RGB[3] if dx == 4 else C_RGB[2]
            rgba[y, x, :3] = col
            rgba[y, x, 3] = 255

    # 3) East shaded pine-clover rim (x=32..47, de=47-x=0 outer east edge)
    for y in range(16):
        wave = value_noise_periodic_x(y, 3.0, 16, 4.5, 4.0, seed + 61)
        reach = 5 + int(round(wave * 2.2))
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
                col = C_RGB[2]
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
                nbrs = [op[y - 1, x], op[y + 1, x], op[y, xm], op[y, xp]]
                if sum(int(v) for v in nbrs) >= 3:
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
                n_orth = 0
                if y > 0 and op[y - 1, x]:
                    n_orth += 1
                if y + 1 < H and op[y + 1, x]:
                    n_orth += 1
                if op[y, (x - 1) % W]:
                    n_orth += 1
                if op[y, (x + 1) % W]:
                    n_orth += 1
                if n_orth < 2:
                    rgba[y, x] = (0, 0, 0, 0)
                    changed = True
        if not changed:
            break


# ---------------------------------------------------------------------------
# DROP (64x48 RGBA) — ORGANIC WOODLAND BOULDERS IN y=0..31 (y=32..47 ALPHA=0!)
# ---------------------------------------------------------------------------
def render_drop_piece(seed: int = 7823) -> np.ndarray:
    """Render drop.png (64x48 RGBA) satisfying S1 & S2:
      - `y = 30..47` is 100% transparent (`alpha = 0`, zero `(63,29)` 1px spur, zero `sheerPaint.ts` `r >= 32` speckle!).
      - Strictly monotonic luma decay from `face-48` row 47 (`~38..42`) -> `drop` row 0 (`V2/V1`, luma `<= 32`) ->
        `V1` (`y=5..15`) -> `V0` (`y=16..28`), ZERO bright horizontal sandwich band!
      - Asymmetric unequal diagonal cracks (`x ~ 13.0, 36.0, 51.0`, widths `23, 15, 26` — NOT a 20px grid!)
        and asymmetric gently undulating bottom outline (`y_end` in `21..28`, shallow `22` at `x=0/63`).
    """
    W, H = 64, 48
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    knots = [
        (0.0, 22.0),
        (7.5, 21.0),
        (16.5, 24.8),
        (24.0, 28.2),
        (31.5, 23.8),
        (38.0, 21.0),
        (46.0, 26.8),
        (55.5, 22.8),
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
        (13.0, 0.15, 1.35),
        (36.0, -0.17, 1.45),
        (51.0, 0.14, 1.25),
    ]

    for x in range(W):
        max_y = max_ys[x]
        xf = _periodic_seam_x(x, W)
        min_cd_top = min(abs(wrap_dx(xf, cx0, W)) for cx0, _, _ in crack_specs)
        belly = smoothstep(1.2, 4.2, min_cd_top)
        grain_x = (value_noise_periodic_x(xf, 2.5, W, 10.6, 4.0, seed + 17) - 0.5) * 0.22

        for y in range(max_y):
            crack_pen = 0.0
            for cx0, drift, cw in crack_specs:
                d_c = abs(wrap_dx(xf, cx0 + y * drift, W))
                if d_c < cw + 1.1:
                    crack_pen = max(crack_pen, (1.0 - d_c / (cw + 1.1)) * 1.35)

            dist_tip = max_y - 1 - y
            val = 0.38 + belly * 0.36 + grain_x - (y / 14.5) * 1.34 - crack_pen

            if dist_tip <= 2 or y >= 15:
                col = V_RGB[0]
            elif y == 0 and x == 23 and crack_pen == 0.0:
                col = V_RGB[3]
            elif val > 0.80 and y <= 3:
                col = V_RGB[2]
            elif val > 0.04 and y <= 14 and dist_tip >= 4:
                col = V_RGB[1]
            else:
                col = V_RGB[0]

            rgba[y, x, :3] = col
            rgba[y, x, 3] = 255

    _cleanup_binary_alpha(rgba, y_start=15)
    rgba[30:, :, :] = 0  # y=30..47 strictly 100% transparent!
    return rgba


# ---------------------------------------------------------------------------
# STAIRS-1 (32x80 OPAQUE) & STAIRS-2 (32x160 OPAQUE) — MOSSY FLAGSTONE STEPS
# ---------------------------------------------------------------------------
def render_mossy_flagstone_stairs(H: int, face_ref: np.ndarray, seed: int = 7919) -> np.ndarray:
    """Render stairs-1.png (32x80 opaque) or stairs-2.png (32x160 opaque).

    Hand-laid woodland greywacke & slate mossy flagstone steps:
      - Clean natural split-slate landing tread on `stairs-2` (`y=75..84`) with ZERO framed plaque/gem/carving.
      - Clean sunlit bottom stone step (`y=H-5..H-2`) + crisp 1px dark contact shadow (`y=H-1`)
        with ZERO black trench at the foot!
    """
    W = 32
    rgba = np.zeros((H, W, 4), dtype=np.uint8)
    rgb = np.zeros((H, W, 3), dtype=np.uint8)

    # 1. Outer mossy cliff shoulders from upper/mid sunlit face_ref (avoiding dark cliff foot!)
    for y in range(H):
        fy = y if y < 68 else (20 + ((y - 20) % 48))
        fy = max(0, min(70, fy))
        for x in range(0, 6):
            rgb[y, x] = face_ref[fy, x, :3]
        for x in range(26, 32):
            rgb[y, x] = face_ref[fy, 64 - (32 - x), :3]
        if y == H - 1:
            for x in list(range(0, 6)) + list(range(26, 32)):
                rgb[y, x] = V_RGB[1]

    # 2. Rough-hewn mossy greywacke boulder kerbs (x=5..7, x=24..26) — clean stone all the way to y=H-2!
    for y in range(5, H):
        if y == H - 1:
            for bx in (4, 5, 6, 7, 24, 25, 26, 27):
                rgb[y, bx] = V_RGB[1]
            continue

        blk_mod = (y - 5) % 14
        jut_l = 1 if (16 <= (y % 44) <= 25 and y < H - 6) else 0
        jut_r = 1 if (28 <= (y % 44) <= 37 and y < H - 6) else 0
        rgb[y, 4 + jut_l] = V_RGB[1]
        rgb[y, 27 - jut_r] = V_RGB[1]

        moss_l = (2 <= (y % 22) <= 7) and y < H - 12
        moss_r = (13 <= (y % 22) <= 18) and y < H - 12

        for bx in (5, 6, 7):
            if bx <= 4 + jut_l:
                continue
            if moss_l and bx in (5, 6):
                my = (y % 22) - 2
                col = C_RGB[5] if (my == 0 and bx == 5) else (
                    C_RGB[4] if (my <= 1 and bx == 5) else (C_RGB[3] if my <= 3 else C_RGB[1])
                )
            elif blk_mod == 0:
                col = V_RGB[2] if bx != 6 else R_RGB[1]
            elif blk_mod in (1, 2):
                col = R_RGB[5] if (blk_mod == 1 and bx in (5, 6)) else R_RGB[4]
            else:
                col = R_RGB[4] if bx == 5 else (R_RGB[2] if bx == 6 else R_RGB[1])
            rgb[y, bx] = col

        for bx in (24, 25, 26):
            if bx >= 27 - jut_r:
                continue
            if moss_r and bx in (25, 26):
                my = (y % 22) - 13
                col = C_RGB[4] if (my == 0 and bx == 25) else (
                    C_RGB[3] if (my <= 2 and bx == 25) else (C_RGB[2] if my <= 3 else C_RGB[0])
                )
            elif blk_mod == 0:
                col = V_RGB[2] if bx != 24 else R_RGB[0]
            elif blk_mod in (1, 2):
                col = R_RGB[4] if (blk_mod == 1 and bx == 24) else R_RGB[2]
            else:
                col = R_RGB[3] if bx == 24 else (R_RGB[2] if bx == 25 else R_RGB[1])
            rgb[y, bx] = col

    # 3. Top clover-moss & split flagstone threshold (y=0..9, x=5..26, ending with 1px nosing shadow at y=9)
    for y in range(0, 10):
        for x in range(5, 27):
            if x in (5, 26) and y <= 4:
                rgb[y, x] = C_RGB[4] if y <= 1 else (C_RGB[3] if y == 2 else C_RGB[1])
                continue
            if x in (6, 7, 24, 25):
                if y == 0:
                    rgb[y, x] = C_RGB[4] if x in (6, 25) else C_RGB[3]
                elif y == 1:
                    rgb[y, x] = C_RGB[3] if x in (6, 25) else R_RGB[5]
                elif y == 2:
                    rgb[y, x] = C_RGB[2] if x in (6, 25) else R_RGB[4]
                elif y <= 6:
                    rgb[y, x] = R_RGB[4] if x in (6, 24) else R_RGB[2]
                else:
                    rgb[y, x] = R_RGB[1] if y <= 8 else V_RGB[2]
                continue
            if x < 8 or x > 23:
                continue

            gr = hash2(x // 2, y, seed + 37)
            is_joint = x in (13, 19)
            if y <= 1:
                if x in (8, 9, 22, 23):
                    col = C_RGB[5] if (y == 0 and x == 8) else (C_RGB[4] if y == 0 else C_RGB[3])
                elif is_joint and y == 1:
                    col = C_RGB[2]
                else:
                    col = R_RGB[5] if (10 <= x <= 21 and gr > 0.36) else R_RGB[4]
            elif y <= 5:
                if x in (8, 23) and y <= 3:
                    col = C_RGB[2]
                elif is_joint:
                    col = R_RGB[2]
                else:
                    col = R_RGB[5] if (10 <= x <= 21 and y <= 3 and gr > 0.38) else R_RGB[4]
            elif y == 6:
                col = R_RGB[3] if is_joint else (R_RGB[6] if 10 <= x <= 21 else R_RGB[4])
            elif y == 7:
                col = R_RGB[2] if is_joint else (R_RGB[3] if 9 <= x <= 22 else R_RGB[2])
            elif y == 8:
                col = R_RGB[1] if 9 <= x <= 22 else R_RGB[0]
            else:
                col = V_RGB[1]
            rgb[y, x] = col

    # 4. Mossy split-slate flagstone steps (y=10..H-1, x=8..23, exact 5px per step!)
    step_h = 5
    for y in range(10, H):
        # Clean natural split-flagstone woodland landing on stairs-2 (y = 75..84, uniform tread brightness matching steps above & below!)
        if H == 160 and 75 <= y <= 84:
            ly = y - 75
            for x in range(8, 24):
                dx_c = abs(x - 15.5)
                gr = hash2(x // 2, ly + 31, seed + 99)
                is_joint = (x == 14 and ly <= 3) or (x == 18 and 4 <= ly <= 7)
                if ly == 0:
                    if x in (8, 9):
                        col = C_RGB[3] if x == 8 else R_RGB[3]
                    elif is_joint:
                        col = R_RGB[2]
                    elif dx_c <= 5.4:
                        col = R_RGB[5] if gr > 0.42 else R_RGB[4]
                    else:
                        col = R_RGB[3]
                elif ly <= 2:
                    if x == 8 or is_joint:
                        col = R_RGB[2]
                    elif dx_c <= 5.4:
                        col = R_RGB[4] if gr > 0.36 else R_RGB[3]
                    else:
                        col = R_RGB[3] if x < 22 else R_RGB[2]
                elif ly == 3:
                    # Subtle horizontal split-flagstone bedding joint across the landing slab
                    col = C_RGB[1] if x in (22, 23) else (R_RGB[1] if (x in (8, 23) or gr < 0.46) else R_RGB[2])
                elif ly <= 6:
                    if x in (22, 23) and ly == 4:
                        col = C_RGB[2] if x == 22 else C_RGB[1]
                    elif x in (8, 23) or is_joint:
                        col = R_RGB[1] if ly == 6 else R_RGB[2]
                    elif ly == 4:
                        col = R_RGB[5] if (dx_c <= 5.0 and gr > 0.48) else R_RGB[4]
                    else:
                        col = R_RGB[4] if (dx_c <= 5.0 and gr > 0.44 and ly == 5) else R_RGB[3]
                elif ly == 7:
                    col = R_RGB[2] if (9 <= x <= 22 and not is_joint) else R_RGB[1]
                elif ly == 8:
                    col = R_RGB[0] if x in (8, 23) else R_RGB[1]
                else:
                    col = V_RGB[1] if (x <= 9 or x == 23 or gr < 0.42) else V_RGB[2]
                rgb[y, x] = col
            continue

        # Clean sunlit bottom flagstone step (y = H-5 .. H-2) + crisp 1px dark contact shadow (y = H-1)
        if y >= H - 5:
            by = y - (H - 5)  # 0..4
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
                    col = V_RGB[1]  # crisp 1px dark ground contact shadow
                rgb[y, x] = col
            continue

        adj_y = (y - 10) if (H < 160 or y < 75) else (y - 85)
        step_idx = adj_y // step_h
        ry = adj_y % step_h
        j1 = (13, 15, 12, 16)[step_idx % 4]
        j2 = (19, 20, 18, 21)[(step_idx + 1) % 4]

        for x in range(8, 24):
            dx_c = abs(x - 15.5)
            gr = hash2(x // 2, step_idx * 7 + ry, seed + 109)
            is_joint = (x == j1) or (step_idx % 2 == 0 and x == j2)

            moss_left = (x in (8, 9)) and (step_idx % 4 == 0) and (ry <= 1) and y < H - 15
            moss_right = (x in (22, 23)) and (step_idx % 4 == 2) and (ry <= 1) and y < H - 15

            if moss_left:
                col = C_RGB[4] if ry == 0 else C_RGB[2]
            elif moss_right:
                col = C_RGB[3] if ry == 0 else C_RGB[1]
            elif ry == 0:
                if x == 8:
                    col = R_RGB[2]
                elif is_joint:
                    col = C_RGB[2] if (step_idx % 3 == 2) else R_RGB[2]
                elif dx_c <= 5.4:
                    col = R_RGB[6] if gr > 0.38 else R_RGB[5]
                else:
                    col = R_RGB[4] if gr > 0.32 else R_RGB[3]
            elif ry == 1:
                if x == 8 or is_joint:
                    col = R_RGB[2]
                elif dx_c <= 5.6:
                    col = R_RGB[5] if gr > 0.42 else R_RGB[4]
                else:
                    col = R_RGB[3]
            elif ry == 2:
                if x in (8, 23) or is_joint:
                    col = R_RGB[1]
                else:
                    col = R_RGB[4] if (dx_c <= 4.5 and gr > 0.44) else R_RGB[3]
            elif ry == 3:
                col = R_RGB[0] if (x in (8, 23) or is_joint) else R_RGB[1]
            else:
                col = V_RGB[1] if (x <= 9 or x == 23 or gr < 0.40) else V_RGB[2]

            rgb[y, x] = col

    rgba[:, :, :3] = rgb
    rgba[:, :, 3] = 255
    return rgba


# ---------------------------------------------------------------------------
# FALLS (192x64 RGBA) — 4-FRAME CRYSTAL FOREST SPRING WATERFALL
# ---------------------------------------------------------------------------
def render_falls_piece(seed: int = 8013) -> np.ndarray:
    """Render falls.png (192x64 RGBA): 4 animated 48x64 frames of Beodeul crystal forest spring waterfall.

    Contract:
      - x_local = 7..40: crystal spring crest y=0..15, seamless 32px cascade y=16..47
      - wide billowing white/cyan spring-pool splash foam y=48..63 across x_local = 1..46
        (overhanging the shaft by 6px on both left c=1..6 and right c=41..46!)
    """
    W, H = 192, 64
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    for frame in range(4):
        ox = frame * 48
        phase_y = frame * 8  # exact 8px shift per frame over 32px vertical repeat!

        for lx in range(48):
            x = ox + lx

            # 1) Crystal spring crest spilling over mossy slate rim (y=0..15, x_local=7..40)
            if 7 <= lx <= 40:
                u = (lx - 7) / 33.0
                lip_curve = int(round(1.8 + 1.3 * math.sin(u * math.pi) + 0.5 * math.cos(lx * 0.55)))
                edge_l = lx - 7
                edge_r = 40 - lx
                for y in range(lip_curve, 16):
                    py_crest = (y - 16 - phase_y) % 32
                    s_col = value_noise_periodic_x(py_crest, lx * 1.30, 32, 5.4, 2.4, seed + 13)
                    rip = math.sin(y * 0.85 - frame * math.pi * 0.5 + math.sin(lx * 0.48) * 0.85)

                    if y < lip_curve + 2:
                        col = W_RGB[0] if (edge_l < 2 or edge_r < 3) else W_RGB[1]
                    elif y < 8:
                        if edge_r == 0:
                            col = W_RGB[0]
                        elif edge_r <= 2:
                            col = W_RGB[1]
                        elif rip > 0.34 and s_col > 0.56:
                            col = W_RGB[4]
                        elif rip > 0.10 or s_col > 0.46:
                            col = W_RGB[3]
                        else:
                            col = W_RGB[2] if s_col > 0.30 else W_RGB[1]
                    else:
                        if edge_r == 0:
                            col = W_RGB[0]
                        elif edge_r <= 2:
                            col = W_RGB[1] if s_col > 0.48 else W_RGB[0]
                        elif edge_l == 0:
                            col = W_RGB[2]
                        elif (s_col > 0.56 and 8 <= y <= 13) or (9 <= y <= 11 and rip > 0.12):
                            col = W_RGB[4]
                        elif s_col > 0.36 or rip > -0.18:
                            col = W_RGB[3]
                        elif s_col > 0.22:
                            col = W_RGB[2]
                        else:
                            col = W_RGB[1]
                    rgba[y, x, :3] = col
                    rgba[y, x, 3] = 255

            # 2) Cascading crystal aqua-teal spring ribbons (y=16..47, x_local=7..40, seamless 32px loop!)
            if 7 <= lx <= 40:
                edge_l = lx - 7
                edge_r = 40 - lx
                for y in range(16, 48):
                    py = (y - 16 - phase_y) % 32
                    s1 = value_noise_periodic_x(py, lx * 1.30, 32, 5.4, 2.4, seed + 13)
                    s2 = value_noise_periodic_x(py, lx * 0.72 + 6.0, 32, 10.2, 3.5, seed + 31)
                    flow = s1 * 0.64 + s2 * 0.36

                    if edge_r == 0:
                        col = W_RGB[0]
                    elif edge_r <= 2:
                        col = W_RGB[1] if flow > 0.44 else W_RGB[0]
                    elif edge_l == 0:
                        col = W_RGB[3] if flow > 0.50 else W_RGB[2]
                    else:
                        if flow > 0.72:
                            col = W_RGB[4]
                        elif flow > 0.55:
                            col = W_RGB[3]
                        elif flow > 0.38:
                            col = W_RGB[2]
                        elif flow > 0.22:
                            col = W_RGB[1]
                        else:
                            col = W_RGB[0]

                    rgba[y, x, :3] = col
                    rgba[y, x, 3] = 255

            # 3) Wide billowing spring-pool splash foam across lx = 1..46 (full 6px left & right overhang!)
            if 1 <= lx <= 46:
                u_sp = abs(lx - 23.5) / 22.5
                puff_wave = (
                    0.50 * math.sin(lx * 0.40 + frame * math.pi * 0.5)
                    + 0.35 * math.cos(lx * 0.72 - frame * math.pi * 0.5)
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
                    bub = value_noise_2d(lx + frame * 3.2, y + frame * 1.4, 3.0, 2.4, seed + 73)
                    is_bot_rim = (y == y_max - 1)
                    is_outer_tip = (lx in (1, 46)) or (lx in (2, 45) and (y == y_min or is_bot_rim))

                    if is_bot_rim:
                        col = W_RGB[1] if (bub < 0.45 or lx <= 3 or lx >= 44) else W_RGB[2]
                    elif is_outer_tip:
                        col = W_RGB[2] if dy_sp > 0.55 else W_RGB[3]
                    elif y == y_min and (lx < 7 or lx > 40):
                        col = W_RGB[4] if bub > 0.36 else W_RGB[3]
                    elif dy_sp < 0.46:
                        col = W_RGB[4] if (bub > 0.30 or dy_sp < 0.24) else W_RGB[3]
                    elif dy_sp < 0.78:
                        col = W_RGB[4] if (bub > 0.56 and u_sp < 0.78) else (W_RGB[3] if bub > 0.26 else W_RGB[2])
                    else:
                        col = W_RGB[3] if (bub > 0.62 and u_sp < 0.65) else W_RGB[2]

                    rgba[y, x, :3] = col
                    rgba[y, x, 3] = 255

    return rgba


# ---------------------------------------------------------------------------
# CAVE-UPPER (32x32 RGBA) & CAVE-LOWER (32x48 RGBA) — NATURAL CRAGGY FOREST CAVE
# ---------------------------------------------------------------------------
def render_cave_pieces(seed: int = 8109) -> tuple[np.ndarray, np.ndarray]:
    """Render cave-upper.png (32x32 RGBA) & cave-lower.png (32x48 RGBA) satisfying S3:
      - NO bottom stone sill: dark cavern mouth (`V0/V1`) stays open all the way down to `y=47` of `cave-lower`!
      - NO dark outer 1-2px rectangle border on `x=0..1` or `x=30..31`: outer mossy greywacke columns `x=0..7` & `x=24..31`
        use the exact same woodland boulder tones (`R4/R3/R2/R1/V3`) as `face-48`/`face-96` and transparent
        `alpha=0` above the irregular rocky arch top (`y=0..14` of `cave-upper`), blending onto cliff faces with zero frame!
      - Asymmetric uneven craggy jambs (`x_left` in `8..12`, `x_right` in `20..24`, `2..4px` boulder bulges) +
        4 curved interior depth zones (`V3 -> V2 -> V1 -> V0`).
    """
    W, H_FULL = 32, 80
    full = np.zeros((H_FULL, W, 4), dtype=np.uint8)

    cave_boulders = [
        WoodlandBoulder(cx=9.0,  cy=10.5, rx=7.0, ry=6.0, z=1.42, tilt=0.16,  ridge_x=-0.10, ledge_y=-0.42, tone_bias=0.14, moss_cap=0.55),
        WoodlandBoulder(cx=16.5, cy=9.0,  rx=6.8, ry=5.8, z=1.48, tilt=-0.12, ridge_x=-0.14, ledge_y=-0.44, tone_bias=0.12),
        WoodlandBoulder(cx=23.8, cy=11.0, rx=7.0, ry=6.2, z=1.28, tilt=-0.18, ridge_x=-0.16, ledge_y=-0.40, tone_bias=-0.06, moss_cap=0.45),
        # Left craggy mossy wall boulders (extend cleanly past x=0 with zero outer border!)
        WoodlandBoulder(cx=4.5,  cy=23.5, rx=7.8, ry=7.5, z=1.46, tilt=0.18,  ridge_x=0.04,  ledge_y=-0.44, tone_bias=0.12, moss_cap=0.55),
        WoodlandBoulder(cx=2.5,  cy=35.5, rx=7.4, ry=7.8, z=1.32, tilt=-0.15, ridge_x=-0.05, ledge_y=-0.42, tone_bias=0.04, moss_vein=True),
        WoodlandBoulder(cx=5.5,  cy=48.5, rx=8.0, ry=8.4, z=1.50, tilt=0.16,  ridge_x=0.06,  ledge_y=-0.45, tone_bias=0.10, moss_cap=0.60),
        WoodlandBoulder(cx=2.8,  cy=61.5, rx=7.4, ry=7.8, z=1.30, tilt=-0.14, ridge_x=-0.06, ledge_y=-0.42, tone_bias=0.02),
        WoodlandBoulder(cx=4.5,  cy=73.5, rx=7.8, ry=7.2, z=1.38, tilt=0.14,  ridge_x=0.02,  ledge_y=-0.42, tone_bias=0.04),
        # Right craggy mossy wall boulders (extend cleanly past x=31 with zero outer border!)
        WoodlandBoulder(cx=27.2, cy=25.5, rx=7.8, ry=7.6, z=1.36, tilt=-0.18, ridge_x=-0.16, ledge_y=-0.42, tone_bias=-0.04),
        WoodlandBoulder(cx=29.2, cy=38.5, rx=7.4, ry=7.8, z=1.24, tilt=0.15,  ridge_x=-0.18, ledge_y=-0.40, tone_bias=-0.08, moss_vein=True),
        WoodlandBoulder(cx=26.2, cy=52.0, rx=8.0, ry=8.4, z=1.40, tilt=-0.16, ridge_x=-0.14, ledge_y=-0.42, tone_bias=-0.02, moss_cap=0.50),
        WoodlandBoulder(cx=29.0, cy=64.0, rx=7.4, ry=7.6, z=1.22, tilt=0.14,  ridge_x=-0.18, ledge_y=-0.40, tone_bias=-0.08),
        WoodlandBoulder(cx=27.4, cy=74.0, rx=7.6, ry=7.0, z=1.28, tilt=-0.14, ridge_x=-0.15, ledge_y=-0.40, tone_bias=-0.06),
    ]

    b_idx = np.zeros((H_FULL, W), dtype=np.int32)
    b_margin = np.zeros((H_FULL, W), dtype=np.float32)
    b_grain = np.zeros((H_FULL, W), dtype=np.float32)
    b_micro = np.zeros((H_FULL, W), dtype=np.float32)
    for yf in range(H_FULL):
        for x in range(W):
            bi, _, _, margin, _, gr_b, mc_b = mosswood_boulder_field(
                x, yf, cave_boulders, seed + 31, period_x=W, periodic=False
            )
            b_idx[yf, x] = bi
            b_margin[yf, x] = margin
            b_grain[yf, x] = gr_b
            b_micro[yf, x] = mc_b

    arch_top: list[int] = []
    for x in range(W):
        nx = (x - 15.5) / 16.0
        jag = 1.1 * math.sin(x * 0.65 + 0.3) + 0.7 * math.cos(x * 1.15 + 1.1)
        top_y = int(round(2.5 + 12.2 * (nx * nx) + jag))
        arch_top.append(max(1, min(15, top_y)))

    for yf in range(H_FULL):
        bulge_l = (
            1.45 * math.sin(yf * 0.21 + 0.2)
            + 0.85 * math.cos(yf * 0.39 + 1.2)
            + (value_noise_2d(8.0, yf, 3.8, 4.6, seed + 53) - 0.5) * 1.4
        )
        bulge_r = (
            1.45 * math.sin(yf * 0.19 + 2.3)
            + 0.85 * math.cos(yf * 0.36 + 0.3)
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
                1.05 * math.sin(x * 0.62 + 0.6)
                + (value_noise_2d(x, 17.0, 3.0, 3.0, seed + 113) - 0.5) * 1.9
            )
            if abs(xc) < 1.18:
                y_ceil = 15.4 + 11.8 * (1.0 - math.sqrt(max(0.0, 1.0 - min(1.0, xc * xc)))) + ceil_jag * 0.75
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

                fiss1 = abs((yf - 31.0) - (x - 9.0) * 0.62 - math.sin(x * 0.4) * 0.8)
                fiss2 = abs((yf - 56.0) + (x - 22.0) * 0.56 - math.cos(yf * 0.2) * 0.8)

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
                col = shade_mosswood_rock_pixel(
                    x, yf, W, H_FULL, cave_boulders, b_idx, b_margin, b_grain, b_micro,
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
    """Render ladder.png (32x64 RGBA): mossy forest log & braided vine-rope ladder.

    Zones (sheerPaint.ts contract):
      - y = 0..15:  Hewn forest log stakes & braided vine-rope anchors on clover rim (y=0..3 transparent)
      - y = 16..47: Exact 32px vertical repeat (braided vine-rope x=8..10 & x=21..23, mossy log rungs every 8px)
      - y = 48..63: Bottom 16px knotted vine-rope ends anchored at ravine floor
    """
    W, H = 32, 64
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    def put(x: int, y: int, c: tuple[int, int, int]) -> None:
        if 0 <= x < W and 0 <= y < H:
            rgba[y, x, :3] = c
            rgba[y, x, 3] = 255

    # 1. Top plateau forest-log anchor stakes & braided vine-rope knots (y = 4..15)
    for rx0 in (8, 21):
        put(rx0 + 1, 4, T_RGB[4])
        put(rx0 + 2, 4, T_RGB[3])
        for y in range(5, 10):
            put(rx0, y, T_RGB[3] if y <= 7 else T_RGB[2])
            put(rx0 + 1, y, T_RGB[4] if y in (5, 6) else T_RGB[1])
            put(rx0 + 2, y, T_RGB[1] if y <= 7 else T_RGB[0])
            put(rx0 + 3, y, V_RGB[1])
        for y in range(10, 16):
            twist = (y % 4 < 2)
            put(rx0 - 1, y, V_RGB[1])
            put(rx0, y, T_RGB[3] if twist else C_RGB[3])
            put(rx0 + 1, y, T_RGB[2] if twist else T_RGB[1])
            put(rx0 + 2, y, T_RGB[0])
            put(rx0 + 3, y, V_RGB[1])

    # Clover-moss cushions hugging the base of the timber stakes
    for lx, ly, lc in (
        (6, 8, C_RGB[4]), (7, 7, C_RGB[5]), (7, 8, C_RGB[3]), (6, 9, C_RGB[2]),
        (24, 8, C_RGB[3]), (25, 9, C_RGB[1]),
    ):
        put(lx, ly, lc)

    # 2. Vertical braided vine-and-bast side ropes (y = 16..61, exact 32px periodic in y=16..47!)
    for y in range(16, 62):
        for rx0 in (8, 21):
            if y >= 60:
                put(rx0, y, T_RGB[1] if y == 60 else T_RGB[0])
                put(rx0 + 1, y, T_RGB[0] if y == 60 else V_RGB[1])
                if y == 60:
                    put(rx0 + 2, y, V_RGB[1])
                continue
            # Period-8 braided rope + intertwined living green vine strand (divides 32 cleanly!)
            tw = (y - 16) % 8
            put(rx0 - 1, y, V_RGB[2] if y < 56 else V_RGB[1])
            if tw in (0, 4):
                put(rx0, y, T_RGB[3])
                put(rx0 + 1, y, T_RGB[1])
                put(rx0 + 2, y, T_RGB[0])
            elif tw == 1:
                put(rx0, y, C_RGB[3])  # intertwined green vine strand!
                put(rx0 + 1, y, T_RGB[2])
                put(rx0 + 2, y, T_RGB[0])
            elif tw == 2:
                put(rx0, y, T_RGB[1])
                put(rx0 + 1, y, C_RGB[2])
                put(rx0 + 2, y, T_RGB[0])
            elif tw in (3, 7):
                put(rx0, y, T_RGB[2])
                put(rx0 + 1, y, T_RGB[1])
                put(rx0 + 2, y, T_RGB[0])
            elif tw == 5:
                put(rx0, y, T_RGB[2])
                put(rx0 + 1, y, T_RGB[3])
                put(rx0 + 2, y, T_RGB[0])
            else:
                put(rx0, y, T_RGB[1])
                put(rx0 + 1, y, T_RGB[2])
                put(rx0 + 2, y, T_RGB[0])
            put(rx0 + 3, y, V_RGB[1])

    # 3. Moss-flecked split forest-log rungs lashed every 8px (y = 18, 26, 34, 42, 50, 58)
    for idx_r, ry0 in enumerate((18, 26, 34, 42, 50, 58)):
        moss_side = (idx_r % 2 == 0)  # period 16px in y -> seamless across 32px repeat!
        for x in range(7, 25):
            if x in (8, 9, 21, 22):
                # Braided vine-rope lashing collar
                put(x, ry0 - 1, T_RGB[2] if x in (8, 21) else T_RGB[1])
                put(x, ry0, T_RGB[1] if x in (8, 21) else T_RGB[0])
                put(x, ry0 + 1, T_RGB[0])
                put(x, ry0 + 2, V_RGB[1])
            elif x in (7, 24):
                put(x, ry0, T_RGB[3] if x == 7 else T_RGB[1])
                put(x, ry0 + 1, T_RGB[1] if x == 7 else T_RGB[0])
                put(x, ry0 + 2, V_RGB[1])
            elif x in (10, 23):
                put(x, ry0, T_RGB[2] if x == 10 else T_RGB[1])
                put(x, ry0 + 1, T_RGB[0])
                put(x, ry0 + 2, V_RGB[1])
            else:
                # Forest log rung (x=11..20) with bark knot & tiny moss patch
                put(x, ry0 - 1, V_RGB[2])
                if (moss_side and x in (11, 12)) or (not moss_side and x in (18, 19)):
                    put(x, ry0, C_RGB[4] if x in (11, 18) else C_RGB[3])
                    put(x, ry0 + 1, C_RGB[2] if x in (11, 18) else T_RGB[1])
                elif x == 16:
                    put(x, ry0, T_RGB[2])
                    put(x, ry0 + 1, T_RGB[0])
                else:
                    put(x, ry0, T_RGB[4] if 12 <= x <= 18 else T_RGB[3])
                    put(x, ry0 + 1, T_RGB[2] if 12 <= x <= 18 else T_RGB[1])
                put(x, ry0 + 2, V_RGB[1])

    return rgba


def render_vine_piece() -> np.ndarray:
    """Render vine.png (16x64 RGBA): lush climbing Beodeul willow-ivy vine.

    Zones (sheerPaint.ts contract):
      - y = 0..15:  Plush clover-ivy rosette rooted at woodland cliff lip
      - y = 16..47: Exact 32px vertical periodic braided woody stem + trailing willow-ivy leaves
      - y = 48..63: Graceful tapered willow-ivy tendril tip
    """
    W, H = 16, 64
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    def put(x: int, y: int, c: tuple[int, int, int]) -> None:
        if 0 <= x < W and 0 <= y < H:
            rgba[y, x, :3] = c
            rgba[y, x, 3] = 255

    # 1. Clover-ivy crown rooted at cliff lip (y = 5..15)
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
            put(cx, y, T_RGB[2] if y % 3 == 0 else C_RGB[2])
            put(cx + 1, y, C_RGB[1] if y % 2 == 0 else C_RGB[0])
            put(cx + 2, y, V_RGB[1])

    # Drooping willow-ivy crown leaves (y=9..14)
    for dx, dy, c in (
        (-4, 10, C_RGB[4]), (-3, 10, C_RGB[5]), (-3, 11, C_RGB[3]), (-2, 11, C_RGB[2]),
        (-4, 11, C_RGB[3]), (-4, 12, C_RGB[2]), (-3, 12, C_RGB[1]), (-2, 12, V_RGB[1]),
        (2, 11, C_RGB[4]), (3, 11, C_RGB[3]), (4, 12, C_RGB[2]), (3, 12, C_RGB[1]),
        (4, 13, C_RGB[1]), (3, 13, V_RGB[1]),
    ):
        put(7 + dx, dy, c)

    # 2. Seamless 32px periodic climbing willow-ivy stem (y=16..47) + trailing tip (y=48..62)
    for y in range(16, 63):
        phase = ((y - 16) % 32) * (2.0 * math.pi / 16.0)
        cx = 7 + int(round(math.sin(phase) * 1.4))

        if y >= 58:
            if y <= 60:
                put(cx, y, C_RGB[3] if y == 58 else C_RGB[2])
                put(cx + 1, y, C_RGB[1] if y == 58 else C_RGB[0])
                put(cx + 2, y, V_RGB[1])
            else:
                put(cx, y, C_RGB[2] if y == 61 else C_RGB[1])
                put(cx + 1, y, V_RGB[1])
            continue

        # Braided woody vine stem + cool violet-slate cast shadow
        tw = (y - 16) % 4
        put(cx - 1, y, V_RGB[2])
        if tw in (0, 1):
            put(cx, y, C_RGB[2] if tw == 0 else T_RGB[2])
            put(cx + 1, y, C_RGB[1] if tw == 0 else T_RGB[0])
        else:
            put(cx, y, C_RGB[3] if tw == 2 else C_RGB[1])
            put(cx + 1, y, T_RGB[1] if tw == 2 else C_RGB[0])
        put(cx + 2, y, V_RGB[1])

        # Graceful drooping willow-ivy leaf clusters alternating left & right every 8px (period-32 aligned!)
        py32 = (y - 16) % 32
        if py32 in (1, 9, 17, 25) and y < 55:
            side = -1 if (py32 in (1, 17)) else 1
            if side < 0:
                put(cx - 2, y - 1, C_RGB[5])
                put(cx - 3, y - 1, C_RGB[4])
                put(cx - 2, y, C_RGB[4])
                put(cx - 3, y, C_RGB[3])
                put(cx - 4, y, C_RGB[3])
                put(cx - 5, y + 1, C_RGB[3])
                put(cx - 4, y + 1, C_RGB[2])
                put(cx - 3, y + 1, C_RGB[2])
                put(cx - 2, y + 1, C_RGB[1])
                put(cx - 5, y + 2, C_RGB[2])
                put(cx - 4, y + 2, C_RGB[1])
                put(cx - 5, y + 3, C_RGB[0])
                put(cx - 3, y + 2, V_RGB[1])
            else:
                put(cx + 2, y - 1, C_RGB[4])
                put(cx + 3, y - 1, C_RGB[3])
                put(cx + 2, y, C_RGB[3])
                put(cx + 3, y, C_RGB[3])
                put(cx + 4, y, C_RGB[2])
                put(cx + 2, y + 1, C_RGB[1])
                put(cx + 3, y + 1, C_RGB[2])
                put(cx + 4, y + 1, C_RGB[1])
                put(cx + 5, y + 1, C_RGB[2])
                put(cx + 4, y + 2, C_RGB[1])
                put(cx + 5, y + 2, C_RGB[0])
                put(cx + 5, y + 3, V_RGB[1])

        # Trefoil clover-ivy side sprout at mid-interval (py32 = 5, 13, 21, 29)
        if py32 in (5, 13, 21, 29) and y < 56:
            side = 1 if (py32 in (5, 21)) else -1
            if side < 0:
                put(cx - 2, y, C_RGB[5])
                put(cx - 3, y, C_RGB[4])
                put(cx - 3, y + 1, C_RGB[3])
                put(cx - 2, y + 1, C_RGB[1])
                put(cx - 3, y + 2, V_RGB[1])
            else:
                put(cx + 2, y, C_RGB[4])
                put(cx + 3, y, C_RGB[3])
                put(cx + 3, y + 1, C_RGB[2])
                put(cx + 2, y + 1, C_RGB[0])
                put(cx + 3, y + 2, V_RGB[1])

    return rgba


def render_bridge_piece() -> np.ndarray:
    """Render bridge.png (80x48 RGBA): mossy woodland timber & braided vine-rope footbridge.

    Exact sheerPaint.ts coordinates:
      - x = 0..31:  Left moss-capped log anchor posts (x=6..11) + left approach
      - x = 32..47: Center 16px horizontally repeating mossy hewn-timber span
      - x = 48..79: Right approach + right moss-capped log anchor posts (x=68..73)
      - y = 18..37: Hewn mossy timber walkable plank deck (20px tall)
    """
    W, H = 80, 48
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    def put(x: int, y: int, c: tuple[int, int, int]) -> None:
        if 0 <= x < W and 0 <= y < H:
            rgba[y, x, :3] = c
            rgba[y, x, 3] = 255

    def rail_catenary_y(x: int, base_y: float) -> int:
        if x < 24:
            t = (24 - x) / 14.0
            return int(round(base_y - min(1.3, max(0.0, t)) * 3.0))
        elif x > 55:
            t = (x - 55) / 14.0
            return int(round(base_y - min(1.3, max(0.0, t)) * 3.0))
        else:
            return int(round(base_y - 0.55 * math.cos(2.0 * math.pi * (x - 32) / 16.0)))

    # 1. Back braided vine-and-rope handrail + vertical rope balusters (y ~ 6..17)
    for x in range(10, 70):
        ry = rail_catenary_y(x, 8.8)
        xm16 = (x - 32) % 16
        tw = (x % 4 < 2)
        vine_wrap = xm16 in (6, 7, 14)
        put(x, ry - 1, C_RGB[4] if vine_wrap else (T_RGB[4] if tw else T_RGB[3]))
        put(x, ry, C_RGB[2] if vine_wrap else (T_RGB[2] if tw else T_RGB[1]))
        put(x, ry + 1, C_RGB[0] if vine_wrap else T_RGB[0])

        xm8 = x % 8
        if 14 <= x <= 65 and xm8 in (3, 4):
            for sy in range(ry + 2, 18):
                stw = ((sy + x) % 2 == 0)
                col = (T_RGB[3] if stw else T_RGB[2]) if xm8 == 3 else (T_RGB[1] if stw else T_RGB[0])
                put(x, sy, col)
            if xm8 == 4:
                for sy in range(ry + 2, 18):
                    put(x + 1, sy, V_RGB[1])

    # 2. Walkable mossy woodland split-timber plank deck (y = 18..37, x = 8..71)
    #    4 split-log planks per 16px span (4px wide each: 1px shadow gap + 3px rounded hewn plank!)
    for x in range(8, 72):
        xm4 = x % 4
        xm16 = (x - 32) % 16
        plank_id = xm16 // 4  # 0..3 periodic across center 16px span!
        is_gap = (xm4 == 0) and (12 <= x <= 68)
        grain_y = (25, 29, 24, 30)[plank_id]
        # Subtle woodland moss tufts creeping onto select plank ends (periodic mod 16!)
        top_moss = (plank_id == 1 and xm4 in (1, 2))
        bot_moss = (plank_id == 3 and xm4 in (2, 3))

        for y in range(18, 38):
            if y in (20, 21, 34, 35):
                # Continuous horizontal forest-log stringers & vine lashing binding the planks
                is_knot = (xm4 in (1, 2))
                is_vine_knot = (xm16 in (3, 4, 11, 12))
                if y in (20, 34):
                    col = C_RGB[3] if (is_vine_knot and y == 20) else (T_RGB[3] if is_knot else T_RGB[1])
                else:
                    col = C_RGB[1] if (is_vine_knot and y == 21) else (T_RGB[1] if is_knot else T_RGB[0])
            elif is_gap:
                col = V_RGB[0] if (22 <= y <= 33) else V_RGB[1]
            elif top_moss and y in (18, 19):
                col = C_RGB[4] if y == 18 else C_RGB[3]
            elif bot_moss and y in (36, 37):
                col = C_RGB[3] if y == 36 else C_RGB[1]
            else:
                warm_plank = (plank_id in (0, 2))
                if y == 18:
                    col = T_RGB[4] if xm4 in (1, 2) else T_RGB[2]
                elif y == 19:
                    col = T_RGB[3] if xm4 in (1, 2) else T_RGB[1]
                elif y == grain_y and xm4 == 2:
                    # Subtle woodgrain knot on split plank face
                    col = T_RGB[1]
                elif y == grain_y + 1 and xm4 == 1:
                    col = T_RGB[4]
                elif y == 36:
                    col = T_RGB[3] if xm4 in (1, 2) else T_RGB[1]
                elif y == 37:
                    col = T_RGB[1] if xm4 == 1 else T_RGB[0]
                else:
                    if xm4 == 1:
                        col = T_RGB[4] if (warm_plank and 22 <= y <= 31) else T_RGB[3]
                    elif xm4 == 2:
                        col = T_RGB[3] if warm_plank else T_RGB[2]
                    else:
                        col = T_RGB[1] if (22 <= y <= 32) else T_RGB[0]
            put(x, y, col)

        # Shadowed log bearer beam & trailing moss/vine underneath the footbridge (y=38..41, periodic mod 16!)
        put(x, 38, T_RGB[0] if not is_gap else V_RGB[1])
        put(x, 39, V_RGB[1] if not is_gap else V_RGB[0])
        if (x % 8 in (3, 4)) and 14 <= x <= 65:
            put(x, 40, C_RGB[2] if (xm16 == 11) else (T_RGB[1] if (x % 8 == 3) else T_RGB[0]))
            put(x, 41, C_RGB[0] if (xm16 == 11) else V_RGB[1])

    # 3. Foreground front braided vine-and-rope handrail (y ~ 33..37)
    for x in range(10, 70):
        fy = rail_catenary_y(x, 33.8)
        xm16 = (x - 32) % 16
        tw = ((x + 1) % 4 < 2)
        vine_wrap = xm16 in (2, 3, 10)
        put(x, fy - 1, C_RGB[4] if vine_wrap else (T_RGB[4] if tw else T_RGB[3]))
        put(x, fy, C_RGB[2] if vine_wrap else (T_RGB[2] if tw else T_RGB[1]))
        put(x, fy + 1, C_RGB[0] if vine_wrap else T_RGB[0])
        if 14 <= x <= 65 and (x % 8 in (3, 4)):
            for sy in range(fy + 2, 37):
                put(x, sy, T_RGB[2] if (x % 8 == 3) else T_RGB[0])

    # 4. Sturdy moss-capped woodland log anchor posts at both cliff rims (x=6..11 left, x=68..73 right)
    for px0 in (6, 68):
        for py0, py1 in ((3, 20), (26, 45)):
            for y in range(py0, py1 + 1):
                rel = y - py0
                for dx in range(6):
                    x = px0 + dx
                    if rel == 0 and dx in (0, 5):
                        continue

                    if rel == 0:
                        # Velvet clover-moss cap resting atop each log post!
                        col = C_RGB[5] if dx <= 2 else C_RGB[4]
                    elif rel == 1:
                        col = C_RGB[4] if dx == 1 else (C_RGB[3] if dx in (2, 3) else C_RGB[2])
                    elif rel == 2 and dx in (1, 2, 3):
                        col = C_RGB[2] if dx <= 2 else T_RGB[2]
                    elif rel in (5, 6, 7) and 1 <= dx <= 4:
                        # Braided rope collar binding handrail to log post
                        col = T_RGB[3] if (rel == 5 and dx <= 2) else (T_RGB[1] if dx <= 3 else T_RGB[0])
                    elif y == py1:
                        col = V_RGB[1]
                    else:
                        if dx == 0:
                            col = V_RGB[1]
                        elif dx == 1:
                            col = T_RGB[4] if (rel % 5 != 0) else T_RGB[3]
                        elif dx == 2:
                            col = T_RGB[3]
                        elif dx == 3:
                            col = T_RGB[2] if (rel % 4 != 0) else T_RGB[1]
                        elif dx == 4:
                            col = T_RGB[0]
                        else:
                            col = V_RGB[1]
                    put(x, y, col)

        # Clover-moss cushion hugging the base of each front log post
        lx0 = px0 - 1 if px0 < 40 else px0 + 4
        for dx, dy, lc in (
            (0, 41, C_RGB[5]), (1, 41, C_RGB[4]), (0, 42, C_RGB[3]), (1, 42, C_RGB[2]), (2, 42, C_RGB[1]),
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
    """Build a crisp 2x pixel-art contact sheet showcasing seamless 256px Beodeul Mosswood walls + all 19 pieces."""
    CW, CH = 980, 816
    sheet = Image.new("RGBA", (CW, CH), (16, 17, 32, 255))
    draw = ImageDraw.Draw(sheet)

    def paste_2x(arr: np.ndarray, x: int, y: int, label: str | None = None, checker: bool = True) -> None:
        h, w, _ = arr.shape
        w2, h2 = w * 2, h * 2
        if checker:
            chk = np.zeros((h2, w2, 4), dtype=np.uint8)
            yy, xx = np.indices((h2, w2))
            c_mask = ((xx // 8) + (yy // 8)) % 2 == 0
            chk[c_mask] = (28, 36, 44, 255)
            chk[~c_mask] = (20, 26, 34, 255)
            bg = Image.fromarray(chk, "RGBA")
            sheet.paste(bg, (x, y))
        im2 = Image.fromarray(arr, "RGBA").resize((w2, h2), Image.Resampling.NEAREST)
        sheet.paste(im2, (x, y), im2)
        draw.rectangle([x - 1, y - 1, x + w2, y + h2], outline=(67, 78, 89, 255), width=1)
        if label:
            draw.text((x, y - 13), label, fill=(120, 173, 106, 255))

    draw.text(
        (16, 10),
        "Beodeul Sheer Biome #3: WILLOW-FOREST & CLOVER-MOSS RAVINE (sheer-beodeul-mosswood) - 19-Piece Kit (2x)",
        fill=(216, 247, 250, 255),
    )

    # Palette swatch bar
    sx = 16
    for ramp_name, ramp in [("V", SHADOW), ("R", SLATE), ("C", CLOVER), ("W", SPRING), ("T", TIMBER)]:
        draw.text((sx, 28), ramp_name, fill=(178, 189, 185, 255))
        sx += 12
        for c in ramp:
            rgb = hx(c)
            draw.rectangle([sx, 28, sx + 12, 40], fill=(*rgb, 255), outline=(16, 17, 32, 255))
            sx += 13
        sx += 10

    # Row 1: Seamless 256px Beodeul Mosswood Cliff Wall + individual face-96-a, b, c
    pano_96 = np.concatenate(
        [pieces["face-96-a"], pieces["face-96-b"], pieces["face-96-c"], pieces["face-96-a"]], axis=1
    )
    paste_2x(pano_96, 16, 62, "Seamless 256px Clover-Moss Ravine Wall: [face-96-a | face-96-b | face-96-c | face-96-a]", checker=False)
    paste_2x(pieces["face-96-a"], 552, 62, "face-96-a", checker=False)
    paste_2x(pieces["face-96-b"], 692, 62, "face-96-b", checker=False)
    paste_2x(pieces["face-96-c"], 832, 62, "face-96-c", checker=False)

    # Row 2: face-48 seamless bluff + drop + falls (4-frame)
    pano_48 = np.concatenate([pieces["face-48-a"], pieces["face-48-b"], pieces["face-48-a"]], axis=1)
    paste_2x(pano_48, 16, 276, "Seamless 1-Tier Woodland Bluff: [face-48-a | face-48-b | face-48-a]", checker=False)
    paste_2x(pieces["drop"], 418, 276, "drop (64x48)")
    paste_2x(pieces["falls"], 568, 276, "falls (192x64 - 4-frame crystal forest spring)")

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

    # 1. face-96-a, face-96-b, face-96-c (64x96 opaque, mutually seamless <= 3.5!)
    pieces["face-96-a"] = render_face_panel(
        64, 96, build_boulders_96_a(),
        tuft_specs=[],
        variant=0, seed=7101,
    )
    pieces["face-96-b"] = render_face_panel(
        64, 96, build_boulders_96_b(),
        tuft_specs=[],
        variant=1, seed=7211,
    )
    pieces["face-96-c"] = render_face_panel(
        64, 96, build_boulders_96_c(),
        tuft_specs=[],
        variant=2, seed=7327,
    )

    # 2. face-48-a, face-48-b (64x48 opaque, shared edge boulders + distinct interiors, cross_seam <= 3.5!)
    pieces["face-48-a"] = render_face_panel(
        64, 48, build_boulders_48_a(),
        tuft_specs=[],
        variant=0, seed=7409,
    )
    pieces["face-48-b"] = render_face_panel(
        64, 48, build_boulders_48_b(),
        tuft_specs=[],
        variant=1, seed=7517,
    )

    # 3. lobe.png (64x96 RGBA) & lobe-96.png (64x128 RGBA) — strictly transparent top plateau cap!
    pieces["lobe"] = render_lobe_piece(H=96, rock_span=62, seed=7603)
    pieces["lobe-96"] = render_lobe_piece(H=128, rock_span=96, seed=7721)

    # 4. corner.png (64x96 RGBA), side.png (32x96 RGBA), rim.png (48x16 RGBA), drop.png (64x48 RGBA)
    pieces["corner"] = render_corner_piece(seed=7801)
    pieces["side"] = render_side_piece(pieces["face-96-b"], seed=7861)
    pieces["rim"] = render_rim_piece(seed=7903)
    pieces["drop"] = render_drop_piece(seed=7957)

    # 5. stairs-1.png (32x80 opaque) & stairs-2.png (32x160 opaque)
    pieces["stairs-1"] = render_mossy_flagstone_stairs(80, pieces["face-96-a"], seed=8009)
    pieces["stairs-2"] = render_mossy_flagstone_stairs(160, pieces["face-96-b"], seed=8051)

    # 6. falls.png (192x64 RGBA — 4-frame crystal forest spring waterfall)
    pieces["falls"] = render_falls_piece(seed=8107)

    # 7. cave-upper.png (32x32 RGBA) & cave-lower.png (32x48 RGBA)
    cave_up, cave_lo = render_cave_pieces(seed=8171)
    pieces["cave-upper"] = cave_up
    pieces["cave-lower"] = cave_lo

    # 8. ladder.png (32x64 RGBA), vine.png (16x64 RGBA), bridge.png (80x48 RGBA)
    pieces["ladder"] = render_ladder_piece()
    pieces["vine"] = render_vine_piece()
    pieces["bridge"] = render_bridge_piece()

    # Save all 19 PNGs & verify strict Fable-DNA metrics
    print(f"=== Beodeul Mosswood Sheer Cliff 19-Piece Kit Gate ({OUT_DIR.relative_to(ROOT)}) ===")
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
            top_row_opaque = int(np.sum(arr[0:4, :, 3] > 0))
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

    # Save ramps.json (11-step dark-to-light woodland greywacke-slate rock ramp V + R)
    rock_ramp = SHADOW + SLATE
    ramps_doc = {
        "style": "sheer-beodeul-mosswood",
        "rock": rock_ramp,
        "ramps": {
            "rock": rock_ramp,
            "shadow": SHADOW,
            "slate": SLATE,
            "clover": CLOVER,
            "spring": SPRING,
            "timber": TIMBER,
        },
    }
    ramps_path = BIOME_DIR / "ramps.json"
    ramps_path.write_text(json.dumps(ramps_doc, indent=2) + "\n", encoding="utf-8")
    print(f"  [SAVE] {ramps_path.relative_to(ROOT)} (rock={len(rock_ramp)} steps)")

    # Save 2x contact sheet in BOTH BIOME_DIR and OUT_DIR
    for sheet_path in (BIOME_DIR / "beodeul_mosswood_kit_2x.png", OUT_DIR / "beodeul_mosswood_kit_2x.png"):
        build_contact_sheet_2x(pieces, sheet_path)
        print(f"  [SAVE] {sheet_path.relative_to(ROOT)}")

    if not all_ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
