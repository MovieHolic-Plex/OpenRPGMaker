#!/usr/bin/env python3
"""100% Original Fable-DNA Highland Sheer-Terrain Full 19-Piece Kit Generator.

Authors all 19 pixel-art pieces in `tiledata/fable-dna-pilot/sheer/` from scratch
(NEVER reading or copying from `tiledata/sheer-terrain/`), matching the exact
dimensions and sampling contracts of `src/project/relief/sheerArt.ts`,
`src/project/relief/sheerPaint.ts`, and `scripts/content/sheer-terrain/bake.py`.

Strict pixel quality invariants across all 19 PNGs:
  - Binary alpha only (`0` or `255`, `av = 0`)
  - Zero pure black (`#000000 = 0px`)
  - Locked Fable-DNA Highland palette (22 base sheer colors + 6 water colors on `falls.png`)
  - Transparent pixels normalized to `(0, 0, 0, 0)` (zero color bleed)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Iterable

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import gen_pilot_sheer as base  # noqa: E402
from gen_pilot_sheer import (  # noqa: E402
    G_RGB,
    R_RGB,
    S_RGB,
    V_RGB,
    Boulder,
    boulder_field,
    build_boulders_a,
    build_boulders_b,
    build_shared_seam_boulders,
    hash2,
    hx,
    paint_grass_lip_band,
    paint_ledge_moss,
    render_cliff_face,
    smoothstep,
    value_noise_periodic_x,
    wrap_dx,
)

ROOT = HERE.parents[2]
OUT_DIR = ROOT / "tiledata" / "fable-dna-pilot" / "sheer"

# Locked 6-color painterly waterfall ramp (added cleanly to sheer palette for falls.png)
WATER_HEX = [
    "#1a355c",  # W0 deep indigo plunge shadow
    "#335b8e",  # W1 shaded chute / deep streak
    "#5688be",  # W2 rich mid-azure water body
    "#8abbe3",  # W3 sunlit water ribbon
    "#c8e4f6",  # W4 aerated pale sky-foam
    "#eef8ff",  # W5 crisp sunlit white crest foam
]
W_RGB = [hx(c) for c in WATER_HEX]

EXPECTED_SIZES: dict[str, tuple[int, int]] = {
    "face-48-a": (64, 48),
    "face-48-b": (64, 48),
    "face-96-a": (64, 96),
    "face-96-b": (64, 96),
    "face-96-c": (64, 96),
    "side": (32, 96),
    "rim": (48, 16),
    "drop": (64, 48),
    "ladder": (32, 64),
    "vine": (16, 64),
    "stairs-1": (32, 80),
    "stairs-2": (32, 160),
    "cave-lower": (32, 48),
    "cave-upper": (32, 32),
    "bridge": (80, 48),
    "falls": (192, 64),
    "lobe": (64, 96),
    "lobe-96": (64, 128),
    "corner": (64, 96),
}

OPAQUE_PIECES = {
    "face-48-a",
    "face-48-b",
    "face-96-a",
    "face-96-b",
    "face-96-c",
    "stairs-1",
    "stairs-2",
}


def save_rgba_png(rgba: np.ndarray, path: Path) -> None:
    """Save binary-alpha RGBA array with transparent pixels zeroed cleanly."""
    path.parent.mkdir(parents=True, exist_ok=True)
    out = rgba.copy()
    mask_zero = out[:, :, 3] < 128
    out[mask_zero] = (0, 0, 0, 0)
    out[~mask_zero, 3] = 255
    Image.fromarray(out, "RGBA").save(path)


def to_rgba_opaque(rgb: np.ndarray) -> np.ndarray:
    h, w, _ = rgb.shape
    out = np.empty((h, w, 4), dtype=np.uint8)
    out[:, :, :3] = rgb
    out[:, :, 3] = 255
    return out


def value_noise_2d(x: float, y: float, sx: float, sy: float, seed: int) -> float:
    """Non-periodic smooth 2D value noise in [0, 1)."""
    fx = x / sx
    fy = y / sy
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


def value_noise_periodic_y(
    x: float, y: float, period_y: int, sx: float, sy: float, seed: int
) -> float:
    """Smooth 2D value noise periodic in y with period `period_y`."""
    ny_cells = max(1, round(period_y / sy))
    fx = x / sx
    fy = (y / period_y) * ny_cells
    ix0 = math.floor(fx)
    iy0 = math.floor(fy)
    tx = fx - ix0
    ty = fy - iy0
    ux = tx * tx * (3.0 - 2.0 * tx)
    uy = ty * ty * (3.0 - 2.0 * ty)
    iy0_m = iy0 % ny_cells
    iy1_m = (iy0 + 1) % ny_cells
    v00 = hash2(ix0, iy0_m, seed)
    v10 = hash2(ix0 + 1, iy0_m, seed)
    v01 = hash2(ix0, iy1_m, seed)
    v11 = hash2(ix0 + 1, iy1_m, seed)
    a = v00 + (v10 - v00) * ux
    b = v01 + (v11 - v01) * ux
    return a + (b - a) * uy


def shade_to_rock_violet(shade: float) -> tuple[int, int, int]:
    """Map continuous Fable-DNA rock shade value to VIOLET[0..3] + ROCK[0..6]."""
    if shade < -1.05:
        return V_RGB[0]
    if shade < -0.45:
        return V_RGB[1]
    if shade < 0.04:
        return V_RGB[2]
    if shade < 0.48:
        return V_RGB[3]
    ri = int(round(max(0.0, min(6.0, shade - 0.42))))
    return R_RGB[ri]


# =============================================================================
# 1. face-96-c.png (64x96 opaque, cross-tileable with face-96-a & face-96-b)
# =============================================================================

LOBES_C = [
    (-5, 10, 7.9, 1),   # identical left seam lobe!
    (8,  25, 8.1, 2),   # plump hanging left-center bush
    (23, 38, 7.0, 0),   # sunlit high meadow shelf
    (36, 50, 8.2, 2),   # lush overhanging right-center turf cluster
    (48, 58, 7.1, 0),   # tucked right meadow notch
    (55, 70, 7.9, 1),   # identical right seam lobe!
]


def build_boulders_c() -> list[Boulder]:
    """Distinct 3rd crag layout for face-96-c: twin staggered cantilevers & lower-left pale boulder."""
    return build_shared_seam_boulders() + [
        Boulder(cx=19.0, cy=18.0, rx=10.8, ry=9.8,  z=1.16, tilt=0.14,  ridge_x=-0.14, shelf_y=-0.42),
        Boulder(cx=41.5, cy=16.5, rx=12.6, ry=9.2,  z=1.34, tilt=-0.12, ridge_x=-0.16, shelf_y=-0.44, tone_bias=0.12),
        Boulder(cx=26.5, cy=38.0, rx=12.8, ry=10.8, z=1.44, tilt=0.09,  ridge_x=-0.15, shelf_y=-0.44),
        Boulder(cx=48.5, cy=39.0, rx=10.4, ry=10.8, z=1.18, tilt=-0.15, ridge_x=-0.12, shelf_y=-0.40),
        Boulder(cx=20.5, cy=59.5, rx=11.4, ry=10.4, z=1.50, tilt=-0.05, ridge_x=-0.14, shelf_y=-0.40, tone_bias=0.34, rounded=0.42),
        Boulder(cx=43.5, cy=59.0, rx=12.2, ry=10.2, z=1.30, tilt=0.12,  ridge_x=-0.15, shelf_y=-0.43),
        Boulder(cx=22.0, cy=81.0, rx=12.0, ry=15.0, z=1.22, tilt=-0.10, ridge_x=-0.14, shelf_y=-0.45),
        Boulder(cx=44.5, cy=80.5, rx=11.4, ry=15.4, z=1.16, tilt=0.13,  ridge_x=-0.15, shelf_y=-0.46),
    ]


def render_face_96_c() -> np.ndarray:
    orig_lobes_b = base.LOBES_B
    try:
        base.LOBES_B = LOBES_C
        moss_c = [
            (27, 27, 9),
            (47, 29, 8),
            (42, 49, 10),
            (22, 70, 8),
        ]
        rgb = render_cliff_face(build_boulders_c(), moss_c, seed=317, is_b=True)
    finally:
        base.LOBES_B = orig_lobes_b
    return to_rgba_opaque(rgb)


# =============================================================================
# 2. face-48-a.png & face-48-b.png (64x48 opaque, horizontally seamless 1-tier)
# =============================================================================

def build_shared_seam_boulders_48() -> list[Boulder]:
    """Seam-straddling boulders shared by face-48-a and face-48-b so all 1-tier faces cross-tile."""
    return [
        Boulder(cx=1.5,  cy=18.0, rx=11.2, ry=9.2,  z=1.24, tilt=-0.11, ridge_x=-0.13, shelf_y=-0.42, seam_shared=True),
        Boulder(cx=62.5, cy=35.5, rx=11.8, ry=12.4, z=1.18, tilt=0.12,  ridge_x=-0.15, shelf_y=-0.45, seam_shared=True),
    ]


def build_boulders_48_a() -> list[Boulder]:
    return build_shared_seam_boulders_48() + [
        Boulder(cx=22.0, cy=18.5, rx=12.4, ry=9.4,  z=1.34, tilt=0.10,  ridge_x=-0.15, shelf_y=-0.43, tone_bias=0.10),
        Boulder(cx=45.0, cy=17.5, rx=11.4, ry=8.8,  z=1.14, tilt=-0.13, ridge_x=-0.12, shelf_y=-0.41),
        Boulder(cx=17.5, cy=35.0, rx=11.4, ry=12.2, z=1.20, tilt=-0.11, ridge_x=-0.13, shelf_y=-0.44),
        Boulder(cx=39.5, cy=34.0, rx=13.2, ry=12.6, z=1.42, tilt=0.11,  ridge_x=-0.16, shelf_y=-0.45, tone_bias=0.14),
    ]


def build_boulders_48_b() -> list[Boulder]:
    return build_shared_seam_boulders_48() + [
        Boulder(cx=20.0, cy=17.5, rx=11.0, ry=8.8,  z=1.16, tilt=-0.14, ridge_x=-0.13, shelf_y=-0.41),
        Boulder(cx=42.0, cy=19.5, rx=12.8, ry=9.8,  z=1.46, tilt=-0.06, ridge_x=-0.15, shelf_y=-0.40, tone_bias=0.34, rounded=0.42),
        Boulder(cx=24.5, cy=35.0, rx=13.4, ry=12.4, z=1.36, tilt=0.12,  ridge_x=-0.16, shelf_y=-0.45, tone_bias=0.10),
        Boulder(cx=46.5, cy=35.5, rx=10.6, ry=11.8, z=1.12, tilt=-0.12, ridge_x=-0.12, shelf_y=-0.44),
    ]


def render_cliff_face_48(
    boulders: list[Boulder],
    moss_specs: list[tuple[int, int, int]],
    seed: int,
    is_b: bool,
) -> np.ndarray:
    """Render 64x48 1-tier cliff: y=0..11 grass lip+overhang, y=12..39 boulders, y=40..47 dark violet foot."""
    W, H = 64, 48
    img = np.zeros((H, W, 3), dtype=np.uint8)

    b_idx = np.zeros((H, W), dtype=np.int32)
    b_margin = np.zeros((H, W), dtype=np.float32)
    b_grain = np.zeros((H, W), dtype=np.float32)
    b_micro = np.zeros((H, W), dtype=np.float32)

    for y in range(H):
        for x in range(W):
            bi, bs, ss, margin, si, gr, mc = boulder_field(x, y, boulders, seed)
            b_idx[y, x] = bi
            b_margin[y, x] = margin
            b_grain[y, x] = gr
            b_micro[y, x] = mc

    for y in range(H):
        for x in range(W):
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
            bi_lt1 = int(b_idx[y, (x - 1) % W])
            bi_rt1 = int(b_idx[y, (x + 1) % W])

            dx = wrap_dx(x, b.cx, W) / b.rx
            dy = (y - b.cy) / b.ry

            # y=40..47 dark violet foot shade
            d_seam = min(x, 64 - x)
            var_mix = smoothstep(3.0, 9.5, float(d_seam))
            toe_shared = 39.2 + 1.3 * math.sin(2.0 * math.pi * x / 64.0 * 2.0 + 0.7)
            toe_var = 39.0 + 1.5 * math.cos(2.0 * math.pi * x / 64.0 * 3.0 + seed * 0.1)
            toe_y = (1.0 - var_mix) * toe_shared + var_mix * toe_var
            base_depth = max(0.0, (y - toe_y) / 7.6)

            fissure_thresh = 0.98
            if dy > 0.28:
                fissure_thresh = 1.32
            elif dx > 0.36:
                fissure_thresh = 1.16

            if margin < fissure_thresh:
                if margin < 0.42 or base_depth > 0.54:
                    col = V_RGB[0] if (margin < 0.20 or base_depth > 0.76) else V_RGB[1]
                elif margin < 0.78:
                    col = V_RGB[1] if (dy > -0.02 or base_depth > 0.28) else V_RGB[2]
                else:
                    col = V_RGB[2] if (dy > 0.16 or dx > 0.26 or base_depth > 0.18) else V_RGB[3]
                img[y, x] = col
                continue

            overhang_shadow = 0
            if bi_up1 != bi and boulders[bi_up1].z >= b.z - 0.04:
                overhang_shadow = 3
            elif bi_up2 != bi and boulders[bi_up2].z > b.z + 0.03:
                overhang_shadow = 2
            elif bi_up3 != bi and boulders[bi_up3].z > b.z + 0.16:
                overhang_shadow = 1

            protruding_shelf = (
                (bi_up1 != bi or bi_up2 != bi)
                and b.z > boulders[bi_up2].z + 0.04
                and overhang_shadow == 0
            )

            if overhang_shadow == 3:
                img[y, x] = V_RGB[0] if base_depth > 0.45 else V_RGB[1]
                continue
            if overhang_shadow == 2:
                img[y, x] = V_RGB[1] if (dx > 0.22 or base_depth > 0.35) else V_RGB[2]
                continue
            if overhang_shadow == 1 and base_depth < 0.45:
                img[y, x] = V_RGB[3] if dx > 0.25 else R_RGB[0]
                continue

            ridge_curve = b.ridge_x + 0.14 * math.sin(dy * 2.7 + b.cx * 0.2) - dy * b.tilt * 0.35
            shelf_curve = b.shelf_y + 0.08 * math.cos(dx * 2.8 + b.cy * 0.15) + dx * 0.14
            strata_y = dy * 4.2 + dx * (0.85 + b.tilt * 1.4) + (b.cy * 0.13)
            strata_step = math.sin(strata_y) * 0.56 + math.sin(strata_y * 2.1 + dx * 1.8) * 0.24

            if b.rounded > 0.2:
                nx = dx * 0.86
                ny = dy * 0.90
                nz = math.sqrt(max(0.08, 1.0 - min(0.92, nx * nx + ny * ny)))
                lit = -0.52 * nx - 0.65 * ny + 0.55 * nz
                sub_plane = round(lit * 5.0) / 5.0
                spall = -0.85 if (0.10 < dx < 0.55 and -0.08 < (dy - dx * 0.35) < 0.08) else 0.0
                shade = (
                    3.20
                    + sub_plane * 3.65
                    + strata_step * 0.62
                    + spall
                    + b.tone_bias * 1.35
                    + grain * 1.10
                    + micro * 0.52
                )
            else:
                if dy < shelf_curve:
                    shelf_t = (shelf_curve - dy) / max(0.18, abs(shelf_curve + 0.95))
                    shade = 5.15 + shelf_t * 1.25 - max(0.0, dx - 0.20) * 1.35 + strata_step * 0.45
                elif dx < ridge_curve:
                    shade = 4.25 - (dy - shelf_curve) * 1.45 - (ridge_curve - dx) * 0.35 + strata_step * 0.72
                else:
                    flank_t = (dx - ridge_curve) / max(0.35, 1.0 - ridge_curve)
                    shade = 3.25 - flank_t * 2.15 - max(0.0, dy) * 1.55 + strata_step * 0.68

                if abs(dx - ridge_curve) < 0.11 and shelf_curve <= dy < 0.42 and y < 38:
                    shade += 0.72

                shade += b.tone_bias * 1.25 + grain * 1.15 + micro * 0.55

            if protruding_shelf and dy < -0.28:
                shade = max(shade, 5.35 + grain * 0.65 + micro * 0.35)
            if bi_lt1 != bi and margin < 2.1 and dx < -0.05 and y < 39:
                shade += 0.75
            if (bi_dn1 != bi or bi_dn2 != bi) and dy > 0.35:
                shade = min(shade, 0.95 + grain * 0.45)
            if bi_rt1 != bi and margin < 1.9 and dx > 0.22:
                shade = min(shade, 1.15 + grain * 0.35)

            if base_depth > 0.0:
                shade = shade * max(0.0, 1.0 - base_depth * 0.88) - base_depth * 4.45

            img[y, x] = shade_to_rock_violet(shade)

    paint_grass_lip_band(img, is_b=is_b, seed=seed)
    for idx, (mx, my, mw) in enumerate(moss_specs):
        paint_ledge_moss(img, b_idx, mx, my, mw, seed + idx * 47)

    return to_rgba_opaque(img)


# =============================================================================
# 3. lobe.png (64x96 RGBA) & lobe-96.png (64x128 RGBA)
#    Exact contract with sheerPaint.ts `lobeEdge` & `lobePx`:
#      - Grass peninsula cap uses strictly GRASS colors (all satisfy g > r+12 && g > b)
#      - Rock wall below `e[col]` spans >= 60px in lobe.png (`e48[col] <= 36`)
#        and >= 96px in lobe-96.png (`e96[col] <= 32`)
#      - Sunlit west-left face (x=0..31) & shaded curving east-right flank (x=32..63)
#      - Binary transparent outside the rounded top/bottom peninsula silhouette
# =============================================================================

def eval_nonperiodic_boulders(
    W: int, H: int, boulders: list[Boulder], seed: int
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Evaluate 2D boulder Voronoi-like slab field without x-wrapping."""
    b_idx = np.zeros((H, W), dtype=np.int32)
    b_margin = np.zeros((H, W), dtype=np.float32)
    b_grain = np.zeros((H, W), dtype=np.float32)
    b_micro = np.zeros((H, W), dtype=np.float32)

    for y in range(H):
        for x in range(W):
            wx = (value_noise_2d(x, y, 8.8, 7.8, seed + 11) - 0.5) * 3.8 + (
                value_noise_2d(x, y, 3.9, 3.6, seed + 37) - 0.5
            ) * 1.3
            wy = (value_noise_2d(x, y, 10.2, 7.4, seed + 23) - 0.5) * 3.1 + (
                value_noise_2d(x, y, 4.4, 3.4, seed + 53) - 0.5
            ) * 1.2

            best_i = 0
            best_s = -1e9
            sec_s = -1e9
            for i, b in enumerate(boulders):
                dx = (x + wx) - b.cx
                dy = (y + wy) - b.cy
                if b.rounded > 0.2:
                    tx = dx + dy * b.tilt * 0.5
                    ty = dy - dx * b.tilt * 0.25
                    nx = tx / b.rx
                    ny = ty / b.ry
                    oct_d = max(abs(nx), abs(ny), (abs(nx) + abs(ny)) * 0.72)
                    l2_d = math.sqrt(nx * nx + ny * ny)
                    dist = 0.30 * oct_d + 0.70 * l2_d
                else:
                    taper = 1.0 + max(-0.18, min(0.18, -dy / max(8.0, b.ry) * 0.11))
                    tx = (dx + dy * b.tilt) / taper
                    ty = dy - dx * (b.tilt * 0.22)
                    nx = tx / b.rx
                    ny = ty / (b.ry * (0.90 if ty < 0 else 1.06))
                    p_top = -ny * 1.06 + abs(nx) * 0.16
                    p_bot = ny * 1.02 + abs(nx) * 0.28
                    p_sides = abs(nx) * 0.98 + max(0.0, ny) * 0.16
                    p_diag1 = abs(nx * 0.76 + ny * 0.72)
                    p_diag2 = abs(nx * 0.72 - ny * 0.76)
                    poly_d = max(p_top, p_bot, p_sides, p_diag1, p_diag2)
                    l2_d = math.sqrt(nx * nx + ny * ny)
                    dist = 0.80 * poly_d + 0.20 * l2_d

                score = (1.0 - dist) * 14.2 + b.z * 1.55
                if score > best_s:
                    sec_s = best_s
                    best_s = score
                    best_i = i
                elif score > sec_s:
                    sec_s = score

            b_idx[y, x] = best_i
            b_margin[y, x] = best_s - sec_s

            gr1 = value_noise_2d(x, y * 1.15 + x * 0.22, 2.9, 2.3, seed + 101)
            gr2 = value_noise_2d(x - y * 0.20, y, 5.8, 3.8, seed + 131)
            pit = value_noise_2d(x, y, 2.0, 1.9, seed + 157)
            b_grain[y, x] = (gr1 - 0.5) * 1.22 + (gr2 - 0.5) * 0.88
            b_micro[y, x] = (pit - 0.5) * 0.72

    return b_idx, b_margin, b_grain, b_micro


def render_peninsula_lobe(is_96: bool) -> np.ndarray:
    """Render rounded semi-circular highland grass peninsula & curving boulder bluff."""
    W = 64
    H = 128 if is_96 else 96
    wall_span = 96 if is_96 else 60
    max_e = 32 if is_96 else 36  # guarantees e[col] + wall_span - 1 < H!

    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    # Compute smooth rounded top dome y_top[x] and scalloped grass bottom lip y_lip[x]
    y_top = np.zeros(W, dtype=np.int32)
    y_lip = np.zeros(W, dtype=np.int32)
    lobe_u = np.zeros(W, dtype=np.float32)

    tuft_lobes = [
        (-2, 10, 2.2, 1),
        (8,  21, 2.8, 0),
        (18, 32, 3.2, 2),
        (29, 43, 3.1, 1),
        (40, 53, 2.8, 2),
        (50, 65, 2.2, 0),
    ]

    for x in range(W):
        u = (x - 31.5) / 31.9  # reaches near +-0.99 at x=0,63 for true semi-circular dome!
        arc = math.sqrt(max(0.0, 1.0 - u * u))
        if is_96:
            yt = int(round(17.0 - 16.0 * (arc ** 0.88)))
            yb_base = 17.5 + 11.4 * arc
        else:
            yt = int(round(19.0 - 18.0 * (arc ** 0.88)))
            yb_base = 19.5 + 13.2 * arc

        best_tuft = 0.0
        best_tu = 0.5
        for x0, x1, amp, prio in tuft_lobes:
            if x0 <= x <= x1:
                tu = (x - x0) / max(1.0, float(x1 - x0))
                val = amp * math.sin(math.pi * min(1.0, max(0.0, tu ** 0.82))) + prio * 0.05
                if val > best_tuft:
                    best_tuft = val
                    best_tu = tu

        jag = (hash2(x, 17, 641 if is_96 else 619) - 0.48) * 0.85
        yl = int(round(yb_base + best_tuft + jag))
        yl = max(yt + 4, min(max_e - 1, yl))
        y_top[x] = max(0, yt)
        y_lip[x] = yl
        lobe_u[x] = best_tu

    # Build multi-tier sculpted boulders spanning the curved peninsula wall
    boulders: list[Boulder] = []
    if is_96:
        row_ys = [36.0, 56.0, 77.0, 99.0, 118.0]
    else:
        row_ys = [38.0, 58.0, 80.0]

    for r_i, cy_base in enumerate(row_ys):
        xs = [6.5, 20.0, 33.5, 47.0, 58.5] if r_i % 2 == 0 else [12.0, 27.0, 41.5, 55.0]
        for c_i, cx in enumerate(xs):
            u_c = (cx - 31.5) / 32.3
            arc_c = math.sqrt(max(0.05, 1.0 - u_c * u_c))
            cy = cy_base - (1.0 - arc_c) * (13.0 if is_96 else 15.0)
            rx = 8.4 + (hash2(r_i, c_i, 911) * 3.8)
            ry = (10.6 if is_96 else 10.2) + (hash2(c_i, r_i, 923) * 2.6)
            z = 1.05 + 0.38 * hash2(r_i * 7 + c_i, 3, 937)
            tilt = -0.18 * u_c + (hash2(c_i, r_i, 947) - 0.5) * 0.16
            rounded = 0.42 if (r_i == 1 and c_i == 1) else 0.0
            tone = 0.26 if rounded > 0.2 else (0.10 if c_i == 1 else 0.0)
            boulders.append(
                Boulder(
                    cx=cx,
                    cy=cy,
                    rx=rx,
                    ry=ry,
                    z=z,
                    tilt=tilt,
                    ridge_x=-0.14 - 0.10 * u_c,
                    shelf_y=-0.42,
                    tone_bias=tone,
                    rounded=rounded,
                )
            )

    seed = 509 if is_96 else 409
    b_idx, b_margin, b_grain, b_micro = eval_nonperiodic_boulders(W, H, boulders, seed)

    # 1) Paint curved boulder cliff wall below y_lip[x] for exact wall_span rows
    for x in range(W):
        e_y = int(y_lip[x]) + 1
        bot_y = min(H - 1, e_y + wall_span - 1)
        u_cyl = (x - 31.5) / 31.5  # -1.0 (sunlit west) .. +1.0 (shaded east)

        # Cylindrical azimuth lighting: bright warm sunlit west (u_cyl < 0), deep shaded east (u_cyl > 0)
        cyl_bias = -1.55 * max(0.0, u_cyl) ** 1.12 + 0.52 * max(0.0, -u_cyl) ** 0.85 - 0.22 * (u_cyl ** 4)

        for y in range(e_y, bot_y + 1):
            rel_y = y - e_y  # 0 .. wall_span-1
            bi = int(b_idx[y, x])
            b = boulders[bi]
            margin = float(b_margin[y, x])
            grain = float(b_grain[y, x])
            micro = float(b_micro[y, x])

            bi_up1 = int(b_idx[max(0, y - 1), x])
            bi_up2 = int(b_idx[max(0, y - 2), x])
            bi_dn1 = int(b_idx[min(H - 1, y + 1), x])
            bi_lt1 = int(b_idx[y, max(0, x - 1)])
            bi_rt1 = int(b_idx[y, min(W - 1, x + 1)])

            dx = (x - b.cx) / b.rx
            dy = (y - b.cy) / b.ry

            # Crisp 2-3px overhang shadow directly beneath the curved highland grass lip
            if rel_y == 0:
                col = V_RGB[0] if (u_cyl > 0.15 or lobe_u[x] > 0.45) else V_RGB[1]
                rgba[y, x] = (*col, 255)
                continue
            if rel_y == 1:
                col = V_RGB[1] if (u_cyl > -0.10 or lobe_u[x] > 0.38) else V_RGB[2]
                rgba[y, x] = (*col, 255)
                continue
            if rel_y == 2 and (u_cyl > 0.25 or lobe_u[x] > 0.58):
                col = V_RGB[2] if u_cyl > 0.35 else V_RGB[3]
                rgba[y, x] = (*col, 255)
                continue

            # Grounded dark violet base across last 11 rows of wall_span
            foot_start = wall_span - 11.2 + 1.1 * math.sin(x * 0.24 + 0.5)
            base_depth = max(0.0, (rel_y - foot_start) / 9.8)

            # Outer 1-2px silhouette edge rim/shadow along x=0..1 and x=62..63
            outer_west = (x <= 1)
            outer_east = (x >= W - 2)

            fissure_thresh = 0.96 + (0.28 if dy > 0.28 else 0.0) + (0.16 if dx > 0.35 else 0.0)
            if margin < fissure_thresh:
                if margin < 0.42 or base_depth > 0.55 or (outer_east and u_cyl > 0.8):
                    col = V_RGB[0] if (margin < 0.20 or base_depth > 0.78) else V_RGB[1]
                elif margin < 0.78:
                    col = V_RGB[1] if (dy > -0.02 or u_cyl > 0.35 or base_depth > 0.28) else V_RGB[2]
                else:
                    col = V_RGB[2] if (dy > 0.16 or u_cyl > 0.20) else V_RGB[3]
                rgba[y, x] = (*col, 255)
                continue

            if bi_up1 != bi and boulders[bi_up1].z >= b.z - 0.04:
                col = V_RGB[0] if (base_depth > 0.45 or u_cyl > 0.55) else V_RGB[1]
                rgba[y, x] = (*col, 255)
                continue
            if bi_up2 != bi and boulders[bi_up2].z > b.z + 0.03:
                col = V_RGB[1] if (dx > 0.20 or u_cyl > 0.35 or base_depth > 0.35) else V_RGB[2]
                rgba[y, x] = (*col, 255)
                continue

            ridge_curve = b.ridge_x + 0.13 * math.sin(dy * 2.6 + b.cx * 0.2) - dy * b.tilt * 0.32
            shelf_curve = b.shelf_y + 0.08 * math.cos(dx * 2.7 + b.cy * 0.15) + dx * 0.14
            strata_y = dy * 4.3 + dx * (0.82 + b.tilt * 1.3) + (b.cy * 0.12)
            strata_step = math.sin(strata_y) * 0.52 + math.sin(strata_y * 2.0 + dx * 1.7) * 0.22

            if b.rounded > 0.2:
                nx = dx * 0.86
                ny = dy * 0.90
                nz = math.sqrt(max(0.08, 1.0 - min(0.92, nx * nx + ny * ny)))
                lit = -0.52 * nx - 0.65 * ny + 0.55 * nz
                sub_plane = round(lit * 5.0) / 5.0
                shade = 3.20 + sub_plane * 3.55 + strata_step * 0.58 + b.tone_bias * 1.25
            else:
                if dy < shelf_curve:
                    shelf_t = (shelf_curve - dy) / max(0.18, abs(shelf_curve + 0.95))
                    shade = 5.10 + shelf_t * 1.20 - max(0.0, dx - 0.20) * 1.30 + strata_step * 0.45
                elif dx < ridge_curve:
                    shade = 4.20 - (dy - shelf_curve) * 1.40 - (ridge_curve - dx) * 0.32 + strata_step * 0.68
                else:
                    flank_t = (dx - ridge_curve) / max(0.35, 1.0 - ridge_curve)
                    shade = 3.20 - flank_t * 2.10 - max(0.0, dy) * 1.50 + strata_step * 0.65

                if abs(dx - ridge_curve) < 0.11 and shelf_curve <= dy < 0.42:
                    shade += 0.68

            shade += cyl_bias + b.tone_bias * 1.15 + grain * 1.10 + micro * 0.50

            if outer_west and rel_y < wall_span - 12:
                shade = max(shade - 0.6, min(shade + 0.45, 4.8))
            if outer_east:
                shade -= 0.95

            if bi_lt1 != bi and margin < 2.0 and dx < -0.05 and u_cyl < 0.45:
                shade += 0.65
            if bi_dn1 != bi and dy > 0.35:
                shade = min(shade, 0.95 + cyl_bias * 0.5 + grain * 0.40)
            if bi_rt1 != bi and margin < 1.9 and dx > 0.22:
                shade = min(shade, 1.10 + cyl_bias * 0.5 + grain * 0.35)

            if base_depth > 0.0:
                shade = shade * max(0.0, 1.0 - base_depth * 0.88) - base_depth * 4.40

            col = shade_to_rock_violet(shade)
            rgba[y, x] = (*col, 255)

    # Small cohesive moss tufts on sunlit west/center horizontal boulder shelves
    moss_list = [(16, 48, 7), (28, 63, 8), (19, 86, 8)] if is_96 else [(17, 48, 7), (30, 58, 8)]
    rgb_tmp = rgba[:, :, :3].copy()
    for m_i, (mx, my, mw) in enumerate(moss_list):
        paint_ledge_moss(rgb_tmp, b_idx, mx, my, mw, seed + 300 + m_i * 37)
    for y in range(H):
        for x in range(W):
            if rgba[y, x, 3] == 255 and y > int(y_lip[x]) + 3:
                rgba[y, x, :3] = rgb_tmp[y, x]

    # 2) Paint lush semi-circular highland grass peninsula top (STRICTLY GRASS[0..5] so lobeEdge is exact!)
    for x in range(W):
        yt = int(y_top[x])
        yl = int(y_lip[x])
        yl_rt = int(y_lip[min(W - 1, x + 1)])
        u_x = (x - 31.5) / 31.5
        tu = float(lobe_u[x])

        for y in range(yt, yl + 1):
            cy_dome = 0.5 * (yt + yl)
            ry_dome = max(2.0, 0.5 * (yl - yt))
            ny_dome = (y - cy_dome) / ry_dome
            from_lip = yl - y  # 0 at bottom overhanging grass tip, 1..4 across plump overhanging bush!

            meadow_n = value_noise_2d(x, y, 4.6, 3.2, seed + 701)
            tuft_n = value_noise_2d(x, y, 2.3, 1.9, seed + 733)
            leaf_pair = hash2(x // 2, y // 2, seed + 743)
            blade = hash2(x, y * 3 + 7, seed + 757)

            if y == yt:
                # Crisp dark highland turf rim outlining the semi-circular top edge
                col = G_RGB[0] if (u_x > 0.25 or blade < 0.50) else G_RGB[1]
            elif from_lip == 0:
                # Scalloped overhanging bottom grass tips
                if u_x < 0.28 and 0.18 <= tu <= 0.62 and blade > 0.32:
                    col = G_RGB[3] if blade > 0.62 else G_RGB[2]
                elif u_x > 0.35 or tu > 0.72 or yl_rt < yl:
                    col = G_RGB[0]
                else:
                    col = G_RGB[1] if blade > 0.34 else G_RGB[0]
            elif from_lip == 1:
                if tu > 0.78 or u_x > 0.58:
                    col = G_RGB[1] if blade > 0.45 else G_RGB[0]
                elif u_x < 0.24 and tu < 0.56:
                    col = G_RGB[4] if blade > 0.42 else G_RGB[3]
                else:
                    col = G_RGB[3] if (u_x < 0.15 and leaf_pair > 0.48) else G_RGB[2]
            elif from_lip in (2, 3) and (y > yt + 1):
                # Plump sunlit bush crown right along the overhanging cliff brow (matches face-96-a!)
                if tu > 0.82 and from_lip == 2:
                    col = G_RGB[1] if u_x < 0.35 else G_RGB[0]
                elif u_x < 0.22 and tu < 0.58:
                    col = G_RGB[5] if (from_lip == 3 and (leaf_pair > 0.42 or blade > 0.50)) else G_RGB[4]
                elif u_x < 0.55:
                    col = G_RGB[4] if (tu < 0.48 and leaf_pair > 0.48) else G_RGB[3]
                else:
                    col = G_RGB[2] if leaf_pair > 0.40 else G_RGB[1]
            elif x in (0, W - 1):
                col = G_RGB[1] if x == 0 else G_RGB[0]
            else:
                # Lush 3D highland meadow interior with 2-3px clustered grass-blade brushwork
                lit = (
                    0.57
                    - 0.30 * u_x
                    - 0.14 * ny_dome
                    + (meadow_n - 0.5) * 0.42
                    + (tuft_n - 0.5) * 0.30
                    + (leaf_pair - 0.5) * 0.22
                )
                if y == yt + 1 and u_x < 0.28:
                    lit += 0.16
                gi = int(round(max(1.0, min(5.0, lit * 5.4))))
                col = G_RGB[gi]

            rgba[y, x] = (*col, 255)

    return rgba


# =============================================================================
# 4. corner.png (64x96 RGBA — 45° diagonal highland cliff bluff corner)
# =============================================================================

def render_corner() -> np.ndarray:
    """Render 64x96 RGBA 45-degree angled diagonal highland cliff bluff corner."""
    W, H = 64, 96
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    # 45-degree chamfered diamond bluff silhouette (x = 2..61)
    x_min, x_max = 2, 61
    prow_x = 31.5

    boulders = [
        # Sunlit southwest 45° facet boulders (left of prow)
        Boulder(cx=11.5, cy=27.0, rx=9.2,  ry=9.0,  z=1.20, tilt=0.32,  ridge_x=-0.10, shelf_y=-0.42, tone_bias=0.14),
        Boulder(cx=22.5, cy=34.0, rx=9.6,  ry=9.6,  z=1.32, tilt=0.30,  ridge_x=-0.12, shelf_y=-0.44, tone_bias=0.18),
        Boulder(cx=11.0, cy=46.5, rx=9.4,  ry=10.2, z=1.18, tilt=0.28,  ridge_x=-0.12, shelf_y=-0.42),
        Boulder(cx=22.0, cy=54.5, rx=10.2, ry=10.6, z=1.38, tilt=0.26,  ridge_x=-0.14, shelf_y=-0.43, tone_bias=0.16),
        Boulder(cx=12.5, cy=67.5, rx=9.6,  ry=11.8, z=1.14, tilt=0.24,  ridge_x=-0.12, shelf_y=-0.45),
        Boulder(cx=22.5, cy=76.5, rx=9.8,  ry=12.4, z=1.24, tilt=0.24,  ridge_x=-0.14, shelf_y=-0.45),
        # Central interlocking corner quoin buttress boulders straddling prow_x = 31.5!
        Boulder(cx=31.5, cy=40.5, rx=8.8,  ry=9.8,  z=1.52, tilt=0.02,  ridge_x=0.0,   shelf_y=-0.44, tone_bias=0.12),
        Boulder(cx=31.8, cy=61.0, rx=9.2,  ry=10.8, z=1.48, tilt=-0.02, ridge_x=-0.02, shelf_y=-0.42),
        Boulder(cx=31.5, cy=82.5, rx=9.6,  ry=12.6, z=1.36, tilt=0.0,   ridge_x=0.0,   shelf_y=-0.45),
        # Shaded southeast 45° facet boulders (right of prow)
        Boulder(cx=41.5, cy=34.5, rx=9.6,  ry=9.6,  z=1.26, tilt=-0.30, ridge_x=-0.18, shelf_y=-0.42),
        Boulder(cx=52.5, cy=27.5, rx=9.2,  ry=9.0,  z=1.14, tilt=-0.32, ridge_x=-0.18, shelf_y=-0.40),
        Boulder(cx=42.0, cy=54.0, rx=10.0, ry=10.6, z=1.30, tilt=-0.28, ridge_x=-0.18, shelf_y=-0.42),
        Boulder(cx=52.5, cy=46.5, rx=9.4,  ry=10.2, z=1.16, tilt=-0.28, ridge_x=-0.20, shelf_y=-0.40),
        Boulder(cx=41.5, cy=76.0, rx=9.8,  ry=12.4, z=1.20, tilt=-0.24, ridge_x=-0.18, shelf_y=-0.45),
        Boulder(cx=51.5, cy=67.5, rx=9.4,  ry=11.6, z=1.10, tilt=-0.24, ridge_x=-0.20, shelf_y=-0.45),
    ]

    seed = 617
    b_idx, b_margin, b_grain, b_micro = eval_nonperiodic_boulders(W, H, boulders, seed)

    y_top_arr = np.zeros(W, dtype=np.int32)
    y_lip_arr = np.zeros(W, dtype=np.int32)
    y_bot_arr = np.zeros(W, dtype=np.int32)

    corner_lobes = [
        (1,  14, 2.2),
        (12, 25, 2.6),
        (23, 39, 3.0),  # central prow bush straddling prow_x = 31.5 cleanly!
        (37, 50, 2.5),
        (48, 62, 2.0),
    ]

    for x in range(x_min, x_max + 1):
        d = abs(x - prow_x)
        yt = int(round(1.0 + d * 0.46))
        best_tuft = 0.0
        best_tu = 0.5
        for x0, x1, amp in corner_lobes:
            if x0 <= x <= x1:
                tu = (x - x0) / max(1.0, float(x1 - x0))
                val = amp * math.sin(math.pi * min(1.0, max(0.0, tu ** 0.84)))
                if val > best_tuft:
                    best_tuft = val
                    best_tu = tu
        jag = (hash2(x, 9, 631) - 0.5) * 0.70
        yl = int(round(29.8 - d * 0.42 + best_tuft + jag))
        yl = max(yt + 4, yl)
        yb = min(H - 1, int(round(94.5 - d * 0.52)))

        y_top_arr[x] = yt
        y_lip_arr[x] = yl
        y_bot_arr[x] = yb

        is_east = x > prow_x
        u_flat = (x - prow_x) / 30.0  # smooth horizontal gradient for flat plateau top (ZERO vertical crease!)
        facet_bias = -1.28 if is_east else 0.42
        if abs(x - prow_x) < 2.2:
            facet_bias = 0.72 if x < prow_x else -0.65

        for y in range(yt, yb + 1):
            if y <= yl:
                # Flat horizontal highland grass plateau cap with plump overhanging 45° chevron bushes
                meadow_n = value_noise_2d(x, y, 4.4, 3.2, 653)
                tuft_n = value_noise_2d(x, y, 2.2, 1.9, 661)
                leaf_pair = hash2(x // 2, y // 2, 673)
                blade = hash2(x, y * 5 + 1, 677)
                from_lip = yl - y

                if y == yt:
                    col = G_RGB[0] if (u_flat > 0.22 or blade < 0.48) else G_RGB[1]
                elif from_lip == 0:
                    if not is_east and 0.20 <= best_tu <= 0.62 and blade > 0.35:
                        col = G_RGB[3] if blade > 0.65 else G_RGB[2]
                    elif is_east and u_flat > 0.25:
                        col = G_RGB[0]
                    else:
                        col = G_RGB[1] if blade > 0.38 else G_RGB[0]
                elif from_lip == 1:
                    if u_flat < 0.18 and best_tu < 0.60:
                        col = G_RGB[4] if blade > 0.48 else G_RGB[3]
                    elif u_flat > 0.45 or best_tu > 0.78:
                        col = G_RGB[1] if blade > 0.45 else G_RGB[0]
                    else:
                        col = G_RGB[2] if blade > 0.32 else G_RGB[1]
                elif from_lip in (2, 3) and y > yt + 1:
                    if u_flat < 0.25 and best_tu < 0.60:
                        col = G_RGB[5] if (from_lip == 3 and leaf_pair > 0.44) else G_RGB[4]
                    elif u_flat < 0.60:
                        col = G_RGB[4] if (best_tu < 0.48 and blade > 0.45) else G_RGB[3]
                    else:
                        col = G_RGB[2]
                elif x in (x_min, x_max):
                    col = G_RGB[1] if not is_east else G_RGB[0]
                else:
                    # Continuous flat meadow across x=31.5 — zero pyramid crease!
                    lit = (
                        0.60
                        - 0.20 * u_flat
                        - (y - yt) / max(8.0, float(yl - yt)) * 0.14
                        + (meadow_n - 0.5) * 0.42
                        + (tuft_n - 0.5) * 0.28
                        + (leaf_pair - 0.5) * 0.22
                    )
                    if y == yt + 1 and u_flat < 0.15:
                        lit += 0.14
                    gi = int(round(max(1.0, min(5.0, lit * 5.3))))
                    col = G_RGB[gi]
                rgba[y, x] = (*col, 255)
                continue

            # Rock cliff facets below 45° chevron grass lip
            rel_y = y - (yl + 1)
            foot_dist = yb - y
            base_depth = max(0.0, (10.5 - foot_dist) / 10.5)

            if rel_y == 0:
                col = V_RGB[0] if is_east else V_RGB[1]
                rgba[y, x] = (*col, 255)
                continue
            if rel_y == 1:
                col = V_RGB[1] if is_east else V_RGB[2]
                rgba[y, x] = (*col, 255)
                continue

            bi = int(b_idx[y, x])
            b = boulders[bi]
            margin = float(b_margin[y, x])
            grain = float(b_grain[y, x])
            micro = float(b_micro[y, x])

            bi_up1 = int(b_idx[max(0, y - 1), x])
            bi_up2 = int(b_idx[max(0, y - 2), x])
            bi_dn1 = int(b_idx[min(H - 1, y + 1), x])
            dx = (x - b.cx) / b.rx
            dy = (y - b.cy) / b.ry

            fissure_thresh = 1.00 + (0.28 if dy > 0.28 else 0.0)
            if margin < fissure_thresh:
                if margin < 0.44 or base_depth > 0.55:
                    col = V_RGB[0] if (margin < 0.22 or base_depth > 0.78) else V_RGB[1]
                elif margin < 0.80:
                    col = V_RGB[1] if (is_east or base_depth > 0.28) else V_RGB[2]
                else:
                    col = V_RGB[2] if is_east else V_RGB[3]
                rgba[y, x] = (*col, 255)
                continue

            if bi_up1 != bi and boulders[bi_up1].z >= b.z - 0.04:
                rgba[y, x] = (*(V_RGB[0] if (is_east or base_depth > 0.45) else V_RGB[1]), 255)
                continue
            if bi_up2 != bi and boulders[bi_up2].z > b.z + 0.03:
                rgba[y, x] = (*(V_RGB[1] if is_east else V_RGB[2]), 255)
                continue

            ridge_curve = b.ridge_x - dy * b.tilt * 0.30
            shelf_curve = b.shelf_y + dx * 0.14
            # Diagonal 45° rock strata following the two angled cliff planes!
            diag_slope = -0.85 if not is_east else 0.85
            strata_y = dy * 4.2 + dx * diag_slope + b.cy * 0.11
            strata_step = math.sin(strata_y) * 0.52

            if dy < shelf_curve:
                shade = 5.05 + (shelf_curve - dy) * 1.35 + strata_step * 0.42
            elif dx < ridge_curve:
                shade = 4.15 - (dy - shelf_curve) * 1.38 + strata_step * 0.65
            else:
                flank_t = (dx - ridge_curve) / max(0.35, 1.0 - ridge_curve)
                shade = 3.20 - flank_t * 1.95 - max(0.0, dy) * 1.40 + strata_step * 0.62

            shade += facet_bias + b.tone_bias * 1.15 + grain * 1.08 + micro * 0.48
            if x in (x_min, x_max):
                shade -= 0.85
            if bi_dn1 != bi and dy > 0.35:
                shade = min(shade, 0.95 + facet_bias * 0.4 + grain * 0.35)
            if base_depth > 0.0:
                shade = shade * max(0.0, 1.0 - base_depth * 0.88) - base_depth * 4.40

            rgba[y, x] = (*shade_to_rock_violet(shade), 255)

    # Cohesive moss tuft on sunlit southwest 45° shelf
    rgb_tmp = rgba[:, :, :3].copy()
    paint_ledge_moss(rgb_tmp, b_idx, 18, 45, 7, 683)
    for y in range(32, 60):
        for x in range(12, 26):
            if rgba[y, x, 3] == 255:
                rgba[y, x, :3] = rgb_tmp[y, x]

    return rgba


# =============================================================================
# 5. side.png (32x96 RGBA — 0..15 sunlit west flank, 16..31 shaded east flank)
# =============================================================================

def render_side(face_ref: np.ndarray) -> np.ndarray:
    """Render 32x96 RGBA cliff side flanks matching face-96 row tiers & rock lighting."""
    W, H = 32, 96
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    # Derive natural craggy outer edge indentations on x=0 (west) and x=31 (east)
    boulders_side = [
        Boulder(cx=8.5,  cy=16.5, rx=8.2, ry=9.0,  z=1.28, tilt=-0.10, ridge_x=-0.05, shelf_y=-0.42, tone_bias=0.22),
        Boulder(cx=9.0,  cy=37.5, rx=8.6, ry=10.8, z=1.42, tilt=0.12,  ridge_x=-0.08, shelf_y=-0.44, tone_bias=0.26),
        Boulder(cx=8.0,  cy=58.5, rx=8.4, ry=10.4, z=1.32, tilt=-0.12, ridge_x=-0.06, shelf_y=-0.43, tone_bias=0.18),
        Boulder(cx=9.0,  cy=80.5, rx=8.8, ry=15.0, z=1.20, tilt=0.10,  ridge_x=-0.08, shelf_y=-0.46, tone_bias=0.12),
        Boulder(cx=23.5, cy=17.0, rx=8.2, ry=9.2,  z=1.24, tilt=0.12,  ridge_x=-0.22, shelf_y=-0.40),
        Boulder(cx=23.0, cy=38.5, rx=8.6, ry=10.6, z=1.36, tilt=-0.10, ridge_x=-0.24, shelf_y=-0.42),
        Boulder(cx=24.0, cy=59.0, rx=8.4, ry=10.4, z=1.28, tilt=0.11,  ridge_x=-0.22, shelf_y=-0.42),
        Boulder(cx=23.0, cy=80.5, rx=8.8, ry=15.0, z=1.18, tilt=-0.10, ridge_x=-0.24, shelf_y=-0.45),
    ]
    b_idx, b_margin, b_grain, b_micro = eval_nonperiodic_boulders(W, H, boulders_side, 719)

    for y in range(H):
        # Craggy 1px outer silhouette notches at boulder joints on x=0 and x=31
        west_notch = (y in (0, 9, 10, 26, 27, 48, 49, 69, 70, 94, 95))
        east_notch = (y in (0, 9, 10, 27, 28, 49, 50, 70, 71, 94, 95))

        for x in range(W):
            is_east = (x >= 16)
            if (x == 0 and west_notch) or (x == 31 and east_notch):
                continue  # binary transparent crag indentation!

            lip_y = 6 + int(round(1.4 * math.sin((x % 16) * 0.45 + (1.2 if is_east else 0.3))))
            if y <= lip_y:
                blade = hash2(x, y * 3 + 5, 739)
                if not is_east:
                    # Sunlit west grass lip
                    if y == 0 or x == 0 or (x == 1 and west_notch):
                        col = G_RGB[1] if y > 0 else G_RGB[2]
                    elif y == lip_y:
                        col = G_RGB[1] if blade > 0.4 else G_RGB[0]
                    elif y <= 2:
                        col = G_RGB[5] if blade > 0.35 else G_RGB[4]
                    else:
                        col = G_RGB[4] if (x < 10 and blade > 0.42) else G_RGB[3]
                else:
                    # Shaded east grass lip
                    if y == 0 or x == 31 or (x == 30 and east_notch):
                        col = G_RGB[0]
                    elif y == lip_y:
                        col = G_RGB[0]
                    elif y <= 2:
                        col = G_RGB[3] if blade > 0.48 else G_RGB[2]
                    else:
                        col = G_RGB[2] if blade > 0.52 else G_RGB[1]
                rgba[y, x] = (*col, 255)
                continue

            if y <= lip_y + 2:
                col = V_RGB[0] if (y == lip_y + 1 or is_east) else V_RGB[1]
                rgba[y, x] = (*col, 255)
                continue

            bi = int(b_idx[y, x])
            b = boulders_side[bi]
            margin = float(b_margin[y, x])
            grain = float(b_grain[y, x])
            micro = float(b_micro[y, x])
            bi_up1 = int(b_idx[max(0, y - 1), x])
            bi_dn1 = int(b_idx[min(H - 1, y + 1), x])

            dx = (x - b.cx) / b.rx
            dy = (y - b.cy) / b.ry
            base_depth = max(0.0, (y - 85.5) / 9.2)

            if margin < 1.02 or (bi_up1 != bi and boulders_side[bi_up1].z >= b.z - 0.05):
                col = V_RGB[0] if (margin < 0.38 or base_depth > 0.55 or is_east) else V_RGB[1]
                rgba[y, x] = (*col, 255)
                continue

            strata = math.sin(dy * 4.3 + dx * 0.8 + b.cy * 0.13) * 0.52
            if not is_east:
                # Warm sunlit west-turning boulders
                shade = 4.55 - max(0.0, dy + 0.35) * 1.25 - max(0.0, dx - 0.15) * 1.15 + strata
                if x <= 2 and y < 84:
                    shade += 0.45  # bright west rim catching sun
            else:
                # Shaded east-turning boulders
                shade = 2.05 - max(0.0, dy + 0.35) * 1.10 - max(0.0, dx + 0.25) * 0.95 + strata * 0.75
                if x >= 29:
                    shade -= 0.65

            shade += b.tone_bias + grain * 1.05 + micro * 0.45
            if bi_dn1 != bi and dy > 0.35:
                shade = min(shade, 0.85 if not is_east else 0.15)
            if base_depth > 0.0:
                shade = shade * max(0.0, 1.0 - base_depth * 0.88) - base_depth * 4.35

            # Blend innermost 2px smoothly toward face_ref seam tones for harmonious adjacency
            if x in (14, 15):
                ref_rgb = tuple(int(v) for v in face_ref[y, x - 14, :3])
                if x == 15:
                    rgba[y, x] = (*ref_rgb, 255)
                    continue
            rgba[y, x] = (*shade_to_rock_violet(shade), 255)

    return rgba


# =============================================================================
# 6. rim.png (48x16 RGBA — 0..15 North, 16..31 West, 32..47 East)
# =============================================================================

def render_rim() -> np.ndarray:
    """Render 48x16 RGBA plateau grass top rim matching sheerPaint.ts exact coordinates."""
    W, H = 48, 16
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    # 1) North top edge: x = 0..15 (periodic mod 16), y = 0 (outer rim) .. fading transparent below y=5
    north_depths = [5, 5, 4, 4, 5, 6, 5, 4, 4, 5, 5, 4, 3, 4, 5, 5]
    for x in range(16):
        max_y = north_depths[x]  # strictly <= 6, so y >= 6 is transparent (y=6 only at 1 tuft tip -> < y=6 or <=5!)
        max_y = min(5, max_y)    # prompt: "fading to transparent below y=6" -> opaque in y=0..5, transparent y=6..15!
        n_wave = value_noise_periodic_x(x, 1.5, 16, 4.0, 3.0, 811)
        for y in range(max_y + 1):
            b = hash2(x, y, 821)
            if y == 0:
                # Crisp dark outer north turf rim separating plateau from distant ground
                col = G_RGB[0] if b > 0.25 else V_RGB[3]
            elif y == 1:
                col = G_RGB[5] if (n_wave > 0.42 or b > 0.48) else G_RGB[4]
            elif y == 2:
                col = G_RGB[4] if (n_wave > 0.38 and b > 0.32) else G_RGB[3]
            elif y == max_y:
                col = G_RGB[2] if b > 0.45 else G_RGB[3]
            else:
                col = G_RGB[3] if b > 0.35 else G_RGB[2]
            rgba[y, x] = (*col, 255)

    # 2) West top edge: x = 16..31 (x=16 outer rim, fading right), periodic in y mod 16
    west_widths = [5, 5, 4, 4, 5, 5, 4, 3, 4, 5, 5, 4, 4, 5, 4, 5]
    for y in range(16):
        max_dx = west_widths[y]  # dx = 0..5 -> x = 16..21, transparent x = 22..31
        w_wave = value_noise_periodic_y(1.5, y, 16, 3.0, 4.0, 839)
        for dx in range(max_dx + 1):
            x = 16 + dx
            b = hash2(dx, y, 853)
            if dx == 0:
                col = G_RGB[0] if b > 0.22 else V_RGB[3]
            elif dx == 1:
                col = G_RGB[5] if (w_wave > 0.38 or b > 0.40) else G_RGB[4]
            elif dx == 2:
                col = G_RGB[4] if b > 0.35 else G_RGB[3]
            elif dx == max_dx:
                col = G_RGB[3] if b > 0.45 else G_RGB[2]
            else:
                col = G_RGB[3] if b > 0.40 else G_RGB[2]
            rgba[y, x] = (*col, 255)

    # 3) East top edge: x = 32..47 (x=47 outer rim, fading left), periodic in y mod 16
    east_widths = [5, 4, 4, 5, 5, 4, 4, 5, 4, 3, 4, 5, 5, 4, 4, 5]
    for y in range(16):
        max_de = east_widths[y]  # de = 0..5 -> x = 47..42, transparent x = 32..41
        e_wave = value_noise_periodic_y(1.5, y, 16, 3.0, 4.0, 863)
        for de in range(max_de + 1):
            x = 47 - de
            b = hash2(de, y, 877)
            if de == 0:
                col = V_RGB[3] if b > 0.45 else G_RGB[0]
            elif de == 1:
                col = G_RGB[3] if (e_wave > 0.55 and b > 0.45) else G_RGB[2]
            elif de == 2:
                col = G_RGB[2] if b > 0.38 else G_RGB[1]
            elif de == max_de:
                col = G_RGB[2] if b > 0.52 else G_RGB[1]
            else:
                col = G_RGB[1] if b < 0.45 else G_RGB[2]
            rgba[y, x] = (*col, 255)

    return rgba


# =============================================================================
# 7. drop.png (64x48 RGBA — chasm underside fading to #0e0a12 & transparent)
# =============================================================================

def render_drop() -> np.ndarray:
    """Render 64x48 RGBA horizontally seamless chasm underside fading cleanly near y=36..47."""
    W, H = 64, 48
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    boulders_drop = [
        Boulder(cx=1.5,  cy=7.0,  rx=11.4, ry=10.5, z=1.20, tilt=0.10,  ridge_x=-0.15, shelf_y=-0.45, seam_shared=True),
        Boulder(cx=21.0, cy=8.5,  rx=11.8, ry=11.2, z=1.28, tilt=-0.12, ridge_x=-0.14, shelf_y=-0.45),
        Boulder(cx=43.0, cy=7.5,  rx=12.2, ry=10.8, z=1.24, tilt=0.11,  ridge_x=-0.16, shelf_y=-0.45),
        Boulder(cx=11.5, cy=23.5, rx=10.6, ry=13.2, z=1.26, tilt=0.08,  ridge_x=-0.16, shelf_y=-0.46),
        Boulder(cx=32.5, cy=25.0, rx=12.0, ry=14.4, z=1.34, tilt=-0.09, ridge_x=-0.15, shelf_y=-0.46),
        Boulder(cx=53.0, cy=23.0, rx=10.8, ry=12.8, z=1.22, tilt=0.10,  ridge_x=-0.15, shelf_y=-0.46, seam_shared=True),
    ]

    # Periodic craggy rock-root stalactite silhouette in y = 34..46
    root_lobes = [
        (-4, 9,  42.0),
        (7,  20, 44.5),
        (18, 28, 39.5),
        (26, 40, 46.0),
        (38, 49, 41.0),
        (47, 60, 44.0),
        (60, 73, 42.0),
    ]
    taper_y = np.zeros(W, dtype=np.int32)
    for x in range(W):
        best_ty = 34.0
        for x0, x1, peak_y in root_lobes:
            for xt in (x, x + 64, x - 64):
                if x0 <= xt <= x1:
                    u = (xt - x0) / max(1.0, float(x1 - x0))
                    ty = 34.0 + (peak_y - 34.0) * math.sin(math.pi * min(1.0, max(0.0, u)))
                    best_ty = max(best_ty, ty)
        jag = (value_noise_periodic_x(x, 3.0, 64, 3.2, 2.5, 919) - 0.5) * 2.2
        taper_y[x] = max(34, min(46, int(round(best_ty + jag))))

    for y in range(H):
        for x in range(W):
            max_y = int(taper_y[x])
            if y > max_y:
                continue

            bi, bs, ss, margin, si, grain, micro = boulder_field(x, y, boulders_drop, 929)
            b = boulders_drop[bi]
            dx = wrap_dx(x, b.cx, W) / b.rx
            dy = (y - b.cy) / b.ry

            depth_t = y / 37.0  # 0 at top cliff foot -> 1.0 in deep void

            if y >= 33 or margin < 0.88:
                if y >= 35 or margin < 0.42 or depth_t > 0.88:
                    col = V_RGB[0]
                elif y >= 26 or margin < 0.72:
                    col = V_RGB[1]
                else:
                    col = V_RGB[2]
                rgba[y, x] = (*col, 255)
                continue

            # Dark violet-umber under-cliff rock roots receding naturally into #0e0a12 abyss
            shade = (
                1.48
                - depth_t * 2.45
                - max(0.0, dx) * 0.75
                - max(0.0, dy) * 0.55
                + grain * 0.78
                + micro * 0.32
            )
            if y <= 2:
                # Match grounded foot shadow at bottom of cliff face while keeping rock root ribs visible
                shade = min(shade, 0.25 + grain * 0.45)

            col = shade_to_rock_violet(min(1.65, shade))
            rgba[y, x] = (*col, 255)

    return rgba


# =============================================================================
# 8. falls.png (192x64 RGBA — 4 frames x 48px wide waterfall with locked WATER ramp)
# =============================================================================

def render_falls() -> np.ndarray:
    """Render 192x64 RGBA 4-frame animated waterfall using locked 6-color WATER_HEX ramp."""
    FW, H, FRAMES = 48, 64, 4
    rgba = np.zeros((H, FW * FRAMES, 4), dtype=np.uint8)

    # Distinct cascading water streams & discrete animated falling foam streaks (period 32!)
    ribbon_centers = [
        (10.2, 2.2, 1.05, 0),
        (16.0, 2.7, 1.25, 1),
        (22.8, 3.0, 1.28, 2),
        (29.2, 2.5, 1.02, 3),
        (34.8, 2.1, 0.76, 1),
    ]
    # Falling aerated foam bolts (x_center, half_w, y_start_in_32, length, tone_boost)
    foam_bolts = [
        (10.5, 1.3, 2,  11, 1.35),
        (15.8, 1.7, 14, 13, 1.50),
        (22.5, 1.9, 6,  14, 1.55),
        (22.8, 1.4, 23, 9,  1.25),
        (29.0, 1.5, 18, 12, 1.35),
        (34.2, 1.2, 9,  10, 0.95),
        (13.2, 1.1, 25, 8,  1.10),
    ]

    # Airy overlapping mist puffs at plunge base (y = 48..63, x_local = 2..45)
    base_puffs = [
        (6.8,  56.8, 5.2, 4.6, 0.92),
        (13.8, 55.2, 6.6, 5.8, 1.08),
        (22.5, 54.5, 7.8, 6.8, 1.20),
        (31.5, 55.4, 6.8, 5.8, 1.04),
        (39.8, 57.0, 5.4, 4.5, 0.86),
    ]

    for f in range(FRAMES):
        x_off = f * FW
        phase_y = f * 8  # exact 8px downward motion per frame over 32px repeat!
        phase_ang = (2.0 * math.pi * f) / FRAMES

        # 1) Crest & Body: y = 0..47, water column strictly in x_local = 7..40
        for y in range(0, 48):
            for xl in range(7, 41):
                u_x = (xl - 7.0) / 33.0
                py = (y - 16 - phase_y) % 32
                ang_y = 2.0 * math.pi * py / 32.0

                rib_val = 0.0
                ch_groove = 1.0
                for rc, rw, ramp_boost, p_idx in ribbon_centers:
                    wobble = 0.45 * math.sin(ang_y + p_idx * 1.7)
                    d_rib = abs(xl - (rc + wobble)) / rw
                    ch_groove = min(ch_groove, d_rib)
                    if d_rib < 1.25:
                        rib_val = max(rib_val, (1.0 - d_rib * 0.78) * ramp_boost)

                # Discrete downward-sliding white foam bolts for unmistakable 4-frame cascade motion!
                bolt_val = 0.0
                for bx, bw, by0, blen, bboost in foam_bolts:
                    dx_b = abs(xl - bx) / bw
                    if dx_b < 1.15:
                        dy_b = (py - by0) % 32
                        if dy_b < blen:
                            v_env = math.sin(math.pi * (dy_b + 0.5) / blen)
                            bolt_val = max(bolt_val, (1.0 - dx_b * 0.75) * v_env * bboost)

                chute_n = value_noise_periodic_y(xl, py, 32, 2.4, 6.4, 1103)

                if y < 4:
                    accel = y / 4.0
                    tone = 0.95 + accel * 1.45 + rib_val * 1.35 - max(0.0, u_x - 0.62) * 2.1 + (chute_n - 0.5) * 0.5
                elif y < 16:
                    # Sculpted foaming waterfall crest (y = 4..15): distinct water tongues spilling between boulders!
                    crest_t = (y - 4.0) / 11.0
                    lip_arch = math.sin(math.pi * min(1.0, crest_t ** 0.78))
                    # Channel troughs between ribbons let rich #5688be/#8abbe3 azure water show through the white crest!
                    trough = -1.25 if ch_groove > 0.82 else 0.0
                    tongue_anim = 0.48 * math.sin(xl * 0.62 - phase_ang)
                    tone = (
                        2.15
                        + lip_arch * 1.85
                        + rib_val * 1.45
                        + bolt_val * 0.55
                        + trough
                        + tongue_anim * (1.0 - crest_t * 0.35)
                        - max(0.0, u_x - 0.60) * 2.35
                    )
                    if xl == 7 and 5 <= y <= 14:
                        tone = max(tone, 3.6)
                    elif xl >= 39:
                        tone = min(tone, 1.3 if xl == 39 else 0.4)
                else:
                    # Vertical cascading water column (y = 16..47, 32px seamless vertical repeat!)
                    if xl == 7:
                        tone = 3.10 + 0.65 * bolt_val
                    elif xl == 40:
                        tone = 0.25 + 0.35 * chute_n
                    elif xl >= 38:
                        tone = 0.95 + 0.55 * chute_n - (xl - 38) * 0.45
                    else:
                        tone = (
                            1.65
                            + rib_val * 1.55
                            + bolt_val * 1.95
                            + (chute_n - 0.48) * 1.05
                            - max(0.0, u_x - 0.58) * 1.45
                        )
                        if ch_groove > 0.88 and bolt_val < 0.15:
                            tone -= 0.95  # deep indigo/slate water chute between foaming streams

                wi = int(round(max(0.0, min(5.0, tone))))
                rgba[y, x_off + xl] = (*W_RGB[wi], 255)

        # 2) Billowing scalloped mist & splash foam cloud at y = 48..63 expanding out to x_local = 2..45
        for y in range(48, 64):
            for xl in range(2, 46):
                best_d = -1.0
                best_lit = -1.0
                for p_i, (px, py_c, rx, ry, boost) in enumerate(base_puffs):
                    ang = phase_ang + p_i * 1.45
                    cx = px + 1.05 * math.cos(ang)
                    cy = py_c + 0.95 * math.sin(ang)
                    nx = (xl - cx) / rx
                    ny = (y - cy) / ry
                    d2 = nx * nx + ny * ny
                    val = (1.0 - d2) * boost
                    if val > best_d:
                        best_d = val
                        best_lit = (-0.36 * nx - 0.76 * ny + 0.64) * boost

                in_col = (7 <= xl <= 40 and y <= 53)
                col_feed = (1.0 - (y - 48.0) / 6.0) * 0.52 if in_col else 0.0

                density = max(best_d, col_feed)
                if density <= 0.08:
                    continue  # crisp scalloped rounded puff bottom & transparent outer corners!

                mist_n = value_noise_2d(xl + f * 13, y, 2.6, 2.2, 1151)
                u_x = (xl - 23.5) / 22.0
                tone = (
                    2.65
                    + best_lit * 2.55
                    + col_feed * 1.35
                    - max(0.0, (y - 58.0) / 5.5) * 1.35
                    - max(0.0, u_x - 0.38) * 1.05
                    + (mist_n - 0.5) * 0.78
                )
                if y <= 52 and 8 <= xl <= 37 and density > 0.30:
                    tone += 0.65
                wi = int(round(max(0.0, min(5.0, tone))))
                rgba[y, x_off + xl] = (*W_RGB[wi], 255)

    return rgba


# =============================================================================
# 9. cave-upper.png (32x32 RGBA) & cave-lower.png (32x48 RGBA)
# =============================================================================

def render_cave_pair() -> tuple[np.ndarray, np.ndarray]:
    """Render unified 32x80 sculpted highland boulder cavern arch split into upper (32x32) & lower (32x48)."""
    W, H = 32, 80
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    cx_arch = 15.5

    # Thick monumental overarching cliff boulders & heavy Romanesque cavern voussoirs
    cave_boulders = [
        # Upper crag hood & keystone (y = 2..24 in cave-upper)
        Boulder(cx=15.5, cy=10.5, rx=7.4, ry=8.4, z=1.58, tilt=0.0,   ridge_x=-0.12, shelf_y=-0.44, tone_bias=0.22),
        Boulder(cx=6.5,  cy=13.5, rx=6.8, ry=8.2, z=1.42, tilt=-0.20, ridge_x=-0.10, shelf_y=-0.42, tone_bias=0.16),
        Boulder(cx=24.8, cy=13.5, rx=6.8, ry=8.2, z=1.38, tilt=0.20,  ridge_x=-0.18, shelf_y=-0.40),
        Boulder(cx=5.0,  cy=25.5, rx=6.2, ry=7.8, z=1.46, tilt=-0.14, ridge_x=-0.08, shelf_y=-0.42, tone_bias=0.14),
        Boulder(cx=26.8, cy=25.5, rx=6.2, ry=7.8, z=1.40, tilt=0.14,  ridge_x=-0.20, shelf_y=-0.40),
        # Sturdy lower jamb pillars (y = 33..79 in cave-lower)
        Boulder(cx=4.5,  cy=41.5, rx=6.0, ry=9.0, z=1.42, tilt=-0.08, ridge_x=-0.06, shelf_y=-0.42, tone_bias=0.14),
        Boulder(cx=27.2, cy=41.5, rx=6.0, ry=9.0, z=1.36, tilt=0.08,  ridge_x=-0.22, shelf_y=-0.40),
        Boulder(cx=4.2,  cy=57.5, rx=6.2, ry=9.4, z=1.38, tilt=0.06,  ridge_x=-0.08, shelf_y=-0.43, tone_bias=0.10),
        Boulder(cx=27.5, cy=57.5, rx=6.2, ry=9.4, z=1.32, tilt=-0.06, ridge_x=-0.22, shelf_y=-0.42),
        Boulder(cx=5.0,  cy=73.5, rx=6.8, ry=8.6, z=1.26, tilt=-0.05, ridge_x=-0.10, shelf_y=-0.45),
        Boulder(cx=26.8, cy=73.5, rx=6.8, ry=8.6, z=1.22, tilt=0.05,  ridge_x=-0.22, shelf_y=-0.45),
    ]
    b_idx, b_margin, b_grain, b_micro = eval_nonperiodic_boulders(W, H, cave_boulders, 1217)

    for y in range(H):
        for x in range(W):
            dx_c = x - cx_arch

            # 1) Outer ragged boulder arch silhouette
            if y < 34:
                hood_nx = dx_c / 15.8
                hood_ny = (y - 31.5) / 29.8
                hood_r = math.sqrt(hood_nx * hood_nx + max(0.0, -hood_ny) ** 2)
                crag_jit = (value_noise_2d(x, y, 3.6, 3.2, 1231) - 0.5) * 0.11
                if hood_r + crag_jit > 1.02:
                    continue
            else:
                side_notch_l = (x == 0 and y in (34, 35, 50, 51, 67, 68))
                side_notch_r = (x == 31 and y in (35, 36, 51, 52, 68, 69))
                if side_notch_l or side_notch_r:
                    continue

            # 2) Balanced Romanesque cavern mouth: arch crown at y=21 (in cave-upper), threshold floor at y=71!
            arch_spring_y = 37.0
            if y < arch_spring_y:
                in_nx = dx_c / 8.6
                in_ny = (y - arch_spring_y) / 16.0
                inner_d = math.sqrt(in_nx * in_nx + in_ny * in_ny)
                in_opening = (inner_d < 1.0)
                reveal_band = (1.0 <= inner_d < 1.20)
            else:
                wob = 0.45 * math.sin(y * 0.26)
                half_open = 8.2 + wob
                in_opening = (abs(dx_c) < half_open and y < 71)
                reveal_band = (half_open <= abs(dx_c) < half_open + 1.9 and y < 73)

            if in_opening:
                if y >= 68:
                    # Recessed cave floor darkness receding into portal
                    th_n = hash2(x, y, 1249)
                    col = V_RGB[2] if (y >= 70 and th_n > 0.38) else (V_RGB[1] if y >= 69 else V_RGB[0])
                else:
                    # Pitch-violet cavern void (#0e0a12 / #14101c) with subtle inner rock wall step on right
                    if dx_c > 5.6 and 36 <= y <= 65 and hash2(x, y // 2, 1259) > 0.30:
                        col = V_RGB[2] if dx_c > 6.8 else V_RGB[1]
                    elif y < 27 or dx_c < 3.5:
                        col = V_RGB[0]
                    else:
                        col = V_RGB[1]
                rgba[y, x] = (*col, 255)
                continue

            # 3) Worn stone/earth cavern entrance threshold floor (y = 71..79, x = 6..25)
            if y >= 71 and 6 <= x <= 25:
                gr = hash2(x // 2, y, 1277)
                if y == 71:
                    col = S_RGB[2] if (10 <= x <= 20 and gr > 0.35) else S_RGB[1]
                elif y == 72:
                    col = S_RGB[3] if (11 <= x <= 19 and gr > 0.42) else S_RGB[2]
                elif y == 73:
                    col = S_RGB[1] if (9 <= x <= 21 and gr > 0.32) else S_RGB[0]
                elif y == 74:
                    col = S_RGB[0] if (8 <= x <= 22) else R_RGB[0]
                elif y in (75, 76):
                    col = V_RGB[3] if (y == 75 and gr > 0.35) else V_RGB[2]
                else:
                    col = V_RGB[1] if y <= 78 else V_RGB[0]
                rgba[y, x] = (*col, 255)
                continue

            # 4) Sculpted stone voussoirs & jamb boulders
            bi = int(b_idx[y, x])
            b = cave_boulders[bi]
            margin = float(b_margin[y, x])
            grain = float(b_grain[y, x])
            micro = float(b_micro[y, x])
            bi_up1 = int(b_idx[max(0, y - 1), x])
            bi_dn1 = int(b_idx[min(H - 1, y + 1), x])

            dx = (x - b.cx) / b.rx
            dy = (y - b.cy) / b.ry
            base_depth = max(0.0, (y - 71.5) / 8.2)

            if margin < 0.96 or (bi_up1 != bi and cave_boulders[bi_up1].z >= b.z - 0.04):
                col = V_RGB[0] if (margin < 0.38 or base_depth > 0.55) else V_RGB[1]
                rgba[y, x] = (*col, 255)
                continue

            if reveal_band:
                if y < 31 or dx_c < 0:
                    col = V_RGB[1] if y < 27 else V_RGB[2]
                else:
                    col = R_RGB[4] if (35 <= y <= 65 and grain > -0.1) else R_RGB[2]
                if base_depth > 0.4:
                    col = V_RGB[1]
                rgba[y, x] = (*col, 255)
                continue

            strata = math.sin(dy * 4.0 + dx * 0.75 + b.cy * 0.14) * 0.48
            shelf_curve = b.shelf_y + dx * 0.12
            ridge_curve = b.ridge_x - dy * b.tilt * 0.25

            if dy < shelf_curve:
                shade = 5.20 + (shelf_curve - dy) * 1.30 + strata * 0.4
            elif dx < ridge_curve:
                shade = 4.25 - (dy - shelf_curve) * 1.35 + strata * 0.6
            else:
                flank_t = (dx - ridge_curve) / max(0.35, 1.0 - ridge_curve)
                shade = 3.15 - flank_t * 2.05 - max(0.0, dy) * 1.35 + strata * 0.55

            if dx_c > 5.0:
                shade -= 0.55
            elif dx_c < -4.0 and y < 65:
                shade += 0.32

            shade += b.tone_bias * 1.15 + grain * 1.05 + micro * 0.45
            if bi_dn1 != bi and dy > 0.35:
                shade = min(shade, 0.90)
            if base_depth > 0.0:
                shade = shade * max(0.0, 1.0 - base_depth * 0.86) - base_depth * 4.10

            rgba[y, x] = (*shade_to_rock_violet(shade), 255)

    # Lush overhanging moss tufts draped over the cavern arch brow & left jamb ledge
    moss_pixels = [
        (6, 5, G_RGB[5]), (7, 4, G_RGB[5]), (8, 4, G_RGB[4]), (9, 5, G_RGB[4]), (10, 6, G_RGB[3]),
        (5, 6, G_RGB[4]), (6, 6, G_RGB[4]), (7, 5, G_RGB[4]), (8, 5, G_RGB[3]), (9, 6, G_RGB[3]), (10, 7, G_RGB[2]),
        (5, 7, G_RGB[2]), (6, 7, G_RGB[2]), (7, 6, G_RGB[3]), (8, 6, G_RGB[2]), (9, 7, G_RGB[1]),
        (6, 8, G_RGB[1]), (7, 7, G_RGB[1]), (8, 7, G_RGB[0]),
        (6, 9, V_RGB[1]), (7, 8, V_RGB[1]), (8, 8, V_RGB[1]), (9, 8, V_RGB[1]),
        # Overhanging moss sprig right above the cave arch soffit (y = 18..21 in cave-upper!)
        (13, 18, G_RGB[4]), (14, 18, G_RGB[5]), (15, 18, G_RGB[4]), (16, 19, G_RGB[3]),
        (13, 19, G_RGB[2]), (14, 19, G_RGB[3]), (15, 19, G_RGB[2]), (14, 20, G_RGB[1]),
        # Right shoulder moss tuft
        (20, 6, G_RGB[5]), (21, 6, G_RGB[4]), (22, 7, G_RGB[4]), (23, 8, G_RGB[3]),
        (19, 7, G_RGB[3]), (20, 7, G_RGB[3]), (21, 7, G_RGB[3]), (22, 8, G_RGB[2]), (23, 9, G_RGB[1]),
        (20, 8, G_RGB[1]), (21, 8, G_RGB[1]), (22, 9, G_RGB[0]),
        (20, 9, V_RGB[1]), (21, 9, V_RGB[1]), (22, 10, V_RGB[1]),
        # Left jamb moss tuft in cave-lower
        (2, 35, G_RGB[4]), (3, 34, G_RGB[5]), (4, 35, G_RGB[4]),
        (2, 36, G_RGB[2]), (3, 35, G_RGB[3]), (4, 36, G_RGB[2]), (5, 36, G_RGB[1]),
        (3, 36, G_RGB[1]), (4, 37, G_RGB[0]),
        (3, 37, V_RGB[1]), (4, 38, V_RGB[1]),
    ]
    for px, py, col in moss_pixels:
        if 0 <= py < H and 0 <= px < W:
            rgba[py, px] = (*col, 255)

    cave_upper = rgba[0:32, :, :].copy()
    cave_lower = rgba[32:80, :, :].copy()
    return cave_upper, cave_lower


# =============================================================================
# 10. stairs-1.png (32x80 opaque) & stairs-2.png (32x160 opaque)
# =============================================================================

def render_cliff_stairs_sized(cliff_ref: np.ndarray, H: int) -> np.ndarray:
    """Render opaque 32xH carved stone/timber cliff stairs (H=80 for stairs-1, H=160 for stairs-2)
    with raised rock cheek curbs on x=0..3, 28..31 and worn sunlit step treads."""
    W = 32
    ref_h = cliff_ref.shape[0]
    img = np.zeros((H, W, 3), dtype=np.uint8)

    # 1) Raised craggy cliff-rock cheek curbs on left (x=0..5) and right (x=26..31)
    for y in range(H):
        if y < 12:
            ry = y
        elif y >= H - 14:
            ry = ref_h - (H - y)
        else:
            ry = 12 + ((y - 12) % 64)

        for x in range(0, 6):
            img[y, x] = cliff_ref[ry, x, :3]
        for x in range(26, 32):
            img[y, x] = cliff_ref[ry, 64 - (32 - x), :3]

    foot_start = H - 10.5

    # 2) Carved rock cheek curbs (x=0..4, 27..31) + sturdy timber/stone stringers (x=5..6, 25..26)
    for y in range(6, H):
        base_dark = max(0.0, (y - foot_start) / 9.2)
        ym = y % 48

        jut_l = 1 if (14 <= ym <= 23) else 0
        jut_r = 1 if (28 <= ym <= 38) else 0
        if y > H - 14:
            jut_l = 0
            jut_r = 0

        # Left raised rock cheek curb (x=0..3, inner carved bevel at x=3..4)
        crev_l = 4 + jut_l
        if crev_l - 1 >= 2 and 9 <= y < H - 10:
            img[y, crev_l - 1] = R_RGB[1] if (y % 17 < 11) else R_RGB[0]
            if x := crev_l - 2:
                if x >= 1 and y in (14, 15, 62, 63, 110, 111):
                    img[y, x] = R_RGB[5]  # sunlit horizontal brow on left cheek boulder
        img[y, crev_l] = V_RGB[0] if (y > H - 16 or jut_l == 1) else V_RGB[1]

        # Right raised rock cheek curb (x=28..31, inner face catches warm NW sun!)
        crev_r = 27 - jut_r
        img[y, crev_r] = V_RGB[0] if (y > H - 16 or jut_r == 1) else V_RGB[1]
        if crev_r + 1 <= 29 and 9 <= y < H - 11:
            if ym in (28, 29):
                img[y, crev_r + 1] = R_RGB[5]
            elif y % 18 < 11 and y < H - 18:
                img[y, crev_r + 1] = R_RGB[4] if (y % 4 != 0) else R_RGB[3]
            else:
                img[y, crev_r + 1] = R_RGB[2]

        # Embedded timber/stone stringer rails at x=5..6 and x=25..26
        seg_y = (y - 6) % 12
        for sx in (5, 6):
            if sx <= crev_l:
                continue
            gr = hash2(sx, y, 701)
            if seg_y == 0:
                col = V_RGB[2] if base_dark < 0.35 else V_RGB[1]
            elif seg_y == 1:
                col = S_RGB[2] if sx == 6 else S_RGB[1]
            else:
                col = S_RGB[0] if (sx == 6 and seg_y < 9 and gr > 0.28) else R_RGB[0]
            if base_dark > 0.58:
                col = V_RGB[1] if base_dark > 0.80 else V_RGB[2]
            img[y, sx] = col

        for sx in (25, 26):
            if sx >= crev_r:
                continue
            gr = hash2(sx + 11, y, 719)
            if seg_y == 0:
                col = V_RGB[2] if base_dark < 0.35 else V_RGB[1]
            elif seg_y == 1:
                col = S_RGB[2] if sx == 25 else S_RGB[1]
            else:
                col = S_RGB[1] if (sx == 25 and seg_y < 5 and gr > 0.45) else (S_RGB[0] if sx == 25 else R_RGB[0])
            if base_dark > 0.58:
                col = V_RGB[1] if base_dark > 0.80 else V_RGB[2]
            img[y, sx] = col

    # Cohesive moss tufts on the raised rock cheek curbs
    cheek_moss: list[tuple[int, int, tuple[int, int, int]]] = [
        (1, 25, G_RGB[4]), (2, 24, G_RGB[5]), (3, 24, G_RGB[4]), (4, 25, G_RGB[3]),
        (1, 26, G_RGB[2]), (2, 25, G_RGB[3]), (3, 25, G_RGB[2]), (4, 26, G_RGB[1]),
        (2, 26, G_RGB[1]), (3, 26, G_RGB[0]), (2, 27, V_RGB[1]), (3, 27, V_RGB[1]),
        (28, 49, G_RGB[4]), (29, 48, G_RGB[5]), (30, 49, G_RGB[3]),
        (28, 50, G_RGB[2]), (29, 49, G_RGB[3]), (30, 50, G_RGB[1]),
        (29, 50, G_RGB[1]), (28, 51, V_RGB[1]), (29, 51, V_RGB[1]),
    ]
    if H >= 140:
        cheek_moss += [
            (1, 98, G_RGB[4]), (2, 97, G_RGB[5]), (3, 97, G_RGB[4]), (4, 98, G_RGB[3]),
            (1, 99, G_RGB[2]), (2, 98, G_RGB[3]), (3, 98, G_RGB[2]), (4, 99, G_RGB[1]),
            (2, 100, V_RGB[1]), (3, 100, V_RGB[1]),
            (28, 125, G_RGB[4]), (29, 124, G_RGB[5]), (30, 125, G_RGB[3]),
            (28, 126, G_RGB[2]), (29, 125, G_RGB[3]), (30, 126, G_RGB[1]),
            (28, 127, V_RGB[1]), (29, 127, V_RGB[1]),
        ]
    for px, py, c in cheek_moss:
        if 0 <= py < H:
            img[py, px] = c

    # 3) Top plateau landing lip flush with highland grass rim (y = 0..7, x = 5..26)
    for y in range(0, 8):
        for x in range(5, 27):
            if x in (5, 26) and y <= 5:
                if y <= 1:
                    img[y, x] = G_RGB[4] if x == 5 else G_RGB[3]
                elif y <= 3:
                    img[y, x] = G_RGB[3] if x == 5 else G_RGB[2]
                elif y == 4:
                    img[y, x] = G_RGB[1]
                else:
                    img[y, x] = V_RGB[1]
                continue
            if x in (6, 25) and y <= 2:
                img[y, x] = G_RGB[3] if y == 0 else (G_RGB[2] if y == 1 else G_RGB[0])
                continue
            if x in (6, 25) and y >= 3:
                img[y, x] = S_RGB[3] if y == 3 else (S_RGB[1] if y <= 5 else (R_RGB[0] if y == 6 else V_RGB[2]))
                continue

            gr = hash2(x, y, 809)
            stone_seam = (x in (13, 19) and 1 <= y <= 3)
            if y == 0:
                col = G_RGB[2] if x in (7, 24) else (S_RGB[2] if gr > 0.35 else S_RGB[3])
            elif y in (1, 2, 3):
                if stone_seam:
                    col = S_RGB[1] if y == 1 else S_RGB[0]
                elif x in (7, 24):
                    col = S_RGB[1]
                elif 9 <= x <= 21 and gr > 0.30:
                    col = S_RGB[4] if (y == 3 and 10 <= x <= 19) else S_RGB[3]
                else:
                    col = S_RGB[2]
            elif y == 4:
                col = S_RGB[2] if x in (7, 24) else (S_RGB[4] if 9 <= x <= 20 else S_RGB[3])
            elif y == 5:
                col = S_RGB[1] if 8 <= x <= 22 else S_RGB[0]
            elif y == 6:
                col = S_RGB[0] if 9 <= x <= 21 else R_RGB[0]
            else:
                col = V_RGB[1] if x <= 8 else V_RGB[2]
            img[y, x] = col

    # 4) Sunlit worn stone/timber stair treads (y = 8..H-1, x = 7..24)
    # For stairs-2 (H=160), include a sturdy mid-cliff flagstone landing at y = 80..85!
    step_h = 6
    for y in range(8, H):
        base_dark = max(0.0, (y - foot_start) / 9.2)

        # Mid-flight stone landing on 2-tier stairs-2 (y = 80..85)
        if H >= 140 and 80 <= y <= 85:
            ly = y - 80
            for x in range(7, 25):
                gr = hash2(x // 2, y, 887)
                seam = (x in (12, 18) and ly <= 2)
                if ly == 0:
                    col = S_RGB[1] if x == 7 else (S_RGB[4] if 9 <= x <= 21 else S_RGB[3])
                elif ly in (1, 2):
                    if seam or x == 7:
                        col = S_RGB[0] if x == 7 else S_RGB[1]
                    else:
                        col = S_RGB[3] if (9 <= x <= 20 and gr > 0.32) else S_RGB[2]
                elif ly == 3:
                    col = S_RGB[1] if x == 7 else (S_RGB[4] if (10 <= x <= 20 and gr > 0.25) else S_RGB[3])
                elif ly == 4:
                    col = S_RGB[0] if x < 24 else R_RGB[0]
                else:
                    col = V_RGB[1] if (x <= 8 or x == 24) else V_RGB[2]
                img[y, x] = col
            continue

        eff_y = (y - 8) if (H < 140 or y < 80) else (y - 86)
        step_idx = eff_y // step_h
        ry = eff_y % step_h
        has_joint = (step_idx % 3 == 1)
        joint_x = 11 + ((step_idx * 5) % 9)
        wear_dip = 12 + ((step_idx * 3) % 6)

        for x in range(7, 25):
            grain = hash2(x // 2, step_idx * 7 + ry + H, 503)
            in_left_shadow = (x == 7) or (x == 8 and ry >= 2)
            is_right_end = (x == 24)

            if ry == 0:
                if x == 7:
                    col = S_RGB[1]
                elif x == 8:
                    col = S_RGB[3] if step_idx % 2 == 0 else S_RGB[2]
                elif has_joint and x == joint_x:
                    col = S_RGB[2]
                elif 9 <= x <= 21:
                    col = S_RGB[4] if (grain > 0.22 or x == wear_dip) else S_RGB[3]
                else:
                    col = S_RGB[3] if (not is_right_end and grain > 0.35) else S_RGB[2]
            elif ry == 1:
                if x == 7:
                    col = S_RGB[0]
                elif x == 8 or (has_joint and x == joint_x):
                    col = S_RGB[1]
                elif 9 <= x <= 21:
                    col = S_RGB[3] if grain > 0.36 else S_RGB[2]
                else:
                    col = S_RGB[2] if not is_right_end else S_RGB[1]
            elif ry == 2:
                if in_left_shadow:
                    col = R_RGB[0] if x == 7 else S_RGB[0]
                elif has_joint and x == joint_x:
                    col = S_RGB[0]
                elif 9 <= x <= 22:
                    col = S_RGB[2] if grain > 0.32 else S_RGB[1]
                else:
                    col = S_RGB[1] if not is_right_end else S_RGB[0]
            elif ry == 3:
                if x == 7:
                    col = V_RGB[3]
                elif 10 <= x <= 21 and grain > 0.48:
                    col = S_RGB[1]
                else:
                    col = S_RGB[0] if not is_right_end else R_RGB[0]
            elif ry == 4:
                col = V_RGB[1] if (x <= 8 or is_right_end or grain < 0.30) else V_RGB[2]
            else:
                col = V_RGB[2] if (x <= 8 or is_right_end) else (V_RGB[3] if grain > 0.30 else V_RGB[2])

            if base_dark > 0.68:
                col = V_RGB[0] if (ry >= 4 or x in (7, 24)) else V_RGB[1]
            elif base_dark > 0.34:
                if col in (S_RGB[4], S_RGB[3]):
                    col = S_RGB[1]
                elif col in (S_RGB[2], S_RGB[1]):
                    col = S_RGB[0]
                elif col in (S_RGB[0], R_RGB[0]):
                    col = V_RGB[3]
                elif col in (V_RGB[3], V_RGB[2]):
                    col = V_RGB[1]

            img[y, x] = col

    return to_rgba_opaque(img)


# =============================================================================
# 11. ladder.png (32x64 RGBA), vine.png (16x64 RGBA), bridge.png (80x48 RGBA)
# =============================================================================

def render_ladder() -> np.ndarray:
    """Render 32x64 RGBA rope-and-timber cliff ladder:
    y=0..15 plateau anchor stakes, y=16..47 32px repeating rungs, y=48..63 grounded foot."""
    W, H = 32, 64
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    # 1) Plateau head stakes & rope lashings (y = 4..15, stakes at x=8..11 and x=20..23)
    for post_x0 in (8, 20):
        # Small turf tuft hugging stake base on plateau (y = 9..11)
        for dx, dy, gc in (
            (-1, 10, G_RGB[3]), (-1, 11, G_RGB[1]),
            (4, 10, G_RGB[2]), (4, 11, G_RGB[0]),
        ):
            rgba[dy, post_x0 + dx] = (*gc, 255)

        for y in range(4, 16):
            for dx in range(4):
                x = post_x0 + dx
                if y == 4:
                    if dx in (0, 3):
                        continue
                    col = S_RGB[4] if dx == 1 else S_RGB[3]
                elif y == 5:
                    col = S_RGB[4] if dx <= 1 else (S_RGB[3] if dx == 2 else S_RGB[1])
                elif y in (8, 9):
                    # Coiled rope lashing around anchor stake
                    col = S_RGB[4] if dx == 0 else (S_RGB[3] if dx in (1, 2) else S_RGB[1])
                elif y >= 12:
                    # Taut rope curving over the plateau cliff lip
                    if dx == 0:
                        continue
                    col = S_RGB[3] if dx == 1 else (S_RGB[2] if dx == 2 else S_RGB[0])
                else:
                    col = S_RGB[3] if dx == 0 else (S_RGB[2] if dx == 1 else (S_RGB[1] if dx == 2 else S_RGB[0]))
                rgba[y, x] = (*col, 255)
            # 1px ground shadow right of stake
            if 7 <= y <= 12:
                rgba[y, post_x0 + 4] = (*V_RGB[2], 255)

    # 2) Repeating vertical braided rope rails + wooden rungs (y = 16..61; y=16..47 is exact 32px repeat!)
    for y in range(16, 61):
        # Side rope rails at x = 9..10 (left) and x = 21..22 (right) + 1px cliff drop shadow
        twist = (y // 2) % 2
        if y <= 59:
            rgba[y, 9] = (*(S_RGB[3] if twist == 0 else S_RGB[2]), 255)
            rgba[y, 10] = (*(S_RGB[1] if twist == 0 else S_RGB[0]), 255)
            rgba[y, 11] = (*V_RGB[1], 255)  # crisp cliff contact shadow

            rgba[y, 21] = (*(S_RGB[3] if twist == 1 else S_RGB[2]), 255)
            rgba[y, 22] = (*(S_RGB[1] if twist == 1 else S_RGB[0]), 255)
            rgba[y, 23] = (*V_RGB[1], 255)
        elif y == 60:
            # Frayed rope tail tips at bottom
            rgba[y, 9] = (*S_RGB[2], 255)
            rgba[y, 10] = (*V_RGB[1], 255)
            rgba[y, 21] = (*S_RGB[2], 255)
            rgba[y, 22] = (*V_RGB[1], 255)

    # Wooden rungs every 8px: y0 in (18, 26, 34, 42) [exact 32px period in 16..47!] + bottom rungs (50, 56)
    rung_ys = [18, 26, 34, 42, 50, 56]
    for r_idx, ry0 in enumerate(rung_ys):
        for dy in range(4):  # dy=0..2 wooden rung, dy=3 cast shadow on ropes/cliff
            y = ry0 + dy
            if y >= H:
                continue
            if dy == 3:
                for x in range(8, 24):
                    if x in (9, 10, 11, 21, 22, 23):
                        rgba[y, x] = (*V_RGB[1], 255)
                continue

            for x in range(7, 25):
                if dy == 0 and x in (7, 24):
                    continue
                is_knot = x in (8, 9, 10, 21, 22, 23)
                gr = hash2(x // 2, r_idx * 5 + dy, 1301)

                if is_knot:
                    # Thick rope lashing knot binding rung to side rope
                    if dy == 0:
                        col = S_RGB[4] if x in (8, 9, 21) else S_RGB[3]
                    elif dy == 1:
                        col = S_RGB[3] if x in (8, 21) else S_RGB[2]
                    else:
                        col = S_RGB[0]
                else:
                    if dy == 0:
                        col = S_RGB[4] if (10 <= x <= 19 and gr > 0.25) else S_RGB[3]
                    elif dy == 1:
                        col = S_RGB[3] if (x < 18 and gr > 0.38) else S_RGB[2]
                    else:
                        col = S_RGB[0] if x > 8 else S_RGB[1]
                rgba[y, x] = (*col, 255)

    return rgba


def render_vine() -> np.ndarray:
    """Render 16x64 RGBA climbing highland vine:
    y=0..15 plateau root crown, y=16..47 exact 32px seamless periodic creeper, y=48..63 trailing tip."""
    W, H = 16, 64
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    # 1) Plateau root crown gripping cliff edge (y = 6..15)
    crown_leaves = [
        (7.5, 9.5, 4.2, 2.6),
        (5.2, 12.0, 3.6, 2.4),
        (10.5, 12.2, 3.6, 2.4),
        (7.8, 14.2, 4.4, 2.5),
    ]
    for y in range(6, 16):
        for x in range(1, 15):
            best = -1.0
            best_lit = 0.0
            for lx, ly, rx, ry in crown_leaves:
                nx = (x - lx) / rx
                ny = (y - ly) / ry
                v = 1.0 - (nx * nx + ny * ny)
                if v > best:
                    best = v
                    best_lit = -0.45 * nx - 0.55 * ny + 0.52
            if best > 0.0:
                b = hash2(x, y, 1409)
                gi = int(round(max(0.0, min(5.0, best_lit * 5.2 + (b - 0.5) * 0.8))))
                rgba[y, x] = (*G_RGB[gi], 255)
    # Woody root stem threading into plateau lip
    for y, sx in ((10, 7), (11, 7), (12, 8), (13, 8), (14, 8), (15, 8)):
        rgba[y, sx] = (*S_RGB[2], 255)
        rgba[y, sx + 1] = (*S_RGB[0], 255)

    # 2) Exact 32px vertically periodic climbing vine body (y = 16..47) + tapering tail (y = 48..61)
    # Define leaf clusters in period coordinates py in [0, 32)
    periodic_clusters = [
        (5.5,  3.5,  3.4, 2.5),
        (10.2, 8.0,  3.5, 2.6),
        (5.2,  13.5, 3.6, 2.6),
        (10.4, 19.0, 3.5, 2.6),
        (5.6,  24.5, 3.5, 2.5),
        (9.8,  29.2, 3.4, 2.5),
    ]

    for y in range(16, 62):
        tail_t = max(0.0, (y - 48.0) / 13.0)  # 0 in repeating body -> 1 at tip y=61
        taper = 1.0 - tail_t * 0.68
        py = (y - 16) % 32
        theta = 2.0 * math.pi * py / 32.0

        # Intertwined primary & secondary woody vine stems (strictly 32px periodic!)
        stem_x = 7.6 + 1.85 * math.sin(theta) * taper
        sec_x = 7.8 - 1.35 * math.sin(theta * 2.0 + 0.6) * taper

        # Leaf clusters (evaluated periodically across py, py-32, py+32 so y=16 & y=47 match 100%!)
        for x in range(W):
            best = -1.0
            best_lit = 0.0
            for lx, ly, rx, ry in periodic_clusters:
                eff_rx = rx * taper
                eff_ry = ry * max(0.55, taper)
                if eff_rx < 1.2:
                    continue
                for ly_wrap in (ly, ly - 32.0, ly + 32.0):
                    nx = (x - (7.6 + (lx - 7.6) * taper)) / eff_rx
                    ny = (py - ly_wrap) / eff_ry
                    v = 1.0 - (nx * nx + ny * ny)
                    if v > best:
                        best = v
                        best_lit = -0.45 * nx - 0.60 * ny + 0.54

            if best > 0.05 and y <= 58:
                b = hash2(x, py, 1429)
                gi = int(round(max(0.0, min(5.0, best_lit * 5.3 + (b - 0.5) * 0.75))))
                rgba[y, x] = (*G_RGB[gi], 255)
                if x + 1 < W and rgba[y, x + 1, 3] == 0:
                    rgba[y, x + 1] = (*V_RGB[1], 255)

        # Draw woody vine stems on top/through foliage so climbing holds read crisply
        if y <= 57:
            sx_i = int(round(sec_x))
            if 1 <= sx_i < W - 1 and rgba[y, sx_i, 3] == 0:
                rgba[y, sx_i] = (*G_RGB[1], 255)

        mx_i = int(round(stem_x))
        if y <= 60:
            rgba[y, mx_i] = (*(S_RGB[3] if py % 4 < 2 else S_RGB[2]), 255)
            if y <= 58 and mx_i + 1 < W:
                rgba[y, mx_i + 1] = (*S_RGB[0], 255)
                if mx_i + 2 < W and rgba[y, mx_i + 2, 3] == 0:
                    rgba[y, mx_i + 2] = (*V_RGB[1], 255)
        elif y == 61:
            rgba[y, mx_i] = (*G_RGB[2], 255)

    return rgba


def render_bridge() -> np.ndarray:
    """Render 80x48 RGBA rope-and-timber suspension bridge matching sheerPaint.ts exact col math:
      - 0..31: left plateau anchor posts (col 0..13) + left bridge span (col 14..31)
      - 32..47: seamlessly tileable 16px center planks & rope rails
      - 48..79: right bridge span (col 48..65) + right plateau anchor posts (col 66..79)
      - Walkable timber deck y = 18..37!
      - Synchronized 4px plank phase across left/center/right so ANY bridge width has ZERO seam!
    """
    W, H = 80, 48
    rgba = np.zeros((H, W, 4), dtype=np.uint8)

    def plank_phase(col: int) -> int:
        if col < 32:
            return col - 14
        if col < 48:
            return col - 32
        return col - 2

    def draw_mooring_post(px0: int, py0: int, pw: int, ph: int, rope_ys: Iterable[int]) -> None:
        rope_set = set(rope_ys)
        # Turf/stone footing collar at post base
        by = py0 + ph - 1
        for dx in range(-1, pw + 1):
            x = px0 + dx
            if 0 <= x < W and by < H:
                if dx in (-1, pw):
                    rgba[by - 1, x] = (*G_RGB[2], 255)
                    rgba[by, x] = (*G_RGB[0], 255)
        for dy in range(ph):
            y = py0 + dy
            if not (0 <= y < H):
                continue
            for dx in range(pw):
                x = px0 + dx
                if dy == 0:
                    if dx in (0, pw - 1):
                        continue
                    col = S_RGB[4] if dx <= pw // 2 else S_RGB[3]
                elif dy == 1:
                    col = S_RGB[4] if dx <= 1 else (S_RGB[3] if dx < pw - 1 else S_RGB[2])
                elif dy in rope_set:
                    # Coiled rope binding wrapping mooring post
                    col = S_RGB[4] if dx == 0 else (S_RGB[3] if dx < pw - 1 else S_RGB[1])
                elif dy >= ph - 2:
                    col = R_RGB[0] if dx >= pw - 2 else S_RGB[0]
                else:
                    gr = hash2(x, y, 1511)
                    if dx == 0:
                        col = S_RGB[3] if gr > 0.25 else S_RGB[2]
                    elif dx == 1:
                        col = S_RGB[2] if gr > 0.30 else S_RGB[1]
                    elif dx == pw - 1:
                        col = V_RGB[3] if dy > ph // 2 else S_RGB[0]
                    else:
                        col = S_RGB[1] if gr > 0.35 else S_RGB[0]
                rgba[y, x] = (*col, 255)
            # Crisp 1px post shadow to the right
            if dy >= 2 and px0 + pw < W:
                rgba[y, px0 + pw] = (*V_RGB[2], 255)

    # 1) Back mooring posts on left & right plateaus (col 7..11 and col 68..72, y = 3..20)
    draw_mooring_post(7, 3, 5, 18, rope_ys=(7, 8, 9))
    draw_mooring_post(68, 3, 5, 18, rope_ys=(7, 8, 9))

    # 2) Upper back rope handrail (col 11..68, y = 7..9) + vertical rope hangers to deck (y = 10..17)
    for col in range(11, 69):
        ph_x = plank_phase(col)
        # Subtle catenary sag near ends, flat across tileable center 32..47!
        if col < 22:
            sag = 0 if col < 16 else 1
        elif col > 57:
            sag = 0 if col > 63 else 1
        else:
            sag = 1
        ry = 7 + sag
        twist = (ph_x // 2) % 2
        rgba[ry, col] = (*(S_RGB[4] if twist == 0 else S_RGB[3]), 255)
        rgba[ry + 1, col] = (*(S_RGB[2] if twist == 0 else S_RGB[1]), 255)
        rgba[ry + 2, col] = (*S_RGB[0], 255)

        # Vertical rope balusters every 8px (synchronized across seams!)
        if (ph_x % 8) == 2 and 14 <= col <= 65:
            for hy in range(ry + 3, 18):
                rgba[hy, col] = (*(S_RGB[2] if hy % 2 == 0 else S_RGB[1]), 255)
                if col + 1 <= 66:
                    rgba[hy, col + 1] = (*V_RGB[2], 255)

    # 3) Walkable weathered timber plank deck (y = 18..37, spanning approach col 9..70)
    for col in range(9, 71):
        ph_x = plank_phase(col)
        p_idx = ph_x // 4
        p_sub = ph_x % 4  # 0 = dark gap between 4px planks, 1 = lit left edge, 2 = plank center, 3 = right bevel

        is_approach = (col < 14 or col > 65)
        for y in range(18, 39):
            if is_approach and (y < 19 or y > 36):
                continue

            if y == 38:
                # Crisp under-deck chasm shadow below timber stringer (col 14..65)
                if not is_approach:
                    rgba[y, col] = (*V_RGB[1], 255)
                continue

            if y in (36, 37):
                # Heavy longitudinal underside support beam + visible 3/4 plank end thickness!
                if p_sub == 0:
                    c = V_RGB[2]
                elif y == 36:
                    c = S_RGB[1] if p_sub == 1 else S_RGB[0]
                else:
                    c = R_RGB[0] if p_sub in (1, 2) else V_RGB[3]
                rgba[y, col] = (*c, 255)
                continue

            # Longitudinal rope binding cords lashing planks together at y=19..20 and y=33..34
            if y in (19, 34) and not is_approach:
                c = S_RGB[3] if (ph_x % 2 == 0) else S_RGB[2]
                rgba[y, col] = (*c, 255)
                continue
            if y in (20, 35) and not is_approach and p_sub != 0:
                rgba[y, col] = (*S_RGB[0], 255)
                continue

            # 4px wide cross-planks (y = 18..35)
            if p_sub == 0:
                # Crisp dark gap between planks (with rope/beam showing inside gap, never sky holes!)
                c = V_RGB[2] if (21 <= y <= 33 and not is_approach) else S_RGB[0]
            else:
                gr = hash2(p_idx * 3 + p_sub, y // 2, 1543)
                wear_center = 1.0 - abs(y - 26.5) / 9.5  # brighter worn footpath down middle of deck!
                if y == 18:
                    c = S_RGB[4] if p_sub == 1 else (S_RGB[3] if p_sub == 2 else S_RGB[2])
                elif p_sub == 1:
                    c = S_RGB[4] if (wear_center > 0.35 and gr > 0.28) else S_RGB[3]
                elif p_sub == 2:
                    if wear_center > 0.45 and gr > 0.42:
                        c = S_RGB[4] if gr > 0.76 else S_RGB[3]
                    else:
                        c = S_RGB[2] if gr > 0.24 else S_RGB[1]
                else:  # p_sub == 3
                    c = S_RGB[2] if (wear_center > 0.5 and gr > 0.52) else S_RGB[1]

            rgba[y, col] = (*c, 255)

    # 4) Foreground 3/4 rope handrail (col 11..68, y = 32..35) & front mooring posts (col 6..10 & 69..73, y = 25..45)
    for col in range(11, 69):
        ph_x = plank_phase(col)
        sag = 0 if (col < 16 or col > 63) else 1
        ry = 32 + sag
        twist = (ph_x // 2) % 2
        rgba[ry, col] = (*(S_RGB[4] if twist == 1 else S_RGB[3]), 255)
        rgba[ry + 1, col] = (*(S_RGB[2] if twist == 1 else S_RGB[1]), 255)
        rgba[ry + 2, col] = (*V_RGB[2], 255)  # crisp rope shadow onto front deck edge

    draw_mooring_post(6, 25, 5, 21, rope_ys=(31, 32, 33))
    draw_mooring_post(69, 25, 5, 21, rope_ys=(31, 32, 33))

    return rgba


# =============================================================================
# 2x Contact Sheet Builder & Strict Verification Suite
# =============================================================================

def render_contact_sheet_2x(pieces: dict[str, np.ndarray], out_path: Path) -> None:
    """Render an organized 2x nearest-neighbor contact sheet with dark checkerboard for RGBA inspection
     PLUS seamlessness & assembly strips!"""
    CW, CH = 560, 470
    canvas = np.zeros((CH, CW, 3), dtype=np.uint8)

    # Subtle dark slate checkerboard so binary RGBA silhouettes & dark #0e0a12 crevices both stand out clearly
    c0 = np.array([34, 38, 46], dtype=np.uint8)
    c1 = np.array([44, 49, 58], dtype=np.uint8)
    yy, xx = np.indices((CH, CW))
    chk = ((xx // 8) + (yy // 8)) % 2 == 0
    canvas[chk] = c0
    canvas[~chk] = c1

    pil_bg = Image.fromarray(canvas, "RGB")
    draw = ImageDraw.Draw(pil_bg)

    def paste_piece(arr: np.ndarray, x0: int, y0: int, label: str | None = None, border: bool = True) -> None:
        nonlocal pil_bg, draw
        h, w, _ = arr.shape
        bg = np.asarray(pil_bg).copy()
        alpha = arr[:, :, 3] == 255
        sub = bg[y0 : y0 + h, x0 : x0 + w]
        sub[alpha] = arr[:, :, :3][alpha]
        bg[y0 : y0 + h, x0 : x0 + w] = sub
        pil_bg = Image.fromarray(bg, "RGB")
        draw = ImageDraw.Draw(pil_bg)
        if border:
            draw.rectangle([x0 - 1, y0 - 1, x0 + w, y0 + h], outline=(78, 86, 102))
        if label:
            draw.text((x0, y0 - 11), label, fill=(216, 224, 236))

    # Row 1: 64x96 faces + Seamless 3-panel strip [a+b+c] + side + stairs-1 + stairs-2
    paste_piece(pieces["face-96-a"], 12, 16, "face-96-a")
    paste_piece(pieces["face-96-b"], 86, 16, "face-96-b")
    paste_piece(pieces["face-96-c"], 160, 16, "face-96-c")
    strip96 = np.concatenate([pieces["face-96-a"], pieces["face-96-b"], pieces["face-96-c"]], axis=1)
    paste_piece(strip96, 236, 16, "seamless [96-a | 96-b | 96-c]")
    paste_piece(pieces["side"], 440, 16, "side")
    paste_piece(pieces["stairs-1"], 482, 16, "st-1")
    paste_piece(pieces["stairs-2"], 520, 16, "st-2")

    # Row 2: face-48-a, face-48-b, seamless [48-a|48-b|48-a], drop, rim
    paste_piece(pieces["face-48-a"], 12, 130, "face-48-a")
    paste_piece(pieces["face-48-b"], 86, 130, "face-48-b")
    strip48 = np.concatenate([pieces["face-48-a"], pieces["face-48-b"], pieces["face-48-a"]], axis=1)
    paste_piece(strip48, 160, 130, "seamless [48-a | 48-b | 48-a]")
    paste_piece(pieces["drop"], 364, 130, "drop (64x48)")
    paste_piece(pieces["rim"], 440, 130, "rim (48x16)")

    # Row 3: lobe, lobe-96, corner, cave-upper + cave-lower (separate & stacked!), ladder, vine, bridge
    paste_piece(pieces["lobe"], 12, 198, "lobe 64x96")
    paste_piece(pieces["lobe-96"], 88, 198, "lobe-96 64x128")
    paste_piece(pieces["corner"], 172, 198, "corner 64x96")
    paste_piece(pieces["cave-upper"], 248, 198, "cave-up")
    paste_piece(pieces["cave-lower"], 248, 244, "cave-lo")
    cave_joined = np.concatenate([pieces["cave-upper"], pieces["cave-lower"]], axis=0)
    paste_piece(cave_joined, 294, 198, "cave")
    paste_piece(pieces["ladder"], 338, 198, "ladder")
    paste_piece(pieces["vine"], 380, 198, "vine")

    # Assembled 3-tile bridge test next to raw bridge (80x48)
    paste_piece(pieces["bridge"], 410, 198, "bridge (80x48)")
    b_raw = pieces["bridge"]
    # Simulate exact sheerPaint.ts bridge assembly: col 0..31 + col 34..47 + col 32..45 + col 48..79
    b_sim = np.concatenate([b_raw[:, :32], b_raw[:, 34:48], b_raw[:, 32:46], b_raw[:, 48:]], axis=1)
    paste_piece(b_sim, 410, 262, "bridge tiled sim")

    # Row 4: falls.png (192x64 - 4 frames)
    paste_piece(pieces["falls"], 12, 344, "falls (192x64 - 4 animation frames x 48px)")

    # Upscale 2x nearest-neighbor
    up2x = pil_bg.resize((CW * 2, CH * 2), Image.NEAREST)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    up2x.save(out_path)


def verify_all_pieces(pieces: dict[str, np.ndarray]) -> None:
    """Verify exact dimensions, binary alpha (av=0), pure black=0, palette lock, and lobeEdge safety."""
    base_pal = {hx(c) for c in (base.VIOLET + base.ROCK + base.GRASS + base.STAIR)}
    water_pal = {hx(c) for c in WATER_HEX}

    assert set(pieces.keys()) == set(EXPECTED_SIZES.keys()), (
        f"Piece set mismatch: {set(pieces.keys()) ^ set(EXPECTED_SIZES.keys())}"
    )

    print(f"=== Fable-DNA Sheer Full 19-Piece Kit Verification ({OUT_DIR}) ===")
    for pid, (ew, eh) in EXPECTED_SIZES.items():
        p_file = OUT_DIR / f"{pid}.png"
        im = Image.open(p_file).convert("RGBA")
        a = np.asarray(im, dtype=np.uint8)
        h, w, _ = a.shape
        assert (w, h) == (ew, eh), f"{pid}: size {(w, h)} != {(ew, eh)}"

        alpha = a[:, :, 3]
        av = int(np.sum((alpha > 0) & (alpha < 255)))
        assert av == 0, f"{pid}: non-binary alpha pixels av={av}"

        if pid in OPAQUE_PIECES:
            trans = int(np.sum(alpha == 0))
            assert trans == 0, f"{pid}: expected opaque, got {trans} transparent px"
        else:
            trans = int(np.sum(alpha == 0))
            assert trans > 0, f"{pid}: expected RGBA transparency, got 0 transparent px"

        op = alpha == 255
        op_px = a[:, :, :3][op]
        assert len(op_px) > 0, f"{pid}: empty opaque pixels"

        allowed = water_pal if pid == "falls" else base_pal
        uniq = np.unique(op_px.reshape(-1, 3), axis=0)
        pure_black = 0
        pv = 0
        for px in uniq:
            t = (int(px[0]), int(px[1]), int(px[2]))
            if t == (0, 0, 0):
                pure_black += int(np.sum((op_px == px).all(axis=-1)))
            if t not in allowed:
                pv += int(np.sum((op_px == px).all(axis=-1)))
        assert pure_black == 0, f"{pid}: pure_black={pure_black}"
        assert pv == 0, f"{pid}: palette violations pv={pv}"

        op_pct = round(float(np.mean(op) * 100.0), 1)
        print(
            f"  [PASS] {pid:12s} {w:3d}x{h:<3d} | opaque={op_pct:5.1f}% cols={len(uniq):2d} av={av} pv={pv} #000000={pure_black}"
        )

    # Extra sheerPaint.ts contract checks for lobe & lobe-96!
    for pid, need_rows in (("lobe", 60), ("lobe-96", 96)):
        a = pieces[pid]
        h, w, _ = a.shape
        edges = []
        for x in range(w):
            e_y = h
            for y in range(h):
                if a[y, x, 3] == 255:
                    r, g, b = int(a[y, x, 0]), int(a[y, x, 1]), int(a[y, x, 2])
                    is_grass = (g > r + 12) and (g > b)
                    if not is_grass:
                        e_y = y
                        break
            edges.append(e_y)
            assert e_y + need_rows <= h, f"{pid} col {x}: lobeEdge={e_y} + {need_rows} > {h}"
            assert np.all(a[e_y : e_y + need_rows, x, 3] == 255), (
                f"{pid} col {x}: transparent hole in rock wall below lobeEdge={e_y}"
            )
        print(f"  [PASS] {pid:12s} sheerPaint lobeEdge range: min={min(edges)} max={max(edges)} (+{need_rows}px <= {h}px)")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # 1. face-96-a, face-96-b (exact gen_pilot_sheer functions), face-96-c
    moss_a = [(19, 26, 9), (39, 28, 8), (23, 47, 10), (42, 64, 9)]
    moss_b = [(23, 28, 10), (50, 24, 7), (18, 50, 9), (45, 68, 10)]
    face_96_a = to_rgba_opaque(render_cliff_face(build_boulders_a(), moss_a, seed=101, is_b=False))
    face_96_b = to_rgba_opaque(render_cliff_face(build_boulders_b(), moss_b, seed=209, is_b=True))
    face_96_c = render_face_96_c()

    # 2. face-48-a, face-48-b (1-tier 64x48 opaque, horizontally seamless)
    face_48_a = render_cliff_face_48(build_boulders_48_a(), [(20, 26, 8), (41, 24, 8)], seed=151, is_b=False)
    face_48_b = render_cliff_face_48(build_boulders_48_b(), [(25, 25, 9), (47, 27, 7)], seed=257, is_b=True)

    # 3. lobe (64x96 RGBA), lobe-96 (64x128 RGBA), corner (64x96 RGBA)
    lobe = render_peninsula_lobe(is_96=False)
    lobe_96 = render_peninsula_lobe(is_96=True)
    corner = render_corner()

    # 4. side (32x96 RGBA), rim (48x16 RGBA), drop (64x48 RGBA)
    side = render_side(face_96_a)
    rim = render_rim()
    drop = render_drop()

    # 5. falls (192x64 RGBA — 4 frames x 48px)
    falls = render_falls()

    # 6. cave-upper (32x32 RGBA) & cave-lower (32x48 RGBA)
    cave_upper, cave_lower = render_cave_pair()

    # 7. stairs-1 (32x80 opaque) & stairs-2 (32x160 opaque)
    stairs_1 = render_cliff_stairs_sized(face_96_a, H=80)
    stairs_2 = render_cliff_stairs_sized(face_96_a, H=160)

    # 8. ladder (32x64 RGBA), vine (16x64 RGBA), bridge (80x48 RGBA)
    ladder = render_ladder()
    vine = render_vine()
    bridge = render_bridge()

    pieces: dict[str, np.ndarray] = {
        "face-48-a": face_48_a,
        "face-48-b": face_48_b,
        "face-96-a": face_96_a,
        "face-96-b": face_96_b,
        "face-96-c": face_96_c,
        "side": side,
        "rim": rim,
        "drop": drop,
        "ladder": ladder,
        "vine": vine,
        "stairs-1": stairs_1,
        "stairs-2": stairs_2,
        "cave-lower": cave_lower,
        "cave-upper": cave_upper,
        "bridge": bridge,
        "falls": falls,
        "lobe": lobe,
        "lobe-96": lobe_96,
        "corner": corner,
    }

    for pid, arr in pieces.items():
        save_rgba_png(arr, OUT_DIR / f"{pid}.png")

    sheet_path = OUT_DIR / "full_kit_2x.png"
    render_contact_sheet_2x(pieces, sheet_path)
    verify_all_pieces(pieces)
    print(f"Saved 19 sheer pieces + 2x contact sheet -> {sheet_path}")


if __name__ == "__main__":
    main()
