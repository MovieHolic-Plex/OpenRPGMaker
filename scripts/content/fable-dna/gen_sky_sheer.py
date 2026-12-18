#!/usr/bin/env python3
"""100% Original Fable-DNA 64x96 Monumental Sheer Cliff 19-Piece Kit — TotK Biome #7:
Great Sky Island — Golden Grass & Alabaster Zonai Cliffs (`sheer-sky`).

Authors all 19 sheer terrain PNGs from scratch in `tiledata/fable-dna-sky/sheer/`,
plus `tiledata/fable-dna-sky/ramps.json` and a 2x contact sheet `sky_kit_2x.png`.

Strictly locked to the 27-color Great Sky Island Fable-DNA palette:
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
BIOME_DIR = ROOT / "tiledata" / "fable-dna-sky"
OUT_DIR = BIOME_DIR / "sheer"

# ---------------------------------------------------------------------------
# STRICT LOCKED GREAT SKY ISLAND FABLE-DNA PALETTE (27 colors, #000000 forbidden)
# ---------------------------------------------------------------------------
TWILIGHT = [
    "#141628",  # V0 deepest cool twilight-indigo crevice & sanctum void (luma ~23.5)
    "#1c1f35",  # V1 deep sky-slate overhang & fissure core shadow (luma ~32.6)
    "#23253b",  # V2 cool slate-violet crevice & lower underside ledge (luma ~38.9)
    "#3c405a",  # V3 cool indigo-slate penumbra & chiseled shadow bevel (luma ~65.8)
]
ALABASTER = [
    "#5b5d70",  # R0 shadowed weathered slate-limestone undercut
    "#7a7a88",  # R1 cool shaded alabaster cliff flank
    "#9c989c",  # R2 weathered pale alabaster-limestone masonry body
    "#bbb3aa",  # R3 mid warm ivory-limestone cliff plane
    "#d5cbb8",  # R4 sunlit pale warm alabaster face
    "#e7dec8",  # R5 bright sunlit ivory-alabaster ledge bevel
    "#f5eedb",  # R6 luminous warm alabaster crown highlight
]
GOLD_GRASS = [
    "#684319",  # G0 deep golden-amber grass underside & antique Zonai bronze shadow
    "#946321",  # G1 shaded honey-ochre grass tuft & aged Zonai gold
    "#be892d",  # G2 rich golden-amber meadow grass & carved Zonai gold relief
    "#dfb13f",  # G3 sunlit honey-gold grass body & gilded stair/bridge trim
    "#f2d263",  # G4 luminous sunlit golden-amber cluster & bright gold bevel
    "#fcf0a8",  # G5 radiant sun-kissed sky-grass crown & gilded specular
]
SKY_WATER = [
    "#2d6686",  # A0 deep cerulean sky-waterfall trough & Zonai rune socket
    "#4a92b6",  # A1 rich crystal-azure cascade stream
    "#78c2de",  # A2 luminous pale sky-cyan waterfall body & rune glow
    "#b4e6f4",  # A3 bright sunlit azure-cyan crest & foam ribbon
    "#ecfafe",  # A4 heavenly sunlit white-cyan waterfall mist & sparkle
]
SAGE_BRONZE = [
    "#463221",  # B0 dark weathered Zonai cedar timber / antique bronze recess
    "#6b4d32",  # B1 warm Zonai timber slat / woody climbing vine stem
    "#365842",  # S0 deep sky-island sage leaf shadow
    "#5a845d",  # S1 mid sunlit sage-green climbing vine & cliff herb leaf
    "#8ab279",  # S2 bright sunlit sky-sage leaf tip
]

ALL_HEX = TWILIGHT + ALABASTER + GOLD_GRASS + SKY_WATER + SAGE_BRONZE
assert len(ALL_HEX) == 27 and len(set(ALL_HEX)) == 27


def hx(c: str) -> tuple[int, int, int]:
    c = c.lstrip("#")
    return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16))


V_RGB = [hx(c) for c in TWILIGHT]
R_RGB = [hx(c) for c in ALABASTER]
G_RGB = [hx(c) for c in GOLD_GRASS]
A_RGB = [hx(c) for c in SKY_WATER]
B_RGB = [hx(c) for c in SAGE_BRONZE[:2]]   # B0..B1 antique Zonai timber/bronze
S_RGB = [hx(c) for c in SAGE_BRONZE[2:]]   # S0..S2 sky-island sage leaves
ROCK11_RGB = V_RGB + R_RGB                 # 11-step dark-to-light alabaster cliff ramp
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
# MONUMENTAL ALABASTER & ZONAI CHISELED MASONRY MONOLITH MODEL
# ---------------------------------------------------------------------------
@dataclass
class SkyMonolith:
    cx: float                # center x in [0, 64)
    cy: float                # center y
    rx: float                # half-width (total width 2*rx ~ 18..32px)
    ry: float                # half-height (total height 2*ry ~ 15..28px)
    z: float                 # protrusion depth / overhang priority
    cant: float              # slight architectural/geological lean (-0.18..0.18)
    arris_x: float           # chiseled vertical ridge offset (-0.28..0.24)
    brow_y: float            # flat upper limestone/ashlar cap plane (-0.52..-0.28)
    tone_bias: float = 0.0   # brightness bias (+0.22 for sunlit ivory pillar)
    recess: float = 0.0      # >0 creates shadowed architectural niche / eroded undercut
    zonai_carved: bool = False  # weathered ancient Zonai chiseled masonry & gilded relief band!
    seam_shared: bool = False


def sky_monolith_field(
    x: int,
    y: int,
    blocks: list[SkyMonolith],
    seed: int,
    period_x: int = 64,
    periodic: bool = True,
) -> tuple[int, float, float, float, int, float, float]:
    """Evaluate interlocking pale alabaster sky-island monoliths & weathered Zonai masonry."""
    if periodic:
        d_seam = min(x, period_x - x)
        var_mix = smoothstep(2.5, 9.5, float(d_seam))

        # Crisp architectural-limestone warp (gentler than craggy sandstone so Zonai blocks feel chiseled!)
        swx = (value_noise_periodic_x(x, y, period_x, 11.5, 7.5, 7103) - 0.5) * 3.1 + (
            value_noise_periodic_x(x, y, period_x, 5.2, 3.8, 7121) - 0.5
        ) * 0.95
        swy = (value_noise_periodic_x(x, y, period_x, 12.5, 7.0, 7129) - 0.5) * 2.2 + (
            value_noise_periodic_x(x, y, period_x, 5.6, 3.4, 7151) - 0.5
        ) * 0.85

        vwx = (value_noise_periodic_x(x, y, period_x, 11.5, 7.5, seed + 17) - 0.5) * 3.3 + (
            value_noise_periodic_x(x, y, period_x, 5.2, 3.8, seed + 41) - 0.5
        ) * 1.00
        vwy = (value_noise_periodic_x(x, y, period_x, 12.5, 7.0, seed + 29) - 0.5) * 2.3 + (
            value_noise_periodic_x(x, y, period_x, 5.6, 3.4, seed + 59) - 0.5
        ) * 0.85

        wx = (1.0 - var_mix) * swx + var_mix * vwx
        wy = (1.0 - var_mix) * swy + var_mix * vwy
    else:
        d_seam = 999
        var_mix = 1.0
        wx = (value_noise_2d(x, y, 11.0, 7.2, seed + 17) - 0.5) * 3.1 + (
            value_noise_2d(x, y, 5.0, 3.6, seed + 41) - 0.5
        ) * 0.95
        wy = (value_noise_2d(x, y, 12.0, 6.8, seed + 29) - 0.5) * 2.2 + (
            value_noise_2d(x, y, 5.4, 3.2, seed + 59) - 0.5
        ) * 0.80

    best_i = 0
    best_s = -1e9
    sec_s = -1e9
    sec_i = 0

    for i, b in enumerate(blocks):
        # Zonai carved ashlar blocks warp slightly less so their masonry edges stay regal & crisp!
        w_scale = 0.62 if b.zonai_carved else 1.0
        dx = (
            wrap_dx(x + wx * w_scale, b.cx, period_x)
            if periodic
            else ((x + wx * w_scale) - b.cx)
        )
        dy = (y + wy * w_scale) - b.cy

        # Inverted floating-island buttress taper: wide proud upper cornice, cantilevered undercut base!
        taper = 1.0 + max(-0.18, min(0.20, -dy / max(7.0, b.ry) * 0.13))
        tx = (dx + dy * b.cant * 0.65) / taper
        ty = dy - dx * (b.cant * 0.24)
        nx = tx / b.rx
        ny = ty / (b.ry * (0.90 if ty < 0 else 1.06))

        # Chiseled octagonal ashlar-limestone norm (crisp temple bevels + strong cantilevered ledges)
        if b.zonai_carved:
            p_top = -ny * 1.06 + abs(nx) * 0.08
            p_bot = ny * 1.05 + abs(nx) * 0.14
            p_sides = abs(nx) * 1.02 + max(0.0, ny) * 0.10
            p_cham1 = abs(nx * 0.72 + ny * 0.72) * 0.92
            p_cham2 = abs(nx * 0.72 - ny * 0.72) * 0.92
            poly_d = max(p_top, p_bot, p_sides, p_cham1, p_cham2)
            l2_d = math.sqrt(nx * nx + ny * ny)
            dist = 0.90 * poly_d + 0.10 * l2_d
        else:
            p_top = -ny * 1.08 + abs(nx) * 0.14
            p_bot = ny * 1.04 + abs(nx) * 0.24
            p_sides = abs(nx) * 0.98 + max(0.0, ny) * 0.15
            p_bevel1 = abs(nx * 0.69 + ny * 0.76)
            p_bevel2 = abs(nx * 0.66 - ny * 0.78)
            poly_d = max(p_top, p_bot, p_sides, p_bevel1, p_bevel2)
            l2_d = math.sqrt(nx * nx + ny * ny)
            dist = 0.80 * poly_d + 0.20 * l2_d

        score = (1.0 - dist) * 14.4 + b.z * 1.62
        if periodic and not b.seam_shared and d_seam < 7:
            score -= (1.0 - var_mix) * 7.6

        if score > best_s:
            sec_s = best_s
            sec_i = best_i
            best_s = score
            best_i = i
        elif score > sec_s:
            sec_s = score
            sec_i = i

    margin = best_s - sec_s

    # Smooth painterly chiseled-limestone brushwork (broad 4-7px limestone planes, zero 1px sparkle!)
    if periodic:
        s_gr1 = value_noise_periodic_x(x, y * 1.15 + x * 0.08, period_x, 4.8, 2.8, 7177)
        s_gr2 = value_noise_periodic_x(x - y * 0.12, y, period_x, 8.8, 4.0, 7193)
        s_pit = value_noise_periodic_x(x, y, period_x, 3.0, 2.4, 7207)

        v_gr1 = value_noise_periodic_x(x, y * 1.15 + x * 0.08, period_x, 4.8, 2.8, seed + 101)
        v_gr2 = value_noise_periodic_x(x - y * 0.12, y, period_x, 8.8, 4.0, seed + 131)
        v_pit = value_noise_periodic_x(x, y, period_x, 3.0, 2.4, seed + 157)

        gr1 = (1.0 - var_mix) * s_gr1 + var_mix * v_gr1
        gr2 = (1.0 - var_mix) * s_gr2 + var_mix * v_gr2
        pit = (1.0 - var_mix) * s_pit + var_mix * v_pit
    else:
        gr1 = value_noise_2d(x, y * 1.15 + x * 0.08, 4.8, 2.8, seed + 101)
        gr2 = value_noise_2d(x - y * 0.12, y, 8.8, 4.0, seed + 131)
        pit = value_noise_2d(x, y, 3.0, 2.4, seed + 157)

    grain = (gr1 - 0.5) * 0.96 + (gr2 - 0.5) * 0.74
    micro = (pit - 0.5) * 0.44
    return best_i, best_s, sec_s, margin, sec_i, grain, micro


def build_shared_seam_monoliths_96() -> list[SkyMonolith]:
    """4 monumental seam-straddling alabaster blocks shared identically across face-96-a/b/c."""
    return [
        SkyMonolith(cx=1.0,  cy=19.5, rx=12.4, ry=8.8,  z=1.24, cant=-0.06, arris_x=-0.12, brow_y=-0.44, seam_shared=True),
        SkyMonolith(cx=62.2, cy=38.0, rx=12.6, ry=10.8, z=1.38, cant=0.08,  arris_x=-0.15, brow_y=-0.46, seam_shared=True),
        SkyMonolith(cx=1.5,  cy=59.5, rx=12.6, ry=10.6, z=1.28, cant=-0.06, arris_x=-0.10, brow_y=-0.44, seam_shared=True),
        SkyMonolith(cx=62.5, cy=81.5, rx=12.2, ry=14.8, z=1.14, cant=0.08,  arris_x=-0.14, brow_y=-0.45, seam_shared=True),
    ]


def build_monoliths_96_a() -> list[SkyMonolith]:
    """face-96-a: Carved Zonai gilded upper frieze block + towering right-center alabaster temple buttress."""
    return build_shared_seam_monoliths_96() + [
        SkyMonolith(cx=24.0, cy=18.5, rx=14.4, ry=8.8,  z=1.34, cant=0.03,  arris_x=-0.14, brow_y=-0.45, tone_bias=0.14, zonai_carved=True),
        SkyMonolith(cx=47.5, cy=19.0, rx=11.0, ry=8.8,  z=1.08, cant=-0.08, arris_x=-0.12, brow_y=-0.40),
        SkyMonolith(cx=19.5, cy=37.5, rx=12.0, ry=10.4, z=1.02, cant=-0.07, arris_x=-0.08, brow_y=-0.40, recess=0.44),
        SkyMonolith(cx=41.5, cy=43.0, rx=13.6, ry=16.0, z=1.54, cant=0.04,  arris_x=-0.16, brow_y=-0.48, tone_bias=0.18, zonai_carved=True),
        SkyMonolith(cx=23.5, cy=59.5, rx=14.6, ry=10.4, z=1.40, cant=0.04,  arris_x=-0.16, brow_y=-0.46, tone_bias=0.10),
        SkyMonolith(cx=50.5, cy=64.0, rx=10.2, ry=9.4,  z=1.12, cant=-0.09, arris_x=-0.10, brow_y=-0.42),
        SkyMonolith(cx=19.5, cy=81.5, rx=12.6, ry=14.6, z=1.18, cant=-0.06, arris_x=-0.12, brow_y=-0.44),
        SkyMonolith(cx=42.0, cy=81.0, rx=13.6, ry=15.0, z=1.30, cant=0.07,  arris_x=-0.16, brow_y=-0.46),
    ]


def build_monoliths_96_b() -> list[SkyMonolith]:
    """face-96-b: Tall left-center ivory temple monolith + broad gilded Zonai lower lintel spanning center."""
    return build_shared_seam_monoliths_96() + [
        SkyMonolith(cx=23.0, cy=24.0, rx=14.2, ry=13.4, z=1.48, cant=-0.07, arris_x=-0.15, brow_y=-0.48, tone_bias=0.18),
        SkyMonolith(cx=46.5, cy=19.5, rx=12.2, ry=9.2,  z=1.14, cant=0.06,  arris_x=-0.10, brow_y=-0.42),
        SkyMonolith(cx=43.5, cy=38.5, rx=14.4, ry=11.4, z=1.44, cant=-0.10, arris_x=-0.16, brow_y=-0.46, tone_bias=0.14, zonai_carved=True),
        SkyMonolith(cx=19.0, cy=47.0, rx=11.4, ry=10.0, z=1.02, cant=-0.10, arris_x=-0.08, brow_y=-0.38, recess=0.48),
        SkyMonolith(cx=33.5, cy=62.5, rx=16.4, ry=10.6, z=1.44, cant=0.03,  arris_x=-0.18, brow_y=-0.46, tone_bias=0.14, zonai_carved=True),
        SkyMonolith(cx=25.0, cy=82.0, rx=14.0, ry=14.2, z=1.22, cant=0.07,  arris_x=-0.15, brow_y=-0.46),
        SkyMonolith(cx=47.5, cy=80.5, rx=11.2, ry=15.4, z=1.10, cant=-0.08, arris_x=-0.10, brow_y=-0.44),
    ]


def build_monoliths_96_c() -> list[SkyMonolith]:
    """face-96-c: Cantilevered upper-right Zonai cornice + sunlit west alabaster pillar & deep east niche."""
    return build_shared_seam_monoliths_96() + [
        SkyMonolith(cx=18.5, cy=18.0, rx=11.4, ry=8.4,  z=1.12, cant=0.06,  arris_x=-0.12, brow_y=-0.42),
        SkyMonolith(cx=42.0, cy=23.5, rx=15.0, ry=12.4, z=1.50, cant=-0.05, arris_x=-0.16, brow_y=-0.47, tone_bias=0.20, zonai_carved=True),
        SkyMonolith(cx=21.5, cy=40.5, rx=14.0, ry=13.0, z=1.46, cant=0.04,  arris_x=-0.15, brow_y=-0.46, tone_bias=0.14),
        SkyMonolith(cx=47.0, cy=46.5, rx=11.6, ry=10.6, z=0.98, cant=-0.09, arris_x=-0.08, brow_y=-0.38, recess=0.52),
        SkyMonolith(cx=39.0, cy=64.0, rx=15.2, ry=10.4, z=1.38, cant=-0.04, arris_x=-0.16, brow_y=-0.46, tone_bias=0.12, zonai_carved=True),
        SkyMonolith(cx=17.5, cy=66.5, rx=10.8, ry=10.8, z=1.18, cant=0.07,  arris_x=-0.12, brow_y=-0.43),
        SkyMonolith(cx=20.0, cy=82.0, rx=12.2, ry=14.0, z=1.22, cant=-0.06, arris_x=-0.14, brow_y=-0.45),
        SkyMonolith(cx=43.0, cy=81.5, rx=13.4, ry=14.6, z=1.28, cant=0.06,  arris_x=-0.16, brow_y=-0.46),
    ]


def build_shared_seam_monoliths_48() -> list[SkyMonolith]:
    """Seam-straddling alabaster blocks for 1-tier 64x48 sky bluffs (face-48-a/b)."""
    return [
        SkyMonolith(cx=1.0,  cy=18.0, rx=12.4, ry=8.6,  z=1.26, cant=-0.07, arris_x=-0.12, brow_y=-0.44, seam_shared=True),
        SkyMonolith(cx=62.5, cy=36.0, rx=12.6, ry=12.6, z=1.18, cant=0.08,  arris_x=-0.15, brow_y=-0.45, seam_shared=True),
    ]


def build_monoliths_48_a() -> list[SkyMonolith]:
    return build_shared_seam_monoliths_48() + [
        SkyMonolith(cx=23.0, cy=19.0, rx=14.2, ry=9.2,  z=1.42, cant=0.04,  arris_x=-0.16, brow_y=-0.46, tone_bias=0.16, zonai_carved=True),
        SkyMonolith(cx=47.0, cy=18.5, rx=11.6, ry=8.6,  z=1.12, cant=-0.08, arris_x=-0.12, brow_y=-0.42),
        SkyMonolith(cx=18.5, cy=36.5, rx=12.0, ry=12.4, z=1.20, cant=-0.06, arris_x=-0.12, brow_y=-0.45),
        SkyMonolith(cx=40.5, cy=35.5, rx=13.8, ry=13.0, z=1.34, cant=0.06,  arris_x=-0.16, brow_y=-0.46, tone_bias=0.10),
    ]


def build_monoliths_48_b() -> list[SkyMonolith]:
    return build_shared_seam_monoliths_48() + [
        SkyMonolith(cx=20.0, cy=18.5, rx=11.6, ry=8.8,  z=1.10, cant=-0.09, arris_x=-0.10, brow_y=-0.40, recess=0.40),
        SkyMonolith(cx=43.0, cy=19.5, rx=14.4, ry=9.6,  z=1.46, cant=-0.05, arris_x=-0.16, brow_y=-0.46, tone_bias=0.18, zonai_carved=True),
        SkyMonolith(cx=26.5, cy=36.0, rx=14.4, ry=12.8, z=1.36, cant=0.06,  arris_x=-0.16, brow_y=-0.46, tone_bias=0.12),
        SkyMonolith(cx=48.5, cy=37.0, rx=10.4, ry=12.2, z=1.08, cant=-0.08, arris_x=-0.10, brow_y=-0.42),
    ]


# ---------------------------------------------------------------------------
# ICONIC GOLDEN-AMBER & HONEY-OCHRE SKY-MEADOW GRASS CAP LIP (y=0..12)
# ---------------------------------------------------------------------------
# Broad plush 13-22px overhanging golden-grass clusters (seam-identical at x=0/64!)
GRASS_CLUSTERS_A = [
    (-7, 10, 9.2, 1),   # seam-spanning plush golden meadow overhang (matches 57..74 mod 64)
    (8,  25, 8.0, 0),   # wide sunlit honey-ochre cluster
    (22, 41, 10.2, 2),  # plump central overhanging golden-amber grass billow
    (38, 58, 8.3, 0),   # sweeping sunlit right sky-grass tuft
    (57, 74, 9.2, 1),   # seam partner
]

GRASS_CLUSTERS_B = [
    (-7, 10, 9.2, 1),   # identical seam!
    (8,  24, 10.0, 2),  # lush overhanging left-center golden grass cluster
    (21, 40, 7.8, 0),   # tucked meadow saddle exposing bright alabaster brow
    (37, 58, 9.5, 1),   # billowing right golden-amber cluster
    (57, 74, 9.2, 1),   # identical seam!
]

GRASS_CLUSTERS_C = [
    (-7, 10, 9.2, 1),   # identical seam!
    (8,  27, 8.2, 0),   # sunlit golden-meadow sweep
    (24, 44, 10.1, 2),  # thick cantilevered honey-gold grass plume
    (41, 58, 7.9, 0),   # tucked right golden grass cluster
    (57, 74, 9.2, 1),   # identical seam!
]


def eval_golden_grass_lip(
    x: int, variant: int, seed: int, max_lip: float = 10.2
) -> tuple[int, float, int]:
    """Evaluate plush broad overhanging golden-amber sky-meadow grass clusters along x."""
    clusters = (
        GRASS_CLUSTERS_A
        if variant == 0
        else (GRASS_CLUSTERS_B if variant == 1 else GRASS_CLUSTERS_C)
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
                # Plush rounded botanical foliage lobe (broad soft curve, zero 1px comb teeth!)
                plush = math.sin(max(0.0, min(1.0, u)) * math.pi) ** 0.62
                # Subtle organic double-lobe billow on wide clusters
                sub_lobe = 0.35 * math.sin(u * math.pi * 2.0) ** 2
                d = 5.4 + (d_scaled - 5.4) * min(1.0, plush + sub_lobe * 0.14) + prio * 0.08
                if d > best_d:
                    best_d = d
                    best_u = u
                    best_idx = idx

    d_seam = min(xm, 64 - xm)
    j_seed = 7307 if d_seam < 10 else seed
    # Soft 2-3px clustered tuft variation along bottom margin
    tuft_var = (hash2((xm // 3) % 22, best_idx, j_seed) - 0.5) * 0.85
    lip_y = int(round(max(5.0, min(max_lip, best_d + tuft_var))))
    return lip_y, best_u, best_idx


def paint_golden_grass_lip(
    img: np.ndarray, variant: int, seed: int, max_lip: float = 10.2
) -> None:
    """Paint luminous golden-amber sky-meadow grass cap + deep cool twilight-violet overhang shadow."""
    H, W, _ = img.shape
    lips = [eval_golden_grass_lip(x, variant=variant, seed=seed, max_lip=max_lip) for x in range(W)]

    for x in range(W):
        lip_y, u, c_idx = lips[x]
        lip_rt = lips[(x + 1) % W][0]
        idx_rt = lips[(x + 1) % W][2]
        idx_lt = lips[(x - 1) % W][2]

        d_seam = min(x, 64 - x)
        g_seed = 7411 if d_seam < 10 else (seed + 313)
        meadow_wave = value_noise_periodic_x(x, 1.4, 64, 11.0, 4.0, g_seed)
        tuft_grain = value_noise_periodic_x(x, 4.6, 64, 4.6, 2.6, g_seed + 31)

        for y in range(0, lip_y + 1):
            cl_n = hash2((x // 2) % 32, y, g_seed + 53)
            if y <= 2:
                # Radiant sun-drenched Great Sky Island golden-amber plateau meadow (G3..G5)
                lit = meadow_wave * 0.60 + (1.0 - abs(u - 0.35)) * 0.32 + (cl_n - 0.5) * 0.22
                if y == 0:
                    col = G_RGB[5] if lit > 0.58 else (G_RGB[4] if lit > 0.28 else G_RGB[3])
                elif y == 1:
                    col = G_RGB[5] if (lit > 0.50 and u < 0.68) else (G_RGB[4] if lit > 0.26 else G_RGB[3])
                else:
                    # Sunlit plush rolling grass crown catching high-altitude sky sunlight!
                    col = G_RGB[5] if (u < 0.56 and lit > 0.38) else (G_RGB[4] if u < 0.80 else G_RGB[3])
            elif y == lip_y:
                # Deeply shaded overhanging golden-amber cluster underside (G0 / G1)
                if u > 0.72 or lip_rt < lip_y:
                    col = G_RGB[0]
                else:
                    col = G_RGB[1] if (cl_n > 0.42 and u < 0.56) else G_RGB[0]
            elif y == lip_y - 1:
                if (idx_rt != c_idx and u > 0.78) or u > 0.84:
                    col = G_RGB[0]
                elif u < 0.54 and tuft_grain > 0.44:
                    col = G_RGB[2] if cl_n > 0.40 else G_RGB[1]
                else:
                    col = G_RGB[1] if cl_n > 0.36 else G_RGB[0]
            else:
                # Plush cascading honey-ochre & golden-amber overhanging foliage (y = 3..lip_y-2)
                cluster_seam = (idx_rt != c_idx and u > 0.82) or (idx_lt != c_idx and u < 0.08 and y >= 4)
                if cluster_seam:
                    col = G_RGB[1] if y <= 4 else G_RGB[0]
                elif y == 3 and u < 0.66:
                    col = G_RGB[4] if tuft_grain > 0.42 else G_RGB[3]
                elif u < 0.55:
                    col = G_RGB[3] if (tuft_grain > 0.40 and y <= 6) else G_RGB[2]
                elif u < 0.80:
                    col = G_RGB[2] if tuft_grain > 0.45 else G_RGB[1]
                else:
                    col = G_RGB[1] if y <= 5 else G_RGB[0]

            img[y, x] = col

        # Bold 3-4px cool twilight-slate-violet overhang shadow cast onto pale alabaster cliff!
        if lip_y + 1 < H:
            img[lip_y + 1, x] = V_RGB[0]
        if lip_y + 2 < H:
            img[lip_y + 2, x] = V_RGB[0] if (u > 0.44 or lip_y >= 9) else V_RGB[1]
        if lip_y + 3 < H:
            img[lip_y + 3, x] = V_RGB[1] if (u > 0.38 or lip_y >= 9) else V_RGB[2]
        if lip_y + 4 < H and (lip_y >= 8 or u > 0.42):
            img[lip_y + 4, x] = V_RGB[2] if u > 0.56 else V_RGB[3]


# ---------------------------------------------------------------------------
# SKY-ISLAND GOLDEN-AMBER & SAGE HERB TUFTS TUCKED ON ALABASTER LEDGES
# ---------------------------------------------------------------------------
def paint_sky_meadow_tuft(
    img: np.ndarray, b_idx: np.ndarray, cx: int, target_y: int, width: int, seed: int
) -> None:
    """Paint a compact golden-amber & sky-sage herb tuft nestled cleanly onto an alabaster ledge."""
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

        dome = math.sin(u * math.pi)
        # Wind-swept asymmetric grass & sage cluster with gentle hanging blades (not a round nugget!)
        blade_step = 1 if (i % 2 == 1 and 0.18 < u < 0.82) else 0
        top_h = 2 + blade_step if dome > 0.45 else 1
        hang_d = 1 if (0.25 < u < 0.78 and (i + seed) % 2 == 0) else 0
        # Balanced sky-sage & sunlit golden-amber foliage blades
        is_sage = (i == 0 or i == width - 1) or ((i + seed) % 3 == 0)

        for dy in range(-top_h, hang_d + 1):
            py = sy + dy
            if not (13 <= py < H - 11):
                continue
            if is_sage:
                if dy == -top_h:
                    col = S_RGB[2]
                elif dy < 0:
                    col = S_RGB[1]
                else:
                    col = S_RGB[0]
            else:
                if dy == -top_h:
                    col = G_RGB[5] if (u < 0.52 and top_h >= 2) else G_RGB[4]
                elif dy < 0:
                    col = G_RGB[3] if u < 0.58 else G_RGB[2]
                elif dy == 0:
                    col = G_RGB[2] if u < 0.48 else G_RGB[1]
                else:
                    col = G_RGB[0]
            img[py, px] = col

        if 14 <= sy + hang_d + 1 < H - 10:
            img[sy + hang_d + 1, px] = V_RGB[1] if 0.18 <= u <= 0.82 else V_RGB[2]


# ---------------------------------------------------------------------------
# CORE ALABASTER & WEATHERED ZONAI MASONRY SHADING ENGINE
# ---------------------------------------------------------------------------
def shade_sky_rock_pixel(
    x: int,
    y: int,
    W: int,
    H: int,
    blocks: list[SkyMonolith],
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
    """Compute locked Great Sky Island alabaster + Zonai gilded relief color at (x, y).

    Balances luminous pale warm-alabaster sunlit cliff planes (`R4..R6`) with deep cool
    twilight-slate-violet crevices, overhang shadows, and lower underside foot rock (`V0..V2`)
    so `dark_pct` cleanly hits ~22-28% and `adj_dl` stays painterly (~15-19).
    """
    bi = int(b_idx[y, x])
    b = blocks[bi]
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

    # Rich 2-4px deep twilight-indigo-slate crevices & cantilevered underside shadows (keeps dark_pct 22-29%!)
    fissure_thresh = 1.24
    if dy > 0.22:
        fissure_thresh = 1.72
    elif dx > 0.34:
        fissure_thresh = 1.48

    if margin < fissure_thresh:
        if margin < 0.72 or base_depth > 0.36:
            return V_RGB[0] if (margin < 0.36 or base_depth > 0.62) else V_RGB[1]
        elif margin < 1.16:
            return V_RGB[1] if (dy > -0.10 or dx > 0.14 or base_depth > 0.16) else V_RGB[2]
        elif margin < 1.46:
            return V_RGB[2] if (dy > 0.08 or dx > 0.22 or base_depth > 0.10) else V_RGB[3]
        else:
            # Smooth cool slate-violet penumbra shoulder softening transition to bright alabaster!
            return V_RGB[3] if (dy > 0.18 or dx > 0.25) else R_RGB[0]

    # Deep cool twilight overhang cast shadow beneath cantilevered upper alabaster blocks
    overhang_shadow = 0
    if bi_up1 != bi and blocks[bi_up1].z >= b.z - 0.04:
        overhang_shadow = 4
    elif bi_up2 != bi and blocks[bi_up2].z > b.z - 0.02:
        overhang_shadow = 3
    elif bi_up3 != bi and blocks[bi_up3].z > b.z + 0.08:
        overhang_shadow = 2
    elif bi_up3 != bi and blocks[bi_up3].z >= b.z - 0.04:
        overhang_shadow = 1

    protruding_brow = (
        (bi_up1 != bi or bi_up2 != bi)
        and b.z > blocks[bi_up2].z + 0.04
        and overhang_shadow == 0
    )

    if overhang_shadow == 4:
        return V_RGB[0] if (base_depth > 0.25 or dx > 0.05) else V_RGB[1]
    if overhang_shadow == 3:
        return V_RGB[1] if (dx > 0.08 or base_depth > 0.20) else V_RGB[2]
    if overhang_shadow == 2:
        return V_RGB[2] if (dx > 0.20 or base_depth > 0.18) else V_RGB[3]
    if overhang_shadow == 1 and base_depth < 0.45:
        return V_RGB[3] if dx > 0.22 else R_RGB[0]

    # Weathered ancient Zonai chiseled masonry & warm antique-gold geometric relief inlay!
    if b.zonai_carved and b.rx >= 13.0 and base_depth < 0.12 and (not periodic or (9 <= x <= W - 10)):
        # Recessed horizontal antique-gold Zonai temple frieze across carved alabaster blocks
        band_y = dy + 0.08
        if -0.15 < band_y < 0.15 and -0.58 < dx < 0.46 and margin > 2.6:
            # Crisp 1px carved top/bottom bevel framing the gilded Zonai relief band
            if -0.15 < band_y < -0.10:
                return V_RGB[3] if dx < 0.20 else V_RGB[2]
            elif 0.10 < band_y < 0.15:
                return R_RGB[5] if dx < 0.18 else R_RGB[3]
            else:
                # Weathered Zonai step-key relief in antique gold (G0..G4) blended with carved alabaster!
                gx = int(math.floor((x - b.cx) + 64))
                motif = gx % 8
                if band_y < -0.02:
                    is_gold = motif in (1, 2, 3, 4, 6)
                elif band_y < 0.04:
                    is_gold = motif in (1, 4, 5, 6)
                else:
                    is_gold = motif in (0, 1, 2, 5, 6)
                if not is_gold:
                    return R_RGB[2] if dx < 0.15 else R_RGB[0]
                if dx < 0.08:
                    return G_RGB[4] if band_y < -0.02 else G_RGB[3]
                elif dx < 0.30:
                    return G_RGB[3] if band_y < 0.0 else G_RGB[2]
                else:
                    return G_RGB[1] if band_y < 0.0 else G_RGB[0]

    # Chiseled alabaster limestone planes & subtle temple masonry strata
    arris_curve = b.arris_x + 0.10 * math.sin(dy * 2.2 + b.cx * 0.16) - dy * b.cant * 0.35
    brow_curve = b.brow_y + 0.06 * math.cos(dx * 2.3 + b.cy * 0.14) + dx * 0.09

    # Subtle weathered limestone courses (horizontal sedimentary grain + ashlar dressing)
    bed_phase = (y * 0.36) + dx * (0.40 + b.cant * 1.1) + b.cx * 0.17
    strata_wave = (
        math.sin(bed_phase) * (0.42 if b.zonai_carved else 0.62)
        + math.sin(bed_phase * 2.0 + dx * 0.7) * 0.24
    )

    if dy < brow_curve:
        # Bright sunlit upper alabaster shelf / chiseled ashlar top bevel (R4..R6)
        shelf_t = (brow_curve - dy) / max(0.20, abs(brow_curve + 0.95))
        shade = 5.35 + shelf_t * 1.15 - max(0.0, dx - 0.18) * 1.45 + strata_wave * 0.38
    elif dx < arris_curve:
        # Sunlit pale warm-alabaster west/front cliff face (R5 -> R4 -> R3 -> R2)
        shade = 4.65 - (dy - brow_curve) * 1.42 - (arris_curve - dx) * 0.24 + strata_wave * 0.72
    else:
        # Cool shaded limestone-slate east flank stepping smoothly down into twilight-violet (R3 -> R1 -> R0 -> V3)
        flank_t = (dx - arris_curve) / max(0.35, 1.0 - arris_curve)
        shade = 3.25 - flank_t * 2.65 - max(0.0, dy) * 1.65 + strata_wave * 0.62

    # Recessed eroded limestone alcove / shadowed architectural niche
    if b.recess > 0.1:
        rec_d = math.sqrt((dx * 1.12) ** 2 + ((dy - 0.04) * 1.32) ** 2)
        if rec_d < 0.72:
            shade -= b.recess * (1.0 - rec_d / 0.72) * 3.1

    # Crisp sunlit arris ridge catching sky sunlight
    if abs(dx - arris_curve) < 0.10 and brow_curve <= dy < 0.40 and base_depth < 0.14:
        shade += 0.62

    # Carved horizontal ashlar shadow groove inside tall non-frieze blocks
    if not b.zonai_carved and b.ry >= 10.0 and base_depth < 0.14:
        step_line = dy - 0.06 + 0.07 * math.sin(dx * 2.8 + b.cx) + dx * (b.cant * 0.36)
        if -0.07 < step_line < 0.02 and -0.58 < dx < 0.50:
            shade -= 1.55
        elif 0.02 <= step_line < 0.13 and -0.56 < dx < 0.46:
            shade += 0.85

    shade += b.tone_bias * 1.15 + global_bias + grain * 0.88 + micro * 0.38

    # Rim bevels & deep shadowed underside ledges
    if protruding_brow and dy < -0.24:
        shade = max(shade, 5.45 + global_bias + grain * 0.50 + micro * 0.25)
    if bi_lt1 != bi and margin < 2.2 and dx < -0.05 and base_depth < 0.18:
        shade += 0.55
    if (bi_dn1 != bi or bi_dn2 != bi) and dy > 0.30:
        shade = min(shade, 0.65 + global_bias * 0.5 + grain * 0.38)
    if bi_rt1 != bi and margin < 2.1 and dx > 0.18:
        shade = min(shade, 0.90 + global_bias * 0.5 + grain * 0.32)

    # Smooth penumbra buffer just outside crevices so adj_dl stays silky (< 22)
    if margin < fissure_thresh + 0.75 and shade > 3.2:
        shade -= (fissure_thresh + 0.75 - margin) * 1.45

    # Grounded floating-island underside / deep twilight-slate-violet foot shadow!
    if base_depth > 0.0:
        shade = shade * max(0.0, 1.0 - base_depth * 0.92) - base_depth * 5.25

    if shade < -0.95:
        return V_RGB[0]
    elif shade < -0.25:
        return V_RGB[1]
    elif shade < 0.22:
        return V_RGB[2]
    elif shade < 0.78:
        return V_RGB[3]
    else:
        ri = int(round(max(0.0, min(6.0, shade - 0.72))))
        return R_RGB[ri]


def render_face_panel(
    W: int,
    H: int,
    blocks: list[SkyMonolith],
    tuft_specs: list[tuple[int, int, int]],
    variant: int,
    seed: int,
) -> np.ndarray:
    """Render an opaque 64x96 or 64x48 horizontally seamless Great Sky Island cliff face panel."""
    rgba = np.zeros((H, W, 4), dtype=np.uint8)
    rgb = np.zeros((H, W, 3), dtype=np.uint8)

    b_idx = np.zeros((H, W), dtype=np.int32)
    b_margin = np.zeros((H, W), dtype=np.float32)
    b_grain = np.zeros((H, W), dtype=np.float32)
    b_micro = np.zeros((H, W), dtype=np.float32)

    for y in range(H):
        for x in range(W):
            bi, _, _, margin, _, gr, mc = sky_monolith_field(
                x, y, blocks, seed, period_x=W, periodic=True
            )
            b_idx[y, x] = bi
            b_margin[y, x] = margin
            b_grain[y, x] = gr
            b_micro[y, x] = mc

    foot_start = 80.5 if H == 96 else 35.8
    foot_span = 12.2 if H == 96 else 10.2

    for y in range(H):
        for x in range(W):
            rgb[y, x] = shade_sky_rock_pixel(
                x, y, W, H, blocks, b_idx, b_margin, b_grain, b_micro,
                foot_start=foot_start, foot_span=foot_span, seed=seed, periodic=True,
            )

    paint_golden_grass_lip(rgb, variant=variant, seed=seed, max_lip=10.2 if H == 96 else 8.4)

    for idx, (tx, ty, tw) in enumerate(tuft_specs):
        paint_sky_meadow_tuft(rgb, b_idx, tx, ty, tw, seed + idx * 53)

    rgba[:, :, :3] = rgb
    rgba[:, :, 3] = 255
    return rgba


# ---------------------------------------------------------------------------
# LOBE (64x96 RGBA) & LOBE-96 (64x128 RGBA) — TRANSPARENT TOP PLATEAU CAP!
# ---------------------------------------------------------------------------
def render_lobe_piece(H: int, rock_span: int, seed: int) -> np.ndarray:
    """Render lobe.png (64x96, rock_span=62) or lobe-96.png (64x128, rock_span=96).

    CRITICAL ENGINE CONTRACT:
      - Semi-circular top plateau cap ABOVE the curved golden-grass rim `rim_top[x]`
        is strictly TRANSPARENT (alpha = 0, arr[0:3,:,3]==0) so `sheerPaint.ts` `lobeEdge()`
        detects the exact curved rim!
      - Left half x=0..31 is sunlit alabaster promontory; right half x=32..63 turns into
        cool shaded limestone-slate flank.
    """
    W = 64
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    # Curved U-shaped sky-island promontory rim: outer wings at y=5..6 curving down to y=25 at center
    rim_top: list[int] = []
    for x in range(W):
        nx = (x - 31.5) / 31.5
        arc = math.sqrt(max(0.0, 1.0 - nx * nx * 0.92))
        chip = (hash2(x // 3, 7, seed) - 0.5) * 1.0
        ry = int(round(5.0 + 20.0 * arc + chip))
        rim_top.append(max(4, min(26, ry)))

    blocks: list[SkyMonolith] = []
    n_tiers = 4 if rock_span <= 66 else 5
    for tier in range(n_tiers):
        ty_base = 23.0 + tier * (rock_span / float(n_tiers))
        if tier % 2 == 0:
            blocks.extend([
                SkyMonolith(cx=12.5, cy=ty_base - 3.0, rx=14.0, ry=9.8,  z=1.36, cant=0.16,  arris_x=0.04,  brow_y=-0.45, tone_bias=0.18),
                SkyMonolith(cx=32.0, cy=ty_base + 2.0, rx=14.8, ry=10.4, z=1.48, cant=-0.03, arris_x=-0.14, brow_y=-0.46, tone_bias=0.08, zonai_carved=(tier == 0)),
                SkyMonolith(cx=51.5, cy=ty_base - 3.0, rx=14.0, ry=9.8,  z=1.20, cant=-0.18, arris_x=-0.28, brow_y=-0.42, tone_bias=-0.28),
            ])
        else:
            blocks.extend([
                SkyMonolith(cx=7.5,  cy=ty_base - 4.5, rx=10.5, ry=9.2,  z=1.24, cant=0.20,  arris_x=0.06,  brow_y=-0.44, tone_bias=0.20),
                SkyMonolith(cx=23.5, cy=ty_base + 1.0, rx=13.4, ry=10.2, z=1.46, cant=0.06,  arris_x=-0.10, brow_y=-0.46, tone_bias=0.14, zonai_carved=(tier == 1)),
                SkyMonolith(cx=41.5, cy=ty_base + 1.5, rx=13.4, ry=10.2, z=1.36, cant=-0.08, arris_x=-0.22, brow_y=-0.44, tone_bias=-0.14),
                SkyMonolith(cx=56.5, cy=ty_base - 4.5, rx=10.5, ry=9.2,  z=1.14, cant=-0.20, arris_x=-0.30, brow_y=-0.40, tone_bias=-0.32),
            ])

    b_idx = np.zeros((H, W), dtype=np.int32)
    b_margin = np.zeros((H, W), dtype=np.float32)
    b_grain = np.zeros((H, W), dtype=np.float32)
    b_micro = np.zeros((H, W), dtype=np.float32)

    for y in range(H):
        for x in range(W):
            bi, _, _, margin, _, gr, mc = sky_monolith_field(
                x, y, blocks, seed, period_x=W, periodic=False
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

        turn_bias = -1.25 * nx - 0.40 * max(0.0, nx)
        # Plush curved golden-amber grass lip height varying gently into broad clusters
        cl_wave = math.sin(x * 0.34 + seed * 0.1) * 0.9
        lip_h = int(round((7.2 if abs(nx) < 0.78 else 5.6) + cl_wave))

        for y in range(y0, y1):
            rel_y = y - y0
            foot_d = max(0.0, (rel_y - (rock_span - 14.0)) / 13.0)

            if rel_y < lip_h:
                cl = hash2(x // 2, rel_y, seed + 91)
                if rel_y == 0:
                    col = G_RGB[5] if nx < 0.15 else (G_RGB[4] if nx < 0.55 else G_RGB[3])
                elif rel_y <= 2:
                    if nx < -0.15:
                        col = G_RGB[5] if cl > 0.40 else G_RGB[4]
                    elif nx < 0.35:
                        col = G_RGB[4] if cl > 0.44 else G_RGB[3]
                    else:
                        col = G_RGB[3] if cl > 0.44 else G_RGB[2]
                elif rel_y < lip_h - 1:
                    col = G_RGB[3] if nx < -0.10 else (G_RGB[2] if nx < 0.40 else G_RGB[1])
                else:
                    col = G_RGB[1] if nx < 0.20 else G_RGB[0]
            elif rel_y < lip_h + 3:
                # Cool deep twilight-slate-violet overhang shadow beneath curved golden grass rim!
                if rel_y == lip_h:
                    col = V_RGB[0]
                elif rel_y == lip_h + 1:
                    col = V_RGB[0] if nx > 0.10 else V_RGB[1]
                else:
                    col = V_RGB[1] if nx > 0.25 else V_RGB[2]
            else:
                col = shade_sky_rock_pixel(
                    x, y, W, H, blocks, b_idx, b_margin, b_grain, b_micro,
                    foot_start=y0 + rock_span - 14.0,
                    foot_span=13.0,
                    seed=seed,
                    periodic=False,
                    global_bias=turn_bias,
                )
                if foot_d > 0.70:
                    col = V_RGB[0] if foot_d > 0.86 else V_RGB[1]

            rgba[y, x, :3] = col
            rgba[y, x, 3] = 255

    return rgba


# ---------------------------------------------------------------------------
# CORNER (64x96 RGBA) — 45° ANGLED ALABASTER SKY-ISLAND PROW CORNER
# ---------------------------------------------------------------------------
def render_corner_piece(seed: int = 7507) -> np.ndarray:
    """Render corner.png (64x96 RGBA): monumental 45° chiseled alabaster & Zonai corner prow."""
    W, H = 64, 96
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    blocks = [
        SkyMonolith(cx=20.0, cy=22.0, rx=17.2, ry=9.8,  z=1.48, cant=0.20,  arris_x=0.34,  brow_y=-0.46, tone_bias=0.18, zonai_carved=True),
        SkyMonolith(cx=48.0, cy=20.0, rx=14.8, ry=9.2,  z=1.22, cant=-0.24, arris_x=-0.28, brow_y=-0.42, tone_bias=-0.28),
        SkyMonolith(cx=13.5, cy=41.5, rx=12.8, ry=10.5, z=1.34, cant=0.22,  arris_x=0.12,  brow_y=-0.45, tone_bias=0.20),
        SkyMonolith(cx=34.5, cy=43.0, rx=14.6, ry=11.6, z=1.56, cant=-0.06, arris_x=-0.10, brow_y=-0.47, tone_bias=0.08, zonai_carved=True),
        SkyMonolith(cx=53.5, cy=40.5, rx=11.4, ry=10.2, z=1.16, cant=-0.26, arris_x=-0.30, brow_y=-0.40, tone_bias=-0.34),
        SkyMonolith(cx=22.0, cy=63.0, rx=16.6, ry=10.8, z=1.50, cant=0.18,  arris_x=0.30,  brow_y=-0.46, tone_bias=0.14),
        SkyMonolith(cx=47.5, cy=61.5, rx=15.0, ry=10.6, z=1.26, cant=-0.22, arris_x=-0.28, brow_y=-0.42, tone_bias=-0.32),
        SkyMonolith(cx=18.5, cy=82.5, rx=14.4, ry=13.5, z=1.24, cant=0.16,  arris_x=0.10,  brow_y=-0.44),
        SkyMonolith(cx=35.5, cy=83.5, rx=13.0, ry=13.8, z=1.38, cant=-0.05, arris_x=-0.10, brow_y=-0.45),
        SkyMonolith(cx=51.0, cy=81.0, rx=12.4, ry=13.0, z=1.12, cant=-0.20, arris_x=-0.28, brow_y=-0.40, tone_bias=-0.36),
    ]

    b_idx = np.zeros((H, W), dtype=np.int32)
    b_margin = np.zeros((H, W), dtype=np.float32)
    b_grain = np.zeros((H, W), dtype=np.float32)
    b_micro = np.zeros((H, W), dtype=np.float32)

    for y in range(H):
        for x in range(W):
            bi, _, _, margin, _, gr, mc = sky_monolith_field(
                x, y, blocks, seed, period_x=W, periodic=False
            )
            b_idx[y, x] = bi
            b_margin[y, x] = margin
            b_grain[y, x] = gr
            b_micro[y, x] = mc

    for x in range(W):
        dx_c = abs(x - 31.5)
        chamfer = max(0.0, dx_c - 5.5) * 0.46
        step_chip = int(round((hash2(x // 3, 13, seed) - 0.5) * 1.1))
        y_top = max(3, int(round(16.5 - chamfer)) + step_chip)
        y_bot = min(H, int(round(95.0 - chamfer * 0.82)) + step_chip)

        x_trim = 2 if (x in (0, 63) and hash2(x, 19, seed) > 0.35) else 0
        is_east = x >= 33
        bias = 0.20 if x < 29 else (-0.58 if x > 35 else (0.20 - (x - 29) * 0.13))

        for y in range(y_top + x_trim, y_bot - x_trim):
            rel_y = y - y_top
            if rel_y < 7:
                if rel_y == 0:
                    col = G_RGB[5] if not is_east else G_RGB[4]
                elif rel_y <= 2:
                    col = G_RGB[4] if not is_east else G_RGB[3]
                elif rel_y <= 4:
                    col = G_RGB[3] if not is_east else G_RGB[2]
                elif rel_y == 5:
                    col = G_RGB[2] if not is_east else G_RGB[1]
                else:
                    col = G_RGB[1] if not is_east else G_RGB[0]
            elif rel_y < 10:
                if rel_y == 7:
                    col = V_RGB[0]
                elif rel_y == 8:
                    col = V_RGB[0] if is_east else V_RGB[1]
                else:
                    col = V_RGB[1] if is_east else V_RGB[2]
            else:
                col = shade_sky_rock_pixel(
                    x, y, W, H, blocks, b_idx, b_margin, b_grain, b_micro,
                    foot_start=y_bot - 12.5,
                    foot_span=12.0,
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
def render_side_piece(face_ref: np.ndarray, seed: int = 7607) -> np.ndarray:
    """Render side.png (32x96 RGBA): x=0..15 sunlit alabaster west flank, x=16..31 shaded east flank."""
    W, H = 32, 96
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    rock_index = {c: i for i, c in enumerate(ROCK11_RGB)}
    grass_index = {c: i for i, c in enumerate(G_RGB)}

    def shift_col(c: tuple[int, int, int], step: int) -> tuple[int, int, int]:
        if c in rock_index:
            return ROCK11_RGB[max(0, min(len(ROCK11_RGB) - 1, rock_index[c] + step))]
        if c in grass_index:
            return G_RGB[max(0, min(len(G_RGB) - 1, grass_index[c] + (1 if step > 0 else -1 if step < 0 else 0)))]
        return c

    for y in range(H):
        w_jut = 0 if (int(value_noise_2d(1.0, y, 4.0, 7.5, seed) * 10) >= 3) else 1
        e_jut = 0 if (int(value_noise_2d(29.0, y, 4.0, 7.5, seed + 31) * 10) >= 3) else 1

        # West sunlit flank (x = w_jut .. 15)
        for x in range(w_jut, 16):
            src_x = (x + 28) % 64
            base_c = tuple(int(v) for v in face_ref[y, src_x, :3])
            if x == w_jut:
                c = V_RGB[2] if y > 78 else (G_RGB[3] if y <= 7 else R_RGB[1])
            elif x == w_jut + 1 and 9 < y < 78:
                c = shift_col(base_c, +1)
            else:
                c = shift_col(base_c, +1)
            rgba[y, x, :3] = c
            rgba[y, x, 3] = 255

        # East shaded flank (x = 16 .. 31 - e_jut)
        for x in range(16, 32 - e_jut):
            src_x = (44 + (x - 16)) % 64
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
# RIM (48x16 RGBA) — 0..15 NORTH, 16..31 WEST, 32..47 EAST GOLDEN GRASS RIM
# ---------------------------------------------------------------------------
def render_rim_piece(seed: int = 7703) -> np.ndarray:
    """Render rim.png (48x16 RGBA) matching sheerPaint.ts exact edge distance lookups."""
    W, H = 48, 16
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    # 1) North rim (x=0..15, y=0 outer north cliff edge fading inward into golden plateau meadow)
    for x in range(16):
        wave = value_noise_periodic_x(x, 1.0, 16, 4.5, 4.0, seed)
        reach = 5 + int(round(wave * 2.3))
        for y in range(reach):
            if y == 0:
                col = G_RGB[0] if wave < 0.35 else G_RGB[1]
            elif y == 1:
                col = G_RGB[5] if wave > 0.36 else G_RGB[4]
            elif y == 2:
                col = G_RGB[4] if wave > 0.42 else G_RGB[3]
            elif y == 3:
                col = G_RGB[3] if ((x // 2) % 3 != 0) else G_RGB[2]
            else:
                if hash2(x // 2, y, seed + 11) < 0.32 and y == reach - 1:
                    continue
                col = G_RGB[2] if y == 4 else G_RGB[3]
            rgba[y, x, :3] = col
            rgba[y, x, 3] = 255

    # 2) West sunlit rim (x=16..31, dx=x-16=0 outer west edge)
    for y in range(16):
        wave = value_noise_periodic_x(y, 2.0, 16, 4.5, 4.0, seed + 29)
        reach = 5 + int(round(wave * 2.3))
        for dx in range(reach):
            x = 16 + dx
            if dx == 0:
                col = G_RGB[1]
            elif dx == 1:
                col = G_RGB[5]
            elif dx == 2:
                col = G_RGB[5] if wave > 0.42 else G_RGB[4]
            elif dx == 3:
                col = G_RGB[3]
            else:
                if hash2(dx, y // 2, seed + 41) < 0.32 and dx == reach - 1:
                    continue
                col = G_RGB[3] if dx == 4 else G_RGB[2]
            rgba[y, x, :3] = col
            rgba[y, x, 3] = 255

    # 3) East shaded rim (x=32..47, de=47-x=0 outer east edge)
    for y in range(16):
        wave = value_noise_periodic_x(y, 3.0, 16, 4.5, 4.0, seed + 59)
        reach = 5 + int(round(wave * 2.3))
        for de in range(reach):
            x = 47 - de
            if de == 0:
                col = V_RGB[2] if wave < 0.42 else G_RGB[0]
            elif de == 1:
                col = G_RGB[1] if wave > 0.38 else G_RGB[0]
            elif de == 2:
                col = G_RGB[2]
            elif de == 3:
                col = G_RGB[3] if wave > 0.48 else G_RGB[2]
            else:
                if hash2(de, y // 2, seed + 73) < 0.35 and de == reach - 1:
                    continue
                col = G_RGB[2]
            rgba[y, x, :3] = col
            rgba[y, x, 3] = 255

    return rgba


# ---------------------------------------------------------------------------
# DROP (64x48 RGBA) — FLOATING SKY-ISLAND UNDERSIDE FADING INTO TWILIGHT CHASM
# ---------------------------------------------------------------------------
def render_drop_piece(seed: int = 7817) -> np.ndarray:
    """Render drop.png (64x48 RGBA): floating sky-island alabaster root spires fading to #141628 & alpha 0."""
    W, H = 64, 48
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    for x in range(W):
        # Dramatic floating sky-island hanging limestone root spires (horizontally seamless over 64px!)
        rib1 = math.sin(2.0 * math.pi * x / 64.0 * 3.0 + 0.5)
        rib2 = math.cos(2.0 * math.pi * x / 64.0 * 5.0 + 1.2)
        nw = value_noise_periodic_x(x, 6.0, 64, 5.2, 6.0, seed)
        max_y = int(round(34.5 + 7.2 * rib1 + 3.8 * rib2 + (nw - 0.5) * 4.8))
        max_y = max(24, min(47, max_y))

        for y in range(max_y):
            t = y / float(max(1, max_y))
            gn = value_noise_periodic_x(x, y, 64, 4.2, 5.0, seed + 19)
            score = (1.0 - t) * 3.2 + rib1 * 0.48 + (gn - 0.5) * 0.80

            if y >= max_y - 3 and hash2(x // 2, y, seed + 37) < 0.36:
                continue

            if score > 2.48 and y < 12:
                col = R_RGB[0] if gn > 0.46 else V_RGB[3]
            elif score > 1.75 and y < 20:
                col = V_RGB[3] if gn > 0.48 else V_RGB[2]
            elif score > 1.05 and y < 29:
                col = V_RGB[2] if gn > 0.42 else V_RGB[1]
            elif y < 25 and score > 0.72:
                col = V_RGB[1]
            else:
                col = V_RGB[0]

            rgba[y, x, :3] = col
            rgba[y, x, 3] = 255

    return rgba


# ---------------------------------------------------------------------------
# STAIRS-1 (32x80 OPAQUE) & STAIRS-2 (32x160 OPAQUE) — CARVED ALABASTER ZONAI STAIRS
# ---------------------------------------------------------------------------
def render_sky_stairs(H: int, face_ref: np.ndarray, seed: int = 7907) -> np.ndarray:
    """Render stairs-1.png (32x80 opaque) or stairs-2.png (32x160 opaque).

    Carved pale alabaster Zonai temple stairs with:
      - Outer alabaster & golden-grass cliff shoulders (x=0..5, x=26..31)
      - Stepped ivory-alabaster balustrades (x=5..7, x=24..26) with antique-gold side trim & rune inlays!
      - Bright carved alabaster treads (x=8..23) edged with antique-gold nosing (`G3`/`G4`)!
      - Grand mid-cliff Zonai gilded landing on stairs-2 (y=74..85)!
    """
    W = 32
    rgba = np.zeros((H, W, 4), dtype=np.uint8)
    rgb = np.zeros((H, W, 3), dtype=np.uint8)

    # 1. Outer alabaster cliff shoulders mapped cleanly from face_ref
    for y in range(H):
        fy = int(round(y * 95.0 / max(1, H - 1))) if H == 80 else (
            y if y < 80 else 16 + ((y - 16) % 64) if y < H - 16 else 96 - (H - y)
        )
        fy = max(0, min(95, fy))
        for x in range(0, 6):
            rgb[y, x] = face_ref[fy, x, :3]
        for x in range(26, 32):
            rgb[y, x] = face_ref[fy, 64 - (32 - x), :3]

    # 2. Stepped carved alabaster & antique-gold balustrades (x=5..7, x=24..26)
    for y in range(5, H):
        foot_dark = max(0.0, (y - (H - 12.0)) / 11.0)
        tier_mod = (y - 5) % 16

        jut_l = 1 if (18 <= (y % 48) <= 29) else 0
        jut_r = 1 if (30 <= (y % 48) <= 41) else 0
        rgb[y, 4 + jut_l] = V_RGB[0] if foot_dark > 0.38 else V_RGB[1]
        rgb[y, 27 - jut_r] = V_RGB[0] if foot_dark > 0.38 else V_RGB[1]

        # Left balustrade (x=5..7): sunlit alabaster cap + antique-gold side trim!
        for bx in (5, 6, 7):
            if bx <= 4 + jut_l:
                continue
            if tier_mod == 0:
                col = V_RGB[2]
            elif tier_mod == 1:
                col = G_RGB[4] if bx == 6 else G_RGB[3]
            elif tier_mod == 2:
                col = R_RGB[6] if bx == 6 else R_RGB[4]
            elif tier_mod in (4, 5) and bx == 6 and y < H - 14:
                # Carved antique-gold Zonai crest on balustrade post
                col = G_RGB[4] if tier_mod == 4 else G_RGB[2]
            elif bx == 7:
                # Continuous antique-gold inner trim lining the stair flight!
                col = G_RGB[2] if (y % 4 < 2) else G_RGB[1]
            else:
                col = R_RGB[4] if bx == 5 else R_RGB[3]

            if foot_dark > 0.62:
                col = V_RGB[1] if foot_dark > 0.82 else V_RGB[2]
            elif foot_dark > 0.30 and col not in V_RGB:
                col = R_RGB[0] if col in R_RGB else G_RGB[0]
            rgb[y, bx] = col

        # Right balustrade (x=24..26)
        for bx in (24, 25, 26):
            if bx >= 27 - jut_r:
                continue
            if tier_mod == 0:
                col = V_RGB[2]
            elif tier_mod == 1:
                col = G_RGB[3] if bx == 24 else G_RGB[2]
            elif tier_mod == 2:
                col = R_RGB[5] if bx == 24 else R_RGB[3]
            elif tier_mod in (4, 5) and bx == 25 and y < H - 14:
                col = G_RGB[3] if tier_mod == 4 else G_RGB[1]
            elif bx == 24:
                col = G_RGB[2] if (y % 4 < 2) else G_RGB[1]
            else:
                col = R_RGB[2] if bx == 25 else R_RGB[1]

            if foot_dark > 0.62:
                col = V_RGB[1] if foot_dark > 0.82 else V_RGB[2]
            elif foot_dark > 0.30 and col not in V_RGB:
                col = R_RGB[0] if col in R_RGB else G_RGB[0]
            rgb[y, bx] = col

    # 3. Top golden-grass & carved alabaster temple threshold landing (y=0..7, x=5..26)
    for y in range(0, 8):
        for x in range(5, 27):
            if x in (5, 26) and y <= 4:
                rgb[y, x] = G_RGB[4] if y <= 1 else (G_RGB[2] if y <= 3 else V_RGB[2])
                continue
            if x in (6, 7, 24, 25) and y >= 2:
                if y == 2:
                    rgb[y, x] = G_RGB[5] if x in (6, 24) else G_RGB[3]
                elif y in (3, 4) and x in (6, 25):
                    # Glowing sky-cyan Zonai jewel set into top newel post!
                    rgb[y, x] = A_RGB[3] if y == 3 else A_RGB[1]
                elif y <= 5:
                    rgb[y, x] = R_RGB[5] if x in (6, 24) else R_RGB[3]
                else:
                    rgb[y, x] = R_RGB[1] if y == 6 else V_RGB[2]
                continue

            gr = hash2(x // 2, y, seed + 31)
            if y <= 1:
                col = G_RGB[4] if (9 <= x <= 22 and gr > 0.32) else G_RGB[3]
            elif y in (2, 3):
                if y == 2 and x in (15, 16):
                    col = G_RGB[4]
                else:
                    col = R_RGB[6] if (10 <= x <= 21 and gr > 0.38) else R_RGB[5]
            elif y == 4:
                # Antique-gold top threshold nosing bar!
                col = G_RGB[4] if 10 <= x <= 21 else G_RGB[3]
            elif y == 5:
                col = G_RGB[1] if 9 <= x <= 22 else G_RGB[0]
            elif y == 6:
                col = R_RGB[0]
            else:
                col = V_RGB[1] if x <= 9 else V_RGB[2]
            rgb[y, x] = col

    # 4. Carved pale alabaster temple steps with antique-gold nosing (y=8..H-1, x=8..23, 6px per step)
    step_h = 6
    for y in range(8, H):
        foot_dark = max(0.0, (y - (H - 11.5)) / 10.8)

        # Mid-stair Zonai gilded alabaster landing on stairs-2 (y=74..85)
        if H == 160 and 74 <= y <= 85:
            ly = y - 74
            for x in range(8, 24):
                gr = hash2(x // 2, ly, seed + 99)
                if ly == 0:
                    col = G_RGB[4] if 10 <= x <= 21 else G_RGB[3]
                elif ly <= 7:
                    if ly in (3, 4) and 11 <= x <= 20:
                        # Antique-gold Zonai geometric bar with sky-cyan center medallion!
                        if x in (15, 16):
                            col = A_RGB[3] if ly == 3 else A_RGB[2]
                        else:
                            col = G_RGB[4] if (ly == 3 and x % 2 == 1) else G_RGB[2]
                    elif x in (8, 23):
                        col = R_RGB[2]
                    elif x == 9:
                        col = R_RGB[4]
                    else:
                        col = R_RGB[5] if gr > 0.34 else R_RGB[4]
                elif ly == 8:
                    col = G_RGB[4] if 10 <= x <= 21 else G_RGB[3]
                elif ly == 9:
                    col = G_RGB[1]
                elif ly == 10:
                    col = R_RGB[0]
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
                # Gleaming antique-gold Zonai stair nosing strip (G4 / G3 / G2)!
                if x == 8:
                    col = G_RGB[1]
                elif has_joint and x == joint_x:
                    col = G_RGB[2]
                elif 10 <= x <= 21:
                    col = G_RGB[4] if gr > 0.28 else G_RGB[3]
                else:
                    col = G_RGB[3] if gr > 0.40 else G_RGB[2]
            elif ry == 1:
                # Sunlit carved pale alabaster tread surface (R6 / R5 / R4)
                if x == 8:
                    col = R_RGB[1]
                elif x == 9:
                    col = R_RGB[3]
                elif has_joint and x == joint_x:
                    col = R_RGB[2]
                elif 10 <= x <= 21:
                    col = R_RGB[6] if gr > 0.42 else R_RGB[5]
                else:
                    col = R_RGB[4] if x < 23 else R_RGB[3]
            elif ry == 2:
                # Inner alabaster tread + subtle gilded center runner every 4th step
                if in_left_cast:
                    col = R_RGB[1]
                elif has_joint and x == joint_x:
                    col = R_RGB[1]
                elif 10 <= x <= 21:
                    if step_idx % 4 == 2 and x in (15, 16):
                        col = G_RGB[3] if x == 15 else G_RGB[2]
                    else:
                        col = R_RGB[4] if gr > 0.36 else R_RGB[3]
                else:
                    col = R_RGB[3] if x < 23 else R_RGB[2]
            elif ry == 3:
                # Chiseled alabaster riser face (cool shaded limestone R1 / R0)
                col = V_RGB[3] if x == 8 else (R_RGB[2] if (11 <= x <= 20 and gr > 0.50) else R_RGB[1])
            elif ry == 4:
                # Deep twilight-slate step riser undercut shadow
                col = V_RGB[1] if (x <= 9 or x == 23 or gr < 0.34) else V_RGB[2]
            else:
                col = V_RGB[2] if (x <= 9 or x == 23) else (V_RGB[3] if gr > 0.36 else V_RGB[2])

            if foot_dark > 0.68:
                col = V_RGB[0] if (ry >= 4 or x in (8, 23)) else V_RGB[1]
            elif foot_dark > 0.34:
                if col in (R_RGB[6], R_RGB[5], G_RGB[4], G_RGB[3]):
                    col = R_RGB[2] if col in R_RGB else G_RGB[1]
                elif col in (R_RGB[4], R_RGB[3], G_RGB[2], G_RGB[1]):
                    col = R_RGB[0] if col in R_RGB else G_RGB[0]
                elif col in (R_RGB[2], R_RGB[1], R_RGB[0]):
                    col = V_RGB[3]
                elif col in (V_RGB[3], V_RGB[2]):
                    col = V_RGB[1]

            rgb[y, x] = col

    rgba[:, :, :3] = rgb
    rgba[:, :, 3] = 255
    return rgba


# ---------------------------------------------------------------------------
# FALLS (192x64 RGBA) — 4-FRAME LUMINOUS SKY-CYAN HEAVENLY WATERFALL
# ---------------------------------------------------------------------------
def render_falls_piece(seed: int = 8009) -> np.ndarray:
    """Render falls.png (192x64 RGBA): 4 animated 48x64 frames of pale sky-cyan heavenly waterfall."""
    W, H = 192, 64
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    for frame in range(4):
        ox = frame * 48
        phase_y = frame * 8  # exact 8px shift per frame over 32px vertical body period!

        for lx in range(48):
            x = ox + lx

            # 1) Crest (y = 0..15, x_local = 7..40): bright sky-azure spill breaking into white-cyan foam!
            if 7 <= lx <= 40:
                u = (lx - 7) / 33.0
                lip_curve = int(round(2.0 + 1.4 * math.sin(u * math.pi) + 0.5 * math.cos(lx * 0.6)))
                edge_l = lx - 7
                edge_r = 40 - lx
                for y in range(lip_curve, 16):
                    py_crest = (y - 16 - phase_y) % 32
                    s_col = value_noise_periodic_x(py_crest, lx * 1.4, 32, 5.5, 2.4, seed + 11)
                    rip = math.sin(y * 0.85 - frame * math.pi * 0.5 + math.sin(lx * 0.5) * 0.8)

                    if y < lip_curve + 2:
                        col = A_RGB[0] if (edge_l < 2 or edge_r < 3) else A_RGB[1]
                    elif y < 8:
                        if edge_r == 0:
                            col = A_RGB[0]
                        elif edge_r <= 2:
                            col = A_RGB[1]
                        elif rip > 0.20 or s_col > 0.56:
                            col = A_RGB[3] if y == lip_curve + 2 else A_RGB[4]
                        else:
                            col = A_RGB[2] if s_col < 0.38 else A_RGB[3]
                    else:
                        # Luminous sunlit white-cyan crest plumes (y = 8..15)
                        if edge_r == 0:
                            col = A_RGB[0]
                        elif edge_r <= 2:
                            col = A_RGB[2] if s_col > 0.48 else A_RGB[1]
                        elif edge_l == 0:
                            col = A_RGB[3]
                        elif s_col > 0.44 or (9 <= y <= 12 and rip > -0.22):
                            col = A_RGB[4]
                        elif s_col > 0.26:
                            col = A_RGB[3]
                        else:
                            col = A_RGB[2]
                    rgba[y, x, :3] = col
                    rgba[y, x, 3] = 255

            # 2) Cascading sky-cyan waterfall body (y = 16..47, x_local = 7..40, seamless 32px period!)
            if 7 <= lx <= 40:
                edge_l = lx - 7
                edge_r = 40 - lx
                for y in range(16, 48):
                    py = (y - 16 - phase_y) % 32
                    s1 = value_noise_periodic_x(py, lx * 1.4, 32, 5.5, 2.4, seed + 11)
                    s2 = value_noise_periodic_x(py, lx * 0.8 + 7.0, 32, 10.5, 3.5, seed + 29)
                    flow = s1 * 0.62 + s2 * 0.38

                    if edge_r == 0:
                        col = A_RGB[0]
                    elif edge_r <= 2:
                        col = A_RGB[1] if flow > 0.44 else A_RGB[0]
                    elif edge_l == 0:
                        col = A_RGB[4] if flow > 0.56 else A_RGB[3]
                    else:
                        if flow > 0.63:
                            col = A_RGB[4]  # sparkling sunlit white-cyan heavenly ribbon
                        elif flow > 0.47:
                            col = A_RGB[3]  # bright crystal-azure stream
                        elif flow > 0.31:
                            col = A_RGB[2]  # pale sky-cyan body
                        elif flow > 0.19:
                            col = A_RGB[1]  # deeper azure trough
                        else:
                            col = A_RGB[0]  # cool cerulean streak

                    rgba[y, x, :3] = col
                    rgba[y, x, 3] = 255

            # 3) Billowing sunlit heavenly mist & foam cloud at plunge (y = 48..63, x_local = 2..45)
            if 2 <= lx <= 45:
                u_sp = (lx - 23.5) / 22.0
                puff = (
                    0.56 * math.cos(u_sp * math.pi * 0.85)
                    + 0.28 * math.sin(lx * 0.42 + frame * math.pi * 0.5)
                    + 0.20 * math.cos(lx * 0.75 - frame * math.pi * 0.5)
                )
                y_max = int(round(56.5 + puff * 6.2))
                y_min = 48 if (7 <= lx <= 40) else int(round(50.5 + abs(u_sp) * 3.5 - puff * 1.6))

                for y in range(max(48, y_min), min(64, y_max)):
                    dy_sp = (y - 48) / 15.0
                    bub = hash2((lx + frame * 3) // 2, (y + frame) // 2, seed + 71)
                    if abs(u_sp) > 0.82 and bub < 0.34:
                        continue
                    if dy_sp < 0.42 and abs(u_sp) < 0.74:
                        col = A_RGB[4] if (bub > 0.20 or dy_sp < 0.24) else A_RGB[3]
                    elif dy_sp < 0.72:
                        col = A_RGB[4] if (bub > 0.50 and u_sp < 0.38) else (A_RGB[3] if bub > 0.26 else A_RGB[2])
                    else:
                        col = A_RGB[2] if bub > 0.46 else (A_RGB[1] if bub > 0.22 else A_RGB[0])

                    rgba[y, x, :3] = col
                    rgba[y, x, 3] = 255

    return rgba


# ---------------------------------------------------------------------------
# CAVE-UPPER (32x32 RGBA) & CAVE-LOWER (32x48 RGBA) — CARVED ZONAI GILDED-ARCH SANCTUM
# ---------------------------------------------------------------------------
def render_cave_pieces(seed: int = 8101) -> tuple[np.ndarray, np.ndarray]:
    """Render cave-upper.png (32x32 RGBA) & cave-lower.png (32x48 RGBA): carved Zonai gilded-arch alabaster sanctum."""
    W = 32
    upper = np.zeros((32, W, 4), dtype=np.uint8)
    lower = np.zeros((48, W, 4), dtype=np.uint8)

    # --- CAVE-UPPER (32x32): Stepped alabaster temple pediment, gilded Zonai arch ring & glowing cyan keystone ---
    for y in range(32):
        for x in range(W):
            dx = abs(x - 15.5)
            max_dx = 15.5 - max(0.0, (8.0 - y) * 0.72) + (hash2(x, y // 2, seed) - 0.5) * 1.0
            if y < 2 or dx > max_dx:
                continue

            is_right = x >= 16
            gr = hash2(x // 2, y // 2, seed + 17)

            # Elliptical gilded Zonai arch centered at (15.5, 31.5) — joins cave-lower seamlessly!
            arch_rx_in = 8.8
            arch_ry_in = 13.5
            r_in = math.sqrt((dx / arch_rx_in) ** 2 + ((max(0.0, 31.5 - y)) / arch_ry_in) ** 2)

            arch_rx_out = 12.2
            arch_ry_out = 18.8
            r_out = math.sqrt((dx / arch_rx_out) ** 2 + ((max(0.0, 31.5 - y)) / arch_ry_out) ** 2)

            # Carved Zonai cornice lintel (y = 5..12)
            if 5 <= y <= 6 and dx <= 12.6:
                col = G_RGB[5] if (not is_right and y == 5) else (G_RGB[4] if y == 5 else G_RGB[2])
            elif y == 7 and dx <= 12.4:
                col = V_RGB[1]  # crisp gilded cornice shadow
            elif 8 <= y <= 16 and (dx + abs(y - 12.0) * 1.05) <= 4.1:
                # Regal Zonai gilded-and-sky-cyan diamond keystone crest!
                kd = dx + abs(y - 12.0) * 1.05
                if kd <= 1.5:
                    col = A_RGB[4] if not is_right else A_RGB[3]
                elif kd <= 2.5:
                    col = A_RGB[2] if not is_right else A_RGB[1]
                elif kd <= 3.3:
                    col = G_RGB[4] if not is_right else G_RGB[2]
                else:
                    col = G_RGB[0]
            elif y >= 18 and r_in < 1.0:
                # Deep twilight-indigo sanctum interior (#141628) with subtle inner arch soffit
                if r_in > 0.84:
                    col = V_RGB[1] if is_right else V_RGB[2]
                else:
                    col = V_RGB[0]
            elif r_out <= 1.04 and y >= 8:
                # Carved pale alabaster arch with gleaming antique-gold inner & outer trim rings!
                if 0.85 <= r_out <= 0.94 and y >= 12:
                    col = G_RGB[4] if not is_right else G_RGB[2]
                elif r_in < 1.13 and y >= 17:
                    col = G_RGB[3] if not is_right else G_RGB[1]
                elif r_out > 0.96 and y < 25:
                    col = R_RGB[6] if not is_right else R_RGB[2]
                else:
                    col = (R_RGB[5] if gr > 0.35 else R_RGB[4]) if not is_right else (R_RGB[3] if gr > 0.45 else R_RGB[2])
            elif 8 <= y <= 14 and dx <= 11.8:
                # Carved pale alabaster temple frieze flanking the keystone
                col = (R_RGB[5] if gr > 0.36 else R_RGB[4]) if not is_right else (R_RGB[3] if gr > 0.42 else R_RGB[2])
            else:
                # Natural alabaster sky-cliff surround
                if dx > max_dx - 1.3:
                    col = V_RGB[2] if is_right else R_RGB[1]
                elif not is_right:
                    col = R_RGB[5] if (y <= 5 and gr > 0.40) else (R_RGB[4] if gr > 0.42 else R_RGB[3])
                else:
                    col = R_RGB[2] if gr > 0.45 else R_RGB[1]

            upper[y, x, :3] = col
            upper[y, x, 3] = 255

    # --- CAVE-LOWER (32x48): Fluted alabaster & antique-gold jamb pillars + deep #141628 sanctum interior ---
    for y in range(48):
        for x in range(W):
            dx = abs(x - 15.5)
            max_dx = 15.2 - (0.6 if (hash2(x, y // 4, seed + 51) > 0.72) else 0.0)
            if dx > max_dx:
                continue

            is_right = x >= 16
            gr = hash2(x // 2, y // 2, seed + 67)
            open_half_w = 8.8 if y < 44 else 9.2

            if y >= 45 and dx <= 11.8:
                # Carved alabaster & gilded sanctum threshold sill (y = 45..47)
                if y == 45:
                    col = G_RGB[3] if dx < 6.0 else R_RGB[3]
                elif y == 46:
                    col = R_RGB[2] if dx < 7.5 else R_RGB[1]
                else:
                    col = V_RGB[1] if dx < 8.5 else V_RGB[0]
            elif dx < open_half_w:
                # Deep twilight-indigo sanctum void (#141628)
                if not is_right and (open_half_w - dx) <= 1.3 and y < 42:
                    col = V_RGB[2] if (y % 12 < 8) else V_RGB[1]
                elif is_right and (open_half_w - dx) <= 1.1:
                    col = V_RGB[1]
                elif y >= 42:
                    col = V_RGB[1] if (y >= 43 and dx < 5.8) else V_RGB[0]
                else:
                    col = V_RGB[0]
            elif dx <= 12.4:
                # Carved pale alabaster Zonai jamb columns with vertical antique-gold inlay groove!
                if 10.1 <= dx <= 10.9 and 3 <= y <= 41:
                    if y in (14, 15, 28, 29):
                        col = G_RGB[5] if not is_right else G_RGB[3]
                    else:
                        col = G_RGB[3] if not is_right else G_RGB[1]
                elif y % 12 == 0:
                    col = R_RGB[1] if not is_right else V_RGB[3]
                elif not is_right:
                    col = R_RGB[6] if (dx < 9.8 and gr > 0.35) else (R_RGB[5] if gr > 0.30 else R_RGB[4])
                else:
                    col = R_RGB[3] if (dx < 9.8 and gr > 0.45) else (R_RGB[2] if gr > 0.35 else R_RGB[1])
            else:
                # Outer alabaster cliff surround + grounded twilight foot shadow
                foot_d = max(0.0, (y - 36.5) / 10.5)
                if dx > max_dx - 1.1:
                    col = V_RGB[1] if (is_right or foot_d > 0.35) else R_RGB[0]
                elif foot_d > 0.62:
                    col = V_RGB[0] if foot_d > 0.84 else V_RGB[1]
                elif not is_right:
                    col = R_RGB[4] if gr > 0.42 else R_RGB[3]
                else:
                    col = R_RGB[1] if gr > 0.45 else R_RGB[0]

            lower[y, x, :3] = col
            lower[y, x, 3] = 255

    return upper, lower


# ---------------------------------------------------------------------------
# LADDER (32x64 RGBA), VINE (16x64 RGBA), BRIDGE (80x48 RGBA)
# ---------------------------------------------------------------------------
def render_ladder_piece() -> np.ndarray:
    """Render ladder.png (32x64 RGBA): gilded-wood & pale rope sky ladder.

    Zones (sheerPaint.ts contract):
      - y = 0..15:  Plateau golden-wood mooring stakes & pale rope anchors (y=0..4 transparent)
      - y = 16..47: Exact 32px vertical repeat (rails x=8..10 & x=21..23, rungs every 8px)
      - y = 48..63: Bottom 16px resting cleanly at cliff foot
    """
    W, H = 32, 64
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    def put(x: int, y: int, c: tuple[int, int, int]) -> None:
        if 0 <= x < W and 0 <= y < H:
            rgba[y, x, :3] = c
            rgba[y, x, 3] = 255

    # 1. Top plateau gilded-wood mooring pegs & pale ivory-rope anchors (y = 5..15)
    for rx0 in (8, 21):
        put(rx0 + 1, 5, G_RGB[5])
        put(rx0 + 2, 5, G_RGB[3])
        for y in range(6, 10):
            put(rx0, y, B_RGB[1])
            put(rx0 + 1, y, G_RGB[4] if y == 6 else G_RGB[2])
            put(rx0 + 2, y, B_RGB[0])
            put(rx0 + 3, y, V_RGB[2])
        # Pale rope bindings curving cleanly over the golden cliff lip (y = 10..15)
        for y in range(10, 16):
            put(rx0 - 1, y, V_RGB[2])
            put(rx0, y, R_RGB[6] if y in (10, 11) else G_RGB[3])
            put(rx0 + 1, y, R_RGB[5] if y in (10, 11, 12) else G_RGB[2])
            put(rx0 + 2, y, R_RGB[3] if y <= 12 else B_RGB[0])
            put(rx0 + 3, y, V_RGB[1])

    # 2. Gilded Zonai timber vertical side rails & cool twilight drop-shadow (y = 16..61)
    for y in range(16, 62):
        for rx0 in (8, 21):
            if y == 61:
                put(rx0, y, V_RGB[1])
                put(rx0 + 1, y, V_RGB[0])
                put(rx0 + 2, y, V_RGB[0])
                continue
            gr = hash2(rx0, y // 3, 8209)
            put(rx0 - 1, y, V_RGB[2] if y < 56 else V_RGB[1])
            put(rx0, y, G_RGB[4] if gr > 0.42 else G_RGB[3])   # gilded sunlit timber bevel
            put(rx0 + 1, y, G_RGB[2] if gr > 0.36 else B_RGB[1])
            put(rx0 + 2, y, B_RGB[0])                          # dark Zonai cedar shadow edge
            put(rx0 + 3, y, V_RGB[1])                          # cast shadow on cliff wall

    # 3. Gilded-wood rungs lashed with pale ivory sky-rope every 8px (period 32: 18, 26, 34, 42 + 50, 58)
    for ry0 in (18, 26, 34, 42, 50, 58):
        for x in range(7, 25):
            if x in (8, 9, 21, 22):
                # Crisp pale ivory rope cross-lashing knots!
                put(x, ry0 - 1, R_RGB[4])
                put(x, ry0, R_RGB[6] if x in (8, 21) else R_RGB[5])
                put(x, ry0 + 1, R_RGB[3])
                put(x, ry0 + 2, B_RGB[0])
            elif x in (7, 24):
                put(x, ry0, G_RGB[2] if x == 7 else B_RGB[0])
                put(x, ry0 + 1, V_RGB[1])
            elif 10 <= x <= 20:
                if x == 10:
                    continue
                is_mid = 14 <= x <= 17
                put(x, ry0 - 1, V_RGB[2])
                put(x, ry0, G_RGB[5] if (is_mid and x % 2 == 0) else G_RGB[4])
                put(x, ry0 + 1, G_RGB[2] if x < 18 else B_RGB[1])
                put(x, ry0 + 2, V_RGB[1])

    return rgba


def render_vine_piece() -> np.ndarray:
    """Render vine.png (16x64 RGBA): golden-amber & sage sky-island climbing vine.

    Zones (sheerPaint.ts contract):
      - y = 0..15:  Sunlit golden-amber & sage leafy crown anchored at sky-island rim
      - y = 16..47: Exact 32px vertical periodic braided vine stem + alternating golden & sage leaves
      - y = 48..63: Tapered trailing golden-sage sky-vine tendril
    """
    W, H = 16, 64
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    def put(x: int, y: int, c: tuple[int, int, int]) -> None:
        if 0 <= x < W and 0 <= y < H:
            rgba[y, x, :3] = c
            rgba[y, x, 3] = 255

    # 1. Top golden-amber & sage anchor rosette + woody stem (y = 6..15)
    for y in range(6, 16):
        cx = 7 + int(round(math.sin((y - 16) * 2.0 * math.pi / 16.0) * 1.2))
        if y == 6:
            put(cx, y, G_RGB[4])
            put(cx + 1, y, G_RGB[3])
        elif y <= 9:
            put(cx - 1, y, S_RGB[1])
            put(cx, y, G_RGB[5] if y == 7 else G_RGB[3])
            put(cx + 1, y, S_RGB[0])
            put(cx + 2, y, V_RGB[1])
        else:
            put(cx - 1, y, V_RGB[2])
            put(cx, y, B_RGB[1] if y % 2 == 0 else G_RGB[1])
            put(cx + 1, y, B_RGB[0])
            put(cx + 2, y, V_RGB[1])

    # Lush golden-amber + sage collar leaves at cliff rim (y = 10..13)
    for dx, dy, c in (
        (-3, 11, G_RGB[4]), (-2, 10, G_RGB[5]), (-2, 11, G_RGB[3]), (-1, 12, G_RGB[1]),
        (2, 11, S_RGB[2]), (3, 12, S_RGB[1]), (2, 12, S_RGB[0]), (3, 13, V_RGB[1]),
    ):
        put(7 + dx, dy, c)

    # 2. Seamless 32px periodic sky-island vine body (y = 16..47) + trailing tendril (y = 48..62)
    for y in range(16, 63):
        phase = ((y - 16) % 32) * (2.0 * math.pi / 16.0)
        cx = 7 + int(round(math.sin(phase) * 1.4))

        if y >= 58:
            if y <= 60:
                put(cx, y, G_RGB[3] if y == 58 else S_RGB[1])
                put(cx + 1, y, S_RGB[0])
                put(cx + 2, y, V_RGB[1])
            else:
                put(cx, y, G_RGB[2] if y == 61 else G_RGB[0])
                put(cx + 1, y, V_RGB[1])
            continue

        # Braided warm woody-amber climbing vine stem + cool twilight cliff shadow
        twist = (y % 4 < 2)
        put(cx - 1, y, V_RGB[2])
        put(cx, y, G_RGB[2] if twist else B_RGB[1])
        put(cx + 1, y, B_RGB[1] if twist else B_RGB[0])
        put(cx + 2, y, V_RGB[1])

        # Sturdy climbing vine nodes every 8px (period-32 aligned!)
        py32 = (y - 16) % 32
        if py32 in (4, 5, 12, 13, 20, 21, 28, 29) and y < 56:
            is_top = (py32 % 8 == 4)
            put(cx - 1, y, G_RGB[3] if is_top else B_RGB[1])
            put(cx, y, G_RGB[4] if is_top else G_RGB[2])
            put(cx + 1, y, G_RGB[1] if is_top else B_RGB[0])
            put(cx + 2, y, V_RGB[1])

        # Alternating lush sunlit golden-amber & sky-sage leaf clusters every 8px (zero orphans!)
        if py32 in (1, 9, 17, 25) and y < 55:
            side = -1 if (py32 in (1, 17)) else 1
            is_gold_leaf = py32 in (1, 25)
            hi = G_RGB[5] if is_gold_leaf else S_RGB[2]
            mid = G_RGB[4] if is_gold_leaf else S_RGB[1]
            lo = G_RGB[2] if is_gold_leaf else S_RGB[1]
            sh = G_RGB[0] if is_gold_leaf else S_RGB[0]
            if side < 0:
                put(cx - 2, y - 1, hi)
                put(cx - 2, y, mid)
                put(cx - 3, y, mid)
                put(cx - 4, y + 1, lo)
                put(cx - 3, y + 1, lo)
                put(cx - 2, y + 1, sh)
                put(cx - 4, y + 2, sh)
                put(cx - 3, y + 2, V_RGB[1])
            else:
                put(cx + 2, y - 1, hi)
                put(cx + 2, y, mid)
                put(cx + 3, y, lo)
                put(cx + 3, y + 1, lo)
                put(cx + 4, y + 1, sh)
                put(cx + 2, y + 1, sh)
                put(cx + 4, y + 2, V_RGB[1])
                put(cx + 3, y + 2, V_RGB[1])

    return rgba


def render_bridge_piece() -> np.ndarray:
    """Render bridge.png (80x48 RGBA): gilded Zonai timber-and-ivory-stone sky bridge.

    Exact sheerPaint.ts coordinates:
      - x = 0..31:  Left sculpted ivory-and-gold Zonai obelisk bollards (x=6..11) + left transition
      - x = 32..47: Center 16px horizontally repeating gilded timber & ivory-stone span
      - x = 48..79: Right transition + right Zonai obelisk bollards (x=68..73)
      - y = 18..37: Walkable gilded timber-and-ivory-stone deck (20px tall)
    """
    W, H = 80, 48
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    def put(x: int, y: int, c: tuple[int, int, int]) -> None:
        if 0 <= x < W and 0 <= y < H:
            rgba[y, x, :3] = c
            rgba[y, x, 3] = 255

    def rail_y(x: int, base_y: float) -> int:
        # Smooth periodic sky-arch handrail over x=24..55 (16px period!), sweeping up to end obelisks!
        if x < 24:
            t = (24 - x) / 14.0
            return int(round(base_y - min(1.3, max(0.0, t)) * 3.0))
        elif x > 55:
            t = (x - 55) / 14.0
            return int(round(base_y - min(1.3, max(0.0, t)) * 3.0))
        else:
            return int(round(base_y - 0.50 * math.cos(2.0 * math.pi * (x - 32) / 16.0)))

    # 1. Back gilded-gold & ivory-stone handrail + carved balusters (y ~ 6..17)
    for x in range(10, 70):
        ry = rail_y(x, 8.8)
        put(x, ry - 1, G_RGB[5] if (x % 4 in (1, 2)) else G_RGB[4])
        put(x, ry, G_RGB[3])
        put(x, ry + 1, B_RGB[0])

        # Carved ivory-stone & gold balusters every 8px (periodic mod 16!)
        xm8 = x % 8
        if 14 <= x <= 65 and xm8 in (3, 4):
            for sy in range(ry + 2, 18):
                if sy == ry + 3 and xm8 == 3:
                    col = G_RGB[4]
                else:
                    col = R_RGB[5] if xm8 == 3 else R_RGB[3]
                put(x, sy, col)
            if xm8 == 4:
                for sy in range(ry + 2, 18):
                    put(x + 1, sy, V_RGB[2])

    # 2. Walkable gilded Zonai timber-and-ivory-stone deck (y = 18..37, x = 8..71)
    # Center x=32..47 has 4 timber slats of 4px each (4 * 4 = 16px exact repeat!) framed by ivory-stone curbs!
    for x in range(8, 72):
        xm4 = x % 4
        xm8 = x % 8
        xm16 = (x - 32) % 16
        is_seam8 = (xm8 == 0) and (14 <= x <= 66)

        for y in range(18, 38):
            gr = hash2((x // 2) % 8, y // 2, 8317)
            if y == 18:
                # Top sunlit pale alabaster curb rail
                col = R_RGB[6] if not is_seam8 else R_RGB[3]
            elif y == 19:
                col = R_RGB[4] if not is_seam8 else R_RGB[2]
            elif y in (20, 35):
                # Continuous gilded antique-gold inlay strip edging the timber walk planks!
                col = G_RGB[4] if (xm8 in (2, 3, 4, 5)) else G_RGB[2]
            elif y == 36:
                # Front pale alabaster curb rail
                col = R_RGB[5] if not is_seam8 else R_RGB[2]
            elif y == 37:
                col = R_RGB[2] if not is_seam8 else R_RGB[1]
            else:
                # Regal alternating carved pale ivory-stone cross-ribs (xm8 in 0,1) + warm gilded Zonai timber planks!
                if 26 <= y <= 29 and xm16 in (7, 8, 9):
                    # Center gilded-ivory Zonai diamond runner crest
                    if y in (27, 28) and xm16 == 8:
                        col = A_RGB[3] if y == 27 else A_RGB[2]
                    else:
                        col = R_RGB[6] if y == 26 else (G_RGB[4] if y <= 28 else G_RGB[2])
                elif xm8 == 0:
                    col = R_RGB[5] if (23 <= y <= 32) else R_RGB[4]
                elif xm8 == 1:
                    col = R_RGB[3] if (23 <= y <= 32) else R_RGB[2]
                elif xm8 == 5:
                    # Gentle timber seam between gilded Zonai cedar planks
                    col = G_RGB[0] if (23 <= y <= 32) else B_RGB[0]
                elif xm8 in (2, 6):
                    col = G_RGB[4] if (23 <= y <= 32 and gr > 0.38) else G_RGB[3]
                elif xm8 in (3, 7):
                    col = G_RGB[3] if (23 <= y <= 32 and gr > 0.34) else G_RGB[2]
                else:
                    col = G_RGB[2] if (23 <= y <= 32 and gr > 0.44) else G_RGB[1]
            put(x, y, col)

        # Carved alabaster & gilded under-deck arch fascia (y = 38..42, periodic mod 16!)
        arch_sag = int(round(1.6 + 1.4 * math.cos(2.0 * math.pi * (x - 32) / 16.0)))
        for dy in range(1, arch_sag + 2):
            uy = 37 + dy
            if uy >= H:
                break
            if dy == 1:
                col = R_RGB[1] if not is_seam8 else R_RGB[0]
            elif dy == arch_sag + 1:
                col = V_RGB[1]
            else:
                col = G_RGB[2] if (dy == 2 and xm16 in (0, 1, 15)) else V_RGB[3]
            put(x, uy, col)

    # 3. Foreground front gilded handrail & alabaster posts (y ~ 33..37)
    for x in range(10, 70):
        fy = rail_y(x, 34.0)
        put(x, fy - 1, G_RGB[5] if (x % 8 in (3, 4)) else G_RGB[4])
        put(x, fy, G_RGB[3])
        put(x, fy + 1, B_RGB[0])
        if 14 <= x <= 65 and (x % 8 in (3, 4)):
            for sy in range(fy + 2, 37):
                put(x, sy, R_RGB[5] if (x % 8 == 3) else R_RGB[3])

    # 4. Sculpted alabaster-and-gold Zonai obelisk bollards with sky-cyan crystal cores at both ends!
    for px0 in (6, 68):
        for py0, py1 in ((2, 20), (26, 45)):
            for y in range(py0, py1 + 1):
                rel = y - py0
                for dx in range(6):
                    x = px0 + dx
                    if rel == 0 and dx not in (2, 3):
                        continue
                    if rel == 1 and dx in (0, 5):
                        continue

                    if rel == 0:
                        col = G_RGB[5] if dx == 2 else G_RGB[4]
                    elif rel == 1:
                        col = G_RGB[4] if dx <= 2 else G_RGB[2]
                    elif rel in (3, 4, 5) and dx in (2, 3):
                        # Glowing sky-cyan Zonai crystal inset on each obelisk cap!
                        col = A_RGB[4] if (rel == 3 and dx == 2) else (A_RGB[3] if rel <= 4 else A_RGB[1])
                    elif rel in (8, 9) and 1 <= dx <= 4:
                        # Antique-gold Zonai collar band
                        col = G_RGB[4] if dx <= 2 else G_RGB[2]
                    elif y == py1:
                        col = V_RGB[1]
                    else:
                        if dx == 0:
                            col = V_RGB[2]
                        elif dx == 1:
                            col = R_RGB[6]
                        elif dx in (2, 3):
                            col = R_RGB[5] if dx == 2 else R_RGB[4]
                        elif dx == 4:
                            col = R_RGB[1]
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
    """Build a crisp 2x pixel-art contact sheet showcasing seamless 256px sky-island cliffs + all 19 pieces."""
    CW, CH = 980, 816
    sheet = Image.new("RGBA", (CW, CH), (20, 22, 40, 255))
    draw = ImageDraw.Draw(sheet)

    def paste_2x(arr: np.ndarray, x: int, y: int, label: str | None = None, checker: bool = True) -> None:
        h, w, _ = arr.shape
        w2, h2 = w * 2, h * 2
        if checker:
            chk = np.zeros((h2, w2, 4), dtype=np.uint8)
            yy, xx = np.indices((h2, w2))
            c_mask = ((xx // 8) + (yy // 8)) % 2 == 0
            chk[c_mask] = (40, 44, 68, 255)
            chk[~c_mask] = (28, 31, 52, 255)
            bg = Image.fromarray(chk, "RGBA")
            sheet.paste(bg, (x, y))
        im2 = Image.fromarray(arr, "RGBA").resize((w2, h2), Image.Resampling.NEAREST)
        sheet.paste(im2, (x, y), im2)
        draw.rectangle([x - 1, y - 1, x + w2, y + h2], outline=(91, 93, 112, 255), width=1)
        if label:
            draw.text((x, y - 13), label, fill=(242, 210, 99, 255))

    draw.text(
        (16, 10),
        "TotK Biome #7: GREAT SKY ISLAND - GOLDEN GRASS & ALABASTER ZONAI CLIFFS (sheer-sky) - 19-Piece Kit (2x)",
        fill=(252, 240, 168, 255),
    )

    # Palette swatch bar
    sx = 16
    for ramp_name, ramp in [("V", TWILIGHT), ("R", ALABASTER), ("G", GOLD_GRASS), ("A", SKY_WATER), ("B/S", SAGE_BRONZE)]:
        draw.text((sx, 28), ramp_name, fill=(213, 203, 184, 255))
        sx += 12 if len(ramp_name) == 1 else 22
        for c in ramp:
            rgb = hx(c)
            draw.rectangle([sx, 28, sx + 12, 40], fill=(*rgb, 255), outline=(20, 22, 40, 255))
            sx += 13
        sx += 10

    # Row 1: Seamless 256px Sky Island Cliff Wall + individual face-96-a, b, c
    pano_96 = np.concatenate(
        [pieces["face-96-a"], pieces["face-96-b"], pieces["face-96-c"], pieces["face-96-a"]], axis=1
    )
    paste_2x(pano_96, 16, 62, "Seamless 256px Great Sky Island Wall: [face-96-a | face-96-b | face-96-c | face-96-a]", checker=False)
    paste_2x(pieces["face-96-a"], 552, 62, "face-96-a", checker=False)
    paste_2x(pieces["face-96-b"], 692, 62, "face-96-b", checker=False)
    paste_2x(pieces["face-96-c"], 832, 62, "face-96-c", checker=False)

    # Row 2: face-48 seamless bluff + drop + falls (4-frame)
    pano_48 = np.concatenate([pieces["face-48-a"], pieces["face-48-b"], pieces["face-48-a"]], axis=1)
    paste_2x(pano_48, 16, 276, "Seamless 1-Tier Sky Bluff: [face-48-a | face-48-b | face-48-a]", checker=False)
    paste_2x(pieces["drop"], 418, 276, "drop (64x48)")
    paste_2x(pieces["falls"], 568, 276, "falls (192x64 - 4-frame heavenly sky waterfall)")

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

    # 1. face-96-a, face-96-b, face-96-c (64x96 opaque, mutually seamless)
    pieces["face-96-a"] = render_face_panel(
        64, 96, build_monoliths_96_a(),
        tuft_specs=[(20, 27, 7), (24, 49, 8)],
        variant=0, seed=7101,
    )
    pieces["face-96-b"] = render_face_panel(
        64, 96, build_monoliths_96_b(),
        tuft_specs=[(45, 28, 7), (33, 52, 8)],
        variant=1, seed=7211,
    )
    pieces["face-96-c"] = render_face_panel(
        64, 96, build_monoliths_96_c(),
        tuft_specs=[(21, 27, 7), (40, 54, 8), (18, 56, 6)],
        variant=2, seed=7321,
    )

    # 2. face-48-a, face-48-b (64x48 opaque, mutually seamless)
    pieces["face-48-a"] = render_face_panel(
        64, 48, build_monoliths_48_a(),
        tuft_specs=[(23, 27, 7)],
        variant=0, seed=7417,
    )
    pieces["face-48-b"] = render_face_panel(
        64, 48, build_monoliths_48_b(),
        tuft_specs=[(42, 28, 7)],
        variant=1, seed=7523,
    )

    # 3. lobe.png (64x96 RGBA) & lobe-96.png (64x128 RGBA) — strictly transparent top plateau cap!
    pieces["lobe"] = render_lobe_piece(H=96, rock_span=62, seed=7603)
    pieces["lobe-96"] = render_lobe_piece(H=128, rock_span=96, seed=7717)

    # 4. corner.png (64x96 RGBA), side.png (32x96 RGBA), rim.png (48x16 RGBA), drop.png (64x48 RGBA)
    pieces["corner"] = render_corner_piece(seed=7801)
    pieces["side"] = render_side_piece(pieces["face-96-a"], seed=7853)
    pieces["rim"] = render_rim_piece(seed=7901)
    pieces["drop"] = render_drop_piece(seed=7951)

    # 5. stairs-1.png (32x80 opaque) & stairs-2.png (32x160 opaque)
    pieces["stairs-1"] = render_sky_stairs(80, pieces["face-96-a"], seed=8011)
    pieces["stairs-2"] = render_sky_stairs(160, pieces["face-96-b"], seed=8053)

    # 6. falls.png (192x64 RGBA — 4-frame heavenly sky-cyan waterfall)
    pieces["falls"] = render_falls_piece(seed=8111)

    # 7. cave-upper.png (32x32 RGBA) & cave-lower.png (32x48 RGBA)
    cave_up, cave_lo = render_cave_pieces(seed=8171)
    pieces["cave-upper"] = cave_up
    pieces["cave-lower"] = cave_lo

    # 8. ladder.png (32x64 RGBA), vine.png (16x64 RGBA), bridge.png (80x48 RGBA)
    pieces["ladder"] = render_ladder_piece()
    pieces["vine"] = render_vine_piece()
    pieces["bridge"] = render_bridge_piece()

    # Save all 19 PNGs & verify strict Fable-DNA metrics
    print(f"=== Great Sky Island Sheer Cliff 19-Piece Kit Gate ({OUT_DIR.relative_to(ROOT)}) ===")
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

    # Save ramps.json (11-step dark-to-light alabaster rock ramp V + R)
    rock_ramp = TWILIGHT + ALABASTER
    ramps_doc = {
        "style": "sheer-sky",
        "rock": rock_ramp,
        "ramps": {
            "rock": rock_ramp,
            "dark": TWILIGHT,
            "alabaster": ALABASTER,
            "grass": GOLD_GRASS,
            "water": SKY_WATER,
            "sage_bronze": SAGE_BRONZE,
        },
    }
    ramps_path = BIOME_DIR / "ramps.json"
    ramps_path.write_text(json.dumps(ramps_doc, indent=2) + "\n", encoding="utf-8")
    print(f"  [SAVE] {ramps_path.relative_to(ROOT)} (rock={len(rock_ramp)} steps)")

    # Save 2x contact sheet
    sheet_path = OUT_DIR / "sky_kit_2x.png"
    build_contact_sheet_2x(pieces, sheet_path)
    print(f"  [SAVE] {sheet_path.relative_to(ROOT)}")

    if not all_ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
