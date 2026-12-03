#!/usr/bin/env python3
"""Worker W05 — Pack K-A: 『변경 용병과 잿빛 마녀』(魔女と傭兵) Earth Magic, Slain Behemoth,
Monster Butcher Table & Magic-Stone Appraisal Scales (`beodeul-ogv2-v5`).

Produces 5 locked-palette (`fable-city.json`, `pv=0, av=0, #000000=0px`) 3/4 RPG kits:
1. `bd-v5-earth-spears-crater`   (3x3 = 48x48px, 12f) — ash_witch's 3-spear earth magic crater
2. `bd-v5-earth-wall-shield`     (3x2 = 48x32px,  1f) — Raised 5-slab rock bulwark w/ scorch & arrows
3. `bd-v5-slain-behemoth-carcass`(4x3 = 64x48px,  8f) — Slain armored behemoth w/ broadsword & mana vapor
4. `bd-v5-monster-butcher-table` (3x2 = 48x32px,  1f) — Guild dismantling workbench & stretched hide rack
5. `bd-v5-magic-stone-scales`    (2x2 = 32x32px, 12f) — Velvet appraisal table & brass magic-stone scales
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from ogv2_craft_v5 import (  # noqa: E402
    Canvas,
    Color,
    draw_ground_shadow,
    draw_sparkle,
    fill_wood_planks,
    hash2d,
    rc,
    save_png_kit,
)


# ==============================================================================
# Shared Geometric & Material Helpers for Pack K-A
# ==============================================================================


def _sculpt_faceted_spear(
    cv: Canvas,
    bx: float,
    by: float,
    tx: float,
    ty: float,
    base_r: float,
    *,
    light_ramp: str = "stone",
    shade_ramp: str = "ibushi",
    ridge_cool: bool = True,
    seed: int = 11,
) -> None:
    """Sculpt a colossal 3/4 prismatic granite/basalt spear thrusting from `(bx, by)`
    up-right to `(tx, ty)` with angular cleaved stone shoulders, sunlit top-left bevel,
    razor central ridge, and dark cleaved underside.
    """
    dx = tx - bx
    dy = ty - by
    length = max(1.0, math.hypot(dx, dy))
    ux = dx / length
    uy = dy / length
    # Unit normal pointing toward top-left (sunlit side when thrusting up-right)
    nx = uy
    ny = -ux
    if nx + ny > 0:
        nx, ny = -nx, -ny

    pad = int(math.ceil(base_r)) + 4
    x0 = max(0, int(math.floor(min(bx, tx))) - pad)
    x1 = min(cv.w - 1, int(math.ceil(max(bx, tx))) + pad)
    y0 = max(0, int(math.floor(min(by, ty))) - pad)
    y1 = min(cv.h - 1, int(math.ceil(max(by, ty))) + pad)

    pts: dict[tuple[int, int], tuple[float, float, float]] = {}
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            rx = x - bx
            ry = y - by
            along = rx * ux + ry * uy
            if along < -1.5 or along > length + 0.5:
                continue
            t = max(0.0, min(1.0, along / length))
            perp = rx * nx + ry * ny

            # Angular basalt cleavage shoulders at t=0.28 and t=0.58 so spears read as chiseled rock
            shoulder_tl = 1.08 if t < 0.28 else (0.96 if t < 0.58 else 0.88)
            shoulder_br = 1.14 if t < 0.34 else (1.00 if t < 0.64 else 0.90)
            hw_tl = base_r * ((1.0 - t) ** 0.68) * shoulder_tl
            hw_br = base_r * ((1.0 - t) ** 0.65) * shoulder_br
            if along < 0:
                root_fade = max(0.0, 1.0 + along / 1.6)
                hw_tl *= root_fade
                hw_br *= root_fade

            lim = hw_tl if perp >= 0 else hw_br
            if abs(perp) <= max(0.48, lim):
                pts[(x, y)] = (t, perp, max(0.55, lim))

    for (x, y), (t, perp, lim) in pts.items():
        is_edge = any(
            (x + ox, y + oy) not in pts for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        rel = perp / lim  # +1 = top-left sunlit edge, -1 = bottom-right cleaved edge
        h = hash2d(x, y, seed)
        cleave = (int(t * length * 0.9) - int(perp * 1.3)) % 7 == 0

        if is_edge:
            if t > 0.91:
                cv.px(x, y, rc("coolwhite", 4) if rel >= 0 else rc(shade_ramp, 1))
            elif rel > 0.12:
                cv.px(x, y, rc(light_ramp, 1))
            else:
                cv.px(x, y, rc(shade_ramp, 0))
            continue

        # Crisp razor ridge running along upper-center spine
        if 0.06 <= rel <= 0.32:
            if ridge_cool and (t > 0.28 or (h % 3 == 0)):
                c = rc("coolwhite", 5 if t > 0.60 else 4)
            else:
                c = rc(light_ramp, 6)
        elif rel > 0.32:
            idx = 5 + (1 if (t > 0.40 and (h % 3 != 0)) else 0)
            if cleave:
                idx -= 1
            c = rc(light_ramp, idx)
        elif rel >= -0.44:
            idx = 3 + (1 if (rel > -0.10 and not cleave) else 0)
            if cleave or (h & 7) == 0:
                idx = 2
            c = rc(shade_ramp, idx)
        else:
            idx = 1 if (rel > -0.76 and (h % 4 != 0)) else 0
            c = rc(shade_ramp, idx + 1 if idx == 0 and t > 0.55 else idx)
        cv.px(x, y, c)

    # Razor-sharp tip pixel & penultimate ridge highlight
    ix, iy = int(round(tx)), int(round(ty))
    cv.px(ix, iy, rc("coolwhite", 5))
    cv.px(int(round(tx - ux)), int(round(ty - uy)), rc(light_ramp, 6))


def _draw_crater_clod(
    cv: Canvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    tilt_dir: int = -1,
    ramp: str = "flagstone",
    seed: int = 31,
) -> None:
    """Draw an upturned broken flagstone/earth slab around an impact rim."""
    pts: set[tuple[int, int]] = set()
    for y in range(cy - ry - 1, cy + ry + 2):
        for x in range(cx - rx - 1, cx + rx + 2):
            nx = (x - cx) / max(1.0, float(rx))
            ny = (y - cy) / max(1.0, float(ry))
            skew = 0.30 * tilt_dir * ny
            if (nx + skew) ** 2 + ny * ny <= 1.05:
                pts.add((x, y))
    for x, y in pts:
        edge = any((x + dx, y + dy) not in pts for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if edge:
            cv.px(x, y, rc(ramp, 0 if y >= cy else 1))
            continue
        h = hash2d(x, y, seed)
        if y < cy:
            cv.px(x, y, rc(ramp, 4 + (h % 2)))
        elif x - cx < 0:
            cv.px(x, y, rc(ramp, 3))
        else:
            cv.px(x, y, rc(ramp, 1 + (h % 2)))


def _draw_curved_ivory_horn(
    cv: Canvas,
    p0: tuple[float, float],
    p1: tuple[float, float],
    p2: tuple[float, float],
    r_base: float,
    r_tip: float,
    *,
    shade_bias: int = 0,
    seed: int = 77,
) -> None:
    """Sculpt a segmented curved monster horn along quadratic Bezier `(p0, p1, p2)`
    using the `cream[0..6]` ivory ramp with crisp growth rings & top-left specular ridge.
    """
    steps = 48
    samples: list[tuple[float, float, float, float, float, float]] = []
    arc = 0.0
    prev_x, prev_y = p0
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        bx = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
        by = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
        if i > 0:
            arc += math.hypot(bx - prev_x, by - prev_y)
        prev_x, prev_y = bx, by
        tx = 2 * mt * (p1[0] - p0[0]) + 2 * t * (p2[0] - p1[0])
        ty = 2 * mt * (p1[1] - p0[1]) + 2 * t * (p2[1] - p1[1])
        tl = max(1e-4, math.hypot(tx, ty))
        rad = r_base * ((1.0 - t) ** 0.82) + r_tip * (t ** 0.82)
        samples.append((bx, by, tx / tl, ty / tl, rad, arc))

    xs = [s[0] for s in samples]
    ys = [s[1] for s in samples]
    pad = int(math.ceil(r_base)) + 2
    x0 = max(0, int(math.floor(min(xs))) - pad)
    x1 = min(cv.w - 1, int(math.ceil(max(xs))) + pad)
    y0 = max(0, int(math.floor(min(ys))) - pad)
    y1 = min(cv.h - 1, int(math.ceil(max(ys))) + pad)

    hit: dict[tuple[int, int], tuple[float, float, float, float]] = {}
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            best_d = 999.0
            best_info = (0.0, 0.0, 1.0, 0.0)
            for idx, (bx, by, ux, uy, rad, arc_s) in enumerate(samples):
                d = math.hypot(x - bx, y - by)
                if d <= rad and d < best_d:
                    best_d = d
                    rx = (x - bx) / max(0.5, rad)
                    ry = (y - by) / max(0.5, rad)
                    light = -(rx * 0.68 + ry * 0.74)
                    best_info = (idx / steps, light, rad, arc_s)
            if best_d < 999.0:
                hit[(x, y)] = best_info

    for (x, y), (t, light, rad, arc_s) in hit.items():
        edge = any((x + dx, y + dy) not in hit for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if edge:
            if t > 0.88:
                cv.px(x, y, rc("cream", max(1, 3 + shade_bias)))
            else:
                cv.px(x, y, rc("cream", 0) if light < 0.25 else rc("cream", 1))
            continue
        ring_groove = (int(round(arc_s * 1.05)) % 3 == 0) and t < 0.78
        h = hash2d(x, y, seed)
        if ring_groove:
            idx = 2 + shade_bias
        elif light > 0.30:
            idx = 6 + shade_bias if t < 0.82 else 5 + shade_bias
        elif light > -0.15:
            idx = 4 + shade_bias + (1 if (h % 4 == 0) else 0)
        else:
            idx = 2 + shade_bias - (1 if light < -0.55 else 0)
        if t > 0.82:
            idx = min(idx, 3 + shade_bias)
        cv.px(x, y, rc("cream", max(0, min(6, idx))))


# ==============================================================================
# 1. bd-v5-earth-spears-crater (3x3 = 48x48px, 12 frames)
# ==============================================================================


def build_earth_spears_crater() -> None:
    """ash_witch's Signature Earth Magic: shattered radial crater with 3 colossal
    razor-faceted granite/basalt rock spears thrusting diagonally upward-right,
    laced with pulsing cyan-ash witch-mana fissures & floating dust motes (12f).
    """
    w, h, n_frames = 48, 48, 12
    base = Canvas(w, h)

    # 1. Grounded contact shadow beneath crater rim and beneath overhanging spear tips
    draw_ground_shadow(base, 21.0, 37.0, 18.8, 8.8, outer=rc("pavement", 1), inner=rc("ink", 0))
    draw_ground_shadow(base, 35.0, 39.5, 10.5, 5.2, outer=rc("pavement", 1), inner=rc("pavement", 0))

    # 2. Churned earth & shattered stone radial crater basin (cx=20, cy=36.5)
    cx, cy = 20.0, 36.5
    for y in range(26, 47):
        for x in range(2, 44):
            nx = (x - cx) / 18.0
            ny = (y - cy) / 8.6
            d2 = nx * nx + ny * ny
            hv = hash2d(x, y, 501)
            ang = math.atan2(ny, nx)
            jag = 0.12 * math.sin(ang * 7.0 + 0.6) + 0.06 * ((hv % 5) - 2) / 2.0
            if d2 > 1.0 + jag:
                continue
            if d2 > 0.84 + jag:
                if (hv % 5 == 0) and y < 38:
                    base.px(x, y, rc("moss", 1 + (hv % 3)))
                else:
                    base.px(x, y, rc("soil", 0 if y >= cy else 1 + (hv % 2)))
            elif d2 > 0.48:
                lit = 1 if (nx + ny < -0.15) else 0
                base.px(x, y, rc("soil", 2 + lit + (hv % 2)))
            else:
                base.px(x, y, rc("ink", 0) if d2 < 0.24 else rc("soil", 0 + (hv & 1)))

    # Radial upturned broken flagstone slabs around back & side crater rim
    _draw_crater_clod(base, 7, 34, 4, 2, tilt_dir=-1, ramp="flagstone", seed=12)
    _draw_crater_clod(base, 13, 29, 4, 2, tilt_dir=-1, ramp="stone", seed=19)
    _draw_crater_clod(base, 22, 28, 4, 2, tilt_dir=1, ramp="flagstone", seed=23)
    _draw_crater_clod(base, 31, 31, 4, 2, tilt_dir=1, ramp="stone", seed=29)
    _draw_crater_clod(base, 38, 36, 4, 3, tilt_dir=1, ramp="flagstone", seed=37)

    # Static witch-mana bed cracks inside the crater floor before spears erupt
    crater_veins: list[tuple[int, int, int]] = [
        (8, 36, 1), (9, 36, 2), (10, 37, 3), (11, 37, 4), (12, 38, 4),
        (16, 40, 2), (17, 39, 4), (18, 39, 5), (19, 38, 5), (20, 38, 5),
        (24, 39, 4), (25, 39, 4), (26, 40, 3), (27, 41, 2), (28, 41, 1),
        (22, 34, 3), (23, 34, 3), (24, 34, 2), (25, 33, 1),
    ]
    for vx, vy, vtier in crater_veins:
        base.px(vx, vy, rc("teal", min(4, vtier)))

    # 3. Three colossal razor-faceted granite/basalt rock spears thrusting up-right:
    # Spear A (Rear-Left High Granite Spear): (9, 34) -> (24, 3)
    _sculpt_faceted_spear(
        base, 9.5, 34.0, 24.0, 3.0, 4.7,
        light_ramp="stone", shade_ramp="ibushi", ridge_cool=True, seed=103,
    )

    # Spear B (Right-Flank Basalt Spear): (23, 39) -> (45, 14)
    _sculpt_faceted_spear(
        base, 23.0, 39.0, 45.0, 14.0, 4.9,
        light_ramp="stone", shade_ramp="kawara", ridge_cool=False, seed=207,
    )

    # Spear C (Hero Center Colossal Spear): (14, 38) -> (39, 2)
    _sculpt_faceted_spear(
        base, 14.0, 38.0, 39.0, 2.0, 6.1,
        light_ramp="stone", shade_ramp="ibushi", ridge_cool=True, seed=311,
    )

    # Continuous branching witch-mana fissures etched along the 3 spears
    spear_fissures: list[tuple[int, int, float]] = [
        # Main spear continuous lightning-fissure climbing from base (15,35) -> (32,12)
        (15, 35, 0.05), (16, 34, 0.09), (16, 33, 0.12), (17, 32, 0.16), (18, 31, 0.20),
        (19, 30, 0.23), (19, 29, 0.26), (20, 28, 0.30), (21, 27, 0.33), (21, 26, 0.36),
        (22, 25, 0.40), (23, 24, 0.44), (24, 23, 0.48), (25, 21, 0.56), (26, 20, 0.62),
        (27, 19, 0.66), (28, 17, 0.72), (29, 16, 0.78), (30, 15, 0.82), (31, 13, 0.88),
        # Branching side vein on main spear
        (20, 29, 0.32), (21, 29, 0.35), (22, 29, 0.38), (23, 28, 0.44),
        # Rear-left spear vein
        (11, 30, 0.14), (12, 29, 0.18), (13, 27, 0.26), (13, 26, 0.30), (14, 25, 0.35),
        (15, 23, 0.44), (16, 21, 0.52), (17, 19, 0.62), (18, 16, 0.74),
        # Lower-right spear vein
        (26, 36, 0.14), (27, 35, 0.19), (28, 34, 0.24), (29, 33, 0.30), (30, 32, 0.36),
        (32, 30, 0.48), (34, 28, 0.58), (35, 27, 0.64), (37, 25, 0.76),
    ]
    for fx, fy, _ in spear_fissures:
        base.px(fx, fy, rc("teal", 1))

    # 4. Foreground overlapping upturned collar boulders & soil teeth burying spear roots
    _draw_crater_clod(base, 10, 39, 5, 3, tilt_dir=-1, ramp="stone", seed=41)
    _draw_crater_clod(base, 18, 42, 6, 3, tilt_dir=-1, ramp="flagstone", seed=47)
    _draw_crater_clod(base, 28, 42, 5, 3, tilt_dir=1, ramp="stone", seed=53)
    for gx, gy, gc in (
        (5, 40, rc("soil", 3)), (6, 41, rc("soil", 1)),
        (14, 44, rc("soil", 4)), (15, 44, rc("soil", 2)),
        (23, 44, rc("flagstone", 4)), (24, 45, rc("flagstone", 1)),
        (34, 43, rc("soil", 3)), (35, 44, rc("soil", 1)),
        (40, 40, rc("stone", 4)), (41, 41, rc("stone", 1)),
    ):
        base.px(gx, gy, gc)

    # 5. Generate 12 seamless animation frames (stationary rock/crater pixels never change)
    levitating_pebbles = [
        (7, 20, 0.0, "stone"),
        (30, 7, 2.1, "stone"),
        (41, 28, 4.2, "flagstone"),
        (15, 11, 1.1, "ibushi"),
    ]
    mana_motes = [
        (11, 24, 0.00),
        (23, 15, 0.33),
        (34, 21, 0.66),
        (28, 9, 0.50),
        (39, 32, 0.17),
    ]

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / n_frames)
        wave_pos = f / n_frames

        for vx, vy, vtier in crater_veins:
            glow = 0.5 + 0.5 * math.sin(phase - vtier * 0.35)
            if glow > 0.72:
                cv.px(vx, vy, rc("glass", 6))
            elif glow > 0.38:
                cv.px(vx, vy, rc("glass", 4))
            else:
                cv.px(vx, vy, rc("teal", 3))

        for fx, fy, dist_t in spear_fissures:
            delta = (dist_t - wave_pos) % 1.0
            if delta > 0.5:
                delta = 1.0 - delta
            intensity = max(0.0, 1.0 - delta * 3.2)
            ambient = 0.35 + 0.25 * math.sin(phase + dist_t * 4.0)
            val = max(intensity, ambient)
            if val > 0.80:
                cv.px(fx, fy, rc("coolwhite", 5))
            elif val > 0.58:
                cv.px(fx, fy, rc("glass", 6))
            elif val > 0.36:
                cv.px(fx, fy, rc("glass", 4))
            else:
                cv.px(fx, fy, rc("teal", 2))

        for px0, py0, p_off, p_ramp in levitating_pebbles:
            dy = int(round(math.sin(phase + p_off) * 1.15))
            cv.px(px0, py0 + dy, rc(p_ramp, 5))
            cv.px(px0 + 1, py0 + dy, rc(p_ramp, 2))
            cv.px(px0, py0 + dy + 1, rc(p_ramp, 0))

        for mx0, my0, m_off in mana_motes:
            prog = ((f / n_frames) + m_off) % 1.0
            my = my0 - int(round(prog * 6.0))
            mx = mx0 + int(round(math.sin(prog * 2.0 * math.pi + m_off * 6.0) * 1.2))
            if prog < 0.25:
                cv.px(mx, my, rc("teal", 4))
            elif prog < 0.65:
                cv.px(mx, my, rc("glass", 6))
            elif prog < 0.88:
                cv.px(mx, my, rc("coolwhite", 4))

        if f in (2, 3):
            draw_sparkle(cv, 38, 3, 2 if f == 2 else 1, core=rc("white", 6), arm=rc("glass", 5))
        elif f in (8, 9):
            draw_sparkle(cv, 19, 38, 2 if f == 8 else 1, core=rc("white", 6), arm=rc("teal", 4))

        frames.append(cv)

    save_png_kit("bd-v5-earth-spears-crater", frames, rep_frame=2)


# ==============================================================================
# 2. bd-v5-earth-wall-shield (3x2 = 48x32px, 1 frame static)
# ==============================================================================


def _draw_jagged_shield_slab(
    cv: Canvas,
    top_pts: list[tuple[int, int]],
    lip_pts: list[tuple[int, int]],
    bot_left: tuple[int, int],
    bot_right: tuple[int, int],
    *,
    ramp: str = "stone",
    seed: int = 17,
) -> None:
    """Sculpt an angular, jagged 3/4 erupted rock slab (NOT a flat tombstone box):
    - `top_pts` -> `lip_pts` form the sunlit 3/4 slanted top bevel plane (`5-6px` deep),
    - `lip_pts` down to `(bot_left, bot_right)` form the striated vertical stone face,
    - Shaded right thickness plane + material-native dark contour (`ramp[0]`).
    """
    hi_top = 6 if ramp != "flagstone" else 5
    mid_top = 5 if ramp != "flagstone" else 4

    # 1) Vertical front & shaded right-flank polygon first
    front_poly = list(lip_pts) + [bot_right, bot_left]
    cv.poly(front_poly, rc(ramp, 3))

    # Bounds of front face for rock cleavage striations & right-side thickness shading
    xs = [p[0] for p in front_poly]
    ys = [p[1] for p in front_poly]
    xmin, xmax = max(0, min(xs)), min(cv.w - 1, max(xs))
    ymin, ymax = max(0, min(ys)), min(cv.h - 1, max(ys))

    front_mask: set[tuple[int, int]] = set()
    # Re-collect exact filled pixels inside bounding box by checking polygon scan
    tmp = Canvas(cv.w, cv.h)
    tmp.poly(front_poly, rc(ramp, 3))
    for y in range(ymin, ymax + 1):
        for x in range(xmin, xmax + 1):
            if tmp.get(x, y)[3] != 0:
                front_mask.add((x, y))

    for x, y in front_mask:
        edge = any((x + dx, y + dy) not in front_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if edge:
            cv.px(x, y, rc(ramp, 0))
            continue
        # Distance from right edge on this scanline -> shaded right thickness cheek
        dist_r = 0
        while (x + dist_r + 1, y) in front_mask and dist_r < 4:
            dist_r += 1
        hv = hash2d(x, y, seed)
        vt = (y - ymin) / max(1.0, float(ymax - ymin))
        if dist_r <= 1:
            cv.px(x, y, rc(ramp, 1 + (1 if (dist_r == 1 and vt < 0.5) else 0)))
        else:
            # Diagonal tectonic uplift strata & stepped stone shelves
            strata = ((x * 2 - y + seed) % 6 == 0)
            shelf = ((y - ymin) in (4, 9, 13)) and ((x + seed) % 4 != 0)
            idx = 4 if (x < (xmin + xmax) // 2 and vt < 0.55) else 3
            if vt > 0.78:
                idx = 2
            if shelf:
                idx += 1
            elif strata:
                idx -= 1
            cv.px(x, y, rc(ramp, max(1, min(hi_top, idx))))

    # 2) Bright 3/4 Top Thickness Plane (`top_pts` + reversed `lip_pts`)
    top_poly = list(top_pts) + list(reversed(lip_pts))
    tmp_top = Canvas(cv.w, cv.h)
    tmp_top.poly(top_poly, rc(ramp, mid_top))
    top_mask: set[tuple[int, int]] = set()
    for y in range(max(0, min(p[1] for p in top_poly)), min(cv.h - 1, max(p[1] for p in top_poly)) + 1):
        for x in range(max(0, min(p[0] for p in top_poly)), min(cv.w - 1, max(p[0] for p in top_poly)) + 1):
            if tmp_top.get(x, y)[3] != 0:
                top_mask.add((x, y))

    for x, y in top_mask:
        # Back/side outer contour vs front lip bevel
        up_out = (x, y - 1) not in top_mask
        left_out = (x - 1, y) not in top_mask
        right_out = (x + 1, y) not in top_mask
        down_out = (x, y + 1) not in top_mask
        hv = hash2d(x, y, seed + 19)
        if up_out or right_out:
            cv.px(x, y, rc(ramp, 0 if right_out else 1))
        elif left_out:
            cv.px(x, y, rc(ramp, 1))
        elif down_out:
            # Crisp sunlit front bevel ridge!
            cv.px(x, y, rc(ramp, hi_top))
        else:
            cv.px(x, y, rc(ramp, mid_top + (1 if (hv % 3 != 0) else 0)))


def build_earth_wall_shield() -> None:
    """Earth-Magic Raised Rock Bulwark (48x32px, 1f): 5 overlapping angled & jagged 3/4
    stone slabs erupted from churned soil & turf, bearing diagonal blast scorch scars
    & embedded broken enemy arrows.
    """
    cv = Canvas(48, 32)

    # 1. Grounded contact shadow along curved bulwark footprint
    draw_ground_shadow(cv, 24.0, 27.0, 22.0, 4.2, outer=rc("pavement", 1), inner=rc("ink", 0))

    # 2. Five Overlapping Jagged Slanted Stone Slabs (back-to-front painter's order, angled outward!)
    # Slab 1 (Far-Left Wing — olive-grey flagstone leaning out-left)
    _draw_jagged_shield_slab(
        cv,
        top_pts=[(2, 9), (7, 6), (13, 8)],
        lip_pts=[(3, 13), (8, 11), (13, 12)],
        bot_left=(4, 26),
        bot_right=(14, 26),
        ramp="flagstone",
        seed=11,
    )

    # Slab 5 (Far-Right Wing — flagstone/slate leaning out-right)
    _draw_jagged_shield_slab(
        cv,
        top_pts=[(35, 8), (41, 6), (46, 10)],
        lip_pts=[(35, 12), (40, 11), (45, 14)],
        bot_left=(34, 26),
        bot_right=(44, 26),
        ramp="flagstone",
        seed=55,
    )

    # Slab 2 (Mid-Left Tall Granite Fang Slab)
    _draw_jagged_shield_slab(
        cv,
        top_pts=[(9, 6), (14, 2), (21, 4)],
        lip_pts=[(10, 10), (15, 7), (21, 9)],
        bot_left=(9, 27),
        bot_right=(21, 27),
        ramp="stone",
        seed=22,
    )

    # Slab 4 (Mid-Right Dark Basaltic Ibushi Slab)
    _draw_jagged_shield_slab(
        cv,
        top_pts=[(27, 4), (34, 3), (39, 7)],
        lip_pts=[(27, 9), (33, 8), (38, 11)],
        bot_left=(27, 27),
        bot_right=(38, 27),
        ramp="ibushi",
        seed=44,
    )

    # Slab 3 (Center Keystone Bulwark — massive jagged twin-ridge monolith taking enemy impact)
    _draw_jagged_shield_slab(
        cv,
        top_pts=[(17, 4), (23, 1), (27, 2), (31, 5)],
        lip_pts=[(18, 9), (23, 7), (27, 7), (30, 10)],
        bot_left=(17, 28),
        bot_right=(31, 28),
        ramp="stone",
        seed=33,
    )

    # Subtle cyan-ash witch-mana veins along the lower rock seams where earth magic raised the wall
    for mx, my, mc in (
        (17, 21, rc("teal", 3)), (18, 22, rc("glass", 5)), (18, 23, rc("teal", 3)),
        (30, 20, rc("teal", 3)), (30, 21, rc("glass", 4)), (31, 22, rc("teal", 2)),
    ):
        cv.px(mx, my, mc)

    # 3. Authentic Diagonal Blast-Scorch & Chipped Impact Spalling on Front Face (NOT a dark hole!)
    scorch_pixels = [
        # Spalled inner fracture scar on center keystone (x=21..26, y=13..19)
        (22, 15, rc("kuro", 1)), (23, 15, rc("kuro", 0)), (24, 15, rc("ibushi", 1)),
        (21, 16, rc("ibushi", 2)), (22, 16, rc("kuro", 1)), (23, 16, rc("brick", 3)),
        (24, 16, rc("kuro", 1)), (25, 16, rc("ibushi", 2)),
        (22, 17, rc("ibushi", 1)), (23, 17, rc("kuro", 1)), (24, 17, rc("ibushi", 2)),
        # Diagonal soot & blast streaks sweeping up-left and up-right across stone face
        (20, 14, rc("ibushi", 2)), (19, 13, rc("stone", 2)), (25, 14, rc("ibushi", 2)),
        (26, 13, rc("stone", 2)), (21, 18, rc("stone", 2)), (20, 19, rc("ibushi", 2)),
        (25, 18, rc("ibushi", 2)), (26, 19, rc("stone", 2)),
        # Crisp chipped light stone edge below impact pit (catches top-left light!)
        (22, 18, rc("stone", 5)), (23, 18, rc("stone", 6)), (24, 18, rc("stone", 5)),
    ]
    for sx, sy, sc in scorch_pixels:
        cv.px(sx, sy, sc)

    # 4. Three Crisp Embedded Broken Arrows / Bolts with Cast Shadows on the Stone Face!
    # Arrow A (Mid-left granite slab: iron head wedged at (12, 14), shaft angling down-right to (17, 18))
    cv.line(13, 16, 17, 19, rc("stone", 1))     # subtle cast shadow on rock face below shaft
    cv.px(12, 14, rc("steel", 0))
    cv.px(13, 14, rc("steel", 4))
    cv.line(13, 15, 16, 17, rc("cedar", 4))
    cv.px(14, 15, rc("cedar", 6))
    cv.px(17, 17, rc("white", 6))               # crisp white/crimson fletching
    cv.px(18, 17, rc("red", 4))
    cv.px(17, 18, rc("white", 5))
    cv.px(18, 18, rc("red", 3))

    # Arrow B (Mid-right basalt slab: wedged at (31, 13), shaft angling down-right to (37, 17))
    cv.line(32, 15, 36, 18, rc("ibushi", 0))    # cast shadow on basalt face
    cv.px(31, 13, rc("steel", 0))
    cv.px(32, 13, rc("steel", 5))
    cv.line(32, 14, 35, 16, rc("cedar", 5))
    cv.px(36, 16, rc("white", 6))
    cv.px(37, 16, rc("teal", 4))
    cv.px(36, 17, rc("coolwhite", 4))
    cv.px(37, 17, rc("teal", 2))

    # 5. Ruptured Foreground Soil Berm, Upturned Rock Teeth & Torn Turf Clumps (`y=23..30`)
    for x in range(2, 46):
        hv = hash2d(x, 27, 907)
        dist_mid = abs(x - 24.0) / 22.0
        berm_top = 24 + int(dist_mid * 2.0) + (hv % 2)
        berm_bot = 29 - int(dist_mid * 1.6)
        for y in range(berm_top, berm_bot + 1):
            ph = hash2d(x, y, 919)
            if y == berm_bot:
                cv.px(x, y, rc("soil", 0))
            elif y == berm_top and (x in (5, 6, 7, 14, 15, 33, 34, 40, 41)):
                cv.px(x, y, rc("moss", 3 + (ph % 2)))
                cv.px(x, y + 1, rc("moss", 1))
            else:
                lit = 1 if (y == berm_top and x < 30) else 0
                cv.px(x, y, rc("soil", 2 + lit + (ph % 2)))

    # Snapped arrow shaft & chipped granite splinters lying on front dirt
    cv.hline(20, 24, 28, rc("cedar", 4))
    cv.px(19, 28, rc("steel", 5))
    cv.px(25, 28, rc("white", 6))
    cv.px(11, 27, rc("stone", 5))
    cv.px(12, 28, rc("stone", 2))
    cv.px(29, 27, rc("stone", 4))

    save_png_kit("bd-v5-earth-wall-shield", [cv], rep_frame=0)


# ==============================================================================
# 3. bd-v5-slain-behemoth-carcass (4x3 = 64x48px, 8 frames)
# ==============================================================================


def _draw_carapace_plate(
    cv: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    *,
    tilt: float = -0.15,
    seed: int = 63,
) -> None:
    """Sculpt one curved dark blue-slate chitinous dorsal plate (`kawara[0..6]` + `kuro[0..3]`)
    with sunlit upper-left dome, striated chitin ridges, and deep overlapping seam contour.
    """
    pts: set[tuple[int, int]] = set()
    x0 = max(0, int(math.floor(cx - rx - 2)))
    x1 = min(cv.w - 1, int(math.ceil(cx + rx + 2)))
    y0 = max(0, int(math.floor(cy - ry - 2)))
    y1 = min(cv.h - 1, int(math.ceil(cy + ry + 2)))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            nx = (x - cx) / max(1.0, rx)
            ny = (y - cy) / max(1.0, ry)
            u = nx + tilt * ny
            v = ny - 0.12 * nx
            scallop = 0.06 * math.sin(ny * 7.5) if nx > 0 else 0.0
            if u * u + v * v <= 1.0 + scallop:
                pts.add((x, y))

    for x, y in pts:
        edge = any((x + dx, y + dy) not in pts for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        nx = (x - cx) / max(1.0, rx)
        ny = (y - cy) / max(1.0, ry)
        if edge:
            if ny < -0.35 and nx < 0.25:
                cv.px(x, y, rc("kawara", 1))
            else:
                cv.px(x, y, rc("kuro", 0))
            continue

        light = -(nx * 0.55 + ny * 0.82)
        hv = hash2d(x, y, seed)
        ridge = ((y - int(cy)) % 3 == 0) and abs(nx) < 0.65
        if light > 0.44:
            idx = 5 + (1 if (light > 0.65 and (hv % 3 != 0)) else 0)
            cv.px(x, y, rc("kawara", idx))
        elif light > 0.05:
            idx = 3 + (1 if not ridge else 0)
            cv.px(x, y, rc("kawara", idx))
        elif light > -0.40:
            cv.px(x, y, rc("kawara", 2 if (hv & 1) else 1))
        else:
            cv.px(x, y, rc("kuro", 1 if light > -0.72 else 0))


def build_slain_behemoth_carcass() -> None:
    """Unknown-Continent Slain Giant Magical Beast (64x48px, 8f): slumped dark-slate
    armored behemoth on churned earth, curved ivory horns & fanged jaw on left,
    clawed limbs, mercenary broadsword driven hilt-deep into shoulder, and cyan-violet
    mana vapor venting from its cracked dorsal mana-core across 8 frames.
    """
    w, h, n_frames = 64, 48, 8
    base = Canvas(w, h)

    # 1. Battlefield Churned Earth Mound, Furrows & Dark Ichor Stains (x=3..61, y=28..46)
    draw_ground_shadow(base, 33.0, 38.0, 28.0, 8.2, outer=rc("pavement", 1), inner=rc("ink", 0))
    for y in range(29, 46):
        for x in range(4, 61):
            nx = (x - 32.5) / 27.5
            ny = (y - 38.0) / 7.8
            d2 = nx * nx + ny * ny
            hv = hash2d(x, y, 701)
            jag = 0.10 * math.sin(x * 0.55 + y * 0.3)
            if d2 > 0.96 + jag:
                continue
            if d2 > 0.80 + jag:
                if (hv % 4 == 0) and y < 39:
                    base.px(x, y, rc("moss", 1 + (hv % 3)))
                else:
                    base.px(x, y, rc("soil", 0 if y >= 39 else 1))
            else:
                base.px(x, y, rc("soil", 2 + (hv % 3) if y < 41 else 1 + (hv & 1)))

    # Dark monster ichor / blood pool beneath shoulder wound & jaw (x=11..30, y=38..43)
    for y in range(38, 44):
        for x in range(11, 30):
            d = ((x - 20.0) / 8.5) ** 2 + ((y - 40.5) / 2.4) ** 2
            if d <= 0.55:
                base.px(x, y, rc("maple", 0))
            elif d <= 1.0:
                base.px(x, y, rc("maple", 1) if (x + y) % 2 == 0 else rc("aka", 1))

    # 2. Rear/Far Ivory Horn behind the skull (sweeping up-left from temple (17, 21) -> (6, 13))
    _draw_curved_ivory_horn(
        base, (17.0, 21.0), (11.0, 12.5), (6.0, 14.0), 2.5, 0.7, shade_bias=-1, seed=611
    )

    # 3. Curled Spiked Armored Tail & Hindquarters on Right (x=45..61, y=22..41)
    tail_pts = [(50, 27, 4.2), (55, 29, 3.6), (58, 33, 3.0), (57, 37, 2.5), (53, 39, 2.0), (49, 40, 1.4)]
    for idx, (tx, ty, tr) in enumerate(tail_pts):
        _draw_carapace_plate(base, tx, ty, tr * 1.15, tr * 0.95, tilt=0.2, seed=710 + idx)
    base.line(59, 32, 61, 30, rc("cream", 4))
    base.px(61, 30, rc("cream", 6))
    base.line(58, 36, 61, 36, rc("cream", 4))
    base.px(61, 36, rc("cream", 5))

    # 4. Leathery Underbelly & Slumped Ribcage Flank (`cha[1..3]`) under carapace
    for y in range(28, 40):
        for x in range(19, 51):
            d = ((x - 35.0) / 16.5) ** 2 + ((y - 33.5) / 6.2) ** 2
            if d <= 1.0:
                hv = hash2d(x, y, 733)
                fold = ((x + y // 2) % 4 == 0)
                if y >= 38:
                    base.px(x, y, rc("cha", 0))
                elif fold:
                    base.px(x, y, rc("cha", 1))
                else:
                    base.px(x, y, rc("cha", 2 + (1 if (y < 34 and (hv & 1)) else 0)))

    # 5. Overlapping Segmented Blue-Slate Dorsal Carapace Plates (back-to-front: rump -> massive shoulder)
    _draw_carapace_plate(base, 47.0, 26.5, 6.8, 6.8, tilt=-0.18, seed=741)
    _draw_carapace_plate(base, 40.5, 24.5, 7.6, 7.8, tilt=-0.15, seed=742)
    _draw_carapace_plate(base, 33.5, 23.5, 8.2, 8.5, tilt=-0.12, seed=743)
    _draw_carapace_plate(base, 25.5, 23.0, 8.8, 9.0, tilt=-0.08, seed=744)

    # Jagged dorsal spine osteoderms along top ridge
    for sx, sy in ((48, 19), (42, 16), (35, 15), (29, 14), (23, 14)):
        base.poly([(sx - 2, sy + 2), (sx, sy - 2), (sx + 2, sy + 2)], rc("kawara", 4))
        base.px(sx, sy - 2, rc("cream", 5))
        base.px(sx - 1, sy - 1, rc("kawara", 6))
        base.px(sx + 1, sy, rc("kuro", 1))

    # 6. Cracked Dorsal Mana-Core Breach (`x=34..42, y=19..26`)
    for y in range(19, 27):
        for x in range(34, 43):
            d = ((x - 38.0) / 4.2) ** 2 + ((y - 22.5) / 3.2) ** 2
            if d <= 0.35:
                base.px(x, y, rc("glass", 6))
            elif d <= 0.68:
                base.px(x, y, rc("teal", 4) if (x + y) % 2 == 0 else rc("glass", 4))
            elif d <= 1.0:
                base.px(x, y, rc("navy", 1) if y < 23 else rc("kuro", 0))
    mana_cracks = [
        (32, 22), (33, 22), (33, 21),
        (42, 23), (43, 24), (44, 24),
        (37, 26), (37, 27), (36, 28),
        (39, 19), (40, 18),
    ]
    for mcx, mcy in mana_cracks:
        base.px(mcx, mcy, rc("teal", 3))

    # 7. Sprawled Hind Leg (`x=41..50, y=34..43`) & Massive Clawed Forelimb (`x=16..31, y=33..44`)
    _draw_carapace_plate(base, 45.0, 36.5, 4.5, 3.5, tilt=0.2, seed=761)
    for cx0, cy0 in ((41, 39), (44, 41)):
        base.line(cx0 + 2, cy0 - 1, cx0, cy0 + 1, rc("cream", 5))
        base.px(cx0 - 1, cy0 + 1, rc("cream", 2))
    _draw_carapace_plate(base, 25.0, 35.0, 5.5, 4.0, tilt=0.25, seed=765)
    _draw_carapace_plate(base, 21.5, 38.5, 4.2, 3.0, tilt=0.30, seed=766)
    for tx0, ty0 in ((16, 40), (18, 42), (22, 43)):
        base.px(tx0 + 2, ty0 - 1, rc("cream", 3))
        base.px(tx0 + 1, ty0, rc("cream", 6))
        base.px(tx0, ty0, rc("cream", 5))
        base.px(tx0 - 1, ty0 + 1, rc("cream", 1))

    # 8. Organic Curved Behemoth Skull, Nasal Hornlet, Fanged Jaw & Sweeping Horn (`x=4..25, y=14..39`)
    # Lower jaw bone resting heavy on earth (`x=6..18, y=33..38`)
    base.poly([(6, 35), (17, 32), (18, 36), (8, 38)], rc("kawara", 2))
    base.hline(7, 16, 38, rc("kuro", 0))
    base.hline(8, 15, 36, rc("kawara", 3))
    # Dark open maw cavity (`x=6..15, y=30..35`)
    base.poly([(6, 31), (15, 29), (15, 34), (7, 35)], rc("ink", 0))
    base.hline(8, 13, 33, rc("maple", 1))

    # Sculpted curved draconic upper cranium & cheekbone (`x=4..21, y=21..32`)
    skull_poly = [(4, 29), (6, 26), (11, 22), (17, 21), (21, 24), (20, 30), (15, 31), (10, 30), (5, 31)]
    tmp_sk = Canvas(w, h)
    tmp_sk.poly(skull_poly, rc("kawara", 3))
    sk_pts = {(x, y) for y in range(20, 34) for x in range(3, 23) if tmp_sk.get(x, y)[3] != 0}
    for x, y in sk_pts:
        edge = any((x + dx, y + dy) not in sk_pts for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if edge:
            base.px(x, y, rc("kuro", 0) if y >= 29 else rc("kawara", 1))
            continue
        hv = hash2d(x, y, 777)
        if y <= 24 + max(0, (13 - x) // 2):
            base.px(x, y, rc("kawara", 5 if (hv % 3 != 0) else 4))
        elif y <= 28:
            base.px(x, y, rc("kawara", 3 + (hv & 1)))
        else:
            base.px(x, y, rc("kawara", 2))

    # Short ivory nasal hornlet on snout bridge (`x=5..6, y=25..27`)
    base.px(5, 25, rc("cream", 6))
    base.px(5, 26, rc("cream", 4))
    base.px(6, 26, rc("cream", 2))

    # Nostril & dimmed lifeless crimson slit eye under heavy armored brow ridge
    base.px(6, 29, rc("kuro", 0))
    base.hline(11, 14, 26, rc("kuro", 0))
    base.hline(11, 14, 25, rc("kawara", 5))
    base.px(12, 27, rc("maple", 3))
    base.px(13, 27, rc("pink", 2))

    # Crisp Interlocking Ivory Fangs along curved upper & lower jaw (`cream[3..6]`)
    for fx, fy_top, flen in ((6, 31, 3), (9, 30, 3), (12, 30, 3), (14, 30, 2)):
        for dy in range(flen):
            base.px(fx, fy_top + dy, rc("cream", 6 if dy == 0 else 4))
    base.px(8, 35, rc("cream", 5))
    base.px(8, 34, rc("cream", 6))
    base.px(11, 35, rc("cream", 5))

    # Forefront Sweeping Ribbed Ivory Horn: temple (16.5, 24.5) -> sweeps down-right -> curls boldly up!
    _draw_curved_ivory_horn(
        base, (16.5, 24.5), (24.5, 27.5), (20.0, 14.0), 3.1, 0.75, shade_bias=0, seed=799
    )

    # 9. Heavy Mercenary Broadsword (Zig-style) Driven Hilt-Deep into Shoulder Joint (`x=25..33, y=3..22`)
    base.hline(26, 30, 21, rc("kuro", 0))
    base.hline(27, 29, 22, rc("maple", 2))
    for by in range(11, 21):
        shift = 0 if by < 16 else -1
        bx = 28 + shift
        base.px(bx - 1, by, rc("steel", 1))
        base.px(bx, by, rc("coolwhite", 5) if by < 17 else rc("steel", 6))
        base.px(bx + 1, by, rc("steel", 3))
        base.px(bx + 2, by, rc("steel", 0))

    # Iron & Brass Crossguard at y=9..10 (x=25..33)
    base.hline(25, 33, 10, rc("steel", 1))
    base.hline(25, 33, 9, rc("steel", 5))
    base.px(25, 9, rc("yellow", 4))
    base.px(25, 10, rc("yellow", 2))
    base.px(33, 9, rc("yellow", 4))
    base.px(33, 10, rc("yellow", 2))
    base.px(29, 10, rc("yellow", 3))

    # Two-handed Leather-Wrapped Grip + Wheel Pommel + Crimson Mercenary Tassel
    for gy in range(5, 9):
        base.px(28, gy, rc("wood", 1))
        base.px(29, gy, rc("cha", 4 if gy % 2 == 1 else 2))
        base.px(30, gy, rc("wood", 0))
    base.rect(28, 3, 30, 4, rc("steel", 5))
    base.px(29, 3, rc("coolwhite", 5))
    base.px(30, 4, rc("steel", 1))
    base.px(29, 4, rc("yellow", 4))
    base.px(31, 4, rc("red", 3))
    base.px(32, 5, rc("red", 4))
    base.px(32, 6, rc("red", 2))
    base.px(33, 7, rc("maple", 2))

    # 10. Generate 8 seamless animation frames: cyan-violet mana-core pulse & rising vapor curls
    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / n_frames)
        pulse = 0.5 + 0.5 * math.sin(phase)

        # Mana-core heartbeat inside dorsal breach
        core_c = rc("white", 6) if pulse > 0.72 else (rc("glass", 6) if pulse > 0.35 else rc("glass", 5))
        rim_c = rc("glass", 5) if pulse > 0.55 else rc("teal", 4)
        violet_c = rc("pink", 3) if pulse > 0.5 else rc("navy", 3)
        cv.px(38, 22, core_c)
        cv.px(37, 22, core_c if pulse > 0.5 else rim_c)
        cv.px(38, 23, rim_c)
        cv.px(39, 22, rim_c)
        cv.px(36, 23, violet_c)
        cv.px(40, 22, violet_c)

        for idx, (mcx, mcy) in enumerate(mana_cracks):
            w_val = 0.5 + 0.5 * math.sin(phase - idx * 0.45)
            cv.px(mcx, mcy, rc("glass", 5) if w_val > 0.68 else rc("teal", 3 if w_val > 0.3 else 2))

        # Cohesive S-curve cyan-violet mana vapor wisps venting from dorsal mana-core
        for plume_i, (base_vx, seed_off) in enumerate(((37.5, 0.0), (39.5, 0.5))):
            for step in range(14):
                t = step / 13.0
                prog = (t + (f / n_frames) + seed_off) % 1.0
                vy = 20 - int(round(prog * 15.0))
                sway = math.sin(prog * 2.0 * math.pi * 1.15 + plume_i * 2.3) * (1.0 + 1.5 * prog)
                vx = int(round(base_vx + sway))
                if vy < 3 or vy > 20:
                    continue
                if prog < 0.28:
                    cv.px(vx, vy, rc("glass", 6))
                    cv.px(vx + 1, vy, rc("teal", 4))
                elif prog < 0.58:
                    cv.px(vx, vy, rc("glass", 5) if plume_i == 0 else rc("teal", 4))
                    cv.px(vx - 1, vy, rc("teal", 3) if step % 2 == 0 else rc("navy", 4))
                elif prog < 0.82:
                    cv.px(vx, vy, rc("pink", 3) if (step + f) % 2 == 0 else rc("glass", 4))
                elif step % 2 == 0:
                    cv.px(vx, vy, rc("navy", 4))

        if f in (2, 3):
            draw_sparkle(cv, 28, 12, 1, core=rc("white", 6), arm=rc("coolwhite", 4))

        frames.append(cv)

    save_png_kit("bd-v5-slain-behemoth-carcass", frames, rep_frame=2)


# ==============================================================================
# 4. bd-v5-monster-butcher-table (3x2 = 48x32px, 1 frame static)
# ==============================================================================


def build_monster_butcher_table() -> None:
    """Guild Monster-Part Dismantling Workbench (48x32px, 1f):
    - Heavy blood-stained oak slab workbench (`x=2..30, y=9..28`) with curved monster horn,
      iridescent azure scales, angled heavy cleaver, skinning knife & specimen crate.
    - Side 3/4 timber hide-stretching A-frame (`x=32..46, y=3..29`) with 4-corner laced spotted pelt.
    """
    cv = Canvas(48, 32)

    # 1. Grounded contact shadows under workbench, specimen crate, and hide rack
    draw_ground_shadow(cv, 16.5, 27.5, 15.0, 3.2, outer=rc("pavement", 1), inner=rc("ink", 0))
    draw_ground_shadow(cv, 39.5, 27.0, 7.2, 3.0, outer=rc("pavement", 1), inner=rc("ink", 0))

    # 2. Workbench Undercarriage, Sturdy Oak Legs & Cross-Stretcher (`x=3..29, y=20..28`)
    cv.rect(6, 21, 26, 24, rc("darkwood", 1))
    cv.hline(6, 26, 25, rc("darkwood", 2))
    cv.hline(6, 26, 26, rc("darkwood", 0))
    for lx in (3, 26):
        cv.rect(lx, 20, lx + 3, 28, rc("darkwood", 3))
        cv.vline(lx, 20, 28, rc("darkwood", 0))
        cv.vline(lx + 1, 21, 27, rc("wood", 4))
        cv.vline(lx + 3, 20, 28, rc("darkwood", 0))
        cv.hline(lx, lx + 3, 28, rc("darkwood", 0))
    # Hanging forged iron meat hook under right apron
    cv.px(23, 22, rc("steel", 2))
    cv.px(23, 23, rc("steel", 4))
    cv.px(24, 24, rc("steel", 5))
    cv.px(25, 23, rc("steel", 3))

    # 3. Thick 3/4 Butcher-Block Oak Slab Table Top (`x=2..30, y=9..21`)
    fill_wood_planks(cv, 2, 9, 30, 19, ramp="wood", base=5, plank_size=3, vertical=False, seed=409, contour=True)
    cv.hline(3, 29, 10, rc("cedar", 5))
    cv.rect(2, 19, 30, 21, rc("darkwood", 3))
    cv.hline(3, 29, 19, rc("wood", 5))
    cv.hline(2, 30, 21, rc("darkwood", 0))
    cv.vline(2, 9, 21, rc("wood", 0))
    cv.vline(30, 9, 21, rc("darkwood", 0))
    for bx in (2, 28):
        cv.rect(bx, 19, bx + 2, 21, rc("steel", 2))
        cv.px(bx + 1, 20, rc("steel", 5))

    # Chopping score marks & dried crimson blood/ichor stain (`x=13..21, y=12..17`)
    for y in range(12, 18):
        for x in range(13, 22):
            d = ((x - 17.0) / 4.3) ** 2 + ((y - 14.6) / 2.5) ** 2
            if d <= 0.46:
                cv.px(x, y, rc("maple", 1))
            elif d <= 0.94 and (x + y) % 2 == 0:
                cv.px(x, y, rc("maple", 2) if y < 16 else rc("aka", 2))
    cv.px(12, 14, rc("cedar", 5))
    cv.px(13, 15, rc("cedar", 4))

    # 4. Props on Table Top:
    # (a) Curved Severed Monster Horn on left (`x=4..12, y=6..14`)
    _draw_curved_ivory_horn(cv, (11.5, 13.5), (6.5, 13.5), (5.0, 6.5), 2.3, 0.65, shade_bias=0, seed=421)
    cv.px(12, 13, rc("maple", 2))
    cv.px(12, 14, rc("maple", 1))

    # (b) Angled Heavy Butcher's Cleaver chopped into the oak block (`x=14..21, y=6..14`)
    blade_poly = [(14, 9), (18, 7), (19, 12), (15, 13)]
    cv.poly(blade_poly, rc("steel", 4))
    cv.line(14, 9, 18, 7, rc("coolwhite", 5))   # sunlit top spine of cleaver
    cv.line(14, 9, 15, 13, rc("steel", 6))      # front bevel
    cv.line(18, 8, 19, 12, rc("steel", 1))      # rear blade contour
    cv.line(15, 13, 19, 12, rc("maple", 2))     # buried bloodied edge
    cv.px(15, 9, rc("darkwood", 1))             # classic cleaver hanging hole
    # Riveted hardwood handle projecting up-right (`x=19..22, y=6..7`)
    cv.line(19, 8, 22, 6, rc("cedar", 4))
    cv.line(19, 9, 22, 7, rc("wood", 1))
    cv.px(20, 7, rc("white", 5))                # brass/steel handle rivet

    # (c) Curved Skinning Knife lying flat near front-left (`x=8..14, y=16..17`)
    cv.hline(8, 11, 17, rc("steel", 5))
    cv.px(8, 16, rc("coolwhite", 5))
    cv.hline(9, 11, 16, rc("steel", 2))
    cv.hline(12, 14, 17, rc("cedar", 4))
    cv.px(14, 17, rc("wood", 1))

    # (d) Iridescent Azure Monster Scales stacked on right side of table (`x=21..28, y=10..16`)
    for scx, scy in ((23, 11), (26, 12), (22, 14), (25, 15)):
        cv.poly([(scx, scy - 2), (scx + 2, scy), (scx, scy + 2), (scx - 2, scy)], rc("blue", 3))
        cv.px(scx - 1, scy - 1, rc("glass", 5))
        cv.px(scx, scy - 1, rc("teal", 4))
        cv.px(scx, scy, rc("blue", 4))
        cv.px(scx + 1, scy + 1, rc("blue", 1))
        cv.px(scx, scy + 2, rc("navy", 0))

    # 5. Foreground Open Wooden Specimen Crate (`x=8..19, y=22..30`)
    cv.rect(8, 23, 19, 30, rc("cedar", 3))
    cv.frame(8, 23, 19, 30, rc("wood", 0))
    cv.rect(9, 23, 18, 25, rc("straw", 4))
    cv.px(10, 24, rc("straw", 5))
    cv.px(14, 24, rc("straw", 2))
    cv.line(10, 24, 11, 22, rc("cream", 6))
    cv.line(13, 24, 14, 22, rc("cream", 5))
    cv.rect(16, 22, 17, 24, rc("glass", 5))
    cv.px(16, 21, rc("cedar", 4))
    cv.hline(9, 18, 27, rc("wood", 1))
    cv.hline(9, 18, 26, rc("cedar", 4))
    cv.hline(9, 18, 28, rc("cedar", 2))

    # 6. Side 3/4 Timber Hide-Stretching A-Frame (`x=32..46, y=3..29`) with Splayed Spotted Pelt!
    # Rear diagonal A-frame prop leg first (`x=43..46, y=7..26`)
    cv.line(43, 7, 46, 26, rc("darkwood", 2))
    cv.line(44, 7, 46, 25, rc("darkwood", 0))
    cv.hline(42, 45, 20, rc("darkwood", 1))

    # Sturdy Cedar/Oak Outer Frame (`x=32..44, y=3..29`)
    for py in range(4, 30):
        cv.px(32, py, rc("wood", 0))
        cv.px(33, py, rc("cedar", 4 if py < 20 else 3))
    for py in range(3, 29):
        cv.px(43, py, rc("cedar", 3))
        cv.px(44, py, rc("wood", 0))
    cv.hline(32, 44, 4, rc("cedar", 5))
    cv.hline(32, 44, 3, rc("wood", 0))
    cv.hline(32, 44, 24, rc("cedar", 3))
    cv.hline(32, 44, 25, rc("wood", 0))

    # Taut diagonal lacing cords connecting frame corners & sides to pelt limbs
    for lx0, ly0, lx1, ly1 in (
        (34, 5, 35, 7), (42, 5, 41, 7),
        (34, 23, 35, 21), (42, 23, 41, 21),
        (34, 14, 36, 14), (42, 14, 40, 14),
    ):
        cv.line(lx0, ly0, lx1, ly1, rc("straw", 4))

    # Iconic Splayed 4-Limb Spotted Beast Pelt (`x=35..41, y=7..21`)
    pelt_rows: dict[int, tuple[int, int]] = {
        7: (35, 41),   # splayed upper forelegs!
        8: (35, 41),
        9: (36, 40),
        10: (36, 40),
        11: (36, 40),
        12: (37, 39),  # narrow waist
        13: (36, 40),
        14: (36, 40),
        15: (36, 40),
        16: (37, 39),  # lower waist
        17: (36, 40),
        18: (36, 40),
        19: (35, 41),
        20: (35, 41),  # splayed hindlegs!
        21: (35, 41),
    }
    for y, (xa, xb) in pelt_rows.items():
        for x in range(xa, xb + 1):
            # Concave neck & tail notches at top/bottom center
            if y in (7, 21) and x in (37, 38, 39):
                continue
            if y in (8, 20) and x == 38:
                cv.px(x, y, rc("cream", 4))
                continue
            if x in (xa, xb):
                cv.px(x, y, rc("cream", 5) if x == xa else rc("cha", 2))
                continue
            spot = (x, y) in ((37, 10), (38, 10), (39, 13), (37, 15), (38, 18), (39, 18))
            if spot:
                cv.px(x, y, rc("cha", 1 if (x + y) % 2 == 0 else 2))
            else:
                cv.px(x, y, rc("cha", 6 if (x <= 38 and y <= 14) else 5))

    save_png_kit("bd-v5-monster-butcher-table", [cv], rep_frame=0)


# ==============================================================================
# 5. bd-v5-magic-stone-scales (2x2 = 32x32px, 12 frames)
# ==============================================================================


def build_magic_stone_scales() -> None:
    """Guild Magic-Crystal (`魔石`) Appraisal & Exchange Counter (32x32px, 12f):
    - Polished walnut table draped in royal-navy velvet cloth (`navy[1..4]` + gold trim & crest),
    - Ornate two-pan swan-neck brass balance scale centered on top,
    - Left pan piled with glowing azure/crimson/teal raw magic stones, right pan w/ brass weights,
    - Leather gold-coin pouch, spilled coins, open guild ledger & jeweler's loupe,
    - 12-frame crystal luminescence & subtle scale/crystal glint.
    """
    w, h, n_frames = 32, 32, 12
    base = Canvas(w, h)

    # 1. Grounded Contact Shadow (`x=2..29, y=26..30`)
    draw_ground_shadow(base, 15.5, 28.0, 13.5, 2.8, outer=rc("pavement", 1), inner=rc("ink", 0))

    # 2. Polished Walnut Appraisal Table (`x=2..29, y=11..29`)
    base.rect(5, 22, 26, 26, rc("darkwood", 1))
    base.hline(5, 26, 26, rc("darkwood", 2))
    base.hline(5, 26, 27, rc("darkwood", 0))
    for lx in (3, 26):
        base.rect(lx, 21, lx + 2, 29, rc("darkwood", 3))
        base.vline(lx, 21, 29, rc("darkwood", 0))
        base.vline(lx + 1, 22, 28, rc("wood", 4))
        base.vline(lx + 2, 21, 29, rc("darkwood", 0))
        base.hline(lx, lx + 2, 29, rc("darkwood", 0))

    fill_wood_planks(base, 2, 11, 29, 20, ramp="wood", base=4, plank_size=3, vertical=False, seed=515, contour=True)
    base.hline(3, 28, 12, rc("wood", 5))
    base.rect(2, 20, 29, 22, rc("darkwood", 3))
    base.hline(3, 28, 20, rc("wood", 5))
    base.hline(2, 29, 22, rc("darkwood", 0))
    base.vline(2, 11, 22, rc("darkwood", 0))
    base.vline(29, 11, 22, rc("darkwood", 0))

    # 3. Royal-Navy Velvet Runner Cloth (`x=8..23, y=11..25`) with Gold Bullion Trim & Guild Emblem
    for y in range(11, 21):
        for x in range(8, 24):
            if y == 11:
                base.px(x, y, rc("navy", 0))
            elif x in (8, 23):
                base.px(x, y, rc("yellow", 3 if y < 18 else 2))
            else:
                sheen = 4 if (x <= 14 and y <= 15) else (3 if y <= 18 else 2)
                base.px(x, y, rc("navy", sheen))
    # Hanging front velvet banner flap (`x=9..22, y=21..25`) with vertical fold shading & gold emblem
    for y in range(21, 26):
        indent = 1 if y == 25 else 0
        for x in range(9 + indent, 23 - indent):
            if y == 25 or x in (9 + indent, 22 - indent):
                base.px(x, y, rc("yellow", 3 if x < 16 else 2))
            else:
                fold_tone = 3 if x in (11, 12, 18) and y < 24 else (2 if y < 24 else 1)
                base.px(x, y, rc("navy", fold_tone))
    # Embroidered gold guild star/diamond crest on front banner (`x=15..16, y=22..23`)
    base.px(15, 22, rc("yellow", 5))
    base.px(16, 22, rc("yellow", 4))
    base.px(15, 23, rc("yellow", 3))
    base.px(16, 23, rc("orange", 3))
    base.px(9, 25, rc("orange", 4))
    base.px(22, 25, rc("orange", 3))

    # 4. Exchange Props on Table Surface:
    # (a) Tied Leather Gold-Coin Pouch (`x=3..7, y=15..19`) + Spilled Gold Coins
    base.poly([(4, 16), (6, 16), (7, 18), (6, 19), (3, 19), (3, 17)], rc("cha", 4))
    base.px(4, 17, rc("cha", 6))
    base.px(6, 18, rc("cha", 2))
    base.hline(3, 6, 19, rc("cha", 1))
    base.hline(4, 6, 15, rc("cha", 5))
    base.hline(4, 5, 16, rc("red", 3))
    base.px(7, 19, rc("yellow", 5))
    base.px(8, 19, rc("yellow", 4))
    base.px(7, 18, rc("orange", 3))

    # (b) Open Guild Appraisal Ledger (`x=22..28, y=16..19`) & Brass Jeweler's Loupe
    base.rect(22, 16, 28, 19, rc("maple", 2))
    base.rect(23, 16, 27, 18, rc("cream", 5))
    base.vline(25, 16, 18, rc("cream", 2))
    base.px(24, 17, rc("stone", 2))
    base.px(26, 17, rc("stone", 2))
    base.px(19, 18, rc("glass", 5))
    base.px(18, 18, rc("yellow", 4))
    base.px(20, 19, rc("wood", 2))

    # 5. Ornate Two-Pan Swan-Neck Brass Balance Scale (`x=6..25, y=2..17`)
    base.hline(12, 19, 17, rc("yellow", 1))
    base.hline(13, 18, 16, rc("yellow", 4))
    base.px(14, 16, rc("yellow", 5))
    base.hline(14, 17, 15, rc("orange", 3))
    for py in range(4, 15):
        base.px(15, py, rc("yellow", 4 if py % 3 != 0 else 5))
        base.px(16, py, rc("orange", 2 if py > 7 else 3))
    base.px(15, 2, rc("yellow", 5))
    base.px(16, 2, rc("yellow", 3))
    base.px(15, 3, rc("orange", 4))
    base.px(14, 6, rc("yellow", 3))
    base.px(17, 6, rc("yellow", 2))

    # Swan-neck curved brass balance beam (`x=8..23, y=4..6`)
    for bx in range(8, 24):
        by = 5 if 11 <= bx <= 20 else (4 if bx in (9, 22) else 6)
        base.px(bx, by, rc("yellow", 5 if bx < 16 else 4))
        base.px(bx, by + 1, rc("orange", 2))

    # Left & Right fine suspension chains (`y=7..12`)
    for cy in range(7, 13):
        spread = (cy - 6) // 2
        base.px(9 - spread, cy, rc("straw", 3) if cy % 2 == 0 else rc("yellow", 2))
        base.px(9 + spread, cy, rc("straw", 2) if cy % 2 == 0 else rc("yellow", 1))
        base.px(22 - spread, cy, rc("straw", 3) if cy % 2 == 0 else rc("yellow", 2))
        base.px(22 + spread, cy, rc("straw", 2) if cy % 2 == 0 else rc("yellow", 1))

    # Left Brass Pan (`x=6..12, y=13..14`) + Raw Monster Magic Stones (`魔石`, `y=9..13`)
    base.hline(6, 12, 13, rc("yellow", 4))
    base.hline(7, 11, 14, rc("orange", 2))
    base.px(6, 14, rc("yellow", 1))
    base.px(12, 14, rc("yellow", 1))
    # Tall Azure Monster Crystal + Crimson Magic Crystal + Teal Shard
    base.poly([(8, 9), (9, 10), (9, 12), (7, 12), (7, 10)], rc("blue", 3))
    base.px(8, 9, rc("glass", 6))
    base.px(7, 10, rc("glass", 5))
    base.px(8, 10, rc("glass", 4))
    base.px(9, 12, rc("blue", 1))
    base.rect(10, 10, 11, 12, rc("red", 3))
    base.px(10, 10, rc("red", 5))
    base.px(11, 11, rc("red", 4))
    base.px(12, 12, rc("maple", 1))
    base.px(9, 12, rc("teal", 4))
    base.px(8, 12, rc("teal", 5))

    # Right Brass Pan (`x=19..25, y=13..14`) + Calibrated Brass Weights (`y=10..12`)
    base.hline(19, 25, 13, rc("yellow", 4))
    base.hline(20, 24, 14, rc("orange", 2))
    base.px(19, 14, rc("yellow", 1))
    base.px(25, 14, rc("yellow", 1))
    base.rect(20, 11, 21, 12, rc("yellow", 4))
    base.px(20, 11, rc("yellow", 5))
    base.px(21, 12, rc("orange", 3))
    base.px(20, 10, rc("yellow", 3))
    base.px(23, 11, rc("yellow", 5))
    base.px(23, 12, rc("orange", 3))

    # 6. Generate 12 seamless frames: internal magic-crystal shimmer + subtle brass/gem star glints
    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / n_frames)
        az_pulse = 0.5 + 0.5 * math.sin(phase)
        cr_pulse = 0.5 + 0.5 * math.sin(phase - 2.1)
        tl_pulse = 0.5 + 0.5 * math.sin(phase - 4.2)

        cv.px(8, 9, rc("white", 6) if az_pulse > 0.72 else rc("glass", 6))
        cv.px(7, 10, rc("glass", 6) if az_pulse > 0.50 else rc("glass", 5))
        cv.px(8, 11, rc("glass", 5) if az_pulse > 0.60 else rc("blue", 4))

        cv.px(10, 10, rc("yellow", 5) if cr_pulse > 0.75 else rc("red", 5))
        cv.px(10, 11, rc("orange", 4) if cr_pulse > 0.55 else rc("red", 4))
        cv.px(11, 11, rc("red", 4) if cr_pulse > 0.45 else rc("red", 3))

        cv.px(8, 12, rc("glass", 6) if tl_pulse > 0.70 else rc("teal", 5))
        cv.px(9, 12, rc("teal", 5) if tl_pulse > 0.50 else rc("teal", 3))

        beam_x = 10 + int(round(((f % 6) / 5.0) * 11.0))
        beam_y = 5 if 11 <= beam_x <= 20 else 6
        if f < 6:
            cv.px(beam_x, beam_y, rc("white", 6))

        if f in (1, 2):
            draw_sparkle(cv, 8, 8, 2 if f == 2 else 1, core=rc("white", 6), arm=rc("glass", 5))
        elif f in (5, 6):
            draw_sparkle(cv, 11, 9, 2 if f == 5 else 1, core=rc("yellow", 5), arm=rc("red", 4))
        elif f in (9, 10):
            draw_sparkle(cv, 15, 2, 1, core=rc("white", 6), arm=rc("yellow", 4))
            if f == 9:
                cv.px(7, 19, rc("white", 6))

        frames.append(cv)

    save_png_kit("bd-v5-magic-stone-scales", frames, rep_frame=2)


def build_all() -> None:
    build_earth_spears_crater()
    build_earth_wall_shield()
    build_slain_behemoth_carcass()
    build_monster_butcher_table()
    build_magic_stone_scales()


if __name__ == "__main__":
    build_all()
