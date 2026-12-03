#!/usr/bin/env python3
"""Worker W06 — Pack D: Bioluminescent Mushrooms & Atmospheric Overlay Stamps (`beodeul-ogv2-v4`).

Assigned 6 animated kits (strictly locked to `fable-city.json`, binary alpha 0/255, `#000000` = 0):
  1. `bd-v4-spore-mushroom`   (2x2 = 32x32, 12f, land)
  2. `bd-v4-butterflies-blue` (2x2 = 32x32, 12f, upper ambient overlay stamp)
  3. `bd-v4-fireflies-swarm`  (2x2 = 32x32, 12f, upper ambient overlay stamp)
  4. `bd-v4-petals-fall`      (2x2 = 32x32, 12f, upper ambient overlay stamp)
  5. `bd-v4-fish-shadow`      (2x2 = 32x32,  8f, water overlay stamp)
  6. `bd-v4-demon-ash-motes`  (2x2 = 32x32, 12f, upper ambient overlay stamp)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from ogv2_craft import (  # noqa: E402
    Canvas,
    Color,
    draw_ground_shadow,
    draw_sparkle,
    hash2d,
    rc,
    save_png_kit,
)


# ==============================================================================
# 1. `bd-v4-spore-mushroom` (32x32, 12 frames, land)
#    Decaying mossy nurse log + ferns + 5 bioluminescent cyan-azure toadstools
#    with pale cream/kinari gills & stems + pulsing cap spots & rising spores.
# ==============================================================================


def _sculpt_fern_frond(
    cv: Canvas,
    ox: int,
    oy: int,
    dx_dir: int,
    dy_dir: int,
    length: int,
    sway_px: int = 0,
) -> None:
    """Sculpt a delicate woodland fern frond with pinnae leaflets and dark leaf-vein base."""
    for step in range(length):
        t = step / max(1, length - 1)
        bend = int(round((t * t) * sway_px))
        fx = ox + int(round(step * dx_dir * 0.85)) + bend
        fy = oy + int(round(step * dy_dir * 0.55)) + (1 if t > 0.65 else 0)
        # Central rachis stem
        stem_c = rc("foliage", 1 if step < 2 else (3 if step < length - 2 else 4))
        cv.px(fx, fy, stem_c)
        # Paired pinnae leaflets tapering toward tip
        span = 2 if (1 <= step <= length - 3) else (1 if step < length - 1 else 0)
        for s in range(1, span + 1):
            # Upper/sunlit pinna
            ux, uy = fx - dy_dir * s, fy - s
            cv.px(ux, uy, rc("foliage", 4 if s == 1 else 3))
            # Lower/shaded pinna
            lx, ly = fx + dy_dir * s, fy + s
            cv.px(lx, ly, rc("foliage", 2 if s == 1 else 0))


def _sculpt_nurse_log_base() -> Canvas:
    """Static 3/4 decaying fallen log, cut hollow ring, woodland moss & pebbles."""
    cv = Canvas(32, 32)

    # Grounded contact shadow beneath fallen log & front sprouts
    draw_ground_shadow(
        cv,
        16.2,
        27.0,
        13.8,
        3.9,
        outer=rc("pavement", 1),
        inner=rc("ink", 0),
    )
    draw_ground_shadow(
        cv,
        8.5,
        27.8,
        6.2,
        2.6,
        outer=rc("pavement", 1),
        inner=rc("ink", 0),
    )

    # Back-left woodland fern cluster (behind left end of log)
    _sculpt_fern_frond(cv, 7, 23, -1, -1, 6, sway_px=0)
    _sculpt_fern_frond(cv, 6, 24, -1, 0, 5, sway_px=0)
    _sculpt_fern_frond(cv, 24, 22, 1, -1, 6, sway_px=0)

    # Decaying fallen nurse log running from (x=4, y=25) slightly up-right to (x=28, y=23)
    for x in range(4, 29):
        u = (x - 4) / 24.0
        cy = 25.4 - 1.8 * u + 0.35 * math.sin(u * 5.2)
        y_top = int(round(cy - 3.1))
        y_bot = int(round(cy + 3.0))
        for y in range(y_top, y_bot + 1):
            rel = (y - y_top) / max(1, y_bot - y_top)
            grain = hash2d(x // 2, y, 31)
            fine = hash2d(x, y, 77)
            if y == y_top or y == y_bot or x == 28:
                c = rc("wood", 0)
            elif rel < 0.28:
                # Sunlit top bark plane
                idx = 3 + (1 if (grain % 3 == 0) else 0)
                if (fine & 7) == 0 and x < 22:
                    idx = 4
                c = rc("wood", idx)
            elif rel < 0.62:
                # Mid-front furrowed bark
                idx = 2 + (1 if (grain % 2 == 0) else 0)
                if (x + y * 2) % 7 == 0:
                    idx = 1  # bark furrow crack
                c = rc("wood", idx)
            elif rel < 0.85:
                # Lower shaded bark cylinder
                c = rc("wood", 1 if (grain % 3 != 0) else 0)
            else:
                c = rc("wood", 0)
            cv.px(x, y, c)

    # Splintered right log end taper (x=26..29)
    cv.px(29, 23, rc("wood", 0))
    cv.px(29, 24, rc("wood", 1))
    cv.px(28, 22, rc("wood", 2))
    cv.px(27, 25, rc("darkwood", 1))

    # Hollow cut end-grain face on the left end of the log (cx=5.2, cy=25.5, rx=2.6, ry=3.2)
    for y in range(22, 30):
        for x in range(2, 9):
            d = ((x - 5.0) / 2.6) ** 2 + ((y - 25.4) / 3.2) ** 2
            if d <= 1.05:
                if d > 0.72:
                    cv.px(x, y, rc("wood", 0))
                elif d > 0.42:
                    # Pale sapwood growth ring
                    cv.px(x, y, rc("cedar", 4 if (x + y < 31) else 3))
                elif d > 0.18:
                    cv.px(x, y, rc("wood", 2))
                else:
                    # Dark rotted heartwood hollow
                    cv.px(x, y, rc("darkwood", 0 if x >= 5 else 1))

    # Lush velvet moss cushions draped over the log's top & crevices
    moss_pads = [
        (9.0, 23.0, 3.8, 1.9),
        (16.0, 22.6, 4.8, 2.1),
        (22.5, 22.0, 3.4, 1.7),
        (13.0, 25.8, 2.8, 1.4),
    ]
    for mcx, mcy, mrx, mry in moss_pads:
        for y in range(int(mcy - mry - 1), int(mcy + mry + 2)):
            for x in range(int(mcx - mrx - 1), int(mcx + mrx + 2)):
                d = ((x - mcx) / mrx) ** 2 + ((y - mcy) / mry) ** 2
                if d <= 1.0:
                    h = hash2d(x, y, 93)
                    light = -(x - mcx) * 0.4 - (y - mcy) * 0.9
                    if d > 0.78 and y > mcy:
                        c = rc("moss", 1)
                    elif light > 0.55:
                        c = rc("moss", 4 if (h % 3) else 5)
                    elif light > -0.35:
                        c = rc("moss", 3 if (h % 2 == 0) else 2)
                    else:
                        c = rc("moss", 1 if (h % 3 == 0) else 2)
                    cv.px(x, y, c)

    # Foreground small pebbles & fern frond tips on lower-left and lower-right
    _sculpt_fern_frond(cv, 23, 26, 1, 1, 5, sway_px=0)
    for px_c, py_c, rw in ((8, 29, 2), (20, 28, 2), (25, 28, 1)):
        cv.px(px_c, py_c, rc("stone", 3))
        cv.px(px_c + 1, py_c, rc("stone", 1))
        if rw >= 2:
            cv.px(px_c, py_c - 1, rc("stone", 4))
            cv.px(px_c + 1, py_c - 1, rc("stone", 2))

    return cv


def _draw_toadstool(
    cv: Canvas,
    *,
    stem_pts: list[tuple[int, int, int]],
    cap_cx: float,
    cap_cy: float,
    cap_rx: float,
    cap_ry: float,
    gill_rows: int,
    spots: list[tuple[int, int, int]],
    pulse_level: float,
) -> None:
    """Sculpt one 3/4 bioluminescent toadstool: curved cream stalk, pleated gills, cyan-azure cap & pulsing spots.

    `stem_pts`: list of `(cx, y, width)` from bottom root up to under-cap neck.
    `spots`: list of `(dx, dy, size)` relative to `(int(cap_cx), int(cap_cy))` (`size` 1 or 2).
    `pulse_level`: `0.0 .. 1.0` controlling cap spot & under-gill bioluminescence.
    """
    # 1. Curved organic cream/kinari stalk with soft dark-cream contour & sub-cap cyan bounce glow
    n_s = len(stem_pts)
    for idx_s, (sx, sy, sw) in enumerate(stem_pts):
        x0 = sx - sw // 2
        x1 = x0 + sw - 1
        near_cap = idx_s >= n_s - 2
        near_root = idx_s == 0
        for x in range(x0, x1 + 1):
            if sw >= 3 and (x == x0 or x == x1):
                # Soft warm stalk contour
                c = rc("cream", 1 if x == x0 else 0)
            elif near_root:
                c = rc("moss", 2) if (x + sy) % 2 == 0 else rc("cream", 2)
            elif near_cap and pulse_level > 0.55 and x < x1:
                # Subtle cyan bioluminescent reflection right beneath the glowing gills
                c = rc("glass", 6) if pulse_level > 0.82 else rc("cream", 5)
            else:
                rel_x = (x - x0) / max(1, sw - 1)
                if rel_x < 0.42:
                    c = rc("cream", 5 if idx_s > 1 else 4)
                elif rel_x < 0.75:
                    c = rc("cream", 3)
                else:
                    c = rc("cream", 2)
            cv.px(x, sy, c)

    # 2. Visible 3/4 underside pleated cream/kinari gills crescent along lower rim of cap
    gx_min = int(math.ceil(cap_cx - cap_rx + 1))
    gx_max = int(math.floor(cap_cx + cap_rx - 1))
    gill_y_base = int(round(cap_cy + cap_ry * 0.65))
    for gy_off in range(gill_rows):
        gy = gill_y_base + gy_off
        shrink = gy_off
        for x in range(gx_min + shrink, gx_max - shrink + 1):
            if x == gx_min + shrink or x == gx_max - shrink:
                cv.px(x, gy, rc("cream", 1))
            else:
                # Alternating pleated lamellae ridges
                pleat = (x - int(cap_cx)) % 2 == 0
                if pleat:
                    cv.px(x, gy, rc("cream", 5 if pulse_level > 0.65 else 4))
                else:
                    cv.px(x, gy, rc("kinari", 2 if gy_off == 0 else 1))

    # 3. Domed 3/4 fantasy toadstool cap (`teal[0]` contour, `teal[1..5]`, `glass[4..6]`, `blue[3]`)
    cap_pts: set[tuple[int, int]] = set()
    ymin = int(math.floor(cap_cy - cap_ry - 1))
    ymax = gill_y_base
    xmin = int(math.floor(cap_cx - cap_rx - 1))
    xmax = int(math.ceil(cap_cx + cap_rx + 1))
    for y in range(ymin, ymax + 1):
        # Bell/umbrella profile: slightly wider skirt flare near bottom of cap
        ny = (y - cap_cy) / max(1.0, cap_ry)
        skirt_flare = 1.08 if ny > 0.15 else 1.0
        eff_rx = cap_rx * skirt_flare
        for x in range(xmin, xmax + 1):
            nx = (x - cap_cx) / max(1.0, eff_rx)
            # Dome above center, gently arched rim at bottom
            if ny < 0:
                inside = (nx * nx + ny * ny) <= 1.0
            else:
                inside = abs(nx) <= math.sqrt(max(0.0, 1.0 - (ny * 0.82) ** 2))
            if inside:
                cap_pts.add((x, y))

    for x, y in cap_pts:
        is_edge = any(
            (x + dx, y + dy) not in cap_pts
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        # Keep bottom rim crisp against the pale gills rather than heavy dark border everywhere
        if is_edge:
            if y == ymax and (gx_min < x < gx_max):
                cv.px(x, y, rc("teal", 1 if pulse_level < 0.5 else 2))
            else:
                cv.px(x, y, rc("teal", 0))
            continue

        nx = (x - cap_cx) / max(1.0, cap_rx)
        ny = (y - cap_cy) / max(1.0, cap_ry)
        # Top-left directional light + internal bioluminescence boost
        light = -nx * 0.58 - ny * 0.78 + pulse_level * 0.22
        if light > 0.58:
            c = rc("glass", 6) if pulse_level > 0.6 else rc("teal", 5)
        elif light > 0.22:
            c = rc("teal", 4 if ((x + y) % 3 != 0) else 5)
        elif light > -0.15:
            c = rc("glass", 4) if ((x * 3 + y) % 4 == 0) else rc("teal", 3)
        elif light > -0.48:
            c = rc("blue", 3) if nx > 0.15 else rc("teal", 2)
        else:
            c = rc("teal", 1)
        cv.px(x, y, c)

    # 4. Glowing bioluminescent cap spots (pulsing across frames)
    icx, icy = int(round(cap_cx)), int(round(cap_cy))
    for sdx, sdy, sz in spots:
        sx, sy = icx + sdx, icy + sdy
        if (sx, sy) not in cap_pts:
            continue
        if pulse_level > 0.72:
            core_c = rc("white", 6)
            rim_c = rc("glass", 6)
        elif pulse_level > 0.38:
            core_c = rc("glass", 6)
            rim_c = rc("teal", 5)
        else:
            core_c = rc("teal", 5)
            rim_c = rc("glass", 4)
        cv.px(sx, sy, core_c)
        if sz >= 2:
            for hx, hy in ((sx + 1, sy), (sx, sy + 1)):
                if (hx, hy) in cap_pts:
                    # Avoid overwriting outer contour
                    has_all = all(
                        (hx + ddx, hy + ddy) in cap_pts
                        for ddx, ddy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                    )
                    if has_all:
                        cv.px(hx, hy, rim_c)


def build_spore_mushroom() -> None:
    """Build `bd-v4-spore-mushroom` (32x32, 12 frames, land)."""
    n_frames = 12
    static_log = _sculpt_nurse_log_base()

    # 8 rising spore trajectories: `(origin_x, origin_y, rise_h, sway_amp, phase_off)`
    spores = [
        (14.0, 8.0, 7.0, 1.6, 0.08),
        (17.5, 9.0, 7.5, -1.5, 0.58),
        (6.5, 13.5, 8.5, 1.4, 0.25),
        (24.5, 11.5, 8.5, -1.4, 0.75),
        (11.0, 11.0, 9.0, -1.3, 0.42),
        (20.5, 13.0, 9.0, 1.5, 0.91),
        (12.0, 19.0, 7.5, 1.1, 0.16),
        (21.5, 17.5, 7.0, -1.1, 0.66),
    ]

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = static_log.clone()
        theta = 2.0 * math.pi * (f / n_frames)

        # Gentle fern tip sway on frame wave
        sway_l = int(round(math.sin(theta) * 0.7))
        if sway_l != 0:
            cv.px(2 + max(0, sway_l), 19, rc("foliage", 4))
            cv.px(29 + min(0, sway_l), 19, rc("foliage", 4))

        # Staggered bioluminescence pulses (0.0 .. 1.0) for each of the 5 toadstools
        p_back_r = 0.5 + 0.5 * math.sin(theta - 0.9)
        p_mid_l = 0.5 + 0.5 * math.sin(theta + 1.1)
        p_hero = 0.5 + 0.5 * math.sin(theta + 0.35)
        p_sub_r = 0.5 + 0.5 * math.sin(theta + 2.2)
        p_sub_l = 0.5 + 0.5 * math.sin(theta - 2.0)

        # Back-to-front painter's order for the 5 sprouted toadstools:
        # (1) Medium-Right Tall Toadstool on upper-right log
        _draw_toadstool(
            cv,
            stem_pts=[(24, 22, 3), (24, 21, 3), (23, 20, 3), (23, 19, 3), (24, 18, 3), (24, 17, 3), (24, 16, 3)],
            cap_cx=24.0,
            cap_cy=13.2,
            cap_rx=4.4,
            cap_ry=3.2,
            gill_rows=2,
            spots=[(-2, -1, 2), (1, -2, 1), (2, 0, 1)],
            pulse_level=p_back_r,
        )

        # (2) Medium-Left Tilted Toadstool on left moss pad
        _draw_toadstool(
            cv,
            stem_pts=[(8, 24, 3), (8, 23, 3), (8, 22, 3), (7, 21, 3), (7, 20, 3), (7, 19, 3)],
            cap_cx=7.0,
            cap_cy=16.0,
            cap_rx=4.5,
            cap_ry=3.2,
            gill_rows=2,
            spots=[(-2, -1, 2), (1, -1, 1), (-1, 1, 1)],
            pulse_level=p_mid_l,
        )

        # (3) Central Hero Crooked Toadstool (largest canopy)
        _draw_toadstool(
            cv,
            stem_pts=[
                (16, 24, 4),
                (16, 23, 4),
                (17, 22, 4),
                (17, 21, 4),
                (16, 20, 4),
                (16, 19, 4),
                (15, 18, 4),
                (15, 17, 4),
                (15, 16, 4),
                (15, 15, 4),
            ],
            cap_cx=15.0,
            cap_cy=11.0,
            cap_rx=6.3,
            cap_ry=4.4,
            gill_rows=2,
            spots=[(-3, -1, 2), (0, -2, 2), (3, -1, 1), (-1, 1, 2), (2, 1, 1)],
            pulse_level=p_hero,
        )

        # (4) Foreground Small Right Sprout
        _draw_toadstool(
            cv,
            stem_pts=[(21, 25, 2), (21, 24, 2), (21, 23, 2), (21, 22, 3)],
            cap_cx=21.0,
            cap_cy=19.8,
            cap_rx=3.4,
            cap_ry=2.4,
            gill_rows=1,
            spots=[(-1, -1, 1), (1, 0, 1)],
            pulse_level=p_sub_r,
        )

        # (5) Foreground Small Left-Center Button Sprout
        _draw_toadstool(
            cv,
            stem_pts=[(12, 26, 2), (12, 25, 2), (12, 24, 3), (12, 23, 3)],
            cap_cx=11.8,
            cap_cy=21.2,
            cap_rx=3.2,
            cap_ry=2.3,
            gill_rows=1,
            spots=[(-1, 0, 1), (1, -1, 1)],
            pulse_level=p_sub_l,
        )

        # Rising glowing spore motes drifting upward & pulsing across 12 frames
        for s_idx, (ox, oy, rise_h, amp, p_off) in enumerate(spores):
            prog = ((f / n_frames) + p_off) % 1.0
            sy = int(round(oy - prog * rise_h))
            sx = int(round(ox + math.sin(prog * math.pi * 2.0 + s_idx) * amp))
            if not (1 <= sx <= 30 and 1 <= sy <= 28):
                continue
            if prog < 0.25:
                # Freshly released bright mana spore near cap
                cv.px(sx, sy, rc("white", 6))
                cv.px_if_empty(sx, sy + 1, rc("teal", 5))
            elif prog < 0.55:
                # Peak glowing plus-mote floating in mid-air
                draw_sparkle(cv, sx, sy, 2 if (s_idx % 2 == 0) else 1, core=rc("white", 6), arm=rc("glass", 5))
                if s_idx % 2 == 1:
                    cv.px_if_empty(sx + 1, sy, rc("teal", 5))
            elif prog < 0.80:
                # Soft cyan-azure spore drifting higher
                cv.px(sx, sy, rc("glass", 5) if prog < 0.68 else rc("teal", 4))
                cv.px_if_empty(sx - 1, sy, rc("blue", 3))
            elif prog < 0.93:
                # Fading deep-cyan speck before vanishing
                cv.px(sx, sy, rc("teal", 2))

        frames.append(cv)

    save_png_kit("bd-v4-spore-mushroom", frames, rep_frame=2)


# ==============================================================================
# 2. `bd-v4-butterflies-blue` (32x32, 12 frames, UPPER AMBIENT OVERLAY STAMP)
#    Three crisp morpho/mana butterflies flying along figure-8 / orbital loops,
#    2-state/3-state flapping wings + trailing cyan sparkle dust. Zero ground pad!
# ==============================================================================


def _draw_morpho_butterfly(
    cv: Canvas,
    cx: int,
    cy: int,
    wing_state: int,
    facing_right: bool,
    bank_variant: int = 0,
) -> None:
    """Sculpt a crisp pixel-art blue morpho / elven_journey mana butterfly centered at `(cx, cy)`.

    `wing_state`:
      - `2`: Open spread wings (graceful tapered morpho forewings + rounded hindwings,
             `navy[1]` wing-tip trim, `blue[3..5]` & `glass[4..6]` iridescent scales, `white[6]` spots).
      - `1`: Mid-beat half-angled wings.
      - `0`: Folded upstroke wings (`glass[6]` shimmer + `navy[1]` margin).
    """
    mir = 1 if facing_right else -1

    if wing_state == 2 and bank_variant == 1:
        # Diagonally banking open butterfly (gliding gracefully along curve)
        pixels: list[tuple[int, int, Color]] = [
            # Tilted slender body + antennae
            (-mir, 1, rc("navy", 0)),
            (0, 0, rc("navy", 1)),
            (mir, -1, rc("navy", 0)),
            (mir, -3, rc("blue", 3)),
            (mir * 2, -2, rc("blue", 3)),
            # Upper-back swept forewing (broad & luminous)
            (-mir * 3, -3, rc("navy", 1)),
            (-mir * 2, -4, rc("navy", 1)),
            (-mir, -4, rc("blue", 4)),
            (-mir * 4, -2, rc("navy", 1)),
            (-mir * 3, -2, rc("white", 6)),
            (-mir * 2, -3, rc("glass", 6)),
            (-mir, -3, rc("glass", 5)),
            (-mir * 3, -1, rc("blue", 4)),
            (-mir * 2, -2, rc("glass", 6)),
            (-mir, -2, rc("blue", 5)),
            (0, -2, rc("blue", 4)),
            (-mir * 2, -1, rc("glass", 5)),
            (-mir, -1, rc("blue", 4)),
            # Lower-front swept forewing + hindwings
            (mir * 2, 0, rc("blue", 4)),
            (mir * 3, 0, rc("glass", 5)),
            (mir * 4, 0, rc("navy", 1)),
            (mir, 1, rc("blue", 5)),
            (mir * 2, 1, rc("glass", 6)),
            (mir * 3, 1, rc("white", 6)),
            (mir * 4, 1, rc("navy", 1)),
            (mir, 2, rc("glass", 4)),
            (mir * 2, 2, rc("blue", 4)),
            (mir * 3, 2, rc("navy", 1)),
            # Trailing hindwing lobe
            (-mir * 3, 0, rc("navy", 1)),
            (-mir * 2, 0, rc("blue", 4)),
            (-mir * 2, 1, rc("glass", 4)),
            (-mir * 3, 1, rc("navy", 1)),
            (-mir, 2, rc("blue", 3)),
            (0, 2, rc("navy", 1)),
        ]
        for dx, dy, col in pixels:
            cv.px(cx + dx, cy + dy, col)

    elif wing_state == 2:
        # Classic tapered swallowtail/morpho open wings (curved wingtips, NOT flat rectangles!)
        pixels = [
            # Slender dark-indigo thorax & abdomen + V-antennae
            (0, -2, rc("navy", 1)),
            (0, -1, rc("navy", 0)),
            (0, 0, rc("navy", 1)),
            (0, 1, rc("navy", 0)),
            (0, 2, rc("navy", 1)),
            (-1, -3, rc("blue", 3)),
            (1, -3, rc("blue", 3)),
            # Left tapered forewing (tips flare at y=-3..-2, narrow waist at y=0)
            (-4, -3, rc("navy", 1)),
            (-3, -3, rc("navy", 1)),
            (-2, -3, rc("blue", 3)),
            (-4, -2, rc("navy", 1)),
            (-3, -2, rc("white", 6)),   # crisp white apical wing spot
            (-2, -2, rc("glass", 6)),
            (-1, -2, rc("glass", 5)),
            (-3, -1, rc("blue", 4)),
            (-2, -1, rc("glass", 5)),
            (-1, -1, rc("blue", 5)),
            (-2, 0, rc("blue", 3)),
            (-1, 0, rc("glass", 4)),
            # Right tapered forewing
            (4, -3, rc("navy", 1)),
            (3, -3, rc("navy", 1)),
            (2, -3, rc("blue", 3)),
            (4, -2, rc("navy", 1)),
            (3, -2, rc("white", 6)),    # crisp white apical wing spot
            (2, -2, rc("glass", 6)),
            (1, -2, rc("glass", 5)),
            (3, -1, rc("blue", 4)),
            (2, -1, rc("glass", 5)),
            (1, -1, rc("blue", 5)),
            (2, 0, rc("blue", 3)),
            (1, 0, rc("glass", 4)),
            # Rounded swallowtail hindwings (y=+1..+3)
            (-3, 1, rc("navy", 1)),
            (-2, 1, rc("glass", 5)),
            (-1, 1, rc("blue", 4)),
            (-2, 2, rc("blue", 4)),
            (-1, 2, rc("glass", 4)),
            (-2, 3, rc("navy", 1)),
            (3, 1, rc("navy", 1)),
            (2, 1, rc("glass", 5)),
            (1, 1, rc("blue", 4)),
            (2, 2, rc("blue", 4)),
            (1, 2, rc("glass", 4)),
            (2, 3, rc("navy", 1)),
        ]
        for dx, dy, col in pixels:
            cv.px(cx + dx, cy + dy, col)
        cv.px(cx + mir * 2, cy - 1, rc("glass", 6))

    elif wing_state == 1:
        # Half-spread mid-flap V-wings (`7x6`)
        pixels = [
            (0, -1, rc("navy", 0)),
            (0, 0, rc("navy", 1)),
            (0, 1, rc("navy", 0)),
            (-1, -2, rc("blue", 3)),
            (1, -2, rc("blue", 3)),
            # Left V-wing
            (-3, -3, rc("navy", 1)),
            (-2, -3, rc("navy", 1)),
            (-3, -2, rc("white", 6)),
            (-2, -2, rc("glass", 6)),
            (-1, -1, rc("glass", 5)),
            (-2, -1, rc("blue", 5)),
            (-2, 0, rc("blue", 4)),
            (-1, 0, rc("blue", 3)),
            (-1, 1, rc("navy", 1)),
            # Right V-wing
            (3, -3, rc("navy", 1)),
            (2, -3, rc("navy", 1)),
            (3, -2, rc("white", 6)),
            (2, -2, rc("glass", 6)),
            (1, -1, rc("glass", 5)),
            (2, -1, rc("blue", 5)),
            (2, 0, rc("blue", 4)),
            (1, 0, rc("blue", 3)),
            (1, 1, rc("navy", 1)),
        ]
        for dx, dy, col in pixels:
            cv.px(cx + dx, cy + dy, col)

    else:
        # Folded upstroke wings (`wing_state == 0`) — graceful raised dorsal profile
        pixels = [
            (0, 0, rc("navy", 0)),
            (0, 1, rc("navy", 1)),
            (-mir, 2, rc("navy", 0)),
            (mir, -1, rc("navy", 1)),
            (mir * 2, -2, rc("blue", 3)),
            (-mir, -3, rc("navy", 1)),
            (0, -4, rc("navy", 1)),
            (mir, -4, rc("navy", 1)),
            (-mir, -2, rc("blue", 4)),
            (0, -3, rc("white", 6)),
            (mir, -3, rc("glass", 6)),
            (-mir, -1, rc("blue", 3)),
            (0, -2, rc("glass", 6)),
            (mir, -2, rc("blue", 5)),
            (0, -1, rc("glass", 5)),
            (-mir, 0, rc("glass", 4)),
            (-mir * 2, -1, rc("navy", 1)),
            (-mir * 2, 0, rc("blue", 3)),
            (-mir, 1, rc("blue", 4)),
        ]
        for dx, dy, col in pixels:
            cv.px(cx + dx, cy + dy, col)


def _butterfly_pose(b_idx: int, t_frac: float) -> tuple[float, float, bool]:
    """Smooth closed figure-8 / orbital trajectory `(x, y, facing_right)` well-balanced across 32x32."""
    ang = 2.0 * math.pi * (t_frac % 1.0)
    if b_idx == 0:
        # Upper-left figure-8 around (9.0, 8.5) -> balanced on left half!
        x = 9.0 + 3.6 * math.sin(ang - 0.5)
        y = 8.5 + 2.2 * math.sin(2.0 * ang - 0.5)
        vx = math.cos(ang - 0.5)
    elif b_idx == 1:
        # Mid-right sweeping orbit around (23.0, 12.5)
        x = 23.0 + 3.5 * math.cos(ang - 0.9)
        y = 12.5 + 3.0 * math.sin(ang - 0.9)
        vx = -math.sin(ang - 0.9)
    else:
        # Lower-center-left figure-8 around (14.5, 23.5)
        x = 14.5 - 4.5 * math.cos(ang + 0.7)
        y = 23.5 + 2.1 * math.sin(2.0 * ang + 0.7)
        vx = math.sin(ang + 0.7)
    return x, y, (vx >= 0.0)


def build_butterflies_blue() -> None:
    """Build `bd-v4-butterflies-blue` (32x32, 12 frames, upper ambient overlay stamp)."""
    n_frames = 12
    # At `f=2` (`rep_frame=2`), ALL THREE butterflies have `2` (open spread wings),
    # with #1 using the diagonal banking open pose for lively natural variety!
    flap_schedules = [
        [2, 1, 2, 2, 0, 1, 2, 1, 2, 2, 0, 1],
        [0, 1, 2, 1, 0, 2, 2, 1, 0, 1, 2, 2],
        [2, 0, 2, 1, 2, 0, 1, 2, 2, 0, 1, 2],
    ]

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = Canvas(32, 32)  # Strictly transparent background, ZERO ground pad!
        t_now = f / n_frames

        # 1. Trailing cyan mana sparkle dust along each butterfly's wake (far enough back to stay visible!)
        for b_idx in range(3):
            for lag, offset_y in ((1, 2), (2, 0), (3, -2)):
                t_prev = (t_now - lag * (1.35 / n_frames)) % 1.0
                px_f, py_f, _ = _butterfly_pose(b_idx, t_prev)
                tx = int(round(px_f)) + ((b_idx + lag) % 3 - 1)
                ty = int(round(py_f)) + offset_y
                if not (2 <= tx <= 29 and 2 <= ty <= 29):
                    continue
                if lag == 1:
                    if (f + b_idx) % 3 == 2:
                        draw_sparkle(cv, tx, ty, 2, core=rc("white", 6), arm=rc("glass", 5))
                    else:
                        cv.px(tx, ty, rc("white", 6) if (f + b_idx) % 2 == 0 else rc("glass", 6))
                elif lag == 2:
                    cv.px(tx, ty, rc("glass", 5) if (f + b_idx) % 2 == 0 else rc("teal", 4))
                else:
                    cv.px(tx, ty, rc("blue", 4))

        # 2. Render the 3 morpho/mana butterflies
        for b_idx in range(3):
            bx_f, by_f, facing_r = _butterfly_pose(b_idx, t_now)
            bx = max(5, min(26, int(round(bx_f))))
            by = max(5, min(27, int(round(by_f))))
            w_state = flap_schedules[b_idx][f]
            bank = 1 if (b_idx == 1 or (b_idx == 2 and f >= 6)) else 0
            _draw_morpho_butterfly(cv, bx, by, w_state, facing_r, bank_variant=bank)

        frames.append(cv)

    save_png_kit("bd-v4-butterflies-blue", frames, rep_frame=2)


# ==============================================================================
# 3. `bd-v4-fireflies-swarm` (32x32, 12 frames, UPPER AMBIENT OVERLAY STAMP)
#    Seven drifting forest/marsh fireflies with dark-olive body (`foliage[0..1]`),
#    translucent wing (`coolwhite[4]`), and staggered breathing lantern tails!
# ==============================================================================


def _firefly_pos(idx: int, t_frac: float) -> tuple[int, int, int]:
    """Closed seamless gentle drift path `(x, y, dir_x)` for each of the 7 fireflies."""
    # `(cx, cy, rx, ry, kx, ky, phase)` carefully spaced across the 32x32 tile pair
    orbits = [
        (7.5, 7.5, 2.8, 2.2, 1, 2, 0.15),
        (23.5, 7.0, 3.0, 2.0, 1, 1, 1.40),
        (15.5, 12.5, 3.4, 2.3, 1, 2, 2.65),
        (6.8, 18.5, 2.6, 2.5, 1, 1, 3.80),
        (25.0, 18.0, 2.8, 2.4, 1, 2, 4.95),
        (12.0, 25.0, 3.2, 2.1, 1, 1, 0.85),
        (22.5, 26.0, 2.9, 2.0, 1, 2, 2.15),
    ]
    cx, cy, rx, ry, kx, ky, ph = orbits[idx]
    ang = 2.0 * math.pi * (t_frac % 1.0)
    fx = cx + rx * math.cos(kx * ang + ph)
    fy = cy + ry * math.sin(ky * ang + ph)
    vx = -rx * kx * math.sin(kx * ang + ph)
    return int(round(fx)), int(round(fy)), (1 if vx >= 0 else -1)


def _draw_firefly(
    cv: Canvas,
    x: int,
    y: int,
    dir_x: int,
    breath_step: int,
    wing_up: bool,
) -> None:
    """Draw a single forest firefly with `foliage[0..1]` body, `coolwhite[4]` wing & multi-stage lantern.

    `breath_step` in `0..11`:
      - `0, 1`: Stage 0 — quiet olive-lime ember (`foliage[5]`)
      - `2, 3, 10, 11`: Stage 1 — soft lime-gold lantern (`foliage[5]` + `yellow[4]`)
      - `4, 5, 8, 9`: Stage 2 — bright warm lantern (`yellow[5]` core + `yellow[4]`/`foliage[5]` 4-halo)
      - `6, 7`: Stage 3 — full peak breathing cross-halo (`white[6]`/`yellow[5]` core + extended cross halo!)
    """
    # Lantern tail sits at `(x, y)`; tiny insect thorax/head sits 1px ahead & above `(x + dir_x, y - 1)`
    hx, hy = x + dir_x, y - 1

    # Stage-dependent concentric pixel lantern halo (drawn BEFORE insect body so body stays crisp!)
    if breath_step in (6, 7):
        # Stage 3: Full radiant cross halo
        for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
            cv.px_if_empty(x + dx, y + dy, rc("foliage", 5))
        for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            cv.px_if_empty(x + dx, y + dy, rc("moss", 4))
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            cv.px(x + dx, y + dy, rc("yellow", 5) if breath_step == 6 else rc("yellow", 4))
        cv.px(x, y, rc("white", 6))
    elif breath_step in (4, 5, 8, 9):
        # Stage 2: Medium golden-chartreuse cross glow
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            cv.px_if_empty(x + dx, y + dy, rc("foliage", 5) if breath_step in (4, 9) else rc("yellow", 4))
        cv.px(x, y, rc("yellow", 5))
    elif breath_step in (2, 3, 10, 11):
        # Stage 1: Gentle lime-yellow glow
        cv.px_if_empty(x - dir_x, y, rc("foliage", 5))
        cv.px_if_empty(x, y + 1, rc("foliage", 4))
        cv.px(x, y, rc("yellow", 4))
    else:
        # Stage 0: Dim breathing ember
        cv.px(x, y, rc("foliage", 5))

    # Tiny dark-olive firefly thorax & head (`foliage[1]` + `foliage[0]`) placed cleanly outside core glow
    cv.px(hx, hy, rc("foliage", 1))
    cv.px(hx + dir_x, hy - 1, rc("foliage", 0))

    # Translucent fluttering wing pixels (`coolwhite[4]` / `coolwhite[5]`) flanking upper thorax
    if wing_up:
        cv.px(hx, hy - 1, rc("coolwhite", 5))
        cv.px_if_empty(hx - dir_x, hy - 2, rc("coolwhite", 4))
    else:
        cv.px(hx - dir_x, hy - 1, rc("coolwhite", 4))
        cv.px_if_empty(hx + dir_x, hy, rc("coolwhite", 4))


def build_fireflies_swarm() -> None:
    """Build `bd-v4-fireflies-swarm` (32x32, 12 frames, upper ambient overlay stamp)."""
    n_frames = 12
    # Staggered breathing phase offsets across the 7 fireflies:
    # At `f=2` (`rep_frame=2`), steps are `[4, 6, 1, 7, 9, 2, 5]`:
    #   - #1 & #3 at peak cross-halo (6, 7)
    #   - #0, #4, #6 at medium golden glow (4, 9, 5)
    #   - #5 at soft lime (2)
    #   - #2 at quiet olive-lime ember (1)
    phase_steps = [2, 4, 11, 5, 7, 0, 3]

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = Canvas(32, 32)  # Strictly transparent background!
        t_now = f / n_frames

        # Faint trailing marsh-light dust specks behind peak fireflies
        for idx in range(7):
            b_step = (f + phase_steps[idx]) % n_frames
            if b_step in (5, 6, 7, 8):
                tx, ty, _ = _firefly_pos(idx, (t_now - 1.5 / n_frames) % 1.0)
                cv.px_if_empty(tx, ty, rc("foliage", 5) if b_step in (6, 7) else rc("moss", 4))

        # Draw all 7 weaving fireflies
        for idx in range(7):
            fx, fy, dir_x = _firefly_pos(idx, t_now)
            b_step = (f + phase_steps[idx]) % n_frames
            wing_up = ((f + idx) % 2) == 0
            _draw_firefly(cv, fx, fy, dir_x, b_step, wing_up)

        frames.append(cv)

    save_png_kit("bd-v4-fireflies-swarm", frames, rep_frame=2)


# ==============================================================================
# 4. `bd-v4-petals-fall` (32x32, 12 frames, UPPER AMBIENT OVERLAY STAMP)
#    Nine sculpted blossom petals (sakura pink `pink[3..5]` & elven_journey pure white
#    `white[4..6]`/`cream[5]`) + 3 golden dust glints (`yellow[4..5]`), seamless
#    `mod 32` diagonal wind drift & tumbling across 12 frames.
# ==============================================================================


def _put_wrapped(cv: Canvas, x: int, y: int, c: Color) -> None:
    """Toroidal `mod 32` pixel placement for 100% seamless tiling & frame loop."""
    cv.px(x % 32, y % 32, c)


def _draw_sculpted_petal(
    cv: Canvas,
    cx: int,
    cy: int,
    tumble_pose: int,
    is_sakura: bool,
) -> None:
    """Draw a curved 2x3 / 3x2 / crescent blossom petal (5-6px, 2-3 tone shading) with `mod 32` wrap."""
    if is_sakura:
        c_hi = rc("pink", 5)
        c_mid = rc("pink", 4)
        c_sh = rc("pink", 3)
    else:
        # elven_journey pure white meadow blossom petal with warm cream calyx base
        c_hi = rc("white", 6)
        c_mid = rc("white", 5)
        c_sh = rc("cream", 5) if (tumble_pose % 2 == 0) else rc("white", 4)

    pose = tumble_pose % 4
    if pose == 0:
        # 3x2 cupped horizontal boat-petal catching top-left light
        pts = [
            (-1, 0, c_hi),
            (0, 0, c_hi),
            (1, -1, c_mid),
            (-1, 1, c_mid),
            (0, 1, c_sh),
            (1, 0, c_sh),
        ]
    elif pose == 1:
        # 2x3 tumbling tilted vertical petal
        pts = [
            (0, -1, c_hi),
            (-1, 0, c_hi),
            (0, 0, c_mid),
            (-1, 1, c_mid),
            (0, 1, c_sh),
        ]
    elif pose == 2:
        # 3x2 wind-flipped arched petal
        pts = [
            (-1, -1, c_hi),
            (0, -1, c_hi),
            (1, 0, c_mid),
            (0, 0, c_mid),
            (1, 1, c_sh),
        ]
    else:
        # 2x3 reverse-cupped vertical glide
        pts = [
            (0, -1, c_hi),
            (1, -1, c_mid),
            (0, 0, c_hi),
            (1, 0, c_sh),
            (0, 1, c_sh),
        ]

    for dx, dy, col in pts:
        _put_wrapped(cv, cx + dx, cy + dy, col)


def build_petals_fall() -> None:
    """Build `bd-v4-petals-fall` (32x32, 12 frames, upper ambient overlay stamp)."""
    n_frames = 12
    # 9 blossom petals: `(x_at_f2, y_at_f2, is_sakura, base_pose, flutter_phase, tumble_speed)`
    # Anchored at `f=2` so every petal on `rep_frame=2` sits cleanly inside `[3..28, 3..28]`
    # while drifting `(+32, +32) mod 32` across the full 12-frame loop!
    petals_spec = [
        (5, 5, True, 0, 0.2, 1),
        (15, 4, False, 2, 1.5, 1),
        (26, 6, True, 1, 2.8, 1),
        (9, 12, False, 3, 4.1, 1),
        (20, 11, True, 0, 5.2, 1),
        (4, 20, True, 2, 1.0, 1),
        (14, 19, False, 1, 2.3, 1),
        (26, 18, False, 0, 3.7, 1),
        (19, 26, True, 3, 4.9, 1),
    ]

    # 3 golden mana dust glints `(x_at_f2, y_at_f2, phase_step)` with staggered twinkle phases!
    gold_glints = [
        (11, 7, 0),
        (24, 14, 1),
        (8, 26, 2),
    ]

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = Canvas(32, 32)  # Strictly transparent background!
        df = f - 2  # 0 at `rep_frame=2`; advances smoothly and wraps `mod 32` over 12 frames
        ang = 2.0 * math.pi * (df / n_frames)

        # 1. 3 Golden mana dust glints (`yellow[4..5]` + staggered `white[6]` core twinkle)
        for gx2, gy2, g_ph in gold_glints:
            sway = 1.6 * (math.sin(ang + g_ph * 1.1) - math.sin(g_ph * 1.1))
            gx = int(round(gx2 + (df * 32.0 / n_frames) + sway)) % 32
            gy = int(round(gy2 + (df * 32.0 / n_frames) - sway * 0.5)) % 32
            twinkle = (f + g_ph) % 4
            if twinkle == 2:
                _put_wrapped(cv, gx, gy, rc("white", 6))
                for ddx, ddy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    _put_wrapped(cv, gx + ddx, gy + ddy, rc("yellow", 4))
            elif twinkle in (1, 3):
                _put_wrapped(cv, gx, gy, rc("yellow", 5))
                _put_wrapped(cv, gx + 1, gy, rc("yellow", 4))
            else:
                _put_wrapped(cv, gx, gy, rc("yellow", 4))

        # 2. 9 Sculpted sakura pink & elven_journey pure-white petals tumbling diagonally
        for p_idx, (px2, py2, is_sakura, base_pose, fl_ph, t_spd) in enumerate(petals_spec):
            flutter = 2.1 * (math.sin(ang + fl_ph) - math.sin(fl_ph))
            px = int(round(px2 + (df * 32.0 / n_frames) + flutter)) % 32
            py = int(round(py2 + (df * 32.0 / n_frames) - flutter * 0.45)) % 32
            pose = (base_pose + (f * t_spd + p_idx) // 3) % 4
            _draw_sculpted_petal(cv, px, py, pose, is_sakura)

        frames.append(cv)

    save_png_kit("bd-v4-petals-fall", frames, rep_frame=2)


# ==============================================================================
# 5. `bd-v4-fish-shadow` (32x32, 8 frames, WATER OVERLAY STAMP)
#    Two sleek curved koi/trout silhouettes (`teal[0..2]` & `navy[1..2]` bodies,
#    `glass[3]` dorsal highlight, forked tail fin wobble) swimming in a circular
#    chase beneath water + crisp `glass[5..6]`/`white[6]` surface water-ring glints!
# ==============================================================================


def _draw_swimming_fish(
    cv: Canvas,
    head_angle: float,
    orbit_r: float,
    arc_len: float,
    body_half_w: float,
    tail_wobble: float,
) -> tuple[float, float]:
    """Sculpt a sleek gap-free curved underwater fish silhouette; returns tail wake `(wx, wy)`."""
    cx, cy = 15.5, 16.0
    n_samples = 30
    spine: list[tuple[float, float, float, float, float]] = []

    # Sample curved spine densely from snout (`u=0`) back to peduncle (`u=1`)
    for i in range(n_samples + 1):
        u = i / n_samples
        ang = head_angle - (u * arc_len) / orbit_r
        flex = (u ** 1.85) * 1.35 * tail_wobble
        r_curr = orbit_r + flex
        sx = cx + r_curr * math.cos(ang)
        sy = cy + r_curr * math.sin(ang) * 0.92

        # Smooth fusiform koi/trout profile: tapered snout -> plump shoulder at u=0.28 -> slender tail
        if u < 0.28:
            hw = 0.72 + (body_half_w - 0.72) * math.sin((u / 0.28) * (math.pi * 0.5)) ** 0.75
        else:
            t_tail = (u - 0.28) / 0.72
            hw = 0.65 + (body_half_w - 0.65) * ((1.0 - t_tail) ** 1.25)

        tx = -math.sin(ang)
        ty = math.cos(ang) * 0.92
        t_norm = math.hypot(tx, ty) or 1.0
        tx, ty = tx / t_norm, ty / t_norm
        spine.append((sx, sy, hw, tx, ty))

    # Distance-to-spine rasterization guarantees a 100% solid gap-free curved silhouette at every angle!
    body_map: dict[tuple[int, int], tuple[float, float]] = {}
    for y in range(2, 30):
        for x in range(2, 30):
            best_norm = 999.0
            best_u = 0.0
            for i, (sx, sy, hw, _, _) in enumerate(spine):
                d = math.hypot(x - sx, y - sy)
                nd = d / max(0.55, hw)
                if nd < best_norm:
                    best_norm = nd
                    best_u = i / n_samples
            if best_norm <= 1.0:
                body_map[(x, y)] = (best_u, best_norm)

    # Tucked swept-back pectoral fins right behind gills (`u ~ 0.30`)
    sh_sx, sh_sy, sh_hw, sh_tx, sh_ty = spine[9]
    sh_nx, sh_ny = -sh_ty, sh_tx
    for side in (-1.0, 1.0):
        fx = int(round(sh_sx + side * sh_nx * (sh_hw + 0.55) - sh_tx * 1.0))
        fy = int(round(sh_sy + side * sh_ny * (sh_hw + 0.55) - sh_ty * 1.0))
        cv.px(fx, fy, rc("navy", 2) if side < 0 else rc("teal", 1))

    # V-forked caudal (tail) fin flexing smoothly behind peduncle (`spine[-1]`)
    tail_sx, tail_sy, _, t_tx, t_ty = spine[-1]
    t_nx, t_ny = -t_ty, t_tx
    wob_n = 0.45 * tail_wobble
    for lobe in (-1.0, 1.0):
        for step in (0.9, 1.8, 2.6):
            spread = lobe * (0.42 + 0.48 * step) + wob_n * 0.35
            kx = int(round(tail_sx - t_tx * step + t_nx * spread))
            ky = int(round(tail_sy - t_ty * step + t_ny * spread))
            cv.px(kx, ky, rc("teal", 1) if step < 2.0 else rc("navy", 2))

    # Shade curved underwater koi/trout body (`teal[0..2]`, `navy[1..2]`, `glass[3]` dorsal highlight)
    body_set = set(body_map.keys())
    for (x, y), (u, norm_d) in body_map.items():
        is_edge = any(
            (x + ddx, y + ddy) not in body_set
            for ddx, ddy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            # Soft underwater contour (`teal[0]` & `navy[1]`)
            cv.px(x, y, rc("navy", 1) if (x + y < 31 and u < 0.55) else rc("teal", 0))
        elif norm_d < 0.42 and 0.14 <= u <= 0.62:
            # Crisp `glass[3]` sunlit dorsal spine catchlight!
            cv.px(x, y, rc("glass", 3))
        elif norm_d < 0.72 and u < 0.78:
            cv.px(x, y, rc("teal", 2))
        else:
            cv.px(x, y, rc("teal", 1) if (x + y) % 2 == 0 else rc("navy", 2))

    # Return a wake point well behind the tail fin in open water
    wake_ang = head_angle - (arc_len + 5.2) / orbit_r
    return cx + orbit_r * math.cos(wake_ang), cy + orbit_r * math.sin(wake_ang) * 0.92


def _draw_water_ring_glint(cv: Canvas, cx: int, cy: int, stage: int) -> None:
    """Crisp broken surface water-ring ripple (`stage` 0..3) in `glass[5..6]` & `white[6]` (only on empty water!)."""
    if stage == 0:
        for dx, dy, col in ((0, 0, rc("white", 6)), (1, 0, rc("glass", 6)), (-1, 0, rc("glass", 5))):
            cv.px_if_empty(cx + dx, cy + dy, col)
    elif stage == 1:
        # Tight 5x3 broken water ring
        for dx, dy, col in (
            (-1, -1, rc("glass", 6)),
            (0, -1, rc("white", 6)),
            (1, -1, rc("glass", 5)),
            (-2, 0, rc("glass", 5)),
            (2, 0, rc("glass", 6)),
            (-1, 1, rc("glass", 5)),
            (1, 1, rc("glass", 5)),
        ):
            cv.px_if_empty(cx + dx, cy + dy, col)
    elif stage == 2:
        # Expanded 7x5 broken surface ripple arcs
        for dx, dy, col in (
            (-2, -2, rc("glass", 5)),
            (-1, -2, rc("glass", 6)),
            (1, -2, rc("glass", 5)),
            (-3, -1, rc("glass", 5)),
            (3, 0, rc("glass", 6)),
            (-2, 2, rc("glass", 5)),
            (0, 2, rc("glass", 5)),
            (2, 1, rc("glass", 5)),
        ):
            cv.px_if_empty(cx + dx, cy + dy, col)
    elif stage == 3:
        cv.px_if_empty(cx - 2, cy - 1, rc("glass", 5))
        cv.px_if_empty(cx + 2, cy + 1, rc("glass", 5))


def build_fish_shadow() -> None:
    """Build `bd-v4-fish-shadow` (32x32, 8 frames, water overlay stamp)."""
    n_frames = 8
    frames: list[Canvas] = []

    for f in range(n_frames):
        cv = Canvas(32, 32)  # Strictly transparent water overlay, ZERO land shadow!
        theta = 2.0 * math.pi * (f / n_frames)

        # Two-beat caudal tail wobble over the 8-frame circular chase
        wobble_1 = math.sin(theta * 2.0)
        wobble_2 = -math.sin(theta * 2.0 + 0.7)

        ang_1 = theta + 0.45
        ang_2 = theta + math.pi + 0.45 + 0.14 * math.sin(theta)

        wx1, wy1 = _draw_swimming_fish(
            cv,
            head_angle=ang_1,
            orbit_r=8.4,
            arc_len=11.0,
            body_half_w=2.30,
            tail_wobble=wobble_1,
        )
        wx2, wy2 = _draw_swimming_fish(
            cv,
            head_angle=ang_2,
            orbit_r=7.8,
            arc_len=9.4,
            body_half_w=1.95,
            tail_wobble=wobble_2,
        )

        # Crisp surface water-ring glints in the open eddy center & trailing tail wakes (never over fish!)
        _draw_water_ring_glint(cv, 16, 16, (f + 3) % 4)  # Stage 1 crisp ring at eddy center on `f=2`!
        _draw_water_ring_glint(cv, int(round(wx1)), int(round(wy1)), (f + 2) % 4)
        _draw_water_ring_glint(cv, int(round(wx2)), int(round(wy2)), f % 4)

        frames.append(cv)

    save_png_kit("bd-v4-fish-shadow", frames, rep_frame=2)


# ==============================================================================
# 6. `bd-v4-demon-ash-motes` (32x32, 12 frames, UPPER AMBIENT OVERLAY STAMP)
#    elven_journey demon-dissipation / monster_hunter wraith aura: swirling dark-violet &
#    charcoal-ash smoke (`ink[0..2]`, `kuro[1..3]`, `pink[0..1]`) dissolving
#    upward into golden-amber & crimson mana embers (`yellow[4..5]`, `orange[4]`,
#    `red[4]`, `white[6]` spark glints) across 12 seamless frames!
# ==============================================================================


def _draw_wraith_vortex_plume(cv: Canvas, phase: float) -> None:
    """Sculpt a cohesive swirling dark-violet & charcoal-ash dissipation plume fraying into embers."""
    # Cohesive billowing smoke body from wispy bottom tendrils (`y=29`) up to dissolving tips (`y=11`)
    # Built from 4 overlapping S-curve billowing lobes that merge at the core (`x=11..21, y=18..26`)
    # and peel apart into jagged burning wisps at the top & sides!
    strands = [
        (15.8, 29, 10, 0.0, 1.0, 3.6, 11),
        (12.0, 28, 12, 1.9, -1.0, 2.9, 29),
        (19.8, 28, 12, 3.8, 1.0, 2.9, 47),
        (15.5, 25, 13, 5.1, -1.0, 3.3, 63),
    ]
    smoke_pts: dict[tuple[int, int], tuple[float, float, int]] = {}

    for base_x, base_y, top_y, ph_off, swirl_sign, max_hw, seed in strands:
        span = max(1, base_y - top_y)
        for dy in range(span + 1):
            y = base_y - dy
            if not (2 <= y <= 29):
                continue
            t = dy / span
            # Organic wispy bottom tendrils (`t < 0.18`) -> full swirling core -> fraying upper wisps
            env = math.sin(math.pi * (t ** 0.72))
            sway = swirl_sign * math.sin(phase + ph_off - t * 4.6) * (1.1 + 2.6 * t)
            cx = base_x + sway
            hw = max_hw * env * (0.92 + 0.22 * math.cos(phase * 2.0 + ph_off - t * 5.2))

            if t > 0.70 and math.sin(phase * 2.0 + ph_off - t * 9.0) < -0.18:
                continue

            for x in range(int(cx - hw - 1), int(cx + hw + 2)):
                if not (3 <= x <= 28):
                    continue
                nd = abs(x - cx) / max(0.5, hw)
                if nd <= 1.0:
                    prev = smoke_pts.get((x, y))
                    if prev is None or nd < prev[1]:
                        smoke_pts[(x, y)] = (t, nd, seed)

    pt_set = set(smoke_pts.keys())
    for (x, y), (t, nd, seed) in smoke_pts.items():
        is_edge = any(
            (x + ddx, y + ddy) not in pt_set
            for ddx, ddy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        is_top_edge = (x, y - 1) not in pt_set
        h = hash2d(x, (y + int(round(phase * 1.9))) & 31, seed)

        if t > 0.74 or (is_top_edge and t > 0.42):
            # Dissolving upper smoke edge igniting into crimson & golden-amber mana!
            if is_top_edge and (h % 3 == 0):
                c = rc("yellow", 4)
            elif h % 2 == 0:
                c = rc("orange", 4)
            else:
                c = rc("red", 4)
        elif is_edge:
            if t > 0.45 and (h % 3 == 0):
                c = rc("pink", 1) if (h % 2 == 0) else rc("red", 4)
            else:
                c = rc("kuro", 3) if x < 16 else rc("ink", 2)
        elif nd < 0.42 and t < 0.58:
            # Deep void charcoal/abyssal core (`kuro[1]` & `ink[0]`)
            c = rc("kuro", 1) if ((x + y) % 2 == 0) else rc("ink", 0)
        else:
            # Swirling dark-violet & ash mid-body (`ink[1..2]`, `kuro[2]`, `pink[0..1]`)
            pick = (h + (1 if t > 0.48 else 0)) % 5
            if pick == 0:
                c = rc("pink", 0)
            elif pick == 1:
                c = rc("ink", 1)
            elif pick == 2:
                c = rc("kuro", 2)
            elif pick == 3:
                c = rc("ink", 2)
            else:
                c = rc("pink", 1) if t > 0.45 else rc("kuro", 1)
        cv.px(x, y, c)


def build_demon_ash_motes() -> None:
    """Build `bd-v4-demon-ash-motes` (32x32, 12 frames, upper ambient overlay stamp)."""
    n_frames = 12

    # 12 staggered upward-streaming mana embers & sparks `(ox, y_start, rise_dist, sway_amp, ph_off, kind)`
    # Tuned so at EVERY frame (including `f=2`, where `2/12 = 0.167`), multiple golden/white star sparks
    # (`prog` in `0.38..0.64`) and crimson-amber streaks shine clearly above the dissolving smoke!
    ember_streams = [
        (15.5, 20.0, 15.5, 2.4, 0.30, 0),   # f=2 -> prog=0.467 -> crisp plus-sparkle!
        (10.5, 21.0, 15.0, -2.1, 0.36, 0),  # f=2 -> prog=0.527 -> crisp plus-sparkle!
        (21.5, 21.5, 16.0, 2.2, 0.68, 0),   # f=2 -> prog=0.847 -> high golden mote
        (13.0, 19.5, 15.0, -1.9, 0.05, 1),  # crimson-amber streak
        (19.0, 20.0, 15.5, 2.0, 0.55, 1),   # bright yellow-orange streak
        (8.0, 21.5, 14.5, 1.7, 0.80, 0),
        (24.0, 21.0, 15.0, -1.8, 0.18, 2),
        (16.2, 17.5, 14.0, -2.3, 0.62, 0),
        (11.5, 17.0, 13.5, 1.8, 0.88, 1),
        (20.5, 16.5, 13.0, -1.6, 0.42, 2),
        (14.5, 23.5, 15.0, 1.5, 0.73, 2),
        (18.0, 18.0, 14.5, -1.7, 0.02, 0),
    ]

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = Canvas(32, 32)  # Strictly transparent overlay!
        theta = 2.0 * math.pi * (f / n_frames)

        # 1. Cohesive swirling dark-violet & charcoal-ash dissipation plume
        _draw_wraith_vortex_plume(cv, theta)

        # 2. Detached curling charcoal-violet ash flakes orbiting the vortex sides
        for a_idx in range(5):
            a_prog = ((f / n_frames) + a_idx * 0.20) % 1.0
            ay = int(round(26.5 - a_prog * 14.0))
            side = 1 if (a_idx % 2 == 0) else -1
            ax = int(round(16.0 + side * (5.2 + 2.0 * math.sin(theta + a_idx * 1.4)) * (1.0 - a_prog * 0.25)))
            if 2 <= ax <= 29 and 4 <= ay <= 29:
                if a_prog < 0.58:
                    cv.px(ax, ay, rc("kuro", 2) if a_idx % 2 == 0 else rc("ink", 1))
                    cv.px(ax - side, ay + 1, rc("pink", 0))
                else:
                    cv.px(ax, ay, rc("red", 4))
                    cv.px(ax, ay - 1, rc("orange", 4))

        # 3. Rising golden-amber, crimson & white-gold mana embers dissolving upward
        for e_idx, (ox, y0, rise, amp, ph_off, kind) in enumerate(ember_streams):
            prog = ((f / n_frames) + ph_off) % 1.0
            ey = int(round(y0 - prog * rise))
            ex = int(round(ox + math.sin(prog * math.pi * 2.2 + e_idx) * amp))
            if not (2 <= ex <= 29 and 2 <= ey <= 29):
                continue

            if kind == 0:
                if prog < 0.28:
                    cv.px(ex, ey, rc("orange", 4))
                    cv.px(ex, ey + 1, rc("red", 4))
                elif prog < 0.65:
                    draw_sparkle(
                        cv,
                        ex,
                        ey,
                        2 if (0.36 <= prog <= 0.58) else 1,
                        core=rc("white", 6),
                        arm=rc("yellow", 5) if prog < 0.50 else rc("yellow", 4),
                    )
                elif prog < 0.88:
                    cv.px(ex, ey, rc("yellow", 5) if prog < 0.76 else rc("yellow", 4))
                else:
                    cv.px(ex, ey, rc("orange", 4))
            elif kind == 1:
                if prog < 0.45:
                    cv.px(ex, ey, rc("orange", 4))
                    cv.px(ex, ey + 1, rc("red", 4))
                    cv.px_if_empty(ex, ey + 2, rc("pink", 1))
                elif prog < 0.80:
                    cv.px(ex, ey, rc("yellow", 5))
                    cv.px(ex, ey + 1, rc("orange", 4))
                else:
                    cv.px(ex, ey, rc("yellow", 4))
            else:
                if prog < 0.35:
                    cv.px(ex, ey, rc("ink", 2))
                    cv.px(ex + 1, ey, rc("pink", 1))
                elif prog < 0.65:
                    cv.px(ex, ey, rc("orange", 4))
                    cv.px(ex, ey + 1, rc("red", 4))
                elif prog < 0.90:
                    cv.px(ex, ey, rc("white", 6) if prog < 0.76 else rc("yellow", 5))
                else:
                    cv.px(ex, ey, rc("yellow", 4))

        frames.append(cv)

    save_png_kit("bd-v4-demon-ash-motes", frames, rep_frame=2)


def build_all() -> None:
    """Generate and validate all 6 Pack D sprites assigned to Worker W06."""
    build_spore_mushroom()
    build_butterflies_blue()
    build_fireflies_swarm()
    build_petals_fall()
    build_fish_shadow()
    build_demon_ash_motes()


if __name__ == "__main__":
    build_all()
