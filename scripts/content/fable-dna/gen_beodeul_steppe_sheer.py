#!/usr/bin/env python3
"""100% Original Fable-DNA 64x96 Monumental Sheer Cliff 19-Piece Kit — Beodeul Sheer Biome #1:
Beodeul Pastoral Steppe & Dry Limestone Terraces (`sheer-beodeul-steppe` / 버들 초원·건초 석회 단구).

Authors all 19 sheer terrain PNGs from scratch in `tiledata/fable-dna-beodeul-steppe/sheer/`,
plus `tiledata/fable-dna-beodeul-steppe/ramps.json` and a 2x contact sheet
`tiledata/fable-dna-beodeul-steppe/beodeul_steppe_kit_2x.png`.

Strictly locked to the 27-color Beodeul Steppe Fable-DNA palette (matches `beodeulLooks.json` `steppe` / `ground-dry`):
  - pv = 0 (zero off-palette pixels)
  - av = 0 (strictly binary alpha 0 | 255)
  - #000000 = 0px (pure black forbidden)
  - Face gates: dark_pct in [18%, 36%], adj_dl in [8.5, 19.0], wrap_dl <= 20.0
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
BIOME_DIR = ROOT / "tiledata" / "fable-dna-beodeul-steppe"
OUT_DIR = BIOME_DIR / "sheer"

# ---------------------------------------------------------------------------
# STRICT LOCKED BEODEUL STEPPE PALETTE (27 unique hex colors, #000000=0px)
# ---------------------------------------------------------------------------
PURPLE_INK = [
    "#130f1d",  # V0 deepest purple-ink karst void & undercut shadow (luma ~17.8)
    "#1e182c",  # V1 deep purple-ink fissure & overhang core shadow (luma ~28.1)
    "#2c243a",  # V2 cool violet-slate limestone crevice shadow (luma ~40.9)
    "#372e41",  # V3 warm twilight-slate limestone penumbra (luma ~50.9)
]
LIMESTONE = [
    "#433939",  # R0 dark undercut weathered taupe-limestone
    "#4f433e",  # R1 grounded dark pastoral limestone flank
    "#5c4e45",  # R2 calm weathered earth-limestone body
    "#6a5a4d",  # R3 mid warm umber-limestone cleavage plane
    "#796857",  # R4 upper rock bevel & crisp cleavage ridge
    "#8a7763",  # R5 lit warm limestone brow ledge
    "#9d8972",  # R6 restrained weathered crest highlight (zero pale glare)
]
STEPPE_GRASS = [
    "#4c5128",  # G0 deep shaded olive-moss turf underside
    "#6a6d36",  # G1 rich pastoral olive-clover shade
    "#898745",  # G2 warm golden-olive meadow grass body
    "#a49d52",  # G3 sunlit dry-meadow olive-gold turf
    "#bfa962",  # G4 warm hay-gold steppe grass crown
    "#d5c088",  # G5 bright sun-bleached dry hay & clover highlight
]
BROOK_WATER = [
    "#1d4c6b",  # W0 deep clear brook trough & wet stone edge
    "#2c7198",  # W1 rich highland sky-blue brook body
    "#4a9dc2",  # W2 crisp sunlit sky-blue cascade stream
    "#8ad0e8",  # W3 sparkling aerated sky-cyan brook ribbon
    "#daf6fc",  # W4 bright white-sky foam crest & splash spray
]
WEATHERED_OAK = [
    "#473322",  # T0 dark weathered oak grain & knotted rope shadow
    "#6b4d31",  # T1 shaded pastoral oak timber & braided hemp
    "#916b43",  # T2 mid warm weathered oak plank & rope body
    "#b68d5c",  # T3 sunlit honey-oak timber & hemp rope highlight
    "#d7b482",  # T4 bright sun-bleached oak nosing & rope crest
]

ALL_HEX = PURPLE_INK + LIMESTONE + STEPPE_GRASS + BROOK_WATER + WEATHERED_OAK
assert len(ALL_HEX) == 27 and len(set(ALL_HEX)) == 27, "Palette must have 27 unique colors"
assert "#000000" not in ALL_HEX, "Pure black #000000 forbidden"


def hx(c: str) -> tuple[int, int, int]:
    c = c.lstrip("#")
    return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16))


V_RGB = [hx(c) for c in PURPLE_INK]
R_RGB = [hx(c) for c in LIMESTONE]
G_RGB = [hx(c) for c in STEPPE_GRASS]
W_RGB = [hx(c) for c in BROOK_WATER]
T_RGB = [hx(c) for c in WEATHERED_OAK]
ROCK11_RGB = V_RGB + R_RGB  # 11-step dark-to-light honey-limestone rock ramp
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
# DIAGONAL-LAYERED PASTORAL HONEY-LIMESTONE BOULDER & KARST FISSURE MODEL
# ---------------------------------------------------------------------------
@dataclass
class LimestoneCrag:
    cx: float                  # center x in [0, 64)
    cy: float                  # center y
    rx: float                  # half-width (total width 2*rx ~ 18..34px)
    ry: float                  # half-height (total height 2*ry ~ 14..30px)
    z: float                   # protrusion depth / overhang priority
    tilt: float                # diagonal limestone bedding cant (-0.28..+0.28)
    arris_x: float             # vertical karst cleavage ridge offset (-0.26..+0.24)
    shelf_y: float             # stepped upper sunlit limestone terrace plane (-0.50..-0.28)
    tone_bias: float = 0.0     # warm honey brightness offset
    grass_ledge: float = 0.0   # >0 drapes dry golden-olive grass over upper limestone shelf
    karst_hollow: float = 0.0  # >0 carves a deep shaded karst pocket / vertical fissure cleft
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


def limestone_crag_field(
    x: float,
    y: float,
    crags: list[LimestoneCrag],
    seed: int,
    period_x: int = 64,
    periodic: bool = True,
) -> tuple[int, float, float, float, int, float, float]:
    """Evaluate diagonal-layered Beodeul honey-limestone boulders & vertical karst fissures."""
    if periodic:
        d_seam = abs(wrap_dx(x, -0.5, period_x))
        var_mix = smoothstep(7.0, 15.0, float(d_seam))

        # Diagonal-sheared sedimentary warp (100% locked across d_seam <= 7.0 so a|b/b|c/c|a share exact edge geometry!)
        swx = (value_noise_periodic_x(x, y * 0.9, period_x, 9.6, 8.2, 7103) - 0.5) * 4.0 + (
            value_noise_periodic_x(x, y, period_x, 4.6, 3.8, 7121) - 0.5
        ) * 1.25
        swy = (value_noise_periodic_x(x + y * 0.25, y, period_x, 11.2, 7.0, 7129) - 0.5) * 3.1 + (
            value_noise_periodic_x(x, y, period_x, 5.0, 3.5, 7151) - 0.5
        ) * 1.05

        vwx = (value_noise_periodic_x(x, y * 0.9, period_x, 9.6, 8.2, seed + 19) - 0.5) * 4.2 + (
            value_noise_periodic_x(x, y, period_x, 4.6, 3.8, seed + 43) - 0.5
        ) * 1.30
        vwy = (value_noise_periodic_x(x + y * 0.25, y, period_x, 11.2, 7.0, seed + 31) - 0.5) * 3.2 + (
            value_noise_periodic_x(x, y, period_x, 5.0, 3.5, seed + 59) - 0.5
        ) * 1.05

        wx = (1.0 - var_mix) * swx + var_mix * vwx
        wy = (1.0 - var_mix) * swy + var_mix * vwy
    else:
        d_seam = 999.0
        var_mix = 1.0
        wx = (value_noise_2d(x, y * 0.9, 9.6, 8.2, seed + 19) - 0.5) * 4.0 + (
            value_noise_2d(x, y, 4.6, 3.8, seed + 43) - 0.5
        ) * 1.22
        wy = (value_noise_2d(x + y * 0.25, y, 11.2, 7.0, seed + 31) - 0.5) * 3.0 + (
            value_noise_2d(x, y, 5.0, 3.5, seed + 59) - 0.5
        ) * 1.00

    best_i = 0
    best_s = -1e9
    sec_s = -1e9
    sec_i = 0

    for i, b in enumerate(crags):
        dx = wrap_dx(x + wx, b.cx, period_x) if periodic else ((x + wx) - b.cx)
        dy = (y + wy) - b.cy

        # Diagonal-cant limestone slab: broad overhanging upper shelf, tapered karst base
        taper = 1.0 + max(-0.20, min(0.22, -dy / max(7.0, b.ry) * 0.14))
        tx = (dx + dy * b.tilt * 0.85) / taper
        ty = dy - dx * (b.tilt * 0.36)
        nx = tx / b.rx
        ny = ty / (b.ry * (0.89 if ty < 0 else 1.08))

        p_top = -ny * 1.09 + abs(nx - 0.04) * 0.18
        p_bot = ny * 1.04 + abs(nx + 0.04) * 0.25
        p_sides = abs(nx) * 0.98 + max(0.0, ny) * 0.15
        p_diag1 = abs(nx * 0.73 + ny * 0.74)
        p_diag2 = abs(nx * 0.68 - ny * 0.77)
        poly_d = max(p_top, p_bot, p_sides, p_diag1, p_diag2)
        l2_d = math.sqrt(nx * nx + ny * ny)
        dist = 0.76 * poly_d + 0.24 * l2_d

        score = (1.0 - dist) * 14.5 + b.z * 1.60
        if periodic and not b.seam_shared and d_seam < 14.0:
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

    # Painterly diagonal sedimentary sandstone/limestone brushwork (broad 4-8px strokes, zero 1px static!)
    if periodic:
        s_gr1 = value_noise_periodic_x(x + y * 0.28, y * 1.12, period_x, 4.8, 3.0, 7177)
        s_gr2 = value_noise_periodic_x(x - y * 0.22, y, period_x, 8.4, 4.4, 7193)
        s_pit = value_noise_periodic_x(x, y, period_x, 3.0, 2.4, 7211)

        v_gr1 = value_noise_periodic_x(x + y * 0.28, y * 1.12, period_x, 4.8, 3.0, seed + 107)
        v_gr2 = value_noise_periodic_x(x - y * 0.22, y, period_x, 8.4, 4.4, seed + 139)
        v_pit = value_noise_periodic_x(x, y, period_x, 3.0, 2.4, seed + 167)

        gr1 = (1.0 - var_mix) * s_gr1 + var_mix * v_gr1
        gr2 = (1.0 - var_mix) * s_gr2 + var_mix * v_gr2
        pit = (1.0 - var_mix) * s_pit + var_mix * v_pit
    else:
        gr1 = value_noise_2d(x + y * 0.28, y * 1.12, 4.8, 3.0, seed + 107)
        gr2 = value_noise_2d(x - y * 0.22, y, 8.4, 4.4, seed + 139)
        pit = value_noise_2d(x, y, 3.0, 2.4, seed + 167)

    grain = (gr1 - 0.5) * 1.10 + (gr2 - 0.5) * 0.84
    micro = (pit - 0.5) * 0.50
    return best_i, best_s, sec_s, margin, sec_i, grain, micro


def build_shared_seam_crags_96() -> list[LimestoneCrag]:
    """4 diagonal seam-straddling honey-limestone crags shared across face-96-a/b/c (locks x<14 & x>50!)."""
    return [
        LimestoneCrag(cx=0.5,  cy=16.5, rx=13.2, ry=9.4,  z=1.28, tilt=0.14,  arris_x=-0.12, shelf_y=-0.43, seam_shared=True),
        LimestoneCrag(cx=62.5, cy=38.0, rx=13.4, ry=11.4, z=1.40, tilt=-0.16, arris_x=-0.15, shelf_y=-0.45, grass_ledge=0.45, seam_shared=True),
        LimestoneCrag(cx=1.2,  cy=59.5, rx=13.2, ry=11.0, z=1.30, tilt=0.14,  arris_x=-0.11, shelf_y=-0.43, seam_shared=True),
        LimestoneCrag(cx=62.8, cy=82.0, rx=13.2, ry=15.0, z=1.18, tilt=-0.13, arris_x=-0.14, shelf_y=-0.44, seam_shared=True),
    ]


def build_crags_96_a() -> list[LimestoneCrag]:
    """face-96-a: Interior crags strictly in 18 <= cx <= 46 so left/right edges lock 100% with b & c."""
    return build_shared_seam_crags_96() + [
        LimestoneCrag(cx=27.5, cy=18.0, rx=16.8, ry=9.8,  z=1.40, tilt=0.23,  arris_x=-0.16, shelf_y=-0.45, tone_bias=0.20),
        LimestoneCrag(cx=45.5, cy=19.5, rx=10.2, ry=8.8,  z=1.08, tilt=-0.20, arris_x=-0.08, shelf_y=-0.39, karst_hollow=0.30),
        LimestoneCrag(cx=19.0, cy=37.0, rx=11.4, ry=10.6, z=0.98, tilt=0.22,  arris_x=-0.08, shelf_y=-0.38, karst_hollow=0.54),
        LimestoneCrag(cx=40.5, cy=42.5, rx=14.8, ry=16.2, z=1.56, tilt=0.21,  arris_x=-0.16, shelf_y=-0.47, tone_bias=0.22, grass_ledge=0.65),
        LimestoneCrag(cx=24.5, cy=60.0, rx=15.4, ry=10.8, z=1.44, tilt=-0.19, arris_x=-0.15, shelf_y=-0.45, tone_bias=0.16, grass_ledge=0.50),
        LimestoneCrag(cx=45.5, cy=64.5, rx=10.6, ry=9.6,  z=1.12, tilt=0.20,  arris_x=-0.10, shelf_y=-0.40, karst_hollow=0.32),
        LimestoneCrag(cx=20.0, cy=82.0, rx=12.4, ry=14.6, z=1.20, tilt=0.16,  arris_x=-0.12, shelf_y=-0.44),
        LimestoneCrag(cx=41.5, cy=81.5, rx=14.4, ry=15.2, z=1.32, tilt=-0.18, arris_x=-0.15, shelf_y=-0.45),
    ]


def build_crags_96_b() -> list[LimestoneCrag]:
    """face-96-b: Interior crags strictly in 18 <= cx <= 46 (staggered top heights for lobe-96 too!)."""
    return build_shared_seam_crags_96() + [
        LimestoneCrag(cx=22.0, cy=22.5, rx=14.6, ry=13.4, z=1.52, tilt=-0.22, arris_x=-0.15, shelf_y=-0.47, tone_bias=0.22),
        LimestoneCrag(cx=44.5, cy=15.5, rx=13.0, ry=9.2,  z=1.14, tilt=0.20,  arris_x=-0.11, shelf_y=-0.41, karst_hollow=0.24),
        LimestoneCrag(cx=42.5, cy=39.0, rx=14.8, ry=12.0, z=1.48, tilt=-0.24, arris_x=-0.16, shelf_y=-0.45, tone_bias=0.18, grass_ledge=0.60),
        LimestoneCrag(cx=19.0, cy=46.5, rx=11.2, ry=10.4, z=1.00, tilt=0.23,  arris_x=-0.08, shelf_y=-0.38, karst_hollow=0.56),
        LimestoneCrag(cx=33.0, cy=63.0, rx=16.8, ry=10.8, z=1.46, tilt=-0.18, arris_x=-0.16, shelf_y=-0.46, tone_bias=0.16, grass_ledge=0.45),
        LimestoneCrag(cx=24.5, cy=82.0, rx=14.4, ry=14.4, z=1.24, tilt=0.18,  arris_x=-0.14, shelf_y=-0.44),
        LimestoneCrag(cx=45.0, cy=81.0, rx=11.4, ry=15.0, z=1.12, tilt=-0.18, arris_x=-0.10, shelf_y=-0.42),
    ]


def build_crags_96_c() -> list[LimestoneCrag]:
    """face-96-c: Interior crags strictly in 18 <= cx <= 46."""
    return build_shared_seam_crags_96() + [
        LimestoneCrag(cx=19.0, cy=15.0, rx=10.8, ry=8.8,  z=1.08, tilt=0.21,  arris_x=-0.11, shelf_y=-0.40, karst_hollow=0.28),
        LimestoneCrag(cx=40.0, cy=22.5, rx=15.8, ry=12.8, z=1.54, tilt=0.22,  arris_x=-0.16, shelf_y=-0.47, tone_bias=0.24),
        LimestoneCrag(cx=22.5, cy=40.0, rx=14.8, ry=13.2, z=1.48, tilt=0.20,  arris_x=-0.15, shelf_y=-0.45, tone_bias=0.18, grass_ledge=0.60),
        LimestoneCrag(cx=45.5, cy=46.0, rx=11.2, ry=10.8, z=0.96, tilt=-0.24, arris_x=-0.08, shelf_y=-0.38, karst_hollow=0.56),
        LimestoneCrag(cx=38.0, cy=63.5, rx=15.6, ry=10.8, z=1.42, tilt=0.19,  arris_x=-0.16, shelf_y=-0.45, tone_bias=0.14),
        LimestoneCrag(cx=18.5, cy=65.5, rx=10.8, ry=10.8, z=1.18, tilt=-0.20, arris_x=-0.12, shelf_y=-0.42, grass_ledge=0.50),
        LimestoneCrag(cx=21.0, cy=82.0, rx=13.0, ry=14.2, z=1.22, tilt=-0.16, arris_x=-0.14, shelf_y=-0.44),
        LimestoneCrag(cx=43.5, cy=81.5, rx=13.0, ry=14.8, z=1.28, tilt=0.17,  arris_x=-0.15, shelf_y=-0.45),
    ]


def build_shared_seam_crags_48() -> list[LimestoneCrag]:
    """2 shared seam-straddling crags for face-48-a & face-48-b (locks x<14 and x>50 identically!)."""
    return [
        LimestoneCrag(cx=0.6,  cy=17.5, rx=13.2, ry=9.4,  z=1.30, tilt=0.14,  arris_x=-0.11, shelf_y=-0.42, seam_shared=True),
        LimestoneCrag(cx=62.6, cy=36.0, rx=13.4, ry=12.4, z=1.22, tilt=-0.14, arris_x=-0.13, shelf_y=-0.43, seam_shared=True),
    ]


def build_crags_48_a() -> list[LimestoneCrag]:
    """face-48-a: Shared edge crags + broad west-central honey-limestone shelf (interior 18 <= cx <= 46)."""
    return build_shared_seam_crags_48() + [
        LimestoneCrag(cx=24.0, cy=18.5, rx=15.0, ry=9.8,  z=1.46, tilt=0.22,  arris_x=-0.15, shelf_y=-0.45, tone_bias=0.20),
        LimestoneCrag(cx=44.5, cy=17.5, rx=10.8, ry=8.8,  z=1.10, tilt=-0.20, arris_x=-0.10, shelf_y=-0.40, karst_hollow=0.34),
        LimestoneCrag(cx=21.5, cy=36.0, rx=12.4, ry=12.4, z=1.24, tilt=-0.18, arris_x=-0.12, shelf_y=-0.43),
        LimestoneCrag(cx=41.5, cy=35.0, rx=13.8, ry=13.0, z=1.38, tilt=0.20,  arris_x=-0.15, shelf_y=-0.45, tone_bias=0.12, grass_ledge=0.50),
    ]


def build_crags_48_b() -> list[LimestoneCrag]:
    """face-48-b: Identical shared edge crags + distinct east-central monolith & west hollow (interior 18 <= cx <= 46)."""
    return build_shared_seam_crags_48() + [
        LimestoneCrag(cx=19.5, cy=17.0, rx=11.0, ry=9.0,  z=1.10, tilt=-0.21, arris_x=-0.10, shelf_y=-0.40, karst_hollow=0.40),
        LimestoneCrag(cx=39.5, cy=19.0, rx=15.4, ry=10.0, z=1.48, tilt=0.21,  arris_x=-0.16, shelf_y=-0.46, tone_bias=0.22),
        LimestoneCrag(cx=28.5, cy=35.5, rx=14.8, ry=12.8, z=1.40, tilt=-0.18, arris_x=-0.15, shelf_y=-0.45, tone_bias=0.14, grass_ledge=0.48),
        LimestoneCrag(cx=45.5, cy=36.5, rx=10.6, ry=12.0, z=1.14, tilt=0.18,  arris_x=-0.10, shelf_y=-0.41),
    ]


def build_crags_lobe_62() -> list[LimestoneCrag]:
    """Staggered asymmetric 62px honey-limestone crag layout for lobe.png (staggered top cy prevents any rim ring!)."""
    return [
        LimestoneCrag(cx=3.0,  cy=13.0, rx=12.4, ry=9.0,  z=1.24, tilt=0.18,  arris_x=-0.12, shelf_y=-0.43),
        LimestoneCrag(cx=24.5, cy=20.5, rx=15.8, ry=11.0, z=1.46, tilt=0.21,  arris_x=-0.15, shelf_y=-0.45, tone_bias=0.18),
        LimestoneCrag(cx=48.5, cy=14.5, rx=13.4, ry=9.4,  z=1.16, tilt=-0.19, arris_x=-0.11, shelf_y=-0.41, karst_hollow=0.26),
        LimestoneCrag(cx=13.5, cy=34.5, rx=13.4, ry=11.4, z=1.32, tilt=-0.18, arris_x=-0.12, shelf_y=-0.43, grass_ledge=0.45),
        LimestoneCrag(cx=39.5, cy=37.0, rx=15.6, ry=12.0, z=1.50, tilt=0.20,  arris_x=-0.16, shelf_y=-0.46, tone_bias=0.16, grass_ledge=0.50),
        LimestoneCrag(cx=58.5, cy=35.0, rx=11.2, ry=10.8, z=1.14, tilt=-0.20, arris_x=-0.14, shelf_y=-0.41),
        LimestoneCrag(cx=19.5, cy=53.0, rx=15.0, ry=11.6, z=1.24, tilt=0.16,  arris_x=-0.13, shelf_y=-0.44),
        LimestoneCrag(cx=45.5, cy=53.5, rx=15.2, ry=11.8, z=1.28, tilt=-0.17, arris_x=-0.15, shelf_y=-0.44),
    ]


# ---------------------------------------------------------------------------
# PASTORAL GOLDEN-OLIVE DRY MEADOW GRASS & CLOVER OVERHANG LIP (y=0..6, shadow y=5..9)
# ---------------------------------------------------------------------------
# Seam clusters at (-10..13) and (54..77) are 100% identical across ALL variants A/B/C!
STEPPE_TURF_A = [
    (-10, 13, 6.1, 2, True),  # wide shared seam-spanning clover cushion (locks x=0..11 & 55..63!)
    (11, 25, 5.2, 0, False),  # sunlit dry hay-gold meadow lip
    (22, 37, 6.5, 2, True),   # plump overhanging clover & meadow grass clump
    (34, 48, 5.3, 0, False),  # sweeping warm golden-olive steppe turf
    (45, 57, 6.0, 1, True),   # drooping east meadow grass cluster
    (54, 77, 6.1, 2, True),   # seam partner
]

STEPPE_TURF_B = [
    (-10, 13, 6.1, 2, True),  # identical seam!
    (11, 24, 6.3, 1, True),   # lush overhanging west-center clover clump
    (21, 38, 5.1, 0, False),  # broad sun-bleached hay-gold meadow brow
    (35, 50, 6.3, 2, True),   # plump central-right olive-clover overhang
    (47, 57, 5.3, 0, False),  # tucked dry meadow grass shelf
    (54, 77, 6.1, 2, True),   # identical seam!
]

STEPPE_TURF_C = [
    (-10, 13, 6.1, 2, True),  # identical seam!
    (11, 26, 5.4, 0, False),  # wide sunlit golden-hay terrace edge
    (23, 40, 6.6, 2, True),   # bold central drooping steppe clover cushion
    (37, 50, 5.1, 0, False),  # tucked dry grass notch
    (47, 57, 5.9, 1, True),   # overhanging east olive-grass lobe
    (54, 77, 6.1, 2, True),   # identical seam!
]


def eval_steppe_grass_lip(
    x: int, variant: int, seed: int, max_lip: float = 6.5
) -> tuple[int, float, int, bool]:
    """Evaluate golden-olive dry meadow grass & clover overhang lip depth (y=0..6)."""
    clusters = (
        STEPPE_TURF_A if variant == 0
        else (STEPPE_TURF_B if variant == 1 else STEPPE_TURF_C)
    )
    xm = x % 64
    xf = _periodic_seam_x(xm, 64)
    best_d = -1e9
    best_u = 0.5
    best_idx = 0
    best_clover = False

    for idx, (x0, x1, depth, prio, clover_rich) in enumerate(clusters):
        d_scaled = min(max_lip, depth)
        for xt in (xf, xf + 64.0, xf - 64.0):
            if x0 <= xt <= x1:
                u = (xt - x0) / max(1.0, float(x1 - x0))
                main_arch = math.sin(math.pi * max(0.0, min(1.0, u ** 0.88))) ** 0.68
                tuft_wave = 0.22 * math.sin(3.0 * math.pi * u) * math.sin(math.pi * u)
                d = 3.9 + (d_scaled - 3.9) * max(0.0, main_arch + tuft_wave) + prio * 0.08
                if d > best_d:
                    best_d = d
                    best_u = u
                    best_idx = idx
                    best_clover = clover_rich

    d_seam = min(xm, 64 - 1 - xm)
    j_seed = 7307 if d_seam < 13 else seed
    # Pair (63, 0) into the same 2px tuft cell so x=63|x=0 never steps abruptly!
    tuft_cell = ((xm + 1) // 2) % 32
    tuft_notch = (hash2(tuft_cell, best_idx % 4, j_seed) - 0.48) * (0.28 if d_seam <= 2 else 0.65)
    lip_y = int(round(max(4.0, min(max_lip, best_d + tuft_notch))))
    return lip_y, best_u, best_idx, best_clover


def paint_steppe_grass_lip(
    img: np.ndarray, variant: int, seed: int, max_lip: float = 6.5
) -> None:
    """Paint pastoral golden-olive dry meadow grass & clover overhang lip (y=0..6)
    with bold 2-3px deep purple-ink undercut shadow (y=5..9)."""
    H, W, _ = img.shape
    lips = [eval_steppe_grass_lip(x, variant=variant, seed=seed, max_lip=max_lip) for x in range(W)]

    for x in range(W):
        lip_y, u, c_idx, clover_rich = lips[x]
        lip_rt = lips[(x + 1) % W][0]
        idx_rt = lips[(x + 1) % W][2]
        idx_lt = lips[(x - 1) % W][2]

        d_seam = min(x, W - 1 - x)
        f_seed = 7411 if d_seam < 13 else (seed + 313)
        xf = _periodic_seam_x(x, W)
        sun_wave = value_noise_periodic_x(xf, 1.5, 64, 10.5, 4.0, f_seed)
        blade_tex = value_noise_periodic_x(xf, 3.5, 64, 3.8, 2.5, f_seed + 43)
        tuft_cell = ((x + 1) // 2) % 32

        for y in range(0, lip_y + 1):
            cl_n = hash2(tuft_cell, y, f_seed + 83)
            vy = y / max(1.0, float(lip_y))
            lit = (
                (1.0 - vy) * 0.62
                + (1.0 - max(0.0, u - 0.24)) * 0.34
                + (sun_wave - 0.5) * 0.30
                + (blade_tex - 0.5) * 0.32
                + (cl_n - 0.5) * 0.14
                + (0.06 if not clover_rich else -0.04)
            )
            at_cleft = (idx_rt != c_idx and u > 0.82 and y >= 2) or (idx_lt != c_idx and u < 0.08 and y >= 2)

            if y == lip_y:
                # Shaded olive-clover underside of overhanging steppe turf (#4c5128..#6a6d36)
                if u > 0.66 or lip_rt < lip_y or at_cleft:
                    col = G_RGB[0]
                elif lit > 0.46:
                    col = G_RGB[2] if cl_n > 0.58 else G_RGB[1]
                else:
                    col = G_RGB[1] if cl_n > 0.38 else G_RGB[0]
            elif y == lip_y - 1:
                if at_cleft or u > 0.80:
                    col = G_RGB[0]
                elif lit > 0.58 and u < 0.60:
                    col = G_RGB[3] if cl_n > 0.42 else G_RGB[2]
                elif lit > 0.38:
                    col = G_RGB[2] if cl_n > 0.35 else G_RGB[1]
                else:
                    col = G_RGB[1]
            elif y == 0:
                # Sun-warmed pastoral hay-gold & dry clover plateau rim (#a49d52..#d5c088)
                col = G_RGB[5] if lit > 0.78 else (G_RGB[4] if lit > 0.52 else G_RGB[3])
            elif y == 1:
                if lit > 0.74 and u < 0.62:
                    col = G_RGB[5]
                elif lit > 0.50:
                    col = G_RGB[4]
                else:
                    col = G_RGB[3]
            else:
                # Lush golden-olive meadow grass & clover cushion front (y = 2 .. lip_y-2)
                if at_cleft:
                    col = G_RGB[0] if y >= 4 else G_RGB[1]
                elif lit > 0.72 and y <= 2 and u < 0.55:
                    col = G_RGB[5] if not clover_rich else G_RGB[4]
                elif lit > 0.54:
                    col = G_RGB[4] if (blade_tex > 0.52 and y <= 3) else G_RGB[3]
                elif lit > 0.36:
                    col = G_RGB[2] if cl_n > 0.30 else G_RGB[1]
                else:
                    col = G_RGB[1]

            img[y, x] = col

        # Bold 2-3px deep purple-ink undercut shadow (y=5..9) directly under grass overhang!
        if lip_y + 1 < H:
            img[lip_y + 1, x] = V_RGB[0]  # #130f1d deepest purple-ink undercut
        if lip_y + 2 < H:
            img[lip_y + 2, x] = V_RGB[0] if (u > 0.32 or lip_y >= 6) else V_RGB[1]
        if lip_y + 3 < H:
            img[lip_y + 3, x] = V_RGB[1]


def paint_steppe_hay_tuft(
    img: np.ndarray, b_idx: np.ndarray, cx: int, target_y: int, width: int, seed: int
) -> None:
    """Paint a sun-warmed dry meadow grass & clover tuft rooted on a honey-limestone shelf."""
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
        cd = abs(u - 0.5) * 2.0
        ln = hash2(i, sy, seed)

        if i in (0, width - 1):
            top_h = 1
            droop = 1
        elif cd < 0.32:
            top_h = 3
            droop = 0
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
                col = G_RGB[5] if (u < 0.48 and top_h >= 2 and ln > 0.35) else (G_RGB[4] if u < 0.72 else G_RGB[3])
            elif dy == -top_h + 1 and top_h >= 2:
                col = G_RGB[4] if u < 0.46 else G_RGB[3]
            elif dy <= 0:
                col = G_RGB[2] if u < 0.56 else G_RGB[1]
            else:
                col = G_RGB[1] if u < 0.48 else G_RGB[0]
            img[py, px] = col

        sh_y = sy + 1 + droop
        if 12 <= sh_y < H - 8:
            img[sh_y, px] = V_RGB[0] if 0.20 <= u <= 0.80 else V_RGB[1]


# ---------------------------------------------------------------------------
# CORE BEODEUL HONEY-LIMESTONE & DEEP PURPLE-INK KARST SHADING ENGINE
# ---------------------------------------------------------------------------
def shade_steppe_limestone_pixel(
    x: int,
    y: int,
    W: int,
    H: int,
    crags: list[LimestoneCrag],
    b_idx: np.ndarray,
    b_margin: np.ndarray,
    b_grain: np.ndarray,
    b_micro: np.ndarray,
    foot_start: float,
    foot_span: float,
    seed: int,
    periodic: bool = True,
    global_bias: float = 0.0,
    overhang_y: float = 7.5,
) -> tuple[int, int, int]:
    """Compute locked Beodeul Steppe honey-limestone (V0..V3 + R0..R6) & shelf grass (G0..G4)."""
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

    xf = _periodic_seam_x(x, W) if periodic else float(x)
    dx = (wrap_dx(xf, b.cx, W) if periodic else (xf - b.cx)) / b.rx
    dy = (y - b.cy) / b.ry

    if periodic:
        d_seam = abs(wrap_dx(xf, -0.5, W))
        var_mix = smoothstep(7.0, 15.0, float(d_seam))
        toe_s = foot_start + 1.5 * math.sin(2.0 * math.pi * xf / W * 2.0 + 0.5)
        toe_v = foot_start - 0.3 + 1.8 * math.cos(2.0 * math.pi * xf / W * 3.0 + seed * 0.1)
        toe_y = (1.0 - var_mix) * toe_s + var_mix * toe_v
    else:
        toe_y = foot_start + 1.4 * math.sin(xf * 0.22 + seed * 0.1)
    base_depth = max(0.0, (y - toe_y) / max(1.0, foot_span))

    # 1. Crisp 1px rock cleavage joints (EasyRPG style, zero thick 4px cobble-mortar rings!)
    fissure_thresh = 1.48
    if dy > 0.20:
        fissure_thresh = 1.74
    elif dx > 0.22:
        fissure_thresh = 1.58

    if margin < fissure_thresh:
        if margin < 0.88:
            return V_RGB[0] if (margin < 0.48 and y < H - 2) else V_RGB[1]
        elif margin < 1.24:
            return V_RGB[1] if (dy > -0.25 or dx > -0.10 or base_depth > 0.10) else V_RGB[2]
        else:
            return V_RGB[2] if (dy > 0.02 or dx > 0.10 or base_depth > 0.08) else V_RGB[3]

    # 2. Crisp 1-2px overhang ledge shadow
    overhang_shadow = 0
    if bi_up1 != bi and crags[bi_up1].z >= b.z - 0.04:
        overhang_shadow = 2
    elif bi_up2 != bi and crags[bi_up2].z > b.z + 0.02:
        overhang_shadow = 1

    protruding_brow = (
        (bi_up1 != bi or bi_up2 != bi)
        and b.z > crags[bi_up2].z + 0.04
        and overhang_shadow == 0
    )

    if overhang_shadow == 2:
        return V_RGB[1] if (dx > -0.10 and y < H - 2) else V_RGB[2]
    if overhang_shadow == 1 and base_depth < 0.55:
        return V_RGB[2] if dx > 0.06 else V_RGB[3]

    # 3. Unified dark rock face (disabled floating mid-wall grass patches for calm EasyRPG cliff mass)
    if False and b.grass_ledge > 0.25 and base_depth < 0.10 and 15 <= y <= H - 14:
        turf_bias = -0.18 if (int(b.cx) % 2 == 0) else 0.20
        turf_span = max(0.0, 1.0 - ((dx - turf_bias) / 0.68) ** 2)
        turf_wave = math.sin(dx * 5.6 + b.cx * 0.50) * 0.09 + grain * 0.08
        turf_bot = b.shelf_y - 0.14 + 0.28 * b.grass_ledge * turf_span + turf_wave
        if turf_span > 0.16 and dy < turf_bot and margin > 1.38:
            g_lit = (turf_bot - dy) * 2.8 - max(0.0, dx - 0.06) * 1.40 + global_bias * 0.55 + grain * 0.40
            if dy > turf_bot - 0.08:
                return G_RGB[0] if dx > 0.06 else G_RGB[1]
            elif g_lit > 0.82:
                return G_RGB[5]
            elif g_lit > 0.52:
                return G_RGB[4]
            elif g_lit > 0.26:
                return G_RGB[3]
            else:
                return G_RGB[2]

    # 4. EasyRPG-inspired calm dark-mid limestone mass with staggered V-arch chevron rock brows
    arris_curve = b.arris_x + 0.13 * math.sin(dy * 2.3 + b.cx * 0.17) - dy * b.tilt * 0.44
    shelf_curve = b.shelf_y + 0.08 * math.cos(dx * 2.4 + b.cy * 0.15) + dx * (0.14 + b.tilt * 0.22)

    strata_phase = (y * 0.34) + dx * (1.15 + b.tilt * 1.45) + b.cx * 0.21
    strata_band = (
        math.sin(strata_phase) * 0.62
        + math.sin(strata_phase * 1.95 + dx * 0.75) * 0.26
    )

    # Overhang penumbra beneath top grass lip: prevents any continuous concentric bright shelf ring!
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
        arch_delta = -1.42
    elif local_y < 2.40 and y > overhang_y + 2.0:
        arch_delta = 1.18 - max(0.0, rib_s) * 0.38
    else:
        arch_delta = (0.35 - (local_y / 7.5) * 0.88) - rib_s * 0.34

    if rib_s < -0.68 and local_y >= 1.8:
        arch_delta -= 1.44

    if dx < arris_curve:
        front_shade = 2.06 - max(0.0, dy - shelf_curve) * 0.78 - (arris_curve - dx) * 0.12 + strata_band * 0.22 + arch_delta
    else:
        flank_t = (dx - arris_curve) / max(0.35, 1.0 - arris_curve)
        front_shade = 1.70 - flank_t * 0.92 - max(0.0, dy) * 0.82 + strata_band * 0.18 + arch_delta * 0.92

    if dy < shelf_curve:
        shelf_t = (shelf_curve - dy) / max(0.20, abs(shelf_curve + 0.95))
        shelf_shade = 4.35 + shelf_t * 1.15 - max(0.0, dx - 0.18) * 0.95 + strata_band * 0.14
        shade = front_shade * lip_pen + shelf_shade * (1.0 - lip_pen)
    else:
        shade = front_shade

    if lip_pen > 0.0:
        boulder_pen_var = 0.42 + 0.20 * (((bi * 37 + 1) % 3) * 0.5)
        shade -= lip_pen * boulder_pen_var

    if b.karst_hollow > 0.1:
        hol_d = math.sqrt((dx * 1.10) ** 2 + ((dy - 0.03) * 1.28) ** 2)
        if hol_d < 0.74:
            shade -= b.karst_hollow * (1.0 - hol_d / 0.74) * 0.22

    if abs(dx - arris_curve) < 0.11 and shelf_curve <= dy < 0.44 and base_depth < 0.16 and lip_pen < 0.45:
        shade += 0.80

    shade += b.tone_bias * 0.05 + global_bias + grain * 0.74 + micro * 0.32

    if protruding_brow and dy < -0.24 and lip_pen < 0.25:
        shade = max(shade, 4.75 + global_bias + grain * 0.48 + micro * 0.20)
    if bi_lt1 != bi and margin < 1.9 and dx < -0.05 and base_depth < 0.22 and lip_pen < 0.48:
        shade += 0.84
    if (bi_dn1 != bi or bi_dn2 != bi) and dy > 0.28:
        shade = min(shade, 0.20 + global_bias * 0.30 + grain * 0.22)
    if bi_rt1 != bi and margin < 1.9 and dx > 0.16:
        shade = min(shade, 0.24 + global_bias * 0.30 + grain * 0.22)

    # Grounded steppe terrace foot: smooth R0 -> V3 -> V2 transition on boulder bellies (NO pitch-black V0 foot bar!)
    if base_depth > 0.0:
        t_foot = min(1.0, base_depth)
        foot_floor = 0.28 + 0.28 * max(0.0, 1.0 - t_foot * 1.15)
        shade = max(foot_floor if y >= H - 2 else 0.10, shade * (1.0 - t_foot * 0.72) - t_foot * 1.65)

    if shade < -0.55:
        return V_RGB[0]
    elif shade < 0.22:
        return V_RGB[1]
    elif shade < 0.58:
        return V_RGB[2]
    elif shade < 0.92:
        return V_RGB[3]
    else:
        ri = int(round(max(0.0, min(6.0, shade - 0.85))))
        return R_RGB[ri]


def render_face_panel(
    W: int,
    H: int,
    crags: list[LimestoneCrag],
    tuft_specs: list[tuple[int, int, int]],
    variant: int,
    seed: int,
) -> np.ndarray:
    """Render an opaque 64x96 or 64x48 horizontally seamless Beodeul Steppe limestone face panel."""
    rgba = np.zeros((H, W, 4), dtype=np.uint8)
    rgb = np.zeros((H, W, 3), dtype=np.uint8)

    b_idx = np.zeros((H, W), dtype=np.int32)
    b_margin = np.zeros((H, W), dtype=np.float32)
    b_grain = np.zeros((H, W), dtype=np.float32)
    b_micro = np.zeros((H, W), dtype=np.float32)

    for y in range(H):
        for x in range(W):
            xf = _periodic_seam_x(x, W)
            bi, _, _, margin, _, gr, mc = limestone_crag_field(
                xf, y, crags, seed, period_x=W, periodic=True
            )
            b_idx[y, x] = bi
            b_margin[y, x] = margin
            b_grain[y, x] = gr
            b_micro[y, x] = mc

    foot_start = 86.5 if H == 96 else 39.0
    foot_span = 10.5 if H == 96 else 10.0

    for y in range(H):
        for x in range(W):
            rgb[y, x] = shade_steppe_limestone_pixel(
                x, y, W, H, crags, b_idx, b_margin, b_grain, b_micro,
                foot_start=foot_start, foot_span=foot_span, seed=seed, periodic=True,
                overhang_y=7.5,
            )

    paint_steppe_grass_lip(rgb, variant=variant, seed=seed, max_lip=6.5 if H == 96 else 6.1)

    for idx, (tx, ty, tw) in enumerate(tuft_specs):
        paint_steppe_hay_tuft(rgb, b_idx, tx, ty, tw, seed + idx * 61)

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
      - Exact silhouette alpha mask & transparent top cap (`arr[0:3,:,3] == 0`) so `sheerPaint.ts`
        `hasTransparentCap()` & `lobeEdge()` work seamlessly.
      - Full unclipped `rock_span` rows in every column (`e96[col] + 95 < 128` everywhere, reaching y=123 at center!)
        and `0.0` brightness bias across `x=16..38` so `lobeAt` joins `face-48`/`face-96` invisibly!
    """
    W = 64
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    # Exact U-shaped steppe promontory arch silhouette (arr[0:3,:,3] == 0 strictly transparent; center rim_top=27 -> y1=123 on lobe-96!)
    rim_top: list[int] = []
    for x in range(W):
        nx = (x - 31.5) / 31.5
        arc = math.sqrt(max(0.0, 1.0 - nx * nx * 0.92))
        swell = math.sin(x * 0.34 + seed * 0.1) * 0.70
        ry = int(round(5.0 + 22.3 * arc + swell))
        rim_top.append(max(4, min(28, ry)))

    S = rock_span
    crags = build_crags_96_b() if S >= 90 else build_crags_lobe_62()

    b_idx = np.zeros((S, W), dtype=np.int32)
    b_margin = np.zeros((S, W), dtype=np.float32)
    b_grain = np.zeros((S, W), dtype=np.float32)
    b_micro = np.zeros((S, W), dtype=np.float32)

    for ry in range(S):
        for x in range(W):
            bi, _, _, margin, _, gr, mc = limestone_crag_field(
                x, ry, crags, seed, period_x=W, periodic=False
            )
            b_idx[ry, x] = bi
            b_margin[ry, x] = margin
            b_grain[ry, x] = gr
            b_micro[ry, x] = mc

    lips = [eval_steppe_grass_lip(x, variant=1, seed=seed, max_lip=6.0) for x in range(W)]

    for x in range(W):
        y0 = rim_top[x]
        nx = (x - 31.5) / 31.5
        y1 = min(H, y0 + rock_span)
        eff_span = y1 - y0
        if eff_span <= 8:
            continue

        turn_bias = _cylinder_turn_bias(x, W)
        raw_lip_y, u_lip, _, clover_rich = lips[x]
        lip_h = max(4, min(6, raw_lip_y - (1 if abs(nx) > 0.82 else 0)))

        for y in range(y0, y1):
            rel_y = min(S - 1, y - y0)
            from_bot = (y1 - 1) - y

            if rel_y < lip_h:
                cl = hash2(x // 2, rel_y, seed + 97)
                vy = rel_y / max(1.0, float(lip_h - 1))
                lit = (1.0 - vy) * 0.64 + (1.0 - max(0.0, u_lip - 0.25)) * 0.22 + turn_bias * 0.34 + (cl - 0.5) * 0.18
                if rel_y == lip_h - 1:
                    col = G_RGB[1] if (x < 30 and lit > 0.24) else G_RGB[0]
                elif rel_y == 0:
                    col = G_RGB[5] if (x < 18 and lit > 0.62) else (G_RGB[4] if x < 42 else G_RGB[3])
                elif rel_y == 1:
                    col = G_RGB[5] if (x < 16 and lit > 0.68 and not clover_rich) else (
                        G_RGB[4] if lit > 0.44 else (G_RGB[3] if x < 46 else G_RGB[2])
                    )
                else:
                    col = G_RGB[3] if (x < 28 and lit > 0.46) else (G_RGB[2] if lit > 0.24 else G_RGB[1])
            elif rel_y == lip_h:
                col = V_RGB[0]
            elif rel_y == lip_h + 1:
                col = V_RGB[0] if (x > 36 or lip_h >= 6) else V_RGB[1]
            elif rel_y == lip_h + 2 and (x > 34 or lip_h >= 5):
                col = V_RGB[1] if x > 42 else V_RGB[2]
            else:
                col = shade_steppe_limestone_pixel(
                    x, rel_y, W, S, crags, b_idx, b_margin, b_grain, b_micro,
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
# CORNER (64x96 RGBA) — 45° HONEY-LIMESTONE STEPPE BLUFF CORNER
# ---------------------------------------------------------------------------
def render_corner_piece(seed: int = 7509) -> np.ndarray:
    """Render corner.png (64x96 RGBA): 45° honey-limestone Beodeul steppe bluff corner.

    Preserves exact corner silhouette alpha mask while evaluating the exact same `face-96`
    limestone crag & grass-lip generator in rim-relative coordinates (zero fish-scales or top streak!).
    """
    W, H = 64, 96
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    S = 86
    crags = build_crags_96_c()

    b_idx = np.zeros((S, W), dtype=np.int32)
    b_margin = np.zeros((S, W), dtype=np.float32)
    b_grain = np.zeros((S, W), dtype=np.float32)
    b_micro = np.zeros((S, W), dtype=np.float32)

    for ry in range(S):
        for x in range(W):
            bi, _, _, margin, _, gr, mc = limestone_crag_field(
                x, ry, crags, seed, period_x=W, periodic=False
            )
            b_idx[ry, x] = bi
            b_margin[ry, x] = margin
            b_grain[ry, x] = gr
            b_micro[ry, x] = mc

    lips = [eval_steppe_grass_lip(x, variant=2, seed=seed, max_lip=6.0) for x in range(W)]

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
        raw_lip_y, u_lip, _, _ = lips[x]
        lip_h = max(4, min(6, raw_lip_y - (1 if dx_c > 22 else 0)))

        for y in range(y0, y1):
            rel_y = min(S - 1, y - y0)
            from_bot = (y1 - 1) - y
            if rel_y < lip_h:
                cl = hash2(x // 2, rel_y, seed + 43)
                vy = rel_y / max(1.0, float(lip_h - 1))
                lit = (1.0 - vy) * 0.64 + (1.0 - max(0.0, u_lip - 0.25)) * 0.20 + bias * 0.34 + (cl - 0.5) * 0.18
                if rel_y == lip_h - 1:
                    col = G_RGB[1] if x < 31 else G_RGB[0]
                elif rel_y == 0:
                    col = G_RGB[5] if x < 30 else (G_RGB[4] if x < 42 else G_RGB[3])
                elif rel_y <= 2:
                    col = (G_RGB[4] if lit > 0.46 else G_RGB[3]) if x < 33 else (G_RGB[2] if lit > 0.24 else G_RGB[1])
                else:
                    col = G_RGB[3] if (x < 28 and lit > 0.44) else (G_RGB[2] if x < 36 else G_RGB[1])
            elif rel_y == lip_h:
                col = V_RGB[0]
            elif rel_y == lip_h + 1:
                col = V_RGB[0] if x >= 33 else V_RGB[1]
            elif rel_y == lip_h + 2 and (x >= 31 or lip_h >= 6):
                col = V_RGB[1] if x >= 38 else V_RGB[2]
            else:
                col = shade_steppe_limestone_pixel(
                    x, rel_y, W, S, crags, b_idx, b_margin, b_grain, b_micro,
                    foot_start=max(float(lip_h + 6), float(eff_span - 10.5)),
                    foot_span=9.5,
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
    grass_index = {c: i for i, c in enumerate(G_RGB)}

    def shift_col(c: tuple[int, int, int], step: int) -> tuple[int, int, int]:
        if c in rock_index:
            return ROCK11_RGB[max(0, min(len(ROCK11_RGB) - 1, rock_index[c] + step))]
        if c in grass_index:
            g_step = 1 if step > 0 else (-1 if step < 0 else 0)
            return G_RGB[max(0, min(len(G_RGB) - 1, grass_index[c] + g_step))]
        return c

    for y in range(H):
        w_jut = 0 if (value_noise_2d(1.0, y, 5.0, 9.5, seed) >= 0.30) else 1
        e_jut = 0 if (value_noise_2d(29.0, y, 5.0, 9.5, seed + 37) >= 0.30) else 1

        # West sunlit honey-limestone flank (x = w_jut .. 15)
        for x in range(w_jut, 16):
            src_x = (x + 16) % 64
            base_c = tuple(int(v) for v in face_ref[y, src_x, :3])
            if x == w_jut:
                c = V_RGB[1] if y > 80 else (G_RGB[3] if y <= 5 else R_RGB[1])
            elif x == w_jut + 1 and 7 < y < 80:
                c = shift_col(base_c, +2)
            else:
                c = shift_col(base_c, +1)
            rgba[y, x, :3] = c
            rgba[y, x, 3] = 255

        # East shaded sandstone flank (x = 16 .. 31 - e_jut)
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
# RIM (48x16 RGBA) — 0..15 NORTH, 16..31 WEST, 32..47 EAST STEPPE GRASS RIM
# ---------------------------------------------------------------------------
def render_rim_piece(seed: int = 7719) -> np.ndarray:
    """Render rim.png (48x16 RGBA): 0..15 north, 16..31 west, 32..47 east golden-olive grass rim."""
    W, H = 48, 16
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    # 1) North golden-olive dry meadow grass & clover rim (x=0..15, y=0 outer cliff lip)
    for x in range(16):
        wave = value_noise_periodic_x(x, 1.0, 16, 4.5, 4.0, seed)
        reach = 5 + int(round(wave * 2.3))
        for y in range(reach):
            if y == 0:
                col = G_RGB[0] if wave < 0.36 else G_RGB[1]
            elif y == 1:
                col = G_RGB[4] if wave > 0.42 else G_RGB[3]
            elif y == 2:
                col = G_RGB[5] if (wave > 0.54 and (x % 5 in (1, 2, 3))) else G_RGB[4]
            elif y == 3:
                col = G_RGB[3] if wave > 0.38 else G_RGB[2]
            else:
                if (x % 4 == 0) and y == reach - 1 and wave < 0.42:
                    continue
                col = G_RGB[2] if y == 4 else G_RGB[3]
            rgba[y, x, :3] = col
            rgba[y, x, 3] = 255

    # 2) West sunlit hay-gold grass rim (x=16..31, dx=x-16=0 outer west edge)
    for y in range(16):
        wave = value_noise_periodic_x(y, 2.0, 16, 4.5, 4.0, seed + 29)
        reach = 5 + int(round(wave * 2.3))
        for dx in range(reach):
            x = 16 + dx
            if dx == 0:
                col = G_RGB[1]
            elif dx == 1:
                col = G_RGB[4]
            elif dx == 2:
                col = G_RGB[5] if wave > 0.46 else G_RGB[4]
            elif dx == 3:
                col = G_RGB[3]
            else:
                if (y % 4 == 0) and dx == reach - 1 and wave < 0.42:
                    continue
                col = G_RGB[3] if dx == 4 else G_RGB[2]
            rgba[y, x, :3] = col
            rgba[y, x, 3] = 255

    # 3) East shaded olive-clover rim (x=32..47, de=47-x=0 outer east edge)
    for y in range(16):
        wave = value_noise_periodic_x(y, 3.0, 16, 4.5, 4.0, seed + 61)
        reach = 5 + int(round(wave * 2.3))
        for de in range(reach):
            x = 47 - de
            if de == 0:
                col = V_RGB[2] if wave < 0.40 else G_RGB[0]
            elif de == 1:
                col = G_RGB[1] if wave > 0.42 else G_RGB[0]
            elif de == 2:
                col = G_RGB[2]
            elif de == 3:
                col = G_RGB[3] if wave > 0.50 else G_RGB[2]
            else:
                if (y % 4 == 0) and de == reach - 1 and wave < 0.42:
                    continue
                col = G_RGB[2]
            rgba[y, x, :3] = col
            rgba[y, x, 3] = 255

    return rgba


def _cleanup_binary_alpha(rgba: np.ndarray, y_start: int = 0) -> None:
    """Fill 1px pinholes and delete any isolated opaque pixel with <2 orthogonal opaque neighbors."""
    H, W, _ = rgba.shape
    # 1) Fill 1px transparent pinholes surrounded by >=3 orthogonal opaque neighbors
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
    # 2) Iteratively remove any opaque pixel with <2 orthogonal opaque neighbors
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
# DROP (64x48 RGBA) — ORGANIC UNDER-CLIFF BOULDERS IN y=0..31 (y=32..47 ALPHA=0!)
# ---------------------------------------------------------------------------
def render_drop_piece(seed: int = 7823) -> np.ndarray:
    """Render drop.png (64x48 RGBA) satisfying S1 & S2:
      - `y = 30..47` is 100% transparent (`alpha = 0`, zero `(63,29)` 1px spur, zero `sheerPaint.ts` `r >= 32` speckle!).
      - Strictly monotonic luma decay from `face-48` row 47 (`~38..41`) -> `drop` row 0 (`V2/V1`, luma `<= 32`) ->
        `V1` (`y=5..15`) -> `V0` (`y=16..28`), ZERO bright horizontal sandwich band!
      - Asymmetric unequal diagonal cracks (`x ~ 11.5, 35.5, 51.5`, widths `24, 16, 20` — NOT a 20px grid!)
        and asymmetric gently undulating bottom outline (`y_end` in `21..28`, shallow `22` at `x=0/63`).
    """
    W, H = 64, 48
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    # Smooth asymmetric periodic bottom outline: shallow 22 at x=0/63, unequal broad root swells (max 28), |dy/dx|<=1!
    knots = [
        (0.0, 22.0),
        (8.0, 21.0),
        (16.0, 24.5),
        (23.5, 28.2),
        (31.0, 24.0),
        (37.5, 21.0),
        (46.5, 26.8),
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
    # Lock exact periodic endpoint symmetry so x=63 and x=0 share identical shallow depth (zero seam spur!)
    max_ys[0] = 22
    max_ys[W - 1] = 22

    # Asymmetric unequal crack centers (spacings 24px, 16px, 24px — never 20/40/60, and far from x=0/63!)
    crack_specs = [
        (11.5, 0.16, 1.35),
        (35.5, -0.18, 1.45),
        (51.5, 0.14, 1.25),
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
            # Strictly monotonically decreasing function of y for every x (row-0 mean luma <= 32.0)!
            val = 0.44 + belly * 0.36 + grain_x - (y / 14.5) * 1.34 - crack_pen

            if dist_tip <= 2 or y >= 15:
                col = V_RGB[0]
            elif y == 0 and x == 22 and crack_pen == 0.0:
                col = V_RGB[3]  # 1px subtle top contact highlight (preserves 4-color dark ramp while row-0 luma <= 32!)
            elif val > 0.82 and y <= 3:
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
# STAIRS-1 (32x80 OPAQUE) & STAIRS-2 (32x160 OPAQUE) — PASTORAL LIMESTONE STEPS
# ---------------------------------------------------------------------------
def render_steppe_stairs(H: int, face_ref: np.ndarray, seed: int = 7919) -> np.ndarray:
    """Render stairs-1.png (32x80 opaque) or stairs-2.png (32x160 opaque).

    Clean pastoral Beodeul honey-limestone stairway:
      - Clean natural stone mid-landing on `stairs-2` (`y=75..84`) with ZERO framed plaque/gem/carving.
      - Clean sunlit bottom stone step (`y=H-5..H-2`) + crisp 1px dark contact shadow (`y=H-1`)
        with ZERO black trench at the foot!
    """
    W = 32
    rgba = np.zeros((H, W, 4), dtype=np.uint8)
    rgb = np.zeros((H, W, 3), dtype=np.uint8)

    # 1. Outer steppe limestone cliff shoulders from upper/mid sunlit face_ref (avoiding dark cliff foot!)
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

    # 2. Dry-laid honey-limestone coping walls (x=5..7, x=24..26) — clean stone all the way to y=H-2!
    for y in range(5, H):
        if y == H - 1:
            for bx in (4, 5, 6, 7, 24, 25, 26, 27):
                rgb[y, bx] = V_RGB[1]
            continue

        blk_mod = (y - 5) % 14
        jut_l = 1 if (16 <= (y % 44) <= 26 and y < H - 6) else 0
        jut_r = 1 if (28 <= (y % 44) <= 38 and y < H - 6) else 0
        rgb[y, 4 + jut_l] = V_RGB[1]
        rgb[y, 27 - jut_r] = V_RGB[1]

        grass_l = (2 <= (y % 24) <= 5) and y < H - 12
        grass_r = (14 <= (y % 24) <= 17) and y < H - 12

        for bx in (5, 6, 7):
            if bx <= 4 + jut_l:
                continue
            if grass_l and bx in (5, 6):
                gy = (y % 24) - 2
                col = G_RGB[5] if (gy == 0 and bx == 5) else (G_RGB[4] if gy <= 1 else G_RGB[2])
            elif blk_mod == 0:
                col = R_RGB[1] if bx == 6 else V_RGB[2]
            elif blk_mod in (1, 2):
                col = R_RGB[6] if (blk_mod == 1 and bx in (5, 6)) else R_RGB[5]
            else:
                col = R_RGB[5] if bx == 5 else (R_RGB[3] if bx == 6 else R_RGB[1])
            rgb[y, bx] = col

        for bx in (24, 25, 26):
            if bx >= 27 - jut_r:
                continue
            if grass_r and bx in (25, 26):
                gy = (y % 24) - 14
                col = G_RGB[4] if (gy == 0 and bx == 25) else (G_RGB[3] if gy <= 1 else G_RGB[1])
            elif blk_mod == 0:
                col = R_RGB[0] if bx == 24 else V_RGB[2]
            elif blk_mod in (1, 2):
                col = R_RGB[4] if (blk_mod == 1 and bx == 24) else R_RGB[2]
            else:
                col = R_RGB[3] if bx == 24 else (R_RGB[2] if bx == 25 else R_RGB[1])
            rgb[y, bx] = col

    # 3. Top steppe meadow threshold (y=0..9, x=5..26, ending with 1px nosing shadow at y=9)
    for y in range(0, 10):
        for x in range(5, 27):
            if x in (5, 26) and y <= 3:
                rgb[y, x] = G_RGB[4] if y <= 1 else G_RGB[2]
                continue
            if x in (6, 7, 24, 25):
                if y == 0:
                    rgb[y, x] = G_RGB[4] if x in (6, 24) else G_RGB[3]
                elif y == 1:
                    rgb[y, x] = R_RGB[6] if x in (6, 24) else R_RGB[5]
                elif y <= 4:
                    rgb[y, x] = R_RGB[5] if x in (6, 24) else R_RGB[3]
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
                    col = G_RGB[4] if y == 0 else G_RGB[3]
                else:
                    col = R_RGB[6] if (10 <= x <= 21 and gr > 0.38) else R_RGB[5]
            elif y <= 5:
                if x in (8, 23) and y == 2:
                    col = G_RGB[2]
                elif x == 16 and y in (3, 4, 5):
                    col = R_RGB[3]
                else:
                    col = R_RGB[5] if (y <= 3 and gr > 0.35) else R_RGB[4]
            elif y == 6:
                col = R_RGB[6] if 10 <= x <= 21 else R_RGB[5]
            elif y == 7:
                col = R_RGB[3] if 9 <= x <= 22 else R_RGB[2]
            elif y == 8:
                col = R_RGB[1] if 9 <= x <= 22 else R_RGB[0]
            else:
                col = V_RGB[1]
            rgb[y, x] = col

    # 4. Sun-warmed dressed honey-limestone steps (y=10..H-1, x=8..23, exact 5px per step!)
    #    - stairs-1 (H=80):  y=10..74 (13 steps) + y=75..78 sunlit bottom step + y=79 1px contact shadow
    #    - stairs-2 (H=160): y=10..74 (13 steps) + y=75..84 clean stone landing (2*5px) + y=85..154 (14 steps)
    #                        + y=155..158 sunlit bottom step + y=159 1px contact shadow
    step_h = 5
    for y in range(10, H):
        # Clean natural dressed honey-limestone mid-landing on stairs-2 (y = 75..84, two clean 5px stone slabs, ZERO plaque!)
        if H == 160 and 75 <= y <= 84:
            ly = y - 75
            for x in range(8, 24):
                dx_c = abs(x - 15.5)
                gr = hash2(x // 2, ly + 31, seed + 99)
                is_joint = (x == 17 and 1 <= ly <= 7)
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
                    if x in (8, 23):
                        col = R_RGB[2]
                    elif is_joint:
                        col = R_RGB[2]
                    else:
                        col = R_RGB[4] if (dx_c <= 5.5 and gr > 0.30) else R_RGB[3]
                elif ly == 7:
                    col = R_RGB[5] if 10 <= x <= 21 else R_RGB[4]
                elif ly == 8:
                    col = R_RGB[1] if 9 <= x <= 22 else R_RGB[0]
                else:
                    col = V_RGB[1]
                rgb[y, x] = col
            continue

        # Clean sunlit bottom stone step (y = H-5 .. H-2) + crisp 1px dark contact shadow (y = H-1)
        if y >= H - 5:
            by = y - (H - 5)  # 0..4
            for x in range(8, 24):
                dx_c = abs(x - 15.5)
                gr = hash2(x // 2, by + 71, seed + 131)
                if by == 0:
                    col = R_RGB[3] if x == 8 else (R_RGB[6] if dx_c <= 5.6 else R_RGB[5])
                elif by == 1:
                    col = R_RGB[2] if x == 8 else (R_RGB[5] if (dx_c <= 5.6 and gr > 0.34) else R_RGB[4])
                elif by == 2:
                    col = R_RGB[2] if x in (8, 23) else (R_RGB[4] if (dx_c <= 5.0 and gr > 0.38) else R_RGB[3])
                elif by == 3:
                    col = R_RGB[1] if 9 <= x <= 22 else R_RGB[0]
                else:
                    col = V_RGB[1]  # crisp 1px dark ground contact shadow
                rgb[y, x] = col
            continue

        adj_y = (y - 10) if (H < 160 or y < 75) else (y - 85)
        step_idx = adj_y // step_h
        ry = adj_y % step_h

        for x in range(8, 24):
            dx_c = abs(x - 15.5)
            gr = hash2(x // 2, step_idx * 7 + ry, seed + 109)
            tuft_left = (x in (8, 9)) and (step_idx % 5 == 1) and (ry <= 1) and y < H - 15
            tuft_right = (x in (22, 23)) and (step_idx % 5 == 3) and (ry <= 1) and y < H - 15
            joint_x = 13 if (step_idx % 2 == 0) else 18

            if tuft_left:
                col = G_RGB[4] if ry == 0 else G_RGB[2]
            elif tuft_right:
                col = G_RGB[3] if ry == 0 else G_RGB[1]
            elif ry == 0:
                if x == 8:
                    col = R_RGB[3]
                elif x == joint_x and step_idx % 3 == 0:
                    col = R_RGB[3]
                elif dx_c <= 5.6:
                    col = R_RGB[6] if gr > 0.34 else R_RGB[5]
                else:
                    col = R_RGB[5] if gr > 0.44 else R_RGB[4]
            elif ry == 1:
                if x == 8:
                    col = R_RGB[2]
                elif x == joint_x and step_idx % 3 == 0:
                    col = R_RGB[2]
                elif dx_c <= 5.6:
                    col = R_RGB[5] if gr > 0.40 else R_RGB[4]
                else:
                    col = R_RGB[3]
            elif ry == 2:
                if x in (8, 23):
                    col = R_RGB[1]
                elif x == joint_x:
                    col = R_RGB[2]
                else:
                    col = R_RGB[4] if (dx_c <= 4.8 and gr > 0.45) else R_RGB[3]
            elif ry == 3:
                col = R_RGB[0] if x in (8, 23) else R_RGB[1]
            else:
                col = V_RGB[1] if (x <= 9 or x == 23 or gr < 0.48) else V_RGB[2]

            rgb[y, x] = col

    rgba[:, :, :3] = rgb
    rgba[:, :, 3] = 255
    return rgba


# ---------------------------------------------------------------------------
# FALLS (192x64 RGBA) — 4-FRAME ANIMATED CLEAR SKY-BLUE BROOK WATERFALL
# ---------------------------------------------------------------------------
def render_falls_piece(seed: int = 8013) -> np.ndarray:
    """Render falls.png (192x64 RGBA): 4 animated 48x64 frames of clear sky-blue steppe brook cascade.

    Contract:
      - x_local = 7..40: bright sky-foam brook crest y=0..15, seamless 32px cascade y=16..47
      - wide billowing sky-blue & white-foam splash pool y=48..63 across x_local = 1..46
        (overhanging the shaft by 6px on both left c=1..6 and right c=41..46!)
    """
    W, H = 192, 64
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    for frame in range(4):
        ox = frame * 48
        phase_y = frame * 8  # exact 8px shift per frame over 32px vertical repeat!

        for lx in range(48):
            x = ox + lx

            # 1) Clear sky-blue brook crest over limestone lip (y=0..15, x_local=7..40)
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
                        elif rip > 0.34 and s_col > 0.55:
                            col = W_RGB[4]
                        elif rip > 0.10 or s_col > 0.45:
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
                        elif (s_col > 0.55 and 8 <= y <= 13) or (9 <= y <= 11 and rip > 0.12):
                            col = W_RGB[4]
                        elif s_col > 0.36 or rip > -0.18:
                            col = W_RGB[3]
                        elif s_col > 0.22:
                            col = W_RGB[2]
                        else:
                            col = W_RGB[1]
                    rgba[y, x, :3] = col
                    rgba[y, x, 3] = 255

            # 2) Cascading clear sky-blue brook ribbons (y=16..47, x_local=7..40, seamless 32px loop!)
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

            # 3) Wide billowing plunge-pool splash foam across lx = 1..46 (full 6px left & right overhang!)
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
                    # Lateral overhang wings lx=1..6 and lx=41..46: plump rounded side-spray tapering outward
                    wing_d = (7 - lx) if lx < 7 else (lx - 40)  # 1..6
                    wt = (wing_d - 1.0) / 5.0  # 0.0 near shaft -> 1.0 at lx=1,46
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
# CAVE-UPPER (32x32 RGBA) & CAVE-LOWER (32x48 RGBA) — CRAGGY NATURAL KARST ARCH
# ---------------------------------------------------------------------------
def render_cave_pieces(seed: int = 8109) -> tuple[np.ndarray, np.ndarray]:
    """Render cave-upper.png (32x32 RGBA) & cave-lower.png (32x48 RGBA) satisfying S3:
      - NO bottom stone sill: dark cavern mouth (`V0/V1`) stays open all the way down to `y=47` of `cave-lower`!
      - NO dark outer 1-2px rectangle border on `x=0..1` or `x=30..31`: outer rock columns `x=0..7` & `x=24..31`
        use the exact same cliff limestone boulder tones (`R4/R3/R2/R1/V3`) as `face-48`/`face-96` and transparent
        `alpha=0` above the irregular rocky arch top (`y=0..14` of `cave-upper`), blending onto cliff faces with zero frame!
      - Asymmetric uneven craggy jambs (`x_left` in `8..12`, `x_right` in `20..24`, `2..4px` boulder bulges) +
        4 curved interior depth zones (`V3 -> V2 -> V1 -> V0`).
    """
    W, H_FULL = 32, 80
    full = np.zeros((H_FULL, W, 4), dtype=np.uint8)

    cave_crags = [
        LimestoneCrag(cx=9.0,  cy=10.5, rx=7.0, ry=6.0, z=1.42, tilt=0.18,  arris_x=-0.10, shelf_y=-0.42, tone_bias=0.14, grass_ledge=0.55),
        LimestoneCrag(cx=16.5, cy=9.0,  rx=6.8, ry=5.8, z=1.48, tilt=-0.12, arris_x=-0.14, shelf_y=-0.44, tone_bias=0.12),
        LimestoneCrag(cx=23.8, cy=11.0, rx=7.0, ry=6.2, z=1.28, tilt=-0.20, arris_x=-0.16, shelf_y=-0.40, tone_bias=-0.06, grass_ledge=0.45),
        # Left craggy jamb & outer cliff boulders (extend cleanly past x=0 with zero outer border!)
        LimestoneCrag(cx=4.5,  cy=23.0, rx=7.8, ry=7.5, z=1.46, tilt=0.20,  arris_x=0.04,  shelf_y=-0.44, tone_bias=0.12),
        LimestoneCrag(cx=2.5,  cy=35.5, rx=7.4, ry=7.8, z=1.32, tilt=-0.18, arris_x=-0.05, shelf_y=-0.42, tone_bias=0.04),
        LimestoneCrag(cx=5.5,  cy=48.5, rx=8.0, ry=8.4, z=1.50, tilt=0.20,  arris_x=0.06,  shelf_y=-0.45, tone_bias=0.10),
        LimestoneCrag(cx=2.8,  cy=61.5, rx=7.4, ry=7.8, z=1.30, tilt=-0.16, arris_x=-0.06, shelf_y=-0.42, tone_bias=0.02),
        LimestoneCrag(cx=4.5,  cy=73.5, rx=7.8, ry=7.2, z=1.38, tilt=0.16,  arris_x=0.02,  shelf_y=-0.42, tone_bias=0.04),
        # Right craggy jamb & outer cliff boulders (extend cleanly past x=31 with zero outer border!)
        LimestoneCrag(cx=27.2, cy=25.5, rx=7.8, ry=7.6, z=1.36, tilt=-0.20, arris_x=-0.16, shelf_y=-0.42, tone_bias=-0.04),
        LimestoneCrag(cx=29.2, cy=38.5, rx=7.4, ry=7.8, z=1.24, tilt=0.18,  arris_x=-0.18, shelf_y=-0.40, tone_bias=-0.08),
        LimestoneCrag(cx=26.2, cy=52.0, rx=8.0, ry=8.4, z=1.40, tilt=-0.18, arris_x=-0.14, shelf_y=-0.42, tone_bias=-0.02),
        LimestoneCrag(cx=29.0, cy=64.0, rx=7.4, ry=7.6, z=1.22, tilt=0.16,  arris_x=-0.18, shelf_y=-0.40, tone_bias=-0.08),
        LimestoneCrag(cx=27.4, cy=74.0, rx=7.6, ry=7.0, z=1.28, tilt=-0.16, arris_x=-0.15, shelf_y=-0.40, tone_bias=-0.06),
    ]

    b_idx = np.zeros((H_FULL, W), dtype=np.int32)
    b_margin = np.zeros((H_FULL, W), dtype=np.float32)
    b_grain = np.zeros((H_FULL, W), dtype=np.float32)
    b_micro = np.zeros((H_FULL, W), dtype=np.float32)
    for yf in range(H_FULL):
        for x in range(W):
            bi, _, _, margin, _, gr_b, mc_b = limestone_crag_field(
                x, yf, cave_crags, seed + 31, period_x=W, periodic=False
            )
            b_idx[yf, x] = bi
            b_margin[yf, x] = margin
            b_grain[yf, x] = gr_b
            b_micro[yf, x] = mc_b

    # Irregular rocky arch top silhouette (transparent above the rocky dome y=0..14; full 32px width for yf>=15!)
    arch_top: list[int] = []
    for x in range(W):
        nx = (x - 15.5) / 16.0
        jag = 1.1 * math.sin(x * 0.65 + 0.4) + 0.7 * math.cos(x * 1.15 + 1.2)
        top_y = int(round(2.5 + 12.2 * (nx * nx) + jag))
        arch_top.append(max(1, min(15, top_y)))

    for yf in range(H_FULL):
        # Asymmetric uneven craggy jambs: x_left varies across 8..12, x_right varies across 20..24 (2..4px boulder bulges!)
        bulge_l = (
            1.45 * math.sin(yf * 0.21 + 0.3)
            + 0.85 * math.cos(yf * 0.39 + 1.4)
            + (value_noise_2d(8.0, yf, 3.8, 4.6, seed + 53) - 0.5) * 1.4
        )
        bulge_r = (
            1.45 * math.sin(yf * 0.19 + 2.4)
            + 0.85 * math.cos(yf * 0.36 + 0.4)
            + (value_noise_2d(23.0, yf, 3.8, 4.6, seed + 89) - 0.5) * 1.4
        )
        x_left_wall = 9.7 + max(-2.0, min(2.2, bulge_l))    # undulates ~7.7 .. 11.9 (cols 8..12!)
        x_right_wall = 22.1 + max(-2.2, min(2.0, bulge_r))  # undulates ~19.9 .. 24.1 (cols 20..24!)

        for x in range(W):
            if yf < arch_top[x]:
                continue

            is_right = x >= 16
            gr = value_noise_2d(x, yf, 3.4, 2.8, seed + 19)

            # Irregular craggy arched cavern brow (stepped by keystone boulders)
            xc = (x - 15.8) / 7.8
            ceil_jag = (
                1.05 * math.sin(x * 0.62 + 0.7)
                + (value_noise_2d(x, 17.0, 3.0, 3.0, seed + 113) - 0.5) * 1.9
            )
            if abs(xc) < 1.18:
                y_ceil = 15.2 + 11.8 * (1.0 - math.sqrt(max(0.0, 1.0 - min(1.0, xc * xc)))) + ceil_jag * 0.75
            else:
                y_ceil = 29.5

            # Open dark cavern floor all the way down to yf = 79 (y = 47 of cave-lower — ZERO bottom stone sill!)
            in_opening = (
                (yf >= y_ceil)
                and (x >= x_left_wall)
                and (x <= x_right_wall)
            )

            if in_opening:
                # 4 curved organic cavern depth zones (V3 -> V2 -> V1 -> V0) staying dark & open right to yf=79!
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
                # Outer craggy boulders matching face-48/face-96 rock tones all the way to x=0 and x=31 (ZERO dark box border!)
                col = shade_steppe_limestone_pixel(
                    x, yf, W, H_FULL, cave_crags, b_idx, b_margin, b_grain, b_micro,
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
    """Render ladder.png (32x64 RGBA): weathered pastoral oak & braided hemp rope ladder.

    Zones (sheerPaint.ts contract):
      - y = 0..15:  Weathered oak stakes & braided hemp rope anchors on steppe rim (y=0..3 transparent)
      - y = 16..47: Exact 32px vertical repeat (oak/rope side rails x=8..10 & x=21..23, oak rungs every 8px)
      - y = 48..63: Bottom 16px resting cleanly at limestone cliff base
    """
    W, H = 32, 64
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    def put(x: int, y: int, c: tuple[int, int, int]) -> None:
        if 0 <= x < W and 0 <= y < H:
            rgba[y, x, :3] = c
            rgba[y, x, 3] = 255

    # 1. Top plateau weathered oak mooring stakes & knotted hemp rope loops (y = 4..15)
    for rx0 in (8, 21):
        put(rx0 + 1, 4, T_RGB[4])
        put(rx0 + 2, 4, T_RGB[3])
        for y in range(5, 10):
            put(rx0, y, T_RGB[4] if y <= 6 else T_RGB[3])
            put(rx0 + 1, y, T_RGB[3] if y <= 7 else T_RGB[2])
            put(rx0 + 2, y, T_RGB[1] if y <= 7 else T_RGB[0])
            put(rx0 + 3, y, V_RGB[1])
        for y in range(10, 16):
            tw = (y % 4 < 2)
            put(rx0 - 1, y, V_RGB[2])
            put(rx0, y, T_RGB[4] if tw else T_RGB[3])
            put(rx0 + 1, y, T_RGB[2] if tw else T_RGB[1])
            put(rx0 + 2, y, T_RGB[0])
            put(rx0 + 3, y, V_RGB[1])

    # Small golden-olive clover tuft beside left anchor peg
    for lx, ly, lc in ((6, 8, G_RGB[3]), (7, 7, G_RGB[4]), (7, 8, G_RGB[2]), (6, 9, G_RGB[1])):
        put(lx, ly, lc)

    # 2. Vertical weathered oak & braided rope side rails (y = 16..61, exact 32px periodic in y=16..47!)
    for y in range(16, 62):
        for rx0 in (8, 21):
            if y >= 60:
                put(rx0, y, T_RGB[1] if y == 60 else T_RGB[0])
                put(rx0 + 1, y, T_RGB[0] if y == 60 else V_RGB[1])
                if y == 60:
                    put(rx0 + 2, y, V_RGB[1])
                continue
            tw = (y - 16) % 4
            put(rx0 - 1, y, V_RGB[2] if y < 56 else V_RGB[1])
            put(rx0, y, T_RGB[4] if tw in (0, 1) else T_RGB[3])
            put(rx0 + 1, y, T_RGB[2] if tw in (0, 2) else T_RGB[1])
            put(rx0 + 2, y, T_RGB[0])
            put(rx0 + 3, y, V_RGB[1] if y < 54 else V_RGB[0])

    # 3. Rope-lashed weathered oak plank rungs every 8px (y = 18, 26, 34, 42, 50, 58)
    for ry0 in (18, 26, 34, 42, 50, 58):
        for x in range(7, 25):
            if x in (8, 9, 21, 22):
                put(x, ry0 - 1, T_RGB[3] if x in (8, 21) else T_RGB[2])
                put(x, ry0, T_RGB[2] if x in (8, 21) else T_RGB[1])
                put(x, ry0 + 1, T_RGB[0])
                put(x, ry0 + 2, V_RGB[1])
            elif x in (7, 24):
                put(x, ry0, T_RGB[3] if x == 7 else T_RGB[1])
                put(x, ry0 + 1, T_RGB[0])
                put(x, ry0 + 2, V_RGB[1])
            elif x in (10, 23):
                put(x, ry0, T_RGB[3] if x == 10 else T_RGB[1])
                put(x, ry0 + 1, T_RGB[0])
                put(x, ry0 + 2, V_RGB[1])
            else:
                put(x, ry0 - 1, V_RGB[2])
                put(x, ry0, T_RGB[4] if 12 <= x <= 19 else T_RGB[3])
                put(x, ry0 + 1, T_RGB[2] if 12 <= x <= 18 else T_RGB[1])
                put(x, ry0 + 2, V_RGB[1])

    return rgba


def render_vine_piece() -> np.ndarray:
    """Render vine.png (16x64 RGBA): pastoral woody steppe creeper & golden-olive clover vine.

    Zones (sheerPaint.ts contract):
      - y = 0..15:  Golden-olive clover & dry meadow vine crown rooted at rim
      - y = 16..47: Exact 32px vertical periodic woody oak stem + golden-olive leaf clusters
      - y = 48..63: Tapered trailing pastoral vine tendril tip
    """
    W, H = 16, 64
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    def put(x: int, y: int, c: tuple[int, int, int]) -> None:
        if 0 <= x < W and 0 <= y < H:
            rgba[y, x, :3] = c
            rgba[y, x, 3] = 255

    # 1. Golden-olive steppe clover root crown (y = 5..15)
    for y in range(5, 16):
        cx = 7 + int(round(math.sin((y - 16) * 2.0 * math.pi / 16.0) * 1.3))
        if y == 5:
            put(cx - 1, y, G_RGB[4])
            put(cx, y, G_RGB[5])
            put(cx + 1, y, G_RGB[3])
        elif y <= 9:
            put(cx - 2, y, G_RGB[3])
            put(cx - 1, y, G_RGB[4])
            put(cx, y, G_RGB[5] if y == 6 else G_RGB[3])
            put(cx + 1, y, G_RGB[2])
            put(cx + 2, y, G_RGB[1])
            put(cx + 3, y, V_RGB[1])
        else:
            put(cx - 1, y, V_RGB[2])
            put(cx, y, T_RGB[2] if y % 2 == 0 else G_RGB[2])
            put(cx + 1, y, T_RGB[1] if y % 2 == 0 else G_RGB[0])
            put(cx + 2, y, V_RGB[1])

    for dx, dy, c in (
        (-3, 10, G_RGB[4]), (-2, 10, G_RGB[3]), (-3, 11, G_RGB[2]), (-2, 11, G_RGB[1]),
        (2, 11, G_RGB[4]), (3, 11, G_RGB[3]), (3, 12, G_RGB[1]), (2, 12, G_RGB[0]),
    ):
        put(7 + dx, dy, c)

    # 2. Seamless 32px periodic woody steppe creeper (y = 16..47) + trailing tip (y = 48..62)
    for y in range(16, 63):
        phase = ((y - 16) % 32) * (2.0 * math.pi / 16.0)
        cx = 7 + int(round(math.sin(phase) * 1.4))

        if y >= 58:
            if y <= 60:
                put(cx, y, G_RGB[3] if y == 58 else G_RGB[2])
                put(cx + 1, y, G_RGB[0])
                put(cx + 2, y, V_RGB[1])
            else:
                put(cx, y, G_RGB[2] if y == 61 else G_RGB[1])
                put(cx + 1, y, V_RGB[1])
            continue

        tw = (y - 16) % 4
        put(cx - 1, y, V_RGB[2])
        if tw in (0, 1):
            put(cx, y, T_RGB[3] if tw == 0 else G_RGB[2])
            put(cx + 1, y, T_RGB[1] if tw == 0 else T_RGB[0])
        else:
            put(cx, y, G_RGB[3] if tw == 2 else T_RGB[2])
            put(cx + 1, y, G_RGB[1] if tw == 2 else G_RGB[0])
        put(cx + 2, y, V_RGB[1])

        py32 = (y - 16) % 32
        if py32 in (1, 9, 17, 25) and y < 55:
            side = -1 if (py32 in (1, 17)) else 1
            if side < 0:
                put(cx - 2, y - 1, G_RGB[5])
                put(cx - 3, y - 1, G_RGB[4])
                put(cx - 2, y, G_RGB[4])
                put(cx - 3, y, G_RGB[3])
                put(cx - 4, y, G_RGB[3])
                put(cx - 4, y + 1, G_RGB[2])
                put(cx - 3, y + 1, G_RGB[2])
                put(cx - 2, y + 1, G_RGB[1])
                put(cx - 4, y + 2, G_RGB[0])
                put(cx - 3, y + 2, V_RGB[1])
            else:
                put(cx + 2, y - 1, G_RGB[4])
                put(cx + 3, y - 1, G_RGB[3])
                put(cx + 2, y, G_RGB[3])
                put(cx + 3, y, G_RGB[2])
                put(cx + 4, y, G_RGB[2])
                put(cx + 2, y + 1, G_RGB[1])
                put(cx + 3, y + 1, G_RGB[1])
                put(cx + 4, y + 1, G_RGB[0])
                put(cx + 3, y + 2, G_RGB[0])
                put(cx + 4, y + 2, V_RGB[1])

        if py32 in (5, 13, 21, 29) and y < 56:
            side = 1 if (py32 in (5, 21)) else -1
            if side < 0:
                put(cx - 2, y, G_RGB[4])
                put(cx - 3, y + 1, G_RGB[2])
                put(cx - 2, y + 1, G_RGB[1])
                put(cx - 3, y + 2, V_RGB[1])
            else:
                put(cx + 2, y, G_RGB[3])
                put(cx + 3, y + 1, G_RGB[2])
                put(cx + 2, y + 1, G_RGB[0])
                put(cx + 3, y + 2, V_RGB[1])

    return rgba


def render_bridge_piece() -> np.ndarray:
    """Render bridge.png (80x48 RGBA): weathered pastoral oak-plank & braided rope suspension bridge.

    Exact sheerPaint.ts coordinates:
      - x = 0..31:  Left weathered oak anchor posts (x=6..11) + left approach span
      - x = 32..47: Center 16px horizontally repeating oak-plank & rope suspension span
      - x = 48..79: Right approach span + right weathered oak anchor posts (x=68..73)
      - y = 18..37: Walkable weathered oak plank deck (20px tall)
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
            return int(round(base_y - min(1.3, max(0.0, t)) * 3.1))
        elif x > 55:
            t = (x - 55) / 14.0
            return int(round(base_y - min(1.3, max(0.0, t)) * 3.1))
        else:
            return int(round(base_y + 0.45 * math.cos(2.0 * math.pi * (x - 32) / 16.0)))

    # 1. Back braided hemp rope handrail & vertical suspender ropes (every 8px -> mod 16 periodic!)
    for x in range(10, 70):
        ry = rope_catenary_y(x, 8.8)
        tw = (x % 4 < 2)
        put(x, ry - 1, T_RGB[4] if tw else T_RGB[3])
        put(x, ry, T_RGB[2] if tw else T_RGB[1])
        put(x, ry + 1, V_RGB[2])

        if 14 <= x <= 65 and (x % 8 == 3):
            for sy in range(ry + 1, 18):
                put(x, sy, T_RGB[3] if sy % 2 == 0 else T_RGB[2])
                put(x + 1, sy, V_RGB[2])

    # 2. Walkable weathered pastoral oak plank deck (y = 18..37, x = 8..71; 4 planks * 4px = 16px repeat!)
    for x in range(8, 72):
        on_plateau = (x < 13) or (x > 66)
        plank_idx = x // 4
        px_in_plank = x % 4

        # Longitudinal underside oak stringer rails visible through plank gaps
        for sy in (20, 21, 34, 35):
            put(x, sy, T_RGB[1] if sy in (20, 34) else T_RGB[0])

        if px_in_plank == 0 and not on_plateau:
            for y in range(18, 38):
                if y in (20, 21, 34, 35):
                    put(x, y, T_RGB[0] if y in (20, 34) else V_RGB[1])
                else:
                    put(x, y, V_RGB[1] if (22 <= y <= 33) else V_RGB[2])
            continue

        len_var = ((plank_idx % 4) * 3) % 2
        y0 = 18 + (0 if on_plateau else len_var)
        y1 = 37 - (0 if on_plateau else ((plank_idx + 1) % 2))

        for y in range(y0, y1 + 1):
            gr = hash2(plank_idx % 4, y // 3, 8311)
            is_footpath = (23 <= y <= 32)

            if y == y0:
                col = T_RGB[4] if px_in_plank == 1 else T_RGB[3]
            elif y == y1:
                col = T_RGB[0]
            elif y in (20, 34) and px_in_plank == 2:
                # Forged dark peg / rope lashing binding each oak plank to the stringer
                col = T_RGB[1]
            elif px_in_plank == 1:
                col = T_RGB[4] if (is_footpath or gr > 0.30) else T_RGB[3]
            elif px_in_plank == 2:
                if is_footpath:
                    col = T_RGB[4] if gr > 0.48 else T_RGB[3]
                else:
                    col = T_RGB[3] if gr > 0.42 else T_RGB[2]
            else:
                col = T_RGB[2] if (is_footpath and gr > 0.46) else T_RGB[1]

            put(x, y, col)

        # 2px underside oak plank thickness & purple-ink shadow
        if y1 + 1 < H:
            put(x, y1 + 1, T_RGB[0] if px_in_plank in (1, 2) else V_RGB[1])
        if y1 + 2 < H:
            put(x, y1 + 2, V_RGB[1])

    # 3. Foreground front braided hemp handrail rope & vertical lashings (y ~ 34..39)
    for x in range(10, 70):
        fy = rope_catenary_y(x, 35.6)
        tw = ((x + 1) % 4 < 2)
        put(x, fy, T_RGB[4] if tw else T_RGB[3])
        put(x, fy + 1, T_RGB[2])
        put(x, fy + 2, V_RGB[1])
        if 14 <= x <= 65 and (x % 8 == 7):
            put(x, fy - 1, T_RGB[3])
            put(x, fy + 3, V_RGB[1])

    # 4. Sturdy weathered oak mooring posts with coiled hemp rope & clover tufts at both rims!
    for px0 in (6, 68):
        for py0, py1 in ((3, 20), (26, 45)):
            for y in range(py0, py1 + 1):
                rel = y - py0
                for dx in range(6):
                    x = px0 + dx
                    if rel == 0 and dx in (0, 5):
                        continue
                    if rel == 0:
                        col = T_RGB[4] if dx <= 2 else T_RGB[3]
                    elif rel == 1:
                        col = T_RGB[4] if dx == 1 else (T_RGB[3] if dx == 2 else T_RGB[2])
                    elif rel in (4, 5, 6) and 1 <= dx <= 4:
                        # Tightly coiled hemp rope collar around oak post
                        col = T_RGB[4] if (rel == 4 and dx <= 2) else (T_RGB[2] if dx <= 3 else T_RGB[0])
                    elif y == py1:
                        col = V_RGB[1]
                    else:
                        if dx == 0:
                            col = V_RGB[2]
                        elif dx == 1:
                            col = T_RGB[4]
                        elif dx == 2:
                            col = T_RGB[3]
                        elif dx == 3:
                            col = T_RGB[2]
                        elif dx == 4:
                            col = T_RGB[0]
                        else:
                            col = V_RGB[1]
                    put(x, y, col)

        # Pastoral golden-olive clover tuft hugging the base of each front oak mooring post
        lx0 = px0 - 1 if px0 < 40 else px0 + 4
        for dx, dy, lc in (
            (0, 41, G_RGB[4]), (1, 41, G_RGB[3]), (0, 42, G_RGB[3]), (1, 42, G_RGB[2]), (2, 42, G_RGB[1]),
            (1, 43, G_RGB[1]), (2, 43, G_RGB[0]),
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
    """Build a crisp 2x pixel-art contact sheet showcasing seamless 256px Beodeul Steppe cliffs + all 19 pieces."""
    CW, CH = 980, 816
    sheet = Image.new("RGBA", (CW, CH), (22, 18, 30, 255))
    draw = ImageDraw.Draw(sheet)

    def paste_2x(arr: np.ndarray, x: int, y: int, label: str | None = None, checker: bool = True) -> None:
        h, w, _ = arr.shape
        w2, h2 = w * 2, h * 2
        if checker:
            chk = np.zeros((h2, w2, 4), dtype=np.uint8)
            yy, xx = np.indices((h2, w2))
            c_mask = ((xx // 8) + (yy // 8)) % 2 == 0
            chk[c_mask] = (44, 38, 56, 255)
            chk[~c_mask] = (31, 26, 42, 255)
            bg = Image.fromarray(chk, "RGBA")
            sheet.paste(bg, (x, y))
        im2 = Image.fromarray(arr, "RGBA").resize((w2, h2), Image.Resampling.NEAREST)
        sheet.paste(im2, (x, y), im2)
        draw.rectangle([x - 1, y - 1, x + w2, y + h2], outline=(105, 90, 79, 255), width=1)
        if label:
            draw.text((x, y - 13), label, fill=(213, 192, 136, 255))

    draw.text(
        (16, 10),
        "Beodeul Sheer Biome #1: BEODEUL STEPPE & DRY LIMESTONE TERRACES (sheer-beodeul-steppe) - 19-Piece Kit (2x)",
        fill=(223, 208, 180, 255),
    )

    # Palette swatch bar
    sx = 16
    for ramp_name, ramp in [
        ("V", PURPLE_INK),
        ("R", LIMESTONE),
        ("G", STEPPE_GRASS),
        ("W", BROOK_WATER),
        ("T", WEATHERED_OAK),
    ]:
        draw.text((sx, 28), ramp_name, fill=(191, 169, 98, 255))
        sx += 12
        for c in ramp:
            rgb = hx(c)
            draw.rectangle([sx, 28, sx + 12, 40], fill=(*rgb, 255), outline=(19, 15, 29, 255))
            sx += 13
        sx += 10

    # Row 1: Seamless 256px Beodeul Steppe Limestone Wall + individual face-96-a, b, c
    pano_96 = np.concatenate(
        [pieces["face-96-a"], pieces["face-96-b"], pieces["face-96-c"], pieces["face-96-a"]], axis=1
    )
    paste_2x(pano_96, 16, 62, "Seamless 256px Steppe Limestone Wall: [face-96-a | face-96-b | face-96-c | face-96-a]", checker=False)
    paste_2x(pieces["face-96-a"], 552, 62, "face-96-a", checker=False)
    paste_2x(pieces["face-96-b"], 692, 62, "face-96-b", checker=False)
    paste_2x(pieces["face-96-c"], 832, 62, "face-96-c", checker=False)

    # Row 2: face-48 seamless steppe bluff + drop + falls (4-frame)
    pano_48 = np.concatenate([pieces["face-48-a"], pieces["face-48-b"], pieces["face-48-a"]], axis=1)
    paste_2x(pano_48, 16, 276, "Seamless 1-Tier Steppe Bluff: [face-48-a | face-48-b | face-48-a]", checker=False)
    paste_2x(pieces["drop"], 418, 276, "drop (64x48)")
    paste_2x(pieces["falls"], 568, 276, "falls (192x64 - 4-frame clear sky-blue brook waterfall)")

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

    # 1. face-96-a, face-96-b, face-96-c (64x96 opaque, mutually seamless <= 3.5 dL!)
    pieces["face-96-a"] = render_face_panel(
        64, 96, build_crags_96_a(),
        tuft_specs=[],
        variant=0, seed=7101,
    )
    pieces["face-96-b"] = render_face_panel(
        64, 96, build_crags_96_b(),
        tuft_specs=[],
        variant=1, seed=7211,
    )
    pieces["face-96-c"] = render_face_panel(
        64, 96, build_crags_96_c(),
        tuft_specs=[],
        variant=2, seed=7327,
    )

    # 2. face-48-a, face-48-b (64x48 opaque, shared edge lock x<14 & x>50 -> seamless a|b & b|a <= 3.5 dL!)
    pieces["face-48-a"] = render_face_panel(
        64, 48, build_crags_48_a(),
        tuft_specs=[],
        variant=0, seed=7409,
    )
    pieces["face-48-b"] = render_face_panel(
        64, 48, build_crags_48_b(),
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
    pieces["stairs-1"] = render_steppe_stairs(80, pieces["face-96-a"], seed=8009)
    pieces["stairs-2"] = render_steppe_stairs(160, pieces["face-96-b"], seed=8051)

    # 6. falls.png (192x64 RGBA — 4-frame clear sky-blue brook waterfall)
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
    print(f"=== Beodeul Steppe Sheer Cliff 19-Piece Kit Gate ({OUT_DIR.relative_to(ROOT)}) ===")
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
            if not (8.5 <= m["adj_dl"] <= 19.0):
                errs.append(f"adj_dl={m['adj_dl']} out of [8.5,19.0]")
            if m["wrap_dl"] > 3.5:
                errs.append(f"wrap_dl={m['wrap_dl']} > 3.5")

        if name == "drop":
            low_opaque = int(np.sum(arr[32:, :, 3] > 0))
            if low_opaque > 0:
                errs.append(f"drop_y>=32_not_transparent({low_opaque}px)")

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

    # Cross-panel horizontal wrap check across a|b, b|c, c|a and 48-a|48-b (strict <= 3.5!)
    ab = cross_seam_dl(pieces["face-96-a"], pieces["face-96-b"])
    bc = cross_seam_dl(pieces["face-96-b"], pieces["face-96-c"])
    ca = cross_seam_dl(pieces["face-96-c"], pieces["face-96-a"])
    ab48 = cross_seam_dl(pieces["face-48-a"], pieces["face-48-b"])
    ba48 = cross_seam_dl(pieces["face-48-b"], pieces["face-48-a"])
    print(f"  [SEAM] 96(a|b={ab}, b|c={bc}, c|a={ca})  48(a|b={ab48}, b|a={ba48})")
    if max(ab, bc, ca, ab48, ba48) > 3.5:
        print("  [FAIL] Cross-panel wrap_dl > 3.5!")
        all_ok = False

    # Save ramps.json (11-step dark-to-light honey-limestone rock ramp V + R)
    rock_ramp = PURPLE_INK + LIMESTONE
    ramps_doc = {
        "style": "sheer-beodeul-steppe",
        "rock": rock_ramp,
        "ramps": {
            "rock": rock_ramp,
            "dark": PURPLE_INK,
            "limestone": LIMESTONE,
            "grass": STEPPE_GRASS,
            "brook": BROOK_WATER,
            "oak": WEATHERED_OAK,
        },
    }
    ramps_path = BIOME_DIR / "ramps.json"
    ramps_path.write_text(json.dumps(ramps_doc, indent=2) + "\n", encoding="utf-8")
    print(f"  [SAVE] {ramps_path.relative_to(ROOT)} (rock={len(rock_ramp)} steps)")

    # Save 2x contact sheet at BOTH BIOME_DIR and OUT_DIR ("sheer/")
    for sheet_path in (BIOME_DIR / "beodeul_steppe_kit_2x.png", OUT_DIR / "beodeul_steppe_kit_2x.png"):
        build_contact_sheet_2x(pieces, sheet_path)
        print(f"  [SAVE] {sheet_path.relative_to(ROOT)}")

    if not all_ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
