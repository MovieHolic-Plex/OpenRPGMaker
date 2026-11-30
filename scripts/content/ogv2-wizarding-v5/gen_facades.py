#!/usr/bin/env python3
"""Track 3: 18 Swappable Façade & Roof Addon Stamps for wizarding-ogv2-v5."""
from __future__ import annotations

import math
from pathlib import Path
from PIL import Image, ImageDraw

import common as _common
from common import Canvas, R, TRANSPARENT, hash2d, hx, save_png

_orig_verify_sprite = _common.verify_sprite


def _compat_verify_sprite(path: str | Path, allowed_rgb: set[tuple[int, int, int]] | None = None, **kwargs: object):
    if "check_pure_black" in kwargs:
        kwargs["forbid_pure_black"] = kwargs.pop("check_pure_black")
    return _orig_verify_sprite(path, allowed_rgb, **kwargs)  # type: ignore[arg-type]


_common.verify_sprite = _compat_verify_sprite

RGBA = tuple[int, int, int, int]

ALL_STEMS: tuple[str, ...] = (
    "wz-v5-win-gothic-lancet",
    "wz-v5-win-gothic-rose",
    "wz-v5-win-tudor-lattice",
    "wz-v5-win-arched-stone",
    "wz-v5-bay-tomes",
    "wz-v5-bay-potions",
    "wz-v5-bay-sweets",
    "wz-v5-bay-artifacts",
    "wz-v5-door-gothic-double",
    "wz-v5-door-castle-single",
    "wz-v5-door-shop-wood",
    "wz-v5-door-conservatory",
    "wz-v5-roof-dormer",
    "wz-v5-roof-chimney-stone",
    "wz-v5-roof-chimney-brick",
    "wz-v5-turret-cone-slate",
    "wz-v5-parapet-crenel",
    "wz-v5-sign-hanging-iron",
)


def _stone_tex(x: int, y: int, base_idx: int, seed: int = 1, ramp: str = "stone") -> RGBA:
    h = hash2d(x, y, seed)
    max_i = len(R_LEN[ramp]) - 1 if False else 6
    if ramp in ("kawara", "ibushi", "kuro", "cha", "midori", "aka"):
        max_i = 7
    elif ramp in ("ink",):
        max_i = 2
    elif ramp in ("darkwood", "coolwhite", "kinari", "flagstone", "floorwood", "soil", "straw", "moss", "red", "orange", "yellow", "green", "blue", "navy", "teal", "pink", "maple"):
        max_i = 5
    delta = 0
    if (h & 15) == 0:
        delta = 1
    elif (h & 15) == 1:
        delta = -1
    idx = max(0, min(max_i, base_idx + delta))
    return R(ramp, idx)


def _draw_stone_threshold(cv: Canvas, x0: int, x1: int, y0: int = 29) -> None:
    """Grounded 3/4 stone threshold step spanning [x0..x1] across y0..y0+2."""
    w = x1 - x0 + 1
    # Top sunlit tread (y0)
    cv.set(x0, y0, R("stone", 1))
    cv.set(x1, y0, R("stone", 0))
    for x in range(x0 + 1, x1):
        u = (x - x0) / max(1, w - 1)
        idx = 6 if u < 0.45 else (5 if u < 0.82 else 4)
        cv.set(x, y0, R("stone", idx))
    # Front stone riser (y0 + 1)
    cv.set(x0, y0 + 1, R("stone", 0))
    cv.set(x1, y0 + 1, R("stone", 0))
    for x in range(x0 + 1, x1):
        u = (x - x0) / max(1, w - 1)
        idx = 4 if u < 0.55 else (3 if u < 0.85 else 2)
        if (x - x0) in (w // 3, (2 * w) // 3):
            idx = max(1, idx - 2)
        cv.set(x, y0 + 1, R("stone", idx))
    # Grounded base edge (y0 + 2)
    for x in range(x0, x1 + 1):
        cv.set(x, y0 + 2, R("stone", 0) if x not in (x0, x1) else R("ink", 0))


# =============================================================================
# 1. wz-v5-win-gothic-lancet.png (16x32)
# =============================================================================
def gen_win_gothic_lancet() -> Canvas:
    cv = Canvas(16, 32)
    # Pointed lancet silhouette per row y=2..26
    arch_bounds: dict[int, tuple[int, int]] = {
        2: (7, 8),
        3: (6, 9),
        4: (5, 10),
        5: (4, 11),
        6: (3, 12),
        7: (3, 12),
        8: (2, 13),
        9: (2, 13),
    }
    for y in range(10, 27):
        arch_bounds[y] = (2, 13)

    glass_bounds: dict[int, tuple[int, int]] = {
        5: (7, 8),
        6: (6, 9),
        7: (5, 10),
        8: (5, 10),
        9: (4, 11),
    }
    for y in range(10, 27):
        glass_bounds[y] = (4, 11)

    # Stone arch & jambs with 3/4 top-left sunlight
    for y, (xl, xr) in arch_bounds.items():
        for x in range(xl, xr + 1):
            if x == xl or x == xr or y == 2:
                # Outer contour: sunlit dripstone on upper-left, dark stone on right
                if y <= 7 and x == xl and y > 2:
                    cv.set(x, y, R("stone", 1))
                else:
                    cv.set(x, y, R("stone", 0))
            elif x < 8:
                # Sunlit left stone jamb / hoodmold
                idx = 6 if (y <= 8 and x == xl + 1) else (5 if x == xl + 1 else 4)
                if y >= 11 and (y % 5 == 0):
                    idx = 3
                cv.set(x, y, _stone_tex(x, y, idx, seed=11))
            else:
                # Shaded right stone jamb
                idx = 3 if x < xr - 1 else 2
                if y >= 11 and (y % 5 == 2):
                    idx = 1
                cv.set(x, y, _stone_tex(x, y, idx, seed=12))

    # Carved keystone finial highlight at apex
    cv.set(7, 3, R("stone", 6))
    cv.set(8, 3, R("stone", 4))

    # Stained glass fill: sapphire border + glowing amber/gold core + Gothic Y-tracery
    for y, (gl, gr) in glass_bounds.items():
        for x in range(gl, gr + 1):
            # Inner stone 3/4 reveal on left edge & arch soffit
            if x == gl and y >= 9:
                cv.set(x, y, R("stone", 1))
                continue
            # Stained glass color pattern
            is_lead = ((x + y) % 4 == 0 and y >= 12)
            if y <= 9:
                # Upper trefoil / quatrefoil oculus
                if (x in (7, 8) and y in (6, 7)):
                    c = R("yellow", 5)
                elif (x in (6, 9) and y in (7, 8)):
                    c = R("orange", 4)
                else:
                    c = R("blue", 4 if x < 8 else 3)
            else:
                # Twin lancet lights below y=10: sapphire outer margin, warm amber/gold center
                if x in (5, 11) or y in (10, 25, 26):
                    c = R("blue", 4 if (y % 3 != 0) else 5)
                elif y in (15, 16, 21):
                    c = R("glass", 5 if x in (6, 9) else 4)
                else:
                    c = R("yellow", 5 if y in (13, 14, 18, 19) else 4)
                    if x in (6, 10) and (y % 2 == 1):
                        c = R("orange", 4)
                if is_lead:
                    c = R("blue", 2) if x in (5, 11) else R("orange", 2)
            cv.set(x, y, c)

    # Central Gothic stone mullion & Y-tracery branches
    for y in range(11, 27):
        cv.set(8, y, R("kuro", 1))
    cv.set(7, 10, R("kuro", 1))
    cv.set(9, 10, R("kuro", 1))
    cv.set(6, 9, R("kuro", 1))
    cv.set(10, 9, R("kuro", 1))
    # Horizontal saddle bars
    cv.hline(5, 11, 17, R("kuro", 2))
    cv.hline(5, 11, 22, R("kuro", 2))
    cv.set(8, 17, R("kuro", 1))
    cv.set(8, 22, R("kuro", 1))

    # Carved projecting 3/4 stone sill (y=27..29, x=1..14)
    cv.set(1, 27, R("stone", 1))
    cv.set(14, 27, R("stone", 0))
    for x in range(2, 14):
        cv.set(x, 27, R("stone", 6 if x < 10 else 5))
    cv.set(1, 28, R("stone", 0))
    cv.set(14, 28, R("stone", 0))
    for x in range(2, 14):
        cv.set(x, 28, R("stone", 4 if x < 9 else (3 if x < 12 else 2)))
    cv.set(7, 28, R("stone", 2))
    # Underside corbelled shadow (y=29, x=2..13)
    for x in range(2, 14):
        cv.set(x, 29, R("stone", 0) if x in (2, 13) else R("stone", 1 if x in (4, 11) else 0))
    return cv


# =============================================================================
# 2. wz-v5-win-gothic-rose.png (32x32)
# =============================================================================
def gen_win_gothic_rose() -> Canvas:
    cv = Canvas(32, 32)
    cx, cy = 15.5, 15.5

    for y in range(2, 30):
        for x in range(2, 30):
            dx = x - cx
            dy = y - cy
            r = math.hypot(dx, dy)
            if r > 14.05:
                continue

            ang = math.atan2(dy, dx)  # [-pi, pi], top-left is around -3*pi/4
            light_dot = (-dx * 0.72 - dy * 0.69) / max(0.001, r)

            if r >= 13.15:
                # Crisp dark stone outer boundary
                cv.set(x, y, R("stone", 0))
            elif r >= 10.65:
                # Carved limestone outer ring (sunlit top-left, shaded bottom-right)
                ring_band = r - 10.65
                if light_dot > 0.45:
                    idx = 6 if ring_band > 1.1 else 5
                elif light_dot > 0.0:
                    idx = 5 if ring_band > 1.1 else 4
                elif light_dot > -0.45:
                    idx = 3
                else:
                    idx = 2 if ring_band > 1.1 else 1
                # Subtle radial stone joint ticks at 8 octants
                oct_mod = abs(((ang / math.pi) * 4.0) - round((ang / math.pi) * 4.0))
                if oct_mod < 0.055 and 11.2 <= r <= 12.8:
                    idx = max(1, idx - 2)
                cv.set(x, y, _stone_tex(x, y, idx, seed=21))
            elif r >= 9.55:
                # Deep 3/4 recessed stone inner reveal: dark shadow at top-left, sunlit sill at bottom-right!
                if light_dot > 0.15:
                    cv.set(x, y, R("ink", 0))
                elif light_dot > -0.25:
                    cv.set(x, y, R("stone", 1))
                else:
                    cv.set(x, y, R("stone", 5 if light_dot < -0.6 else 4))
            elif r <= 2.35:
                # Central golden-ruby rose hub
                if r <= 1.15:
                    cv.set(x, y, R("yellow", 5))
                elif r <= 1.85:
                    cv.set(x, y, R("red", 4))
                else:
                    cv.set(x, y, R("kuro", 1))
            else:
                # Perfectly symmetric 8-fold Gothic rose tracery & jewel petals
                adx, ady = abs(dx), abs(dy)
                on_cardinal = (adx < 0.55) or (ady < 0.55)
                on_diag = abs(adx - ady) < 0.62
                # Sector index 0..7 for jewel color assignment
                norm = (ang + math.pi) / (2.0 * math.pi)
                sec = int(norm * 8.0) % 8
                frac = (norm * 8.0) - math.floor(norm * 8.0)
                cusp_r = 7.5 + 1.35 * math.sin(frac * math.pi)

                is_tracery = (
                    on_cardinal
                    or (on_diag and r >= 3.2)
                    or abs(r - 5.15) < 0.42
                    or (cusp_r <= r <= cusp_r + 0.82)
                )
                if is_tracery:
                    cv.set(x, y, R("stone", 2) if r > 7.6 and light_dot < 0 else R("kuro", 1))
                    continue

                if r > cusp_r + 0.82:
                    eye_cols = (R("yellow", 5), R("glass", 5), R("red", 4), R("green", 4))
                    cv.set(x, y, eye_cols[sec % 4])
                elif r < 5.15:
                    inner_cols = (
                        R("yellow", 5),
                        R("red", 4),
                        R("blue", 5),
                        R("green", 5),
                        R("orange", 4),
                        R("red", 5),
                        R("glass", 5),
                        R("teal", 5),
                    )
                    cv.set(x, y, inner_cols[sec])
                else:
                    core = (0.24 < frac < 0.76) and (5.8 <= r <= 7.2)
                    if sec in (0, 4):
                        cv.set(x, y, R("red", 5 if core else 3))
                    elif sec in (2, 6):
                        cv.set(x, y, R("blue", 5 if core else 3))
                    elif sec in (1, 5):
                        cv.set(x, y, R("yellow", 5) if core else R("orange", 4))
                    else:
                        cv.set(x, y, R("green", 5 if core else 3))

    # 4 subtle carved cardinal stone bosses at outer ring
    for bx, by, idx in ((15, 2, 6), (16, 2, 5), (2, 15, 6), (2, 16, 5), (29, 15, 2), (29, 16, 1), (15, 29, 2), (16, 29, 1)):
        cv.set(bx, by, R("stone", idx))
    return cv


# =============================================================================
# 3. wz-v5-win-tudor-lattice.png (16x32)
# =============================================================================
def gen_win_tudor_lattice() -> Canvas:
    cv = Canvas(16, 32)
    # Carved dark oak cornice lintel (y=2..5, x=1..14)
    cv.set(1, 2, R("darkwood", 0))
    cv.set(14, 2, R("darkwood", 0))
    for x in range(2, 14):
        cv.set(x, 2, R("wood", 5 if x < 9 else 4))
    cv.fill_rect(1, 3, 14, 2, R("darkwood", 2))
    cv.hline(2, 11, 3, R("darkwood", 4))
    cv.set(1, 3, R("darkwood", 0))
    cv.set(14, 3, R("darkwood", 0))
    cv.set(1, 4, R("darkwood", 0))
    cv.set(14, 4, R("darkwood", 0))
    # Oak dowel pegs
    cv.set(3, 4, R("cedar", 5))
    cv.set(12, 4, R("cedar", 4))
    # Eave shadow bar under lintel
    cv.hline(2, 13, 5, R("darkwood", 0))

    # Outer dark oak window frame (y=6..23, x=2..13)
    cv.fill_rect(2, 6, 12, 18, R("darkwood", 1))
    cv.vline(2, 6, 23, R("darkwood", 0))
    cv.vline(3, 6, 23, R("darkwood", 3))  # 3/4 sunlit left timber bevel
    cv.vline(12, 6, 23, R("darkwood", 2))
    cv.vline(13, 6, 23, R("darkwood", 0))

    # Twin casement panes: x=4..6 and x=9..11, y=6..11 (upper) & y=13..22 (lower)
    for px0, px1 in ((4, 6), (9, 11)):
        for y in range(6, 23):
            if y == 12:
                continue
            for x in range(px0, px1 + 1):
                # Warm candlelit gradient (brightest around y=16..20)
                dist = abs(y - 18) + (0 if x == px0 + 1 else 1)
                if y == 6:
                    c = R("orange", 2)  # recessed top shadow
                elif dist <= 2:
                    c = R("cream", 6) if (x == px0 + 1 and y == 18) else R("yellow", 5)
                elif dist <= 5:
                    c = R("yellow", 4)
                elif dist <= 8:
                    c = R("orange", 4)
                else:
                    c = R("orange", 3)
                # Crisp diagonal diamond-lead lattice cames
                if ((x + y) % 4 == 0) or ((x - y) % 4 == 0 and y % 2 == 1):
                    c = R("orange", 2) if dist <= 5 else R("wood", 2)
                cv.set(x, y, c)

    # Central vertical oak mullion (x=7..8) & horizontal transom (y=12)
    cv.vline(7, 6, 23, R("darkwood", 3))
    cv.vline(8, 6, 23, R("darkwood", 1))
    cv.hline(3, 12, 12, R("darkwood", 2))
    cv.hline(3, 12, 23, R("darkwood", 2))

    # Lush tiny greenery & blossoms in window sill box (y=22..25)
    greenery_pts = [
        (2, 24, R("foliage", 2)), (3, 23, R("foliage", 4)), (3, 24, R("foliage", 3)),
        (4, 22, R("foliage", 5)), (4, 23, R("foliage", 4)), (4, 24, R("foliage", 2)),
        (5, 23, R("foliage", 6)), (5, 24, R("foliage", 3)),
        (6, 22, R("foliage", 5)), (6, 23, R("foliage", 3)), (6, 24, R("foliage", 1)),
        (7, 23, R("foliage", 4)), (7, 24, R("foliage", 2)),
        (8, 22, R("foliage", 5)), (8, 23, R("foliage", 4)), (8, 24, R("foliage", 2)),
        (9, 23, R("foliage", 6)), (9, 24, R("foliage", 3)),
        (10, 22, R("foliage", 4)), (10, 23, R("foliage", 3)), (10, 24, R("foliage", 1)),
        (11, 23, R("foliage", 4)), (11, 24, R("foliage", 2)),
        (12, 23, R("foliage", 3)), (12, 24, R("foliage", 1)),
        (13, 24, R("foliage", 1)),
    ]
    for gx, gy, gc in greenery_pts:
        cv.set(gx, gy, gc)
    # Tiny herb blossoms
    cv.set(5, 22, R("red", 4))
    cv.set(9, 22, R("yellow", 5))
    cv.set(11, 22, R("pink", 4))

    # Carved wooden sill planter box (y=25..29, x=1..14)
    cv.set(1, 25, R("darkwood", 0))
    cv.set(14, 25, R("darkwood", 0))
    for x in range(2, 14):
        cv.set(x, 25, R("wood", 5 if x < 10 else 4))
    for y in (26, 27):
        cv.set(1, y, R("darkwood", 0))
        cv.set(2, y, R("wood", 4))
        for x in range(3, 12):
            cv.set(x, y, R("darkwood", 3 if y == 26 else 2))
        cv.set(12, y, R("darkwood", 1))
        cv.set(13, y, R("darkwood", 1))
        cv.set(14, y, R("darkwood", 0))
    # Carved inset groove on box front
    cv.hline(4, 6, 26, R("wood", 4))
    cv.hline(9, 11, 26, R("wood", 3))
    cv.hline(2, 13, 28, R("darkwood", 0))
    # Twin carved wooden corbel brackets at y=29
    for bx in (3, 4, 11, 12):
        cv.set(bx, 29, R("darkwood", 1 if bx in (3, 11) else 0))
    return cv


# =============================================================================
# 4. wz-v5-win-arched-stone.png (16x16)
# =============================================================================
def gen_win_arched_stone() -> Canvas:
    cv = Canvas(16, 16)
    arch_rows: dict[int, tuple[int, int]] = {
        1: (6, 9),
        2: (4, 11),
        3: (3, 12),
    }
    for y in range(4, 12):
        arch_rows[y] = (3, 12)

    for y, (xl, xr) in arch_rows.items():
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 1:
                cv.set(x, y, R("stone", 0))
            elif x < 8:
                cv.set(x, y, R("stone", 5 if x == xl + 1 else 4))
            else:
                cv.set(x, y, R("stone", 3 if x < xr - 1 else 2))

    # Keystone highlight
    cv.set(7, 2, R("stone", 6))
    cv.set(8, 2, R("stone", 5))

    # Arched warm mullioned glass (y=4..11, x=5..10)
    for y in range(4, 12):
        gl, gr = (6, 9) if y == 4 else (5, 10)
        for x in range(gl, gr + 1):
            if x == gl and y >= 5:
                # Subtle 3/4 left reveal shadow on y=4..5, warm glow inside
                pass
            if y == 4:
                c = R("orange", 3)
            elif y in (6, 9):
                c = R("yellow", 5) if x in (6, 9) else R("yellow", 4)
            else:
                c = R("yellow", 4) if x < 8 else R("orange", 4)
            cv.set(x, y, c)
    # 3/4 recessed top-left soffit shadow inside window
    cv.set(5, 5, R("orange", 2))
    cv.set(6, 4, R("orange", 2))
    # Iron/wood cross mullions
    cv.vline(7, 4, 11, R("darkwood", 1))
    cv.hline(5, 10, 7, R("darkwood", 1))
    cv.set(6, 5, R("cream", 6))  # warm glass glint

    # Projecting 3/4 stone sill (y=12..14, x=2..13)
    cv.set(2, 12, R("stone", 1))
    cv.set(13, 12, R("stone", 0))
    for x in range(3, 13):
        cv.set(x, 12, R("stone", 6 if x < 9 else 5))
    cv.set(2, 13, R("stone", 0))
    cv.set(13, 13, R("stone", 0))
    for x in range(3, 13):
        cv.set(x, 13, R("stone", 4 if x < 9 else 2))
    for x in range(4, 12):
        cv.set(x, 14, R("stone", 0))
    return cv


# =============================================================================
# Shared 3/4 Projecting Bay Shopfront Shell (32x32) for #5, #6, #7, #8
# =============================================================================
def _draw_bay_shell(
    cv: Canvas,
    *,
    hood_ramp: str,
    hood_rib_ramp: str,
    hood_rib_idx: tuple[int, int],
    frame_ramp: str,
    frame_idxs: tuple[int, int, int, int],  # (outline, dark, mid, sunlit)
    skirt_panel_ramp: str,
    skirt_panel_idxs: tuple[int, int, int],  # (shadow, mid, hi)
    sill_ramp: str = "stone",
    valance_color: RGBA | None = None,
    brass_accents: bool = False,
) -> None:
    """
    Draws a projecting 3/4 bay window shell in 32x32 with transparent outer margins:
    - y=1..6: sloped 3/4 trapezoid hood widening from x=5..26 out to x=1..30
    - y=7..9: moulded cornice fascia (front x=5..26 projecting forward of side returns)
    - y=10..22: 3-facet bay frame (angled left pane x=3..4, central display x=7..24, angled right pane x=27..28)
    - y=23..30: 3/4 sill + wainscoted lower wood panel skirt + corbelled base
    """
    f_out, f_dark, f_mid, f_lit = frame_idxs
    max_hood = 7 if hood_ramp in ("kawara", "ibushi", "kuro", "cha", "midori", "aka") else 5

    # 1. Sloped 3/4 bay hood (y=1..6)
    hood_spans = {
        1: (5, 26),
        2: (4, 27),
        3: (3, 28),
        4: (2, 29),
        5: (1, 30),
        6: (1, 30),
    }
    for y, (xl, xr) in hood_spans.items():
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 1:
                if y == 1 and xl < x < xr:
                    # Top flashing crease against wall
                    cv.set(x, y, R(hood_ramp, min(max_hood, 4 if x < 18 else 2)))
                else:
                    cv.set(x, y, R(frame_ramp, f_out))
                continue
            u = (x - xl) / max(1, xr - xl)
            # 3/4 facets: left angled cheek (u<0.18) brightest, front slope (0.18..0.82) lit->mid, right cheek (u>0.82) shaded
            if u < 0.18:
                hi = min(max_hood, max_hood - (0 if y < 5 else 1))
            elif u < 0.52:
                hi = min(max_hood, max_hood - 1)
            elif u < 0.82:
                hi = max(1, max_hood - 2)
            else:
                hi = max(1, max_hood - 4)
            c = R(hood_ramp, hi)
            # Standing-seam ribs on front hood
            if x in (6, 11, 16, 20, 25) and y >= 2:
                c = R(hood_rib_ramp, hood_rib_idx[0] if x < 17 else hood_rib_idx[1])
            elif y == 6:
                c = R(hood_ramp, max(1, hi - 1))
            cv.set(x, y, c)

    # 2. Moulded cornice fascia (y=7..9, x=1..30)
    for x in range(1, 31):
        if x in (1, 30):
            cv.set(x, 7, R(frame_ramp, f_out))
            if x == 1:
                cv.set(x, 8, R(frame_ramp, f_out))
            continue
        is_left_cheek = x < 6
        is_right_cheek = x > 25
        if valance_color is not None and y == 6:
            pass
        # y=7 bright cornice trim
        if is_left_cheek:
            cv.set(x, 7, R(frame_ramp, f_lit))
            cv.set(x, 8, R(frame_ramp, f_mid))
        elif is_right_cheek:
            cv.set(x, 7, R(frame_ramp, f_mid))
            cv.set(x, 8, R(frame_ramp, f_dark))
        else:
            cv.set(x, 7, valance_color if (valance_color and x % 2 == 0) else R(frame_ramp, f_lit))
            cv.set(x, 8, R(frame_ramp, f_mid))
    cv.set(30, 8, R(frame_ramp, f_out))
    # y=9 recessed shadow under cornice (side cheeks step in to x=2..29)
    for x in range(2, 30):
        cv.set(x, 9, R(frame_ramp, f_out if x in (2, 29) else f_dark))
    if brass_accents:
        for bx in (6, 15, 16, 25):
            cv.set(bx, 8, R("yellow", 4 if bx < 20 else 3))

    # 3. 3-Facet Glazing Posts & Side Angled Panes (y=10..22, x=2..29)
    for y in range(10, 23):
        # Outer posts x=2 and x=29
        cv.set(2, y, R(frame_ramp, f_out))
        cv.set(29, y, R(frame_ramp, f_out))
        # Corner mullions separating side panes & central showcase: x=5..6 and x=25..26
        cv.set(5, y, R(frame_ramp, f_lit))
        cv.set(6, y, R(frame_ramp, f_dark))
        cv.set(25, y, R(frame_ramp, f_mid))
        cv.set(26, y, R(frame_ramp, f_dark))
        # Left angled narrow glass pane (x=3..4) & right angled glass pane (x=27..28)
        cv.set(3, y, R("yellow", 4 if y > 12 else 3))
        cv.set(4, y, R("orange", 4 if y > 13 else 3))
        cv.set(27, y, R("orange", 3 if y > 12 else 2))
        cv.set(28, y, R("orange", 2 if y > 13 else 1))
        if y == 13:
            # Transom bar across side panes
            cv.set(3, y, R(frame_ramp, f_mid))
            cv.set(4, y, R(frame_ramp, f_mid))
            cv.set(27, y, R(frame_ramp, f_dark))
            cv.set(28, y, R(frame_ramp, f_dark))

    # 4. Projecting 3/4 Sill (y=23, x=1..30) + Lower Panel Skirt (y=24..28, x=2..29) + Corbel Base (y=29..30)
    cv.set(1, 23, R(sill_ramp, 1))
    cv.set(30, 23, R(sill_ramp, 0))
    max_sill = 6 if sill_ramp in ("stone", "cream", "wood", "cedar") else 5
    for x in range(2, 30):
        idx = max_sill if x < 20 else (max_sill - 1 if x < 26 else max(2, max_sill - 3))
        cv.set(x, 23, R(sill_ramp, idx))

    p_sh, p_mid, p_hi = skirt_panel_idxs
    for y in range(24, 29):
        for x in range(2, 30):
            if x in (2, 29) or y == 28:
                cv.set(x, y, R(frame_ramp, f_out))
            elif x in (5, 6, 25, 26) or y == 24:
                cv.set(x, y, R(frame_ramp, f_lit if x == 5 else (f_mid if x < 25 else f_dark)))
            elif x in (3, 4):
                # Left angled skirt panel (sunlit)
                cv.set(x, y, R(skirt_panel_ramp, p_hi if y == 25 else p_mid))
            elif x in (27, 28):
                # Right angled skirt panel (shaded)
                cv.set(x, y, R(skirt_panel_ramp, p_sh))
            else:
                # Two recessed front panels: x=8..14 and x=17..23
                if x in (7, 15, 16, 24):
                    cv.set(x, y, R(frame_ramp, f_mid if x < 20 else f_dark))
                elif y == 25:
                    cv.set(x, y, R(skirt_panel_ramp, p_hi))
                elif y == 26:
                    cv.set(x, y, R(skirt_panel_ramp, p_mid))
                else:
                    cv.set(x, y, R(skirt_panel_ramp, p_sh))

    if brass_accents:
        for bx in (5, 15, 16, 25):
            cv.set(bx, 24, R("yellow", 4 if bx < 20 else 3))

    # Tapered corbel apron at y=29..30 so bay mounts cleanly onto any wall
    for x in range(4, 28):
        cv.set(x, 29, R(frame_ramp, f_out if x in (4, 27) else f_dark))
    for bx in (5, 6, 7, 15, 16, 24, 25, 26):
        cv.set(bx, 30, R(frame_ramp, f_out))


# =============================================================================
# 5. wz-v5-bay-tomes.png (32x32)
# =============================================================================
def gen_bay_tomes() -> Canvas:
    cv = Canvas(32, 32)
    _draw_bay_shell(
        cv,
        hood_ramp="teal",
        hood_rib_ramp="orange",
        hood_rib_idx=(4, 2),
        frame_ramp="darkwood",
        frame_idxs=(0, 1, 3, 5),
        skirt_panel_ramp="wood",
        skirt_panel_idxs=(2, 3, 4),
        sill_ramp="wood",
        brass_accents=True,
    )
    # Central showcase interior (x=7..24, y=10..22): warm library + reading deck
    for y in range(10, 23):
        for x in range(7, 25):
            if y == 10:
                cv.set(x, y, R("darkwood", 0))
            elif y >= 21:
                cv.set(x, y, R("wood", 4 if y == 21 else 2))
            else:
                # Warm candlelit library backdrop
                d = abs(x - 16) + abs(y - 16)
                cv.set(x, y, R("yellow", 3) if d < 5 else (R("orange", 2) if d < 9 else R("darkwood", 2)))

    # Subtle upper muntin transom at y=12 + glass glint
    cv.hline(7, 24, 12, R("darkwood", 2))
    cv.set(8, 11, R("coolwhite", 4))
    cv.set(9, 11, R("glass", 5))
    cv.set(8, 13, R("cream", 6))

    # LEFT (x=8..12, y=14..20): Stacked leather spellbooks with gilt bands & cream page edges
    # Bottom thick crimson folio (y=19..20, x=8..12)
    cv.hline(8, 12, 19, R("red", 4))
    cv.hline(8, 12, 20, R("red", 2))
    cv.set(11, 19, R("cream", 5))
    cv.set(9, 19, R("yellow", 5))
    # Forest grimoire (y=17..18, x=8..12)
    cv.hline(8, 11, 17, R("green", 3))
    cv.hline(8, 11, 18, R("cream", 5))
    cv.set(8, 18, R("green", 2))
    cv.set(10, 17, R("yellow", 4))
    # Navy spellbook (y=15..16, x=8..11)
    cv.hline(8, 11, 15, R("navy", 4))
    cv.hline(8, 11, 16, R("navy", 2))
    cv.set(9, 15, R("yellow", 5))
    cv.set(11, 16, R("cream", 6))
    # Top russet leather pocket book (y=14, x=9..11)
    cv.hline(9, 11, 14, R("cha", 5))

    # CENTER (x=13..19, y=14..21): Open tome on angled wooden/brass lectern!
    # Lectern stand
    cv.vline(16, 19, 21, R("yellow", 3))
    cv.hline(14, 18, 21, R("yellow", 4))
    # Open book leather cover edge
    cv.hline(13, 19, 19, R("maple", 2))
    cv.set(13, 16, R("maple", 3))
    cv.set(13, 17, R("maple", 2))
    cv.set(13, 18, R("maple", 2))
    cv.set(19, 16, R("maple", 2))
    cv.set(19, 17, R("maple", 1))
    cv.set(19, 18, R("maple", 1))
    # Open parchment pages (left page x=14..15, center spine x=16, right page x=17..18, y=15..18)
    for py in range(15, 19):
        cv.set(14, py, R("cream", 6))
        cv.set(15, py, R("cream", 5))
        cv.set(16, py, R("cream", 3))  # spine crease
        cv.set(17, py, R("cream", 5))
        cv.set(18, py, R("cream", 4))
    # Tiny illuminated arcane diagram dots (zero text!)
    cv.set(14, 16, R("red", 4))
    cv.set(15, 17, R("blue", 4))
    cv.set(17, 16, R("yellow", 4))
    cv.set(18, 17, R("teal", 3))

    # RIGHT (x=20..23, y=14..20): Rolled parchment scrolls in leather barrel & ribboned scroll
    # Scroll barrel (x=20..22, y=17..20)
    cv.fill_rect(20, 17, 3, 4, R("cha", 3))
    cv.vline(20, 17, 20, R("cha", 5))
    cv.hline(20, 22, 18, R("yellow", 4))
    # Standing parchment rolls sticking out (y=14..16)
    cv.vline(20, 14, 16, R("cream", 6))
    cv.vline(21, 15, 16, R("straw", 4))
    cv.vline(22, 13, 16, R("cream", 5))
    cv.set(22, 15, R("red", 4))  # crimson wax/ribbon band
    # Horizontal scroll resting at x=23, y=18..20
    cv.vline(23, 16, 20, R("cream", 4))
    cv.set(23, 18, R("red", 4))
    return cv


# =============================================================================
# 6. wz-v5-bay-potions.png (32x32)
# =============================================================================
def gen_bay_potions() -> Canvas:
    cv = Canvas(32, 32)
    _draw_bay_shell(
        cv,
        hood_ramp="kawara",
        hood_rib_ramp="kuro",
        hood_rib_idx=(4, 1),
        frame_ramp="kuro",
        frame_idxs=(0, 1, 2, 4),
        skirt_panel_ramp="ibushi",
        skirt_panel_idxs=(1, 2, 3),
        sill_ramp="stone",
        brass_accents=False,
    )
    # Dark apothecary interior (x=7..24, y=10..22) so glowing flasks shine vividly
    for y in range(10, 23):
        for x in range(7, 25):
            cv.set(x, y, R("ink", 0 if y in (10, 17) else (1 if (x + y) % 3 else 2)))
    # Wooden apothecary shelf at y=16 & bottom counter y=22
    cv.hline(7, 24, 16, R("wood", 3))
    cv.hline(7, 24, 22, R("wood", 3))
    # Side panes tinted emerald/violet glow for apothecary mood
    for y in range(10, 23):
        if y != 13:
            cv.set(3, y, R("green", 3 if y < 16 else 4))
            cv.set(4, y, R("teal", 3))
            cv.set(27, y, R("pink", 3))
            cv.set(28, y, R("ink", 2))

    # TOP SHELF (resting on y=15):
    # 1) Glowing Emerald round flask (x=8..11, y=11..15)
    cv.hline(9, 10, 11, R("cedar", 4))  # cork
    cv.hline(9, 10, 12, R("glass", 5))  # neck
    cv.fill_rect(8, 13, 4, 3, R("green", 4))
    cv.vline(11, 13, 15, R("green", 2))
    cv.set(9, 14, R("green", 5))
    cv.set(8, 13, R("white", 6))  # specular

    # 2) Glowing Amethyst slender vial (x=14..16, y=11..15)
    cv.set(15, 11, R("cedar", 5))
    cv.fill_rect(14, 12, 3, 4, R("pink", 4))
    cv.vline(16, 12, 15, R("ink", 2))
    cv.set(15, 13, R("pink", 5))
    cv.set(14, 12, R("white", 6))

    # 3) Glowing Golden elixir flask (x=19..22, y=11..15)
    cv.hline(20, 21, 11, R("cedar", 4))
    cv.hline(20, 21, 12, R("glass", 5))
    cv.fill_rect(19, 13, 4, 3, R("yellow", 4))
    cv.set(20, 14, R("yellow", 5))
    cv.vline(22, 13, 15, R("orange", 3))
    cv.set(19, 13, R("white", 6))

    # BOTTOM SHELF (resting on y=21):
    # 1) Bulbous Amethyst potion carafe (x=8..12, y=17..21)
    cv.set(10, 17, R("cedar", 4))
    cv.hline(9, 11, 18, R("pink", 3))
    cv.fill_rect(8, 19, 5, 3, R("pink", 4))
    cv.vline(12, 19, 21, R("ink", 2))
    cv.set(9, 20, R("pink", 5))
    cv.set(10, 20, R("pink", 5))
    cv.set(8, 19, R("white", 6))

    # 2) Golden Sun-Drop jar (x=14..17, y=18..21)
    cv.hline(15, 16, 17, R("coolwhite", 4))
    cv.fill_rect(14, 18, 4, 4, R("yellow", 5))
    cv.vline(17, 18, 21, R("orange", 4))
    cv.hline(14, 17, 21, R("orange", 4))
    cv.set(14, 18, R("white", 6))

    # 3) Tall Emerald diamond bottle (x=19..23, y=17..21)
    cv.hline(20, 21, 17, R("cedar", 5))
    cv.hline(20, 22, 18, R("green", 3))
    cv.fill_rect(19, 19, 5, 3, R("green", 4))
    cv.set(20, 19, R("green", 5))
    cv.set(21, 20, R("green", 5))
    cv.vline(23, 19, 21, R("green", 2))
    cv.set(19, 19, R("white", 6))
    return cv


# =============================================================================
# 7. wz-v5-bay-sweets.png (32x32)
# =============================================================================
def gen_bay_sweets() -> Canvas:
    cv = Canvas(32, 32)
    _draw_bay_shell(
        cv,
        hood_ramp="teal",
        hood_rib_ramp="cream",
        hood_rib_idx=(5, 4),
        frame_ramp="midori",
        frame_idxs=(1, 2, 4, 6),
        skirt_panel_ramp="cream",
        skirt_panel_idxs=(3, 5, 6),
        sill_ramp="cream",
        valance_color=R("cream", 6),
        brass_accents=False,
    )
    # Pastel pink/mint trim accent on lower skirt inset
    cv.hline(8, 14, 26, R("pink", 4))
    cv.hline(17, 23, 26, R("pink", 4))

    # Warm caramel-wood sweetshop interior backdrop (x=7..24, y=10..22) so pastel jars & cake POP!
    for y in range(10, 23):
        for x in range(7, 25):
            if y == 10:
                cv.set(x, y, R("wood", 2))
            else:
                cv.set(x, y, R("wood", 3) if (x + y) % 3 == 0 else R("orange", 2))
    cv.hline(7, 24, 15, R("cedar", 5))
    cv.hline(7, 24, 22, R("cedar", 5))

    # TOP SHELF (y=10..14): Three glass candy jars (pink, yellow, teal)
    jars = [
        (8, "pink", 4, 5, 2),
        (14, "yellow", 4, 5, 2),
        (20, "teal", 4, 5, 2),
    ]
    for jx, jramp, c_mid, c_hi, c_sh in jars:
        cv.hline(jx + 1, jx + 2, 10, R("white", 6))  # glass knob lid
        cv.hline(jx, jx + 3, 11, R("coolwhite", 4))
        cv.fill_rect(jx, 12, 4, 3, R(jramp, c_mid))
        cv.set(jx + 1, 13, R(jramp, c_hi))
        cv.vline(jx + 3, 12, 14, R(jramp, c_sh))
        cv.set(jx, 12, R("white", 6))

    # BOTTOM DISPLAY (y=16..21):
    # 1) Stacked ribboned sweet boxes on left (x=8..12, y=17..21)
    # Bottom mint box (x=8..12, y=19..21)
    cv.fill_rect(8, 19, 5, 3, R("teal", 4))
    cv.hline(8, 12, 19, R("teal", 5))
    cv.vline(10, 19, 21, R("red", 4))  # ribbon
    # Top pink sweet box + gold bow (x=8..11, y=17..18)
    cv.fill_rect(8, 17, 4, 2, R("pink", 4))
    cv.vline(10, 17, 18, R("yellow", 5))
    cv.set(9, 16, R("red", 4))
    cv.set(11, 16, R("red", 4))

    # 2) Center 3-tiered frosted cake on pedestal (x=13..19, y=16..21)
    cv.hline(14, 18, 21, R("coolwhite", 3))  # cake stand base
    cv.set(16, 21, R("coolwhite", 5))
    # Bottom cake tier (x=13..19, y=19..20)
    cv.hline(13, 19, 19, R("white", 6))      # white frosting drip
    cv.hline(13, 19, 20, R("pink", 4))       # strawberry sponge
    cv.set(19, 20, R("pink", 2))
    # Upper cake tier (x=14..18, y=17..18)
    cv.hline(14, 18, 17, R("white", 6))
    cv.hline(14, 18, 18, R("cha", 5))
    cv.set(16, 16, R("red", 4))              # bright cherry topper!

    # 3) Right striped candy jar (x=20..23, y=17..21)
    cv.hline(21, 22, 17, R("coolwhite", 5))
    for cy_i in range(18, 22):
        stripe = "pink" if cy_i % 2 == 0 else "teal"
        cv.hline(20, 23, cy_i, R(stripe, 4))
        cv.set(23, cy_i, R(stripe, 2))
    cv.set(20, 18, R("white", 6))
    return cv


# =============================================================================
# 8. wz-v5-bay-artifacts.png (32x32)
# =============================================================================
def gen_bay_artifacts() -> Canvas:
    cv = Canvas(32, 32)
    _draw_bay_shell(
        cv,
        hood_ramp="aka",
        hood_rib_ramp="yellow",
        hood_rib_idx=(5, 3),
        frame_ramp="cha",
        frame_idxs=(0, 1, 2, 4),
        skirt_panel_ramp="aka",
        skirt_panel_idxs=(1, 2, 3),
        sill_ramp="wood",
        brass_accents=True,
    )
    # Deep velvet-plum & dark mahogany curio interior (x=7..24, y=10..22)
    for y in range(10, 23):
        for x in range(7, 25):
            if y >= 21:
                cv.set(x, y, R("cha", 3 if y == 21 else 2))
            else:
                cv.set(x, y, R("ink", 1 if (11 <= x <= 20 and 12 <= y <= 19) else 0))
    # Subtle glass glint
    cv.set(8, 11, R("coolwhite", 4))
    cv.set(9, 11, R("glass", 5))

    # 1) LEFT (x=8..13, y=12..21): Golden brass armillary sphere!
    # Outer brass meridian circle (center ~10.5, 15.5, r=2.8)
    arm_ring = [
        (9, 13), (10, 13), (11, 13),
        (8, 14), (12, 14),
        (8, 15), (13, 15),
        (8, 16), (13, 16),
        (8, 17), (12, 17),
        (9, 18), (10, 18), (11, 18),
    ]
    for ax, ay in arm_ring:
        cv.set(ax, ay, R("yellow", 5 if ax <= 10 and ay <= 16 else 3))
    # Tilted ecliptic brass band + central celestial core
    cv.hline(8, 13, 15, R("orange", 4))
    cv.set(9, 16, R("yellow", 4))
    cv.set(11, 14, R("yellow", 5))
    cv.set(10, 15, R("blue", 5))  # tiny sapphire earth bead at center
    # Turned brass stand (y=19..21)
    cv.set(10, 19, R("yellow", 3))
    cv.set(11, 19, R("orange", 3))
    cv.hline(9, 12, 20, R("yellow", 4))
    cv.hline(9, 12, 21, R("orange", 3))

    # 2) CENTER (x=14..18, y=14..21): Glowing crystal scrying orb on claw stand!
    orb_pts = [
        (15, 14, R("glass", 5)), (16, 14, R("glass", 6)), (17, 14, R("glass", 4)),
        (14, 15, R("glass", 5)), (15, 15, R("white", 6)), (16, 15, R("glass", 6)), (17, 15, R("glass", 5)), (18, 15, R("blue", 4)),
        (14, 16, R("glass", 4)), (15, 16, R("glass", 6)), (16, 16, R("glass", 5)), (17, 16, R("blue", 4)), (18, 16, R("blue", 3)),
        (14, 17, R("blue", 4)), (15, 17, R("glass", 4)), (16, 17, R("blue", 4)), (17, 17, R("blue", 3)), (18, 17, R("blue", 2)),
        (15, 18, R("blue", 3)), (16, 18, R("glass", 4)), (17, 18, R("blue", 2)),
    ]
    for ox, oy, oc in orb_pts:
        cv.set(ox, oy, oc)
    # Brass claw tripod pedestal (y=19..21)
    cv.set(15, 19, R("yellow", 4))
    cv.set(16, 19, R("orange", 3))
    cv.set(17, 19, R("yellow", 3))
    cv.set(14, 20, R("yellow", 4))
    cv.set(16, 20, R("darkwood", 2))
    cv.set(18, 20, R("orange", 3))

    # 3) RIGHT (x=19..23, y=11..21): Stepped wand display rack with 3 wands!
    # Wooden rack uprights & base
    cv.hline(19, 23, 20, R("wood", 4))
    cv.vline(20, 16, 20, R("darkwood", 3))
    cv.vline(23, 16, 20, R("darkwood", 2))
    cv.hline(19, 23, 17, R("wood", 3))
    # Three slender angled wands + glowing tips
    for wx, wy_top, wramp, tip in (
        (20, 12, "cedar", R("yellow", 5)),
        (21, 11, "cream", R("glass", 6)),
        (23, 13, "wood", R("orange", 5)),
    ):
        cv.set(wx, wy_top, tip)
        for wy in range(wy_top + 1, 20):
            if wy != 17:
                cv.set(wx, wy, R(wramp, 5 if wramp != "cream" else 4))
    return cv


# =============================================================================
# 9. wz-v5-door-gothic-double.png (32x32)
# =============================================================================
def gen_door_gothic_double() -> Canvas:
    cv = Canvas(32, 32)

    def outer_half_w(y: int) -> int:
        # True pointed Gothic two-centered portal arch with gablet finial!
        table = {
            1: 1,
            2: 2,
            3: 4,
            4: 5,
            5: 7,
            6: 8,
            7: 9,
            8: 10,
            9: 11,
            10: 12,
            11: 13,
            12: 13,
        }
        return table.get(y, 14)  # x=2..29 for y=13..28

    def door_half_w(y: int) -> int:
        table = {
            6: 1,
            7: 2,
            8: 4,
            9: 5,
            10: 7,
            11: 8,
            12: 9,
            13: 9,
        }
        if y < 6:
            return 0
        return table.get(y, 10)  # x=6..25 for y=14..28

    # Carved multi-order Gothic stone portal arch & jambs (y=1..28)
    for y in range(1, 29):
        hw = outer_half_w(y)
        xl, xr = 16 - hw, 15 + hw
        dhw = door_half_w(y)
        dxl, dxr = 16 - dhw, 15 + dhw
        for x in range(xl, xr + 1):
            if dhw > 0 and dxl <= x <= dxr:
                continue
            if x in (xl, xr) or y == 1:
                cv.set(x, y, R("stone", 0))
                continue
            # Moulded stone orders: outer hoodmold + inner recessed colonnette order
            dist_in = min(x - dxl, dxr - x) if dhw > 0 else 99
            if x < 16:
                # Sunlit left portal arch & colonnettes
                idx = 6 if x == xl + 1 and y <= 13 else (5 if dist_in > 2 else 3)
                if y == 14:
                    idx = 6  # carved colonnette capital ring
                elif y > 14 and y % 5 == 0:
                    idx = max(2, idx - 1)
                cv.set(x, y, _stone_tex(x, y, idx, seed=91))
            else:
                # Shaded right portal arch & colonnettes
                idx = 4 if dist_in > 2 and x < xr - 1 else (2 if x < xr - 1 else 1)
                if y == 14:
                    idx = 4
                cv.set(x, y, _stone_tex(x, y, idx, seed=92))

    # Apex finial highlight
    cv.set(15, 2, R("stone", 6))
    cv.set(16, 2, R("stone", 5))

    # Heavy oak double doors (x=6..25, y=6..28)
    for y in range(6, 29):
        dhw = door_half_w(y)
        dxl, dxr = 16 - dhw, 15 + dhw
        for x in range(dxl, dxr + 1):
            # Deep portal arch shadow cast onto upper & left edge of oak doors
            in_portal_shadow = (x == dxl) or (y <= 13 and (x - dxl <= 1 or dxr - x <= 0))
            if x in (15, 16):
                # Central astragal meeting stile
                c = R("darkwood", 0 if x == 16 else 2)
            elif in_portal_shadow:
                c = R("darkwood", 0 if x == dxl else 1)
            else:
                # Vertical oak planks
                plank_groove = (x in (9, 12, 19, 22))
                if plank_groove:
                    c = R("darkwood", 1)
                elif x < 15:
                    c = R("wood", 4 if y < 25 else 3)
                else:
                    c = R("wood", 3 if y < 24 else 2)
            cv.set(x, y, c)

    # Ornate wrought-iron strap hinges & iron studs across both leaves
    for hy in (14, 24):
        for x in range(6, 14):
            cv.set(x, hy, R("kuro", 1 if hy == 24 else 2))
            if x in (7, 10, 13):
                cv.set(x, hy - 1, R("steel", 4))
        for x in range(18, 26):
            cv.set(x, hy, R("kuro", 1))
            if x in (18, 21, 24):
                cv.set(x, hy - 1, R("steel", 3))
    # Iron nailhead row along upper arch & bottom kick rail
    for sx in (8, 11, 14, 17, 20, 23):
        cv.set(sx, 11 if sx in (11, 14, 17, 20) else 12, R("steel", 4 if sx < 16 else 3))
        cv.set(sx, 27, R("steel", 3))

    # Twin gleaming brass ring knockers (left x=11..13, right x=18..20, y=17..20)
    for kx in (11, 18):
        cv.set(kx + 1, 17, R("yellow", 5))       # escutcheon boss
        cv.set(kx, 18, R("yellow", 5))
        cv.set(kx + 2, 18, R("orange", 3))
        cv.set(kx, 19, R("yellow", 4))
        cv.set(kx + 1, 19, R("orange", 4))
        cv.set(kx + 2, 19, R("orange", 2))

    # Grounded stone threshold step (y=29..31 spanning x=1..30)
    _draw_stone_threshold(cv, 1, 30, 29)
    return cv


# =============================================================================
# 10. wz-v5-door-castle-single.png (16x32)
# =============================================================================
def gen_door_castle_single() -> Canvas:
    cv = Canvas(16, 32)
    arch_rows: dict[int, tuple[int, int]] = {
        2: (5, 10),
        3: (4, 11),
        4: (3, 12),
        5: (2, 13),
        6: (2, 13),
    }
    for y in range(7, 29):
        arch_rows[y] = (2, 13)

    # Stone quoin archway
    for y, (xl, xr) in arch_rows.items():
        # Alternate wider/narrower quoin visual on jambs via shading
        quoin_band = ((y // 4) % 2 == 0)
        for x in range(xl, xr + 1):
            if y >= 11 and 4 <= x <= 11:
                continue
            if y in (6, 7, 8, 9) and 4 <= x <= 11:
                if y == 6 and x in (4, 11):
                    pass
                else:
                    continue
            if x in (xl, xr) or y == 2:
                cv.set(x, y, R("stone", 0))
            elif x < 8:
                idx = 6 if (y <= 5 and x in (6, 7)) else (5 if quoin_band else 4)
                cv.set(x, y, _stone_tex(x, y, idx, seed=101))
            else:
                idx = 5 if (y <= 4 and x == 8) else (3 if quoin_band else 2)
                if x == xr - 1 and y > 6:
                    idx = 1
                cv.set(x, y, _stone_tex(x, y, idx, seed=102))

    # Warm arched transom fanlight (x=4..11, y=6..9) + iron impost bar (y=10)
    for y in range(6, 10):
        fl, fr = (5, 10) if y == 6 else (4, 11)
        for x in range(fl, fr + 1):
            dist = abs(x - 7.5) + abs(y - 8.5)
            c = R("cream", 6) if dist < 1.6 else (R("yellow", 5) if dist < 3.0 else R("orange", 4))
            # Radial fanlight iron spokes
            if x in (7, 8) and y == 6:
                c = R("kuro", 2)
            elif (x == 7 and y in (7, 8)) or (x == 5 and y == 8) or (x == 10 and y == 8):
                c = R("orange", 2)
            cv.set(x, y, c)
    cv.hline(3, 12, 10, R("kuro", 1))
    cv.hline(4, 9, 10, R("steel", 3))

    # Single heavy oak door (x=4..11, y=11..28)
    for y in range(11, 29):
        for x in range(4, 12):
            if y == 11 or x == 4:
                c = R("darkwood", 0 if y == 11 else 1)
            elif x in (6, 9):
                c = R("darkwood", 2)
            else:
                c = R("wood", 4 if x < 9 and y < 25 else 3)
            cv.set(x, y, c)

    # Wrought-iron strap hinges (extending from left x=4..9 at y=14 & y=24)
    for hy in (14, 24):
        cv.hline(4, 9, hy, R("kuro", 1))
        cv.hline(5, 8, hy - 1, R("steel", 3) if hy == 14 else R("kuro", 2))
        cv.set(9, hy - 1, R("steel", 4))
        cv.set(9, hy + 1, R("kuro", 1))

    # Brass ring handle on right (x=9..10, y=18..20)
    cv.set(10, 18, R("yellow", 5))
    cv.set(9, 19, R("yellow", 4))
    cv.set(10, 19, R("orange", 4))
    cv.set(10, 20, R("orange", 3))

    # Stone threshold step (y=29..31, x=1..14)
    _draw_stone_threshold(cv, 1, 14, 29)
    return cv


# =============================================================================
# 11. wz-v5-door-shop-wood.png (16x32)
# =============================================================================
def gen_door_shop_wood() -> Canvas:
    cv = Canvas(16, 32)
    # Carved wooden pediment lintel (y=2..6, x=1..14)
    ped_rows = {
        2: (6, 9),
        3: (4, 11),
        4: (2, 13),
        5: (1, 14),
        6: (1, 14),
    }
    for y, (xl, xr) in ped_rows.items():
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 2:
                cv.set(x, y, R("darkwood", 0))
            elif y == 6:
                cv.set(x, y, R("darkwood", 1 if x % 2 == 0 else 0))  # dentil shadow
            elif y == 5:
                cv.set(x, y, R("cedar", 5 if x < 10 else 3))
            else:
                cv.set(x, y, R("wood", 5 if x < 8 else 3))

    # Wooden shop door frame (x=2..13, y=7..28)
    for y in range(7, 29):
        cv.set(2, y, R("darkwood", 0))
        cv.set(3, y, R("wood", 4))      # sunlit left casing
        cv.set(12, y, R("darkwood", 2))
        cv.set(13, y, R("darkwood", 0))
    cv.hline(3, 12, 7, R("wood", 3))

    # Door leaf (x=4..11, y=8..28) in warm cedar/wood
    for y in range(8, 29):
        for x in range(4, 12):
            if x == 4 or y == 8:
                cv.set(x, y, R("darkwood", 2))
            elif x == 11 or y == 28:
                cv.set(x, y, R("darkwood", 1))
            else:
                cv.set(x, y, R("cedar", 4 if x < 9 else 3))

    # Warm candlelit multi-pane upper window (x=5..10, y=9..17: 2x2 panes)
    for y in range(9, 18):
        for x in range(5, 11):
            if x in (7, 8) and y in range(9, 18):
                if x == 7:
                    cv.set(x, y, R("darkwood", 2))
                    continue
            if y == 13:
                cv.set(x, y, R("darkwood", 2))
                continue
            dist = abs(x - 7.5) + abs(y - 14)
            c = R("cream", 6) if (x == 6 and y == 11) else (
                R("yellow", 5) if dist < 3.2 else (R("yellow", 4) if dist < 5.0 else R("orange", 4))
            )
            cv.set(x, y, c)

    # Lower carved wooden raised panel (x=5..10, y=21..27)
    cv.stroke_rect(5, 21, 6, 7, R("darkwood", 2))
    cv.hline(6, 9, 22, R("cedar", 5))
    cv.vline(6, 22, 26, R("cedar", 5))
    cv.fill_rect(7, 23, 3, 3, R("cedar", 3))
    cv.hline(6, 9, 26, R("wood", 2))

    # Gleaming brass latch & lockplate (x=9..10, y=18..20)
    cv.set(10, 18, R("yellow", 5))
    cv.set(9, 19, R("yellow", 5))
    cv.set(10, 19, R("orange", 4))
    cv.set(10, 20, R("yellow", 3))

    # Stone doorstep (y=29..31, x=1..14)
    _draw_stone_threshold(cv, 1, 14, 29)
    return cv


# =============================================================================
# 12. wz-v5-door-conservatory.png (32x32)
# =============================================================================
def gen_door_conservatory() -> Canvas:
    cv = Canvas(32, 32)

    def arch_hw(y: int) -> int:
        if y == 1:
            return 2
        if y == 2:
            return 5
        if y == 3:
            return 8
        if y == 4:
            return 10
        if y == 5:
            return 11
        if y == 6:
            return 12
        if y in (7, 8):
            return 13
        return 14  # x=2..29 for y=9..28

    # Ornate wrought-iron conservatory arch & luminous glass
    for y in range(1, 29):
        hw = arch_hw(y)
        xl, xr = 16 - hw, 15 + hw
        for x in range(xl, xr + 1):
            # Outer wrought-iron surround (2..3px thick)
            in_glass = (y >= 4) and (xl + 3 <= x <= xr - 3)
            if not in_glass:
                if x in (xl, xr) or y == 1:
                    cv.set(x, y, R("kuro", 0))
                elif y >= 24 and (x <= 4 or x >= 27):
                    # Low carved stone plinth blocks under iron pilasters
                    cv.set(x, y, R("stone", 5 if x <= 4 else 2))
                elif x < 16:
                    cv.set(x, y, R("steel", 4 if x == xl + 1 else 3))
                else:
                    cv.set(x, y, R("kuro", 2 if x < xr - 1 else 1))
                continue

            # Inside arched conservatory glazing (x=5..26)
            if y == 11:
                # Ornate iron transom bar with brass rosettes
                cv.set(x, y, R("yellow", 4) if x in (8, 15, 16, 23) else R("kuro", 2))
                continue
            if x in (15, 16) and y >= 12:
                # Double-door meeting stiles
                cv.set(x, y, R("steel", 3) if x == 15 else R("kuro", 1))
                continue
            if y >= 25:
                # Iron & brass lower kickplates on doors
                if y == 25:
                    cv.set(x, y, R("yellow", 4 if x < 16 else 3))
                else:
                    cv.set(x, y, R("kuro", 2 if x < 16 else 1))
                continue

            # Luminous conservatory glass + botanical greenhouse hints + warm glow
            if y < 11:
                # Radial fanlight panes
                dx = x - 15.5
                dy = y - 11.0
                ang = math.atan2(dy, dx)
                spoke = abs(((ang / math.pi) * 6.0) - round((ang / math.pi) * 6.0)) < 0.08
                if spoke or (7 <= abs(dx) <= 7.6 and y >= 8):
                    c = R("kuro", 2)
                elif abs(dx) < 4 and y >= 7:
                    c = R("yellow", 5)  # warm foyer chandelier glow
                else:
                    c = R("glass", 6 if x < 15 else 5)
            else:
                # Tall glazed conservatory double doors (y=12..24)
                is_muntin = (x in (10, 21)) or (y in (16, 21))
                if is_muntin:
                    c = R("steel", 3 if x < 16 else 2)
                elif y >= 22 and x in (7, 8, 9, 12, 19, 22, 23, 24):
                    # Lush botanical fern silhouettes visible behind glass
                    c = R("foliage", 5 if (x + y) % 2 == 0 else 4)
                elif (x + y) % 5 == 0 and y < 19:
                    c = R("white", 6)  # bright glass reflection
                elif 12 <= x <= 19 and 13 <= y <= 19:
                    c = R("glass", 6) if (x + y) % 2 == 0 else R("teal", 5)
                else:
                    c = R("glass", 5 if x < 16 else 4)
            cv.set(x, y, c)

    # Delicate iron cresting filigree buds along top of arch
    cv.set(15, 0, R("kuro", 1))
    cv.set(16, 0, R("steel", 4))
    for fx, fy in ((9, 2), (22, 2), (5, 5), (26, 5)):
        cv.set(fx, fy, R("steel", 4 if fx < 16 else 2))

    # Twin brass handles (x=13..14 and x=17..18, y=18..20)
    for hx0, hi in ((13, 5), (17, 4)):
        cv.set(hx0, 18, R("yellow", hi))
        cv.set(hx0, 19, R("yellow", hi))
        cv.set(hx0 + 1, 19, R("orange", 4))
        cv.set(hx0, 20, R("orange", 3))

    # Grounded stone threshold step (y=29..31, x=1..30)
    _draw_stone_threshold(cv, 1, 30, 29)
    return cv


# =============================================================================
# 13. wz-v5-roof-dormer.png (16x32)
# =============================================================================
def gen_roof_dormer() -> Canvas:
    cv = Canvas(16, 32)
    # 3/4 Projecting mini gable roof (y=2..14):
    # - y=2..6: vertical 3/4 ridge receding north into main roof slope + brass finial at front peak (y=5..6)
    # - y=3..14: sunlit left slate roof slope (kawara 5..6) & shaded right slate roof slope (kawara 2..3)
    # - y=7..14: pointed front darkwood bargeboards framing cream half-timber tympanum!
    for y in range(3, 15):
        # Outer slate roof wings widen from ridge join (y=3, hw=2) to full eaves (y=14, hw=7 -> x=1..14)
        roof_hw = min(7, 2 + (y - 3) * 5 // 9)
        rxl, rxr = 8 - roof_hw, 7 + roof_hw
        for x in range(rxl, rxr + 1):
            if x in (rxl, rxr):
                cv.set(x, y, R("kuro", 0))
            elif x < 8:
                # Sunlit left 3/4 slate roof slope
                seam = (y % 3 == 0)
                cv.set(x, y, R("kawara", 4 if seam else 6))
            else:
                # Shaded right 3/4 slate roof slope
                seam = (y % 3 == 0)
                cv.set(x, y, R("kawara", 1 if seam else 3))

    # Receding central lead ridge line (y=3..6, x=7..8) + brass front peak finial (y=2..6)
    for ry in range(3, 7):
        cv.set(7, ry, R("ibushi", 6))
        cv.set(8, ry, R("ibushi", 3))
    cv.set(7, 2, R("yellow", 5))
    cv.set(8, 2, R("orange", 4))
    cv.set(7, 5, R("yellow", 5))
    cv.set(8, 5, R("orange", 4))

    # Front pointed gable bargeboards & cream tympanum (y=6..14)
    for y in range(6, 15):
        ghw = min(6, 1 + (y - 6) * 5 // 8)  # widens from peak at y=6 out to x=2..13 at y=14
        gxl, gxr = 8 - ghw, 7 + ghw
        for x in range(gxl, gxr + 1):
            d = min(x - gxl, gxr - x)
            if d == 0:
                cv.set(x, y, R("darkwood", 0))
            elif d == 1:
                cv.set(x, y, R("wood", 4) if x < 8 else R("darkwood", 1))
            else:
                if x in (7, 8) and y <= 11:
                    cv.set(x, y, R("darkwood", 2))
                else:
                    cv.set(x, y, R("cream", 5 if x < 8 else 4))

    # Dormer cheeks & warm lit casement window (y=15..26, x=2..13)
    for y in range(15, 27):
        # Left sunlit stone/timber cheek (x=2..3) & right shaded cheek (x=12..13)
        cv.set(2, y, R("stone", 0 if y == 15 else 5))
        cv.set(3, y, R("darkwood", 3))
        cv.set(12, y, R("darkwood", 1))
        cv.set(13, y, R("stone", 1 if y % 3 else 0))

        # Casement window (x=4..11, y=15..25)
        if y == 15:
            cv.hline(4, 11, y, R("darkwood", 1))
        elif y == 26:
            # Projecting window sill
            for sx in range(3, 13):
                cv.set(sx, y, R("stone", 6 if sx < 9 else 4))
        elif y == 20:
            cv.hline(4, 11, y, R("darkwood", 2))
        else:
            for x in range(4, 12):
                if x in (7, 8):
                    cv.set(x, y, R("darkwood", 2 if x == 7 else 1))
                else:
                    dist = abs(y - 22) + (0 if x in (5, 10) else 1)
                    cv.set(x, y, R("cream", 6) if (x == 5 and y == 18) else (
                        R("yellow", 5) if dist <= 3 else R("orange", 4)
                    ))

    # Sill underside + weathered lead flashing apron (y=27..30, x=1..14)
    cv.hline(2, 13, 27, R("stone", 3))
    cv.set(2, 27, R("stone", 0))
    cv.set(13, 27, R("stone", 0))
    # Lead flashing skirt that seats onto any roof slope
    for x in range(1, 15):
        if x in (1, 14):
            cv.set(x, 28, R("kuro", 1))
            cv.set(x, 29, R("kuro", 0))
        else:
            cv.set(x, 28, R("ibushi", 5 if x < 9 else 3))
            cv.set(x, 29, R("ibushi", 4 if x < 9 else 2))
    # Scalloped/stepped flashing bottom seam at y=30
    for x in range(2, 14):
        cv.set(x, 30, R("kuro", 1) if (x % 3 != 0) else R("ibushi", 2))
    return cv


# =============================================================================
# 14. wz-v5-roof-chimney-stone.png (16x32)
# =============================================================================
def gen_roof_chimney_stone() -> Canvas:
    cv = Canvas(16, 32)
    # Twin terracotta chimney pots (left x=3..6, right x=8..11, y=2..7)
    for px0 in (3, 8):
        # 3/4 elliptical dark flue opening at y=2
        cv.set(px0, 2, R("brick", 4))
        cv.set(px0 + 1, 2, R("ink", 0))
        cv.set(px0 + 2, 2, R("ink", 0))
        cv.set(px0 + 3, 2, R("brick", 1))
        # Collared rim at y=3
        cv.set(px0, 3, R("rooftile", 5))
        cv.set(px0 + 1, 3, R("rooftile", 4))
        cv.set(px0 + 2, 3, R("brick", 3))
        cv.set(px0 + 3, 3, R("brick", 1))
        # Cylindrical terracotta pot shaft (y=4..7)
        for y in range(4, 8):
            cv.set(px0, y, R("rooftile", 5))
            cv.set(px0 + 1, y, R("rooftile", 4))
            cv.set(px0 + 2, y, R("brick", 3))
            cv.set(px0 + 3, y, R("brick", 1))

    # 3/4 Stone coping cap & oversailing cornice (y=8..11, x=1..14)
    # y=8: sunlit 3/4 top coping slab
    cv.set(1, 8, R("stone", 1))
    cv.set(14, 8, R("stone", 0))
    for x in range(2, 14):
        cv.set(x, 8, R("stone", 6 if x < 10 else 4))
    # y=9..10: front cornice (x=2..9) + darker 3/4 right side return (x=10..13)
    for y in (9, 10):
        cv.set(1, y, R("stone", 0))
        cv.set(14, y, R("stone", 0))
        for x in range(2, 10):
            cv.set(x, y, R("stone", 5 if y == 9 else 4))
        for x in range(10, 14):
            cv.set(x, y, R("stone", 2 if y == 9 else 1))
    # y=11: necking shadow under cornice
    for x in range(2, 14):
        cv.set(x, 11, R("stone", 0 if x in (2, 13) else (2 if x < 10 else 1)))

    # Tall 3/4 Scottish ashlar stone stack (y=12..26, x=2..13)
    # Front sunlit face: x=2..9 | Darker right 3/4 side face: x=10..13
    for y in range(12, 27):
        course = (y - 12) // 4
        is_mortar = ((y - 12) % 4 == 3)
        for x in range(2, 14):
            if x in (2, 13):
                cv.set(x, y, R("stone", 0))
            elif x == 9:
                # Crisp 3/4 arris corner between front sunlit face & shaded right face
                cv.set(x, y, R("stone", 3 if is_mortar else 5))
            elif x < 9:
                v_joint = (x == (5 if course % 2 == 0 else 7))
                if is_mortar or v_joint:
                    cv.set(x, y, R("stone", 3))
                else:
                    base = 5 if x <= 5 else 4
                    cv.set(x, y, _stone_tex(x, y, base, seed=141, ramp="stone"))
            else:
                # Darker right 3/4 side face in ibushi/stone
                if is_mortar:
                    cv.set(x, y, R("ibushi", 1))
                else:
                    cv.set(x, y, _stone_tex(x, y, 2 if x < 12 else 1, seed=142, ramp="ibushi"))

    # Weathered lead base flashing (y=27..30, x=1..14)
    for y in range(27, 30):
        cv.set(1, y, R("kuro", 1 if y == 27 else 0))
        cv.set(14, y, R("kuro", 0))
        for x in range(2, 10):
            cv.set(x, y, R("ibushi", 5 if y == 27 else (4 if y == 28 else 3)))
        for x in range(10, 14):
            cv.set(x, y, R("ibushi", 2 if y < 29 else 1))
    for x in range(2, 14):
        cv.set(x, 30, R("kuro", 1 if x < 10 else 0))
    return cv


# =============================================================================
# 15. wz-v5-roof-chimney-brick.png (16x32)
# =============================================================================
def gen_roof_chimney_brick() -> Canvas:
    cv = Canvas(16, 32)
    # Soot-rimmed clay chimney pot (y=2..7, x=5..10)
    # y=2: soot-blackened rim + hollow flue opening
    cv.set(5, 2, R("kuro", 2))
    cv.set(6, 2, R("ink", 0))
    cv.set(7, 2, R("ink", 0))
    cv.set(8, 2, R("ink", 0))
    cv.set(9, 2, R("kuro", 1))
    # y=3: soot-stained upper lip
    cv.hline(5, 9, 3, R("kuro", 2))
    cv.set(5, 3, R("brick", 3))
    cv.set(9, 3, R("kuro", 0))
    # y=4..7: clay pot body
    for y in range(4, 8):
        cv.set(5, y, R("rooftile", 5 if y > 4 else 3))
        cv.set(6, y, R("aka", 5 if y > 4 else 4))
        cv.set(7, y, R("brick", 4))
        cv.set(8, y, R("brick", 2))
        cv.set(9, y, R("brick", 1))

    # Stepped corbelled dark-red brick crown (y=8..12)
    # y=8: 3/4 sunlit top brick/mortar ledge (x=2..13)
    cv.set(2, 8, R("brick", 1))
    cv.set(13, 8, R("brick", 0))
    for x in range(3, 13):
        cv.set(x, 8, R("aka", 6 if x < 9 else 4))
    # Soot smudge around pot base
    cv.set(6, 8, R("brick", 3))
    cv.set(8, 8, R("brick", 2))

    # y=9..10: widest oversailing brick course (x=2..13; front x=2..9, right side x=10..13)
    for y in (9, 10):
        cv.set(2, y, R("brick", 0))
        cv.set(13, y, R("brick", 0))
        for x in range(3, 9):
            cv.set(x, y, R("brick", 5 if y == 9 else 4))
        cv.set(9, y, R("aka", 4))
        for x in range(10, 13):
            cv.set(x, y, R("brick", 2 if y == 9 else 1))

    # y=11..12: stepped-in corbel neck (x=3..12)
    for y in (11, 12):
        cv.set(3, y, R("brick", 0))
        cv.set(12, y, R("brick", 0))
        for x in range(4, 9):
            cv.set(x, y, R("aka", 3 if y == 11 else 4))
        for x in range(9, 12):
            cv.set(x, y, R("brick", 1))

    # 3/4 Wizard Brick Stack (y=13..26, x=3..12: front x=3..8, right side x=9..12)
    for y in range(13, 27):
        row = (y - 13) // 2
        sub = (y - 13) % 2
        for x in range(3, 13):
            if x in (3, 12):
                cv.set(x, y, R("brick", 0))
            elif x <= 8:
                # Front sunlit brick courses
                joint = (x == (6 if row % 2 == 0 else 5)) or (x == 8 and row % 2 == 1)
                if sub == 1 and x % 2 == 0:
                    c = R("brick", 3)
                elif joint and sub == 0:
                    c = R("stone", 3)  # warm mortar tick
                else:
                    c = R("brick", 5 if x == 4 else 4) if (row + x) % 3 else R("aka", 4)
                cv.set(x, y, c)
            else:
                # Shaded right 3/4 brick side face
                joint = (x == 10 and row % 2 == 0)
                c = R("brick", 2) if (not joint and sub == 0 and x == 9) else R("brick", 1)
                if x == 11 and sub == 1:
                    c = R("aka", 0)
                cv.set(x, y, c)

    # Weathered lead base flashing (y=27..30, x=2..13)
    for y in range(27, 30):
        cv.set(2, y, R("kuro", 1 if y == 27 else 0))
        cv.set(13, y, R("kuro", 0))
        for x in range(3, 9):
            cv.set(x, y, R("ibushi", 5 if y == 27 else (4 if y == 28 else 3)))
        for x in range(9, 13):
            cv.set(x, y, R("ibushi", 2 if y < 29 else 1))
    for x in range(3, 13):
        cv.set(x, 30, R("kuro", 1 if x < 9 else 0))
    return cv


# =============================================================================
# 16. wz-v5-turret-cone-slate.png (48x64)
# =============================================================================
def gen_turret_cone_slate() -> Canvas:
    cv = Canvas(48, 64)
    cx = 23.5

    # 1. Sleek Hogwarts brass weathervane / finial spire (y=0..3)
    cv.set(23, 0, R("yellow", 5))
    cv.set(23, 1, R("yellow", 5))
    cv.set(24, 1, R("orange", 4))
    # Delicate weathervane pointer (x=21..26 at y=2)
    cv.set(21, 2, R("yellow", 5))
    cv.set(22, 2, R("yellow", 4))
    cv.set(23, 2, R("yellow", 5))
    cv.set(24, 2, R("orange", 4))
    cv.set(25, 2, R("orange", 3))
    cv.set(26, 2, R("orange", 2))
    # Brass orb finial at y=3
    cv.set(23, 3, R("yellow", 5))
    cv.set(24, 3, R("orange", 3))

    # 2. Steep conical blue-slate witch-hat roof (y=4..34), flaring out at y=30..34
    def cone_half_w(y_f: float) -> float:
        t = (y_f - 4.0) / 29.0  # [0..1] from y=4 to y=33
        base = 1.6 + 17.6 * t
        flare = 3.4 * max(0.0, (y_f - 26.0) / 7.0) ** 1.7
        return base + flare  # reaches ~22.6 at y=33 -> x=1..46

    for y in range(4, 35):
        # Curved 3/4 eave bottom line: center dips down to y=34, outer tips end at y=32
        hw = cone_half_w(min(33.0, float(y)))
        xl = max(1, int(math.ceil(cx - hw)))
        xr = min(46, int(math.floor(cx + hw)))
        span = max(1.0, float(xr - xl))
        for x in range(xl, xr + 1):
            norm_x = (x - cx) / max(1.0, hw)  # [-1, 1]
            eave_y = 32.2 + 2.1 * math.sqrt(max(0.0, 1.0 - norm_x * norm_x))
            if y > eave_y:
                continue

            u = (x - xl) / span  # [0, 1] left-to-right
            # Curved shingle courses dipping +1.6px toward center for 3/4 cone geometry
            curve_y = y - 1.6 * math.sqrt(max(0.0, 1.0 - norm_x * norm_x))
            course = int(math.floor(curve_y / 4.0))
            in_course_seam = (curve_y - course * 4.0) < 0.85

            if x in (xl, xr) or y >= eave_y - 0.85:
                # Crisp dark slate silhouette & eave trim
                if y >= eave_y - 0.85 and 0.12 < u < 0.55:
                    cv.set(x, y, R("kawara", 2))
                else:
                    cv.set(x, y, R("kuro", 0 if u > 0.6 else 1))
                continue

            # Left-lit to right-shadowed conical blue-slate shading
            if u < 0.14:
                idx = 4
            elif u < 0.36:
                idx = 6 if (hash2d(x, y, 161) & 7) != 0 else 7
            elif u < 0.58:
                idx = 4 if (hash2d(x, y, 162) & 3) != 0 else 5
            elif u < 0.78:
                idx = 3 if u < 0.68 else 2
            elif u < 0.90:
                idx = 1
            else:
                idx = 2 if y < 30 else 1  # subtle sky bounce before dark rim

            if in_course_seam and y > 7:
                idx = max(1, idx - 2)
            else:
                # Staggered fish-scale vertical shingle divisions
                shingle_w = max(2, int(round(3.5 - 1.2 * abs(norm_x))))
                if ((x + (course % 2) * 2) % shingle_w == 0) and y > 9:
                    idx = max(1, idx - 1)

            cv.set(x, y, R("kawara", idx))

    # Lead collar at cone apex (y=4..5)
    cv.hline(22, 25, 4, R("ibushi", 5))
    cv.set(25, 4, R("ibushi", 2))

    # 3. Cylindrical ashlar stone turret drum (y=34..55, x=6..41) + corbelled bracket base (y=55..63)
    for y in range(34, 64):
        if y <= 55:
            hw_d = 17.5  # x=6..41 (36px wide drum)
        elif y == 56:
            hw_d = 16.5  # x=7..40
        elif y == 57:
            hw_d = 15.0  # x=9..38
        elif y == 58:
            hw_d = 13.5  # x=10..37
        elif y == 59:
            hw_d = 11.5  # x=12..35
        elif y == 60:
            hw_d = 9.5   # x=14..33
        elif y == 61:
            hw_d = 7.5   # x=16..31
        elif y == 62:
            hw_d = 5.0   # x=19..28
        else:
            hw_d = 2.5   # x=21..26 carved pendant boss at y=63

        xl = int(math.ceil(cx - hw_d))
        xr = int(math.floor(cx + hw_d))
        span = max(1.0, float(xr - xl))

        for x in range(xl, xr + 1):
            # Do not overwrite the overhanging conical eave pixels at y=34
            if cv.get(x, y) != TRANSPARENT:
                continue

            norm_x = (x - cx) / max(1.0, hw_d)
            u = (x - xl) / span

            if x in (xl, xr) or y == 63:
                cv.set(x, y, R("stone", 0))
                continue

            # Eave cast shadow & corbel dentil frieze at top of drum (y=34..38)
            eave_ref = 32.2 + 2.1 * math.sqrt(max(0.0, 1.0 - (norm_x * 0.8) ** 2))
            dy_eave = y - eave_ref
            if dy_eave < 2.2:
                cv.set(x, y, R("stone", 0 if dy_eave < 1.2 else 1))
                continue

            # Cylindrical stone shading (sunlit left-front band, core shadow right)
            if u < 0.12:
                base = 4
            elif u < 0.38:
                base = 6 if (0.18 < u < 0.30) else 5
            elif u < 0.62:
                base = 4
            elif u < 0.82:
                base = 2
            else:
                base = 1

            # Moulded corbel dentils at y=37..38
            if 2.2 <= dy_eave < 3.6:
                dentil = ((x // 2) % 2 == 0)
                idx = min(6, base + 1) if dentil else max(1, base - 2)
                cv.set(x, y, R("stone", idx))
                continue

            # Concentric corbel rings on tapered base (y=55..62)
            if y >= 55:
                ring_hi = (y in (55, 57, 59, 61))
                idx = min(6, base + 1) if ring_hi else max(1, base - 2)
                cv.set(x, y, R("stone", idx))
                continue

            # Curved horizontal ashlar courses on cylindrical drum
            curve_stone_y = y - 1.2 * math.sqrt(max(0.0, 1.0 - norm_x * norm_x))
            s_course = int(math.floor(curve_stone_y / 5.0))
            is_h_mortar = (curve_stone_y - s_course * 5.0) < 0.85
            is_v_mortar = ((x + (s_course % 2) * 3) % 6 == 0)
            if is_h_mortar or is_v_mortar:
                cv.set(x, y, R("stone", max(1, base - 2)))
            else:
                ramp = "concrete" if ((s_course + x // 6) % 3 == 0) else "stone"
                cv.set(x, y, _stone_tex(x, y, base, seed=165, ramp=ramp))

    # Two narrow lit lancet slit windows on drum: left-front (x=13..17) & right-front (x=29..33), y=41..51
    for wx0, is_left_win in ((13, True), (29, False)):
        # Pointed stone surround
        for y in range(41, 52):
            if y == 41:
                cv.set(wx0 + 2, y, R("stone", 0))
            elif y == 42:
                for dx in range(1, 4):
                    cv.set(wx0 + dx, y, R("stone", 0 if dx in (1, 3) else 1))
            else:
                # Recessed left reveal shadow & right catchlight
                cv.set(wx0, y, R("stone", 5 if is_left_win else 3))
                cv.set(wx0 + 1, y, R("ink", 0))  # deep 3/4 slit reveal
                # Glowing amber lancet slit (2px wide: wx0+2..wx0+3)
                glow = R("yellow", 5 if 45 <= y <= 48 else 4) if wx0 == 13 else R("orange", 4 if 45 <= y <= 48 else 3)
                if y == 47:
                    glow = R("kuro", 2)  # iron saddle bar
                cv.set(wx0 + 2, y, glow)
                cv.set(wx0 + 3, y, R("orange", 4 if is_left_win else 3) if y != 47 else R("kuro", 2))
                cv.set(wx0 + 4, y, R("stone", 4 if is_left_win else 2))
        # Carved 3/4 stone sill under each lancet slit (y=51..52)
        for dx in range(0, 5):
            cv.set(wx0 + dx, 51, R("stone", 6 if is_left_win and dx < 4 else 4))
            cv.set(wx0 + dx, 52, R("stone", 1 if dx in (0, 4) else 0))

    return cv


# =============================================================================
# 17. wz-v5-parapet-crenel.png (48x16 = 3x1 tiles: Left, MidRepeat, Right)
# =============================================================================
def gen_parapet_crenel() -> Canvas:
    cv = Canvas(48, 16)
    # Merlon X spans across [0..47]:
    # - Left tile (0..15): corner merlon x=0..11, embrasure x=12..15 (4px)
    # - MidRepeat tile (16..31): embrasure x=16..18 (3px), merlon x=19..27 (9px), embrasure x=28..31 (4px)
    #   -> repeating MidRepeat gives 4+3 = 7px embrasure & 9px merlon seamlessly!
    # - Right tile (32..47): embrasure x=32..34 (3px -> 4+3=7px gap!), corner merlon x=35..47 (with 3/4 right return)
    merlons = ((0, 11), (19, 27), (35, 47))

    def in_merlon(x: int) -> tuple[bool, int, int]:
        for ml, mr in merlons:
            if ml <= x <= mr:
                return True, ml, mr
        return False, -1, -1

    # 1. Merlons (y=1..9) & Embrasures (y=6..9) with 3px sunlit 3/4 top stone coping!
    for x in range(48):
        is_m, ml, mr = in_merlon(x)
        if is_m:
            # Merlon has 2px 3/4 shaded right-side thickness at (mr-1, mr)
            is_right_side = (x >= mr - 1)
            is_left_outer = (x == 0)
            is_right_outer = (x == 47)
            # y=1: crisp dark back edge of merlon coping
            cv.set(x, 1, R("stone", 0 if (is_left_outer or is_right_outer or x == ml) else 1))
            # y=2..4: 3px sunlit 3/4 top stone coping slab!
            for y in (2, 3, 4):
                if is_left_outer or is_right_outer:
                    cv.set(x, y, R("stone", 0))
                elif x == ml and ml > 0:
                    cv.set(x, y, R("stone", 1 if y == 2 else 5))
                elif is_right_side:
                    # 3/4 side bevel of coping slab
                    cv.set(x, y, R("stone", 3 if x == mr - 1 else 1))
                else:
                    idx = 6 if y == 4 else (6 if (x + y) % 3 == 0 else 5)
                    cv.set(x, y, R("concrete" if y == 3 and x % 4 == 0 else "stone", idx))
            # y=5..9: vertical ashlar merlon front face + 2px shaded 3/4 right return
            for y in range(5, 10):
                if is_left_outer or is_right_outer:
                    cv.set(x, y, R("stone", 0))
                elif x == ml and ml > 0:
                    cv.set(x, y, R("stone", 1))
                elif is_right_side:
                    cv.set(x, y, R("stone", 2 if x == mr - 1 else 0))
                else:
                    joint = (y == 7) or (x in (5, 23, 40) and y > 7)
                    cv.set(x, y, R("stone", 3 if joint else 4))
        else:
            # Embrasure gap: y=0..5 transparent sky, y=6 back edge, y=7..9 3px sunlit 3/4 coping sill!
            cv.set(x, 6, R("stone", 1))
            # Cast shadow from merlon to the left (x == 12 or x == 28)
            in_merlon_shadow = x in (12, 28)
            for y in (7, 8, 9):
                if in_merlon_shadow:
                    cv.set(x, y, R("stone", 3 if y < 9 else 4))
                else:
                    idx = 6 if y == 9 else 5
                    cv.set(x, y, R("stone", idx))

    # 2. Continuous parapet breastwork & corbelled machicolation molding (y=10..15, 100% opaque across x=0..47!)
    # Note: 8px repeating machicolation period across x so MidRepeat (x=16..31 = 2 * 8px) tiles seamlessly!
    for y in range(10, 16):
        for x in range(48):
            if x == 0 or x == 47:
                cv.set(x, y, R("stone", 0))
                continue
            # Preserve full-height 3/4 shaded right corner return on x=45..46
            if x in (45, 46):
                cv.set(x, y, R("stone", 2 if (x == 45 and y == 12) else 1))
                continue

            if y in (10, 11):
                # Continuous ashlar course
                mortar = (y == 11 and (x % 8 == 3))
                cv.set(x, y, R("stone", 3 if mortar else (5 if x == 1 else 4)))
            elif y == 12:
                # Continuous sunlit stringcourse molding ledge
                cv.set(x, y, R("stone", 6 if (x % 8 < 4) else 5))
            else:
                # y=13..15: Corbelled machicolation brackets (phase 0..3) & recessed shadow pockets (phase 4..7)
                phase = x % 8
                if phase < 4:
                    # Projecting carved stone corbel bracket
                    if y == 15 and phase in (0, 3):
                        cv.set(x, y, R("stone", 1))
                    elif phase == 0:
                        cv.set(x, y, R("stone", 5))  # sunlit left bracket edge
                    elif phase in (1, 2):
                        cv.set(x, y, R("stone", 4 if y == 13 else 3))
                    else:
                        cv.set(x, y, R("stone", 2))  # shaded right bracket edge
                else:
                    # Deep machicolation arch shadow pocket (100% opaque!)
                    if y == 13 and phase in (4, 7):
                        cv.set(x, y, R("stone", 1))
                    else:
                        cv.set(x, y, R("ink", 0 if y == 13 else 1))
    return cv


# =============================================================================
# 18. wz-v5-sign-hanging-iron.png (16x16)
# =============================================================================
def gen_sign_hanging_iron() -> Canvas:
    cv = Canvas(16, 16)
    # Wrought-iron vertical wall mounting backplate (x=1..2, y=1..9)
    for y in range(1, 10):
        cv.set(1, y, R("kuro", 0))
        cv.set(2, y, R("steel", 4 if y in (2, 8) else 2))

    # Horizontal wrought-iron arm (x=3..14, y=2..3) + curled scroll finial tip
    for x in range(3, 14):
        cv.set(x, 2, R("steel", 4 if x < 11 else 3))
        cv.set(x, 3, R("kuro", 1))
    cv.set(13, 1, R("steel", 4))
    cv.set(14, 1, R("kuro", 2))
    cv.set(14, 2, R("kuro", 1))
    cv.set(14, 3, R("kuro", 0))

    # Graceful S-scroll wrought-iron diagonal brace under arm (x=3..7, y=4..7)
    for bx, by, bc in (
        (3, 6, R("kuro", 2)),
        (3, 7, R("kuro", 1)),
        (4, 5, R("steel", 3)),
        (5, 4, R("kuro", 2)),
        (6, 4, R("steel", 3)),
    ):
        cv.set(bx, by, bc)

    # Twin short iron hanging chains (x=5 and x=12, y=4..5)
    for cx_chain in (5, 12):
        cv.set(cx_chain, 4, R("steel", 4))
        cv.set(cx_chain, 5, R("kuro", 2))

    # Swinging wooden & brass emblem plaque (x=4..13, y=6..14 — STRICTLY ZERO TEXT!)
    for y in range(6, 15):
        for x in range(4, 14):
            # Chamfered shield/tavern corners at (4,6), (13,6), (4,14), (13,14)
            if (x in (4, 13) and y in (6, 14)):
                continue
            if y == 6 or x == 4:
                cv.set(x, y, R("yellow", 4 if (x < 11 and y < 12) else 3))  # sunlit brass rim
            elif y == 14 or x == 13:
                cv.set(x, y, R("darkwood", 0))  # crisp 3/4 bottom/right edge
            else:
                cv.set(x, y, R("darkwood", 1))

    # Iconic golden cauldron & sparkling star emblem (x=6..11, y=7..13, ZERO LETTERS!)
    # Sparkling star at (8..9, 7..8)
    cv.set(8, 7, R("white", 6))
    cv.set(9, 7, R("yellow", 5))
    cv.set(7, 8, R("yellow", 4))
    cv.set(8, 8, R("yellow", 5))
    cv.set(10, 8, R("orange", 4))
    # Tiny golden cauldron (x=6..11, y=9..13)
    cv.hline(7, 10, 9, R("yellow", 5))          # cauldron lip
    cv.hline(6, 11, 10, R("yellow", 4))         # upper belly + handles
    cv.set(6, 10, R("orange", 3))
    cv.set(11, 10, R("orange", 2))
    cv.hline(7, 10, 11, R("yellow", 5))         # gleaming cauldron belly
    cv.set(10, 11, R("orange", 4))
    cv.hline(7, 10, 12, R("orange", 4))         # rounded bottom
    cv.set(7, 11, R("white", 6))                # specular highlight on cauldron
    cv.set(7, 13, R("orange", 3))               # left foot
    cv.set(10, 13, R("orange", 2))              # right foot
    return cv


# =============================================================================
# Preview Contact Sheet (/tmp/wz_v5_facades_preview.png ONLY — NEVER in pieces!)
# =============================================================================
def _make_sample_bg(w: int, h: int, kind: str) -> Image.Image:
    cv = Canvas(w, h)
    for y in range(h):
        for x in range(w):
            if kind == "slate_roof":
                course = y // 4
                seam = (y % 4 == 0) or ((x + (course % 2) * 3) % 6 == 0)
                cv.set(x, y, R("kawara", 2 if seam else (4 if (hash2d(x, y, 7) & 3) else 3)))
            elif kind == "cream_wall":
                cv.set(x, y, _stone_tex(x, y, 5, seed=31, ramp="cream"))
            else:
                # Scottish ashlar stone wall
                course = y // 6
                seam = (y % 6 == 0) or ((x + (course % 2) * 5) % 10 == 0)
                cv.set(x, y, R("stone", 2 if seam else (4 if (hash2d(x, y, 19) & 3) else 3)))
    return cv.im


def _make_checker(w: int, h: int, cell: int = 4) -> Image.Image:
    im = Image.new("RGBA", (w, h), (46, 44, 58, 255))
    px = im.load()
    assert px is not None
    for y in range(h):
        for x in range(w):
            if ((x // cell) + (y // cell)) % 2 == 1:
                px[x, y] = (68, 65, 82, 255)
    return im


def render_preview(built: list[tuple[str, Image.Image]]) -> Path:
    scale = 2
    cols = 3
    rows = (len(built) + cols - 1) // cols
    cell_w = 290
    cell_h = 166
    pad = 14
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = pad * 2 + rows * cell_h + 150

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (24, 22, 34, 255))
    draw = ImageDraw.Draw(sheet)

    roof_stems = {
        "wz-v5-roof-dormer",
        "wz-v5-roof-chimney-stone",
        "wz-v5-roof-chimney-brick",
        "wz-v5-turret-cone-slate",
    }
    cream_stems = {
        "wz-v5-win-tudor-lattice",
        "wz-v5-bay-sweets",
        "wz-v5-door-shop-wood",
        "wz-v5-sign-hanging-iron",
    }

    by_stem: dict[str, Image.Image] = {}
    for idx, (stem, im) in enumerate(built):
        by_stem[stem] = im
        r_i, c_i = divmod(idx, cols)
        x0 = pad + c_i * cell_w
        y0 = pad + r_i * cell_h
        draw.rectangle([x0, y0, x0 + cell_w - 8, y0 + cell_h - 8], fill=(34, 31, 46, 255), outline=(74, 70, 96, 255))
        draw.text((x0 + 8, y0 + 6), f"{idx + 1:02d}. {stem} ({im.width}x{im.height})", fill=(235, 230, 215, 255))

        # 1) Standalone 2x on checkerboard
        chk = _make_checker(im.width, im.height, cell=4)
        chk.alpha_composite(im, (0, 0))
        chk_2x = chk.resize((im.width * scale, im.height * scale), Image.Resampling.NEAREST)
        sheet.paste(chk_2x, (x0 + 12, y0 + 28))

        # 2) Composited 2x on wall/roof sample (with 4px margin around stamp)
        bg_kind = "slate_roof" if stem in roof_stems else ("cream_wall" if stem in cream_stems else "stone_wall")
        if stem == "wz-v5-parapet-crenel":
            # Show [Left][Mid][Mid][Right] = 64x32 seamless parapet cap over stone wall!
            samp = _make_sample_bg(64, 32, "stone_wall")
            # Clear top sky above y=10 so merlons silhouette against sky!
            sky = Image.new("RGBA", (64, 10), (38, 52, 84, 255))
            samp.paste(sky, (0, 0))
            left_t = im.crop((0, 0, 16, 16))
            mid_t = im.crop((16, 0, 32, 16))
            right_t = im.crop((32, 0, 48, 16))
            samp.alpha_composite(left_t, (0, 2))
            samp.alpha_composite(mid_t, (16, 2))
            samp.alpha_composite(mid_t, (32, 2))
            samp.alpha_composite(right_t, (48, 2))
            comp_2x = samp.resize((samp.width * scale, samp.height * scale), Image.Resampling.NEAREST)
            sheet.paste(comp_2x, (x0 + 132, y0 + 28))
        else:
            mw, mh = im.width + 8, im.height + 6
            samp = _make_sample_bg(mw, mh, bg_kind)
            samp.alpha_composite(im, (4, 3))
            comp_2x = samp.resize((mw * scale, mh * scale), Image.Resampling.NEAREST)
            sheet.paste(comp_2x, (x0 + 132, y0 + 28))

    # Bottom mini-assembly strip at 2x showing real façade composition!
    ay0 = pad + rows * cell_h + 6
    draw.text((pad + 4, ay0), "2x Composite Facade Mockup (Roof + Parapet + Turret + Chimneys + Dormer + Windows + Bays + Doors + Sign):", fill=(235, 230, 215, 255))
    mock = Image.new("RGBA", (320, 64), (32, 42, 68, 255))
    # Castle wing (x=0..159)
    mock.paste(_make_sample_bg(144, 18, "slate_roof"), (8, 4))
    mock.paste(_make_sample_bg(144, 42, "stone_wall"), (8, 22))
    p_im = by_stem["wz-v5-parapet-crenel"]
    mock.alpha_composite(p_im.crop((0, 0, 16, 16)), (8, 12))
    for px in range(24, 120, 16):
        mock.alpha_composite(p_im.crop((16, 0, 32, 16)), (px, 12))
    mock.alpha_composite(p_im.crop((32, 0, 48, 16)), (120, 12))
    mock.alpha_composite(by_stem["wz-v5-roof-chimney-stone"], (28, 0))
    mock.alpha_composite(by_stem["wz-v5-win-gothic-rose"], (16, 28))
    mock.alpha_composite(by_stem["wz-v5-door-gothic-double"], (56, 32))
    mock.alpha_composite(by_stem["wz-v5-win-gothic-lancet"], (96, 28))
    mock.alpha_composite(by_stem["wz-v5-turret-cone-slate"], (116, 0))

    # Village shop wing (x=168..312)
    mock.paste(_make_sample_bg(140, 22, "slate_roof"), (170, 4))
    mock.paste(_make_sample_bg(140, 38, "cream_wall"), (170, 26))
    mock.alpha_composite(by_stem["wz-v5-roof-dormer"], (192, 0))
    mock.alpha_composite(by_stem["wz-v5-roof-chimney-brick"], (256, 0))
    mock.alpha_composite(by_stem["wz-v5-bay-tomes"], (174, 30))
    mock.alpha_composite(by_stem["wz-v5-door-shop-wood"], (210, 32))
    mock.alpha_composite(by_stem["wz-v5-sign-hanging-iron"], (226, 28))
    mock.alpha_composite(by_stem["wz-v5-bay-sweets"], (244, 30))
    mock.alpha_composite(by_stem["wz-v5-win-arched-stone"], (282, 28))
    mock.alpha_composite(by_stem["wz-v5-door-castle-single"], (282, 32))

    mock_2x = mock.resize((mock.width * scale, mock.height * scale), Image.Resampling.NEAREST)
    sheet.paste(mock_2x, (pad + 4, ay0 + 18))

    preview_path = Path("/tmp/wz_v5_facades_preview.png")
    sheet.save(preview_path, format="PNG")
    return preview_path


def main() -> None:
    specs: list[tuple[str, Canvas]] = [
        ("wz-v5-win-gothic-lancet.png", gen_win_gothic_lancet()),
        ("wz-v5-win-gothic-rose.png", gen_win_gothic_rose()),
        ("wz-v5-win-tudor-lattice.png", gen_win_tudor_lattice()),
        ("wz-v5-win-arched-stone.png", gen_win_arched_stone()),
        ("wz-v5-bay-tomes.png", gen_bay_tomes()),
        ("wz-v5-bay-potions.png", gen_bay_potions()),
        ("wz-v5-bay-sweets.png", gen_bay_sweets()),
        ("wz-v5-bay-artifacts.png", gen_bay_artifacts()),
        ("wz-v5-door-gothic-double.png", gen_door_gothic_double()),
        ("wz-v5-door-castle-single.png", gen_door_castle_single()),
        ("wz-v5-door-shop-wood.png", gen_door_shop_wood()),
        ("wz-v5-door-conservatory.png", gen_door_conservatory()),
        ("wz-v5-roof-dormer.png", gen_roof_dormer()),
        ("wz-v5-roof-chimney-stone.png", gen_roof_chimney_stone()),
        ("wz-v5-roof-chimney-brick.png", gen_roof_chimney_brick()),
        ("wz-v5-turret-cone-slate.png", gen_turret_cone_slate()),
        ("wz-v5-parapet-crenel.png", gen_parapet_crenel()),
        ("wz-v5-sign-hanging-iron.png", gen_sign_hanging_iron()),
    ]

    built: list[tuple[str, Image.Image]] = []
    for filename, cv in specs:
        out_path = save_png(cv.im, filename)
        stem = filename[:-4]
        built.append((stem, cv.im))
        print(f"OK {stem:28s} {cv.w:2d}x{cv.h:<2d} -> {out_path}")

    preview = render_preview(built)
    print(f"PREVIEW -> {preview} ({len(built)} pieces)")


if __name__ == "__main__":
    main()
