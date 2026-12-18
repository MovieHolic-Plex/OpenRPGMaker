#!/usr/bin/env python3
"""100% Original Fable-DNA 64x96 Monumental Sheer Cliff & Stairs Pixel Generator.

Authors three opaque pixel-art assets from scratch using strictly locked
SHEER_PALETTE ramps (22 colors, pv=0, av=0, #000000=0):
  - tiledata/fable-dna-pilot/sheer/face-96-a.png (64x96, horizontally seamless)
  - tiledata/fable-dna-pilot/sheer/face-96-b.png (64x96, horizontally seamless & cross-tileable with a)
  - tiledata/fable-dna-pilot/sheer/stairs-1.png  (32x96, carved wooden/stone cliff staircase)
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
OUT_DIR = ROOT / "tiledata" / "fable-dna-pilot" / "sheer"

# Locked SHEER_PALETTE (exact 22 colors from fable_dna_gate.py)
VIOLET = [
    "#0e0a12",  # V0 deepest void fissure
    "#14101c",  # V1 deep crevice / overhang shadow
    "#1b1524",  # V2 shadow core
    "#2e202e",  # V3 violet-umber penumbra
]
ROCK = [
    "#3d3028",  # R0 dark undercut earth
    "#58493c",  # R1 shaded lower-right facet
    "#6e5b49",  # R2 cool-warm transition facet
    "#816a56",  # R3 mid ochre rock
    "#8a745c",  # R4 warm lit rock plane
    "#9e8b64",  # R5 sunlit upper bevel
    "#b8a07a",  # R6 bright sunlit crown ridge
]
GRASS = [
    "#3f6829",  # G0 deep turf underside
    "#4b8232",  # G1 shaded leaf cluster
    "#618c3b",  # G2 mid moss green
    "#6e9943",  # G3 lush grass body
    "#8bb14e",  # G4 sunlit grass tuft
    "#afda5e",  # G5 bright meadow highlight
]
STAIR = [
    "#473830",  # S0 dark timber/stone stringer shade
    "#655042",  # S1 shaded tread / timber body
    "#7e6552",  # S2 mid worn flagstone / plank
    "#9a7d65",  # S3 lit tread nosing
    "#b6997e",  # S4 bright sunlit step edge
]


def hx(c: str) -> tuple[int, int, int]:
    c = c.lstrip("#")
    return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16))


V_RGB = [hx(c) for c in VIOLET]
R_RGB = [hx(c) for c in ROCK]
G_RGB = [hx(c) for c in GRASS]
S_RGB = [hx(c) for c in STAIR]


def hash2(ix: int, iy: int, seed: int = 0) -> float:
    """Deterministic value in [0, 1) on integer lattice."""
    n = (ix * 374761393 + iy * 668265263 + seed * 1442695041) & 0xFFFFFFFF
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


@dataclass
class Boulder:
    cx: float       # center x in [0, 64)
    cy: float       # center y
    rx: float       # half-width (total width ~ 2*rx, target 14..26px)
    ry: float       # half-height (total height ~ 2*ry, target 14..24px)
    z: float        # protrusion priority / overhang depth
    tilt: float     # angular shear of rock strata (-0.30..0.30)
    ridge_x: float  # vertical chiseled cleavage ridge offset (-0.32..0.22)
    shelf_y: float  # horizontal top-ledge crown plane (-0.52..-0.24)
    tone_bias: float = 0.0   # brightness shift (+0.38 for sun-bleached pale tan boulder)
    rounded: float = 0.0     # 0.0 = angular crag slab, 0.45 = rounded weathered boulder
    seam_shared: bool = False


def wrap_dx(x: float, cx: float, w: int = 64) -> float:
    d = (x - cx) % w
    if d > w * 0.5:
        d -= w
    return d


def boulder_field(
    x: int, y: int, boulders: list[Boulder], seed: int
) -> tuple[int, float, float, float, int, float, float]:
    """Evaluate interlocking monumental crag slabs & boulders at pixel (x, y).

    Near x=0/63 (`d_seam <= 7`), warps, grain, and boulder dominance lock smoothly
    to shared seam boulders so a+a, b+b, a+b, and b+a tile with zero vertical seam.
    """
    d_seam = min(x, 64 - x)
    var_mix = smoothstep(3.0, 9.5, float(d_seam))

    # Shared periodic geological warp (chunky angular rock cleavage, not round bubbles)
    swx = (value_noise_periodic_x(x, y, 64, 9.0, 8.0, 901) - 0.5) * 4.0 + (
        value_noise_periodic_x(x, y, 64, 4.0, 3.8, 907) - 0.5
    ) * 1.35
    swy = (value_noise_periodic_x(x, y, 64, 10.6, 7.5, 919) - 0.5) * 3.2 + (
        value_noise_periodic_x(x, y, 64, 4.6, 3.4, 929) - 0.5
    ) * 1.25

    # Variant-specific geological warp
    vwx = (value_noise_periodic_x(x, y, 64, 9.0, 8.0, seed + 11) - 0.5) * 4.2 + (
        value_noise_periodic_x(x, y, 64, 4.0, 3.8, seed + 37) - 0.5
    ) * 1.45
    vwy = (value_noise_periodic_x(x, y, 64, 10.6, 7.5, seed + 23) - 0.5) * 3.4 + (
        value_noise_periodic_x(x, y, 64, 4.6, 3.4, seed + 53) - 0.5
    ) * 1.30

    wx = (1.0 - var_mix) * swx + var_mix * vwx
    wy = (1.0 - var_mix) * swy + var_mix * vwy

    best_i = 0
    best_s = -1e9
    sec_s = -1e9
    sec_i = 0

    for i, b in enumerate(boulders):
        dx = wrap_dx(x + wx, b.cx, 64)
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
            # Crag slab geometry: broad flat-topped horizontal ledges + chiseled angular flanks!
            taper = 1.0 + max(-0.18, min(0.18, -dy / max(8.0, b.ry) * 0.11))
            tx = (dx + dy * b.tilt) / taper
            # Subtle horizontal shelf flattening on top (dy < 0) and wedge base on bottom (dy > 0)
            ty = dy - dx * (b.tilt * 0.22)
            nx = tx / b.rx
            ny = ty / (b.ry * (0.90 if ty < 0 else 1.06))

            # Polygonal 6-plane rock block norm (flat horizontal brow, steep vertical sides, chiseled corners)
            p_top = -ny * 1.06 + abs(nx) * 0.16
            p_bot = ny * 1.02 + abs(nx) * 0.28
            p_sides = abs(nx) * 0.98 + max(0.0, ny) * 0.16
            p_diag1 = abs(nx * 0.76 + ny * 0.72)
            p_diag2 = abs(nx * 0.72 - ny * 0.76)
            poly_d = max(p_top, p_bot, p_sides, p_diag1, p_diag2)
            l2_d = math.sqrt(nx * nx + ny * ny)
            dist = 0.80 * poly_d + 0.20 * l2_d

        score = (1.0 - dist) * 14.2 + b.z * 1.55
        if not b.seam_shared and d_seam < 7:
            score -= (1.0 - var_mix) * 6.8

        if score > best_s:
            sec_s = best_s
            sec_i = best_i
            best_s = score
            best_i = i
        elif score > sec_s:
            sec_s = score
            sec_i = i

    margin = best_s - sec_s

    # Painterly 2.5-4px brushstroke clusters (breaks up plastic flats without 1px glitter!)
    s_gr1 = value_noise_periodic_x(x, y * 1.15 + x * 0.22, 64, 2.9, 2.3, 941)
    s_gr2 = value_noise_periodic_x(x - y * 0.20, y, 64, 5.8, 3.8, 953)
    s_pit = value_noise_periodic_x(x, y, 64, 2.0, 1.9, 967)

    v_gr1 = value_noise_periodic_x(x, y * 1.15 + x * 0.22, 64, 2.9, 2.3, seed + 101)
    v_gr2 = value_noise_periodic_x(x - y * 0.20, y, 64, 5.8, 3.8, seed + 131)
    v_pit = value_noise_periodic_x(x, y, 64, 2.0, 1.9, seed + 157)

    gr1 = (1.0 - var_mix) * s_gr1 + var_mix * v_gr1
    gr2 = (1.0 - var_mix) * s_gr2 + var_mix * v_gr2
    pit = (1.0 - var_mix) * s_pit + var_mix * v_pit

    grain = (gr1 - 0.5) * 1.22 + (gr2 - 0.5) * 0.88
    micro = (pit - 0.5) * 0.72
    return best_i, best_s, sec_s, margin, sec_i, grain, micro


def build_shared_seam_boulders() -> list[Boulder]:
    """4 monumental seam-straddling crag slabs identical in face-96-a and face-96-b."""
    return [
        # Upper seam slab (straddling x=55..0..11, ~21x17px)
        Boulder(cx=1.5,  cy=16.0, rx=10.6, ry=8.8,  z=1.18, tilt=-0.12, ridge_x=-0.12, shelf_y=-0.42, seam_shared=True),
        # Upper-mid jutting crag buttress (cx=62.0, ~22x21px)
        Boulder(cx=62.0, cy=35.5, rx=11.2, ry=10.8, z=1.36, tilt=0.14,  ridge_x=-0.16, shelf_y=-0.44, seam_shared=True),
        # Lower-mid horizontal overhang slab (cx=2.0, ~22x20px)
        Boulder(cx=2.0,  cy=57.0, rx=11.0, ry=10.4, z=1.26, tilt=-0.10, ridge_x=-0.10, shelf_y=-0.42, seam_shared=True),
        # Grounded base pillar plunging straight into y=86..95 shadow base
        Boulder(cx=62.5, cy=81.0, rx=11.6, ry=15.2, z=1.12, tilt=0.12,  ridge_x=-0.15, shelf_y=-0.46, seam_shared=True),
    ]


def build_boulders_a() -> list[Boulder]:
    """Monumental interlocking crag buttress & horizontal strata architecture for face-96-a."""
    return build_shared_seam_boulders() + [
        # Upper cliff brow lintels (23x17 and 22x21px)
        Boulder(cx=21.5, cy=16.0, rx=11.6, ry=8.8,  z=1.24, tilt=0.10,  ridge_x=-0.12, shelf_y=-0.42),
        Boulder(cx=44.5, cy=18.5, rx=11.2, ry=10.8, z=1.10, tilt=-0.14, ridge_x=-0.14, shelf_y=-0.40),
        # Mid-face: recessed left crag block + massive jutting hero central boulder (26x22px!)
        Boulder(cx=18.0, cy=35.5, rx=10.2, ry=10.2, z=0.98, tilt=-0.15, ridge_x=-0.10, shelf_y=-0.38),
        Boulder(cx=38.0, cy=39.0, rx=13.0, ry=11.2, z=1.48, tilt=0.11,  ridge_x=-0.16, shelf_y=-0.44, tone_bias=0.15),
        # Staggered right-mid wedge slab bridging middle & lower tiers
        Boulder(cx=51.5, cy=48.5, rx=8.6,  ry=9.2,  z=1.05, tilt=-0.12, ridge_x=-0.12, shelf_y=-0.38),
        # Lower-mid broad horizontal ledge slab on left-center (25x20px)
        Boulder(cx=23.5, cy=58.0, rx=12.6, ry=10.2, z=1.34, tilt=0.10,  ridge_x=-0.15, shelf_y=-0.44),
        # Grounded monumental base pillars plunging into y=86..95 deep shadow
        Boulder(cx=18.5, cy=80.5, rx=11.0, ry=14.8, z=1.16, tilt=-0.10, ridge_x=-0.12, shelf_y=-0.45),
        Boulder(cx=41.5, cy=79.5, rx=12.6, ry=16.2, z=1.28, tilt=0.11,  ridge_x=-0.16, shelf_y=-0.46),
    ]


def build_boulders_b() -> list[Boulder]:
    """Distinct crag layout for face-96-b: sweeping diagonal fault shelf & rounded pale tan boulder."""
    return build_shared_seam_boulders() + [
        # Upper tier: wide horizontal cap slab on left-center (26x19px), compact high crag on right
        Boulder(cx=24.0, cy=17.5, rx=13.2, ry=9.6,  z=1.32, tilt=-0.16, ridge_x=-0.15, shelf_y=-0.42),
        Boulder(cx=46.5, cy=15.5, rx=9.8,  ry=8.4,  z=1.00, tilt=0.14,  ridge_x=-0.12, shelf_y=-0.40),
        # Prominent sun-bleached pale tan rounded boulder (23x21px) wedged into diagonal shelf!
        Boulder(cx=36.0, cy=38.5, rx=11.8, ry=10.6, z=1.52, tilt=-0.06, ridge_x=-0.16, shelf_y=-0.40, tone_bias=0.38, rounded=0.45),
        Boulder(cx=16.0, cy=39.5, rx=9.6,  ry=11.2, z=1.08, tilt=-0.18, ridge_x=-0.14, shelf_y=-0.40),
        Boulder(cx=50.5, cy=33.5, rx=8.5,  ry=9.4,  z=0.92, tilt=0.16,  ridge_x=-0.10, shelf_y=-0.38),
        # Broad lower-mid stepped strata slabs stepping downward left-to-right
        Boulder(cx=21.0, cy=60.5, rx=11.8, ry=10.2, z=1.35, tilt=-0.14, ridge_x=-0.15, shelf_y=-0.44, tone_bias=0.12),
        Boulder(cx=45.0, cy=57.0, rx=12.4, ry=10.6, z=1.24, tilt=-0.12, ridge_x=-0.14, shelf_y=-0.42),
        # Grounded base buttresses (wide central-left monolith + right pillar)
        Boulder(cx=27.5, cy=81.5, rx=13.2, ry=14.8, z=1.20, tilt=0.12,  ridge_x=-0.16, shelf_y=-0.46),
        Boulder(cx=48.0, cy=80.0, rx=9.8,  ry=15.2, z=1.06, tilt=-0.12, ridge_x=-0.12, shelf_y=-0.45),
    ]


# Overlapping organic foliage lobes along y=0..8 (wider, non-uniform bushes; seams match 100%!)
LOBES_A = [
    (-5, 10, 7.9, 1),   # seam-spanning lush tuft (wraps with 59..74)
    (8,  23, 7.2, 0),   # broad meadow overhang
    (21, 33, 8.2, 2),   # deep hanging grass cluster
    (31, 47, 7.3, 0),   # wide sunlit turf shelf
    (45, 57, 8.0, 1),   # hanging bush lobe
    (55, 70, 7.9, 1),   # right seam partner (matches -5..10 mod 64!)
]

LOBES_B = [
    (-5, 10, 7.9, 1),   # identical left seam!
    (8,  20, 6.9, 0),   # high meadow notch
    (18, 35, 8.2, 2),   # wide central-left hanging turf bush
    (33, 44, 6.8, 0),   # tucked mid-right tuft
    (42, 57, 7.8, 2),   # secondary lush overhang
    (55, 70, 7.9, 1),   # identical right seam!
]


def eval_grass_lip(x: int, is_b: bool, seed: int) -> tuple[int, float, int]:
    """Evaluate overlapping leafy turf lobes at column x so y=0..8 reads as organic bushes, NEVER vertical teeth!"""
    lobes = LOBES_B if is_b else LOBES_A
    xm = x % 64
    best_depth = -1e9
    best_u = 0.5
    best_idx = 0

    for idx, (x0, x1, max_d, prio) in enumerate(lobes):
        # Test xm and wrapped xm+64 / xm-64 so seam lobes wrap continuously
        for x_test in (xm, xm + 64, xm - 64):
            if x0 <= x_test <= x1:
                u = (x_test - x0) / max(1.0, float(x1 - x0))
                # Plump rounded-left, slightly tapered-right foliage lobe silhouette
                profile = math.sin(math.pi * min(1.0, max(0.0, u ** 0.82)))
                d = 4.9 + (max_d - 4.9) * profile + prio * 0.08
                if d > best_depth:
                    best_depth = d
                    best_u = u
                    best_idx = idx

    d_seam = min(xm, 64 - xm)
    j_seed = 613 if d_seam < 10 else seed
    # Subtle 1px grass-blade tip notch without breaking the bush silhouette
    blade_jag = (hash2(xm, best_idx, j_seed) - 0.48) * 0.95
    lip_y = int(round(max(5.0, min(8.0, best_depth + blade_jag))))
    return lip_y, best_u, best_idx


def paint_grass_lip_band(img: np.ndarray, is_b: bool, seed: int) -> None:
    """Paint lush Chrono/Octopath overhanging scalloped grass lip (y=0..8) + 2-3px violet-black shadow."""
    H, W, _ = img.shape
    lips = [eval_grass_lip(x, is_b=is_b, seed=seed) for x in range(W)]

    for x in range(W):
        lip_y, u, c_idx = lips[x]
        lip_lt = lips[(x - 1) % W][0]
        lip_rt = lips[(x + 1) % W][0]
        idx_rt = lips[(x + 1) % W][2]

        d_seam = min(x, 64 - x)
        g_seed = 777 if d_seam < 10 else (seed + 307)

        # Smooth low-frequency meadow light across y=0..2 so the top rim NEVER stripes vertically!
        meadow_wave = value_noise_periodic_x(
            x, 1.0, 64, 9.5, 4.0, 811 if d_seam < 10 else (seed + 419)
        )
        tuft_cluster = value_noise_periodic_x(
            x, 3.5, 64, 3.2, 2.4, 823 if d_seam < 10 else (seed + 433)
        )

        for y in range(0, lip_y + 1):
            blade_n = hash2(x % 64, y * 5 + 3, g_seed)
            # Clustered 2px leaf strokes
            leaf_pair = hash2((x // 2) % 32, y // 2, g_seed + 17)

            if y <= 1:
                # Continuous lush meadow top rim transitioning from plateau above (no dark vertical cuts!)
                lit = meadow_wave * 0.55 + (1.0 - abs(u - 0.35)) * 0.35 + (leaf_pair - 0.5) * 0.35
                if y == 0:
                    if lit > 0.62:
                        col = G_RGB[5] if blade_n > 0.38 else G_RGB[4]
                    elif lit > 0.38:
                        col = G_RGB[4] if blade_n > 0.32 else G_RGB[3]
                    else:
                        col = G_RGB[3] if blade_n > 0.30 else G_RGB[2]
                else:
                    if lit > 0.56 and u < 0.62:
                        col = G_RGB[5] if blade_n > 0.30 else G_RGB[4]
                    elif lit > 0.34:
                        col = G_RGB[4] if leaf_pair > 0.45 else G_RGB[3]
                    else:
                        col = G_RGB[3] if blade_n > 0.35 else G_RGB[2]
            elif y == lip_y:
                # Scalloped overhanging bottom grass tips & shaded turf underside
                if lip_y >= 7 and 0.22 <= u <= 0.56 and lip_lt <= lip_y and blade_n > 0.35:
                    # Bright overhanging blade tip catching sunlight!
                    col = G_RGB[3] if blade_n > 0.62 else G_RGB[2]
                elif u > 0.68 or lip_rt < lip_y:
                    col = G_RGB[0]
                else:
                    col = G_RGB[1] if blade_n > 0.36 else G_RGB[0]
            elif y == lip_y - 1:
                if idx_rt != c_idx and u > 0.75 and y >= 4:
                    col = G_RGB[0]
                elif u < 0.52 and tuft_cluster > 0.40:
                    col = G_RGB[4] if (y <= 4 and blade_n > 0.45) else G_RGB[3]
                elif u > 0.76:
                    col = G_RGB[1] if blade_n > 0.45 else G_RGB[0]
                else:
                    col = G_RGB[2] if blade_n > 0.35 else G_RGB[1]
            else:
                # Middle overhanging bush volume (y = 2 .. lip_y-2): plump 3D leaf clusters
                overlap_crease = (idx_rt != c_idx and u > 0.80 and y >= 3)
                if overlap_crease:
                    col = G_RGB[1] if y == 3 else G_RGB[0]
                elif u < 0.46 and y <= 4:
                    col = G_RGB[5] if (leaf_pair > 0.42 or blade_n > 0.52) else G_RGB[4]
                elif u < 0.68 and y <= 5:
                    col = G_RGB[4] if (tuft_cluster > 0.48 and blade_n > 0.38) else G_RGB[3]
                elif u > 0.82:
                    col = G_RGB[1]
                else:
                    col = G_RGB[3] if leaf_pair > 0.46 else G_RGB[2]

            img[y, x] = col

        # Crisp 2-3px dark violet-black shadow cast beneath overhanging grass onto cliff rock
        if lip_y + 1 < H:
            img[lip_y + 1, x] = V_RGB[0] if (u > 0.42 or lip_y <= 6) else V_RGB[1]
        if lip_y + 2 < H:
            img[lip_y + 2, x] = V_RGB[1] if u > 0.34 else V_RGB[2]
        if lip_y + 3 < H and (lip_y <= 6 or u > 0.50):
            img[lip_y + 3, x] = V_RGB[2] if u > 0.62 else V_RGB[3]


def paint_ledge_moss(
    img: np.ndarray, b_idx: np.ndarray, cx: int, target_y: int, width: int, seed: int
) -> None:
    """Paint a cohesive, zero-orphan lush moss & grass tuft nestled onto a horizontal rock shelf."""
    H, W, _ = img.shape
    half = width // 2

    # Find local horizontal rock shelf curve across columns, clamped gently so it NEVER tilts into a 45° worm!
    raw_ys: list[int] = []
    for dx in range(-half, width - half):
        px = (cx + dx) % W
        found_y = target_y
        for probe_y in range(max(12, target_y - 3), min(H - 14, target_y + 4)):
            if b_idx[probe_y, px] != b_idx[probe_y - 1, px]:
                found_y = probe_y
                break
        raw_ys.append(found_y)

    med_y = int(round(float(np.median(raw_ys))))
    shelf_ys = [max(med_y - 1, min(med_y + 1, ry)) for ry in raw_ys]
    # Smooth 3-tap clamp so adjacent columns differ by at most 1px
    for i in range(1, len(shelf_ys)):
        shelf_ys[i] = max(shelf_ys[i - 1] - 1, min(shelf_ys[i - 1] + 1, shelf_ys[i]))

    for i, dx in enumerate(range(-half, width - half)):
        px = (cx + dx) % W
        u = (i + 0.5) / max(1.0, float(width))
        env = math.sin(math.pi * min(1.0, max(0.0, u)))
        sy = shelf_ys[i]

        # Cohesive plump tuft height (2-3px above shelf in center, 1-2px at flanks, 0-1px trailing moss)
        if i == 0 or i == width - 1:
            top_h = 1
            bot_h = 0
        elif i == 1 or i == width - 2:
            top_h = 2
            bot_h = 0 if u > 0.5 else 1
        else:
            # Twin-peaked organic grass blades with ZERO detached 1px orphan pixels
            notch = 1 if (i == width // 2 and width >= 8) else 0
            top_h = max(2, int(round(2.3 + 0.9 * env)) - notch)
            bot_h = 1 if (0.28 <= u <= 0.72 and hash2(i, seed, 41) > 0.35) else 0

        for dy in range(-top_h, bot_h + 1):
            py = sy + dy
            if not (11 <= py < H - 11):
                continue

            if dy == -top_h:
                if u < 0.58:
                    col = G_RGB[5] if (u < 0.42 or hash2(i, dy, seed + 5) > 0.35) else G_RGB[4]
                else:
                    col = G_RGB[4] if u < 0.72 else G_RGB[3]
            elif dy < 0:
                if u < 0.45:
                    col = G_RGB[4] if dy == -top_h + 1 else G_RGB[3]
                elif u < 0.76:
                    col = G_RGB[3] if dy == -top_h + 1 else G_RGB[2]
                else:
                    col = G_RGB[1]
            elif dy == 0:
                col = G_RGB[2] if u < 0.42 else (G_RGB[1] if u < 0.78 else G_RGB[0])
            else:
                col = G_RGB[1] if u < 0.38 else G_RGB[0]

            img[py, px] = col

        # Crisp 1px violet-black overhang shadow under tuft onto lower rock ledge
        sh_y = sy + bot_h + 1
        if 12 <= sh_y < H - 10:
            img[sh_y, px] = V_RGB[1] if (0.18 <= u <= 0.82) else V_RGB[2]


def render_cliff_face(
    boulders: list[Boulder],
    moss_specs: list[tuple[int, int, int]],
    seed: int,
    is_b: bool = False,
) -> np.ndarray:
    """Render a 64x96 monumental sheer cliff slab with authentic Fable-DNA chiseled planes."""
    W, H = 64, 96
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

    # 1. Monumental chiseled rock slabs & boulders (y = 0..95)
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

            # Grounded bottom shadow base (y = 86..95): vertical rock roots plunge into deep shadow
            d_seam = min(x, 64 - x)
            var_mix = smoothstep(3.0, 9.5, float(d_seam))
            toe_shared = 85.6 + 1.6 * math.sin(2.0 * math.pi * x / 64.0 * 2.0 + 0.7)
            toe_var = 85.4 + 1.9 * math.cos(2.0 * math.pi * x / 64.0 * 3.0 + seed * 0.1)
            toe_y = (1.0 - var_mix) * toe_shared + var_mix * toe_var
            base_depth = max(0.0, (y - toe_y) / 9.2)

            # Bold 2-3px deep violet-black fissures & overhangs separating monumental boulders
            fissure_thresh = 0.98
            if dy > 0.28:
                fissure_thresh = 1.34
            elif dx > 0.36:
                fissure_thresh = 1.18

            if margin < fissure_thresh:
                if margin < 0.42 or base_depth > 0.56:
                    col = V_RGB[0] if (margin < 0.20 or base_depth > 0.78) else V_RGB[1]
                elif margin < 0.78:
                    col = V_RGB[1] if (dy > -0.02 or base_depth > 0.30) else V_RGB[2]
                else:
                    col = V_RGB[2] if (dy > 0.16 or dx > 0.26 or base_depth > 0.20) else V_RGB[3]
                img[y, x] = col
                continue

            # Cast overhang shadow from upper slab onto lower boulder crown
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

            # Multi-plane chiseled rock sculpture + horizontal strata brushwork (no 45° ruler scratches!)
            # Zig-zag vertical cleavage ridge dividing sunlit left/front face from shaded right flank
            ridge_curve = b.ridge_x + 0.14 * math.sin(dy * 2.7 + b.cx * 0.2) - dy * b.tilt * 0.35
            shelf_curve = b.shelf_y + 0.08 * math.cos(dx * 2.8 + b.cy * 0.15) + dx * 0.14

            # Sub-horizontal sedimentary strata bedding (gentle stepped horizontal rock bands!)
            strata_y = dy * 4.4 + dx * (0.85 + b.tilt * 1.4) + (b.cy * 0.13)
            strata_step = math.sin(strata_y) * 0.56 + math.sin(strata_y * 2.1 + dx * 1.8) * 0.24

            if b.rounded > 0.2:
                # Weathered sun-bleached pale tan rounded boulder (chiseled sub-facets, zero plastic look)
                nx = dx * 0.86
                ny = dy * 0.90
                nz = math.sqrt(max(0.08, 1.0 - min(0.92, nx * nx + ny * ny)))
                lit = -0.52 * nx - 0.65 * ny + 0.55 * nz
                sub_plane = round(lit * 5.0) / 5.0
                # Natural curved spall Pocket on lower-right side instead of straight line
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
                    # Sunlit horizontal top shelf plane catching zenith-left light (#b8a07a / #9e8b64)
                    shelf_t = (shelf_curve - dy) / max(0.18, abs(shelf_curve + 0.95))
                    shade = 5.15 + shelf_t * 1.25 - max(0.0, dx - 0.20) * 1.35 + strata_step * 0.45
                elif dx < ridge_curve:
                    # Sunlit left-facing crag plane (#9e8b64 -> #8a745c -> #816a56)
                    shade = 4.25 - (dy - shelf_curve) * 1.45 - (ridge_curve - dx) * 0.35 + strata_step * 0.72
                else:
                    # Front-right & shaded undercut crag plane stepping sharply across cleavage ridge!
                    flank_t = (dx - ridge_curve) / max(0.35, 1.0 - ridge_curve)
                    shade = 3.25 - flank_t * 2.15 - max(0.0, dy) * 1.55 + strata_step * 0.68

                # Crisp highlight along the vertical cleavage ridge arris!
                if abs(dx - ridge_curve) < 0.11 and shelf_curve <= dy < 0.42 and y < 82:
                    shade += 0.72

                # Stepped sub-horizontal rock ledge inside larger monumental slabs (natural crag step!)
                step_line = dy - 0.06 + 0.10 * math.sin(dx * 3.6 + b.cx) + dx * (b.tilt * 0.45)
                if -0.07 < step_line < 0.02 and -0.55 < dx < 0.48 and b.ry >= 10.0 and y < 80:
                    shade -= 1.25  # tucked horizontal ledge shadow
                elif 0.02 <= step_line < 0.13 and -0.52 < dx < 0.44 and b.ry >= 10.0 and y < 80:
                    shade += 0.95  # sunlit lower sub-shelf brow!

                shade += b.tone_bias * 1.25 + grain * 1.15 + micro * 0.55

            # Crisp rim bevels & deep undercuts at boulder boundaries
            if protruding_shelf and dy < -0.28:
                shade = max(shade, 5.35 + grain * 0.65 + micro * 0.35)
            if bi_lt1 != bi and margin < 2.1 and dx < -0.05 and y < 84:
                shade += 0.75
            if (bi_dn1 != bi or bi_dn2 != bi) and dy > 0.35:
                shade = min(shade, 0.95 + grain * 0.45)
            if bi_rt1 != bi and margin < 1.9 and dx > 0.22:
                shade = min(shade, 1.15 + grain * 0.35)

            # Deep grounded base darkening across y = 86..95 toward #1b1524 / #14101c / #0e0a12
            if base_depth > 0.0:
                shade = shade * max(0.0, 1.0 - base_depth * 0.86) - base_depth * 4.35

            if shade < -1.05:
                col = V_RGB[0]
            elif shade < -0.45:
                col = V_RGB[1]
            elif shade < 0.04:
                col = V_RGB[2]
            elif shade < 0.48:
                col = V_RGB[3]
            else:
                ri = int(round(max(0.0, min(6.0, shade - 0.42))))
                col = R_RGB[ri]

            img[y, x] = col

    # 2. Lush overhanging scalloped grass lip at y = 0..8 + 2-3px violet-black overhang shadow
    paint_grass_lip_band(img, is_b=is_b, seed=seed)

    # 3. Scatter 3-4 vibrant moss/grass tufts tucked cleanly onto horizontal rock shelves
    for idx, (mx, my, mw) in enumerate(moss_specs):
        paint_ledge_moss(img, b_idx, mx, my, mw, seed + idx * 47)

    return img


def render_cliff_stairs(cliff_ref: np.ndarray) -> np.ndarray:
    """Render stairs-1.png (32x96): steep 3/4 medieval wooden-and-stone cliff staircase."""
    W, H = 32, 96
    img = np.zeros((H, W, 3), dtype=np.uint8)

    # 1. Outer crag shoulders match cliff seam edges so [face-96-a + stairs-1 + face-96-b] fuses with 0 seam!
    for y in range(H):
        for x in range(0, 7):
            img[y, x] = cliff_ref[y, x]
        for x in range(25, 32):
            img[y, x] = cliff_ref[y, 64 - (32 - x)]

    # 2. Craggy rock-cut walls embedding sturdy #473830/#3d3028 side rails (x=5..7, x=24..26) into the cliff!
    for y in range(6, H):
        base_dark = max(0.0, (y - 85.4) / 9.2)

        # Chunky boulder-tier rock overhang profile (irregular crag juts, NOT straight elevator lines!)
        if 14 <= y <= 27:
            jut_l = 1 if 16 <= y <= 24 else 0
        elif 44 <= y <= 61:
            jut_l = 1 if 47 <= y <= 58 else 0
        else:
            jut_l = 0

        if 24 <= y <= 39:
            jut_r = 1 if 26 <= y <= 36 else 0
        elif 60 <= y <= 76:
            jut_r = 1 if 63 <= y <= 73 else 0
        else:
            jut_r = 0

        # Left cliff rock shoulder & #14101c outer crevice shadow
        crev_l = 4 + jut_l
        if crev_l - 1 >= 2 and 10 <= y < 85:
            # Shaded inner bevel of carved left cliff boulder
            img[y, crev_l - 1] = R_RGB[0] if (y % 19 > 13 or y > 76) else R_RGB[1]
        img[y, crev_l] = V_RGB[0] if (y > 78 or jut_l == 1) else V_RGB[1]
        if jut_l == 0:
            img[y, 5] = V_RGB[1] if y > 74 else S_RGB[0]

        # Right cliff rock shoulder (catches warm upper-left sunlight on exposed inner rock cut!) & #14101c shadow
        crev_r = 27 - jut_r
        img[y, crev_r] = V_RGB[0] if (y > 78 or jut_r == 1) else V_RGB[1]
        if crev_r + 1 <= 29 and 10 <= y < 84:
            if y in (25, 26, 61, 62):
                img[y, crev_r + 1] = R_RGB[5]  # sunlit rock brow lip
            elif y % 20 < 12 and y < 72:
                img[y, crev_r + 1] = R_RGB[3] if (y % 5 != 0) else R_RGB[4]
            else:
                img[y, crev_r + 1] = R_RGB[2]

        # Sturdy dark timber-and-stone side stringers (#473830 / #3d3028 + #655042 lit post caps)
        seg_y = (y - 6) % 12
        for sx in (5, 6, 7):
            if sx <= crev_l:
                continue  # overlapped by jutting left crag boulder!
            gr = hash2(sx, y, 701)
            if seg_y == 0:
                col = V_RGB[2] if base_dark < 0.35 else V_RGB[1]
            elif seg_y == 1:
                col = S_RGB[2] if sx == 6 else S_RGB[1]
            elif seg_y == 2 and sx == 6:
                col = S_RGB[1]
            else:
                if sx == 5:
                    col = R_RGB[0] if gr < 0.55 else V_RGB[3]
                elif sx == 6:
                    col = S_RGB[0] if (seg_y < 9 and gr > 0.25) else R_RGB[0]
                else:
                    col = S_RGB[0] if (seg_y < 6 and gr > 0.45) else R_RGB[0]

            if base_dark > 0.58:
                col = V_RGB[1] if base_dark > 0.80 else V_RGB[2]
            elif base_dark > 0.26 and col in (S_RGB[2], S_RGB[1]):
                col = S_RGB[0]
            img[y, sx] = col

        for sx in (24, 25, 26):
            if sx >= crev_r:
                continue  # overlapped by jutting right crag boulder!
            gr = hash2(sx + 11, y, 719)
            if seg_y == 0:
                col = V_RGB[2] if base_dark < 0.35 else V_RGB[1]
            elif seg_y == 1:
                col = S_RGB[2] if sx == 24 else S_RGB[1]
            elif seg_y == 2 and sx in (24, 25):
                col = S_RGB[1] if sx == 24 else S_RGB[0]
            else:
                if sx == 24:
                    col = S_RGB[1] if (seg_y < 5 and gr > 0.45) else S_RGB[0]
                elif sx == 25:
                    col = S_RGB[0] if (seg_y < 9 and gr > 0.28) else R_RGB[0]
                else:
                    col = R_RGB[0] if gr > 0.35 else V_RGB[3]

            if base_dark > 0.58:
                col = V_RGB[1] if base_dark > 0.80 else V_RGB[2]
            elif base_dark > 0.26 and col in (S_RGB[2], S_RGB[1]):
                col = S_RGB[0]
            img[y, sx] = col

    # Two small cohesive moss tufts nestled onto carved rock ledges (x=1..4, y=28..29 and x=28..30, y=51..52)
    for px, py, c in (
        (1, 28, G_RGB[4]), (2, 27, G_RGB[5]), (3, 27, G_RGB[4]), (4, 28, G_RGB[3]),
        (1, 29, G_RGB[2]), (2, 28, G_RGB[3]), (3, 28, G_RGB[2]), (4, 29, G_RGB[1]),
        (2, 29, G_RGB[1]), (3, 29, G_RGB[0]), (2, 30, V_RGB[1]), (3, 30, V_RGB[1]),
        (28, 51, G_RGB[4]), (29, 50, G_RGB[5]), (30, 51, G_RGB[3]),
        (28, 52, G_RGB[2]), (29, 51, G_RGB[3]), (30, 52, G_RGB[1]),
        (29, 52, G_RGB[1]), (28, 53, V_RGB[1]), (29, 53, V_RGB[1]),
    ):
        img[py, px] = c

    # 3. Top worn stone/dirt landing lip flush with the grass edge (y = 0..7)
    for y in range(0, 8):
        for x in range(5, 27):
            # Grass tufts slightly overlapping the outer corners of the stair entrance (x=5..6, 25..26)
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

            # Sturdy timber/stone entrance newel caps at x=6..7 and x=24..25 (y=3..7)
            if x in (6, 7, 24, 25) and y >= 3:
                if y == 3:
                    img[y, x] = S_RGB[3] if x in (6, 24) else S_RGB[2]
                elif y in (4, 5):
                    img[y, x] = S_RGB[1] if x in (6, 24) else S_RGB[0]
                elif y == 6:
                    img[y, x] = R_RGB[0]
                else:
                    img[y, x] = V_RGB[2]
                continue

            # Worn flagstone & packed-earth threshold landing (x=8..23, y=0..7)
            gr = hash2(x, y, 809)
            stone_seam = (x in (13, 19) and 1 <= y <= 3)
            if y == 0:
                # Subtle dirt-grass transition lip at plateau edge
                if x in (8, 23):
                    col = G_RGB[2]
                else:
                    col = S_RGB[2] if gr > 0.35 else S_RGB[3]
            elif y in (1, 2, 3):
                if stone_seam:
                    col = S_RGB[1] if y == 1 else S_RGB[0]
                elif x in (8, 23):
                    col = S_RGB[1]
                elif 10 <= x <= 21 and gr > 0.32:
                    col = S_RGB[4] if (y == 3 and 11 <= x <= 19) else S_RGB[3]
                else:
                    col = S_RGB[2]
            elif y == 4:
                # Crisp sunlit top landing nosing (#b6997e / #9a7d65)
                col = S_RGB[2] if x in (8, 23) else (S_RGB[4] if 10 <= x <= 20 else S_RGB[3])
            elif y == 5:
                col = S_RGB[1] if 9 <= x <= 22 else S_RGB[0]
            elif y == 6:
                col = S_RGB[0] if 10 <= x <= 21 else R_RGB[0]
            else:
                col = V_RGB[1] if x <= 9 else V_RGB[2]
            img[y, x] = col

    # 4. Crisp horizontal 3/4 wooden-and-stone stair treads (y = 8..95, x = 8..23, every 6px)
    step_h = 6
    for y in range(8, H):
        step_idx = (y - 8) // step_h
        ry = (y - 8) % step_h
        base_dark = max(0.0, (y - 85.4) / 9.2)

        # Occasional weathered stone/plank joint on only ~1/3 of steps so treads read as solid wide beams!
        has_joint = (step_idx % 3 == 1)
        joint_x = 12 + ((step_idx * 5) % 8)
        wear_dip = 13 + ((step_idx * 3) % 5)

        for x in range(8, 24):
            # 2px clusters along x for smooth, crisp horizontal plank grain (keeps dL smooth & 1x readable!)
            grain = hash2(x // 2, step_idx * 7 + ry, 503)
            in_left_shadow = (x == 8) or (x == 9 and ry >= 2)
            is_right_end = (x == 23)

            if ry == 0:
                # Sunlit top nosing lip (#b6997e / #9a7d65)
                if x == 8:
                    col = S_RGB[1]
                elif x == 9:
                    col = S_RGB[3] if step_idx % 2 == 0 else S_RGB[2]
                elif has_joint and x == joint_x:
                    col = S_RGB[2]
                elif 10 <= x <= 20:
                    col = S_RGB[4] if (grain > 0.22 or x == wear_dip) else S_RGB[3]
                elif x in (21, 22):
                    col = S_RGB[3] if grain > 0.35 else S_RGB[2]
                else:
                    col = S_RGB[2]
            elif ry == 1:
                # Upper tread face (#9a7d65 / #7e6552)
                if x == 8:
                    col = S_RGB[0]
                elif x == 9:
                    col = S_RGB[1]
                elif has_joint and x == joint_x:
                    col = S_RGB[1]
                elif 10 <= x <= 20:
                    col = S_RGB[3] if grain > 0.36 else S_RGB[2]
                elif not is_right_end:
                    col = S_RGB[2]
                else:
                    col = S_RGB[1]
            elif ry == 2:
                # Back tread face (#7e6552 / #655042)
                if in_left_shadow:
                    col = R_RGB[0] if x == 8 else S_RGB[0]
                elif has_joint and x == joint_x:
                    col = S_RGB[0]
                elif 10 <= x <= 21:
                    col = S_RGB[2] if grain > 0.32 else S_RGB[1]
                else:
                    col = S_RGB[1] if not is_right_end else S_RGB[0]
            elif ry == 3:
                # Shaded timber/stone riser front (#473830 / #655042)
                if x == 8:
                    col = V_RGB[3]
                elif 11 <= x <= 20 and grain > 0.48:
                    col = S_RGB[1]
                else:
                    col = S_RGB[0] if x < 23 else R_RGB[0]
            elif ry == 4:
                # Deep riser undercut shadow (#1b1524 / #14101c)
                col = V_RGB[1] if (x <= 9 or x == 23 or grain < 0.30) else V_RGB[2]
            else:
                # Ambient riser shadow transition onto next step (#2e202e / #1b1524)
                if x <= 9 or x == 23:
                    col = V_RGB[2]
                else:
                    col = V_RGB[3] if grain > 0.30 else V_RGB[2]

            # Grounded bottom darkening at y = 86..95 matching adjacent cliff base
            if base_dark > 0.68:
                col = V_RGB[0] if (ry >= 4 or x in (8, 23)) else V_RGB[1]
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

    return img


def save_opaque_png(arr: np.ndarray, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    h, w, _ = arr.shape
    rgba = np.empty((h, w, 4), dtype=np.uint8)
    rgba[:, :, :3] = arr
    rgba[:, :, 3] = 255
    Image.fromarray(rgba, "RGBA").save(path)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # 1. face-96-a.png: Monumental interlocking crag slabs + 4 horizontal ledge moss tufts
    moss_a = [
        (19, 26, 9),
        (39, 28, 8),
        (23, 47, 10),
        (42, 64, 9),
    ]
    face_a = render_cliff_face(build_boulders_a(), moss_a, seed=101, is_b=False)
    save_opaque_png(face_a, OUT_DIR / "face-96-a.png")

    # 2. face-96-b.png: Sweeping diagonal shelf, weathered pale tan boulder + 4 distinct moss tufts
    moss_b = [
        (23, 28, 10),
        (50, 24, 7),
        (18, 50, 9),
        (45, 68, 10),
    ]
    face_b = render_cliff_face(build_boulders_b(), moss_b, seed=209, is_b=True)
    save_opaque_png(face_b, OUT_DIR / "face-96-b.png")

    # 3. stairs-1.png: Steep 3/4 wooden-and-stone cliff staircase cut cleanly into the cliff
    stairs = render_cliff_stairs(face_a)
    save_opaque_png(stairs, OUT_DIR / "stairs-1.png")

    print(f"Generated 3 original sheer cliff assets in {OUT_DIR}")


if __name__ == "__main__":
    main()
