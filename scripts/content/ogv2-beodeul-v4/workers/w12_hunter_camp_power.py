#!/usr/bin/env python3
"""Worker W12 — Pack H (『괴물 사냥꾼 연대기』 Place of Power, Contract Board, Alchemy Camp, Dual Swords & Herbalist Rack).

Generates 5 Carbon Medium 1-Pass sprites for `beodeul-ogv2-v4`, strictly locked to
`harness/object-gen-v2/palettes/fable-city.json` (`pv=0, av=0, #000000=0px`):
  1. `bd-v4-place-of-power`         (2x3 = 32x48px, 12f, rep_frame=2)
  2. `bd-v4-notice-board-contracts` (2x2 = 32x32px,  8f, rep_frame=2, ZERO text)
  3. `bd-v4-hunter-camp-alchemy`   (3x2 = 48x32px,  8f, rep_frame=2)
  4. `bd-v4-swords-rack-silver`     (2x2 = 32x32px, 12f, rep_frame=2)
  5. `bd-v4-herbalist-drying`       (2x2 = 32x32px,  1f, rep_frame=0)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

WORKERS_DIR = Path(__file__).resolve().parent
if str(WORKERS_DIR) not in sys.path:
    sys.path.insert(0, str(WORKERS_DIR))

from ogv2_craft import (  # noqa: E402
    TRANSPARENT,
    Canvas,
    Color,
    draw_ground_shadow,
    draw_sparkle,
    hash2d,
    rc,
    save_png_kit,
)


# ==============================================================================
# 1. bd-v4-place-of-power (2x3 = 32x48px, 12 frames, land)
# ==============================================================================


def _sculpt_cairn_boulder(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    ramp: str = "flagstone",
    seed: int = 11,
    moss_top: bool = True,
) -> None:
    """Sculpt a rough-hewn 3/4 cairn stone block with sunlit top plane, chipped face & moss."""
    xa, xb = min(x0, x1), max(x0, x1)
    ya, yb = min(y0, y1), max(y0, y1)
    w = xb - xa + 1
    h = yb - ya + 1
    top_h = max(2, h // 3)
    for y in range(ya, yb + 1):
        dy = y - ya
        for x in range(xa, xb + 1):
            dx = x - xa
            # Rounded / chipped corners
            if (dy == 0 or dy == h - 1) and (dx == 0 or dx == w - 1):
                continue
            # Outer material-native contour
            is_left = dx == 0 or (dy in (0, h - 1) and dx == 1)
            is_right = dx == w - 1 or (dy in (0, h - 1) and dx == w - 2)
            is_top = dy == 0
            is_bot = dy == h - 1
            if is_bot or is_right:
                cv.px(x, y, rc(ramp, 0))
                continue
            if is_top or is_left:
                cv.px(x, y, rc(ramp, 1))
                continue

            ph = hash2d(x, y, seed)
            if dy <= top_h:
                # Bright 3/4 horizontal top facet
                idx = 4 + (1 if (dx < w * 2 // 3 and (ph & 3) != 0) else 0)
                if dy == top_h and 1 < dx < w - 2:
                    idx = 5  # Crisp front-lip catchlight
            elif dx >= w - 2:
                # Shaded right vertical cheek
                idx = 1 + (1 if (ph & 5) == 0 else 0)
            else:
                # Textured front face
                idx = 2 + (1 if dx < w // 2 else 0) + (1 if (ph & 7) == 0 else 0)
                if (ph & 11) == 1:
                    idx -= 1
            cv.px(x, y, rc(ramp, idx))

    if moss_top:
        for x in range(xa + 1, xb):
            mh = hash2d(x, ya, seed + 29)
            if (mh % 3) != 0:
                cv.px(x, ya + 1, rc("moss", 2 + (mh % 3)))
                if (mh & 3) == 0 and ya + 2 < yb:
                    cv.px(x, ya + 2, rc("moss", 1 + (mh % 2)))


def build_place_of_power() -> None:
    """Iconic monster_hunter Place of Power monolith (32x48px, 12 frames)."""
    w, h, n_frames = 32, 48, 12
    base = Canvas(w, h)

    # 1. Grounded contact shadow & dark mossy earth fringe
    draw_ground_shadow(base, 15.8, 44.0, 13.6, 3.2, outer=rc("pavement", 1), inner=rc("ink", 0))
    for tx, ty, m_idx in (
        (3, 44, 1), (4, 45, 2), (6, 46, 1), (25, 45, 1), (27, 44, 2),
        (10, 46, 2), (11, 46, 3), (20, 46, 1), (21, 46, 2),
    ):
        base.px(tx, ty, rc("moss", m_idx))

    # 2. Stepped mossy cairn base (back shoulder boulders -> mid collar -> front stepped stones)
    _sculpt_cairn_boulder(base, 3, 39, 9, 44, ramp="flagstone", seed=101, moss_top=True)
    _sculpt_cairn_boulder(base, 22, 39, 28, 44, ramp="stone", seed=107, moss_top=True)
    _sculpt_cairn_boulder(base, 5, 35, 11, 40, ramp="stone", seed=113, moss_top=True)
    _sculpt_cairn_boulder(base, 20, 35, 26, 40, ramp="flagstone", seed=127, moss_top=True)

    # Towering tapered rough-hewn granite menhir (y=3..39)
    # Row-by-row organic profile (left_x, right_x) for gritty chiseled silhouette
    menhir_bounds: dict[int, tuple[int, int]] = {
        3: (13, 17),
        4: (11, 19),
        5: (10, 20),
        6: (10, 21),
        7: (9, 21),
        8: (9, 22),
        9: (9, 22),
        10: (8, 22),
        11: (8, 23),
        12: (8, 23),
        13: (8, 23),
        14: (8, 23),
        15: (8, 23),
        16: (8, 23),
        17: (9, 23),  # Weathered notch on left edge
        18: (8, 23),
        19: (8, 24),
        20: (8, 24),
        21: (8, 24),
        22: (8, 23),  # Chipped notch on right flank
        23: (8, 24),
        24: (7, 24),
        25: (7, 24),
        26: (7, 24),
        27: (7, 24),
        28: (7, 24),
        29: (7, 24),
        30: (7, 24),
        31: (7, 25),
        32: (7, 25),
        33: (7, 25),
        34: (7, 25),
        35: (7, 25),
        36: (7, 25),
        37: (7, 25),
        38: (8, 24),
    }

    # Oblong pierced window aperture bounds (y=13..26, x=12..19)
    aperture_bounds: dict[int, tuple[int, int]] = {
        13: (14, 17),
        14: (13, 18),
        15: (12, 19),
        16: (12, 19),
        17: (12, 19),
        18: (12, 19),
        19: (12, 19),
        20: (12, 19),
        21: (12, 19),
        22: (12, 19),
        23: (12, 19),
        24: (12, 19),
        25: (12, 19),
        26: (13, 18),
    }

    for y, (lx, rx) in menhir_bounds.items():
        prev_bounds = menhir_bounds.get(y - 1)
        next_bounds = menhir_bounds.get(y + 1)
        right_flank_start = rx - 2 if y >= 8 else rx - 1
        for x in range(lx, rx + 1):
            # Skip interior of window aperture (handled separately with 3D reveal)
            if y in aperture_bounds:
                ax0, ax1 = aperture_bounds[y]
                if ax0 <= x <= ax1:
                    continue

            # Check outer contour of menhir
            exposed_top = prev_bounds is None or x < prev_bounds[0] or x > prev_bounds[1]
            exposed_bot = next_bounds is None or x < next_bounds[0] or x > next_bounds[1]
            if x == rx or exposed_bot:
                base.px(x, y, rc("ibushi", 0))
                continue
            if x == lx or exposed_top:
                # Top-left sunlit crown edge uses softer dark stone contour
                c_edge = rc("ibushi", 1) if (y <= 10 and x <= 16) else rc("ibushi", 0)
                base.px(x, y, c_edge)
                continue

            gh = hash2d(x, y, 211)
            bh = hash2d(x // 3, y // 4, 223)

            # 3/4 sloped top crown facet (y=4..7)
            if y <= 6 and x < right_flank_start:
                c_ramp = "stone" if (gh & 3) == 0 else "ibushi"
                idx = 6 if (y <= 5 or x <= 15) else 5
                base.px(x, y, rc(c_ramp, idx))
                continue
            if y == 7 and x < right_flank_start:
                # Crisp front-top ridge bevel of monolith
                base.px(x, y, rc("ibushi", 6 if x <= 16 else 5))
                continue

            # Shaded 3/4 right flank (granite thickness)
            if x >= right_flank_start:
                if x == right_flank_start:
                    # Crease ridge separating front face and right flank
                    r_name = "kawara" if (gh & 3) == 0 else "ibushi"
                    base.px(x, y, rc(r_name, 2 + (1 if y < 16 else 0)))
                else:
                    r_name = "kawara" if (bh % 3 == 0) else "ibushi"
                    base.px(x, y, rc(r_name, 1 + (1 if (gh & 7) == 0 else 0)))
                continue

            # Crisp sunlit left bevel (2px wide inside left contour)
            if x <= lx + 2:
                r_name = "stone" if (gh & 3) == 0 else "ibushi"
                idx = 5 + (1 if (x == lx + 1 and y < 28 and (gh & 3) != 0) else 0)
                base.px(x, y, rc(r_name, idx))
                continue

            # Broad weathered granite front face (interleaved ibushi / stone / kawara)
            if (bh % 4) == 0:
                r_name = "stone"
                idx = 4 if x < 16 else 3
            elif (bh % 4) == 1:
                r_name = "kawara"
                idx = 4 if x < 15 else 3
            else:
                r_name = "ibushi"
                idx = 4 + (1 if (x < 15 and y < 15) else 0) - (1 if x >= 18 else 0)

            if (gh & 11) == 0:
                idx += 1
            elif (gh & 13) == 1:
                idx -= 1
            base.px(x, y, rc(r_name, idx))

    # Sculpt weathered granite cracks & ancient carved channels on front face
    for cx, cy, col in (
        # Upper-left diagonal fissure
        (10, 9, rc("ibushi", 2)), (11, 10, rc("ibushi", 1)), (12, 10, rc("stone", 2)),
        (13, 11, rc("ibushi", 2)), (11, 11, rc("ibushi", 5)),
        # Mid-right fracture beside window
        (20, 17, rc("ibushi", 1)), (21, 18, rc("ibushi", 1)), (20, 18, rc("ibushi", 5)),
        # Lower monolith weathered cracks
        (9, 29, rc("ibushi", 1)), (10, 30, rc("ibushi", 2)), (11, 30, rc("ibushi", 1)),
        (10, 31, rc("ibushi", 5)),
        (19, 31, rc("ibushi", 1)), (20, 32, rc("ibushi", 1)), (18, 32, rc("stone", 2)),
        # Recessed ritual rune channel below window (static carved stone)
        (15, 28, rc("ibushi", 2)), (16, 28, rc("ibushi", 1)),
        (15, 29, rc("ibushi", 2)), (16, 29, rc("ibushi", 1)),
        (14, 30, rc("ibushi", 2)), (17, 30, rc("ibushi", 1)),
        (15, 31, rc("ibushi", 2)), (16, 31, rc("ibushi", 1)),
        (15, 32, rc("ibushi", 2)), (16, 32, rc("ibushi", 1)),
    ):
        base.px(cx, cy, col)

    # Creeping mountain moss & lichen on monolith shoulders and lower skirt
    for mx, my, m_i in (
        (11, 5, 3), (12, 5, 4), (10, 7, 2),
        (9, 24, 3), (9, 25, 2), (10, 25, 3),
        (8, 33, 2), (9, 33, 3), (10, 34, 4), (9, 34, 2),
        (20, 33, 1), (21, 34, 2), (19, 34, 3),
    ):
        base.px(mx, my, rc("moss", m_i))

    # 3. Foreground stepped cairn boulders overlapping lower monolith skirt (y=36..46)
    _sculpt_cairn_boulder(base, 7, 39, 14, 45, ramp="stone", seed=139, moss_top=True)
    _sculpt_cairn_boulder(base, 18, 39, 24, 45, ramp="flagstone", seed=149, moss_top=True)
    # Central ritual threshold slab with carved notch
    _sculpt_cairn_boulder(base, 12, 40, 19, 46, ramp="flagstone", seed=163, moss_top=False)
    base.hline(13, 18, 41, rc("stone", 5))
    base.px(13, 42, rc("moss", 3))
    base.px(18, 42, rc("moss", 2))

    # 4. Carve the 3D oblong window aperture static housing (x=12..19, y=13..26)
    for y, (ax0, ax1) in aperture_bounds.items():
        # Chamfered stone rim around aperture
        base.px(ax0 - 1, y, rc("ibushi", 1 if y < 20 else 2))
        base.px(ax1 + 1, y, rc("ibushi", 2 if y > 15 else 1))
        for x in range(ax0, ax1 + 1):
            if y == 13:
                base.px(x, y, rc("ibushi", 0))
            elif y == 26:
                # 3/4 horizontal bottom sill of the window
                base.px(x, y, rc("stone", 4 if x <= 16 else 3))
            elif y == 25:
                base.px(x, y, rc("ibushi", 3 if x <= 16 else 2))
            elif x == ax0:
                # 3/4 inner left stone reveal wall (lit from right/inside)
                base.px(x, y, rc("ibushi", 2))
            elif x == ax1 and y in (14, 24):
                base.px(x, y, rc("ibushi", 1))
            else:
                # Deep sacred void inside the pierced opening
                base.px(x, y, rc("ink", 0))
    base.hline(14, 17, 12, rc("ibushi", 2))
    base.hline(13, 18, 27, rc("ibushi", 5))  # Sunlit outer lip beneath sill

    # Abstract triangular monster_hunter Sign rune coordinates inside aperture (flame_glyph/ward_glyph triangle — ZERO text!)
    # Hollow center kept dark (`ink[0]`/`rooftile[1]`) so the triangular Sign reads razor-sharp!
    rune_core_pts: list[tuple[int, int]] = [
        (15, 15), (16, 15),
        (14, 16), (17, 16),
        (14, 17), (17, 17),
        # (13, 18) intentionally open monster_hunter flame_glyph Sign break on left leg; right leg continues
        (18, 18),
        (13, 19), (14, 19), (18, 19),  # Inward flame_glyph rune hook at (14, 19)
        (13, 20), (18, 20),
        (13, 21), (18, 21),
        (13, 22), (14, 22), (15, 22), (16, 22), (17, 22), (18, 22),
    ]
    rune_inner_void: set[tuple[int, int]] = {
        (15, 16), (16, 16),
        (15, 17), (16, 17),
        (14, 18), (15, 18), (16, 18), (17, 18),
        (15, 19), (16, 19), (17, 19),
        (14, 20), (15, 20), (16, 20), (17, 20),
        (14, 21), (15, 21), (16, 21), (17, 21),
    }
    rune_halo_pts: list[tuple[int, int]] = [
        (15, 14), (16, 14),
        (13, 16), (18, 16),
        (13, 17), (18, 17),
        (13, 18),
        (13, 23), (14, 23), (15, 23), (16, 23), (17, 23), (18, 23),
    ]

    # 6 rising mana spark trajectories: (base_x, start_y, rise_px, sway_amp, phase_offset)
    spark_tracks = [
        (15.0, 21, 17, 1.4, 0.00),
        (17.0, 20, 16, 1.6, 0.17),
        (13.0, 22, 15, 1.8, 0.33),
        (16.0, 15, 13, 2.1, 0.50),
        (11.0, 25, 14, 1.2, 0.67),
        (20.0, 24, 14, 1.3, 0.83),
    ]

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        # Shift phase so rep_frame=2 is near bright upper-mid blaze
        angle = 2.0 * math.pi * ((f - 2) / n_frames)
        pulse = 0.5 + 0.5 * math.cos(angle)  # 1.0 at f=2, smooth 0..1..0 across 12f

        # 1) Warm amber aura inside the oblong window void (preserving hollow center of Sign!)
        aura_inner = rc("orange", 2 if pulse < 0.45 else 3)
        aura_outer = rc("rooftile", 1 if pulse < 0.4 else 2)
        for y in range(14, 25):
            ax0, ax1 = aperture_bounds[y]
            for x in range(ax0 + 1, ax1):
                if (x, y) in rune_inner_void:
                    cv.px(x, y, rc("rooftile", 1) if pulse > 0.72 else rc("ink", 0))
                elif (x, y) in {(13, 14), (18, 14), (13, 24), (18, 24)}:
                    cv.px(x, y, aura_outer)
                elif pulse > 0.55 and 15 <= y <= 23:
                    cv.px(x, y, rc("rooftile", 1))

        for hx, hy in rune_halo_pts:
            if pulse >= 0.72:
                cv.px(hx, hy, rc("orange", 3))
            elif pulse >= 0.35:
                cv.px(hx, hy, aura_inner)
            else:
                cv.px(hx, hy, rc("rooftile", 2))

        # 2) Blazing triangular monster_hunter Sign rune (pulsing amber-gold -> white-gold core)
        for rx, ry in rune_core_pts:
            is_apex_or_vertex = (rx, ry) in {(15, 15), (16, 15), (13, 22), (18, 22), (14, 19)}
            if pulse >= 0.82:
                col = rc("white", 6) if is_apex_or_vertex else rc("yellow", 5)
            elif pulse >= 0.52:
                col = rc("yellow", 5) if is_apex_or_vertex else rc("yellow", 4)
            elif pulse >= 0.25:
                col = rc("yellow", 4) if is_apex_or_vertex else rc("orange", 4)
            else:
                col = rc("orange", 4) if is_apex_or_vertex else rc("orange", 3)
            cv.px(rx, ry, col)

        # 3) Dynamic warm bounce-light on inner reveal, stone sill & lower carved channel
        sill_c1 = rc("orange", 4 if pulse > 0.6 else 3)
        sill_c2 = rc("rooftile", 5 if pulse > 0.6 else 4)
        for sx in range(13, 19):
            cv.px(sx, 25, sill_c1 if 14 <= sx <= 17 else rc("rooftile", 3))
            if pulse > 0.35:
                cv.px(sx, 26, sill_c2 if 14 <= sx <= 17 else rc("stone", 4))
        for ry in range(16, 24):
            cv.px(12, ry, rc("rooftile", 4 if pulse > 0.55 else 3))
            if pulse > 0.65:
                cv.px(19, ry, rc("rooftile", 3))

        # Subtle pulsing glow in the carved rune groove below window (y=28..32)
        if pulse > 0.40:
            groove_c = rc("orange", 4 if pulse > 0.78 else 3)
            groove_dim = rc("rooftile", 3 if pulse > 0.6 else 2)
            cv.px(15, 28, groove_c)
            cv.px(16, 29, groove_c)
            cv.px(14, 30, groove_dim)
            cv.px(17, 30, groove_dim)
            cv.px(15, 31, groove_dim)

        # 4) Rising golden mana sparks drifting upward across 12 frames
        for s_idx, (bx, sy0, rise_px, sway_amp, p_off) in enumerate(spark_tracks):
            prog = ((f / n_frames) + p_off) % 1.0
            sy = int(round(sy0 - prog * rise_px))
            sx = int(round(bx + math.sin(prog * 2.0 * math.pi + s_idx * 1.3) * sway_amp))
            if prog < 0.22:
                sc = rc("white", 6) if (s_idx % 2 == 0) else rc("yellow", 5)
            elif prog < 0.55:
                sc = rc("yellow", 4 if prog > 0.4 else 5)
            elif prog < 0.82:
                sc = rc("orange", 4)
            else:
                sc = rc("orange", 3)
            cv.px(sx, sy, sc)
            # Tiny trailing ember tail on fast mid-rise sparks
            if 0.15 < prog < 0.60 and (s_idx % 2 == 0):
                cv.px(sx, sy + 1, rc("orange", 3))

        frames.append(cv)

    save_png_kit("bd-v4-place-of-power", frames, rep_frame=2)


# ==============================================================================
# 2. bd-v4-notice-board-contracts (2x2 = 32x32px, 8 frames, ZERO text)
# ==============================================================================


def _draw_contract_sheet(
    cv: Canvas,
    x0: int,
    y0: int,
    w: int,
    h: int,
    *,
    lift: int = 0,
    curl_right: bool = True,
    ramp: str = "cream",
    base_idx: int = 5,
    seal_rel: tuple[int, int] | None = None,
    has_blot: bool = False,
    pin_color: Color | None = None,
) -> None:
    """Draw a single parchment contract notice with ZERO text (abstract horizontal strokes + wax seal)."""
    eff_h = max(3, h - (1 if lift >= 2 else 0))
    # 1px overlap separation shadow around left/bottom/right so overlapping sheets never merge
    for sy in range(y0, y0 + eff_h + 1):
        if x0 - 1 >= 8 and sy < y0 + eff_h:
            cv.px(x0 - 1, sy, rc("darkwood", 1))
        for sx in range(x0, x0 + w + 1):
            if sx == x0 + w or sy == y0 + eff_h:
                cv.px(sx, sy, rc("darkwood", 0 if lift > 0 else 1))
    if y0 - 1 >= 12:
        cv.hline(x0, x0 + w - 1, y0 - 1, rc("darkwood", 1))
    if lift > 0:
        # Deeper shadow gap under wind-lifted bottom edge
        cv.hline(x0 + 1, x0 + w - 1, y0 + h, rc("darkwood", 0))

    # Parchment body
    for dy in range(eff_h):
        py = y0 + dy
        shift_x = (1 if curl_right else -1) if (lift >= 2 and dy == eff_h - 1) else 0
        for dx in range(w):
            px = x0 + dx + shift_x
            idx = base_idx
            if dy == 0 or dx == 0:
                idx = min(6, base_idx + 1)
            elif dx == w - 1:
                idx = max(2, base_idx - 1)
            if lift > 0 and dy == eff_h - 1:
                # Curled bottom lip catches bright top-left daylight
                idx = min(6, base_idx + 1)
            cv.px(px, py, rc(ramp, idx))

    # Abstract non-glyph ink strokes (strictly horizontal 2-3px segments — ZERO letters!)
    ink_col = rc(ramp, max(1, base_idx - 3))
    if has_blot and w >= 5 and eff_h >= 6:
        # Tiny 2x2 monster-head emblem smudge on main monster_hunter contract
        cv.px(x0 + 1, y0 + 2, rc("cha", 2))
        cv.px(x0 + 2, y0 + 2, rc("cha", 3))
        cv.px(x0 + 1, y0 + 3, rc("cha", 3))
        if w >= 6:
            cv.hline(x0 + 3, x0 + w - 2, y0 + 2, ink_col)
        if eff_h >= 6:
            cv.hline(x0 + 1, x0 + w - 2, y0 + 4, ink_col)
    else:
        if w >= 4 and eff_h >= 4:
            cv.hline(x0 + 1, x0 + w - 2, y0 + 2, ink_col)
        if w >= 5 and eff_h >= 6:
            cv.hline(x0 + 1, x0 + w - 3, y0 + 4, ink_col)

    # Top iron nail head (if not dagger-pinned)
    if pin_color is not None:
        cv.px(x0 + w // 2, y0, pin_color)

    # Red wax seal & tiny fluttering ribbon tail
    if seal_rel is not None:
        sx = x0 + seal_rel[0] + ((1 if curl_right else -1) if lift >= 2 else 0)
        sy = y0 + min(eff_h - 1, seal_rel[1])
        cv.px(sx, sy, rc("red", 3))
        if sx + 1 < x0 + w + 1:
            cv.px(sx + 1, sy, rc("red", 2))
        # Tiny ribbon tail beneath wax seal
        rib_dx = (1 if curl_right else 0) if lift > 0 else 0
        cv.px(sx + rib_dx, sy + 1, rc("maple", 3 if lift > 0 else 2))


def build_notice_board_contracts() -> None:
    """mireland/White Orchard village Monster Contract Notice Board (32x32px, 8f, ZERO text)."""
    w, h, n_frames = 32, 32, 8
    base = Canvas(w, h)

    # 1. Grounded contact shadow & village stone post sockets
    draw_ground_shadow(base, 16.0, 28.4, 13.8, 2.7, outer=rc("pavement", 1), inner=rc("ink", 0))
    _sculpt_cairn_boulder(base, 3, 24, 9, 29, ramp="stone", seed=301, moss_top=True)
    _sculpt_cairn_boulder(base, 22, 24, 28, 29, ramp="flagstone", seed=311, moss_top=True)

    # Coiled hemp rope & small milestone pebble beside left socket for gritty village detail
    base.rect(9, 26, 12, 28, rc("straw", 3))
    base.hline(9, 11, 26, rc("straw", 4))
    base.px(12, 28, rc("straw", 1))
    base.hline(9, 12, 29, rc("straw", 0))
    for mx, my, mi in ((3, 29, 2), (4, 29, 3), (27, 29, 2), (28, 28, 1)):
        base.px(mx, my, rc("moss", mi))

    # 2. Sturdy twin oak posts (x=4..7 and x=24..27, y=9..26)
    for px0 in (4, 24):
        for y in range(9, 26):
            gh = hash2d(px0, y, 331)
            base.px(px0, y, rc("darkwood", 0))
            base.px(px0 + 1, y, rc("cedar", 4) if (gh & 3) == 0 else rc("wood", 5))
            base.px(px0 + 2, y, rc("wood", 3 + (1 if (gh & 5) == 0 else 0)))
            base.px(px0 + 3, y, rc("darkwood", 1))
            base.px(px0 + 4 if px0 == 24 else px0, y, rc("darkwood", 0))
        # Outer right contour on left post & left contour on right post
        base.vline(px0 + 3, 9, 25, rc("darkwood", 1))
        if px0 == 24:
            base.vline(28, 10, 24, rc("darkwood", 0))
        # Wrought-iron post reinforcement bands & bolts
        for by in (11, 22):
            base.hline(px0, px0 + 3, by, rc("steel", 2))
            base.px(px0 + 1, by, rc("steel", 5))
            base.px(px0 + 3, by, rc("steel", 1))

    # 3. Recessed oak plank back-board & top/bottom frame rails (x=7..24, y=10..24)
    # Upper rail (shaded under roof eaves)
    base.hline(7, 24, 10, rc("darkwood", 1))
    # Lower chamfered oak sill rail (y=23..24)
    base.hline(7, 24, 23, rc("cedar", 4))
    base.hline(7, 24, 24, rc("wood", 2))
    base.hline(7, 24, 25, rc("darkwood", 0))
    # Vertical dark weathered backboard planks (x=8..23, y=11..22)
    for y in range(11, 23):
        for x in range(8, 24):
            plank = (x - 8) // 3
            seam = (x - 8) % 3 == 0 and x > 8
            gh = hash2d(x, y, 353)
            if y == 11:
                col = rc("darkwood", 0 if seam else 1)  # Deep eave shadow
            elif seam:
                col = rc("darkwood", 1)
            else:
                col = rc("darkwood", 2 + ((plank + (gh & 1)) % 2))
            base.px(x, y, col)

    # 4. Pitched weathered wood-shingle 3/4 roof (x=2..29, y=2..10)
    # Ridge beam (y=2..3)
    base.hline(4, 27, 2, rc("darkwood", 1))
    base.hline(3, 28, 3, rc("cedar", 5))
    base.px(3, 3, rc("steel", 4))
    base.px(28, 3, rc("steel", 3))

    # Three overlapped courses of split cedar/oak shingles (y=4..5, y=6..7, y=8..9)
    courses = [
        (4, 5, 3, 28, 0),
        (6, 7, 2, 29, 2),
        (8, 9, 2, 29, 1),
    ]
    for cy0, cy1, cx0, cx1, stag in courses:
        for y in range(cy0, cy1 + 1):
            for x in range(cx0, cx1 + 1):
                if x == cx0 or x == cx1:
                    base.px(x, y, rc("darkwood", 0 if x == cx1 else 1))
                    continue
                sh_idx = (x + stag) // 3
                sh_seam = ((x + stag) % 3) == 0
                sh_h = hash2d(sh_idx, cy0, 379)
                if x >= cx1 - 2:
                    # 3/4 shaded right roof edge
                    base.px(x, y, rc("darkwood", 1 if sh_seam else 2))
                elif sh_seam:
                    base.px(x, y, rc("darkwood", 1 if y == cy1 else 2))
                else:
                    ramp_n = "cedar" if (sh_h % 3 == 0) else "wood"
                    tone = 4 + (1 if (y == cy0 and x < 20 and (sh_h & 1) == 0) else 0) - (sh_h % 2)
                    base.px(x, y, rc(ramp_n, tone))

    # Irregular weathered shingle eave tips & dark drip line at y=9..10
    for x in range(2, 30):
        eh = hash2d(x, 9, 397)
        if x in (2, 29):
            base.px(x, 9, rc("darkwood", 0))
        elif (eh % 4) == 0:
            base.px(x, 10, rc("darkwood", 0))
            base.px(x, 9, rc("wood", 3))
        else:
            base.px(x, 10, rc("darkwood", 1 if 7 <= x <= 24 else 0))

    # Damp mireland roof moss patches
    for mx, my, mi in (
        (5, 4, 3), (6, 4, 4), (7, 5, 2), (6, 5, 3),
        (22, 6, 2), (23, 6, 3), (24, 7, 2),
    ):
        base.px(mx, my, rc("moss", mi))

    # 8-frame wind ripple across the 6 overlapping parchment notices
    # Wave profiles indexed (f + offset) % 8: 0, 0, 1, 2, 1, 0, 1, 0
    wind_cycle = [0, 0, 1, 2, 1, 0, 1, 0]
    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()

        l_p2 = wind_cycle[(f + 0) % n_frames]
        l_p3 = wind_cycle[(f + 6) % n_frames]  # Featured center notice lifts strongly at f=2!
        l_p4 = wind_cycle[(f + 4) % n_frames] // 2
        l_p5 = wind_cycle[(f + 5) % n_frames]  # Dagger-pinned right notice curls at f=2..3!
        l_p6 = wind_cycle[(f + 2) % n_frames] // 2

        # Paper 1 (top-left aged straw notice, firmly nailed)
        _draw_contract_sheet(
            cv, 8, 12, 5, 5,
            lift=0, ramp="straw", base_idx=4, seal_rel=(3, 4), pin_color=rc("steel", 4),
        )
        # Paper 6 (bottom-right older notice behind Paper 5)
        _draw_contract_sheet(
            cv, 18, 17, 5, 5,
            lift=l_p6, curl_right=True, ramp="straw", base_idx=4, seal_rel=(3, 4), pin_color=rc("steel", 3),
        )
        # Paper 4 (lower-center small contract)
        _draw_contract_sheet(
            cv, 14, 17, 4, 5,
            lift=l_p4, curl_right=True, ramp="kinari", base_idx=4, seal_rel=None, pin_color=rc("steel", 3),
        )
        # Paper 2 (bottom-left bright cream contract overlapping Paper 1)
        _draw_contract_sheet(
            cv, 9, 16, 5, 6,
            lift=l_p2, curl_right=False, ramp="cream", base_idx=5, seal_rel=(1, 5), pin_color=rc("steel", 4),
        )
        # Paper 3 (upper-center featured Monster Contract with monster blot & large red seal)
        _draw_contract_sheet(
            cv, 12, 12, 6, 7,
            lift=l_p3, curl_right=True, ramp="cream", base_idx=5,
            seal_rel=(4, 5), has_blot=True, pin_color=rc("steel", 5),
        )
        # Paper 5 (top-right contract pinned with an angled iron dagger!)
        _draw_contract_sheet(
            cv, 18, 12, 5, 6,
            lift=l_p5, curl_right=True, ramp="cream", base_idx=6, seal_rel=(1, 5), pin_color=None,
        )

        # Iron hunting dagger stabbed into top-right of Paper 5 (x=20..23, y=10..14)
        cv.px(23, 10, rc("yellow", 4))   # Brass pommel cap
        cv.px(22, 11, rc("wood", 4))     # Grip
        cv.px(21, 11, rc("steel", 5))    # Crossguard left
        cv.px(22, 12, rc("steel", 3))    # Crossguard right
        cv.px(21, 12, rc("steel", 6))    # Sunlit blade spine
        cv.px(20, 13, rc("steel", 4))    # Embedded dagger tip
        cv.px(21, 13, rc("cream", 2))    # Tiny dagger shadow on parchment

        frames.append(cv)

    save_png_kit("bd-v4-notice-board-contracts", frames, rep_frame=2)


# ==============================================================================
# 3. bd-v4-hunter-camp-alchemy (3x2 = 48x32px, 8 frames, land)
# ==============================================================================


def _draw_camp_bedroll_and_swords(cv: Canvas) -> None:
    """Sculpt left half (x=2..20, y=4..29): studded saddlebag, quilted olive bedroll & both monster_hunter swords."""
    # 1) Studded leather saddlebag behind bedroll (x=3..13, y=13..22)
    for y in range(13, 22):
        for x in range(3, 14):
            if y == 13 and x in (3, 13):
                continue
            if x in (3, 13) or y in (13, 21):
                cv.px(x, y, rc("cha", 0))
            elif y <= 15:
                # Rounded 3/4 top leather flap
                cv.px(x, y, rc("cha", 5 if (y == 14 and x < 10) else 4))
            elif y == 16:
                cv.px(x, y, rc("cha", 1))  # Flap shadow crease
            else:
                cv.px(x, y, rc("cha", 3 if x < 9 else 2))
    # Iron studs & brass saddlebag buckle
    for sx in (5, 8, 11):
        cv.px(sx, 15, rc("steel", 5))
    cv.vline(8, 15, 19, rc("wood", 4))
    cv.px(8, 17, rc("yellow", 4))

    # 2) Quilted olive/moss & leather rolled bedroll (x=3..18, y=20..28)
    for y in range(20, 29):
        for x in range(3, 19):
            if (y in (20, 28)) and (x in (3, 18)):
                continue
            if y == 20 or y == 28 or x == 3 or x == 18:
                cv.px(x, y, rc("moss", 0) if x > 7 else rc("cha", 0))
                continue
            if x <= 7:
                # 3/4 rolled spiral cross-section on left end
                dist = abs(x - 5.2) + abs(y - 24.2) * 0.85
                if dist < 1.3:
                    cv.px(x, y, rc("moss", 1))
                elif (x + y) % 2 == 0:
                    cv.px(x, y, rc("cream", 4 if y < 25 else 3))
                else:
                    cv.px(x, y, rc("moss", 3 if y < 25 else 2))
            else:
                # Quilted olive blanket cylinder with stitched ribs
                rib = (x - 8) % 3 == 0
                if y <= 22:
                    cv.px(x, y, rc("moss", 3 if rib else 4))
                elif y <= 25:
                    cv.px(x, y, rc("midori", 2 if rib else 3))
                else:
                    cv.px(x, y, rc("moss", 1 if rib else 2))
    # Twin brown leather cinch straps & brass buckles around bedroll
    for bx in (9, 14):
        for y in range(20, 29):
            if y in (20, 28):
                cv.px(bx, y, rc("cha", 0))
            elif y <= 22:
                cv.px(bx, y, rc("cha", 5))
            elif y <= 25:
                cv.px(bx, y, rc("cha", 3))
            else:
                cv.px(bx, y, rc("cha", 1))
        cv.px(bx, 23, rc("yellow", 5))

    # 3) Leaned Steel Sword (left of pair, straight cruciform crossguard, x=10..15, y=4..27)
    cv.hline(11, 13, 4, rc("steel", 1))
    cv.px(11, 5, rc("steel", 1))
    cv.px(12, 5, rc("steel", 6))  # Steel wheel pommel
    cv.px(13, 5, rc("steel", 1))
    for gy in (6, 7, 8):
        cv.px(11, gy, rc("cha", 0))
        cv.px(12, gy, rc("cha", 3 if gy != 7 else 2))
        cv.px(13, gy, rc("cha", 0))
    # Straight horizontal cruciform steel crossguard (x=9..15, y=9) with steel contour
    cv.hline(10, 14, 8, rc("steel", 1))
    cv.px(12, 8, rc("cha", 3))
    cv.px(9, 9, rc("steel", 1))
    cv.hline(10, 14, 9, rc("steel", 5))
    cv.px(10, 9, rc("steel", 6))
    cv.px(14, 9, rc("steel", 3))
    cv.px(15, 9, rc("steel", 0))
    cv.hline(10, 14, 10, rc("steel", 1))
    # Upper exposed steel blade & dark scabbard leaning down-right (x=12..15, y=11..27)
    for dy in range(17):
        y = 11 + dy
        bx = 12 + (dy // 6)
        cv.px(bx - 1, y, rc("cha", 0) if dy >= 3 else rc("steel", 1))
        if dy < 3:
            cv.px(bx, y, rc("steel", 6))
            cv.px(bx + 1, y, rc("steel", 3))
        elif dy in (3, 9, 15, 16):
            # Steel scabbard throat, locket, and chape tip
            cv.px(bx, y, rc("steel", 5))
            cv.px(bx + 1, y, rc("steel", 2))
        else:
            cv.px(bx, y, rc("cha", 3))
            cv.px(bx + 1, y, rc("darkwood", 1))
        cv.px(bx + 2, y, rc("steel", 0) if dy < 3 else rc("darkwood", 0))

    # 4) Leaned Meteorite-Silver Sword (right of pair, V-angled guard & wolf pommel, x=15..22, y=3..28)
    # Material-native dark silver contour around wolf pommel & grip so it pops on bright grass
    cv.hline(16, 19, 3, rc("coolwhite", 0))
    cv.px(16, 4, rc("coolwhite", 0))
    cv.px(17, 4, rc("white", 6))      # Wolf-head silver pommel
    cv.px(18, 4, rc("coolwhite", 4))
    cv.px(19, 4, rc("coolwhite", 0))
    cv.px(16, 5, rc("coolwhite", 0))
    cv.px(17, 5, rc("coolwhite", 5))
    cv.px(18, 5, rc("coolwhite", 0))
    for gy in (6, 7, 8):
        gx = 17 if gy == 6 else 18
        cv.px(gx - 1, gy, rc("coolwhite", 0))
        cv.px(gx, gy, rc("coolwhite", 4 if gy != 7 else 2))
        cv.px(gx + 1, gy, rc("coolwhite", 0))
    # Iconic V-angled forward-swept silver crossguard with crisp dark silver outline!
    for gx, gy, gc in (
        (14, 8, rc("coolwhite", 0)), (15, 7, rc("coolwhite", 0)), (16, 8, rc("coolwhite", 0)),
        (20, 8, rc("coolwhite", 0)), (21, 7, rc("coolwhite", 0)), (22, 8, rc("coolwhite", 0)),
        (15, 9, rc("coolwhite", 0)), (16, 10, rc("coolwhite", 0)),
        (20, 10, rc("coolwhite", 0)), (21, 9, rc("coolwhite", 0)),
        (15, 8, rc("white", 6)), (16, 9, rc("coolwhite", 5)),
        (17, 10, rc("white", 6)), (18, 10, rc("coolwhite", 5)), (19, 10, rc("coolwhite", 4)),
        (20, 9, rc("coolwhite", 5)), (21, 8, rc("coolwhite", 4)),
    ):
        cv.px(gx, gy, gc)
    # Gleaming meteorite-silver blade & silver-bound scabbard (y=11..28)
    for dy in range(18):
        y = 11 + dy
        bx = 18 + (dy // 7)
        cv.px(bx - 1, y, rc("kuro", 0))
        if dy < 5:
            cv.px(bx, y, rc("white", 6) if dy % 2 == 0 else rc("coolwhite", 5))
            cv.px(bx + 1, y, rc("coolwhite", 3))
        elif dy in (5, 10, 15, 16, 17):
            cv.px(bx, y, rc("coolwhite", 5))
            cv.px(bx + 1, y, rc("coolwhite", 2))
        else:
            cv.px(bx, y, rc("kuro", 3))
            cv.px(bx + 1, y, rc("kuro", 1))
        cv.px(bx + 2, y, rc("kuro", 0))
    cv.hline(20, 21, 29, rc("kuro", 0))


def build_witcher_camp_alchemy() -> None:
    """Monster-slayer's field alchemy camp (48x32px, 8 frames)."""
    w, h, n_frames = 48, 32, 8
    base = Canvas(w, h)

    # Grounded contact shadows under camp bedroll & crate workstation
    draw_ground_shadow(base, 11.5, 27.2, 9.6, 3.0, outer=rc("pavement", 1), inner=rc("ink", 0))
    draw_ground_shadow(base, 33.5, 27.4, 12.4, 3.1, outer=rc("pavement", 1), inner=rc("ink", 0))

    # Left half: bedroll, studded saddlebag, steel & silver monster_hunter swords
    _draw_camp_bedroll_and_swords(base)

    # Right half (x=21..45, y=16..29): 3/4 field crate table
    # 3/4 plank tabletop (x=21..44, y=16..20)
    for y in range(16, 21):
        for x in range(21, 45):
            if y == 16 and x in (21, 44):
                continue
            if x in (21, 44) or y == 16:
                base.px(x, y, rc("darkwood", 0 if x == 44 else 1))
                continue
            if y == 20:
                base.px(x, y, rc("cedar", 5 if x < 38 else 4))  # Crisp sunlit front lip
            elif y == 18:
                base.px(x, y, rc("wood", 3))  # Plank seam
            else:
                gh = hash2d(x, y, 409)
                base.px(x, y, rc("cedar" if (gh & 3) == 0 else "wood", 5 if x < 36 else 4))

    # Front slatted crate face (x=21..42, y=21..28) & shaded right 3/4 panel (x=43..45, y=17..27)
    for y in range(21, 29):
        for x in range(21, 43):
            if x == 21 or x == 42 or y == 28:
                base.px(x, y, rc("darkwood", 0))
            elif x in (22, 23, 32, 40, 41):
                # Vertical crate battens
                base.px(x, y, rc("wood", 4 if x in (22, 32, 40) else 3))
            elif y in (23, 26):
                # Dark crate slat gaps
                base.px(x, y, rc("darkwood", 1))
            else:
                # Horizontal slats + diagonal brace hint
                is_brace = abs((x - 24) - (y - 21) * 2) <= 1
                base.px(x, y, rc("wood", 4 if is_brace else 3))
    for nx, ny in ((22, 22), (22, 27), (32, 22), (32, 27), (41, 22), (41, 27)):
        base.px(nx, ny, rc("steel", 4))

    # Shaded 3/4 right side wall of crate (x=43..45, y=17..27)
    for y in range(17, 28):
        base.px(43, y, rc("darkwood", 2 if y not in (20, 24) else 1))
        if y <= 26:
            base.px(44, y, rc("darkwood", 1))
            base.px(45, y, rc("darkwood", 0))
    base.px(43, 28, rc("darkwood", 0))

    # Crimson Swallow Potion Flask on left of crate top (x=22..26, y=11..18)
    base.px(24, 11, rc("cedar", 5))     # Cork stopper
    base.hline(23, 25, 12, rc("glass", 5))
    base.px(24, 13, rc("glass", 3))
    for y in range(14, 19):
        for x in range(22, 27):
            if (y in (14, 18)) and (x in (22, 26)):
                continue
            if x in (22, 26) or y == 18:
                base.px(x, y, rc("red", 0))
            elif y == 14:
                base.px(x, y, rc("glass", 4))
            else:
                base.px(x, y, rc("red", 4 if x <= 24 else 2))
    base.px(23, 15, rc("white", 6))     # Specular glass catchlight

    # Copper Coil Alembic Distiller & Iron Tripod (x=28..40, y=7..19)
    # Iron tripod legs & ring
    base.hline(29, 35, 14, rc("steel", 1))
    for dy in range(5):
        base.px(29 - (dy // 3), 15 + dy, rc("steel", 1))
        base.px(35 + (dy // 3), 15 + dy, rc("steel", 0))
    base.vline(32, 15, 19, rc("steel", 2))
    # Small brass spirit-burner lamp base (x=30..34, y=18..19)
    base.hline(30, 34, 18, rc("cha", 5))
    base.hline(30, 34, 19, rc("cha", 2))
    base.px(32, 17, rc("steel", 4))  # Burner wick nozzle

    # Hammered copper boiling cucurbit & retort helmet (x=29..35, y=8..14)
    for y in range(8, 15):
        for x in range(29, 36):
            if y == 8 and x in (29, 30, 34, 35):
                continue
            if y == 9 and x in (29, 35):
                continue
            if x == 29 or x == 35 or y == 8:
                base.px(x, y, rc("cha", 1 if x == 29 else 0))
            elif y == 11:
                # Riveted copper collar seam
                base.px(x, y, rc("orange", 4 if x % 2 == 0 else 2))
            elif x <= 31 and y <= 10:
                base.px(x, y, rc("yellow", 5) if (x == 31 and y == 9) else rc("orange", 5))
            elif x <= 32:
                base.px(x, y, rc("orange", 4 if y < 13 else 3))
            else:
                base.px(x, y, rc("cha", 3 if x == 33 else 2))

    # Curved copper swan-neck & 3-turn helical cooling coil (x=35..40, y=7..15)
    base.hline(34, 38, 7, rc("cha", 0))
    base.hline(34, 37, 8, rc("orange", 4))
    base.hline(35, 38, 9, rc("orange", 3))
    base.px(38, 8, rc("cha", 1))
    base.px(39, 8, rc("cha", 0))
    base.px(39, 9, rc("cha", 0))
    for loop_y in (10, 12, 14):
        base.px(35, loop_y, rc("cha", 0))
        base.hline(36, 39, loop_y, rc("orange", 4))
        base.px(37, loop_y, rc("yellow", 4))
        base.px(40, loop_y, rc("cha", 0))
        base.px(36, loop_y + 1, rc("cha", 2))
        base.px(37, loop_y + 1, rc("cha", 1))
        base.px(38, loop_y + 1, rc("cha", 1))
        base.px(39, loop_y + 1, rc("cha", 0))
    base.px(38, 15, rc("orange", 3))  # Drip nozzle

    # Small glass distillate receiver vial under coil (x=36..39, y=16..19)
    base.frame(36, 16, 39, 19, rc("glass", 1))
    base.px(37, 17, rc("glass", 5))
    base.px(38, 17, rc("glass", 3))
    base.hline(37, 38, 18, rc("foliage", 5))

    # Glowing Green Cat Potion Flask on right of crate top (x=40..44, y=11..18)
    base.px(42, 11, rc("cedar", 4))     # Cork
    base.hline(41, 43, 12, rc("glass", 5))
    for y in range(13, 19):
        for x in range(40, 45):
            if (y in (13, 18)) and (x in (40, 44)):
                continue
            if x in (40, 44) or y == 18:
                base.px(x, y, rc("green", 0))
            elif y == 13:
                base.px(x, y, rc("glass", 4))
            else:
                base.px(x, y, rc("green", 4 if x <= 42 else 2))
    base.px(41, 14, rc("white", 6))

    # 8-frame camp alchemy animation: flickering blue/amber spirit flame, coil gleam, potion glow
    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / n_frames)
        sway = int(round(math.sin(phase) * 1.0))

        # 1) Blue/amber spirit-burner flame beneath copper cucurbit (x=31..33, y=15..17)
        cv.px(31, 17, rc("blue", 4))
        cv.px(32, 17, rc("glass", 6))
        cv.px(33, 17, rc("blue", 3))
        cv.px(32 + sway, 16, rc("yellow", 5 if f % 2 == 0 else 4))
        cv.px(32, 16, rc("glass", 5 if sway != 0 else 6))
        cv.px(32 + sway, 15, rc("orange", 4 if f % 3 != 0 else 5))
        # Flickering warm glow reflected on copper pot underside (y=14)
        cv.hline(31, 33, 14, rc("orange", 5 if f % 2 == 0 else 4))
        if f in (1, 2, 5, 6):
            cv.px(32 + sway, 14, rc("yellow", 5))

        # 2) Traveling copper-coil condensation highlight & falling distillate drop
        if f in (0, 1):
            cv.px(37, 10, rc("white", 6))
        elif f in (2, 3):
            cv.px(37, 12, rc("white", 6))
            cv.px(38, 16, rc("yellow", 5))  # Droplet forming at nozzle!
        elif f in (4, 5):
            cv.px(37, 14, rc("white", 6))
            cv.px(38, 17, rc("foliage", 6))  # Droplet falling into receiver!
        else:
            cv.hline(37, 38, 18, rc("yellow", 5))  # Meniscus flash on impact

        # 3) Pulsing Swallow (crimson) & Cat (emerald) potion luminescence + subtle vapor mote
        if f in (1, 2, 3, 4):
            cv.px(24, 16, rc("red", 5))
            cv.px(23, 16, rc("pink", 4))
        if f in (0, 2, 5, 6, 7):
            cv.px(42, 15, rc("foliage", 6))
            cv.px(42, 16, rc("yellow", 5 if f in (2, 6) else 4))

        # Subtle rising alchemical vapor wisp above receiver vial
        vap_y = 15 - ((f // 2) % 3)
        if f % 2 == 0:
            cv.px(37 + (f // 4), vap_y, rc("glass", 5 if vap_y == 15 else 3))

        # Crisp silver sheen on the leaned silver sword's V-crossguard at rep_frame=2..3
        if f in (2, 3):
            cv.px(18, 12, rc("white", 6))
            cv.px(16, 9, rc("white", 6))

        frames.append(cv)

    save_png_kit("bd-v4-hunter-camp-alchemy", frames, rep_frame=2)


# ==============================================================================
# 4. bd-v4-swords-rack-silver (2x2 = 32x32px, 12 frames, land)
# ==============================================================================


def build_swords_rack_silver() -> None:
    """Heavy chamfered oak A-frame weapon rack with steel broadsword & silver rune sword (32x32px, 12f)."""
    w, h, n_frames = 32, 32, 12
    base = Canvas(w, h)

    # 1. Grounded contact shadow
    draw_ground_shadow(base, 16.0, 28.2, 13.4, 2.7, outer=rc("pavement", 1), inner=rc("ink", 0))

    # 2. Heavy chamfered oak A-frame weapon rack (x=3..28, y=10..29)
    # Sled feet (left x=3..9, right x=22..28, y=26..29)
    for fx0 in (3, 22):
        base.hline(fx0 + 1, fx0 + 5, 26, rc("cedar", 5))
        base.hline(fx0, fx0 + 6, 27, rc("wood", 4))
        base.hline(fx0, fx0 + 6, 28, rc("darkwood", 2))
        base.hline(fx0, fx0 + 6, 29, rc("darkwood", 0))
        base.px(fx0, 26, rc("darkwood", 1))
        base.px(fx0 + 6, 26, rc("darkwood", 0))
        base.vline(fx0 + 6, 27, 29, rc("darkwood", 0))
        base.vline(fx0, 27, 29, rc("darkwood", 0))

    # Angled/chamfered oak uprights + 3/4 back brace legs (y=10..26)
    for px0 in (4, 23):
        for y in range(10, 27):
            gh = hash2d(px0, y, 503)
            base.px(px0, y, rc("darkwood", 0))
            base.px(px0 + 1, y, rc("cedar", 4) if (gh & 3) == 0 else rc("wood", 5))
            base.px(px0 + 2, y, rc("wood", 3 + (1 if (gh & 5) == 0 else 0)))
            base.px(px0 + 3, y, rc("darkwood", 1))
            # 3/4 back A-frame strut visible just to the right
            if 13 <= y <= 25:
                is_right = px0 == 23
                base.px(px0 + 4, y, rc("darkwood", 0 if is_right else 1))
                if not is_right:
                    base.px(px0 + 5, y, rc("darkwood", 0))

    # Lower padded sword-rest trough shelf (x=5..26, y=22..25)
    base.hline(6, 25, 22, rc("darkwood", 1))
    base.hline(6, 25, 23, rc("maple", 3))       # Crimson-brown padded leather lining
    base.hline(6, 25, 24, rc("cedar", 4))       # Sunlit front oak rail lip
    base.hline(6, 25, 25, rc("wood", 2))
    base.hline(7, 24, 26, rc("darkwood", 0))

    # Upper notched crossbar (x=4..27, y=11..14)
    base.hline(4, 27, 11, rc("cedar", 5))
    base.hline(4, 27, 12, rc("wood", 4))
    base.hline(4, 27, 13, rc("wood", 3))
    base.hline(4, 27, 14, rc("darkwood", 0))
    # Sword cradle notches on upper crossbar
    for nx in (9, 10, 11, 19, 20, 21):
        base.px(nx, 11, rc("darkwood", 1))
        base.px(nx, 12, rc("maple", 2))

    # Wrought-iron corner brackets & rivets on rack joints
    for bx in (5, 23):
        for by in (12, 24):
            base.rect(bx, by, bx + 2, by + 1, rc("steel", 2))
            base.px(bx, by, rc("steel", 5))
            base.px(bx + 2, by + 1, rc("steel", 0))

    # 3. Leather whetstone & monster_hunter blade-oil bottle at base center (x=10..20, y=23..29)
    # Leather-cradled grey whetstone block (x=10..15, y=26..29)
    base.hline(11, 14, 26, rc("ibushi", 6))     # Bright 3/4 sharpening stone top
    base.hline(10, 15, 27, rc("ibushi", 4))
    base.hline(10, 15, 28, rc("cha", 3))        # Stitched leather cradle base
    base.hline(10, 15, 29, rc("cha", 0))
    base.px(10, 26, rc("ibushi", 1))
    base.px(15, 26, rc("ibushi", 1))
    base.px(12, 28, rc("yellow", 4))            # Brass leather stud

    # Amber blade-oil bottle (x=16..20, y=23..29)
    base.px(18, 23, rc("cedar", 5))             # Cork stopper
    base.hline(17, 19, 24, rc("glass", 5))      # Glass bottle neck
    for y in range(25, 29):
        for x in range(16, 21):
            if x in (16, 20):
                base.px(x, y, rc("orange", 0))
            elif y == 25:
                base.px(x, y, rc("yellow", 5 if x == 17 else 4))
            else:
                base.px(x, y, rc("orange", 4 if x <= 18 else 2))
    base.hline(17, 19, 29, rc("orange", 0))
    base.px(17, 26, rc("white", 6))             # Specular glint on oil flask

    # 4. Left Sword: Human-slaying Steel Broadsword (collinear angled axis, x=4..14, y=2..24)
    # Collinear axis: cx(y) = 7 + (y - 2) // 4 -> zero kink from pommel to blade tip!
    base.hline(6, 8, 1, rc("steel", 1))
    base.px(6, 2, rc("steel", 1))
    base.hline(7, 8, 2, rc("steel", 6))          # Faceted steel wheel pommel
    base.px(9, 2, rc("steel", 1))
    base.px(6, 3, rc("steel", 1))
    base.hline(7, 8, 3, rc("steel", 3))
    base.px(9, 3, rc("steel", 0))
    # Cord-wrapped dark leather two-handed grip (y=4..7)
    for gy in range(4, 8):
        gx = 7 + ((gy - 2) // 4)
        base.px(gx - 1, gy, rc("cha", 0))
        base.px(gx, gy, rc("cha", 4 if gy % 2 == 0 else 2))
        base.px(gx + 1, gy, rc("darkwood", 2 if gy % 2 == 0 else 1))
        base.px(gx + 2, gy, rc("darkwood", 0))
    # Straight cruciform steel crossguard tilted perpendicular to blade (x=4..13, y=8..9)
    base.hline(4, 9, 7, rc("steel", 1))
    base.hline(8, 13, 8, rc("steel", 1))
    base.px(4, 8, rc("steel", 1))
    base.hline(5, 9, 8, rc("steel", 6))
    base.hline(9, 12, 9, rc("steel", 5))
    base.px(13, 9, rc("steel", 0))
    base.hline(5, 8, 9, rc("steel", 2))
    base.hline(8, 12, 10, rc("steel", 1))

    # Broad forged steel blade (y=10..24, uniform collinear slope `(y - 2) // 4`)
    steel_blade_x: dict[int, int] = {}
    for y in range(10, 25):
        cx = 7 + ((y - 2) // 4)
        steel_blade_x[y] = cx
        if y == 24:
            base.px(cx, y, rc("steel", 1))
            base.px(cx + 1, y, rc("steel", 5))
            base.px(cx + 2, y, rc("steel", 0))
        elif y == 23:
            base.px(cx - 1, y, rc("steel", 1))
            base.px(cx, y, rc("steel", 6))
            base.px(cx + 1, y, rc("steel", 4))
            base.px(cx + 2, y, rc("steel", 0))
        else:
            base.px(cx - 1, y, rc("steel", 1))
            base.px(cx, y, rc("steel", 6 if y < 18 else 5))        # Sunlit left bevel
            base.px(cx + 1, y, rc("steel", 2 if y < 19 else 4))    # Central fuller groove
            base.px(cx + 2, y, rc("steel", 4 if y < 17 else 3))    # Right steel bevel
            base.px(cx + 3, y, rc("steel", 0))

    # 5. Right Sword: Monster-slaying Meteorite-Silver Rune Sword (collinear angled axis, x=15..26, y=1..24)
    # Sculpted White-Wolf silver pommel (x=16..21, y=1..3) with dark silver contour
    base.px(16, 1, rc("coolwhite", 0))
    base.px(17, 1, rc("coolwhite", 5))          # Left pointed wolf ear
    base.hline(18, 19, 1, rc("coolwhite", 0))
    base.px(20, 1, rc("coolwhite", 4))          # Right pointed wolf ear
    base.px(21, 1, rc("coolwhite", 0))
    base.px(16, 2, rc("coolwhite", 0))
    base.hline(17, 20, 2, rc("white", 6))       # Snarling silver wolf brow
    base.px(19, 2, rc("red", 4))                # Tiny ruby wolf-eye glint
    base.px(21, 2, rc("coolwhite", 0))
    base.px(17, 3, rc("coolwhite", 0))
    base.hline(18, 19, 3, rc("coolwhite", 4))   # Wolf muzzle
    base.px(20, 3, rc("coolwhite", 0))
    # Silver-wire wrapped grip (y=4..7) along collinear axis `18 + (y - 2) // 4`
    for gy in range(4, 8):
        gx = 18 + ((gy - 2) // 4)
        base.px(gx - 1, gy, rc("coolwhite", 0))
        base.px(gx, gy, rc("coolwhite", 5 if gy % 2 == 0 else 3))
        base.px(gx + 1, gy, rc("cha", 2 if gy % 2 == 0 else 1))
        base.px(gx + 2, gy, rc("coolwhite", 0))
    # Iconic forward-swept V crossguard (x=15..25, y=6..10) with crisp dark silver contour
    for gx, gy, gc in (
        (15, 6, rc("coolwhite", 0)), (16, 6, rc("coolwhite", 0)),
        (23, 6, rc("coolwhite", 0)), (24, 6, rc("coolwhite", 0)),
        (15, 7, rc("coolwhite", 0)), (16, 7, rc("white", 6)), (17, 7, rc("coolwhite", 0)),
        (22, 7, rc("coolwhite", 0)), (23, 7, rc("coolwhite", 4)), (24, 7, rc("coolwhite", 0)),
        (16, 8, rc("coolwhite", 1)), (17, 8, rc("white", 6)), (18, 8, rc("coolwhite", 5)),
        (21, 8, rc("coolwhite", 5)), (22, 8, rc("coolwhite", 4)), (23, 8, rc("coolwhite", 0)),
        (17, 9, rc("coolwhite", 0)), (18, 9, rc("white", 6)), (19, 9, rc("white", 6)),
        (20, 9, rc("coolwhite", 5)), (21, 9, rc("coolwhite", 4)), (22, 9, rc("coolwhite", 0)),
        (18, 10, rc("coolwhite", 1)), (19, 10, rc("coolwhite", 2)),
        (20, 10, rc("coolwhite", 1)), (21, 10, rc("coolwhite", 0)),
    ):
        base.px(gx, gy, gc)

    # Gleaming meteorite-silver blade (y=10..24, uniform collinear slope `18 + (y - 2) // 4`)
    silver_blade_x: dict[int, int] = {}
    rune_ys = (12, 14, 16, 18, 20)
    for y in range(10, 25):
        cx = 18 + ((y - 2) // 4)
        silver_blade_x[y] = cx
        if y == 24:
            base.px(cx, y, rc("coolwhite", 1))
            base.px(cx + 1, y, rc("white", 6))
            base.px(cx + 2, y, rc("coolwhite", 0))
        elif y == 23:
            base.px(cx - 1, y, rc("coolwhite", 1))
            base.px(cx, y, rc("white", 6))
            base.px(cx + 1, y, rc("coolwhite", 4))
            base.px(cx + 2, y, rc("coolwhite", 0))
        else:
            base.px(cx - 1, y, rc("coolwhite", 0))
            base.px(cx, y, rc("white", 6 if y < 19 else 5))        # Radiant meteorite-silver edge
            if y in rune_ys:
                # Etched silver rune notch inside fuller (NO letters — 1px geometric diamond tick)
                base.px(cx + 1, y, rc("glass", 4))
            else:
                base.px(cx + 1, y, rc("coolwhite", 2))
            base.px(cx + 2, y, rc("coolwhite", 4 if y < 18 else 3))
            base.px(cx + 3, y, rc("coolwhite", 0))

    # 6. 12-Frame Rune Ignition & Traveling Specular Blade Glint
    # Schedule glint y-coordinate so rep_frame=2 showcases mid-blade rune glow + star glint!
    glint_schedule = [22, 19, 16, 14, 12, 10, 9, 8, None, None, 23, 21]
    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        gy = glint_schedule[f]

        # Sequential rune luminescence along the silver blade fuller
        for r_i, ry in enumerate(rune_ys):
            rx = silver_blade_x[ry] + 1
            if gy is not None and abs(ry - gy) <= 2:
                cv.px(rx, ry, rc("white", 6))
                cv.px(rx + 1, ry, rc("glass", 6))
            elif gy is not None and ry > gy:
                # Trailing awakened rune afterglow as glint travels upward
                cv.px(rx, ry, rc("glass", 6 if (f + r_i) % 2 == 0 else 5))
            elif f in (8, 9):
                # Peak resonance across all runes when glint reaches V-guard/wolf pommel
                cv.px(rx, ry, rc("yellow", 5) if f == 8 else rc("glass", 5))

        # Traveling specular blade band & crisp star sparkle on silver sword
        if gy is not None:
            sx = silver_blade_x.get(gy, 19)
            for dy_s in (-1, 0, 1):
                by = gy + dy_s
                if by in silver_blade_x:
                    bx = silver_blade_x[by]
                    cv.px(bx, by, rc("white", 6))
                    cv.px(bx + 2, by, rc("white", 6 if dy_s == 0 else 5))
            if gy >= 10:
                draw_sparkle(
                    cv, sx, gy,
                    strength=2 if f in (2, 4, 6) else 1,
                    core=rc("white", 6),
                    arm=rc("glass", 6),
                )
            else:
                # Glint sweeps across the forward-swept V crossguard!
                draw_sparkle(cv, 17, 8, strength=2, core=rc("white", 6), arm=rc("coolwhite", 5))
        elif f == 8:
            # Wolf-head pommel flash!
            draw_sparkle(cv, 19, 2, strength=2, core=rc("white", 6), arm=rc("yellow", 5))
        elif f == 9:
            cv.px(20, 2, rc("yellow", 5))

        # Subtle secondary daylight sheen on the human-slaying steel broadsword (frames 5..8)
        if 5 <= f <= 8:
            st_y = 20 - (f - 5) * 3
            if st_y in steel_blade_x:
                st_x = steel_blade_x[st_y]
                cv.px(st_x, st_y, rc("white", 6))
                cv.px(st_x + 1, st_y, rc("steel", 5))

        frames.append(cv)

    save_png_kit("bd-v4-swords-rack-silver", frames, rep_frame=2)


# ==============================================================================
# 5. bd-v4-herbalist-drying (2x2 = 32x32px, 1 frame static, land)
# ==============================================================================


def _draw_herb_bundle(
    cv: Canvas,
    cx: int,
    tie_y: int,
    kind: str,
) -> None:
    """Sculpt an upside-down tied herb bundle hanging from crossbar `tie_y`."""
    # Hemp twine tie knot wrapping crossbar & stem neck
    cv.px(cx, tie_y, rc("straw", 5))
    cv.px(cx, tie_y + 1, rc("straw", 4))
    cv.px(cx - 1, tie_y + 2, rc("foliage", 2))
    cv.px(cx, tie_y + 2, rc("foliage", 4))
    cv.px(cx + 1, tie_y + 2, rc("foliage", 1))

    if kind == "lavender":
        # Gathered green stems -> lush inverted purple-violet lavender spikes
        cv.hline(cx - 1, cx + 1, tie_y + 3, rc("foliage", 3))
        spikes = [
            (cx - 2, tie_y + 5, 4, "pink", 2),
            (cx - 1, tie_y + 4, 5, "pink", 3),
            (cx, tie_y + 4, 6, "blue", 3),
            (cx + 1, tie_y + 4, 5, "pink", 2),
            (cx + 2, tie_y + 5, 3, "ink", 2),
        ]
        for sx, sy0, length, r_n, b_i in spikes:
            for dy in range(length):
                py = sy0 + dy
                if dy == length - 1:
                    cv.px(sx, py, rc("ink", 1))
                elif dy % 2 == 0:
                    cv.px(sx, py, rc(r_n, b_i + (1 if sx <= cx else 0)))
                else:
                    cv.px(sx, py, rc("blue" if r_n == "pink" else "pink", max(1, b_i - 1)))
        cv.px(cx - 1, tie_y + 6, rc("pink", 4))

    elif kind == "celandine":
        # Leafy green stems -> bright golden-yellow celandine flower bouquet
        cv.hline(cx - 1, cx + 1, tie_y + 3, rc("foliage", 4))
        cv.px(cx - 2, tie_y + 4, rc("foliage", 3))
        cv.px(cx + 2, tie_y + 4, rc("foliage", 1))
        for dy in range(4, 9):
            py = tie_y + dy
            span = 2 if dy < 8 else 1
            for dx in range(-span, span + 1):
                px = cx + dx
                if dy == 8 or dx == span:
                    cv.px(px, py, rc("yellow", 1) if dy == 8 else rc("orange", 2))
                elif (dx + dy) % 2 == 0:
                    cv.px(px, py, rc("yellow", 5 if dx <= 0 else 4))
                else:
                    cv.px(px, py, rc("orange", 4 if dy == 6 else 3))
        cv.px(cx - 1, tie_y + 5, rc("yellow", 5))
        cv.px(cx, tie_y + 7, rc("yellow", 5))

    elif kind == "berbercane":
        # Woody twigs -> clusters of crimson-red berbercane berries
        cv.px(cx, tie_y + 3, rc("wood", 3))
        cv.px(cx - 1, tie_y + 3, rc("foliage", 3))
        cv.px(cx + 1, tie_y + 3, rc("wood", 2))
        for dy in range(4, 9):
            py = tie_y + dy
            span = 2 if 5 <= dy <= 7 else 1
            for dx in range(-span, span + 1):
                px = cx + dx
                if dy == 8 or dx == span:
                    cv.px(px, py, rc("maple", 1))
                elif (dx * 3 + dy) % 3 == 0:
                    cv.px(px, py, rc("red", 5 if dx <= 0 else 4))
                elif (dx + dy) % 2 == 0:
                    cv.px(px, py, rc("red", 3))
                else:
                    cv.px(px, py, rc("maple", 2))

    elif kind == "garlic":
        # Golden braided straw plait hung with plump ivory-cream garlic bulbs
        for dy in range(2, 5):
            cv.px(cx, tie_y + dy, rc("straw", 5 if dy % 2 == 0 else 3))
        bulbs = [
            (cx - 1, tie_y + 5), (cx + 1, tie_y + 5),
            (cx - 1, tie_y + 7), (cx + 1, tie_y + 7),
            (cx, tie_y + 9),
        ]
        for bx, by in bulbs:
            cv.px(bx - 1, by, rc("cream", 1))
            cv.px(bx, by, rc("white", 6))
            cv.px(bx + 1, by, rc("cream", 5))
            cv.px(bx + 2, by, rc("cream", 1))
            cv.px(bx, by + 1, rc("cream", 4))
            cv.px(bx + 1, by + 1, rc("cream", 2))
            cv.px(bx - 1, by + 1, rc("cream", 1))
        cv.px(cx, tie_y + 11, rc("straw", 2))  # Dried root whiskers

    elif kind == "sage":
        # Tapered smudge bundle of velvety silvery-green sage leaves
        for dy in range(3, 10):
            py = tie_y + dy
            span = 2 if 4 <= dy <= 7 else 1
            for dx in range(-span, span + 1):
                px = cx + dx
                if dy == 9 or dx == span:
                    cv.px(px, py, rc("midori", 0 if dy == 9 else 1))
                elif dx == -span:
                    cv.px(px, py, rc("midori", 5 if dy < 7 else 4))
                elif (dx + dy) % 2 == 0:
                    cv.px(px, py, rc("midori", 6 if dx <= 0 else 4))
                else:
                    cv.px(px, py, rc("moss", 3))


def build_herbalist_drying() -> None:
    """Rustic timber A-frame herbalist drying rack, 5 herbs, wicker basket & stone mortar (32x32px, 1f)."""
    cv = Canvas(32, 32)

    # 1. Grounded contact shadows under A-frame rack & right basket/mortar cluster
    draw_ground_shadow(cv, 12.0, 27.8, 10.6, 2.7, outer=rc("pavement", 1), inner=rc("ink", 0))
    draw_ground_shadow(cv, 25.0, 28.2, 6.2, 2.5, outer=rc("pavement", 1), inner=rc("ink", 0))

    # 2. Back A-frame struts & lower drying slat tray (3/4 depth)
    for y in range(5, 26):
        bx_l = 5 - ((y - 5) // 10)
        bx_r = 21 + ((y - 5) // 10)
        cv.px(bx_l, y, rc("darkwood", 2))
        cv.px(bx_l + 1, y, rc("darkwood", 1))
        cv.px(bx_r, y, rc("darkwood", 1))
        cv.px(bx_r + 1, y, rc("darkwood", 0))

    # Bottom wooden slat shelf (x=4..19, y=25..27) with drying roots
    cv.hline(4, 19, 25, rc("cedar", 4))
    cv.hline(4, 19, 26, rc("wood", 2))
    cv.hline(4, 19, 27, rc("darkwood", 0))
    # Small dried brown roots/mushrooms resting on bottom slat
    cv.hline(7, 9, 24, rc("cha", 4))
    cv.px(8, 23, rc("cream", 5))
    cv.hline(14, 16, 24, rc("cha", 3))

    # 3. Front timber A-frame legs & twin cedar crossbars (x=1..23, y=3..28)
    for y in range(3, 29):
        lx = 3 - ((y - 3) // 12)
        rx = 19 + ((y - 3) // 12)
        # Left front leg
        cv.px(lx - 1, y, rc("darkwood", 0))
        cv.px(lx, y, rc("cedar", 5 if y < 16 else 4))
        cv.px(lx + 1, y, rc("wood", 3))
        cv.px(lx + 2, y, rc("darkwood", 0))
        # Right front leg (above basket overlap)
        if y <= 25:
            cv.px(rx - 1, y, rc("darkwood", 0))
            cv.px(rx, y, rc("cedar", 4))
            cv.px(rx + 1, y, rc("wood", 2))
            cv.px(rx + 2, y, rc("darkwood", 0))

    # Upper cedar crossbar (x=1..23, y=4..5)
    cv.hline(1, 23, 4, rc("cedar", 5))
    cv.hline(1, 23, 5, rc("wood", 3))
    cv.px(1, 4, rc("darkwood", 1))
    cv.px(23, 5, rc("darkwood", 0))
    # Hemp lashings on upper crossbar joints
    for kx in (3, 19):
        cv.rect(kx, 4, kx + 1, 5, rc("straw", 4))
        cv.px(kx, 4, rc("straw", 5))

    # Upper 3 upside-down tied herb bundles (lavender, celandine, berbercane)
    _draw_herb_bundle(cv, 6, 4, "lavender")
    _draw_herb_bundle(cv, 11, 4, "celandine")
    _draw_herb_bundle(cv, 16, 4, "berbercane")

    # Mid-lower stepped cedar crossbar (x=2..20, y=14..15)
    cv.hline(2, 20, 14, rc("cedar", 5))
    cv.hline(2, 20, 15, rc("wood", 2))
    for kx in (3, 19):
        cv.px(kx, 14, rc("straw", 5))
        cv.px(kx + 1, 15, rc("straw", 3))

    # Lower 2 upside-down tied herb bundles (pale garlic braid & silvery-green sage)
    _draw_herb_bundle(cv, 7, 14, "garlic")
    _draw_herb_bundle(cv, 14, 14, "sage")

    # 4. Woven wicker basket filled with fresh cuttings (x=18..27, y=15..24)
    # Arched willow handle (x=21..24, y=13..15)
    cv.hline(21, 24, 13, rc("cedar", 5))
    cv.px(20, 14, rc("cedar", 4))
    cv.px(25, 14, rc("wood", 3))
    # Freshly harvested herbs & blossoms brimming inside basket top (y=15..17)
    for hx, hy, hc in (
        (20, 16, rc("foliage", 5)), (21, 15, rc("pink", 4)), (22, 16, rc("foliage", 4)),
        (23, 15, rc("yellow", 5)), (24, 16, rc("foliage", 5)), (25, 16, rc("red", 4)),
        (21, 16, rc("foliage", 3)), (23, 16, rc("midori", 4)),
    ):
        cv.px(hx, hy, hc)
    # Rolled 3/4 wicker rim (x=18..27, y=17..18)
    cv.hline(19, 26, 17, rc("straw", 5))
    cv.hline(18, 27, 18, rc("cedar", 4))
    cv.px(18, 17, rc("wood", 1))
    cv.px(27, 17, rc("wood", 0))
    # Checkered woven wicker body (x=19..26, y=19..24)
    for y in range(19, 25):
        for x in range(19, 27):
            if x == 19 or x == 26 or y == 24:
                cv.px(x, y, rc("wood", 0 if x == 26 or y == 24 else 1))
            elif x >= 25:
                cv.px(x, y, rc("wood", 2 if (x + y) % 2 == 0 else 1))
            elif (x + y) % 2 == 0:
                cv.px(x, y, rc("straw", 4 if x < 23 else 3))
            else:
                cv.px(x, y, rc("cedar", 3 if x < 23 else 2))

    # 5. Heavy stone mortar-and-pestle in front-right foreground (x=22..30, y=18..29)
    # Angled stone/hardwood pestle sticking up-right out of the mortar (x=27..31, y=18..22)
    cv.hline(29, 30, 18, rc("ibushi", 1))
    cv.px(28, 19, rc("ibushi", 1))
    cv.px(29, 19, rc("stone", 6))
    cv.px(30, 19, rc("stone", 4))
    cv.px(31, 19, rc("ibushi", 0))
    cv.px(27, 20, rc("ibushi", 1))
    cv.px(28, 20, rc("stone", 6))
    cv.px(29, 20, rc("stone", 4))
    cv.px(30, 20, rc("ibushi", 1))
    cv.px(27, 21, rc("stone", 5))
    cv.px(28, 21, rc("stone", 3))
    cv.px(29, 21, rc("ibushi", 0))
    cv.px(27, 22, rc("stone", 4))

    # Thick carved granite mortar bowl (x=22..30, y=22..29)
    # 3/4 elliptical stone rim & crushed green herbal paste inside
    cv.hline(23, 29, 22, rc("stone", 6))
    cv.px(22, 23, rc("stone", 5))
    cv.px(30, 23, rc("ibushi", 2))
    cv.hline(24, 28, 23, rc("green", 4))        # Crushed green herb paste
    cv.px(25, 23, rc("foliage", 5))
    cv.px(27, 23, rc("green", 2))
    cv.hline(23, 29, 24, rc("stone", 5))        # Front rim catchlight
    cv.px(29, 24, rc("ibushi", 3))

    # Rounded heavy granite belly & footed base (y=25..29)
    for y in range(25, 30):
        xa = 22 if y <= 27 else 23
        xb = 30 if y <= 27 else 29
        for x in range(xa, xb + 1):
            if x == xa or x == xb or y == 29:
                cv.px(x, y, rc("ibushi", 0 if (x == xb or y == 29) else 1))
            elif x <= 25:
                cv.px(x, y, rc("stone", 4 if y <= 26 else 3))
            elif x <= 27:
                cv.px(x, y, rc("ibushi", 3 if y <= 26 else 2))
            else:
                cv.px(x, y, rc("ibushi", 1))
    # Carved stone lug ears on mortar sides
    cv.px(21, 25, rc("stone", 4))
    cv.px(21, 26, rc("ibushi", 1))
    cv.px(30, 25, rc("ibushi", 2))

    save_png_kit("bd-v4-herbalist-drying", [cv], rep_frame=0)


def build_all() -> None:
    """Generate and mechanically verify all 5 Worker W12 Pack H monster_hunter sprites."""
    build_place_of_power()
    build_notice_board_contracts()
    build_witcher_camp_alchemy()
    build_swords_rack_silver()
    build_herbalist_drying()


if __name__ == "__main__":
    build_all()
