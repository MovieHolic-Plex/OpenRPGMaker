#!/usr/bin/env python3
"""Worker W03 — Pack J-A: 5 Signature Biome Trees (`beodeul-ogv2-v5`).

elven_journey · monster_hunter · Witch and Mercenary signature biome flora sculpted in strict
3/4 top-down pixel art locked 100% to `fable-city.json` (`pv=0, av=0, #000000=0`):
1. `bd-v5-tree-northern-pine` (`3x4` = `48x64`px, `1f` static):
   Towering Northern Plateau / norse_isles snow-laden blue-spruce with 5 sweeping
   serrated needle tiers & sculpted white/cool-blue snow pillows.
2. `bd-v5-tree-autumn-birch` (`3x4` = `48x64`px, `8f`):
   *elven_journey* golden-autumn twin-forked chalk-white silver birch with lenticel scars,
   multi-lobed honey-gold & russet-amber crown, and 4 drifting golden leaves.
3. `bd-v5-tree-swamp-willow` (`3x4` = `48x64`px, `8f`):
   *monster_hunter* mireland bog weeping swamp tree with gnarled buttress roots, dark hollow,
   14 cascading moss/willow curtains, and 3 pulsing pale-cyan/emerald swamp wisps.
4. `bd-v5-tree-mana-ancient` (`4x4` = `64x64`px, `12f`):
   *Witch and Mercenary* primordial mana great-tree with turquoise-azure sap veins
   splitting an ancient trunk, emerald/spirit-teal canopy & rising starlight spores.
5. `bd-v5-gallows-tree-dark` (`3x4` = `48x64`px, `8f`):
   Battlefield / mireland lightning-scarred leafless dead oak with skull & stones at
   roots, swaying frayed hemp ropes, tattered crimson cloth & bobbing perched crow.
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
    hash2d,
    rc,
    save_png_kit,
)


# ==============================================================================
# Shared Organic Tree-Sculpting Primitives (Unified Bark Networks & Leaf Lobes)
# ==============================================================================


def _catmull_point(
    p0: tuple[float, float],
    p1: tuple[float, float],
    p2: tuple[float, float],
    p3: tuple[float, float],
    t: float,
) -> tuple[float, float]:
    t2 = t * t
    t3 = t2 * t
    x = 0.5 * (
        (2.0 * p1[0])
        + (-p0[0] + p2[0]) * t
        + (2.0 * p0[0] - 5.0 * p1[0] + 4.0 * p2[0] - p3[0]) * t2
        + (-p0[0] + 3.0 * p1[0] - 3.0 * p2[0] + p3[0]) * t3
    )
    y = 0.5 * (
        (2.0 * p1[1])
        + (-p0[1] + p2[1]) * t
        + (2.0 * p0[1] - 5.0 * p1[1] + 4.0 * p2[1] - p3[1]) * t2
        + (-p0[1] + 3.0 * p1[1] - 3.0 * p2[1] + p3[1]) * t3
    )
    return x, y


def sample_limb_spine(
    ctrl: list[tuple[float, float, float]],
    steps_per_seg: int = 20,
) -> list[tuple[float, float, float]]:
    """Sample `(x, y, radius)` densely along a Catmull-Rom spline."""
    if len(ctrl) < 2:
        return []
    pts = [(c[0], c[1]) for c in ctrl]
    rads = [c[2] for c in ctrl]
    ext_pts = [pts[0]] + pts + [pts[-1]]
    ext_rads = [rads[0]] + rads + [rads[-1]]
    out: list[tuple[float, float, float]] = []
    n_seg = len(pts) - 1
    for i in range(n_seg):
        for s in range(steps_per_seg + (1 if i == n_seg - 1 else 0)):
            t = s / float(steps_per_seg)
            px, py = _catmull_point(
                ext_pts[i], ext_pts[i + 1], ext_pts[i + 2], ext_pts[i + 3], t
            )
            r = ext_rads[i + 1] * (1.0 - t) + ext_rads[i + 2] * t
            out.append((px, py, r))
    return out


def rasterize_wood_network(
    w: int,
    h: int,
    limbs: list[list[tuple[float, float, float]]],
) -> dict[tuple[int, int], tuple[float, float]]:
    """Union multiple trunk/root/branch splines into a single seamless bark field.

    Later limbs in `limbs` sit slightly in front of earlier ones, updating cylindrical
    cross-shading `(shade, rad)` without creating artificial black cut-lines inside the trunk.
    """
    pts: dict[tuple[int, int], tuple[float, float]] = {}
    for ctrl in limbs:
        samples = sample_limb_spine(ctrl, steps_per_seg=22)
        for cx, cy, rad in samples:
            r_int = int(math.ceil(rad)) + 1
            for dy in range(-r_int, r_int + 1):
                for dx in range(-r_int, r_int + 1):
                    dist = math.hypot(dx, dy)
                    if dist <= rad + 0.24:
                        ix, iy = int(round(cx + dx)), int(round(cy + dy))
                        if 0 <= ix < w and 0 <= iy < h:
                            shade = (dx * 0.76 + dy * 0.40) / max(0.75, rad)
                            pts[(ix, iy)] = (shade, rad)
    return pts


def sculpt_tufted_lobe(
    cv: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    *,
    palette_steps: list[Color],
    contour_lit: Color,
    contour_shade: Color,
    cast_shadow_color: Color | None = None,
    seed: int = 17,
    teeth: int = 9,
    jagged: float = 0.21,
) -> set[tuple[int, int]]:
    """Sculpt an organic multi-tufted 3/4 foliage lobe (`mc-c-city-tree-keyaki` standard).

    `palette_steps` has 5 tones `[deep_recess, dark_mid, mid_leaf, bright_leaf, crown_highlight]`.
    Casts a 2-3px crescent drop-shadow onto underlying canopy lobes before painting cohesive
    2px leaf-stroke clumps with sunlit upper-left crowns and shaded lower-right undersides.
    """
    sub_kernels = [
        (0.0, 0.0, 1.0, 1.0),
        (-0.52, 0.12, 0.68, 0.72),
        (0.50, 0.16, 0.66, 0.70),
        (-0.26, -0.42, 0.66, 0.66),
        (0.28, -0.34, 0.62, 0.64),
        (0.02, 0.36, 0.64, 0.58),
    ]
    pts: set[tuple[int, int]] = set()
    bx = int(math.ceil(rx * 1.45)) + 3
    by = int(math.ceil(ry * 1.45)) + 3
    ph1 = (seed % 37) * 0.17
    ph2 = (seed % 23) * 0.29

    for y in range(int(math.floor(cy)) - by, int(math.ceil(cy)) + by + 1):
        for x in range(int(math.floor(cx)) - bx, int(math.ceil(cx)) + bx + 1):
            if x < 0 or x >= cv.w or y < 0 or y >= cv.h:
                continue
            inside = False
            for ox, oy, sx, sy in sub_kernels:
                kcx = cx + ox * rx
                kcy = cy + oy * ry
                krx = max(1.6, rx * sx)
                kry = max(1.6, ry * sy)
                dx = (x - kcx) / krx
                dy = (y - kcy) / kry
                ang = math.atan2(dy, dx)
                serr = (
                    math.sin(ang * teeth + ph1) * jagged
                    + math.cos(ang * (teeth + 4) - ph2) * (jagged * 0.65)
                )
                if dx * dx + dy * dy <= (1.0 + serr) ** 2:
                    inside = True
                    break
            if inside:
                pts.add((x, y))

    # Cast deep crescent pocket shadow onto lower foliage tiers
    if cast_shadow_color is not None:
        for x, y in pts:
            for sdx, sdy in ((1, 2), (2, 2), (0, 2), (1, 3)):
                sx, sy = x + sdx, y + sdy
                if (sx, sy) not in pts and 0 <= sx < cv.w and 0 <= sy < cv.h:
                    if cv.buf[sy][sx][3] != 0:
                        cv.buf[sy][sx] = cast_shadow_color

    # Paint interior clustered leaf strokes (2px leaf-tuft cells, zero 1px static)
    for x, y in pts:
        is_edge = any(
            (x + dx, y + dy) not in pts for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        rel_x = (x - cx) / max(1.0, rx)
        rel_y = (y - cy) / max(1.0, ry)
        if is_edge:
            if rel_x * 0.55 + rel_y * 0.85 < -0.05:
                cv.px(x, y, contour_lit)
            else:
                cv.px(x, y, contour_shade)
            continue

        cell_x = (x + (y & 1)) // 2
        cell_y = y // 2
        ch = hash2d(cell_x, cell_y, seed)
        tuft_bias = ((ch % 5) - 2) * 0.14
        # Top-left 3/4 canopy dome lighting (65% vibrant mid/sunlit leaf tufts, crisp pocket shadows)
        illum = (-rel_x * 0.44 - rel_y * 0.84 + 0.24) + tuft_bias

        if illum > 0.50:
            tone = palette_steps[4]
        elif illum > 0.10:
            tone = palette_steps[3]
        elif illum > -0.28:
            tone = palette_steps[2]
        elif illum > -0.60:
            tone = palette_steps[1]
        else:
            tone = palette_steps[0]
        cv.px(x, y, tone)

    # Crisp 2-3px leaf-tuft highlight chevrons on upper-left crown
    for k_i in range(3):
        hx = int(round(cx - rx * (0.36 - k_i * 0.24)))
        hy = int(round(cy - ry * (0.40 - k_i * 0.10)))
        for dx, dy in ((0, 0), (1, 0), (-1, 1)):
            if (hx + dx, hy + dy) in pts and all(
                (hx + dx + nx, hy + dy + ny) in pts
                for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1))
            ):
                cv.px(hx + dx, hy + dy, palette_steps[4])
    return pts


# ==============================================================================
# 1. bd-v5-tree-northern-pine (3x4 = 48x64px, 1f static)
#    Northern Plateau / norse_isles Snow-Laden Spruce/Fir
# ==============================================================================


def _sculpt_spruce_fan_bough(
    cv: Canvas,
    ax: float,
    ay: float,
    bx: float,
    by: float,
    droop: float,
    thickness: float,
    *,
    snow_depth: float = 2.6,
    half_span_w: int = 1,
    seed: int = 11,
) -> None:
    """Sculpt a sweeping, serrated blue-spruce bough fan capped with a sculpted snow pillow."""
    span = max(3.5, math.hypot(bx - ax, by - ay))
    n_steps = int(span * 2.4) + 5
    needle_pts: dict[tuple[int, int], float] = {}
    snow_pts: dict[tuple[int, int], float] = {}

    # Pre-cast deep spruce overhang shadow onto underlying lower tier
    for s in range(n_steps + 1):
        t = s / float(n_steps)
        arc_y = math.sin(t * math.pi) * droop
        px = ax + (bx - ax) * t
        py = ay + (by - ay) * t + arc_y
        tooth_phase = math.sin(t * span * 1.45 + (seed % 13) * 0.7)
        tooth_len = thickness * (1.05 - 0.35 * t) + (1.7 if tooth_phase > 0.15 else 0.3)
        for wx in range(-half_span_w, half_span_w + 1):
            for dy_i in range(int(tooth_len), int(tooth_len) + 3):
                sx, sy = int(round(px + wx)), int(round(py + dy_i))
                if 0 <= sx < cv.w and 0 <= sy < cv.h and cv.buf[sy][sx][3] != 0:
                    cv.buf[sy][sx] = rc("midori", 0)

    # Collect serrated blue-spruce needle fringe & plump upper snow pillow
    for s in range(n_steps + 1):
        t = s / float(n_steps)
        arc_y = math.sin(t * math.pi) * droop * 0.65
        px = ax + (bx - ax) * t
        py = ay + (by - ay) * t + arc_y

        for wx in range(-half_span_w, half_span_w + 1):
            ix = int(round(px + wx))
            if ix < 0 or ix >= cv.w:
                continue
            tooth_wave = (
                math.sin((t * span + wx * 0.8) * 1.55 + (seed % 7) * 0.9) * 1.35
                + math.cos((t * span - wx * 0.5) * 2.6 + seed * 0.4) * 0.75
            )
            edge_taper = 0.78 if abs(wx) == half_span_w and half_span_w > 1 else 1.0
            n_hang = max(2.0, (thickness * (1.10 - 0.38 * (t ** 1.3)) + tooth_wave) * edge_taper)
            for dy in range(-1, int(math.ceil(n_hang)) + 1):
                iy = int(round(py + dy))
                if 0 <= iy < cv.h:
                    rel_d = dy / max(1.0, n_hang)
                    needle_pts[(ix, iy)] = min(needle_pts.get((ix, iy), 1.0), rel_d)

            if snow_depth > 0.4 and t < 0.95:
                pillow_profile = math.sin(min(1.0, t * 1.05) * math.pi * 0.92) ** 0.60
                s_thick = max(1.5, snow_depth * (0.58 + 0.62 * pillow_profile) * edge_taper)
                drip = 0.85 if math.sin((t * span + wx) * 1.15 + seed * 0.5) > 0.32 else 0.0
                for dy_s in range(-int(math.ceil(s_thick)) - 1, int(1 + drip) + 1):
                    iy = int(round(py + dy_s - 1))
                    if 0 <= iy < cv.h:
                        v_norm = (dy_s + s_thick) / max(1.0, s_thick + 1.0 + drip)
                        snow_pts[(ix, iy)] = min(snow_pts.get((ix, iy), 1.0), v_norm)

    # Render blue-spruce needle boughs (`midori[0..5]`, `teal[0..2]`, `foliage[0..2]`)
    for (x, y), rel_d in needle_pts.items():
        if (x, y) in snow_pts:
            continue
        is_bottom_tip = (x, y + 1) not in needle_pts and (x, y + 1) not in snow_pts
        is_side_edge = (x - 1, y) not in needle_pts or (x + 1, y) not in needle_pts
        h = hash2d(x // 2, y // 2, seed)
        horiz_sun = (24 - x) / 22.0

        if is_bottom_tip:
            cv.px(x, y, rc("midori", 1 if horiz_sun > 0.12 else 0))
        elif is_side_edge and horiz_sun < -0.22:
            cv.px(x, y, rc("teal", 0))
        elif rel_d < 0.28:
            cv.px(x, y, rc("teal", 1) if (h & 1) else rc("midori", 1))
        elif horiz_sun > 0.18 and rel_d < 0.76:
            tone = (
                rc("midori", 5)
                if (h % 3 == 0)
                else (rc("midori", 4) if (h & 1) == 0 else rc("teal", 2))
            )
            cv.px(x, y, tone)
        elif horiz_sun > -0.22:
            tone = (
                rc("midori", 3)
                if (h % 3 != 0)
                else (rc("foliage", 2) if (h & 1) else rc("teal", 2))
            )
            cv.px(x, y, tone)
        else:
            cv.px(x, y, rc("midori", 2) if (h % 3 == 0) else rc("teal", 1))

    # Render cushioned white & cool-blue snow pillows (`white[4..6]`, `coolwhite[1..5]`)
    for (x, y), v_norm in snow_pts.items():
        has_up = (x, y - 1) in snow_pts
        has_dn = (x, y + 1) in snow_pts
        has_lf = (x - 1, y) in snow_pts
        has_rt = (x + 1, y) in snow_pts
        horiz_sun = (24 - x) / 22.0
        h = hash2d(x // 2, y // 2, seed + 31)

        if not has_up:
            cv.px(x, y, rc("coolwhite", 2 if horiz_sun > 0.0 else 1))
        elif not has_dn:
            cv.px(x, y, rc("coolwhite", 3 if horiz_sun > 0.18 else 2))
        elif not has_rt and horiz_sun < -0.10:
            cv.px(x, y, rc("coolwhite", 2))
        elif not has_lf and horiz_sun > 0.0:
            cv.px(x, y, rc("white", 6))
        else:
            if v_norm < 0.48 and horiz_sun > -0.18:
                cv.px(x, y, rc("white", 6 if (horiz_sun > 0.12 or h % 3 == 0) else 5))
            elif horiz_sun > 0.04:
                cv.px(x, y, rc("white", 5 if (h & 1) == 0 else 4))
            else:
                cv.px(x, y, rc("coolwhite", 4 if v_norm < 0.62 else 3))


def build_northern_pine() -> None:
    """`bd-v5-tree-northern-pine` (`3x4` = `48x64`px, `1f` static)."""
    cv = Canvas(48, 64)

    # 1. Grounded contact shadow & flanking snowdrifts beside root flares
    draw_ground_shadow(
        cv, 24.0, 58.2, 13.8, 3.8, outer=rc("pavement", 1), inner=rc("ink", 0)
    )
    for sx, sy, srx, sry in ((15.8, 57.6, 3.8, 1.7), (31.8, 58.0, 3.8, 1.6)):
        for y in range(int(sy - 3), int(sy + 3)):
            for x in range(int(sx - 5), int(sx + 6)):
                d = ((x - sx) / srx) ** 2 + ((y - sy) / sry) ** 2
                if d <= 1.0:
                    if y < sy - 0.2 and x < sx + 1.2:
                        cv.px(x, y, rc("white", 5))
                    elif d > 0.70:
                        cv.px(x, y, rc("coolwhite", 1 if x > sx else 2))
                    else:
                        cv.px(x, y, rc("coolwhite", 3 if x > sx else 4))

    # 2. Flared dark-bark trunk & exposed roots at x=19..28, y=46..60
    pine_wood = rasterize_wood_network(
        48,
        64,
        [
            [(20.5, 54.0, 1.9), (18.5, 59.2, 1.1)],
            [(27.0, 54.0, 1.9), (29.0, 59.2, 1.1)],
            [(23.8, 59.5, 3.8), (23.8, 52.0, 3.3), (23.8, 44.0, 3.0)],
            [(23.2, 55.0, 1.6), (22.5, 60.0, 1.0)],
        ],
    )
    for (x, y), (shade, _rad) in pine_wood.items():
        is_edge = any(
            (x + dx, y + dy) not in pine_wood for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            cv.px(x, y, rc("darkwood", 0))
            continue
        bh = hash2d(x, y // 2, 203)
        if y < 50:
            cv.px(x, y, rc("darkwood", 2 if shade < -0.2 else 1))
        elif shade < -0.32:
            cv.px(x, y, rc("wood", 4 if (bh % 3 == 0) else 3))
        elif shade < 0.18:
            cv.px(x, y, rc("darkwood", 4 if (bh & 1) == 0 else 3))
        elif shade < 0.55:
            cv.px(x, y, rc("darkwood", 2))
        else:
            cv.px(x, y, rc("darkwood", 1))

    # 3. Core dark evergreen spine + 5 overlapping sweeping tiers of snow-capped boughs
    for y in range(6, 48):
        t = (y - 6) / 42.0
        hw = int(1.5 + t * 13.0)
        for x in range(24 - hw, 24 + hw + 1):
            if 6 <= x <= 41:
                h = hash2d(x // 2, y // 2, 91)
                cv.px(x, y, rc("midori", 0 if (x > 24 or h % 3 == 0) else 1))

    # Tier 5 (Lowest sweeping skirt: x=3..44, y=36..50)
    _sculpt_spruce_fan_bough(cv, 21, 37, 4, 45, droop=2.5, thickness=5.4, snow_depth=2.7, half_span_w=1, seed=501)
    _sculpt_spruce_fan_bough(cv, 27, 37, 43, 45, droop=2.5, thickness=5.4, snow_depth=2.6, half_span_w=1, seed=502)
    _sculpt_spruce_fan_bough(cv, 21, 38, 12, 48, droop=2.1, thickness=5.6, snow_depth=3.0, half_span_w=2, seed=503)
    _sculpt_spruce_fan_bough(cv, 27, 38, 35, 48, droop=2.1, thickness=5.6, snow_depth=2.8, half_span_w=2, seed=504)
    _sculpt_spruce_fan_bough(cv, 24, 38, 22, 49, droop=1.6, thickness=5.4, snow_depth=3.2, half_span_w=3, seed=505)

    # Tier 4 (Lower-mid sweeping boughs: x=5..42, y=27..41)
    _sculpt_spruce_fan_bough(cv, 21, 28, 6, 36, droop=2.3, thickness=5.0, snow_depth=2.8, half_span_w=1, seed=401)
    _sculpt_spruce_fan_bough(cv, 27, 28, 41, 36, droop=2.3, thickness=5.0, snow_depth=2.6, half_span_w=1, seed=402)
    _sculpt_spruce_fan_bough(cv, 22, 29, 14, 38, droop=1.9, thickness=5.2, snow_depth=3.1, half_span_w=2, seed=403)
    _sculpt_spruce_fan_bough(cv, 26, 29, 33, 38, droop=1.9, thickness=5.2, snow_depth=2.9, half_span_w=2, seed=404)
    _sculpt_spruce_fan_bough(cv, 24, 29, 25, 39, droop=1.5, thickness=5.0, snow_depth=3.2, half_span_w=3, seed=405)

    # Tier 3 (Mid-crown boughs: x=8..39, y=19..31)
    _sculpt_spruce_fan_bough(cv, 22, 20, 9, 27, droop=2.0, thickness=4.6, snow_depth=2.7, half_span_w=1, seed=301)
    _sculpt_spruce_fan_bough(cv, 26, 20, 38, 27, droop=2.0, thickness=4.6, snow_depth=2.5, half_span_w=1, seed=302)
    _sculpt_spruce_fan_bough(cv, 22, 21, 16, 29, droop=1.7, thickness=4.8, snow_depth=3.0, half_span_w=2, seed=303)
    _sculpt_spruce_fan_bough(cv, 26, 21, 31, 29, droop=1.7, thickness=4.8, snow_depth=2.8, half_span_w=2, seed=304)
    _sculpt_spruce_fan_bough(cv, 24, 21, 23, 30, droop=1.3, thickness=4.7, snow_depth=3.1, half_span_w=3, seed=305)

    # Tier 2 (Upper-crown boughs: x=12..35, y=11..22)
    _sculpt_spruce_fan_bough(cv, 23, 12, 13, 19, droop=1.7, thickness=4.2, snow_depth=2.6, half_span_w=1, seed=201)
    _sculpt_spruce_fan_bough(cv, 25, 12, 34, 19, droop=1.7, thickness=4.2, snow_depth=2.4, half_span_w=1, seed=202)
    _sculpt_spruce_fan_bough(cv, 24, 13, 24, 20, droop=1.3, thickness=4.4, snow_depth=2.9, half_span_w=3, seed=203)

    # Tier 1 (Crown shoulder + pointed leader spire: x=16..31, y=2..13)
    _sculpt_spruce_fan_bough(cv, 24, 6, 17, 12, droop=1.2, thickness=3.5, snow_depth=2.3, half_span_w=1, seed=101)
    _sculpt_spruce_fan_bough(cv, 24, 6, 30, 12, droop=1.2, thickness=3.5, snow_depth=2.1, half_span_w=1, seed=102)
    _sculpt_spruce_fan_bough(cv, 24, 7, 23, 12, droop=1.0, thickness=3.7, snow_depth=2.6, half_span_w=2, seed=103)

    spire_rows = [
        (2, 23, 24, [rc("coolwhite", 2), rc("midori", 2)]),
        (3, 23, 25, [rc("white", 6), rc("white", 5), rc("midori", 1)]),
        (4, 22, 26, [rc("coolwhite", 2), rc("white", 6), rc("white", 5), rc("coolwhite", 3), rc("midori", 1)]),
        (5, 21, 26, [rc("coolwhite", 2), rc("white", 6), rc("white", 5), rc("coolwhite", 3), rc("midori", 3), rc("midori", 0)]),
    ]
    for sy, x0, x1, cols in spire_rows:
        for idx_c, x in enumerate(range(x0, x1 + 1)):
            cv.px(x, sy, cols[min(idx_c, len(cols) - 1)])

    save_png_kit("bd-v5-tree-northern-pine", [cv], rep_frame=0)


# ==============================================================================
# 2. bd-v5-tree-autumn-birch (3x4 = 48x64px, 8f)
#    elven_journey Journey Golden-Autumn Silver Birch + 4 Drifting Golden Leaves
# ==============================================================================


def build_autumn_birch() -> None:
    """`bd-v5-tree-autumn-birch` (`3x4` = `48x64`px, `8f`)."""
    base = Canvas(48, 64)

    # 1. Ground shadow, golden autumn grass & fallen amber leaves at roots (y=48..61)
    draw_ground_shadow(
        base, 24.0, 58.0, 12.8, 3.6, outer=rc("pavement", 1), inner=rc("ink", 0)
    )
    grass_tufts = [
        (16, 58, 3), (18, 59, 4), (20, 60, 3), (27, 60, 3), (30, 59, 4), (32, 58, 2),
        (14, 57, 3), (34, 57, 2),
    ]
    for gx, gy, gh in grass_tufts:
        base.px(gx, gy, rc("straw", 2))
        base.px(gx, gy - 1, rc("straw", gh))
        if gh >= 4:
            base.px(gx - 1, gy - 2, rc("yellow", 4))

    fallen_leaves = [
        (12, 58, rc("orange", 4)), (15, 60, rc("yellow", 4)), (19, 61, rc("rooftile", 4)),
        (25, 61, rc("yellow", 5)), (29, 60, rc("orange", 3)), (33, 59, rc("yellow", 4)),
        (36, 57, rc("rooftile", 3)), (11, 56, rc("yellow", 3)),
    ]
    for lx, ly, lc in fallen_leaves:
        base.px(lx, ly, lc)
        base.px(lx + 1, ly, rc("orange", 2) if lc == rc("yellow", 4) else lc)

    # 2. Twin-forked chalk-white silver birch trunk (clearly forking at y=47 into twin stems!)
    birch_wood = rasterize_wood_network(
        48,
        64,
        [
            # Root flares
            [(22.0, 54.0, 2.0), (19.5, 59.2, 1.1)],
            [(25.5, 54.0, 2.0), (28.0, 59.2, 1.1)],
            # Main lower chalk-white trunk + graceful right-leaning stem
            [(23.8, 59.2, 3.6), (23.6, 52.0, 2.9), (24.2, 46.0, 2.3), (26.5, 37.0, 1.9), (28.5, 27.0, 1.4)],
            # Graceful left twin fork splitting visibly at y=48!
            [(23.2, 48.5, 2.1), (20.2, 41.5, 1.8), (17.5, 34.0, 1.5), (14.5, 25.0, 1.1)],
        ],
    )
    for (x, y), (shade, rad) in birch_wood.items():
        is_lf = (x - 1, y) not in birch_wood
        is_rt = (x + 1, y) not in birch_wood
        if y >= 56:
            if is_lf or is_rt:
                base.px(x, y, rc("stone", 0))
            else:
                base.px(x, y, rc("stone", 3 if shade < 0 else 1))
            continue
        if is_lf:
            base.px(x, y, rc("stone", 1 if y < 48 else 0))
            continue
        if is_rt:
            base.px(x, y, rc("stone", 0))
            continue

        if shade < -0.18:
            c = rc("white", 6)
        elif shade < 0.25:
            c = rc("white", 5 if (hash2d(x, y, 41) & 3) != 0 else 4)
        else:
            c = rc("white", 3) if shade < 0.62 else rc("stone", 2)

        # Iconic dark horizontal birch lenticel scars
        if rad >= 1.4 and (y % 4 == 1) and abs(shade) < 0.55:
            if (x + y // 4) % 2 == 0:
                c = rc("kuro", 1) if (y % 8 == 1) else rc("stone", 1)
        base.px(x, y, c)

    # 3. Luminous multi-lobed golden-amber, honey-yellow & russet-orange canopy (y=2..38)
    pal_russet_warm = [
        rc("cha", 1),
        rc("rooftile", 3),
        rc("orange", 3),
        rc("rooftile", 5),
        rc("yellow", 4),
    ]
    pal_amber_gold = [
        rc("cha", 2),
        rc("orange", 3),
        rc("orange", 4),
        rc("yellow", 4),
        rc("yellow", 5),
    ]
    pal_honey_crown = [
        rc("orange", 2),
        rc("rooftile", 5),
        rc("yellow", 3),
        rc("yellow", 4),
        rc("yellow", 5),
    ]

    # Lower russet-amber skirt lobes (leaving twin birch fork clearly visible below y=36!)
    lower_lobes = [
        (10.5, 29.5, 7.0, 5.4, pal_russet_warm, 211),
        (37.0, 30.5, 7.2, 5.4, pal_russet_warm, 212),
        (18.0, 31.0, 6.2, 4.8, pal_amber_gold, 213),
        (30.0, 31.5, 6.4, 4.8, pal_russet_warm, 214),
    ]
    for cx, cy, rx, ry, pal, sd in lower_lobes:
        sculpt_tufted_lobe(
            base,
            cx,
            cy,
            rx,
            ry,
            palette_steps=pal,
            contour_lit=rc("orange", 0),
            contour_shade=rc("cha", 0),
            cast_shadow_color=rc("cha", 1),
            seed=sd,
            teeth=9,
            jagged=0.22,
        )

    # Mid-tier honey-amber & golden-orange clouds
    mid_lobes = [
        (9.5, 21.5, 6.8, 5.6, pal_amber_gold, 221),
        (37.5, 22.5, 6.8, 5.6, pal_russet_warm, 222),
        (24.0, 24.0, 8.0, 6.0, pal_amber_gold, 223),
        (15.5, 22.5, 7.2, 5.6, pal_honey_crown, 224),
        (32.0, 21.0, 7.2, 5.6, pal_amber_gold, 225),
    ]
    for cx, cy, rx, ry, pal, sd in mid_lobes:
        sculpt_tufted_lobe(
            base,
            cx,
            cy,
            rx,
            ry,
            palette_steps=pal,
            contour_lit=rc("orange", 0),
            contour_shade=rc("cha", 0),
            cast_shadow_color=rc("cha", 1),
            seed=sd,
            teeth=10,
            jagged=0.21,
        )

    # Sunlit golden-yellow & honey upper crown lobes (y=2..19)
    crown_lobes = [
        (14.5, 14.0, 7.0, 5.6, pal_honey_crown, 231),
        (32.5, 14.5, 7.0, 5.6, pal_amber_gold, 232),
        (24.0, 15.0, 8.0, 6.0, pal_honey_crown, 233),
        (24.0, 8.5, 7.6, 6.0, pal_honey_crown, 234),
        (18.0, 10.0, 5.8, 4.6, pal_honey_crown, 235),
    ]
    for cx, cy, rx, ry, pal, sd in crown_lobes:
        sculpt_tufted_lobe(
            base,
            cx,
            cy,
            rx,
            ry,
            palette_steps=pal,
            contour_lit=rc("orange", 0),
            contour_shade=rc("cha", 0),
            cast_shadow_color=rc("cha", 1),
            seed=sd,
            teeth=9,
            jagged=0.22,
        )

    # Peek of white birch branchlets in the airy fork gap at y=33..36
    for bx_p, by_p, bc_p in (
        (18, 34, rc("white", 5)), (19, 34, rc("stone", 2)),
        (18, 35, rc("white", 6)), (19, 35, rc("white", 3)),
        (26, 34, rc("white", 5)), (27, 34, rc("stone", 2)),
        (26, 35, rc("white", 6)), (27, 35, rc("white", 3)),
    ):
        base.px(bx_p, by_p, bc_p)

    # 4. 8-Frame animation: 4 golden autumn leaves drifting gently downward
    n_frames = 8
    leaf_tracks = [
        (9.5, 35.0, 19.0, 2.2, 0, True),
        (15.5, 37.0, 17.5, 1.8, 2, False),
        (31.5, 36.0, 18.5, 2.0, 4, True),
        (39.0, 34.0, 20.0, 2.1, 6, False),
    ]
    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        for sx, top_y, span_y, amp, ph_off, is_gold in leaf_tracks:
            step = (f + ph_off) % n_frames
            prog = step / float(n_frames)
            ang = 2.0 * math.pi * prog
            lx = int(round(sx + math.sin(ang) * amp))
            ly = int(round(top_y + prog * span_y))
            c_hi = rc("yellow", 5) if is_gold else rc("orange", 4)
            c_lo = rc("orange", 3) if is_gold else rc("rooftile", 3)
            if step % 2 == 0:
                cv.px(lx, ly, c_hi)
                cv.px(lx + 1, ly, c_lo)
            else:
                cv.px(lx, ly, c_hi)
                cv.px(lx + (1 if step < 4 else -1), ly + 1, c_lo)
        frames.append(cv)

    save_png_kit("bd-v5-tree-autumn-birch", frames, rep_frame=2)


# ==============================================================================
# 3. bd-v5-tree-swamp-willow (3x4 = 48x64px, 8f)
#    monster_hunter mireland Bog Weeping Swamp Tree + 14 Moss Curtains + 3 Swamp Wisps
# ==============================================================================


def _hang_moss_curtain(
    cv: Canvas,
    top_x: int,
    top_y: int,
    length: int,
    width: int,
    *,
    layer: str = "front",
    seed: int = 131,
) -> list[tuple[int, int]]:
    """Drape one long cascading curtain of weeping bog-willow fronds & Spanish moss."""
    drawn: list[tuple[int, int]] = []
    for dy in range(length):
        t = dy / max(1.0, length - 1.0)
        y = top_y + dy
        if y < 0 or y >= cv.h:
            continue
        wave = int(round(math.sin(dy * 0.35 + (seed % 11) * 0.6) * 0.65))
        cur_w = width if t < 0.58 else (max(1, width - 1) if t < 0.85 else 1)
        if dy == length - 2 and width == 1 and (seed & 1):
            continue
        x0 = top_x + wave - (cur_w // 2)
        for wx in range(cur_w):
            x = x0 + wx
            if x < 2 or x >= cv.w - 2:
                continue
            h = hash2d(x, y // 2, seed)
            if layer == "back":
                c = rc("midori", 0 if (t > 0.7 or wx == cur_w - 1) else (1 + (h & 1)))
            else:
                horiz_lit = (23 - x) / 22.0
                if dy == length - 1:
                    c = rc("moss", 1 if horiz_lit > 0 else 0)
                elif wx == 0 and cur_w >= 2 and horiz_lit > -0.25:
                    c = rc("moss", 4 if (horiz_lit > 0.15 and t < 0.65 and h % 3 != 0) else 3)
                elif wx == cur_w - 1 and cur_w >= 2:
                    c = rc("midori", 1 if t < 0.6 else 0)
                else:
                    if t < 0.25:
                        c = rc("foliage", 2 if (h & 1) else 1)
                    elif horiz_lit > 0.1:
                        c = rc("moss", 3 if (h % 3 != 0) else 4)
                    else:
                        c = rc("midori", 2 if (h & 1) else 3)
            cv.px(x, y, c)
            drawn.append((x, y))
    return drawn


def build_swamp_willow() -> None:
    """`bd-v5-tree-swamp-willow` (`3x4` = `48x64`px, `8f`)."""
    base = Canvas(48, 64)

    # 1. Murky mireland bog contact shadow & mossy root hummocks
    draw_ground_shadow(
        base, 24.0, 58.2, 14.8, 4.0, outer=rc("pavement", 0), inner=rc("ink", 0)
    )
    for mx, my, mc in (
        (13, 58, 2), (15, 59, 3), (18, 60, 2), (23, 60, 1), (28, 60, 2),
        (32, 59, 3), (35, 58, 1), (11, 57, 1), (36, 57, 2),
    ):
        base.px(mx, my, rc("moss", mc))
        base.px(mx + 1, my, rc("midori", 1))

    # 2. Background weeping curtains (4 curtains hanging behind the gnarled trunk)
    for bx_c, by_c, blen, bw, bsd in (
        (14, 21, 25, 2, 301),
        (19, 22, 24, 2, 302),
        (29, 22, 25, 2, 303),
        (34, 21, 26, 2, 304),
    ):
        _hang_moss_curtain(base, bx_c, by_c, blen, bw, layer="back", seed=bsd)

    # 3. Unified wide gnarled buttress roots, scarred bog trunk & spreading limbs
    bog_wood = rasterize_wood_network(
        48,
        64,
        [
            [(21.5, 46.0, 2.5), (17.5, 53.0, 2.1), (13.8, 58.5, 1.2)],
            [(26.0, 46.0, 2.5), (30.2, 53.0, 2.1), (34.2, 58.5, 1.2)],
            [(22.5, 31.0, 2.4), (15.5, 25.0, 2.0), (8.5, 22.5, 1.4), (4.5, 25.0, 1.0)],
            [(25.0, 30.0, 2.4), (32.5, 24.5, 2.0), (39.5, 23.0, 1.4), (43.0, 26.0, 1.0)],
            [(23.8, 59.0, 4.2), (23.2, 51.0, 4.0), (24.2, 41.0, 3.6), (23.5, 30.0, 3.1), (23.5, 21.0, 2.3)],
            [(22.2, 52.5, 2.0), (20.2, 59.5, 1.1)],
            [(25.5, 52.5, 2.0), (27.5, 59.5, 1.1)],
        ],
    )
    for (x, y), (shade, _rad) in bog_wood.items():
        is_edge = any(
            (x + dx, y + dy) not in bog_wood for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            base.px(x, y, rc("darkwood", 0))
            continue
        gh = hash2d((x + y // 2) // 2, y // 2, 313)
        if shade < -0.35:
            if (gh % 4 == 0) and y < 54:
                c = rc("moss", 3 if shade < -0.55 else 2)
            else:
                c = rc("wood", 3 if (gh & 1) == 0 else 4)
        elif shade < 0.15:
            c = rc("darkwood", 4 if (gh % 3 != 0) else 5)
        elif shade < 0.55:
            c = rc("darkwood", 2 if (gh & 1) == 0 else 3)
        else:
            c = rc("darkwood", 1)
        base.px(x, y, c)

    # Dark scarred trunk hollow at x=22..25, y=43..50 with damp moss rim
    for hy in range(43, 51):
        hw = 1 if hy in (43, 50) else 2
        for hx in range(24 - hw, 24 + hw):
            base.px(hx, hy, rc("darkwood", 0) if hy < 49 else rc("ink", 0))
    for rx_h, ry_h, rc_h in (
        (21, 44, rc("wood", 3)), (21, 45, rc("moss", 3)), (21, 46, rc("wood", 2)),
        (21, 47, rc("wood", 2)), (22, 42, rc("moss", 3)), (23, 42, rc("moss", 2)),
        (25, 45, rc("darkwood", 2)), (25, 47, rc("darkwood", 2)),
    ):
        base.px(rx_h, ry_h, rc_h)

    # 4. Upper bog-willow canopy domes
    pal_bog_shade = [
        rc("midori", 0),
        rc("foliage", 1),
        rc("midori", 2),
        rc("moss", 2),
        rc("moss", 4),
    ]
    pal_bog_crown = [
        rc("foliage", 0),
        rc("midori", 2),
        rc("moss", 2),
        rc("moss", 3),
        rc("moss", 5),
    ]
    willow_domes = [
        (9.5, 19.0, 6.8, 5.0, pal_bog_shade, 331),
        (38.0, 19.5, 6.8, 5.0, pal_bog_shade, 332),
        (16.5, 14.5, 7.5, 5.5, pal_bog_crown, 333),
        (31.0, 15.0, 7.5, 5.5, pal_bog_shade, 334),
        (24.0, 10.5, 8.4, 5.8, pal_bog_crown, 335),
        (19.5, 8.5, 5.8, 4.4, pal_bog_crown, 336),
    ]
    for cx, cy, rx, ry, pal, sd in willow_domes:
        sculpt_tufted_lobe(
            base,
            cx,
            cy,
            rx,
            ry,
            palette_steps=pal,
            contour_lit=rc("moss", 0),
            contour_shade=rc("midori", 0),
            cast_shadow_color=rc("midori", 0),
            seed=sd,
            teeth=10,
            jagged=0.20,
        )

    # 5. 10 Foreground cascading curtains (4 back + 10 front = 14 weeping curtains)
    front_curtains = [
        (4, 21, 24, 2, 341),
        (8, 19, 29, 2, 342),
        (12, 18, 27, 3, 343),
        (16, 17, 23, 2, 344),
        (21, 16, 18, 2, 345),
        (26, 16, 20, 2, 346),
        (31, 17, 26, 2, 347),
        (35, 18, 29, 3, 348),
        (39, 19, 28, 2, 349),
        (43, 21, 23, 2, 350),
    ]
    tendril_mask: set[tuple[int, int]] = set()
    for fx_c, fy_c, flen, fw, fsd in front_curtains:
        tendril_mask.update(_hang_moss_curtain(base, fx_c, fy_c, flen, fw, layer="front", seed=fsd))

    # 6. 8-Frame animation: 3 eerie pale-cyan/emerald swamp wisps pulsing & drifting
    n_frames = 8
    wisps = [
        (10.0, 35.0, 1.4, 2.0, 0),
        (33.5, 40.0, 1.5, 1.8, 3),
        (26.5, 22.0, 1.2, 1.6, 5),
    ]
    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        for wx0, wy0, drx, dry, p_off in wisps:
            step = (f + p_off) % n_frames
            ang = 2.0 * math.pi * (step / float(n_frames))
            wx = int(round(wx0 + math.sin(ang) * drx))
            wy = int(round(wy0 + math.cos(ang) * dry))
            bright_pulse = step in (1, 2, 5, 6)
            peak_pulse = step in (2, 6)

            for dy_g in range(-3, 4):
                for dx_g in range(-3, 4):
                    gx, gy = wx + dx_g, wy + dy_g
                    d2 = dx_g * dx_g + dy_g * dy_g
                    if 2 <= d2 <= 9 and (gx, gy) in tendril_mask:
                        cv.px(gx, gy, rc("teal", 4 if d2 <= 5 else 3))

            for dx_h, dy_h in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                cv.px(wx + dx_h, wy + dy_h, rc("glass", 5) if bright_pulse else rc("teal", 4))
            if peak_pulse:
                for dx_d, dy_d in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
                    cv.px(wx + dx_d, wy + dy_d, rc("teal", 3))
                cv.px(wx, wy - 2, rc("teal", 4))
            cv.px(wx, wy, rc("white", 6) if bright_pulse else rc("glass", 6))
            trail_y = wy + (2 if math.sin(ang) >= 0 else 1)
            cv.px(wx - (1 if math.cos(ang) > 0 else 0), trail_y, rc("teal", 5 if bright_pulse else 3))

        frames.append(cv)

    save_png_kit("bd-v5-tree-swamp-willow", frames, rep_frame=2)


# ==============================================================================
# 4. bd-v5-tree-mana-ancient (4x4 = 64x64px, 12f)
#    Witch & Mercenary Primordial Mana Great-Tree + Breathing Sap Veins & Spores
# ==============================================================================


def build_mana_ancient() -> None:
    """`bd-v5-tree-mana-ancient` (`4x4` = `64x64`px, `12f`)."""
    base = Canvas(64, 64)

    # 1. Monumental grounded shadow & mossy sanctuary root stones
    draw_ground_shadow(
        base, 32.0, 58.2, 20.5, 4.4, outer=rc("pavement", 1), inner=rc("ink", 0)
    )
    for sx, sy, sw, sh in ((15, 56, 4, 3), (45, 56, 4, 3), (26, 59, 3, 2), (37, 59, 3, 2)):
        for yy in range(sy, sy + sh):
            for xx in range(sx, sx + sw):
                base.px(xx, yy, rc("ibushi", 4 if (xx == sx or yy == sy) else 2))
        base.px(sx + 1, sy, rc("moss", 3))

    # 2. Unified colossal gnarled trunk, sweeping buttresses & 3 ancient boughs
    mana_wood = rasterize_wood_network(
        64,
        64,
        [
            [(26.0, 44.0, 3.8), (20.8, 52.5, 3.0), (16.8, 58.5, 1.5)],
            [(38.0, 44.0, 3.8), (43.2, 52.5, 3.0), (47.2, 58.5, 1.5)],
            [(28.0, 33.0, 3.6), (19.0, 26.5, 2.8), (10.5, 22.0, 1.8)],
            [(36.0, 33.0, 3.6), (45.0, 26.5, 2.8), (53.5, 22.0, 1.8)],
            [(32.0, 30.0, 3.4), (31.5, 21.0, 2.5)],
            [(31.8, 59.0, 7.6), (31.5, 50.0, 6.8), (32.0, 40.0, 6.2), (31.8, 30.0, 5.6)],
            [(28.5, 51.0, 2.8), (24.5, 59.5, 1.5)],
            [(35.5, 51.0, 2.8), (39.5, 59.5, 1.5)],
        ],
    )
    trunk_mask = set(mana_wood.keys())
    for (x, y), (shade, _rad) in mana_wood.items():
        is_edge = any(
            (x + dx, y + dy) not in mana_wood for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            base.px(x, y, rc("darkwood", 0))
            continue
        furrow = hash2d(x, y // 3, 413)
        if shade < -0.38:
            c = rc("ibushi", 4) if (furrow % 4 == 0) else rc("wood", 4 if (furrow & 1) else 5)
        elif shade < 0.0:
            c = rc("wood", 3) if (furrow % 3 != 0) else rc("ibushi", 3)
        elif shade < 0.38:
            c = rc("darkwood", 4 if (furrow & 1) else 3)
        elif shade < 0.68:
            c = rc("darkwood", 2)
        else:
            c = rc("darkwood", 1)
        base.px(x, y, c)

    # Small glowing mana-crystal sprouts at root hollows
    for cx_m, cy_m in ((19, 58), (29, 59), (42, 58)):
        base.px(cx_m, cy_m, rc("teal", 3))
        base.px(cx_m, cy_m - 1, rc("glass", 5))
        base.px(cx_m + 1, cy_m, rc("teal", 2))

    # 3. Split trunk with glowing turquoise-azure mana-sap veins
    vein_paths = [
        [
            (31, 58), (31, 57), (30, 56), (30, 55), (31, 54), (31, 53), (32, 52),
            (32, 51), (32, 50), (31, 49), (31, 48), (30, 47), (30, 46), (31, 45),
            (31, 44), (32, 43), (32, 42), (32, 41), (31, 40), (31, 39), (31, 38),
            (32, 37), (32, 36), (32, 35), (32, 34), (31, 33), (31, 32),
        ],
        [
            (25, 58), (26, 57), (26, 56), (27, 55), (27, 54), (28, 53), (28, 52),
            (29, 51), (30, 46), (29, 44), (28, 43), (28, 42), (27, 41), (27, 40),
            (26, 39), (26, 38), (25, 37), (25, 36), (24, 35), (23, 34), (22, 33),
        ],
        [
            (38, 58), (37, 57), (37, 56), (36, 55), (36, 54), (35, 53), (34, 52),
            (33, 51), (32, 43), (34, 42), (35, 41), (35, 40), (36, 39), (36, 38),
            (37, 37), (37, 36), (38, 35), (39, 34), (40, 33), (41, 32),
        ],
    ]
    vein_pixels: list[tuple[int, int, bool]] = []
    vein_set: set[tuple[int, int]] = set()
    for path_i, vpath in enumerate(vein_paths):
        for vx, vy in vpath:
            is_wide = path_i == 0 and 38 <= vy <= 53 and (vy % 3 != 0)
            vein_pixels.append((vx, vy, True))
            vein_set.add((vx, vy))
            if is_wide:
                vein_pixels.append((vx + 1, vy, False))
                vein_set.add((vx + 1, vy))

    for vx, vy in vein_set:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = vx + dx, vy + dy
            if (nx, ny) not in vein_set and (nx, ny) in trunk_mask:
                base.px(nx, ny, rc("darkwood", 1 if dx < 0 else 0))

    # 4. Broad Multi-Tiered Lush Spirit Canopy (`x=2..61, y=2..38`)
    pal_emerald_shade = [
        rc("green", 0),
        rc("green", 2),
        rc("green", 3),
        rc("teal", 4),
        rc("green", 5),
    ]
    pal_lush_spirit = [
        rc("teal", 1),
        rc("green", 2),
        rc("teal", 3),
        rc("green", 4),
        rc("teal", 5),
    ]
    pal_azure_spirit = [
        rc("teal", 1),
        rc("teal", 3),
        rc("green", 4),
        rc("teal", 5),
        rc("glass", 6),
    ]

    tier_low = [
        (10.0, 29.5, 7.6, 5.8, pal_emerald_shade, 431),
        (53.5, 30.0, 7.6, 5.8, pal_emerald_shade, 432),
        (18.5, 31.0, 7.0, 5.2, pal_lush_spirit, 433),
        (45.0, 31.5, 7.0, 5.2, pal_emerald_shade, 434),
        (32.0, 30.0, 7.4, 4.6, pal_emerald_shade, 435),
    ]
    for cx, cy, rx, ry, pal, sd in tier_low:
        sculpt_tufted_lobe(
            base,
            cx,
            cy,
            rx,
            ry,
            palette_steps=pal,
            contour_lit=rc("teal", 0),
            contour_shade=rc("green", 0),
            cast_shadow_color=rc("green", 0),
            seed=sd,
            teeth=10,
            jagged=0.20,
        )

    tier_mid = [
        (9.5, 21.0, 7.4, 5.8, pal_lush_spirit, 441),
        (54.0, 21.5, 7.4, 5.8, pal_emerald_shade, 442),
        (18.5, 22.0, 8.2, 6.2, pal_lush_spirit, 443),
        (45.0, 22.5, 8.2, 6.0, pal_lush_spirit, 444),
        (32.0, 22.5, 9.0, 6.2, pal_lush_spirit, 445),
        (24.5, 19.0, 7.8, 5.8, pal_azure_spirit, 446),
        (39.5, 19.5, 7.8, 5.8, pal_lush_spirit, 447),
    ]
    for cx, cy, rx, ry, pal, sd in tier_mid:
        sculpt_tufted_lobe(
            base,
            cx,
            cy,
            rx,
            ry,
            palette_steps=pal,
            contour_lit=rc("teal", 0),
            contour_shade=rc("green", 0),
            cast_shadow_color=rc("green", 0),
            seed=sd,
            teeth=10,
            jagged=0.21,
        )

    tier_high = [
        (16.5, 13.0, 7.2, 5.6, pal_azure_spirit, 451),
        (47.0, 13.5, 7.2, 5.6, pal_lush_spirit, 452),
        (25.0, 11.5, 8.2, 6.0, pal_azure_spirit, 453),
        (39.0, 12.0, 8.0, 5.8, pal_lush_spirit, 454),
        (32.0, 8.5, 8.8, 6.0, pal_azure_spirit, 455),
        (24.5, 7.5, 6.4, 4.8, pal_azure_spirit, 456),
    ]
    for cx, cy, rx, ry, pal, sd in tier_high:
        sculpt_tufted_lobe(
            base,
            cx,
            cy,
            rx,
            ry,
            palette_steps=pal,
            contour_lit=rc("teal", 1),
            contour_shade=rc("green", 0),
            cast_shadow_color=rc("green", 0),
            seed=sd,
            teeth=10,
            jagged=0.21,
        )

    for vx, vy, is_core in vein_pixels:
        if vy >= 33:
            base.px(vx, vy, rc("teal", 4 if is_core else 3))

    # 5. 12-Frame animation: breathing sap-vein luminescence & rising starlight spore motes
    n_frames = 12
    spirit_nodes = [
        (13, 18, 0), (22, 9, 2), (32, 6, 4), (43, 12, 6),
        (17, 26, 8), (48, 25, 10), (31, 20, 3),
    ]
    spore_tracks = [
        (8.0, 44.0, 16.0, 1.6, 0),
        (16.0, 50.0, 15.0, 1.4, 2),
        (47.0, 49.0, 15.0, 1.5, 4),
        (56.0, 42.0, 16.0, 1.6, 6),
        (12.0, 14.0, 10.0, 1.3, 8),
        (51.0, 14.0, 10.0, 1.3, 10),
        (33.0, 47.0, 12.0, 1.2, 5),
    ]

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / float(n_frames))

        for vx, vy, is_core in vein_pixels:
            if vy < 33:
                continue
            wave = 0.5 + 0.5 * math.sin(phase - (58 - vy) * 0.24)
            if not is_core:
                wave *= 0.82
            if wave > 0.86:
                c = rc("white", 6)
            elif wave > 0.68:
                c = rc("glass", 6)
            elif wave > 0.46:
                c = rc("glass", 5)
            elif wave > 0.25:
                c = rc("teal", 4)
            else:
                c = rc("teal", 3)
            cv.px(vx, vy, c)

            if is_core and wave > 0.78:
                for dx in (-1, 1):
                    if (vx + dx, vy) not in vein_set and (vx + dx, vy) in trunk_mask:
                        cv.px(vx + dx, vy, rc("teal", 2))

        for nx, ny, n_off in spirit_nodes:
            b_val = 0.5 + 0.5 * math.sin(2.0 * math.pi * ((f + n_off) % n_frames) / float(n_frames))
            if b_val > 0.78:
                cv.px(nx, ny, rc("glass", 6))
                cv.px(nx + 1, ny, rc("teal", 5))
                cv.px(nx, ny + 1, rc("glass", 5))
            elif b_val > 0.40:
                cv.px(nx, ny, rc("glass", 5))
                cv.px(nx + 1, ny, rc("teal", 4))
            else:
                cv.px(nx, ny, rc("teal", 4))

        for sx0, sy0, rise, amp, s_off in spore_tracks:
            step = (f + s_off) % n_frames
            prog = step / float(n_frames)
            sx = int(round(sx0 + math.sin(2.0 * math.pi * prog) * amp))
            sy = int(round(sy0 - prog * rise))
            if step in (3, 4, 8):
                draw_sparkle(cv, sx, sy, 2, core=rc("white", 6), arm=rc("teal", 4))
            elif step in (0, 11):
                cv.px(sx, sy, rc("teal", 4))
            else:
                cv.px(sx, sy, rc("glass", 6 if step % 2 == 0 else 5))

        frames.append(cv)

    save_png_kit("bd-v5-tree-mana-ancient", frames, rep_frame=2)


# ==============================================================================
# 5. bd-v5-gallows-tree-dark (3x4 = 48x64px, 8f)
#    Battlefield / mireland Lightning-Scarred Dead Oak + Ropes, Cloth & Perched Crow
# ==============================================================================


def _draw_perched_crow(cv: Canvas, px: int, py: int, pose: int) -> None:
    """Draw a crisp black-feathered crow perched on upper branch `(px, py)` (feet at `py`)."""
    cv.px(px, py, rc("kuro", 1))
    cv.px(px + 2, py, rc("kuro", 1))

    body_pixels = [
        (0, -2, rc("kuro", 2)), (1, -2, rc("kawara", 2)), (2, -2, rc("kuro", 1)), (3, -2, rc("kuro", 0)),
        (-1, -1, rc("kuro", 1)), (0, -1, rc("kuro", 2)), (1, -1, rc("kuro", 1)), (2, -1, rc("kuro", 0)), (3, -1, rc("kuro", 0)),
        (0, -3, rc("kuro", 3)), (1, -3, rc("kawara", 2)), (2, -3, rc("kuro", 1)),
    ]
    for dx, dy, col in body_pixels:
        cv.px(px + dx, py + dy, col)

    ty_off = -1 if pose == 3 else 0
    cv.px(px + 4, py - 1 + ty_off, rc("kuro", 1))
    cv.px(px + 5, py + ty_off, rc("kuro", 0))
    cv.px(px + 4, py + ty_off, rc("kuro", 0))

    if pose == 2:
        cv.px(px - 1, py - 3, rc("kuro", 2))
        cv.px(px - 2, py - 3, rc("kuro", 1))
        cv.px(px - 1, py - 2, rc("kuro", 0))
        cv.px(px - 2, py - 2, rc("yellow", 4))
        cv.px(px - 3, py - 2, rc("yellow", 3))
    else:
        hy = py - 4
        hx = px - 1
        cv.px(hx, hy, rc("kuro", 2))
        cv.px(hx + 1, hy, rc("kuro", 1))
        cv.px(hx, hy - 1, rc("kuro", 3))
        cv.px(hx + 1, hy - 1, rc("kuro", 1))
        if pose in (0, 3):
            cv.px(hx, hy, rc("yellow", 4))
        cv.px(hx - 1, hy, rc("yellow", 4))
        cv.px(hx - 2, hy + (0 if pose != 3 else -1), rc("yellow", 3))
        if pose == 3:
            cv.px(hx - 1, hy + 1, rc("yellow", 2))


def build_gallows_tree_dark() -> None:
    """`bd-v5-gallows-tree-dark` (`3x4` = `48x64`px, `8f`)."""
    base = Canvas(48, 64)

    # 1. Stark battlefield shadow, cracked stones & dry weeds at roots
    draw_ground_shadow(
        base, 24.0, 58.2, 13.5, 3.8, outer=rc("pavement", 0), inner=rc("ink", 0)
    )
    for sx, sy in ((29, 58), (30, 58), (29, 59), (30, 59), (31, 59)):
        base.px(sx, sy, rc("stone", 3 if sy == 58 else 1))
    base.px(28, 59, rc("flagstone", 2))
    for wx, wy in ((13, 58), (14, 57), (21, 60), (32, 58), (33, 57), (34, 59)):
        base.px(wx, wy, rc("straw", 2))
        base.px(wx, wy - 1, rc("straw", 3))

    # 2. Unified gnarled leafless dead oak trunk, claw roots & jagged dead branches
    oak_wood = rasterize_wood_network(
        48,
        64,
        [
            [(22.0, 49.0, 2.5), (18.5, 55.0, 1.9), (14.5, 59.0, 1.0)],
            [(26.5, 49.0, 2.5), (30.0, 55.0, 1.9), (34.0, 59.0, 1.0)],
            [(23.0, 28.5, 2.5), (16.5, 25.5, 2.1), (10.5, 25.5, 1.7), (5.5, 27.5, 1.1), (3.5, 30.0, 0.7)],
            [(15.0, 25.0, 1.5), (11.5, 18.5, 1.1), (8.0, 13.5, 0.7)],
            [(11.5, 18.5, 1.0), (6.0, 17.5, 0.7)],
            [(19.5, 20.0, 1.5), (15.5, 12.0, 1.1), (13.0, 5.5, 0.7)],
            [(21.5, 12.0, 1.2), (24.5, 5.0, 0.8), (26.0, 3.0, 0.6)],
            [(25.0, 27.5, 2.4), (31.0, 25.0, 1.9), (37.0, 25.5, 1.5), (42.0, 28.0, 1.0), (44.0, 31.0, 0.7)],
            [(23.8, 21.0, 1.9), (29.5, 16.0, 1.5), (35.5, 14.5, 1.2), (41.0, 13.0, 0.9), (43.5, 10.0, 0.6)],
            [(29.5, 16.0, 1.2), (31.5, 9.5, 0.9), (34.5, 5.0, 0.6)],
            [(37.5, 26.0, 1.1), (40.5, 21.5, 0.7)],
            [(24.2, 58.5, 4.3), (23.5, 49.0, 3.9), (24.5, 38.0, 3.5), (23.8, 27.0, 3.0), (22.5, 16.0, 2.0), (20.5, 8.0, 1.0)],
            [(24.0, 52.0, 2.0), (23.0, 59.5, 1.1)],
        ],
    )
    oak_mask = set(oak_wood.keys())
    for (x, y), (shade, rad) in oak_wood.items():
        if rad <= 0.85:
            base.px(x, y, rc("stone", 2 if shade < 0 else 0))
            continue
        is_edge = any(
            (x + dx, y + dy) not in oak_wood for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            base.px(x, y, rc("stone", 1 if shade < -0.25 else 0) if rad < 2.2 else rc("darkwood", 0))
            continue
        gh = hash2d(x, y // 2, 514)
        if shade < -0.35:
            c = rc("stone", 4 if (gh % 3 == 0) else 3)
        elif shade < 0.08:
            c = rc("wood", 3) if (gh & 1) else rc("stone", 2)
        elif shade < 0.48:
            c = rc("wood", 2) if (gh % 3 != 0) else rc("darkwood", 2)
        else:
            c = rc("darkwood", 1)
        base.px(x, y, c)

    # 3. Jagged pale-bleached & scorched LIGHTNING SCAR splitting down the trunk (y=15..48)
    scar_pts = [
        (22, 15), (22, 16), (23, 17), (23, 18), (23, 19), (24, 20), (24, 21),
        (23, 22), (23, 23), (23, 24), (24, 25), (24, 26), (24, 27), (25, 28),
        (25, 29), (24, 30), (24, 31), (24, 32), (23, 33), (23, 34), (24, 35),
        (24, 36), (25, 37), (25, 38), (24, 39), (24, 40), (23, 41), (23, 42),
        (23, 43), (24, 44), (24, 45), (24, 46), (23, 47), (23, 48),
    ]
    for sx, sy in scar_pts:
        if (sx, sy) in oak_mask:
            base.px(sx, sy, rc("cream", 4 if (sy % 3 != 0) else 3))
            if (sx - 1, sy) in oak_mask:
                base.px(sx - 1, sy, rc("kuro", 1))
            if (sx + 1, sy) in oak_mask:
                base.px(sx + 1, sy, rc("darkwood", 0))

    # Bleached skull nestled against the left root hollow (x=16..19, y=56..59)
    skull_px = [
        (17, 56, rc("cream", 5)), (18, 56, rc("cream", 4)),
        (16, 57, rc("cream", 5)), (17, 57, rc("stone", 0)), (18, 57, rc("cream", 4)), (19, 57, rc("stone", 0)),
        (16, 58, rc("cream", 3)), (17, 58, rc("cream", 4)), (18, 58, rc("cream", 3)), (19, 58, rc("stone", 2)),
        (17, 59, rc("stone", 1)), (18, 59, rc("stone", 1)),
    ]
    for kx, ky, kc in skull_px:
        base.px(kx, ky, kc)

    # Static hemp rope bindings & snagged crimson cloth knot
    for by_wrap in (24, 25, 26):
        base.px(11, by_wrap, rc("straw", 4 if by_wrap == 24 else 3))
        base.px(12, by_wrap, rc("straw", 2))
        base.px(36, by_wrap, rc("straw", 4 if by_wrap == 24 else 3))
        base.px(37, by_wrap, rc("straw", 2))
    base.px(28, 24, rc("maple", 4))
    base.px(29, 24, rc("maple", 2))
    base.px(28, 25, rc("maple", 3))
    # Crisp bleached-oak top ridge under perched crow feet (x=34..38, y=14)
    for px_b in range(34, 39):
        base.px(px_b, 14, rc("stone", 4 if px_b < 37 else 3))

    # 4. 8-Frame animation: swaying frayed hemp ropes, tattered crimson cloth & bobbing crow
    n_frames = 8
    crow_poses = [0, 0, 1, 2, 2, 1, 3, 0]
    frames: list[Canvas] = []

    for f in range(n_frames):
        cv = base.clone()
        ang = 2.0 * math.pi * (f / float(n_frames))
        wind = math.sin(ang)

        # A. Rope 1: Left frayed hemp gallows loop (anchor x=11, y=27..41)
        for dy in range(1, 15):
            t = dy / 14.0
            rx = 11 + int(round(wind * 1.45 * (t ** 1.25)))
            ry = 26 + dy
            if dy < 10:
                cv.px(rx, ry, rc("straw", 4 if (dy % 2 == 1) else 3))
                if dy in (8, 9):
                    cv.px(rx + 1, ry, rc("straw", 2))
            elif dy < 13:
                cv.px(rx - 1, ry, rc("straw", 3))
                cv.px(rx + 1, ry, rc("straw", 2))
            else:
                cv.px(rx, ry, rc("straw", 3))
                if dy == 14:
                    cv.px(rx + (1 if wind >= 0 else -1), ry, rc("straw", 1))

        # B. Rope 2: Right snapped/frayed hemp rope (anchor x=36, y=27..36)
        wind2 = math.sin(ang - 0.7)
        for dy in range(1, 10):
            t = dy / 9.0
            rx2 = 36 + int(round(wind2 * 1.35 * (t ** 1.3)))
            ry2 = 26 + dy
            if dy < 8:
                cv.px(rx2, ry2, rc("straw", 3 if (dy & 1) else 2))
            else:
                cv.px(rx2, ry2, rc("straw", 4))
                if dy == 9:
                    cv.px(rx2 + 1, ry2, rc("straw", 2))

        # C. Tattered crimson cloth strip fluttering from x=28, y=26..36
        for dy in range(1, 11):
            t = dy / 10.0
            flutter = math.sin(ang - dy * 0.45) * (1.8 * (t ** 1.15))
            cx_c = 28 + int(round(flutter))
            cy_c = 25 + dy
            if dy < 7:
                cv.px(cx_c, cy_c, rc("maple", 4 if (dy % 3 != 0) else 5))
                cv.px(cx_c + 1, cy_c, rc("maple", 2 if dy > 2 else 1))
            elif dy < 9:
                cv.px(cx_c, cy_c, rc("maple", 3))
                if dy == 7:
                    cv.px(cx_c + 2, cy_c, rc("maple", 2))
            else:
                cv.px(cx_c + (1 if flutter > 0 else 0), cy_c, rc("maple", 2))

        # D. Perched black-feathered crow on upper-right limb (`x=35, y=14`)
        _draw_perched_crow(cv, 35, 14, crow_poses[f])

        frames.append(cv)

    save_png_kit("bd-v5-gallows-tree-dark", frames, rep_frame=2)


def build_all() -> None:
    build_northern_pine()
    build_autumn_birch()
    build_swamp_willow()
    build_mana_ancient()
    build_gallows_tree_dark()


if __name__ == "__main__":
    build_all()
