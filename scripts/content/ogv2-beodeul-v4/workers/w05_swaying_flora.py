#!/usr/bin/env python3
"""Worker W05 — Pack D Swaying Flora, Herbs, Reeds & Water Lotus (`beodeul-ogv2-v4`).

Produces 6 animated 3/4 pixel-art botanical kits locked 100% to `fable-city.json`
(`pv=0`, `av=0`, `#000000=0px`, zero `ink[0]` black sticker outlines):
  1. `bd-v4-moonflower-clump`  (2x2 = 32x32, 12f, passable) — ancient_hero Blue Moonflowers
  2. `bd-v4-whiteflower-clump` (2x2 = 32x32, 12f, passable) — elven_journey & archmage White Flowerbed
  3. `bd-v4-wildflower-sway`   (2x1 = 32x16, 12f, passable) — Tri-Color Meadow Border Strip
  4. `bd-v4-herb-celadine`     (1x1 = 16x16,  8f, passable) — monster_hunter Alchemy Celandine Bush
  5. `bd-v4-reeds-sway`        (2x2 = 32x32,  8f, land)     — Riverbank Cattails & Marsh Reeds
  6. `bd-v4-lotus-ripple`      (2x2 = 32x32,  8f, water)    — Floating Lily Pads, Lotus & Ripples
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from ogv2_craft import Canvas, Color, hash2d, rc, save_png_kit  # noqa: E402


# ==============================================================================
# Shared Botanical Pixel-Sculpting Primitives (Zero Black Sticker Outlines)
# ==============================================================================


def _sculpt_serrated_leaf(
    cv: Canvas,
    x0: float,
    y0: float,
    dx: float,
    dy: float,
    half_w: float,
    *,
    c_contour: Color,
    c_dark: Color,
    c_mid: Color,
    c_lit: Color,
    c_tip: Color | None = None,
    serrate: bool = True,
) -> None:
    """Sculpt an organic pointed/serrated leaf blade along `(dx, dy)` with top-left sunlight."""
    length = math.hypot(dx, dy)
    if length < 0.8:
        cv.px(int(round(x0)), int(round(y0)), c_mid)
        return
    ux, uy = dx / length, dy / length
    px_n, py_n = -uy, ux

    steps = max(3, int(math.ceil(length * 2.3)))
    pts_tone: dict[tuple[int, int], int] = {}

    for i in range(steps + 1):
        t = i / steps
        swell = math.sin(math.pi * (t ** 0.78))
        tooth = 0.30 if (serrate and (int(t * 7) % 2 == 1) and 0.20 < t < 0.88) else 0.0
        w_here = max(0.36, half_w * swell + tooth)

        cx = x0 + dx * t
        cy = y0 + dy * t
        n_samp = max(1, int(math.ceil(w_here * 2.5)))
        for j in range(-n_samp, n_samp + 1):
            off = (j / max(1, n_samp)) * w_here
            sx = int(round(cx + px_n * off))
            sy = int(round(cy + py_n * off))
            if not (0 <= sx < cv.w and 0 <= sy < cv.h):
                continue

            sun_score = -(px_n * off) * 0.72 - (py_n * off) * 0.88 + (0.24 if t > 0.54 else -0.10)
            edge_frac = abs(off) / max(0.45, w_here)
            if t > 0.88 and c_tip is not None:
                tone = 4
            elif edge_frac > 0.82 and sun_score < 0.06:
                tone = 0
            elif abs(off) < 0.38 and 0.18 < t < 0.78:
                tone = 3 if sun_score >= -0.15 else 2
            elif sun_score > 0.32:
                tone = 3
            elif sun_score > -0.22:
                tone = 2
            else:
                tone = 1

            prev = pts_tone.get((sx, sy), -1)
            if tone > prev:
                pts_tone[(sx, sy)] = tone

    palette_map = [c_contour, c_dark, c_mid, c_lit, c_tip or c_lit]
    for (sx, sy), tone in pts_tone.items():
        cv.px(sx, sy, palette_map[tone])


def _draw_arching_stem(
    cv: Canvas,
    bx: int,
    by: int,
    tx: int,
    ty: int,
    bend_x: float,
    c_dark: Color,
    c_lit: Color,
) -> None:
    """Draw a smooth arching botanical stem from basal tuft `(bx, by)` up to `(tx, ty)`."""
    steps = max(abs(ty - by), abs(tx - bx), 2) * 2
    visited: list[tuple[int, int]] = []
    for i in range(steps + 1):
        t = i / steps
        arch = 4.0 * t * (1.0 - t) * bend_x
        x = int(round(bx + (tx - bx) * t + arch))
        y = int(round(by + (ty - by) * t))
        if not visited or visited[-1] != (x, y):
            visited.append((x, y))

    for idx, (x, y) in enumerate(visited):
        t = idx / max(1, len(visited) - 1)
        cv.px(x, y, c_lit if t > 0.45 else c_dark)
        if idx == 0:
            cv.px(x + 1, y, c_dark)


# ==============================================================================
# 1. `bd-v4-moonflower-clump` (2x2 = 32x32px, 12 frames, passable)
#    ancient_hero's Blue Moonweed (푸른 달맞이꽃) — serrated forest leaves + 8 bell/star blooms
#    + 3 buds + 3 drifting pale-blue starlight pollen motes
# ==============================================================================


def _draw_moonflower_head(
    cv: Canvas,
    cx: int,
    cy: int,
    variant: int,
    gust: int,
) -> None:
    """Sculpt a 5-petal 3/4 ancient_hero Blue Moonflower bell/star (`5x5` or `6x5`px, zero black)."""
    c_calyx_d = rc("foliage", 0)
    c_calyx_l = rc("green", 2)
    c_throat = rc("blue", 3)
    c_mid_b = rc("blue", 4)
    c_sky = rc("blue", 5)
    c_teal_m = rc("glass", 4)
    c_ice = rc("glass", 5)
    c_star = rc("glass", 6)
    c_stamen = rc("yellow", 5)
    c_anther = rc("yellow", 4)
    c_core_w = rc("white", 6)

    # Jade-emerald sepal calyx tucked under the flower bell
    cv.px(cx, cy + 3, c_calyx_d)
    cv.px(cx - 1, cy + 2, c_calyx_l)
    cv.px(cx + 1, cy + 2, c_calyx_d)

    if variant == 0:
        # Hero 6x5 5-petal star-bell facing 3/4 up-left
        # Shaded lower & right bell petals
        cv.px(cx, cy + 2, c_throat)
        cv.px(cx + 1, cy + 2, c_throat)
        cv.px(cx - 2, cy + 1, c_mid_b)
        cv.px(cx - 1, cy + 1, c_teal_m)
        cv.px(cx + 1, cy + 1, c_mid_b)
        cv.px(cx + 2, cy + 1, c_throat)
        cv.px(cx + 3, cy, c_mid_b)
        # Side & mid bell cup petals
        cv.px(cx - 2, cy, c_ice)
        cv.px(cx - 1, cy, c_sky)
        cv.px(cx + 1, cy, c_sky)
        cv.px(cx + 2, cy, c_ice if gust <= 0 else c_mid_b)
        # Sunlit top-left & crown star tips
        cv.px(cx - 2, cy - 1, c_star)
        cv.px(cx - 1, cy - 1, c_star)
        cv.px(cx, cy - 1, c_ice)
        cv.px(cx + 1, cy - 1, c_sky)
        cv.px(cx + 2, cy - 1, c_mid_b)
        cv.px(cx - 1, cy - 2, c_star)
        cv.px(cx + 1, cy - 2, c_ice)
        # Golden-white stamen heart
        cv.px(cx, cy, c_stamen)
        cv.px(cx, cy + 1, c_core_w if gust == 0 else c_anther)
    elif variant == 1:
        # Crisp 5x5 5-petal celestial star blossom
        cv.px(cx - 1, cy + 2, c_throat)
        cv.px(cx, cy + 2, c_mid_b)
        cv.px(cx + 1, cy + 2, c_throat)
        cv.px(cx - 2, cy + 1, c_mid_b)
        cv.px(cx - 1, cy + 1, c_sky)
        cv.px(cx + 1, cy + 1, c_teal_m)
        cv.px(cx + 2, cy + 1, c_throat)
        cv.px(cx - 2, cy, c_ice)
        cv.px(cx - 1, cy, c_star)
        cv.px(cx + 1, cy, c_sky)
        cv.px(cx + 2, cy, c_mid_b)
        cv.px(cx - 1, cy - 1, c_star)
        cv.px(cx, cy - 1, c_ice)
        cv.px(cx + 1, cy - 1, c_ice)
        cv.px(cx, cy - 2, c_star)
        # Stamen heart
        cv.px(cx, cy, c_stamen)
        cv.px(cx, cy + 1, c_core_w)
    else:
        # Side-cupped 5x4 nodding bell moonflower
        cv.px(cx, cy + 2, c_throat)
        cv.px(cx - 2, cy + 1, c_mid_b)
        cv.px(cx - 1, cy + 1, c_teal_m)
        cv.px(cx + 1, cy + 1, c_throat)
        cv.px(cx - 2, cy, c_star)
        cv.px(cx - 1, cy, c_ice)
        cv.px(cx + 1, cy, c_sky)
        cv.px(cx + 2, cy, c_mid_b)
        cv.px(cx - 1, cy - 1, c_star)
        cv.px(cx, cy - 1, c_star)
        cv.px(cx + 1, cy - 1, c_ice)
        cv.px(cx, cy, c_stamen)


def _draw_moonflower_bud(cv: Canvas, cx: int, cy: int, tilt: int) -> None:
    """Sculpt an unopened pale-blue moonflower teardrop bud nestled in a jade sepal cup."""
    cv.px(cx, cy + 1, rc("green", 1))
    cv.px(cx - 1, cy + 1, rc("foliage", 2))
    cv.px(cx + 1, cy + 1, rc("foliage", 0))
    cv.px(cx, cy, rc("blue", 4))
    cv.px(cx + tilt, cy, rc("glass", 4))
    cv.px(cx + tilt, cy - 1, rc("glass", 5))
    cv.px(cx + tilt, cy - 2, rc("glass", 6))


def build_moonflower_clump() -> list[Canvas]:
    """Build 12-frame `bd-v4-moonflower-clump` (`32x32`px, passable flowerbed)."""
    n_frames = 12

    # 3-tier serrated forest leaf tuft (irregular scalloped tips, zero rectangular border)
    back_leaves = [
        (15, 16, -9.8, -5.6, 2.0, False, 0.55),
        (16, 16, 9.8, -5.2, 2.0, True, 0.55),
        (13, 15, -4.8, -8.2, 1.9, True, 0.70),
        (18, 15, 5.0, -8.0, 1.9, False, 0.70),
        (15, 14, 0.2, -8.6, 1.9, False, 0.80),
        (10, 18, -8.4, -2.0, 2.1, True, 0.40),
        (21, 18, 8.4, -1.8, 2.1, False, 0.40),
    ]
    mid_leaves = [
        (11, 20, -9.2, 1.8, 2.2, False, 0.30),
        (20, 20, 9.2, 2.2, 2.2, True, 0.30),
        (14, 19, -6.8, -3.5, 2.2, True, 0.40),
        (18, 19, 6.8, -3.2, 2.2, False, 0.40),
        (15, 18, -1.8, -5.5, 2.1, False, 0.50),
        (17, 18, 2.5, -5.2, 2.1, True, 0.50),
        # Central heart cushion leaves so zero interior gap appears between mid & front rows
        (15, 20, -3.5, 3.8, 2.5, False, 0.15),
        (16, 20, 3.5, 3.8, 2.5, True, 0.15),
        (15, 21, 0.0, 4.2, 2.6, False, 0.10),
        (9, 22, -6.8, 4.8, 2.0, True, 0.20),
        (22, 22, 6.8, 4.8, 2.0, False, 0.20),
    ]
    front_leaves = [
        (12, 23, -5.6, 6.2, 2.2, False, 0.0),
        (19, 23, 5.8, 6.0, 2.2, True, 0.0),
        (15, 24, -1.8, 6.2, 2.3, True, 0.0),
        (17, 24, 2.2, 6.0, 2.2, False, 0.0),
        (8, 24, -5.2, 3.2, 1.9, False, 0.0),
        (23, 24, 5.2, 3.4, 1.9, True, 0.0),
    ]

    # 8 ancient_hero Blue Moonflowers: (bx, by, tx, ty, bend, variant, phase_shift)
    blossoms = [
        (15, 16, 15, 6, -0.8, 0, 0.0),
        (12, 17, 9, 9, -1.2, 1, 0.9),
        (19, 17, 22, 8, 1.1, 0, 1.8),
        (9, 20, 5, 14, -1.3, 2, 0.5),
        (15, 19, 14, 13, 0.6, 1, 1.4),
        (22, 20, 25, 14, 1.3, 2, 2.3),
        (12, 24, 10, 20, -0.9, 0, 1.1),
        (19, 24, 21, 20, 0.9, 1, 2.0),
    ]
    # 3 unopened starlight buds: (bx, by, tx, ty, phase_shift)
    buds = [
        (10, 16, 5, 10, 0.3),
        (17, 14, 19, 5, 1.5),
        (23, 23, 27, 19, 2.6),
    ]

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = Canvas(32, 32)
        base_theta = 2.0 * math.pi * (f / n_frames)

        # 1. Layered basal tuft of serrated forest & cool-jade leaves
        for tier_idx, tier in enumerate((back_leaves, mid_leaves, front_leaves)):
            for lx, ly, dx, dy, hw, use_jade, sway_w in tier:
                leaf_sway = math.sin(base_theta - lx * 0.14) * 1.15 * sway_w
                if use_jade:
                    c0 = rc("green", 0)
                    c1 = rc("green", 1)
                    c2 = rc("green", 2 if tier_idx == 0 else 3)
                    c3 = rc("green", 3 if tier_idx == 0 else 4)
                    ct = rc("foliage", 5) if tier_idx >= 1 else rc("green", 4)
                else:
                    c0 = rc("foliage", 0)
                    c1 = rc("foliage", 1 if tier_idx < 2 else 2)
                    c2 = rc("foliage", 2 if tier_idx == 0 else 3)
                    c3 = rc("foliage", 4 if tier_idx < 2 else 5)
                    ct = rc("foliage", 5)
                _sculpt_serrated_leaf(
                    cv,
                    lx,
                    ly,
                    dx + leaf_sway,
                    dy,
                    hw,
                    c_contour=c0,
                    c_dark=c1,
                    c_mid=c2,
                    c_lit=c3,
                    c_tip=ct if (dx + dy < 2.0) else None,
                    serrate=True,
                )

        # Deep leaf-pocket shadow crevices & sunlit midrib accents
        for px_c, py_c in ((13, 18), (17, 19), (11, 22), (15, 22), (16, 23), (20, 22), (14, 25), (18, 25)):
            cv.px(px_c, py_c, rc("foliage", 0))
            cv.px(px_c, py_c - 1, rc("green", 1))
        for vx, vy in ((7, 21), (11, 26), (15, 27), (21, 26), (24, 21)):
            cv.px(vx, vy, rc("foliage", 4))

        # 2. Unopened starlight buds
        for bx, by, tx, ty, p_off in buds:
            s_val = math.sin(base_theta - p_off)
            dx_s = int(round(s_val * 1.15))
            _draw_arching_stem(cv, bx, by, tx + dx_s, ty + 1, s_val * 0.6, rc("green", 1), rc("green", 3))
            _draw_moonflower_bud(cv, tx + dx_s, ty, 1 if dx_s >= 0 else -1)

        # 3. 8 swaying ancient_hero Blue Moonflowers sorted back-to-front
        for bx, by, tx, ty, bend, variant, p_off in sorted(blossoms, key=lambda b: b[3]):
            s_val = math.sin(base_theta - p_off)
            dx_s = int(round(s_val * 1.25))
            dy_s = 1 if abs(dx_s) > 0 and variant == 2 else 0
            _draw_arching_stem(
                cv,
                bx,
                by,
                tx + dx_s,
                ty + dy_s + 2,
                bend + s_val * 0.65,
                rc("foliage", 1),
                rc("green", 3),
            )
            _draw_moonflower_head(cv, tx + dx_s, ty + dy_s, variant, dx_s)

        # 4. 3 drifting pale-blue starlight pollen motes (always 2-3 shimmering above clump)
        mote_specs = [
            (6, 10, 0.00, 1),
            (15, 6, 0.34, 2),
            (25, 11, 0.68, 3),
        ]
        for mx0, my0, m_off, m_seed in mote_specs:
            prog = ((f / n_frames) + m_off) % 1.0
            mx = mx0 + int(round(math.sin(prog * 2.0 * math.pi + m_seed) * 1.6 + prog * 2.0))
            my = my0 - int(round(prog * 4.5))
            if 1 <= mx < 31 and 1 <= my < 30 and prog < 0.92:
                if prog < 0.32 or (0.52 <= prog < 0.76):
                    c_mote = rc("white", 6) if m_seed == 2 else rc("glass", 6)
                else:
                    c_mote = rc("glass", 5) if (f + m_seed) % 2 == 0 else rc("blue", 5)
                cv.px(mx, my, c_mote)

        frames.append(cv)

    return frames


# ==============================================================================
# 2. `bd-v4-whiteflower-clump` (2x2 = 32x32px, 12 frames, passable)
#    elven_journey & archmage's "spell that creates a field of flowers" — emerald clover
#    & leaf mound + 11 pure white & cream blossoms + 4 pearl buds
# ==============================================================================


def _draw_clover_trefoil(
    cv: Canvas,
    cx: int,
    cy: int,
    bright: bool,
    seed: int,
) -> None:
    """Sculpt a 3-lobed emerald meadow clover leaf cluster with natural `foliage[0]` shadow pocket."""
    c_edge = rc("foliage", 0)
    c_dark = rc("lawn", 1)
    c_mid = rc("lawn", 3 if bright else 2)
    c_lit = rc("foliage", 5 if bright else 4)
    c_tip = rc("foliage", 6)

    lobes = [(-2, -1), (2, -1), (0, 2)] if (seed % 2 == 0) else [(-2, 1), (2, 0), (0, -2)]
    pts: set[tuple[int, int]] = set()
    for lx, ly in lobes:
        ox, oy = cx + lx, cy + ly
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if dx * dx + dy * dy <= 3:
                    pts.add((ox + dx, oy + dy))

    for x, y in pts:
        is_outer = any((x + dx, y + dy) not in pts for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_outer and (x - cx + y - cy) >= 1:
            cv.px(x, y, c_edge)
        elif (x - cx + y - cy) <= -2:
            cv.px(x, y, c_tip if (bright and (x + y) % 2 == 0) else c_lit)
        elif (x - cx + y - cy) <= 0:
            cv.px(x, y, c_mid)
        else:
            cv.px(x, y, c_dark)
    cv.px(cx, cy, c_edge)


def _draw_flamme_white_blossom(
    cv: Canvas,
    cx: int,
    cy: int,
    size_kind: int,
    cream_tint: bool,
) -> None:
    """Sculpt elven_journey & archmage's multi-petal pure white / warm cream blossom (`white[4..6]`, `coolwhite[2]`)."""
    c_calyx = rc("lawn", 1)
    c_under = rc("coolwhite", 2)
    c_shade = rc("coolwhite", 3) if not cream_tint else rc("cream", 4)
    c_mid = rc("white", 4) if not cream_tint else rc("cream", 5)
    c_lit = rc("white", 5) if not cream_tint else rc("cream", 6)
    c_pure = rc("white", 6)
    c_gold_hi = rc("yellow", 5)
    c_gold_lo = rc("yellow", 4)

    cv.px(cx, cy + 2, c_calyx)
    if size_kind == 0:
        # Full 6x5 radiant 6-petal archmage white flower
        cv.px(cx - 1, cy + 2, c_under)
        cv.px(cx, cy + 2, c_under)
        cv.px(cx + 1, cy + 2, c_under)
        cv.px(cx + 2, cy + 1, c_under)
        cv.px(cx - 2, cy + 1, c_shade)
        cv.px(cx - 1, cy + 1, c_mid)
        cv.px(cx + 1, cy + 1, c_shade)
        cv.px(cx - 2, cy, c_lit)
        cv.px(cx - 1, cy, c_pure)
        cv.px(cx + 2, cy, c_mid)
        cv.px(cx + 3, cy, c_under)
        cv.px(cx - 2, cy - 1, c_pure)
        cv.px(cx - 1, cy - 1, c_pure)
        cv.px(cx, cy - 1, c_lit)
        cv.px(cx + 1, cy - 1, c_lit)
        cv.px(cx + 2, cy - 1, c_mid)
        cv.px(cx - 1, cy - 2, c_pure)
        cv.px(cx + 1, cy - 2, c_lit)
        # Golden stamen cluster
        cv.px(cx, cy, c_gold_hi)
        cv.px(cx + 1, cy, c_gold_lo)
        cv.px(cx, cy + 1, c_gold_lo)
    elif size_kind == 1:
        # Crisp 5x5 5-petal white blossom
        cv.px(cx - 1, cy + 2, c_under)
        cv.px(cx, cy + 2, c_shade)
        cv.px(cx + 1, cy + 2, c_under)
        cv.px(cx - 2, cy + 1, c_shade)
        cv.px(cx - 1, cy + 1, c_mid)
        cv.px(cx + 1, cy + 1, c_shade)
        cv.px(cx + 2, cy + 1, c_under)
        cv.px(cx - 2, cy, c_lit)
        cv.px(cx - 1, cy, c_pure)
        cv.px(cx + 1, cy, c_lit)
        cv.px(cx + 2, cy, c_mid)
        cv.px(cx - 1, cy - 1, c_pure)
        cv.px(cx, cy - 1, c_pure)
        cv.px(cx + 1, cy - 1, c_lit)
        cv.px(cx, cy - 2, c_pure)
        cv.px(cx, cy, c_gold_hi)
        cv.px(cx, cy + 1, c_gold_lo)
    else:
        # Dainty 4x4 companion cream/white floret
        cv.px(cx, cy + 1, c_under)
        cv.px(cx + 1, cy + 1, c_under)
        cv.px(cx - 1, cy, c_lit)
        cv.px(cx + 1, cy, c_mid)
        cv.px(cx + 2, cy, c_under)
        cv.px(cx - 1, cy - 1, c_pure)
        cv.px(cx, cy - 1, c_pure)
        cv.px(cx + 1, cy - 1, c_lit)
        cv.px(cx, cy, c_gold_hi)


def build_whiteflower_clump() -> list[Canvas]:
    """Build 12-frame `bd-v4-whiteflower-clump` (`32x32`px, passable flowerbed)."""
    n_frames = 12
    outer_blades = [
        (14, 15, -10.2, -4.2, 2.1, 0.40),
        (17, 15, 10.2, -3.8, 2.1, 0.40),
        (13, 14, -5.0, -7.5, 2.0, 0.60),
        (18, 14, 5.2, -7.2, 2.0, 0.60),
        (10, 19, -8.6, 1.5, 2.2, 0.30),
        (21, 19, 8.6, 1.8, 2.2, 0.30),
        (10, 22, -7.4, 5.2, 2.1, 0.10),
        (21, 22, 7.4, 5.2, 2.1, 0.10),
        (14, 24, -4.2, 6.2, 2.2, 0.00),
        (18, 24, 4.2, 6.0, 2.2, 0.00),
        (16, 25, 0.2, 5.6, 2.2, 0.00),
    ]
    clover_clusters = [
        (11, 13, True, 1),
        (16, 12, True, 2),
        (21, 13, False, 3),
        (8, 17, True, 4),
        (14, 17, True, 5),
        (19, 17, False, 6),
        (24, 17, False, 7),
        (10, 22, True, 8),
        (16, 21, True, 9),
        (22, 22, False, 10),
        (13, 25, False, 11),
        (19, 25, False, 12),
    ]
    # 11 Pure White & Cream Blossoms across the lush mound
    blossoms = [
        (14, 14, 13, 6, -0.7, 0, False, 0.0),
        (18, 14, 20, 7, 0.8, 1, True, 0.8),
        (10, 16, 7, 9, -1.0, 1, False, 1.5),
        (22, 17, 25, 11, 1.1, 2, True, 2.2),
        (16, 17, 16, 12, 0.4, 0, False, 1.1),
        (8, 19, 5, 14, -1.1, 2, False, 0.4),
        (12, 21, 10, 17, -0.8, 0, True, 1.7),
        (20, 20, 21, 16, 0.8, 1, False, 2.5),
        (23, 22, 26, 18, 1.0, 2, True, 3.0),
        (15, 24, 14, 21, -0.5, 0, False, 2.0),
        (20, 25, 21, 22, 0.6, 2, True, 2.7),
    ]
    buds = [
        (16, 13, 17, 5, 0.5),
        (7, 15, 4, 11, 1.2),
        (24, 15, 27, 14, 2.1),
        (11, 25, 8, 23, 2.8),
    ]

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = Canvas(32, 32)
        theta = 2.0 * math.pi * (f / n_frames)

        # 1. Outer scalloped meadow grass & leaf blades
        for idx_b, (lx, ly, dx, dy, hw, sw) in enumerate(outer_blades):
            b_sway = math.sin(theta - lx * 0.15) * 1.1 * sw
            _sculpt_serrated_leaf(
                cv,
                lx,
                ly,
                dx + b_sway,
                dy,
                hw,
                c_contour=rc("foliage", 0),
                c_dark=rc("lawn", 1),
                c_mid=rc("lawn", 3 if idx_b % 2 == 0 else 2),
                c_lit=rc("lawn", 5 if idx_b < 6 else 4),
                c_tip=rc("foliage", 6) if idx_b < 5 else rc("foliage", 5),
                serrate=False,
            )

        # 2. Multi-toned emerald clover trefoil clusters
        for ccx, ccy, bright, cseed in clover_clusters:
            dx_c = int(round(math.sin(theta - ccx * 0.16) * (0.6 if ccy < 18 else 0.0)))
            _draw_clover_trefoil(cv, ccx + dx_c, ccy, bright, cseed)

        # Sunlit clover leaf tips & deep foliage crevices
        for hx, hy in ((10, 12), (15, 11), (8, 16), (14, 16), (11, 20), (18, 19)):
            cv.px(hx, hy, rc("foliage", 6))
        for sx, sy in ((13, 15), (18, 16), (12, 19), (18, 20), (15, 24), (19, 24)):
            cv.px(sx, sy, rc("foliage", 0))

        # 3. Pearl-white buds
        for bx, by, tx, ty, p_off in buds:
            dx_b = int(round(math.sin(theta - p_off) * 1.1))
            _draw_arching_stem(cv, bx, by, tx + dx_b, ty + 1, dx_b * 0.5, rc("lawn", 1), rc("lawn", 4))
            cv.px(tx + dx_b, ty + 1, rc("lawn", 2))
            cv.px(tx + dx_b, ty, rc("coolwhite", 2))
            cv.px(tx + dx_b, ty - 1, rc("white", 6))

        # 4. 11 Phase-shifted White & Cream Blossoms sorted back-to-front
        for bx, by, tx, ty, bend, skind, cream_t, p_off in sorted(blossoms, key=lambda item: item[3]):
            s_val = math.sin(theta - p_off)
            dx_s = int(round(s_val * 1.25))
            dy_s = 1 if (abs(dx_s) > 0 and skind == 2) else 0
            _draw_arching_stem(
                cv,
                bx,
                by,
                tx + dx_s,
                ty + dy_s + 2,
                bend + s_val * 0.6,
                rc("foliage", 1),
                rc("lawn", 4),
            )
            _draw_flamme_white_blossom(cv, tx + dx_s, ty + dy_s, skind, cream_t)

        # 5. Gentle floating sunlit white petal/pollen flecks
        for m_idx, (mx0, my0, m_off) in enumerate(((9, 9, 0.15), (21, 10, 0.65))):
            prog = ((f / n_frames) + m_off) % 1.0
            mx = mx0 + int(round(prog * 3.5))
            my = my0 - int(round(prog * 5.0 + math.sin(prog * 2.0 * math.pi) * 0.8))
            if 1 <= mx < 31 and 1 <= my < 30 and prog < 0.78:
                cv.px(mx, my, rc("white", 6) if m_idx == 0 else rc("cream", 6))

        frames.append(cv)

    return frames


# ==============================================================================
# 3. `bd-v4-wildflower-sway` (2x1 = 32x16px, 12 frames, passable)
#    Low 3/4 meadow border strip of tufted grass blades & tri-color wildflowers
#    (rose-pink, buttercup gold, sky-blue) nodding in a left-to-right wind ripple
# ==============================================================================


def _draw_wildflower_bloom(
    cv: Canvas,
    cx: int,
    cy: int,
    color_kind: str,
    large: bool,
) -> None:
    """Sculpt rose-pink (`pink[3..5]`), buttercup-gold (`yellow[3..5]`), or sky-blue (`blue[4..5]`) head."""
    cv.px(cx, cy + 2, rc("foliage", 1))
    if color_kind == "pink":
        c_sh, c_mid, c_lit, c_hi = rc("pink", 2), rc("pink", 3), rc("pink", 4), rc("pink", 5)
        c_eye = rc("yellow", 5)
    elif color_kind == "yellow":
        c_sh, c_mid, c_lit, c_hi = rc("yellow", 2), rc("yellow", 3), rc("yellow", 4), rc("yellow", 5)
        c_eye = rc("orange", 4)
    else:  # sky-blue
        c_sh, c_mid, c_lit, c_hi = rc("blue", 3), rc("blue", 4), rc("blue", 5), rc("glass", 6)
        c_eye = rc("yellow", 5)

    if large:
        # 5x4 sculpted 5-petal meadow blossom cup
        cv.px(cx - 1, cy + 1, c_mid)
        cv.px(cx, cy + 1, c_sh)
        cv.px(cx + 1, cy + 1, c_sh)
        cv.px(cx - 2, cy, c_lit)
        cv.px(cx - 1, cy, c_hi)
        cv.px(cx + 1, cy, c_mid)
        cv.px(cx + 2, cy, c_sh)
        cv.px(cx - 1, cy - 1, c_hi)
        cv.px(cx, cy - 1, c_hi)
        cv.px(cx + 1, cy - 1, c_lit)
        cv.px(cx, cy, c_eye)
    else:
        # 4x4 dainty 4-petal floret
        cv.px(cx, cy + 1, c_sh)
        cv.px(cx + 1, cy + 1, c_sh)
        cv.px(cx - 1, cy, c_hi)
        cv.px(cx + 1, cy, c_mid)
        cv.px(cx - 1, cy - 1, c_hi)
        cv.px(cx, cy - 1, c_lit)
        cv.px(cx + 1, cy - 1, c_mid)
        cv.px(cx, cy, c_eye)


def build_wildflower_sway() -> list[Canvas]:
    """Build 12-frame `bd-v4-wildflower-sway` (`32x16`px, passable meadow border strip)."""
    n_frames = 12
    # 22 tufted grass blades spanning x=2..29 across 5 scalloped tussocks
    grass_blades = [
        (2, 14, -1.2, -4.2, 0, 0.7),
        (3, 14, -1.8, -5.2, 1, 0.8),
        (4, 14, -0.5, -6.5, 2, 1.0),
        (5, 15, 1.8, -5.5, 1, 0.9),
        (7, 14, -1.5, -6.2, 2, 1.0),
        (8, 15, 1.2, -5.0, 0, 0.7),
        (10, 14, -2.0, -5.8, 2, 0.9),
        (11, 15, 0.4, -6.5, 1, 1.0),
        (13, 14, 2.0, -5.2, 0, 0.8),
        (14, 15, -1.2, -4.8, 2, 0.7),
        (15, 14, -0.5, -7.0, 1, 1.1),
        (17, 15, 1.5, -6.2, 2, 1.0),
        (18, 14, -1.8, -5.5, 0, 0.9),
        (20, 15, 0.6, -6.5, 1, 1.0),
        (21, 14, 2.2, -5.0, 2, 0.8),
        (23, 15, -1.4, -6.0, 0, 0.9),
        (24, 14, 0.5, -6.8, 1, 1.1),
        (26, 15, 1.8, -5.5, 2, 0.9),
        (27, 14, -1.0, -5.8, 1, 0.9),
        (28, 14, 1.6, -4.8, 0, 0.8),
        (29, 13, 2.0, -3.8, 1, 0.6),
    ]
    # Scalloped basal tussock leaves (organic irregular lower edge, zero straight line)
    front_tufts = [
        (3, 13, -1.6, 1.2),
        (6, 13, 1.2, 1.5),
        (9, 13, -1.4, 1.4),
        (12, 13, 1.4, 1.4),
        (15, 13, -1.2, 1.5),
        (18, 13, 1.4, 1.4),
        (21, 13, -1.4, 1.4),
        (24, 13, 1.4, 1.5),
        (27, 13, 1.5, 1.2),
    ]
    # 7 Tri-color wildflowers: (bx, by, tx, ty, kind, large)
    wildflowers = [
        (6, 14, 6, 5, "pink", True),
        (11, 14, 11, 7, "yellow", False),
        (16, 13, 16, 4, "blue", True),
        (14, 14, 14, 10, "blue", False),
        (21, 14, 21, 6, "pink", True),
        (25, 13, 25, 4, "yellow", True),
        (28, 13, 28, 8, "pink", False),
    ]
    # 3 Companion colored buds
    buds = [
        (3, 14, 3, 8, "yellow"),
        (9, 13, 9, 6, "blue"),
        (19, 14, 19, 9, "yellow"),
    ]

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = Canvas(32, 16)
        base_phase = 2.0 * math.pi * (f / n_frames)

        # 1. Scalloped basal tussock cushions so interior turf has lush body without pinholes
        for fx, fy, fdx, fdy in front_tufts:
            _sculpt_serrated_leaf(
                cv,
                fx,
                fy,
                fdx,
                fdy,
                1.65,
                c_contour=rc("foliage", 0),
                c_dark=rc("foliage", 1),
                c_mid=rc("lawn", 2),
                c_lit=rc("foliage", 4),
                serrate=False,
            )

        # 2. Swaying grass blades with left-to-right wind ripple (`- rx * 0.19`)
        for rx_g, ry_g, tdx, tdy, tgrp, s_scale in grass_blades:
            ripple = math.sin(base_phase - rx_g * 0.19) * 1.45 * s_scale
            tx_g = int(round(rx_g + tdx + ripple))
            ty_g = int(round(ry_g + tdy + (0.6 if abs(ripple) > 1.0 else 0.0)))
            c_base = rc("foliage", 0 if tgrp == 0 else 1)
            c_mid = rc("foliage", 2 if tgrp == 0 else (3 if tgrp == 1 else 4))
            c_tip = rc("foliage", 4 if tgrp == 0 else 5)
            _draw_arching_stem(cv, rx_g, ry_g, tx_g, max(1, ty_g), ripple * 0.35, c_base, c_mid)
            cv.px(tx_g, max(1, ty_g), c_tip)
            cv.px(rx_g, ry_g, rc("foliage", 0))

        # Crisp dark root pockets along scalloped bottom border
        for gx, gy in ((5, 14), (9, 14), (13, 14), (17, 14), (22, 14), (26, 14)):
            cv.px(gx, gy, rc("foliage", 0))

        # 3. Nodding Wildflower Buds
        for bx, by, tx, ty, bkind in buds:
            w_val = math.sin(base_phase - bx * 0.19)
            dx_w = int(round(w_val * 1.25))
            _draw_arching_stem(cv, bx, by, tx + dx_w, ty + 1, w_val * 0.4, rc("foliage", 1), rc("foliage", 3))
            bud_c = (
                rc("yellow", 5)
                if bkind == "yellow"
                else (rc("blue", 5) if bkind == "blue" else rc("pink", 4))
            )
            cv.px(tx + dx_w, ty, bud_c)
            cv.px(tx + dx_w, ty + 1, rc("foliage", 2))

        # 4. Tri-Color Wildflower Blossoms nodding smoothly left-to-right
        for bx, by, tx, ty, kind, large in sorted(wildflowers, key=lambda w: w[3]):
            w_val = math.sin(base_phase - bx * 0.19)
            dx_w = int(round(w_val * 1.45))
            dy_w = 1 if abs(dx_w) >= 1 and ty <= 6 else 0
            cx_f = max(2, min(29, tx + dx_w))
            cy_f = max(2, min(12, ty + dy_w))
            _draw_arching_stem(
                cv,
                bx,
                by,
                cx_f,
                cy_f + 1,
                w_val * 0.55,
                rc("foliage", 1),
                rc("foliage", 4),
            )
            _draw_wildflower_bloom(cv, cx_f, cy_f, kind, large)

        frames.append(cv)

    return frames


# ==============================================================================
# 4. `bd-v4-herb-celadine` (1x1 = 16x16px, 8 frames, passable)
#    monster_hunter alchemy harvestable Celandine bush: lobed deep-green rosette leaves
#    + 4 bright 4-petaled golden-yellow blossoms + monster_hunter-Senses harvest glint
# ==============================================================================


def _draw_celandine_flower_4petal(
    cv: Canvas,
    cx: int,
    cy: int,
    variant: int,
) -> None:
    """Sculpt a crisp 4-petaled cruciform golden-yellow Celandine blossom (`yellow[3..5]`)."""
    c_calyx = rc("foliage", 1)
    c_sh = rc("yellow", 3)
    c_lit = rc("yellow", 4)
    c_hi = rc("yellow", 5)
    c_eye = rc("orange", 4)

    cv.px(cx, cy + 2, c_calyx)
    if variant == 0:
        # Distinct diagonal X-cruciform 4-petaled blossom (4 distinct corner petals + stamen!)
        cv.px(cx - 1, cy - 1, c_hi)
        cv.px(cx - 2, cy - 1, c_hi)
        cv.px(cx + 1, cy - 1, c_lit)
        cv.px(cx - 1, cy + 1, c_lit)
        cv.px(cx + 1, cy + 1, c_sh)
        cv.px(cx + 2, cy + 1, c_sh)
        cv.px(cx, cy, c_eye)
    else:
        # Crisp orthogonal/tilted 4-petal cruciform celandine floret
        cv.px(cx, cy - 1, c_hi)
        cv.px(cx - 1, cy, c_hi)
        cv.px(cx + 1, cy, c_lit)
        cv.px(cx, cy + 1, c_sh)
        cv.px(cx, cy, c_eye)


def build_herb_celadine() -> list[Canvas]:
    """Build 8-frame `bd-v4-herb-celadine` (`16x16`px, passable monster_hunter alchemy herb)."""
    n_frames = 8
    # Pinnately-lobed deep-green rosette leaves radiating organically inside 16x16
    rosette_leaves = [
        (7, 10, -5.5, -3.6, 1.8, True),
        (8, 10, 5.4, -3.2, 1.8, False),
        (7, 10, -6.0, 0.8, 1.9, True),
        (8, 10, 5.8, 1.0, 1.9, False),
        (7, 11, -4.6, 3.4, 1.8, False),
        (8, 11, 4.6, 3.4, 1.8, False),
        (7, 9, -2.0, -5.4, 1.7, True),
        (8, 9, 2.2, -5.2, 1.7, True),
        (8, 11, 0.0, 3.6, 1.8, False),
    ]

    # 4 bright 4-petaled golden-yellow blossoms: (cx, cy, variant, sway_weight)
    blossoms = [
        (5, 5, 0, 1.0),
        (11, 6, 1, 1.0),
        (4, 10, 1, 0.4),
        (10, 11, 0, 0.4),
    ]

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = Canvas(16, 16)
        micro_sway = 1 if f in (2, 3) else (-1 if f in (6, 7) else 0)

        # 1. Sculpted pinnately-lobed deep-green rosette (`foliage[0..5]`, zero `#000000`)
        for idx_l, (lx, ly, dx, dy, hw, sun_side) in enumerate(rosette_leaves):
            l_sway = micro_sway * 0.45 if dy < -1.0 else 0.0
            _sculpt_serrated_leaf(
                cv,
                lx,
                ly,
                dx + l_sway,
                dy,
                hw,
                c_contour=rc("foliage", 0),
                c_dark=rc("foliage", 1),
                c_mid=rc("foliage", 3 if sun_side else 2),
                c_lit=rc("foliage", 5 if (sun_side and idx_l < 4) else 4),
                c_tip=rc("foliage", 5) if sun_side else None,
                serrate=True,
            )

        # Herbal leaf-lobe notches & sunlit crown highlights
        cv.px(7, 10, rc("foliage", 0))
        cv.px(8, 10, rc("green", 1))
        cv.px(3, 8, rc("foliage", 5))
        cv.px(6, 7, rc("foliage", 4))
        cv.px(9, 8, rc("foliage", 3))
        cv.px(7, 13, rc("foliage", 0))
        cv.px(11, 13, rc("foliage", 0))

        # Tiny unopened golden bud near upper center
        bud_x = 8 + (1 if f in (2, 3) else 0)
        cv.px(bud_x, 4, rc("foliage", 2))
        cv.px(bud_x, 3, rc("yellow", 4))

        # 2. Stems + 4 bright 4-petaled golden-yellow blossoms
        for bcx, bcy, bvar, sw_w in blossoms:
            shift_x = int(round(micro_sway * sw_w)) if sw_w >= 0.8 else 0
            fx = max(2, min(13, bcx + shift_x))
            cv.px(fx, bcy + 1, rc("foliage", 2))
            _draw_celandine_flower_4petal(cv, fx, bcy, bvar)

        # 3. Subtle monster_hunter-Senses Alchemy Harvest Sparkle Glint pulsing across 8 frames
        if f == 0:
            cv.px(5, 4, rc("yellow", 5))
        elif f == 1:
            cv.px(8, 2, rc("yellow", 5))
        elif f == 2:
            # Canonical rep_frame=2: crisp 4-arm monster_hunter harvest sparkle above crown
            cv.px(8, 2, rc("white", 6))
            for dx_s, dy_s in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                cv.px(8 + dx_s, 2 + dy_s, rc("yellow", 4))
        elif f == 3:
            cv.px(8, 2, rc("yellow", 4))
            cv.px(12, 3, rc("yellow", 5))
        elif f == 5:
            cv.px(13, 8, rc("yellow", 5))
        elif f == 6:
            cv.px(13, 8, rc("white", 6))
            for dx_s, dy_s in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                cv.px(13 + dx_s, 8 + dy_s, rc("yellow", 4))
        elif f == 7:
            cv.px(13, 8, rc("yellow", 4))

        frames.append(cv)

    return frames


# ==============================================================================
# 5. `bd-v4-reeds-sway` (2x2 = 32x32px, 8 frames, shoreline/land)
#    Dense clump of tall riverbank cattails & marsh reeds: damp mossy root hummock
#    + 11 slender arching stalks + brown cattail cylinders + feathery straw plumes
# ==============================================================================


def _draw_mossy_hummock(cv: Canvas) -> None:
    """Sculpt damp riverbank mossy root hummock at `y=23..30, x=4..27` (`moss[0..3]`/`foliage[0..2]`)."""
    for y in range(27, 31):
        for x in range(5, 28):
            d = ((x - 16.5) / 11.2) ** 2 + ((y - 28.5) / 2.3) ** 2
            if d <= 0.72:
                cv.px(x, y, rc("foliage", 0))
            elif d <= 1.0 and (x + y) % 2 == 0:
                cv.px(x, y, rc("moss", 0))

    mounds = [(10.5, 27.0, 5.8, 2.6), (16.2, 26.8, 6.8, 3.0), (22.0, 27.2, 5.5, 2.5)]
    pts: set[tuple[int, int]] = set()
    for y in range(23, 30):
        for x in range(4, 28):
            for mx, my, rx, ry in mounds:
                if ((x - mx) / rx) ** 2 + ((y - my) / ry) ** 2 <= 1.0:
                    pts.add((x, y))
                    break

    for x, y in pts:
        is_edge = any((x + dx, y + dy) not in pts for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        h = hash2d(x, y, 509)
        if is_edge and y >= 27:
            cv.px(x, y, rc("moss", 0) if x < 18 else rc("foliage", 0))
        elif y <= 25 and x < 21:
            cv.px(x, y, rc("moss", 3 if h % 3 == 0 else 2))
        elif (h % 5) == 0:
            cv.px(x, y, rc("foliage", 2 if y < 27 else 1))
        else:
            cv.px(x, y, rc("moss", 1 if y >= 27 else 2))


def _draw_cattail_stalk(
    cv: Canvas,
    bx: int,
    by: int,
    height: int,
    base_lean: float,
    sway: float,
    thick_head: bool,
) -> None:
    """Draw 1 slender arching stalk topped with a fuzzy brown cattail cylinder (`wood[2..4]`, `cedar[5]`)."""
    steps = height * 2
    head_pts: list[tuple[int, int, float]] = []
    tip_xy = (bx, by - height)

    for i in range(steps + 1):
        t = i / max(1, steps)
        bend = (base_lean + sway) * (t ** 1.65)
        x = int(round(bx + bend))
        y = int(round(by - height * t))
        if t == 1.0:
            tip_xy = (x, y)
        if t < 0.65:
            c_st = rc("foliage", 1 if t < 0.22 else (2 if t < 0.45 else 4))
            cv.px(x, y, c_st)
        elif 0.67 <= t <= 0.90:
            head_pts.append((x, y, (t - 0.67) / 0.23))
        else:
            cv.px(x, y, rc("cedar", 5) if t < 0.96 else rc("straw", 4))

    seen_y: set[int] = set()
    for hx, hy, ht in head_pts:
        if hy in seen_y:
            continue
        seen_y.add(hy)
        if ht < 0.14 or ht > 0.86:
            cv.px(hx, hy, rc("wood", 2))
            if thick_head:
                cv.px(hx - 1, hy, rc("wood", 3))
        else:
            cv.px(hx - 1, hy, rc("wood", 4))
            cv.px(hx, hy, rc("wood", 3))
            if thick_head:
                cv.px(hx + 1, hy, rc("wood", 2))
    cv.px(tip_xy[0], tip_xy[1], rc("cedar", 5))


def _draw_reed_plume_stalk(
    cv: Canvas,
    bx: int,
    by: int,
    height: int,
    base_lean: float,
    sway: float,
) -> None:
    """Draw 1 slender marsh reed stalk (`foliage[1..5]`/`straw[2..4]`) with feathery `straw[3..5]` plume."""
    steps = height * 2
    plume_anchor = (bx, by - height)
    for i in range(steps + 1):
        t = i / max(1, steps)
        bend = (base_lean + sway) * (t ** 1.7)
        x = int(round(bx + bend))
        y = int(round(by - height * t))
        if t < 0.45:
            cv.px(x, y, rc("foliage", 2 if t < 0.25 else 3))
        elif t < 0.76:
            cv.px(x, y, rc("straw", 2 if t < 0.62 else 3))
        else:
            cv.px(x, y, rc("straw", 4))
            if abs(t - 0.80) < 0.04:
                plume_anchor = (x, y)

    px0, py0 = plume_anchor
    wind_dir = 1 if (base_lean + sway) >= 0 else -1
    wisps = [
        (0, -1, rc("straw", 5)),
        (wind_dir, -2, rc("straw", 5)),
        (wind_dir * 2, -2, rc("straw", 4)),
        (wind_dir, -1, rc("straw", 4)),
        (wind_dir * 2, -1, rc("straw", 3)),
        (-wind_dir, -1, rc("straw", 4)),
        (0, -3, rc("straw", 5)),
        (wind_dir, -3, rc("straw", 4)),
    ]
    for wx, wy, wc in wisps:
        cv.px(px0 + wx, py0 + wy, wc)


def build_reeds_sway() -> list[Canvas]:
    """Build 8-frame `bd-v4-reeds-sway` (`32x32`px, riverbank cattails & marsh reeds)."""
    n_frames = 8
    # Exactly 11 slender arching stalks (5 brown cattails + 6 feathery straw reed plumes)
    stalks = [
        ("plume", 8, 25, 19, -2.2, False, 0.2),
        ("cattail", 12, 25, 22, -1.2, False, 0.6),
        ("plume", 16, 25, 23, 0.4, False, 1.0),
        ("cattail", 20, 25, 21, 1.5, False, 1.4),
        ("plume", 24, 25, 18, 2.6, False, 1.8),
        ("cattail", 9, 26, 20, -2.6, True, 0.4),
        ("plume", 13, 26, 18, -0.8, False, 0.9),
        ("cattail", 15, 26, 23, 0.2, True, 1.2),
        ("plume", 18, 26, 19, 1.2, False, 1.6),
        ("cattail", 22, 26, 20, 2.2, True, 2.0),
        ("plume", 25, 27, 15, 3.0, False, 2.3),
    ]
    sword_blades = [
        (6, 27, -4.2, -9.0, 1.2, 0.5),
        (9, 27, -5.0, -12.5, 1.3, 0.8),
        (14, 27, -2.5, -10.5, 1.2, 1.1),
        (18, 27, 2.8, -11.0, 1.2, 1.4),
        (23, 27, 5.0, -12.0, 1.3, 1.7),
        (26, 27, 4.2, -8.5, 1.2, 2.0),
        (11, 28, -3.5, -5.5, 1.4, 0.2),
        (21, 28, 3.8, -5.5, 1.4, 0.2),
    ]

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = Canvas(32, 32)
        theta = 2.0 * math.pi * (f / n_frames)

        # 1. Damp mossy root hummock at bottom
        _draw_mossy_hummock(cv)

        # 2. Back sword-leaf reed blades
        for idx_s, (sx, sy, sdx, sdy, shw, sp_off) in enumerate(sword_blades[:6]):
            b_sway = math.sin(theta - sp_off) * 1.5
            _sculpt_serrated_leaf(
                cv,
                sx,
                sy,
                sdx + b_sway,
                sdy,
                shw,
                c_contour=rc("foliage", 0),
                c_dark=rc("foliage", 1),
                c_mid=rc("foliage", 3 if idx_s % 2 == 0 else 2),
                c_lit=rc("foliage", 4 if idx_s < 4 else 5),
                c_tip=rc("straw", 3) if idx_s % 3 == 0 else rc("foliage", 5),
                serrate=False,
            )

        # 3. 11 smoothly bending cattail & marsh reed stalks
        for kind, bx, by, h_st, b_lean, thick, p_off in stalks:
            sway = math.sin(theta - p_off) * 2.15
            if kind == "cattail":
                _draw_cattail_stalk(cv, bx, by, h_st, b_lean, sway, thick)
            else:
                _draw_reed_plume_stalk(cv, bx, by, h_st, b_lean, sway)

        # 4. Front sedge blades anchoring stalk bases into mossy hummock
        for sx, sy, sdx, sdy, shw, sp_off in sword_blades[6:]:
            b_sway = math.sin(theta - sp_off) * 0.6
            _sculpt_serrated_leaf(
                cv,
                sx,
                sy,
                sdx + b_sway,
                sdy,
                shw,
                c_contour=rc("foliage", 0),
                c_dark=rc("moss", 1),
                c_mid=rc("foliage", 3),
                c_lit=rc("foliage", 5),
                serrate=False,
            )

        frames.append(cv)

    return frames


# ==============================================================================
# 6. `bd-v4-lotus-ripple` (2x2 = 32x32px, 8 frames, WATER SURFACE — NO SHADOW!)
#    3 floating notched lily pads + multi-layered pink-and-white lotus blossom
#    + 1 small bud + expanding concentric `glass[5..6]`/`teal[4]` water ripples
# ==============================================================================


def _draw_water_ripple_ring(
    cv: Canvas,
    cx: float,
    cy: float,
    prog: float,
) -> None:
    """Draw expanding concentric 3/4 elliptical water ripple arcs (`glass[5..6]` / `teal[4]`)."""
    rx = 7.8 + prog * 7.4
    ry = 5.0 + prog * 4.8
    if prog < 0.38:
        c_main = rc("glass", 6)
        c_sec = rc("glass", 5)
    elif prog < 0.72:
        c_main = rc("glass", 5)
        c_sec = rc("teal", 4)
    else:
        c_main = rc("teal", 4)
        c_sec = rc("glass", 4)

    n_steps = 84
    for i in range(n_steps):
        ang = (2.0 * math.pi * i) / n_steps
        sector = int((ang / (2.0 * math.pi)) * 8 + prog * 2.0) % 4
        if prog > 0.74 and (i % 3 == 0):
            continue
        if sector == 1 and (i % 5 < 3):
            continue
        if prog > 0.55 and sector == 3 and (i % 4 < 2):
            continue
        px_r = int(round(cx + math.cos(ang) * rx))
        py_r = int(round(cy + math.sin(ang) * ry))
        if 0 <= px_r < cv.w and 0 <= py_r < cv.h:
            is_sun_arc = math.cos(ang + 0.8) > 0.15
            cv.px(px_r, py_r, c_main if is_sun_arc else c_sec)


def _draw_notched_lily_pad(
    cv: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    notch_angle: float,
    seed: int,
) -> None:
    """Sculpt a floating notched circular 3/4 lily pad (`teal[0]` water rim, zero land shadow)."""
    pts: set[tuple[int, int]] = set()
    x0, x1 = int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1))
    y0, y1 = int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1))

    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d2 = dx * dx + dy * dy
            if d2 > 1.0:
                continue
            ang = math.atan2(dy, dx)
            diff = abs((ang - notch_angle + math.pi) % (2.0 * math.pi) - math.pi)
            if diff < 0.36 and d2 > 0.08:
                continue
            pts.add((x, y))

    for x, y in pts:
        is_rim = any((x + dx, y + dy) not in pts for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        rel_light = -(x - cx) * 0.65 - (y - cy) * 0.95
        h = hash2d(x, y, seed)
        if is_rim:
            if (y - cy) >= 0.35 or (x - cx) > rx * 0.42:
                cv.px(x, y, rc("teal", 0))
            else:
                cv.px(x, y, rc("green", 2))
            continue

        dist = math.hypot((x - cx) / rx, (y - cy) / ry)
        if dist < 0.24:
            cv.px(x, y, rc("foliage", 2))
        elif rel_light > rx * 0.42:
            cv.px(x, y, rc("foliage", 6) if (h % 3 == 0) else rc("foliage", 5))
        elif rel_light > -rx * 0.05:
            cv.px(x, y, rc("green", 3) if (h % 4 == 0) else rc("foliage", 4))
        elif rel_light > -rx * 0.45:
            cv.px(x, y, rc("green", 2) if (h % 3 == 0) else rc("foliage", 3))
        else:
            cv.px(x, y, rc("foliage", 1))


def _draw_sacred_lotus(cv: Canvas, cx: int, cy: int, shimmer: int) -> None:
    """Sculpt a multi-layered 3/4 pink-and-white lotus blossom (`9x7`px) + `yellow[5]` heart."""
    c_base = rc("pink", 2)
    c_outer = rc("pink", 3)
    c_mid = rc("pink", 4)
    c_pale = rc("pink", 5)
    c_w1 = rc("white", 5)
    c_w2 = rc("white", 6)
    c_gold = rc("yellow", 5)
    c_gold_sh = rc("yellow", 4)

    # Outer spreading rose-pink base petals resting on the pad
    for dx in (-3, -2, -1, 0, 1, 2, 3):
        cv.px(cx + dx, cy + 2, c_base if abs(dx) >= 2 else c_outer)
    cv.px(cx - 4, cy + 1, c_outer)
    cv.px(cx + 4, cy + 1, c_base)
    cv.px(cx - 2, cy + 3, c_base)
    cv.px(cx, cy + 3, c_outer)
    cv.px(cx + 2, cy + 3, c_base)

    # Middle cupped lotus petals
    for dx, c_p in ((-3, c_mid), (-2, c_pale), (-1, c_mid), (1, c_mid), (2, c_outer), (3, c_outer)):
        cv.px(cx + dx, cy + 1, c_p)
    cv.px(cx, cy + 1, c_pale)

    # Upper-mid upright petals
    cv.px(cx - 3, cy, c_pale)
    cv.px(cx - 2, cy, c_w1)
    cv.px(cx - 1, cy, c_pale)
    cv.px(cx + 1, cy, c_pale)
    cv.px(cx + 2, cy, c_mid)
    cv.px(cx + 3, cy, c_outer)

    # Pointed sunlit white-and-blush crown petal tips
    cv.px(cx - 2, cy - 1, c_w2)
    cv.px(cx - 1, cy - 1, c_w1)
    cv.px(cx, cy - 1, c_w2)
    cv.px(cx + 1, cy - 1, c_pale)
    cv.px(cx + 2, cy - 1, c_w1 if shimmer == 0 else c_pale)
    cv.px(cx, cy - 2, c_w2)
    cv.px(cx - 2, cy - 2, c_w1)
    cv.px(cx + 2, cy - 2, c_pale)

    # Golden lotus seed-pod & stamen heart
    cv.px(cx, cy, c_gold)
    cv.px(cx + 1, cy, c_gold_sh if shimmer == 0 else c_gold)


def _draw_lotus_bud(cv: Canvas, cx: int, cy: int) -> None:
    """Sculpt 1 plump unopened rose-and-white lotus teardrop bud in green sepals."""
    cv.px(cx, cy + 2, rc("teal", 0))
    cv.px(cx - 1, cy + 1, rc("green", 3))
    cv.px(cx, cy + 1, rc("green", 2))
    cv.px(cx + 1, cy + 1, rc("teal", 0))
    cv.px(cx - 1, cy, rc("pink", 4))
    cv.px(cx, cy, rc("pink", 3))
    cv.px(cx + 1, cy, rc("pink", 2))
    cv.px(cx - 1, cy - 1, rc("pink", 5))
    cv.px(cx, cy - 1, rc("white", 5))
    cv.px(cx, cy - 2, rc("white", 6))


def build_lotus_ripple() -> list[Canvas]:
    """Build 8-frame `bd-v4-lotus-ripple` (`32x32`px, water surface — transparent bg, zero shadow)."""
    n_frames = 8
    frames: list[Canvas] = []

    for f in range(n_frames):
        cv = Canvas(32, 32)
        theta = 2.0 * math.pi * (f / n_frames)

        # 1. Expanding concentric water ripple arcs on transparent water surface
        for ring_i in range(2):
            prog = ((f / n_frames) + ring_i * 0.5) % 1.0
            _draw_water_ripple_ring(cv, 15.5, 17.5, prog)

        # Secondary ripple wavelet around upper-right pad
        prog_sub = ((f / n_frames) + 0.25) % 1.0
        sub_rx = 5.5 + prog_sub * 3.8
        sub_ry = 3.8 + prog_sub * 2.6
        for k in range(0, 36, 2):
            ang = (2.0 * math.pi * k) / 36
            if math.sin(ang) < 0.1 and math.cos(ang) < 0.0:
                continue
            if prog_sub > 0.72 and k % 4 == 0:
                continue
            wx = int(round(21.5 + math.cos(ang) * sub_rx))
            wy = int(round(12.2 + math.sin(ang) * sub_ry))
            cv.px_if_empty(wx, wy, rc("glass", 5) if prog_sub < 0.45 else rc("teal", 4))

        bob_main = 1 if f in (4, 5) else 0
        bob_sec = 1 if f in (1, 2) else 0

        # 2. Three floating notched circular 3/4 lily pads
        _draw_notched_lily_pad(cv, 21.5, 11.8 + bob_sec * 0.5, 5.6, 3.9, -0.35, 311)
        _draw_notched_lily_pad(cv, 20.8, 22.0 + bob_main * 0.5, 5.4, 3.8, 1.15, 317)
        _draw_notched_lily_pad(cv, 12.2, 16.8 + bob_main * 0.5, 7.6, 5.3, -2.55, 307)

        # Sunlit wet sheen highlights (`foliage[6]`) on each pad
        cv.px(9, 15 + bob_main, rc("foliage", 6))
        cv.px(8, 16 + bob_main, rc("foliage", 6))
        cv.px(20, 10 + bob_sec, rc("foliage", 6))
        cv.px(19, 21 + bob_main, rc("foliage", 6))

        # 3. Sculpted multi-layered pink-and-white lotus blossom + 1 small plump bud
        _draw_sacred_lotus(cv, 12, 14 + bob_main, 1 if math.sin(theta) > 0.3 else 0)
        _draw_lotus_bud(cv, 23, 10 + bob_sec)

        frames.append(cv)

    return frames


# ==============================================================================
# Batch Entrypoint
# ==============================================================================


def build_all() -> None:
    """Generate & verify all 6 Pack D swaying flora kits (rep_frame=2)."""
    save_png_kit("bd-v4-moonflower-clump", build_moonflower_clump(), rep_frame=2)
    save_png_kit("bd-v4-whiteflower-clump", build_whiteflower_clump(), rep_frame=2)
    save_png_kit("bd-v4-wildflower-sway", build_wildflower_sway(), rep_frame=2)
    save_png_kit("bd-v4-herb-celadine", build_herb_celadine(), rep_frame=2)
    save_png_kit("bd-v4-reeds-sway", build_reeds_sway(), rep_frame=2)
    save_png_kit("bd-v4-lotus-ripple", build_lotus_ripple(), rep_frame=2)


if __name__ == "__main__":
    build_all()
