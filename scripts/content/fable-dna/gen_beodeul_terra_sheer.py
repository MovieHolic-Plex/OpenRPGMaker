#!/usr/bin/env python3
"""100% Original Fable-DNA 64x96 Monumental Sheer Cliff 19-Piece Kit — Beodeul Sheer Biome #4:
Beodeul Terracotta & Red-Earth Bluffs (`sheer-beodeul-terra` / 버들항 적토·테라코타 황토 벼랑).

Authors all 19 sheer terrain PNGs from scratch in `tiledata/fable-dna-beodeul-terra/sheer/`,
plus `tiledata/fable-dna-beodeul-terra/ramps.json` and a 2x contact sheet
`tiledata/fable-dna-beodeul-terra/beodeul_terra_kit_2x.png`.

Strictly locked to the 27-color Beodeul Terra Fable-DNA palette:
  - pv = 0 (zero off-palette pixels)
  - av = 0 (strictly binary alpha 0 | 255)
  - #000000 = 0px (pure black forbidden)
  - Fable-DNA contrast & painterly smoothness (dark_pct 18..36%, adj_dl 8.5..20.0, wrap_dl <= 20.0)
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
BIOME_DIR = ROOT / "tiledata" / "fable-dna-beodeul-terra"
OUT_DIR = BIOME_DIR / "sheer"

# ---------------------------------------------------------------------------
# STRICT LOCKED BEODEUL TERRA FABLE-DNA PALETTE (27 colors, #000000 forbidden)
# ---------------------------------------------------------------------------
PLUM_SHADOW = [
    "#150e1c",  # V0 deepest plum-indigo undercut & chasm void (luma ~17.7)
    "#221629",  # V1 deep plum-indigo overhang cast shadow & crevice core (luma ~27.8)
    "#322136",  # V2 warm plum-umber fissure & bedding shadow (luma ~40.5)
    "#3e293c",  # V3 muted plum-mauve penumbra & deep earth shade (luma ~49.4)
]
TERRA_STRATA = [
    "#4b3231",  # R0 dark undercut red-earth clay & shaded terracotta base
    "#583b36",  # R1 grounded dark terracotta-umber flank
    "#67453d",  # R2 calm weathered red-earth sandstone body
    "#775145",  # R3 mid warm terracotta-ochre sedimentary stratum
    "#885e4e",  # R4 upper sandstone bevel & fracture edge
    "#9a6d59",  # R5 lit terracotta sandstone brow ledge
    "#ae7f67",  # R6 restrained weathered ochre crest highlight (zero pale glare)
]
TURF_HERB = [
    "#54311e",  # L0 deep russet-chestnut turf root & undercut loam
    "#733c23",  # L1 rich red-earth russet turf underside
    "#8e4f32",  # L2 warm terracotta-russet frontier sod & creeper stem
    "#a66838",  # L3 sun-warmed ochre-russet vineyard turf
    "#b88844",  # L4 golden-olive Mediterranean pasture herb & dry grass
    "#cfac62",  # L5 bright sunlit golden-green herb crown highlight
]
AZURE_BROOK = [
    "#1b4e68",  # W0 deep azure-teal brook pool edge & shadow streak
    "#2a7596",  # W1 clear sunlit Mediterranean brook teal trough
    "#48a3bf",  # W2 crisp azure-teal cascade body
    "#88d4e6",  # W3 sparkling aerated sky-azure ribbon
    "#dcf7fc",  # W4 bright sunlit white-azure foam crest & splash spray
]
CHESTNUT_TIMBER = [
    "#422a1e",  # T0 dark weathered chestnut timber & cellar beam shadow
    "#63402c",  # T1 shaded chestnut shoring post / stair riser
    "#87593d",  # T2 mid warm chestnut plank & braided hemp rope
    "#ac7854",  # T3 sunlit chestnut timber slat & rope strand
    "#cfa07a",  # T4 bright worn chestnut nosing & sunlit hemp rope highlight
]

ALL_HEX = PLUM_SHADOW + TERRA_STRATA + TURF_HERB + AZURE_BROOK + CHESTNUT_TIMBER


def hx(c: str) -> tuple[int, int, int]:
    c = c.lstrip("#")
    return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16))


V_RGB = [hx(c) for c in PLUM_SHADOW]
R_RGB = [hx(c) for c in TERRA_STRATA]
L_RGB = [hx(c) for c in TURF_HERB]
W_RGB = [hx(c) for c in AZURE_BROOK]
T_RGB = [hx(c) for c in CHESTNUT_TIMBER]
ROCK11_RGB = V_RGB + R_RGB  # 11-step dark-to-light Beodeul terracotta rock ramp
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
# TRUE HORIZONTAL / WAVY RED-SANDSTONE SEDIMENTARY STRATA MODEL (T1)
# ---------------------------------------------------------------------------
def _canonical_bed_bases(H: int) -> tuple[float, ...]:
    """Horizontal red-sandstone bedding-plane base Y coordinates (5..10px thick beds)."""
    if H >= 92:
        return (13.0, 20.2, 28.0, 35.4, 43.6, 51.0, 59.2, 66.6, 74.8, 82.2, 89.4)
    elif H >= 84:
        return (12.6, 19.8, 27.4, 34.8, 42.8, 50.2, 58.0, 65.4, 73.2, 80.2)
    elif H >= 76:
        return (8.8, 15.6, 23.0, 30.2, 37.8, 45.2, 52.8, 60.2, 67.8, 74.4)
    elif H >= 58:
        return (12.4, 19.6, 27.2, 34.6, 42.4, 49.8, 56.6)
    else:
        return (12.8, 20.0, 27.6, 35.0, 42.0)


def eval_horizontal_sandstone_beds(
    xf: float,
    W: int,
    H: int,
    variant: int,
    seed: int,
    periodic: bool = True,
) -> tuple[list[float], float, float]:
    """Evaluate continuous undulating horizontal sandstone bedding planes at column `xf`.

    Returns `(y_beds, var_mix, canyon_relief)`:
      - Shared phase & amplitude at `x < 14` & `x > 50` when `periodic=True` so `a|b` and `a|b|c`
        wrap seamlessly with `wrap_dl <= 3.0`.
      - Distinct interior canyon shelf undulations & gentle step-offsets across `16 <= x <= 48`.
    """
    base_ys = _canonical_bed_bases(H)
    t1 = 2.0 * math.pi * (xf + 0.5) / max(1.0, float(W))

    if periodic:
        d_seam = abs(wrap_dx(xf, -0.5, W))
        var_mix = smoothstep(7.0, 15.0, float(d_seam))
    else:
        var_mix = 1.0

    rel_s = 0.74 * math.cos(t1) + 0.36 * math.cos(2.0 * t1)
    rel_v = 0.90 * math.sin(t1 + variant * 2.05 + 0.35) + 0.46 * math.cos(2.0 * t1 + variant * 1.25 + 1.1)
    canyon_relief = (1.0 - var_mix) * rel_s + var_mix * rel_v

    y_beds: list[float] = []
    prev_y = 4.5
    for k, by in enumerate(base_ys):
        seam_sign = 1.0 if (k % 2 == 0) else -1.0
        seam_sign2 = 1.0 if ((k // 2) % 2 == 0) else -1.0
        w_s = (
            1.15 * seam_sign * math.cos(t1)
            + 0.65 * seam_sign2 * math.cos(2.0 * t1)
        )
        n_v = (
            value_noise_periodic_x(xf, k * 7.5 + 3.0, W, 12.8, 3.0, seed + 71)
            if periodic
            else value_noise_2d(xf, k * 7.5 + 3.0, 12.8, 3.0, seed + 71)
        )
        w_v = (
            1.55 * math.sin(t1 + k * 2.25 + variant * 1.95)
            + 0.80 * math.cos(3.0 * t1 + k * 1.40 + variant * 1.10)
            + (n_v - 0.5) * 1.70
        )
        # Subtle canyon shelf step-offset across this bed's interior vertical fracture
        fx_step = 19.0 + ((k * 11 + variant * 9 + 3) % 26)
        step_sign = 1.0 if ((k + variant) % 2 == 0) else -1.0
        step_off = step_sign * 0.85 * (smoothstep(fx_step - 1.5, fx_step + 1.5, xf) - 0.5)

        yk = by + (1.0 - var_mix) * w_s + var_mix * (w_v + step_off)
        yk = max(prev_y + 5.0, min(float(H - 2), yk))
        y_beds.append(yk)
        prev_y = yk

    return y_beds, var_mix, canyon_relief


def _bed_step_fractures(
    b_id: int,
    W: int,
    variant: int,
    periodic: bool,
) -> list[tuple[float, float, float]]:
    """Return 1-2 staggered vertical step-fractures `(fx, tilt, step_dir)` for sandstone bed `b_id`.

    Strictly staggered by +11px mod 26 between adjacent beds so vertical fractures NEVER align
    into blocks or rounded cobbles, and seam fractures are locked across all periodic variants!
    """
    if W <= 36:
        # Narrow 32px canvas (cave outer walls): 1 staggered fracture on left or right shoulder
        fx_c = 4.2 + ((b_id * 7 + 2) % 4) * 0.8 if (b_id % 2 == 0) else 25.4 + ((b_id * 5 + 1) % 4) * 0.8
        tilt_c = 0.15 if (b_id % 2 == 0) else -0.15
        sdir_c = 1.0 if (b_id % 2 == 0) else -1.0
        return [(fx_c, tilt_c, sdir_c)]

    fracs: list[tuple[float, float, float]] = []
    # Primary interior canyon step-fracture (strictly in 19..44, offset >=11px from adjacent beds!)
    fx1 = 19.0 + ((b_id * 11 + variant * 9 + 3) % 26)
    tilt1 = 0.17 if ((b_id + variant) % 2 == 0) else -0.17
    sdir1 = 1.0 if ((b_id + variant) % 3 != 0) else -1.0
    fracs.append((fx1, tilt1, sdir1))

    # Secondary staggered step-fracture on most beds (strictly offset >= 10px from fx1 and adjacent beds!)
    fx2 = 19.0 + ((b_id * 11 + variant * 9 + 16) % 26)
    if abs(fx2 - fx1) >= 9.5 and ((b_id + variant) % 3 != 0):
        fracs.append((fx2, -tilt1 * 0.9, -sdir1))
    if periodic and b_id % 2 == 1:
        # Shared seam-zone step-fracture (identical across variants a/b/c!)
        fx_s = 6.4 if ((b_id // 2) % 2 == 0) else 57.4
        fracs.append((fx_s, 0.14 if fx_s < 32 else -0.14, 1.0))
    elif not periodic and b_id % 2 == 0:
        fx_np = 9.5 + ((b_id * 7) % 7) if (fx1 > 31.0) else 48.0 + ((b_id * 5) % 8)
        fracs.append((fx_np, -tilt1, 1.0))

    return fracs


# ---------------------------------------------------------------------------
# WARM RUSSET-OCHRE & GOLDEN-GREEN HERB OVERHANGING TURF LIP (y = 0..7)
# ---------------------------------------------------------------------------
# Scalloped pastoral Beodeul turf & herb sod ledges: (x0, x1, max_depth, prio, herb_rich)
# Seam cluster (-10..13 / 54..77) is IDENTICAL across ALL variants A/B/C for zero-seam tiling!
TURF_CLUSTERS_A = [
    (-10, 13, 6.2, 2, 1),  # wide shared seam-spanning golden-herb & russet sod ledge
    (11, 26, 6.9, 2, 1),   # lush sunlit golden-green pasture herb overhang
    (23, 39, 5.8, 0, 0),   # warm russet-ochre vineyard loam brow
    (36, 56, 6.7, 1, 1),   # rounded Mediterranean herb & dry-grass sod
    (54, 77, 6.2, 2, 1),   # seam partner
]

TURF_CLUSTERS_B = [
    (-10, 13, 6.2, 2, 1),  # identical seam!
    (11, 23, 5.8, 0, 0),   # warm ochre-russet frontier sod
    (20, 39, 7.0, 2, 1),   # broad sunlit golden-green herb turf overhang
    (36, 56, 6.3, 1, 0),   # warm russet-ochre turf swell
    (54, 77, 6.2, 2, 1),   # identical seam!
]

TURF_CLUSTERS_C = [
    (-10, 13, 6.2, 2, 1),  # identical seam!
    (11, 27, 6.8, 2, 1),   # sweeping golden-herb & russet-ochre vineyard sod
    (24, 39, 5.7, 0, 0),   # tucked red-earth loam notch
    (36, 56, 6.9, 2, 1),   # lush golden-olive pasture overhang
    (54, 77, 6.2, 2, 1),   # identical seam!
]

# Plump rounded overhanging herb/turf tufts strictly inside interior columns (18 <= cx <= 45, away from seam!)
HERB_LOBES_96_A = [(20, 1, 5), (32, 0, 5), (43, 1, 5)]
HERB_LOBES_96_B = [(19, 0, 5), (29, 1, 6), (44, 1, 5)]
HERB_LOBES_96_C = [(21, 1, 5), (33, 0, 5), (43, 1, 5)]
HERB_LOBES_48_A = [(21, 1, 5), (42, 1, 5)]
HERB_LOBES_48_B = [(28, 1, 5), (44, 0, 4)]


def eval_terra_turf_lip(x: int, variant: int, max_lip: float = 7.0) -> tuple[int, float, int, int]:
    """Evaluate overhanging Beodeul russet-ochre & golden-herb turf depth (`y=0..6/7`) along x."""
    clusters = (
        TURF_CLUSTERS_A if variant == 0
        else (TURF_CLUSTERS_B if variant == 1 else TURF_CLUSTERS_C)
    )
    xm = x % 64
    xf = _periodic_seam_x(xm, 64)
    best_d = -1e9
    best_u = 0.5
    best_idx = 0
    best_herb = 1

    scale = max_lip / 7.0
    base_d = 4.4 * scale

    for idx, (x0, x1, depth, prio, herb_mode) in enumerate(clusters):
        d_scaled = min(max_lip, depth * scale)
        for xt in (xf, xf + 64.0, xf - 64.0):
            if x0 <= xt <= x1:
                u = (xt - x0) / max(1.0, float(x1 - x0))
                lobe = math.sin(max(0.0, min(1.0, u)) * math.pi) ** 0.58
                sub_scallop = 0.42 * math.sin(max(0.0, min(1.0, u)) * math.pi * 3.0)
                d = base_d + (d_scaled - base_d) * lobe + sub_scallop * scale + prio * 0.06
                if d > best_d:
                    best_d = d
                    best_u = u
                    best_idx = idx
                    best_herb = herb_mode

    lip_y = int(round(max(4.0, min(max_lip, best_d))))
    return lip_y, best_u, best_idx, best_herb


def pick_turf_tone(herb_mode: int, level: int) -> tuple[int, int, int]:
    """Map (herb_mode 1=golden-herb crown, 0=russet-ochre turf) & brightness 0..4 to L_RGB."""
    lvl = max(0, min(4, level))
    if herb_mode == 1:
        # Golden-green herb & warm ochre sod: L1 -> L2 -> L3 -> L4 -> L5
        return L_RGB[[1, 2, 3, 4, 5][lvl]]
    else:
        # Rich russet-ochre red-earth sod: L0 -> L1 -> L2 -> L3 -> L4
        return L_RGB[[0, 1, 2, 3, 4][lvl]]


def paint_hanging_herb_tuft(
    img: np.ndarray, cx: int, y_root: int, herb_mode: int, width: int, periodic: bool = True
) -> None:
    """Paint a plump rounded 2px-deep overhanging pasture herb & russet root cluster + plum-indigo undercut."""
    H, W, _ = img.shape
    half = width // 2
    for i, dx in enumerate(range(-half, width - half)):
        px = ((cx + dx) % W) if periodic else (cx + dx)
        if not (0 <= px < W):
            continue
        is_outer = (i == 0 or i == width - 1)
        is_sun = (i <= half)
        if 0 <= y_root < H - 4:
            img[y_root, px] = pick_turf_tone(herb_mode, 3 if (is_sun and not is_outer) else (2 if not is_outer else 1))
        if not is_outer and 0 <= y_root + 1 < H - 3:
            img[y_root + 1, px] = pick_turf_tone(herb_mode, 2 if is_sun else 1)
            if 1 < i < width - 2 and 0 <= y_root + 2 < H - 3:
                img[y_root + 2, px] = L_RGB[0] if not is_sun else L_RGB[1]
                if y_root + 3 < H - 2:
                    img[y_root + 3, px] = V_RGB[0]
                if y_root + 4 < H - 2:
                    img[y_root + 4, px] = V_RGB[1]
            else:
                if y_root + 2 < H - 2:
                    img[y_root + 2, px] = V_RGB[0]
                if y_root + 3 < H - 2:
                    img[y_root + 3, px] = V_RGB[1]
        elif is_outer and 0 <= y_root + 1 < H - 2:
            img[y_root + 1, px] = V_RGB[0]
            if y_root + 2 < H - 2:
                img[y_root + 2, px] = V_RGB[1]


def paint_terra_turf_lip(
    img: np.ndarray,
    variant: int,
    seed: int,
    lobes: list[tuple[int, int, int]],
    max_lip: float = 7.0,
) -> None:
    """Paint Beodeul warm russet-ochre & golden-herb turf overhanging lip (y=0..6) + 2-3px plum-indigo undercut."""
    H, W, _ = img.shape
    lips = [eval_terra_turf_lip(x, variant=variant, max_lip=max_lip) for x in range(W)]

    for x in range(W):
        lip_y, u, c_idx, herb_mode = lips[x]
        lip_rt = lips[(x + 1) % W][0]
        idx_rt = lips[(x + 1) % W][2]

        d_seam = min(x, W - 1 - x)
        s_seed = 4301 if d_seam < 13 else (seed + 307)
        xf = _periodic_seam_x(x, W)
        turf_wave = value_noise_periodic_x(
            xf, 1.8, 64, 9.5, 4.0, 4317 if d_seam < 13 else (seed + 419)
        )
        herb_dapple = value_noise_periodic_x(
            xf, 3.8, 64, 3.6, 2.4, 4329 if d_seam < 13 else (seed + 439)
        )
        tuft_cell = ((x + 1) // 2) % 32

        # Crisp 2-3px deep plum-indigo undercut shadow (#150e1c / #24172b / #36233a) beneath turf overhang!
        if lip_y + 1 < H:
            img[lip_y + 1, x] = V_RGB[0]
        if lip_y + 2 < H:
            img[lip_y + 2, x] = V_RGB[0] if (u > 0.35 or lip_y >= 6) else V_RGB[1]
        if lip_y + 3 < H:
            img[lip_y + 3, x] = V_RGB[1] if (u > 0.46 or lip_y >= 6) else V_RGB[2]

        for y in range(0, lip_y + 1):
            cl_n = hash2(tuft_cell, y // 2, s_seed)
            rel = y / max(1.0, float(lip_y))
            cusp_crease = (idx_rt != c_idx and u > 0.80 and y >= 2)
            puff_b = math.sin(u * math.pi * 3.0) * 0.14 + (herb_dapple - 0.5) * 0.32
            lit = (1.0 - u * 0.45) * 0.46 + (1.0 - rel) * 0.54 + (turf_wave - 0.5) * 0.24 + puff_b

            if y == 0:
                if herb_mode == 1 or lit > 0.68:
                    col = L_RGB[5] if lit > 0.56 else L_RGB[4]
                else:
                    col = L_RGB[4] if lit > 0.48 else L_RGB[3]
            elif y == 1:
                if lit > 0.64 and u < 0.70:
                    col = L_RGB[5]
                elif lit > 0.46:
                    col = pick_turf_tone(herb_mode, 4)
                else:
                    col = pick_turf_tone(herb_mode, 3)
            elif y == lip_y:
                # Deep russet-root & plum-shaded sod underside edge
                if u > 0.72 or lip_rt < lip_y or cusp_crease:
                    col = L_RGB[0] if cl_n > 0.38 else V_RGB[3]
                else:
                    col = L_RGB[0] if u > 0.45 else L_RGB[1]
            elif y == lip_y - 1:
                if cusp_crease or u > 0.80:
                    col = L_RGB[0]
                elif u < 0.52 and herb_dapple > 0.42:
                    col = pick_turf_tone(herb_mode, 2)
                else:
                    col = L_RGB[1] if u < 0.60 else L_RGB[0]
            else:
                # Warm ochre-russet sod & golden herb front face (y = 2 .. lip_y - 2)
                if cusp_crease:
                    col = L_RGB[1] if y == 2 else L_RGB[0]
                elif rel < 0.52:
                    col = pick_turf_tone(herb_mode, 4 if (u < 0.52 and lit > 0.52) else 3)
                else:
                    col = pick_turf_tone(herb_mode, 2 if lit > 0.42 else 1)

            img[y, x] = col

    # NOTE (T1): ZERO hanging ochre drip chips under the top turf lip!
    # y = lip_y + 1 .. lip_y + 3 stays a clean irregular dark plum-indigo overhang undercut above horizontal sandstone beds.


# ---------------------------------------------------------------------------
# CORE BEODEUL HORIZONTAL RED-SANDSTONE SEDIMENTARY STRATA SHADING ENGINE (T1)
# ---------------------------------------------------------------------------
def shade_terra_strata_pixel(
    x: int,
    y: int,
    W: int,
    H: int,
    y_beds: list[float],
    var_mix: float,
    canyon_relief: float,
    foot_start: float,
    foot_span: float,
    variant: int,
    seed: int,
    periodic: bool = True,
    global_bias: float = 0.0,
    overhang_y: float = 8.0,
) -> tuple[int, int, int]:
    """Compute locked 11-step (V0..V3 + R0..R6) horizontal/wavy red-sandstone strata color at (x, y).

    Each undulating 5..10px horizontal sandstone bed features:
      - 1-2px sunlit upper sandstone ledge (R5/R4, occasional R6 on sunlit west cuesta swells)
      - Warm terracotta body (R4/R3/R2/R1) with wide horizontal mineral grain streaks
      - 1-2px deep purple-ink bedding-plane crevice (V1/V0) under each bed's overhang
      - 1-2 staggered vertical step-fractures per bed, strictly offset between adjacent beds
      - Grounded R0 -> V3 -> V2 lower cliff foot (S1: never V0 luma 18 on y=H-1 so drop merges monotonically!)
    """
    xf = _periodic_seam_x(x, W) if periodic else float(x)

    if periodic:
        toe_s = foot_start + 1.3 * math.sin(2.0 * math.pi * xf / W * 2.0 + 0.5)
        toe_v = foot_start - 0.3 + 1.5 * math.cos(2.0 * math.pi * xf / W * 3.0 + seed * 0.1)
        toe_y = (1.0 - var_mix) * toe_s + var_mix * toe_v
    else:
        toe_y = foot_start + 1.3 * math.sin(xf * 0.22 + seed * 0.1)
    base_depth = max(0.0, (y - toe_y) / max(1.0, foot_span))

    # Locate which horizontal sandstone stratum contains `y`
    n_beds = len(y_beds)
    b_id = n_beds
    for k, yk in enumerate(y_beds):
        if y < yk:
            b_id = k
            break

    y_top = 0.0 if b_id == 0 else y_beds[b_id - 1]
    y_bot = float(H + 4) if b_id == n_beds else y_beds[b_id]
    dy_top = float(y) - y_top
    dy_bot = y_bot - float(y)
    bed_h = max(4.8, y_bot - y_top)

    # 1. Staggered vertical canyon step-fractures (1-2 per bed, strictly offset across adjacent beds!)
    fracture_edge_delta = 0.0
    if b_id >= 1 and y >= overhang_y + 1.0:
        for f_cx, f_tilt, step_dir in _bed_step_fractures(b_id, W, variant, periodic):
            fx_at_y = f_cx + (dy_top - bed_h * 0.5) * f_tilt
            d_fx = wrap_dx(xf, fx_at_y, W) if periodic else (xf - fx_at_y)
            adx = abs(d_fx)
            if adx < 0.72:
                return V_RGB[0] if (adx < 0.38 and y < H - 2) else V_RGB[1]
            elif adx < 1.95:
                # Sunlit west-facing step lip vs shaded recessed side across vertical joint
                side_s = 1.0 if (d_fx * step_dir > 0.0) else -1.0
                fracture_edge_delta += side_s * 0.78 * (1.0 - (adx - 0.72) / 1.23)

    # 2. Deep 1-2px purple-ink horizontal bedding-plane crevice (V0 / V1 / V2) at bottom of bed
    if b_id < n_beds:
        crev_h = 1.52 + 0.36 * max(0.0, -canyon_relief) + (0.24 if (b_id % 2 == 0) else 0.0)
        if dy_bot < crev_h:
            if dy_bot < 0.60 * crev_h:
                return V_RGB[0] if (y < H - 2 and (canyon_relief < 0.42 or dy_bot < 0.38 * crev_h)) else V_RGB[1]
            else:
                return V_RGB[1] if (canyon_relief < 0.25 or base_depth > 0.12 or (b_id % 2 == 0)) else V_RGB[2]

    # 3. Horizontal mineral grain streaks (calm continuous sedimentary bands, zero patchy mottling!)
    if periodic:
        hg_s = value_noise_periodic_x(xf, y * 1.15 + b_id * 3.1, W, 16.0, 1.80, 4157)
        hg_v = value_noise_periodic_x(xf, y * 1.15 + b_id * 3.1, W, 16.0, 1.80, seed + 107)
        mg_s = value_noise_periodic_x(xf + 11.0, y, W, 9.0, 2.20, 4193)
        mg_v = value_noise_periodic_x(xf + 11.0, y, W, 9.0, 2.20, seed + 163)
        h_grain = ((1.0 - var_mix) * hg_s + var_mix * hg_v - 0.5) * 0.52
        m_grain = ((1.0 - var_mix) * mg_s + var_mix * mg_v - 0.5) * 0.24
    else:
        h_grain = (value_noise_2d(xf, y * 1.15 + b_id * 3.1, 16.0, 1.80, seed + 107) - 0.5) * 0.52
        m_grain = (value_noise_2d(xf + 11.0, y, 9.0, 2.20, seed + 163) - 0.5) * 0.24

    # Top overhang penumbra under russet-herb lip (eliminates concentric bright ring under lobe/cliff rim!)
    lip_pen = 1.0 - smoothstep(overhang_y, overhang_y + 6.5, float(y))

    # Subtle sedimentary bed mineral warmth (unified dark red-earth mass, zero alternating light/dark stripes!)
    bed_mineral = ((b_id * 5 + 1) % 3 - 1) * 0.08
    lamina = math.sin(dy_top * 2.05 + b_id * 1.65) * 0.14

    # EasyRPG-style staggered rock-rib cleavage along horizontal sandstone beds
    stagger = ((b_id * 3) % 5) * 1.2566
    if periodic:
        rp_s = (2.0 * math.pi * xf / W) * 6.0 + 1.57 + stagger + math.sin(y * 0.25) * 0.45
        rp_v = (2.0 * math.pi * xf / W) * 6.0 + 1.57 + stagger + math.sin(y * 0.26 + seed * 0.07) * 0.70
        rib_s = (1.0 - var_mix) * math.sin(rp_s) + var_mix * math.sin(rp_v)
    else:
        rib_s = math.sin(xf * (2.0 * math.pi / 10.67) + 1.57 + stagger + math.sin(y * 0.25 + seed * 0.07) * 0.65)

    if rib_s < -0.60 and dy_top >= 1.6:
        rib_notch = -1.75
    elif rib_s < -0.18 and dy_top >= 1.4:
        rib_notch = 0.62
    else:
        rib_notch = -rib_s * 0.44

    # 4. Crisp 1-2px lit upper sandstone ledge + calm grounded terracotta-umber body
    rel_in_bed = min(1.0, max(0.0, dy_top / max(3.5, bed_h - 1.5)))
    body_shade = (
        2.32
        - rel_in_bed * 1.15
        + canyon_relief * 0.28
        + bed_mineral
        + lamina
        + h_grain * 1.35
        + m_grain * 1.45
        + rib_notch
        + fracture_edge_delta * 1.15
        + global_bias
    )

    if b_id >= 1 and dy_top < 1.85:
        ledge_t = 1.0 - (dy_top / 1.85)
        ledge_boost = (1.85 * ledge_t + 0.45) * (1.0 - lip_pen * 0.85)
        shade = body_shade + ledge_boost
    else:
        shade = body_shade

    if lip_pen > 0.0:
        shade -= lip_pen * (0.95 + 0.35 * max(0.0, -canyon_relief))

    # Slightly deeper terracotta/umber underside right above the next dark bedding crevice
    if b_id < n_beds and dy_bot < 2.55:
        shade -= (2.55 - dy_bot) * 0.62

    # 5. Grounded cliff foot (S1: smooth R0 -> V3 -> V2 transition so row H-1 ends around V2 luma ~40..44!)
    if base_depth > 0.0:
        t_foot = min(1.0, base_depth)
        foot_floor = 0.04 + 0.32 * max(0.0, 1.0 - t_foot * 1.15)
        shade = max(foot_floor if y >= H - 2 else -0.24, shade * (1.0 - t_foot * 0.75) - t_foot * 1.82)

    if shade < -0.82:
        return V_RGB[0]
    elif shade < -0.10:
        return V_RGB[1]
    elif shade < 0.36:
        return V_RGB[2]
    elif shade < 0.78:
        return V_RGB[3]
    else:
        ri = int(round(max(0.0, min(6.0, shade - 0.72))))
        return R_RGB[ri]


def render_face_panel(
    W: int,
    H: int,
    variant: int,
    seed: int,
) -> np.ndarray:
    """Render an opaque 64x96 or 64x48 horizontally seamless Beodeul red-sandstone strata bluff face."""
    rgba = np.zeros((H, W, 4), dtype=np.uint8)
    rgb = np.zeros((H, W, 3), dtype=np.uint8)

    foot_start = 86.0 if H == 96 else 38.8
    foot_span = 11.0 if H == 96 else 10.2

    for x in range(W):
        xf = _periodic_seam_x(x, W)
        y_beds, var_mix, canyon_relief = eval_horizontal_sandstone_beds(
            xf, W, H, variant=variant, seed=seed, periodic=True
        )
        for y in range(H):
            rgb[y, x] = shade_terra_strata_pixel(
                x, y, W, H, y_beds, var_mix, canyon_relief,
                foot_start=foot_start, foot_span=foot_span,
                variant=variant, seed=seed, periodic=True,
                overhang_y=8.0,
            )

    # Warm russet-ochre & golden-herb turf overhanging lip (y=0..6) + clean dark overhang undercut (ZERO ochre chips!)
    paint_terra_turf_lip(
        rgb, variant=variant, seed=seed, lobes=[], max_lip=6.8
    )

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
        return -0.76 * (t ** 1.05)


# ---------------------------------------------------------------------------
# LOBE (64x96 RGBA) & LOBE-96 (64x128 RGBA) — TRANSPARENT TOP PLATEAU CAP!
# ---------------------------------------------------------------------------
def render_lobe_piece(H: int, rock_span: int, seed: int) -> np.ndarray:
    """Render lobe.png (64x96, rock_span=62) or lobe-96.png (64x128, rock_span=96).

    CRITICAL ENGINE CONTRACT:
      - Exact silhouette alpha mask & transparent top cap (`arr[0:3,:,3] == 0`) so `sheerPaint.ts`
        `hasTransparentCap()` & `lobeEdge()` preserve the entire top lip!
      - Full unclipped `rock_span` rows (`e96[col] + 95 < 128` everywhere, reaching y=123 at center!)
        and `0.0` brightness bias across `x=16..38` so `lobeAt` blends into `face-48`/`face-96` invisibly!
      - True horizontal red-sandstone sedimentary strata matching `face-96` / `face-48`!
    """
    W = 64
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    rim_top: list[int] = []
    for x in range(W):
        nx = (x - 31.5) / 31.5
        arc = math.sqrt(max(0.0, 1.0 - nx * nx * 0.92))
        scallop = math.sin(x * 0.34 + 0.6) * 0.65
        ry = int(round(5.0 + 22.3 * arc + scallop))
        rim_top.append(max(4, min(28, ry)))

    S = rock_span
    lips = [eval_terra_turf_lip(x, variant=1, max_lip=6.2) for x in range(W)]

    for x in range(W):
        y0 = rim_top[x]
        nx = (x - 31.5) / 31.5
        y1 = min(H, y0 + rock_span)
        eff_span = y1 - y0
        if eff_span <= 8:
            continue

        turn_bias = _cylinder_turn_bias(x, W)
        raw_lip_y, u_lip, _, herb_mode = lips[x]
        lip_h = max(4, min(6, raw_lip_y - (1 if abs(nx) > 0.82 else 0)))

        y_beds, var_mix, canyon_relief = eval_horizontal_sandstone_beds(
            float(x), W, S, variant=1, seed=seed, periodic=False
        )

        for y in range(y0, y1):
            rel_y = min(S - 1, y - y0)
            from_bot = (y1 - 1) - y

            if rel_y < lip_h:
                cl = hash2(x // 2, rel_y, seed + 91)
                vy = rel_y / max(1.0, float(lip_h - 1))
                lit = (1.0 - vy) * 0.62 + (1.0 - max(0.0, u_lip - 0.25)) * 0.22 + turn_bias * 0.34 + (cl - 0.5) * 0.18
                if rel_y == lip_h - 1:
                    col = L_RGB[1] if (x < 30 and lit > 0.24) else L_RGB[0]
                elif rel_y == 0:
                    col = L_RGB[5] if (x < 18 and (herb_mode == 1 or lit > 0.56)) else (L_RGB[4] if x < 44 else L_RGB[2])
                elif rel_y == 1:
                    col = L_RGB[5] if (x < 16 and lit > 0.62) else (
                        pick_turf_tone(herb_mode, 4 if lit > 0.42 else 3) if x < 40 else L_RGB[2]
                    )
                else:
                    col = pick_turf_tone(herb_mode, 3 if (x < 28 and lit > 0.42) else (2 if x < 38 else 1))
            elif rel_y == lip_h:
                col = V_RGB[0]
            elif rel_y == lip_h + 1:
                col = V_RGB[0] if (x > 36 or lip_h >= 6) else V_RGB[1]
            elif rel_y == lip_h + 2:
                col = V_RGB[1] if x > 40 else V_RGB[2]
            else:
                col = shade_terra_strata_pixel(
                    x, rel_y, W, S, y_beds, var_mix, canyon_relief,
                    foot_start=max(float(lip_h + 6), float(eff_span - 9.5)),
                    foot_span=10.5,
                    variant=1, seed=seed, periodic=False,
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
# CORNER (64x96 RGBA) — 45° BEODEUL RED-SANDSTONE STRATA BLUFF CORNER
# ---------------------------------------------------------------------------
def render_corner_piece(seed: int = 505) -> np.ndarray:
    """Render corner.png (64x96 RGBA): 45° chamfered Beodeul horizontal red-sandstone strata ridge corner."""
    W, H = 64, 96
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    S = 86
    lips = [eval_terra_turf_lip(x, variant=2, max_lip=6.2) for x in range(W)]

    for x in range(W):
        dx_c = abs(x - 31.5)
        chamfer = max(0.0, dx_c - 5.5) * 0.46
        scallop = int(round(math.sin(x * 0.36 + 0.4) * 0.7))
        y_top = max(3, int(round(16.0 - chamfer)) + scallop)
        y_bot = min(H, int(round(95.0 - chamfer * 0.82)) + scallop)

        x_trim = 2 if (x in (0, 63) and hash2(x, 19, seed) > 0.35) else 0
        y0 = y_top + x_trim
        y1 = y_bot - x_trim
        eff_span = y1 - y0
        if eff_span <= 8:
            continue

        bias = _cylinder_turn_bias(x, W)
        raw_lip_y, u_lip, _, herb_mode = lips[x]
        lip_h = max(4, min(6, raw_lip_y - (1 if dx_c > 22 else 0)))

        y_beds, var_mix, canyon_relief = eval_horizontal_sandstone_beds(
            float(x), W, S, variant=2, seed=seed, periodic=False
        )

        for y in range(y0, y1):
            rel_y = min(S - 1, y - y0)
            from_bot = (y1 - 1) - y
            if rel_y < lip_h:
                cl = hash2(x // 2, rel_y, seed + 43)
                vy = rel_y / max(1.0, float(lip_h - 1))
                lit = (1.0 - vy) * 0.62 + (1.0 - max(0.0, u_lip - 0.25)) * 0.20 + bias * 0.34 + (cl - 0.5) * 0.18
                if rel_y == lip_h - 1:
                    col = L_RGB[1] if x < 31 else L_RGB[0]
                elif rel_y == 0:
                    col = L_RGB[5] if x < 24 else (L_RGB[4] if x < 43 else L_RGB[3])
                elif rel_y <= 2:
                    col = (L_RGB[4] if lit > 0.44 else L_RGB[3]) if x < 33 else (L_RGB[2] if lit > 0.24 else L_RGB[1])
                else:
                    col = pick_turf_tone(herb_mode, 3 if (x < 28 and lit > 0.42) else (2 if x < 36 else 1))
            elif rel_y == lip_h:
                col = V_RGB[0]
            elif rel_y == lip_h + 1:
                col = V_RGB[0] if x >= 35 else V_RGB[1]
            elif rel_y == lip_h + 2:
                col = V_RGB[1] if x >= 40 else V_RGB[2]
            else:
                col = shade_terra_strata_pixel(
                    x, rel_y, W, S, y_beds, var_mix, canyon_relief,
                    foot_start=max(float(lip_h + 6), float(eff_span - 9.5)),
                    foot_span=10.5,
                    variant=2, seed=seed, periodic=False,
                    global_bias=bias,
                    overhang_y=float(lip_h + 2),
                )
                if from_bot == 0 and col not in (V_RGB[0], V_RGB[1]):
                    col = V_RGB[1] if x >= 42 else V_RGB[2]
                elif from_bot == 1 and col not in (V_RGB[0], V_RGB[1], V_RGB[2]):
                    col = V_RGB[2] if x >= 40 else V_RGB[3]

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
    turf_index = {c: i for i, c in enumerate(L_RGB)}

    def shift_col(c: tuple[int, int, int], step: int) -> tuple[int, int, int]:
        if c in rock_index:
            return ROCK11_RGB[max(0, min(len(ROCK11_RGB) - 1, rock_index[c] + step))]
        if c in turf_index:
            t_step = 1 if step > 0 else (-1 if step < 0 else 0)
            return L_RGB[max(0, min(len(L_RGB) - 1, turf_index[c] + t_step))]
        return c

    for y in range(H):
        w_jut = 0 if (int(value_noise_2d(1.0, y, 4.0, 7.5, seed) * 10) >= 3) else 1
        e_jut = 0 if (int(value_noise_2d(29.0, y, 4.0, 7.5, seed + 31) * 10) >= 3) else 1

        # West sunlit terracotta flank (x = w_jut .. 15)
        for x in range(w_jut, 16):
            src_x = (x + 20) % 64
            base_c = tuple(int(v) for v in face_ref[y, src_x, :3])
            if x == w_jut:
                c = V_RGB[1] if y > 80 else (L_RGB[4] if y <= 6 else R_RGB[1])
            elif x == w_jut + 1 and 8 < y < 80:
                c = shift_col(base_c, +2)
            else:
                c = shift_col(base_c, +1)
            rgba[y, x, :3] = c
            rgba[y, x, 3] = 255

        # East shaded terracotta flank (x = 16 .. 31 - e_jut)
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
# RIM (48x16 RGBA) — 0..15 NORTH, 16..31 WEST, 32..47 EAST RUSSET-HERB RIM
# ---------------------------------------------------------------------------
def render_rim_piece(seed: int = 709) -> np.ndarray:
    """Render rim.png (48x16 RGBA): 0..15 north russet-herb rim, 16..31 west sunlit, 32..47 east shaded."""
    W, H = 48, 16
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    # 1) North russet-ochre & golden-herb rim (x=0..15, y=0 outer north edge fading inward)
    for x in range(16):
        wave = value_noise_periodic_x(x, 1.0, 16, 4.5, 4.0, seed)
        reach = 5 + int(round(wave * 2.2))
        for y in range(reach):
            if y == 0:
                col = L_RGB[1] if wave < 0.40 else L_RGB[2]
            elif y == 1:
                col = L_RGB[5] if wave > 0.42 else L_RGB[4]
            elif y == 2:
                col = L_RGB[4] if wave > 0.44 else L_RGB[3]
            elif y == 3:
                col = L_RGB[3] if ((x // 2) % 3 != 0) else L_RGB[2]
            else:
                col = L_RGB[2] if y == 4 else L_RGB[3]
            rgba[y, x, :3] = col
            rgba[y, x, 3] = 255

    # 2) West sunlit golden-herb & ochre rim (x=16..31, dx=0 outer west edge)
    for y in range(16):
        wave = value_noise_periodic_x(y, 2.0, 16, 4.5, 4.0, seed + 29)
        reach = 5 + int(round(wave * 2.2))
        for dx in range(reach):
            x = 16 + dx
            if dx == 0:
                col = L_RGB[2]
            elif dx == 1:
                col = L_RGB[5]
            elif dx == 2:
                col = L_RGB[5] if wave > 0.46 else L_RGB[4]
            elif dx == 3:
                col = L_RGB[3]
            else:
                col = L_RGB[3] if dx == 4 else L_RGB[2]
            rgba[y, x, :3] = col
            rgba[y, x, 3] = 255

    # 3) East shaded russet-terracotta rim (x=32..47, de=0 outer east edge)
    for y in range(16):
        wave = value_noise_periodic_x(y, 3.0, 16, 4.5, 4.0, seed + 59)
        reach = 5 + int(round(wave * 2.2))
        for de in range(reach):
            x = 47 - de
            if de == 0:
                col = V_RGB[3] if wave < 0.42 else L_RGB[0]
            elif de == 1:
                col = L_RGB[1] if wave > 0.40 else L_RGB[0]
            elif de == 2:
                col = L_RGB[2]
            elif de == 3:
                col = L_RGB[3] if wave > 0.48 else L_RGB[2]
            else:
                col = L_RGB[2]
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
# DROP (64x48 RGBA) — STRICT MONOTONIC SANDSTONE STRATA UNDERSIDE (S1 + S2)
# ---------------------------------------------------------------------------
def render_drop_piece(seed: int = 811) -> np.ndarray:
    """Render drop.png (64x48 RGBA):
      - `y = 30..47` is 100% transparent (`alpha = 0`) — ZERO `(63,29)` 1px spur and ZERO `sheerPaint.ts` `r>=32` speckle!
      - Strictly monotonic luma decay from `y=0` (`V2/V1`, mean luma <= 31, darker than `face-48` row `47` ~42!)
        down through `V1` (`y=5..15`) into `V0` (`y=16..28`) — ZERO sandwich-shelf luma bounce (`bounce == 0.0`)!
      - Asymmetric unequal fracture spacings (`x ~ 11.8, 35.6, 51.4`) + gentle horizontal sandstone strata streaks
        (ZERO polka-dot blobs!) and asymmetric gently undulating bottom outline (`y_end` in `21..28`, shallow `22` at `x=0/63`).
    """
    W, H = 64, 48
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    knots = [
        (0.0, 22.0),
        (8.0, 21.0),
        (16.5, 25.0),
        (24.0, 28.2),
        (31.5, 23.8),
        (38.0, 21.0),
        (46.5, 26.8),
        (55.5, 22.8),
        (64.0, 22.0),
    ]
    max_ys: list[int] = []
    for x in range(W):
        xf = float(x)
        ym_f = 22.0
        for i in range(len(knots) - 1):
            x0, y0 = knots[i]
            x1, y1 = knots[i + 1]
            if x0 <= xf <= x1:
                u = smoothstep(x0, x1, xf)
                ym_f = y0 * (1.0 - u) + y1 * u
                break
        max_ys.append(max(21, min(29, int(round(ym_f)))))
    max_ys[0] = 22
    max_ys[63] = 22

    # Asymmetric unequal sandstone step-fractures (widths ~24, 16, 24 — NOT 20/40/60!)
    cracks = [
        (11.8, 0.14),
        (35.6, -0.15),
        (51.4, 0.12),
    ]

    for x in range(W):
        max_y = max_ys[x]
        xf = _periodic_seam_x(x, W)
        t1 = 2.0 * math.pi * xf / 64.0
        grain_x = (value_noise_periodic_x(xf, 2.5, W, 14.0, 4.0, seed + 17) - 0.5) * 0.24
        # Uneven horizontal sandstone bedding plane shadows (dark-only so row luma never bounces up!)
        bed1_y = 5.4 + 0.85 * math.sin(t1 + 0.6)
        bed2_y = 11.8 + 0.90 * math.cos(t1 - 0.5)

        for y in range(max_y):
            min_cd = 99.0
            for cx0, sl in cracks:
                cd = abs(wrap_dx(xf, cx0 + y * sl, W))
                if cd < min_cd:
                    min_cd = cd

            belly = min(1.0, min_cd / 6.5)
            crack_pen = 0.72 if min_cd < 1.05 else (0.32 if min_cd < 2.0 else 0.0)
            # Cumulative undulating horizontal sandstone bedding step darkening (strictly monotonic in y!)
            strata_step = (
                0.22 * smoothstep(bed1_y - 0.6, bed1_y + 0.6, float(y))
                + 0.24 * smoothstep(bed2_y - 0.6, bed2_y + 0.6, float(y))
            )

            val = 1.04 + belly * 0.34 + grain_x - (y / 16.0) * 1.10 - crack_pen - strata_step

            dist_tip = max_y - 1 - y
            if dist_tip <= 2 or y >= 15:
                col = V_RGB[0]
            elif y == 0 and x == 22:
                col = V_RGB[3]  # 1 subtle top pixel keeps cols=4 while row-0 mean luma stays <= 31!
            elif val > 1.24 and y <= 3:
                col = V_RGB[2]
            elif val > 0.52 and y <= 14 and dist_tip >= 4:
                col = V_RGB[1]
            else:
                col = V_RGB[0]

            rgba[y, x, :3] = col
            rgba[y, x, 3] = 255

    _cleanup_binary_alpha(rgba, y_start=18)
    rgba[30:, :, :] = 0  # y=30..47 strictly 100% transparent!
    return rgba


# ---------------------------------------------------------------------------
# STAIRS-1 (32x80 OPAQUE) & STAIRS-2 (32x160 OPAQUE) — CUT SANDSTONE STEPS
# ---------------------------------------------------------------------------
def render_terra_stairs(H: int, face_ref: np.ndarray, seed: int = 907) -> np.ndarray:
    """Render stairs-1.png (32x80 opaque) or stairs-2.png (32x160 opaque).

    Pastoral Beodeul cut earth-sandstone steps framed by sandstone & chestnut-timber retaining curbs:
      - Clean natural cut-sandstone landing tread on `stairs-2` (`y=75..84`) with ZERO `"IIII"` / plaque / frame!
      - Clean sunlit bottom stone step (`y=H-5..H-2`) + crisp 1px dark contact shadow (`y=H-1`)
        with ZERO black trench at the foot!
    """
    W = 32
    rgba = np.zeros((H, W, 4), dtype=np.uint8)
    rgb = np.zeros((H, W, 3), dtype=np.uint8)

    # 1. Outer red-earth cliff shoulders from upper/mid sunlit face_ref (avoiding dark cliff foot!)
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

    # 2. Cut sandstone & chestnut-timber stepped retaining curbs (x=5..7, x=24..26) — clean stone to y=H-2!
    for y in range(5, H):
        if y == H - 1:
            for bx in (4, 5, 6, 7, 24, 25, 26, 27):
                rgb[y, bx] = V_RGB[1]
            continue

        tier_mod = (y - 5) % 16
        post_idx = (y - 5) // 16

        jut_l = 1 if (19 <= (y % 48) <= 29 and y < H - 6) else 0
        jut_r = 1 if (31 <= (y % 48) <= 41 and y < H - 6) else 0
        rgb[y, 4 + jut_l] = V_RGB[1]
        rgb[y, 27 - jut_r] = V_RGB[1]

        for bx in (5, 6, 7):
            if bx <= 4 + jut_l:
                continue
            if tier_mod == 0:
                col = V_RGB[2] if bx != 6 else R_RGB[1]
            elif tier_mod == 1 and y < H - 12:
                col = R_RGB[6] if bx == 5 else (R_RGB[5] if bx == 6 else R_RGB[3])
            elif tier_mod == 2 and y < H - 12:
                col = R_RGB[5] if bx == 5 else (R_RGB[4] if bx == 6 else R_RGB[2])
            elif tier_mod in (5, 6) and y < H - 10:
                col = T_RGB[4] if (tier_mod == 5 and bx == 5) else (T_RGB[2] if bx <= 6 else T_RGB[0])
            else:
                col = R_RGB[4] if bx == 5 else (R_RGB[3] if bx == 6 else R_RGB[1])
            rgb[y, bx] = col

        for bx in (24, 25, 26):
            if bx >= 27 - jut_r:
                continue
            if tier_mod == 0:
                col = V_RGB[2] if bx != 24 else R_RGB[0]
            elif tier_mod == 1 and y < H - 12:
                col = R_RGB[5] if bx == 24 else (R_RGB[4] if bx == 25 else R_RGB[2])
            elif tier_mod == 2 and y < H - 12:
                col = R_RGB[4] if bx == 24 else (R_RGB[3] if bx == 25 else R_RGB[1])
            elif tier_mod in (5, 6) and y < H - 10:
                col = T_RGB[3] if (tier_mod == 5 and bx == 24) else (T_RGB[1] if bx <= 25 else T_RGB[0])
            else:
                col = R_RGB[3] if bx == 24 else (R_RGB[2] if bx == 25 else R_RGB[1])
            rgb[y, bx] = col

    # 3. Top golden-herb & cut-sandstone threshold landing (y = 0..9, x = 5..26, ending with 1px nosing shadow at y=9)
    for y in range(0, 10):
        for x in range(5, 27):
            if x in (5, 26) and y <= 3:
                rgb[y, x] = L_RGB[4] if y <= 1 else L_RGB[2]
                continue
            if x in (6, 7, 24, 25):
                if y == 0:
                    rgb[y, x] = L_RGB[5] if x in (6, 24) else L_RGB[3]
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

            gr = hash2(x // 2, y, seed + 31)
            if y <= 1:
                if x in (8, 9, 22, 23):
                    col = L_RGB[4] if y == 0 else L_RGB[2]
                else:
                    col = R_RGB[6] if (10 <= x <= 21 and gr > 0.40) else R_RGB[5]
            elif y <= 5:
                if x == 16 and y in (3, 4, 5):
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

    # 4. Cut sun-baked earth-sandstone steps (y = 10..H-1, x = 8..23, exact 5px per step!)
    step_h = 5
    for y in range(10, H):
        # Clean natural cut-sandstone mid-landing on stairs-2 (y = 75..84, ZERO "IIII" cobble stripes or plaque!)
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
                        col = R_RGB[5] if (dx_c <= 5.5 and gr > 0.34) else R_RGB[4]
                elif ly <= 6:
                    if x in (8, 23):
                        col = R_RGB[2]
                    elif is_joint:
                        col = R_RGB[2]
                    else:
                        col = R_RGB[4] if (dx_c <= 5.5 and gr > 0.32) else R_RGB[3]
                elif ly == 7:
                    col = R_RGB[5] if 10 <= x <= 21 else R_RGB[4]
                elif ly == 8:
                    col = R_RGB[1] if 9 <= x <= 22 else R_RGB[0]
                else:
                    col = V_RGB[1]
                rgb[y, x] = col
            continue

        # Clean sunlit bottom sandstone step (y = H-5 .. H-2) + crisp 1px dark contact shadow (y = H-1)
        if y >= H - 5:
            by = y - (H - 5)  # 0..4
            for x in range(8, 24):
                dx_c = abs(x - 15.5)
                gr = hash2(x // 2, by + 71, seed + 131)
                if by == 0:
                    col = R_RGB[3] if x == 8 else (R_RGB[6] if dx_c <= 5.6 else R_RGB[5])
                elif by == 1:
                    col = R_RGB[2] if x == 8 else (R_RGB[5] if (dx_c <= 5.6 and gr > 0.35) else R_RGB[4])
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
        has_joint = (step_idx % 2 == 0)
        joint_x = 12 + ((step_idx * 5) % 7)
        herb_on = (step_idx % 5 == 1) and (y < H - 15)

        for x in range(8, 24):
            dx_c = abs(x - 15.5)
            gr = hash2(x // 2, step_idx * 7 + ry, seed + 103)

            if herb_on and x in (8, 9) and ry <= 1:
                col = L_RGB[4] if ry == 0 else L_RGB[2]
            elif ry == 0:
                if x == 8:
                    col = R_RGB[3]
                elif has_joint and x == joint_x:
                    col = R_RGB[3]
                elif dx_c <= 5.6:
                    col = R_RGB[6] if gr > 0.28 else R_RGB[5]
                else:
                    col = R_RGB[5] if gr > 0.42 else R_RGB[4]
            elif ry == 1:
                if x == 8:
                    col = R_RGB[2]
                elif has_joint and x == joint_x:
                    col = R_RGB[2]
                elif dx_c <= 5.6:
                    col = R_RGB[5] if gr > 0.40 else R_RGB[4]
                else:
                    col = R_RGB[3]
            elif ry == 2:
                if x in (8, 23):
                    col = R_RGB[1]
                elif has_joint and x == joint_x:
                    col = R_RGB[2]
                else:
                    col = R_RGB[4] if (dx_c <= 4.8 and gr > 0.44) else R_RGB[3]
            elif ry == 3:
                col = R_RGB[0] if x in (8, 23) else R_RGB[1]
            else:
                col = V_RGB[1] if (x <= 9 or x == 23 or gr < 0.48) else V_RGB[2]

            rgb[y, x] = col

    rgba[:, :, :3] = rgb
    rgba[:, :, 3] = 255
    return rgba


# ---------------------------------------------------------------------------
# FALLS (192x64 RGBA) — 4-FRAME SUNLIT AZURE-TEAL BROOK WATERFALL
# ---------------------------------------------------------------------------
def render_falls_piece(seed: int = 1009) -> np.ndarray:
    """Render falls.png (192x64 RGBA): 4-frame clear sunlit azure-teal Beodeul brook cascade.

    Contract:
      - x_local = 7..40: clear sunlit brook crest y=0..15, seamless 32px cascade y=16..47
      - wide billowing white-azure splash foam y=48..63 across x_local = 1..46
        (overhanging the shaft by 6px on both left c=1..6 and right c=41..46!)
    """
    W, H = 192, 64
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    for frame in range(4):
        ox = frame * 48
        phase_y = frame * 8  # exact 8px shift per frame over 32px vertical repeat

        for lx in range(48):
            x = ox + lx

            # 1) Brook spill lip (y = 0..15, x_local = 7..40)
            if 7 <= lx <= 40:
                u = (lx - 7) / 33.0
                lip_curve = int(round(1.8 + 1.4 * math.sin(u * math.pi) + 0.5 * math.cos(lx * 0.6)))
                edge_l = lx - 7
                edge_r = 40 - lx

                for y in range(lip_curve, 16):
                    py_crest = (y - 16 - phase_y) % 32
                    s_col = value_noise_periodic_x(py_crest, lx * 1.4, 32, 5.5, 2.4, seed + 11)
                    rip = math.sin(y * 0.85 - frame * math.pi * 0.5 + math.sin(lx * 0.5) * 0.8)

                    if y < lip_curve + 2:
                        col = W_RGB[0] if (edge_l < 2 or edge_r < 3) else W_RGB[1]
                    elif y < 8:
                        if edge_r == 0:
                            col = W_RGB[0]
                        elif edge_r <= 2:
                            col = W_RGB[1]
                        elif rip > 0.30 and s_col > 0.55:
                            col = W_RGB[4]
                        elif rip > 0.08 or s_col > 0.44:
                            col = W_RGB[3]
                        else:
                            col = W_RGB[2] if s_col > 0.30 else W_RGB[1]
                    else:
                        if edge_r == 0:
                            col = W_RGB[0]
                        elif edge_r <= 2:
                            col = W_RGB[2] if s_col > 0.50 else W_RGB[1]
                        elif edge_l == 0:
                            col = W_RGB[3]
                        elif s_col > 0.52 or (8 <= y <= 12 and rip > 0.08):
                            col = W_RGB[4]
                        elif s_col > 0.32 or rip > -0.18:
                            col = W_RGB[3]
                        else:
                            col = W_RGB[2] if s_col > 0.20 else W_RGB[1]

                    rgba[y, x, :3] = col
                    rgba[y, x, 3] = 255

            # 2) Clear sunlit azure-teal cascade body (y = 16..47, x_local = 7..40, seamless 32px period!)
            if 7 <= lx <= 40:
                edge_l = lx - 7
                edge_r = 40 - lx
                for y in range(16, 48):
                    py = (y - 16 - phase_y) % 32
                    s1 = value_noise_periodic_x(py, lx * 1.4, 32, 5.5, 2.4, seed + 11)
                    s2 = value_noise_periodic_x(py, lx * 0.8 + 7.0, 32, 10.5, 3.5, seed + 29)
                    flow = s1 * 0.62 + s2 * 0.38

                    if edge_r == 0:
                        col = W_RGB[0]
                    elif edge_r <= 2:
                        col = W_RGB[1] if flow > 0.45 else W_RGB[0]
                    elif edge_l == 0:
                        col = W_RGB[3] if flow > 0.42 else W_RGB[2]
                    else:
                        if flow > 0.69:
                            col = W_RGB[4]
                        elif flow > 0.52:
                            col = W_RGB[3]
                        elif flow > 0.34:
                            col = W_RGB[2]
                        elif flow > 0.20:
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
                    wing_d = (7 - lx) if lx < 7 else (lx - 40)  # 1..6
                    wt = (wing_d - 1.0) / 5.0
                    y_min = int(round(49.2 + 4.2 * (wt ** 1.15) - 0.6 * puff_wave * (1.0 - wt * 0.5)))
                    y_max = int(round(61.2 - 3.0 * (wt ** 1.10) + 0.8 * puff_wave * (1.0 - wt * 0.4)))

                y_min = max(48, y_min)
                y_max = min(64, max(y_min + 3, y_max))

                for y in range(y_min, y_max):
                    span = max(1.0, float(y_max - 1 - y_min))
                    dy_sp = (y - y_min) / span
                    bub = value_noise_2d(lx + frame * 3.2, y + frame * 1.4, 3.0, 2.4, seed + 71)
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
# CAVE-UPPER (32x32 RGBA) & CAVE-LOWER (32x48 RGBA) — NATURAL STRATA CAVE (S3 + T1)
# ---------------------------------------------------------------------------
def render_cave_pieces(seed: int = 1103) -> tuple[np.ndarray, np.ndarray]:
    """Render cave-upper.png (32x32 RGBA) & cave-lower.png (32x48 RGBA) on a single unified 32x80 canvas!

    Guarantees (S3 + T1):
      - NO bottom stone sill: dark cave mouth floor stays open cavern void (`V0/V1`) all the way down to `y=47` (`yf=79`)!
      - NO dark outer 1-2px rectangle border on `x=0..1` or `x=30..31`: outer columns `x=0..7` & `x=24..31` render
        the exact same horizontal red-sandstone strata tones (`R4/R3/R2/R1/V3`) right to the tile edges (`yf>=15`),
        with `alpha=0` above the irregular craggy sandstone arch top (`yf=0..14`) so cliff stamping is frameless!
      - Asymmetric uneven craggy sandstone ledge jambs (`x_left` in `8.2..11.8`, `x_right` in `20.2..23.8`)
        and 4 curved organic cavern depth zones (`V3 -> V2 -> V1 -> V0`) with horizontal bedding lines (ZERO blobs!).
    """
    W, H_FULL = 32, 80
    full = np.zeros((H_FULL, W, 4), dtype=np.uint8)

    col_beds = [
        eval_horizontal_sandstone_beds(float(x), W, H_FULL, variant=1, seed=seed + 31, periodic=False)
        for x in range(W)
    ]

    arch_top_ys: list[int] = []
    for x in range(W):
        nx = (x - 15.5) / 16.0
        arch_curve = 3.2 + 11.4 * (nx * nx)
        jag = (value_noise_2d(x, 6.0, 3.2, 3.2, seed + 7) - 0.5) * 2.2 + 0.7 * math.sin(x * 0.65 + 0.4)
        arch_top_ys.append(max(2, min(15, int(round(arch_curve + jag)))))

    for yf in range(H_FULL):
        # Asymmetric horizontal sandstone beds jutting 2..4px into left & right cave jambs!
        bed_step_l = 1.05 * math.sin(yf * 0.82 + 0.7)
        bed_step_r = 1.05 * math.sin(yf * 0.78 + 2.5)
        bulge_l = (
            1.15 * math.sin(yf * 0.19 + 0.4)
            + 0.65 * bed_step_l
            + (value_noise_2d(6.5, yf, 3.6, 4.2, seed + 53) - 0.5) * 1.7
        )
        bulge_r = (
            1.15 * math.sin(yf * 0.17 + 2.3)
            + 0.65 * bed_step_r
            + (value_noise_2d(24.5, yf, 3.6, 4.2, seed + 89) - 0.5) * 1.7
        )
        x_left_wall = 9.8 + max(-1.6, min(2.0, bulge_l))    # varies ~8.2 .. 11.8
        x_right_wall = 22.0 + max(-2.0, min(1.8, bulge_r))  # varies ~20.0 .. 23.8

        for x in range(W):
            if yf < arch_top_ys[x]:
                continue  # transparent above craggy sandstone arch top (`yf <= 14` on outer corners)

            is_right = x >= 16
            gr = value_noise_2d(x, yf, 4.2, 2.2, seed + 17)

            xc = (x - 15.7) / 8.0
            ceil_jag = (
                0.95 * math.sin(x * 0.62 + 0.8)
                + (value_noise_2d(x, 18.0, 3.0, 3.0, seed + 113) - 0.5) * 2.0
            )
            if abs(xc) < 1.16:
                y_ceil = 15.4 + 11.6 * (1.0 - math.sqrt(max(0.0, 1.0 - min(1.0, xc * xc)))) + ceil_jag * 0.80
            else:
                y_ceil = 31.0

            # NO bottom stone sill: open cavern void all the way down to yf = 79!
            in_opening = (
                (yf >= y_ceil)
                and (x >= x_left_wall)
                and (x <= x_right_wall)
            )

            if in_opening:
                d_l = max(0.05, x - x_left_wall)
                d_r = max(0.05, x_right_wall - x)
                d_c = max(0.05, (yf - y_ceil) * 0.68)

                inv_d2 = (
                    (1.0 / ((d_l + 0.85) ** 2))
                    + (1.0 / ((d_r + 0.85) ** 2))
                    + (1.0 / ((d_c + 0.85) ** 2))
                )
                d_vault = (1.0 / math.sqrt(inv_d2)) - 0.50
                wall_wave = (value_noise_2d(x * 0.85, yf * 0.80, 4.8, 4.4, seed + 151) - 0.5) * 1.40
                sun_reach = max(0.0, (16.5 - x) * 0.16 + max(0.0, 44.0 - yf) * 0.03)
                d_eff = d_vault + wall_wave - sun_reach

                # Faint horizontal red-sandstone bedding lines inside receding cavern walls (ZERO polka-dot blobs!)
                fiss1 = abs((yf - 31.5) - math.sin(x * 0.35) * 0.8)
                fiss2 = abs((yf - 54.0) - math.cos(x * 0.32 + 0.6) * 0.8)

                if d_eff < 0.95:
                    col = V_RGB[3] if (not is_right and yf < 72 and d_l <= d_r + 1.4) else V_RGB[2]
                elif d_eff < 2.05:
                    col = V_RGB[1] if (fiss1 < 0.60 and 27 <= yf <= 35) else V_RGB[2]
                elif d_eff < 3.45:
                    if (fiss1 < 0.65 and 27 <= yf <= 36) or (fiss2 < 0.65 and 50 <= yf <= 58):
                        col = V_RGB[0]
                    else:
                        col = V_RGB[1]
                else:
                    col = V_RGB[0]
            else:
                y_beds, var_mix, canyon_relief = col_beds[x]
                col = shade_terra_strata_pixel(
                    x, yf, W, H_FULL, y_beds, var_mix, canyon_relief,
                    foot_start=72.5, foot_span=10.5,
                    variant=1, seed=seed + 31, periodic=False,
                    global_bias=(0.12 if not is_right else -0.14),
                    overhang_y=2.0,
                )
                # Sunlit top arch sandstone brow & craggy inner jamb edges (NO outer border at x=0/31!)
                if yf == arch_top_ys[x] and 3 <= x <= 28:
                    col = R_RGB[5] if not is_right else R_RGB[3]
                else:
                    near_mouth_l = (x < x_left_wall) and (x_left_wall - x <= 1.5) and (yf >= y_ceil - 1.0)
                    near_mouth_r = (x > x_right_wall) and (x - x_right_wall <= 1.5) and (yf >= y_ceil - 1.0)
                    near_arch = (yf < y_ceil) and (y_ceil - yf <= 1.6) and (x_left_wall - 1.0 <= x <= x_right_wall + 1.0)
                    if near_arch and col not in (V_RGB[0], V_RGB[1]):
                        col = V_RGB[1] if is_right else V_RGB[2]
                    elif near_mouth_l and col not in (V_RGB[0], V_RGB[1], V_RGB[2]) and yf < 74:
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
    """Render ladder.png (32x64 RGBA): warm chestnut timber & braided hemp-rope ladder."""
    W, H = 32, 64
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    def put(x: int, y: int, c: tuple[int, int, int]) -> None:
        if 0 <= x < W and 0 <= y < H:
            rgba[y, x, :3] = c
            rgba[y, x, 3] = 255

    # 1. Top plateau chestnut mooring pegs & hemp-rope hooks (y = 5..15)
    for rx0 in (8, 21):
        put(rx0, 5, T_RGB[4])
        put(rx0 + 1, 5, T_RGB[3])
        put(rx0 + 2, 5, T_RGB[1])
        for y in range(6, 10):
            put(rx0, y, T_RGB[3] if y == 6 else T_RGB[2])
            put(rx0 + 1, y, T_RGB[2] if y <= 7 else T_RGB[1])
            put(rx0 + 2, y, T_RGB[0])
            put(rx0 + 3, y, V_RGB[1])
        for y in range(10, 16):
            put(rx0, y, R_RGB[5] if y in (10, 11) else T_RGB[3])
            put(rx0 + 1, y, T_RGB[4] if y in (10, 11) else T_RGB[2])
            put(rx0 + 2, y, T_RGB[1])
            put(rx0 + 3, y, V_RGB[1])

    # Small golden-herb tuft beside left stake
    put(7, 6, L_RGB[5])
    put(6, 7, L_RGB[4])
    put(7, 7, L_RGB[2])

    # 2. Vertical chestnut timber side rails & cliff drop-shadow (y = 16..61)
    for y in range(16, 62):
        for rx0 in (8, 21):
            if y == 61:
                put(rx0, y, V_RGB[1])
                put(rx0 + 1, y, V_RGB[0])
                put(rx0 + 2, y, V_RGB[0])
                continue
            gr = hash2(rx0, y // 3, 4501)
            put(rx0 - 1, y, V_RGB[1])
            put(rx0, y, T_RGB[4] if gr > 0.42 else T_RGB[3])
            put(rx0 + 1, y, T_RGB[2] if gr > 0.35 else T_RGB[1])
            put(rx0 + 2, y, T_RGB[0])
            put(rx0 + 3, y, V_RGB[0] if y > 52 else V_RGB[1])

    # 3. Hemp-lashed chestnut rungs every 8px (18, 26, 34, 42 [exact 32px period!], plus 50, 58)
    for ry0 in (18, 26, 34, 42, 50, 58):
        for x in range(7, 25):
            if x in (7, 8, 9, 10, 21, 22, 23, 24):
                if x in (8, 9, 21, 22):
                    put(x, ry0 - 1, R_RGB[5] if x in (8, 21) else T_RGB[3])
                    put(x, ry0, R_RGB[6] if x in (8, 21) else R_RGB[5])
                    put(x, ry0 + 1, T_RGB[2])
                    put(x, ry0 + 2, T_RGB[0])
                elif x in (7, 24):
                    put(x, ry0, T_RGB[2] if x == 7 else T_RGB[0])
                    put(x, ry0 + 1, V_RGB[1])
            else:
                wear = 1 if (14 <= x <= 17) else 0
                put(x, ry0 - 1, V_RGB[2])
                put(x, ry0, R_RGB[6] if (wear and x % 2 == 0) else T_RGB[4])
                put(x, ry0 + 1, T_RGB[2] if x < 18 else T_RGB[1])
                put(x, ry0 + 2, V_RGB[1])

    return rgba


def render_vine_piece() -> np.ndarray:
    """Render vine.png (16x64 RGBA): Beodeul Mediterranean vineyard creeper with woody vine,
    sunlit golden-olive & russet grape leaves, and small dark plum-indigo wild grape clusters!
    """
    W, H = 16, 64
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    def put(x: int, y: int, c: tuple[int, int, int]) -> None:
        if 0 <= x < W and 0 <= y < H:
            rgba[y, x, :3] = c
            rgba[y, x, 3] = 255

    # 1. Top plateau woody grapevine crown (y = 6..15)
    for y in range(6, 16):
        cx = 7 + int(round(math.sin((y - 16) * 2.0 * math.pi / 16.0) * 1.2))
        put(cx - 1, y, V_RGB[2])
        put(cx, y, T_RGB[3] if y % 2 == 0 else T_RGB[2])
        put(cx + 1, y, T_RGB[1])
        put(cx + 2, y, V_RGB[1])

    for dx, dy, c in (
        (-2, 7, L_RGB[5]), (-1, 7, L_RGB[4]), (0, 7, L_RGB[3]), (1, 7, L_RGB[2]),
        (-3, 8, L_RGB[4]), (-2, 8, L_RGB[3]), (1, 8, L_RGB[2]), (2, 8, L_RGB[3]),
        (-3, 9, L_RGB[2]), (-2, 9, L_RGB[1]), (2, 9, L_RGB[1]),
        (-3, 12, L_RGB[4]), (-2, 11, L_RGB[5]), (-2, 12, L_RGB[3]), (-1, 13, L_RGB[1]),
        (2, 12, L_RGB[4]), (3, 12, L_RGB[5]), (3, 13, L_RGB[2]), (2, 13, L_RGB[0]),
    ):
        put(7 + dx, dy, c)

    # 2. Seamless 32px periodic climbing vineyard creeper (y = 16..47) + curling tendril tip (y = 48..61)
    for y in range(16, 62):
        phase = ((y - 16) % 32) * (2.0 * math.pi / 16.0)
        cx = 7 + int(round(math.sin(phase) * 1.5))

        if y >= 57:
            if y <= 58:
                put(cx - 1, y, L_RGB[4])
                put(cx, y, L_RGB[3])
                put(cx + 1, y, L_RGB[1])
            elif y <= 60:
                put(cx, y, L_RGB[5] if y == 59 else L_RGB[3])
                put(cx + 1, y, V_RGB[1])
            else:
                put(cx, y, L_RGB[2])
            continue

        # Twisting woody vineyard stem
        twist = (y % 3 == 0)
        put(cx - 1, y, V_RGB[2])
        put(cx, y, T_RGB[3] if twist else T_RGB[2])
        put(cx + 1, y, T_RGB[1] if twist else T_RGB[0])
        put(cx + 2, y, V_RGB[1])

        py32 = (y - 16) % 32
        if py32 in (0, 8, 16, 24) and y < 55:
            # Left broad palmate vineyard leaf cluster + tucked plum grape cluster on (8, 24)
            is_bright = (py32 in (0, 16))
            c_hi = L_RGB[5] if is_bright else L_RGB[4]
            c_md = L_RGB[4] if is_bright else L_RGB[3]
            c_lo = L_RGB[3] if is_bright else L_RGB[2]
            c_sh = L_RGB[1] if is_bright else L_RGB[0]
            put(cx - 2, y, c_hi)
            put(cx - 3, y, c_md)
            put(cx - 4, y + 1, c_md)
            put(cx - 3, y + 1, c_lo)
            put(cx - 2, y + 1, c_sh)
            put(cx - 3, y + 2, V_RGB[3] if not is_bright else c_sh)
            put(cx - 2, y + 2, V_RGB[2] if not is_bright else V_RGB[1])
            if not is_bright and y + 3 < 56:
                put(cx - 2, y + 3, V_RGB[1])
        elif py32 in (4, 12, 20, 28) and y < 55:
            # Right broad palmate vineyard leaf cluster
            is_warm = (py32 in (4, 20))
            c_hi = L_RGB[5] if is_warm else L_RGB[4]
            c_md = L_RGB[4] if is_warm else L_RGB[3]
            c_lo = L_RGB[2] if is_warm else L_RGB[1]
            c_sh = L_RGB[0]
            put(cx + 1, y, c_hi)
            put(cx + 2, y, c_md)
            put(cx + 3, y, c_lo)
            put(cx + 2, y + 1, c_lo)
            put(cx + 3, y + 1, c_sh)
            put(cx + 4, y + 1, c_lo)
            put(cx + 2, y + 2, V_RGB[3] if not is_warm else c_sh)
            put(cx + 3, y + 2, V_RGB[1])

    return rgba


def render_bridge_piece() -> np.ndarray:
    """Render bridge.png (80x48 RGBA): Beodeul warm chestnut plank & hemp-rope suspension bridge.

    Exact sheerPaint.ts coordinates:
      - x = 0..31:  Left chestnut & cobble-collared mooring posts (x=6..11) + left transition span
      - x = 32..47: Center 16px horizontally repeating suspension bridge span
      - x = 48..79: Right transition span + right mooring posts (x=68..73)
      - y = 18..37: Walkable chestnut plank deck (20px tall)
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

    # 1. Back braided hemp handrail rope (y~7..10) & vertical suspender ropes (every 8px)
    for x in range(10, 70):
        ry = rope_catenary_y(x, 9.0)
        put(x, ry - 1, R_RGB[6] if (x % 2 == 0) else R_RGB[5])
        put(x, ry, T_RGB[3])
        put(x, ry + 1, V_RGB[2])

        if 14 <= x <= 65 and (x % 8 == 3):
            for sy in range(ry + 1, 18):
                put(x, sy, T_RGB[4] if sy % 2 == 0 else T_RGB[2])
                put(x + 1, sy, V_RGB[2])

    # 2. Walkable warm chestnut plank deck (y = 18..37, x = 8..71; 4 planks * 4px = 16px exact center repeat!)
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
            gr = hash2(plank_idx % 4, y // 3, 4709)
            is_footpath = (23 <= y <= 32)

            if y == y0:
                col = T_RGB[4] if px_in_plank == 1 else T_RGB[3]
            elif y == y1:
                col = T_RGB[0]
            elif px_in_plank == 1:
                col = R_RGB[5] if (is_footpath and gr > 0.56) else T_RGB[4]
            elif px_in_plank == 2:
                if is_footpath:
                    col = T_RGB[4] if gr > 0.42 else T_RGB[3]
                else:
                    col = T_RGB[3] if gr > 0.40 else T_RGB[2]
            else:
                col = T_RGB[2] if (is_footpath and gr > 0.48) else T_RGB[1]

            put(x, y, col)

        # Crisp 2px underside chestnut plank thickness & shadow
        if y1 + 1 < H:
            put(x, y1 + 1, T_RGB[0] if px_in_plank in (1, 2) else V_RGB[1])
        if y1 + 2 < H:
            put(x, y1 + 2, V_RGB[1])

    # 3. Foreground braided hemp handrail rope & lashings (around y = 34..39)
    for x in range(10, 70):
        fy = rope_catenary_y(x, 36.0)
        put(x, fy, R_RGB[6] if (x % 2 == 0) else R_RGB[5])
        put(x, fy + 1, T_RGB[3])
        put(x, fy + 2, V_RGB[1])
        if 14 <= x <= 65 and (x % 8 == 7):
            put(x, fy - 1, R_RGB[5])
            put(x, fy + 3, V_RGB[1])

    # 4. Sturdy chestnut timber & hemp-wrapped mooring posts at both bluff rims!
    for px0 in (6, 68):
        for py0, py1 in ((3, 20), (27, 45)):
            for y in range(py0, py1 + 1):
                for dx in range(6):
                    x = px0 + dx
                    if dx in (0, 5) and y == py0:
                        continue
                    if y == py0:
                        col = R_RGB[6] if dx <= 2 else R_RGB[5]
                    elif y == py0 + 1:
                        col = T_RGB[4] if dx <= 2 else T_RGB[2]
                    elif y in (py0 + 6, py0 + 7, py0 + 8) and 1 <= dx <= 4:
                        # Thick braided hemp rope coil around chestnut bollard
                        col = R_RGB[6] if (y == py0 + 6 and dx <= 2) else (R_RGB[5] if dx <= 3 else T_RGB[3])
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
    """Build a crisp 2x pixel-art contact sheet showcasing seamless 256px Beodeul Terra bluffs + all 19 pieces."""
    CW, CH = 980, 816
    sheet = Image.new("RGBA", (CW, CH), (26, 17, 32, 255))
    draw = ImageDraw.Draw(sheet)

    def paste_2x(arr: np.ndarray, x: int, y: int, label: str | None = None, checker: bool = True) -> None:
        h, w, _ = arr.shape
        w2, h2 = w * 2, h * 2
        if checker:
            chk = np.zeros((h2, w2, 4), dtype=np.uint8)
            yy, xx = np.indices((h2, w2))
            c_mask = ((xx // 8) + (yy // 8)) % 2 == 0
            chk[c_mask] = (46, 32, 50, 255)
            chk[~c_mask] = (33, 22, 38, 255)
            bg = Image.fromarray(chk, "RGBA")
            sheet.paste(bg, (x, y))
        im2 = Image.fromarray(arr, "RGBA").resize((w2, h2), Image.Resampling.NEAREST)
        sheet.paste(im2, (x, y), im2)
        draw.rectangle([x - 1, y - 1, x + w2, y + h2], outline=(117, 78, 66, 255), width=1)
        if label:
            draw.text((x, y - 13), label, fill=(214, 171, 136, 255))

    draw.text(
        (16, 10),
        "Beodeul Biome #4: BEODEUL TERRACOTTA & RED-EARTH BLUFFS (sheer-beodeul-terra) - 19-Piece Kit (2x)",
        fill=(234, 208, 176, 255),
    )

    # Palette swatch bar
    sx = 16
    for ramp_name, ramp in [
        ("V", PLUM_SHADOW),
        ("R", TERRA_STRATA),
        ("L", TURF_HERB),
        ("W", AZURE_BROOK),
        ("T", CHESTNUT_TIMBER),
    ]:
        draw.text((sx, 28), ramp_name, fill=(207, 172, 98, 255))
        sx += 12
        for c in ramp:
            rgb = hx(c)
            draw.rectangle([sx, 28, sx + 12, 40], fill=(*rgb, 255), outline=(21, 14, 28, 255))
            sx += 13
        sx += 10

    # Row 1: Seamless 256px Beodeul Terra Bluff + individual face-96-a, b, c
    pano_96 = np.concatenate(
        [pieces["face-96-a"], pieces["face-96-b"], pieces["face-96-c"], pieces["face-96-a"]], axis=1
    )
    paste_2x(pano_96, 16, 62, "Seamless 256px Terracotta Bluff: [face-96-a | face-96-b | face-96-c | face-96-a]", checker=False)
    paste_2x(pieces["face-96-a"], 552, 62, "face-96-a", checker=False)
    paste_2x(pieces["face-96-b"], 692, 62, "face-96-b", checker=False)
    paste_2x(pieces["face-96-c"], 832, 62, "face-96-c", checker=False)

    # Row 2: face-48 seamless strip + drop + falls (4-frame)
    pano_48 = np.concatenate([pieces["face-48-a"], pieces["face-48-b"], pieces["face-48-a"]], axis=1)
    paste_2x(pano_48, 16, 276, "Seamless 1-Tier Vineyard Bluff: [face-48-a | face-48-b | face-48-a]", checker=False)
    paste_2x(pieces["drop"], 418, 276, "drop (64x48)")
    paste_2x(pieces["falls"], 568, 276, "falls (192x64 - 4-frame azure brook)")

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

    # 1. face-96-a, face-96-b, face-96-c (64x96 opaque, mutually seamless <= 3.0, genuine horizontal red-sandstone strata, ZERO ochre chips!)
    pieces["face-96-a"] = render_face_panel(64, 96, variant=0, seed=4103)
    pieces["face-96-b"] = render_face_panel(64, 96, variant=1, seed=4219)
    pieces["face-96-c"] = render_face_panel(64, 96, variant=2, seed=4331)

    # 2. face-48-a, face-48-b (64x48 opaque, shared edge strata phase + distinct interiors, cross_seam <= 3.0!)
    pieces["face-48-a"] = render_face_panel(64, 48, variant=0, seed=4411)
    pieces["face-48-b"] = render_face_panel(64, 48, variant=1, seed=4523)

    # 3. lobe.png (64x96 RGBA) & lobe-96.png (64x128 RGBA) — transparent top plateau cap!
    pieces["lobe"] = render_lobe_piece(H=96, rock_span=62, seed=4607)
    pieces["lobe-96"] = render_lobe_piece(H=128, rock_span=96, seed=4717)

    # 4. corner.png (64x96 RGBA), side.png (32x96 RGBA), rim.png (48x16 RGBA), drop.png (64x48 RGBA)
    pieces["corner"] = render_corner_piece(seed=4817)
    pieces["side"] = render_side_piece(pieces["face-96-a"], seed=4853)
    pieces["rim"] = render_rim_piece(seed=4883)
    pieces["drop"] = render_drop_piece(seed=4919)

    # 5. stairs-1.png (32x80 opaque) & stairs-2.png (32x160 opaque)
    pieces["stairs-1"] = render_terra_stairs(80, pieces["face-96-a"], seed=4951)
    pieces["stairs-2"] = render_terra_stairs(160, pieces["face-96-b"], seed=4993)

    # 6. falls.png (192x64 RGBA — 4-frame azure-teal brook waterfall)
    pieces["falls"] = render_falls_piece(seed=5017)

    # 7. cave-upper.png (32x32 RGBA) & cave-lower.png (32x48 RGBA)
    cave_up, cave_lo = render_cave_pieces(seed=5069)
    pieces["cave-upper"] = cave_up
    pieces["cave-lower"] = cave_lo

    # 8. ladder.png (32x64 RGBA), vine.png (16x64 RGBA), bridge.png (80x48 RGBA)
    pieces["ladder"] = render_ladder_piece()
    pieces["vine"] = render_vine_piece()
    pieces["bridge"] = render_bridge_piece()

    # Save all 19 PNGs & verify strict Fable-DNA metrics
    print(f"=== Beodeul Terra Sheer Cliff 19-Piece Kit Gate ({OUT_DIR.relative_to(ROOT)}) ===")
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
    if max(ab, bc, ca, ab48, ba48) > 3.5:
        print("  [FAIL] Cross-panel wrap_dl exceeded 3.5 threshold!")
        all_ok = False

    # Save ramps.json (11-step dark-to-light Beodeul terracotta rock ramp V + R)
    rock_ramp = PLUM_SHADOW + TERRA_STRATA
    ramps_doc = {
        "style": "sheer-beodeul-terra",
        "rock": rock_ramp,
        "ramps": {
            "rock": rock_ramp,
            "dark": PLUM_SHADOW,
            "strata": TERRA_STRATA,
            "turf": TURF_HERB,
            "water": AZURE_BROOK,
            "timber": CHESTNUT_TIMBER,
        },
    }
    ramps_path = BIOME_DIR / "ramps.json"
    ramps_path.write_text(json.dumps(ramps_doc, indent=2) + "\n", encoding="utf-8")
    print(f"  [SAVE] {ramps_path.relative_to(ROOT)} (rock={len(rock_ramp)} steps)")

    # Save 2x contact sheet in BOTH BIOME_DIR and OUT_DIR
    for sheet_path in (BIOME_DIR / "beodeul_terra_kit_2x.png", OUT_DIR / "beodeul_terra_kit_2x.png"):
        build_contact_sheet_2x(pieces, sheet_path)
        print(f"  [SAVE] {sheet_path.relative_to(ROOT)}")

    if not all_ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
