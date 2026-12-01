#!/usr/bin/env python3
"""Worker W13 — Pack H: monster_hunter Dark-Fantasy Swamp Horrors, Totems & Wayside Shrines.

Sprites produced (all 100% locked to `fable-city.json`, `pv=0, av=0, #000000=0`):
1. `bd-v4-antler-spirit-totem`         (2x3 = 32x48px, 8 frames, land)
2. `bd-v4-bog-hag-effigy`        (2x2 = 32x32px, 8 frames, land)
3. `bd-v4-monster-nest`         (3x2 = 48x32px, 8 frames, land)
4. `bd-v4-wayside-shrine`       (1x2 = 16x32px, 8 frames, land)
5. `bd-v4-mire-skull-stake` (1x2 = 16x32px, 8 frames, shoreline/land)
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
    draw_ground_shadow,
    hash2d,
    rc,
    save_png_kit,
)


# ==============================================================================
# Shared Dark-Fantasy Organic & Stone Sculpting Helpers
# ==============================================================================


def _draw_boulder_3d(
    cv: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    *,
    ramp: str = "flagstone",
    seed: int = 11,
) -> None:
    """Sculpt a 3/4 boulder with bright top-left plane, textured front, and native dark contour."""
    x0 = int(math.floor(cx - rx - 1))
    x1 = int(math.ceil(cx + rx + 1))
    y0 = int(math.floor(cy - ry - 1))
    y1 = int(math.ceil(cy + ry + 1))
    pts: set[tuple[int, int]] = set()
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            ang_h = ((hash2d(x, y, seed) % 7) - 3) * 0.045
            nx = (x - cx) / max(0.8, rx)
            ny = (y - cy) / max(0.8, ry)
            if nx * nx + ny * ny <= 1.0 + ang_h:
                pts.add((x, y))

    for x, y in pts:
        is_edge = any(
            (x + dx, y + dy) not in pts
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        nx = (x - cx) / max(0.8, rx)
        ny = (y - cy) / max(0.8, ry)
        if is_edge:
            cv.px(x, y, rc(ramp, 1 if (nx + ny < -0.25) else 0))
            continue
        light = -nx * 0.62 - ny * 0.92
        gh = hash2d(x, y, seed + 19)
        if ny < -0.15 and light > 0.18:
            idx = 5 if (gh % 4 != 0) else 4
        elif light > 0.02:
            idx = 4 if (gh % 3 != 0) else 3
        elif light > -0.38:
            idx = 3 if (gh % 4 != 0) else 2
        else:
            idx = 1 if (gh % 3 == 0) else 2
        cv.px(x, y, rc(ramp, idx))


def _draw_gnarled_branch(
    cv: Canvas,
    pts: list[tuple[float, float]],
    half_w0: float,
    half_w1: float,
    *,
    dark_ramp: str = "darkwood",
    lit_ramp: str = "wood",
    seed: int = 31,
) -> None:
    """Draw a tapering gnarled wooden root/branch along a polyline with 3/4 bark shading."""
    if len(pts) < 2:
        return
    samples: list[tuple[float, float, float]] = []
    total_segs = len(pts) - 1
    for i in range(total_segs):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.5))
        for s in range(steps + 1):
            t_seg = s / steps
            t_all = (i + t_seg) / total_segs
            px = x0 + (x1 - x0) * t_seg
            py = y0 + (y1 - y0) * t_seg
            hw = half_w0 + (half_w1 - half_w0) * t_all
            samples.append((px, py, hw))

    covered: dict[tuple[int, int], tuple[float, float, float]] = {}
    for sx, sy, hw in samples:
        r_int = int(math.ceil(hw + 1.0))
        for y in range(int(math.floor(sy - r_int)), int(math.ceil(sy + r_int)) + 1):
            for x in range(int(math.floor(sx - r_int)), int(math.ceil(sx + r_int)) + 1):
                d = math.hypot(x - sx, y - sy)
                if d <= hw:
                    prev = covered.get((x, y))
                    if prev is None or d < prev[2]:
                        covered[(x, y)] = (x - sx, y - sy, hw)

    for (x, y), (dx, dy, hw) in covered.items():
        is_edge = any(
            (x + ox, y + oy) not in covered
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        gh = hash2d(x, y, seed)
        if is_edge and hw >= 1.15:
            if dx + dy > 0.15:
                cv.px(x, y, rc(dark_ramp, 0))
            else:
                cv.px(x, y, rc(dark_ramp, 2))
            continue
        light = -dx - dy * 1.15
        if light > 0.35:
            cv.px(x, y, rc(lit_ramp, 4 + (1 if gh % 4 == 0 else 0)))
        elif light > -0.20:
            cv.px(x, y, rc(dark_ramp, 3 + (gh % 2)))
        else:
            cv.px(x, y, rc(dark_ramp, 1 + (1 if gh % 3 == 0 else 0)))


# ==============================================================================
# 1. `bd-v4-antler-spirit-totem` (2x3 = 32x48px, 8 frames, land)
# ==============================================================================


def _build_leshen_static_base() -> Canvas:
    """Static mossy cairn mound, curved gnarled roots/trunk, and horned stag skull."""
    cv = Canvas(32, 48)

    # 1) Grounded contact shadow shifted down-right (strictly inside y=40..46)
    draw_ground_shadow(
        cv,
        16.0,
        43.0,
        13.8,
        3.7,
        outer=rc("pavement", 0),
        inner=rc("ink", 0),
    )

    # 2) Broad stacked 3/4 cairn stone mound (y=30..45, x=3..28)
    boulders = [
        # Outer bottom cairn boulders (wide rounded base)
        (6.8, 42.2, 4.4, 2.7, "flagstone", 101),
        (24.8, 42.0, 4.4, 2.7, "stone", 102),
        (12.8, 43.0, 4.8, 2.7, "stone", 103),
        (19.5, 42.8, 4.6, 2.7, "flagstone", 104),
        # Mid-tier stacked cairn slabs
        (8.8, 38.4, 4.3, 2.6, "stone", 105),
        (22.8, 38.5, 4.3, 2.6, "flagstone", 106),
        (15.8, 39.0, 5.0, 2.8, "flagstone", 107),
        # Upper cairn collar stones gripping trunk base
        (11.2, 34.4, 4.0, 2.5, "flagstone", 108),
        (20.2, 34.6, 3.9, 2.5, "stone", 109),
        (15.6, 35.0, 4.2, 2.6, "stone", 110),
    ]
    for bx, by, brx, bry, bramp, bseed in boulders:
        _draw_boulder_3d(cv, bx, by, brx, bry, ramp=bramp, seed=bseed)

    # 3) Sinuous, organic gnarled roots hugging AROUND & BETWEEN cairn boulders
    roots = [
        # Left S-curved root snaking out around mid boulder then tucking into soil
        ([(13.8, 27.5), (10.2, 31.0), (11.5, 35.5), (7.5, 39.5), (5.5, 43.5)], 1.7, 0.7, 201),
        # Right S-curved root snaking around right boulders
        ([(17.8, 27.5), (21.2, 31.2), (19.8, 35.8), (23.5, 39.5), (25.5, 43.2)], 1.7, 0.7, 202),
        # Central-left clutching root finger
        ([(15.0, 28.5), (14.2, 33.0), (12.8, 37.5), (13.5, 42.0)], 1.4, 0.6, 203),
        # Central-right clutching root finger
        ([(16.8, 28.5), (17.5, 33.2), (18.8, 37.8), (18.0, 41.8)], 1.4, 0.6, 204),
    ]
    for rpts, w0, w1, rseed in roots:
        _draw_gnarled_branch(cv, rpts, w0, w1, seed=rseed)

    # Re-expose two front boulder faces slightly over root tips for intertwined 3D depth
    _draw_boulder_3d(cv, 9.2, 42.6, 3.3, 2.1, ramp="stone", seed=115)
    _draw_boulder_3d(cv, 22.2, 42.5, 3.3, 2.1, ramp="flagstone", seed=116)

    # Creeping forest moss cushions on cairn stone top ledges & root crevices
    moss_spots = [
        (5, 40, 3), (6, 40, 4), (8, 41, 3), (9, 41, 4),
        (14, 41, 3), (15, 40, 4), (16, 41, 2),
        (21, 41, 3), (22, 40, 4), (25, 40, 3),
        (8, 36, 4), (9, 36, 3), (10, 37, 2),
        (21, 36, 4), (22, 37, 3), (23, 37, 2),
        (13, 33, 4), (14, 33, 3), (18, 33, 3),
    ]
    for mx, my, mi in moss_spots:
        cv.px(mx, my, rc("moss", mi))
        cv.px(mx, my + 1, rc("moss", max(0, mi - 2)))

    # Woodland fern tufts & pale bracket toadstools at cairn base
    for fx, fy in ((3, 42), (4, 41), (27, 41), (28, 42)):
        cv.px(fx, fy, rc("foliage", 3))
        cv.px(fx, fy + 1, rc("foliage", 1))
    cv.px(11, 43, rc("cream", 5))
    cv.px(12, 43, rc("cedar", 4))
    cv.px(11, 44, rc("soil", 2))

    # Twisted central deadwood trunk column (y=14..31, x=11..20)
    _draw_gnarled_branch(
        cv,
        [(15.5, 13.0), (14.3, 19.0), (16.4, 24.5), (15.5, 30.5)],
        3.6,
        4.1,
        seed=210,
    )
    # Jutting deadwood branches beneath skull
    _draw_gnarled_branch(cv, [(13.5, 22.0), (9.5, 20.0), (7.5, 18.0)], 1.5, 0.6, seed=211)
    _draw_gnarled_branch(cv, [(18.0, 22.5), (22.0, 20.5), (24.0, 18.5)], 1.5, 0.6, seed=212)

    # Vertical bark furrows & dark spirit-hollow knot cavity at trunk center (y=24..27)
    for y in range(17, 30):
        cv.px(13 + (y % 2), y, rc("wood", 4 if y < 24 else 3))
        cv.px(18, y, rc("darkwood", 1))
    cv.rect(15, 24, 16, 27, rc("ink", 0))
    cv.px(14, 25, rc("darkwood", 0))
    cv.px(17, 26, rc("darkwood", 0))
    cv.px(12, 23, rc("moss", 3))
    cv.px(13, 24, rc("moss", 2))

    # 4) Wide Multi-Tined Stag / Elk Antlers spanning x=2..29, y=3..17
    antler_polylines = [
        [(12, 10), (9, 11), (6, 10), (4, 8), (2, 5)],
        [(19, 10), (22, 11), (25, 10), (27, 8), (29, 5)],
        [(11, 10), (10, 7), (9, 5)],
        [(8, 10), (7, 6), (7, 4)],
        [(5, 9), (5, 5), (4, 3)],
        [(3, 7), (2, 3)],
        [(7, 11), (5, 13)],
        [(20, 10), (21, 7), (22, 5)],
        [(23, 10), (24, 6), (24, 4)],
        [(26, 9), (26, 5), (27, 3)],
        [(28, 7), (29, 3)],
        [(24, 11), (26, 13)],
    ]
    for poly in antler_polylines:
        for i in range(len(poly) - 1):
            x0, y0 = poly[i]
            x1, y1 = poly[i + 1]
            cv.line(x0, y0 + 1, x1, y1 + 1, rc("stone", 1))
    for poly in antler_polylines:
        for i in range(len(poly) - 1):
            x0, y0 = poly[i]
            x1, y1 = poly[i + 1]
            tone = 5 if x0 < 16 else 4
            cv.line(x0, y0, x1, y1, rc("cream", tone))
        tx, ty = poly[-1]
        cv.px(tx, ty, rc("cream", 6))

    # Draped swamp vines & hemp twine bindings on antlers
    for vx, vy_top, vlen in ((6, 11, 5), (9, 11, 4), (22, 11, 4), (25, 11, 5)):
        for dy in range(vlen):
            cv.px(vx, vy_top + dy, rc("moss", 3 if dy < 2 else (2 if dy < 4 else 1)))
    for hx, hy in ((12, 10), (12, 11), (19, 10), (19, 11), (6, 10), (25, 10)):
        cv.px(hx, hy, rc("straw", 3))

    # 5) Bleached Horned Stag / Elk Skull Crown (y=9..23, x=10..21)
    cv.ellipse(15.5, 12.8, 5.2, 3.6, rc("stone", 1))
    cv.rect(12, 15, 19, 18, rc("stone", 1))
    cv.rect(13, 18, 18, 21, rc("stone", 1))
    cv.rect(14, 21, 17, 23, rc("stone", 1))

    cv.ellipse(15.3, 12.4, 4.2, 2.8, rc("cream", 4))
    cv.ellipse(14.4, 11.8, 2.8, 2.0, rc("cream", 5))
    cv.hline(13, 16, 10, rc("cream", 6))
    cv.vline(15, 11, 16, rc("cream", 2))
    cv.px(16, 12, rc("cream", 5))
    cv.px(18, 12, rc("cream", 3))

    cv.px(10, 14, rc("cream", 4))
    cv.px(10, 15, rc("stone", 2))
    cv.px(21, 14, rc("cream", 3))
    cv.px(21, 15, rc("stone", 1))

    for y in range(15, 22):
        half = 3 if y < 18 else (2 if y < 21 else 1)
        for x in range(16 - half, 16 + half):
            if x < 15:
                c = rc("cream", 5 if y < 19 else 4)
            elif x == 15:
                c = rc("cream", 4)
            else:
                c = rc("cream", 3 if y < 19 else 2)
            cv.px(x, y, c)
    cv.vline(15, 19, 21, rc("ink", 0))
    cv.vline(16, 19, 21, rc("stone", 0))
    cv.px(14, 22, rc("cream", 5))
    cv.px(15, 23, rc("cream", 4))
    cv.px(16, 23, rc("cream", 3))
    cv.px(17, 22, rc("cream", 4))

    cv.rect(11, 13, 12, 15, rc("ink", 0))
    cv.rect(19, 13, 20, 15, rc("ink", 0))
    cv.px(11, 12, rc("cream", 5))
    cv.px(19, 12, rc("cream", 4))

    return cv


def build_leshen_totem() -> None:
    """Build 8-frame `bd-v4-antler-spirit-totem` (`32x48`px)."""
    base = _build_leshen_static_base()
    n_frames = 8
    frames: list[Canvas] = []

    eye_glow_table = [3, 4, 6, 5, 4, 5, 3, 2]
    sway_table = [0, 0, 1, 1, 0, 0, -1, -1]
    # Orbiting spirit wisps placed clearly in open negative space around trunk & crown
    wisp_orbits = [
        (7.5, 26.0, 2.0, 9.0, 0.12),
        (24.0, 27.0, 2.0, 9.5, 0.55),
        (15.5, 7.5, 3.0, 4.5, 0.82),
    ]

    for f in range(n_frames):
        cv = base.clone()
        sway = sway_table[f]
        eye_lvl = eye_glow_table[f]

        # 1) Swaying bone fetishes hung from outer left (x=4) and outer right (x=27) antler beams
        for side_x, top_y, length in ((4, 10, 9), (27, 10, 10)):
            for dy in range(length):
                dx = sway if dy >= length - 3 else (sway // 2 if dy >= length - 5 else 0)
                bx = side_x + dx
                by = top_y + dy
                if dy < 2:
                    cv.px(bx, by, rc("straw", 2))
                elif dy in (3, 6):
                    cv.px(bx - 1, by, rc("cream", 3))
                    cv.px(bx, by, rc("cream", 5))
                    cv.px(bx + 1, by, rc("stone", 2))
                elif dy == length - 1:
                    cv.px(bx, by, rc("cream", 5))
                else:
                    cv.px(bx, by, rc("cream", 3 if dy % 2 == 0 else 4))

        # 2) Emerald-green woodland spirit glints in stag eye sockets & hollow trunk knot
        if eye_lvl >= 6:
            eye_core = rc("yellow", 5)
            eye_rim = rc("foliage", 6)
        elif eye_lvl >= 5:
            eye_core = rc("foliage", 6)
            eye_rim = rc("green", 4)
        else:
            eye_core = rc("green", eye_lvl)
            eye_rim = rc("green", max(1, eye_lvl - 2))

        cv.px(12, 14, eye_core)
        cv.px(11, 14, eye_rim)
        cv.px(11, 15, rc("green", 2))
        cv.px(19, 14, eye_core)
        cv.px(20, 14, eye_rim)
        cv.px(20, 15, rc("green", 2))

        knot_c = rc("foliage", 6) if eye_lvl >= 5 else rc("green", max(2, eye_lvl))
        cv.px(15, 25, knot_c)
        cv.px(16, 26, rc("green", max(1, eye_lvl - 2)))

        # 3) Three eerie rising & swirling emerald-green woodland spirit wisps (y=2..28)
        for ox, oy_base, amp_x, rise_h, phase_off in wisp_orbits:
            prog = ((f / n_frames) + phase_off) % 1.0
            ang = 2.0 * math.pi * prog
            wx = int(round(ox + math.sin(ang) * amp_x))
            wy = int(round(oy_base - prog * rise_h))
            if 2 <= wy <= 28:
                tail_x = int(round(ox + math.sin(ang - 0.6) * amp_x))
                if prog < 0.85:
                    cv.px(tail_x, min(29, wy + 2), rc("green", 2))
                    cv.px(wx, min(29, wy + 1), rc("green", 4))
                    cv.px(wx - 1, wy, rc("green", 3))
                    cv.px(wx + 1, wy, rc("teal", 3))
                    cv.px(wx, wy - 1, rc("green", 4))
                    cv.px(wx, wy, rc("foliage", 6) if prog < 0.65 else rc("green", 5))
                else:
                    cv.px(wx, wy, rc("green", 4))

        frames.append(cv)

    save_png_kit("bd-v4-antler-spirit-totem", frames, rep_frame=2)


# ==============================================================================
# 2. `bd-v4-bog-hag-effigy` (2x2 = 32x32px, 8 frames, land)
# ==============================================================================


def _build_crones_static_base() -> Canvas:
    """Static Crookback Bog wicker & branch ritual effigy, horned skull, shelves & candles."""
    cv = Canvas(32, 32)

    # 1) Grounded contact shadow & muddy bog mound base (y=24..30)
    draw_ground_shadow(
        cv,
        16.0,
        28.0,
        12.4,
        3.1,
        outer=rc("pavement", 0),
        inner=rc("ink", 0),
    )

    for y in range(25, 30):
        ry_norm = (y - 27.0) / 2.6
        rx_row = 10.6 * math.sqrt(max(0.0, 1.0 - ry_norm * ry_norm * 0.7))
        xa = int(round(16.0 - rx_row))
        xb = int(round(16.0 + rx_row))
        for x in range(xa, xb + 1):
            h = hash2d(x, y, 301)
            if y == 29 or x in (xa, xb):
                cv.px(x, y, rc("soil", 0))
            elif y <= 26 and x < 18:
                cv.px(x, y, rc("soil", 3 + (h % 2)))
            else:
                cv.px(x, y, rc("soil", 1 + (h % 2)))

    for mx, my in ((7, 26), (8, 27), (23, 26), (24, 27), (10, 28)):
        cv.px(mx, my, rc("moss", 2 + ((mx + my) % 2)))
    _draw_boulder_3d(cv, 15.8, 27.5, 4.4, 1.8, ramp="flagstone", seed=305)
    cv.rect(14, 26, 17, 27, rc("brick", 2))
    cv.hline(15, 16, 26, rc("maple", 3))
    cv.px(14, 27, rc("brick", 0))
    cv.px(17, 27, rc("brick", 0))
    cv.line(10, 27, 12, 28, rc("cream", 4))
    cv.line(20, 28, 22, 27, rc("cream", 3))

    # 2) Diagonal support struts & crooked central stake (wood/darkwood)
    _draw_gnarled_branch(cv, [(10.0, 26.5), (13.5, 20.0), (15.0, 16.0)], 1.2, 0.9, seed=310)
    _draw_gnarled_branch(cv, [(21.5, 26.5), (18.0, 20.0), (16.5, 16.0)], 1.2, 0.9, seed=311)
    _draw_gnarled_branch(cv, [(15.5, 4.5), (15.2, 13.0), (16.0, 21.0), (15.5, 26.0)], 1.7, 2.0, seed=312)

    # 3) Woven wicker ribcage & twig skirt (x=10..21, y=10..23)
    for y in range(10, 24):
        if y <= 15:
            half_w = 5 - (y - 10) // 2
        elif y == 16:
            half_w = 3
        else:
            half_w = 3 + (y - 16) * 2 // 4
        xa, xb = 16 - half_w, 15 + half_w
        for x in range(xa, xb + 1):
            if y >= 22 and (x + y) % 2 == 1:
                continue
            if x == xa:
                cv.px(x, y, rc("wood", 2 if y < 16 else 1))
            elif x == xb:
                cv.px(x, y, rc("darkwood", 0))
            else:
                weave = (x + y) % 3
                if weave == 0:
                    cv.px(x, y, rc("straw", 4 if x < 16 else 3))
                elif weave == 1:
                    cv.px(x, y, rc("cedar", 4 if x < 15 else 2))
                else:
                    cv.px(x, y, rc("straw", 2 if x < 16 else 1))

    # Cursed hollow heart cavity bound with crimson ritual cord (x=14..17, y=12..15)
    cv.rect(15, 12, 16, 14, rc("ink", 0))
    cv.px(14, 13, rc("maple", 4))
    cv.px(17, 13, rc("maple", 3))
    cv.hline(13, 18, 16, rc("straw", 4))
    cv.hline(13, 18, 17, rc("wood", 1))

    # 4) Bound horizontal dead-branch cross-arms (x=3..28, y=9..12)
    _draw_gnarled_branch(
        cv,
        [(3.0, 11.5), (9.0, 10.2), (15.5, 10.5), (22.0, 10.2), (28.0, 11.5)],
        1.2,
        1.2,
        seed=320,
    )
    cv.line(4, 11, 2, 9, rc("wood", 4))
    cv.line(4, 12, 2, 13, rc("darkwood", 2))
    cv.line(27, 11, 29, 9, rc("wood", 3))
    cv.line(27, 12, 29, 13, rc("darkwood", 1))
    for lx, ly in ((13, 10), (14, 11), (15, 10), (16, 11), (17, 10), (18, 11)):
        cv.px(lx, ly, rc("straw", 4 if lx < 16 else 3))

    # 5) Small horned animal/goat skull mounted at crown (x=9..22, y=2..9)
    # Crisp sunlit horn ridges so horns pop cleanly against dark swamp backdrops
    cv.line(13, 4, 10, 2, rc("cedar", 3))
    cv.line(10, 2, 9, 3, rc("cream", 3))
    cv.px(11, 3, rc("stone", 4))
    cv.px(10, 3, rc("darkwood", 1))
    cv.line(18, 4, 21, 2, rc("cedar", 2))
    cv.line(21, 2, 22, 3, rc("cream", 2))
    cv.px(20, 3, rc("stone", 3))
    cv.px(21, 3, rc("darkwood", 0))

    cv.rect(13, 3, 18, 6, rc("stone", 1))
    cv.rect(14, 6, 17, 9, rc("stone", 1))
    cv.rect(13, 3, 17, 5, rc("cream", 4))
    cv.hline(14, 16, 3, rc("cream", 6))
    cv.px(13, 4, rc("cream", 5))
    cv.vline(15, 6, 8, rc("cream", 5))
    cv.vline(16, 6, 8, rc("cream", 3))
    cv.px(15, 4, rc("maple", 3))
    cv.px(16, 4, rc("maple", 2))
    cv.px(13, 5, rc("ink", 0))
    cv.px(18, 5, rc("ink", 0))
    cv.px(15, 9, rc("cream", 4))

    # 6) Two wooden ritual ledges + melted tallow candles
    # Left wooden ledge (x=4..9, y=21..22) + candle (x=6..7, y=17..20)
    cv.hline(4, 9, 21, rc("cedar", 4))
    cv.hline(4, 9, 22, rc("wood", 1))
    cv.px(4, 21, rc("wood", 2))
    cv.px(9, 22, rc("darkwood", 0))
    cv.vline(9, 19, 21, rc("straw", 3))
    cv.rect(6, 17, 7, 20, rc("cream", 4))
    cv.vline(6, 17, 20, rc("cream", 6))
    cv.px(5, 20, rc("cream", 5))
    cv.px(6, 22, rc("cream", 3))

    # Right wooden ledge (x=22..27, y=20..21) + candle (x=24..25, y=16..19)
    cv.hline(22, 27, 20, rc("cedar", 3))
    cv.hline(22, 27, 21, rc("wood", 1))
    cv.px(27, 21, rc("darkwood", 0))
    cv.vline(22, 18, 20, rc("straw", 2))
    cv.rect(24, 16, 25, 19, rc("cream", 4))
    cv.vline(24, 16, 19, rc("cream", 5))
    cv.px(26, 19, rc("cream", 3))
    cv.px(25, 21, rc("cream", 2))

    return cv


def _draw_candle_flicker(cv: Canvas, cx: int, wick_y: int, phase_f: int) -> None:
    """Crisp 8-frame flickering tallow candle flame."""
    lean_tbl = [0, 0, 1, 0, 0, -1, 0, 1]
    h_tbl = [4, 5, 4, 3, 5, 4, 5, 4]
    lean = lean_tbl[phase_f % 8]
    fh = h_tbl[phase_f % 8]

    cv.px(cx, wick_y, rc("darkwood", 1))
    cv.px(cx, wick_y - 1, rc("yellow", 5))
    cv.px(cx - 1, wick_y - 1, rc("orange", 4))
    cv.px(cx + 1, wick_y - 1, rc("orange", 3))
    cv.px(cx + (lean if fh <= 3 else 0), wick_y - 2, rc("yellow", 4))
    cv.px(cx - 1 + (lean if fh <= 3 else 0), wick_y - 2, rc("red", 3))
    if fh >= 4:
        cv.px(cx + lean, wick_y - 3, rc("orange", 4))
        cv.px(cx + lean, wick_y - 4, rc("red", 3))
    else:
        cv.px(cx + lean, wick_y - 3, rc("red", 3))
    if fh >= 5:
        cv.px(cx + lean, wick_y - 4, rc("orange", 3))
        cv.px(cx + lean, wick_y - 5, rc("maple", 3))


def build_crones_effigy() -> None:
    """Build 8-frame `bd-v4-bog-hag-effigy` (`32x32`px)."""
    base = _build_crones_static_base()
    n_frames = 8
    frames: list[Canvas] = []
    ribbon_sway = [0, 1, 1, 0, 0, -1, -1, 0]

    for f in range(n_frames):
        cv = base.clone()
        sway = ribbon_sway[f]

        # 1) Red-stained cloth talisman strips & rune tags hanging from cross-arms
        for dy in range(9):
            rx = 10 + (sway if dy >= 6 else 0)
            ry = 11 + dy
            if dy in (2, 5):
                cv.px(rx, ry, rc("cream", 3))
                cv.px(rx + 1, ry, rc("maple", 2))
            elif dy == 8:
                cv.px(rx, ry, rc("maple", 2))
            else:
                cv.px(rx, ry, rc("maple", 4 if dy < 4 else 3))
                if dy < 7:
                    cv.px(rx + 1, ry, rc("maple", 1))

        for dy in range(8):
            rx = 20 + (sway if dy >= 5 else 0)
            ry = 11 + dy
            if dy == 3:
                cv.px(rx, ry, rc("cream", 3))
                cv.px(rx + 1, ry, rc("maple", 2))
            elif dy == 7:
                cv.px(rx + 1, ry, rc("maple", 2))
            else:
                cv.px(rx, ry, rc("maple", 3))
                cv.px(rx + 1, ry, rc("maple", 1 if dy > 3 else 2))

        cv.px(4, 12, rc("straw", 3))
        cv.px(4 + (1 if sway > 0 else 0), 13, rc("cream", 4))
        cv.px(4 + (1 if sway > 0 else 0), 14, rc("maple", 3))
        cv.px(28, 12, rc("straw", 2))
        cv.px(28 + (-1 if sway < 0 else 0), 13, rc("cream", 3))
        cv.px(28 + (-1 if sway < 0 else 0), 14, rc("maple", 2))

        # 2) Flickering melted tallow ritual candles (phase-offset)
        _draw_candle_flicker(cv, 6, 16, f)
        _draw_candle_flicker(cv, 24, 15, f + 3)

        if f in (1, 4, 6):
            cv.px(9, 17, rc("orange", 3))
            cv.px(10, 16, rc("cedar", 5))
        if (f + 3) % 8 in (1, 4, 6):
            cv.px(21, 16, rc("orange", 3))
            cv.px(20, 15, rc("cedar", 4))

        if f in (2, 3, 6):
            cv.px(13, 5, rc("maple", 3))
            cv.px(18, 5, rc("maple", 2))

        frames.append(cv)

    save_png_kit("bd-v4-bog-hag-effigy", frames, rep_frame=2)


# ==============================================================================
# 3. `bd-v4-monster-nest` (3x2 = 48x32px, 8 frames, land)
# ==============================================================================


def _draw_monster_egg(
    cv: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    pulse: int,
    seed: int,
) -> None:
    """Sculpt a glistening mottled monster egg with slimy teal/moss veins and wet sheen."""
    x0, x1 = int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1))
    y0, y1 = int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1))
    pts: set[tuple[int, int]] = set()
    for y in range(y0, y1 + 1):
        taper = 0.85 if y < cy else 1.05
        for x in range(x0, x1 + 1):
            nx = (x - cx) / max(0.8, rx * taper)
            ny = (y - cy) / max(0.8, ry)
            if nx * nx + ny * ny <= 1.0:
                pts.add((x, y))

    for x, y in pts:
        is_edge = any(
            (x + dx, y + dy) not in pts
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        nx = (x - cx) / max(0.8, rx)
        ny = (y - cy) / max(0.8, ry)
        h = hash2d(x, y, seed)
        if is_edge:
            cv.px(x, y, rc("teal", 1) if (nx + ny < -0.2) else rc("green", 0))
            continue
        light = -nx * 0.65 - ny * 0.85
        if light > 0.42:
            cv.px(x, y, rc("foliage", 6) if pulse == 2 else rc("teal", 5))
        elif light > 0.05:
            if h % 3 == 0:
                cv.px(x, y, rc("teal", 3 + (1 if pulse >= 1 else 0)))
            else:
                cv.px(x, y, rc("moss", 3 + (1 if pulse == 2 else 0)))
        else:
            cv.px(x, y, rc("teal", 2) if (h % 2 == 0) else rc("moss", 1))

    cv.px(int(round(cx - rx * 0.32)), int(round(cy - ry * 0.38)), rc("cream", 6))


def _build_monster_nest_static_parts() -> tuple[Canvas, Canvas]:
    """Return `(pit_base, front_lip_overlay)` so animated eggs/miasma tuck behind the 3/4 front rim."""
    cv = Canvas(48, 32)

    draw_ground_shadow(
        cv,
        24.0,
        21.8,
        21.2,
        8.6,
        outer=rc("pavement", 0),
        inner=rc("ink", 0),
    )

    for y in range(6, 30):
        for x in range(2, 46):
            dx = (x - 24.0) / 20.5
            dy = (y - 19.2) / 10.2
            ang = math.atan2(dy, dx)
            lobe = 0.08 * math.sin(ang * 5.0 + 0.7) + 0.05 * math.cos(ang * 9.0)
            r2 = dx * dx + dy * dy
            if r2 > (1.0 + lobe) ** 2:
                continue
            h = hash2d(x, y, 401)
            if r2 > (0.91 + lobe) ** 2:
                cv.px(x, y, rc("soil", 1 if (dx + dy < -0.3) else 0))
                continue
            dist = math.sqrt(r2)
            if 0.56 <= dist <= 0.78 and y < 23:
                idx = 4 + (1 if (dx < 0.15 and h % 3 == 0) else 0) - (1 if dx > 0.35 else 0)
                cv.px(x, y, rc("soil", idx))
            elif dy < 0:
                cv.px(x, y, rc("soil", 3 + (h % 2) - (1 if dx > 0.4 else 0)))
            else:
                cv.px(x, y, rc("soil", 1 + (h % 3) - (1 if dy > 0.65 else 0)))

    for mx, my in ((6, 19), (7, 20), (8, 15), (39, 16), (40, 21), (37, 25), (12, 26)):
        cv.px(mx, my, rc("moss", 2 + ((mx + my) % 2)))
        cv.px(mx + 1, my, rc("moss", 1))

    rim_rocks = [
        (9.0, 15.5, 3.2, 2.2, "flagstone", 410),
        (15.5, 9.8, 3.4, 2.0, "stone", 411),
        (32.5, 10.2, 3.5, 2.1, "flagstone", 412),
        (39.0, 16.5, 3.2, 2.3, "stone", 413),
    ]
    for rx, ry, rrx, rry, rramp, rseed in rim_rocks:
        _draw_boulder_3d(cv, rx, ry, rrx, rry, ramp=rramp, seed=rseed)

    for y in range(10, 24):
        for x in range(10, 38):
            nx = (x - 24.0) / 13.5
            ny = (y - 16.8) / 6.4
            if nx * nx + ny * ny > 1.0:
                continue
            wall_depth = y - (10.5 + 2.2 * (nx * nx))
            h = hash2d(x, y, 420)
            if wall_depth < 1.2:
                cv.px(x, y, rc("soil", 2 + (h % 2)))
            elif wall_depth < 2.6:
                cv.px(x, y, rc("soil", 1))
            elif wall_depth < 4.0:
                cv.px(x, y, rc("soil", 0))
            else:
                cv.px(x, y, rc("ink", 0) if (x < 26 or h % 3 != 0) else rc("soil", 0))

    cv.ellipse(19.5, 15.2, 5.2, 2.6, rc("ink", 0))

    upper_twigs = [
        [(6, 17), (11, 14), (14, 15)],
        [(11, 11), (17, 11), (20, 13)],
        [(23, 9), (27, 11), (26, 13)],
        [(36, 12), (32, 13), (30, 15)],
        [(42, 18), (37, 16), (34, 17)],
    ]
    for poly in upper_twigs:
        for i in range(len(poly) - 1):
            x0, y0 = poly[i]
            x1, y1 = poly[i + 1]
            cv.line(x0, y0 + 1, x1, y1 + 1, rc("darkwood", 0))
            cv.line(x0, y0, x1, y1, rc("wood", 3 if x0 < 24 else 2))

    for rx, ry0 in ((14, 11), (18, 11), (23, 11), (29, 11), (33, 12)):
        cv.vline(rx, ry0, ry0 + 2, rc("straw", 2))
        cv.px(rx, ry0 + 3, rc("darkwood", 3))

    # Bleached victim ribcage, humanoid skull & scattered bones inside pit
    cv.line(13, 20, 18, 17, rc("stone", 2))
    for rib_x, rib_y in ((13, 18), (15, 17), (17, 17)):
        cv.line(rib_x, rib_y, rib_x - 1, rib_y + 2, rc("cream", 5))
        cv.line(rib_x + 1, rib_y + 1, rib_x + 1, rib_y + 3, rc("cream", 3))
    cv.rect(19, 19, 21, 21, rc("cream", 4))
    cv.hline(19, 20, 19, rc("cream", 6))
    cv.px(19, 20, rc("ink", 0))
    cv.px(21, 20, rc("ink", 0))
    cv.line(32, 20, 35, 19, rc("cream", 4))
    cv.px(32, 20, rc("cream", 6))
    cv.line(21, 16, 24, 15, rc("steel", 3))
    cv.px(22, 16, rc("steel", 5))

    # Separate 3/4 Front Crater Lip Overlay (y=21..29)
    front_lip = Canvas(48, 32)
    for y in range(21, 30):
        for x in range(5, 43):
            nx = (x - 24.0) / 19.5
            rim_top_y = 20.6 + 2.4 * (1.0 - nx * nx)
            rim_bot_y = 26.2 + 2.8 * (1.0 - nx * nx)
            if rim_top_y <= y <= rim_bot_y:
                h = hash2d(x, y, 450)
                if y < rim_top_y + 1.4:
                    front_lip.px(x, y, rc("soil", 4 if (x < 28 and h % 3 != 0) else 3))
                elif y > rim_bot_y - 1.1:
                    front_lip.px(x, y, rc("soil", 0))
                else:
                    front_lip.px(x, y, rc("soil", 2 if (h % 2 == 0) else 1))

    _draw_boulder_3d(front_lip, 12.5, 24.8, 3.3, 2.1, ramp="stone", seed=460)
    _draw_boulder_3d(front_lip, 35.5, 24.5, 3.4, 2.1, ramp="flagstone", seed=461)
    front_twigs = [
        ((8, 23), (15, 25)),
        ((16, 23), (22, 22)),
        ((21, 25), (28, 23)),
        ((27, 25), (33, 23)),
        ((33, 26), (40, 23)),
    ]
    for (x0, y0), (x1, y1) in front_twigs:
        front_lip.line(x0, y0 + 1, x1, y1 + 1, rc("darkwood", 0))
        front_lip.line(x0, y0, x1, y1, rc("straw", 3) if (x0 % 2 == 0) else rc("wood", 4))
    for bx, by in ((18, 24), (19, 24), (30, 24)):
        front_lip.px(bx, by, rc("cream", 4))

    return cv, front_lip


def _draw_miasma_puff_column(
    cv: Canvas,
    base_x: float,
    base_y: float,
    rise_h: float,
    prog_base: float,
    green_dom: bool,
) -> None:
    """Draw 2 detached, airy billowing puffs of dark-violet & sickly-green miasma vapor."""
    for puff_idx in range(2):
        prog = (prog_base + puff_idx * 0.5) % 1.0
        ang = 2.0 * math.pi * prog
        cx = int(round(base_x + math.sin(ang + puff_idx * 1.7) * 1.8))
        cy = int(round(base_y - prog * rise_h))
        if cy < 2 or cy >= cv.h:
            continue
        if prog < 0.38:
            # Low dense vapor cloud emerging from dark pit
            cv.hline(cx - 2, cx + 1, cy, rc("ink", 1))
            cv.hline(cx - 1, cx + 2, cy - 1, rc("ink", 2))
            cv.px(cx - 1, cy, rc("moss", 3) if green_dom else rc("pink", 1))
            cv.px(cx, cy - 1, rc("green", 4) if green_dom else rc("pink", 2))
            cv.px(cx + 1, cy, rc("moss", 2) if green_dom else rc("ink", 2))
        elif prog < 0.76:
            # Mid-height separated billowy wisp (horizontal 3px drift, broken vertically)
            cv.px(cx - 1, cy, rc("ink", 2))
            cv.px(cx, cy, rc("moss", 4) if green_dom else rc("pink", 2))
            cv.px(cx + 1, cy, rc("green", 3) if green_dom else rc("ink", 1))
            cv.px(cx, cy - 1, rc("ink", 1) if green_dom else rc("pink", 1))
        elif prog < 0.92:
            # High dissipating vapor wisp
            cv.px(cx, cy, rc("moss", 3) if green_dom else rc("ink", 2))
            cv.px(cx + (1 if green_dom else -1), cy, rc("ink", 1))


def build_monster_nest() -> None:
    """Build 8-frame `bd-v4-monster-nest` (`48x32`px)."""
    pit_base, front_lip = _build_monster_nest_static_parts()
    n_frames = 8
    frames: list[Canvas] = []

    for f in range(n_frames):
        cv = pit_base.clone()
        phase = 2.0 * math.pi * (f / n_frames)
        f_prog = f / n_frames

        # 1) Three glistening mottled monster eggs with subtle 8-frame organic pulse
        p1 = 2 if f in (1, 2) else (1 if f in (0, 3, 7) else 0)
        p2 = 2 if f in (4, 5) else (1 if f in (3, 6) else 0)
        p3 = 2 if f in (6, 7) else (1 if f in (0, 5) else 0)

        _draw_monster_egg(cv, 28.0, 15.8, 3.0, 3.6, p1, 471)
        _draw_monster_egg(cv, 32.5, 18.2, 2.6, 3.2, p3, 473)
        _draw_monster_egg(cv, 24.5, 18.8, 2.9, 3.5, p2, 472)

        cv.line(22, 20, 24, 21, rc("teal", 2))
        cv.line(27, 19, 30, 20, rc("moss", 3))
        cv.px(34, 20, rc("teal", 3))

        # 2) Blit raised 3/4 front crater lip
        cv.blit(front_lip, 0, 0)

        # 3) Billowing noxious dark-violet & sickly-green miasma fumes + drifting toxic spores
        _draw_miasma_puff_column(cv, 17.5, 15.5, 10.5, (f_prog + 0.05) % 1.0, False)
        _draw_miasma_puff_column(cv, 23.0, 15.0, 11.5, (f_prog + 0.38) % 1.0, True)
        _draw_miasma_puff_column(cv, 29.5, 14.8, 10.0, (f_prog + 0.71) % 1.0, False)

        for s_i, (sx, sy, g_flag) in enumerate(((14, 13, True), (26, 12, True), (34, 14, False))):
            prog = (f_prog + s_i * 0.33) % 1.0
            mx = sx + int(round(math.sin(phase + s_i * 1.9) * 1.5))
            my = sy - int(prog * 8.5)
            if 2 <= my <= 15 and prog < 0.82:
                cv.px(mx, my, rc("foliage", 5) if g_flag else rc("pink", 2))

        frames.append(cv)

    save_png_kit("bd-v4-monster-nest", frames, rep_frame=2)


# ==============================================================================
# 4. `bd-v4-wayside-shrine` (1x2 = 16x32px, 8 frames, land)
# ==============================================================================


def _build_wayside_shrine_static_base() -> Canvas:
    """Static Slavic/mireland crossroads mossy stone post (`y=16..30`) + 3/4 shingled chapel niche (`y=1..15`)."""
    cv = Canvas(16, 32)

    # 1) Static lower cell (`y=16..31`): grounded shadow + mossy stone post
    draw_ground_shadow(
        cv,
        8.0,
        29.4,
        6.2,
        2.1,
        outer=rc("pavement", 0),
        inner=rc("ink", 0),
    )

    # Stepped stone plinth with 2px-deep bright 3/4 top ledge (x=2..13, y=25..30)
    cv.rect(2, 25, 13, 30, rc("stone", 0))
    cv.hline(3, 11, 25, rc("stone", 5))
    cv.hline(3, 10, 26, rc("stone", 6))
    cv.hline(11, 12, 26, rc("stone", 4))
    for y in range(27, 30):
        for x in range(3, 13):
            if x <= 5:
                c = rc("stone", 4 if y == 27 else 3)
            elif x <= 9:
                c = rc("flagstone", 3 if (x + y) % 2 == 0 else 2)
            else:
                c = rc("stone", 1)
            cv.px(x, y, c)

    # Roadside grass & tiny wildflowers hugging stone plinth
    for gx, gy, gc in (
        (2, 29, rc("foliage", 2)),
        (3, 28, rc("moss", 3)),
        (3, 29, rc("foliage", 3)),
        (4, 29, rc("moss", 2)),
        (12, 28, rc("moss", 2)),
        (13, 29, rc("foliage", 2)),
        (11, 29, rc("moss", 3)),
    ):
        cv.px(gx, gy, gc)
    cv.px(3, 27, rc("cream", 5))
    cv.px(12, 27, rc("yellow", 4))

    # Squared carved stone pillar shaft (x=4..11, y=17..24)
    cv.rect(4, 17, 11, 24, rc("stone", 0))
    for y in range(17, 25):
        for x in range(5, 11):
            if y in (19, 22):
                idx = 2 if x < 8 else 1
            elif x == 5:
                idx = 5 if y < 22 else 4
            elif x <= 8:
                idx = 3 + ((x + y) % 2)
            else:
                idx = 2 if y < 22 else 1
            cv.px(x, y, rc("stone", idx))

    # Carved Slavic cross/diamond relief on post face (x=7..8, y=20..22)
    cv.px(7, 20, rc("stone", 1))
    cv.px(8, 20, rc("stone", 1))
    cv.px(6, 21, rc("stone", 1))
    cv.px(9, 21, rc("stone", 1))
    cv.px(7, 21, rc("stone", 5))
    cv.px(8, 21, rc("stone", 4))
    cv.px(7, 22, rc("stone", 5))
    cv.px(8, 22, rc("stone", 2))

    for mx, my, mi in ((5, 18, 3), (6, 18, 4), (5, 19, 2), (9, 23, 3), (10, 23, 2), (10, 24, 1)):
        cv.px(mx, my, rc("moss", mi))

    # Molded underside corbel at y=16 (static!) + projecting 3/4 stone sill top at y=14..15
    cv.hline(3, 12, 16, rc("stone", 0))
    cv.hline(4, 8, 16, rc("stone", 3))
    cv.hline(9, 11, 16, rc("stone", 1))
    cv.hline(2, 13, 15, rc("stone", 1))
    cv.hline(3, 9, 15, rc("stone", 5))
    cv.hline(10, 12, 15, rc("stone", 4))

    # 2) Upper miniature 3/4 wood-shingle gable chapel niche (`y=1..14`)
    cv.rect(3, 7, 12, 14, rc("darkwood", 0))
    for y in range(7, 15):
        cv.px(4, y, rc("cedar", 4 if y < 12 else 3))
        cv.px(11, y, rc("wood", 2 if y < 12 else 1))

    # 3/4 Pitched wood-shingle roof: visible sunlit left roof plane + recessed gable arch
    cv.px(8, 1, rc("cedar", 4))
    cv.px(9, 1, rc("wood", 2))
    cv.hline(7, 10, 2, rc("cedar", 4))
    cv.px(10, 2, rc("darkwood", 1))

    roof_spans = [
        (3, 5, 11),
        (4, 3, 12),
        (5, 2, 13),
        (6, 1, 14),
        (7, 1, 14),
        (8, 1, 14),
    ]
    for ry, xa, xb in roof_spans:
        ridge_x = 8 + (ry - 3) // 2  # 3/4 ridge shifting slightly forward-right!
        for x in range(xa, xb + 1):
            if x == xa:
                cv.px(x, ry, rc("wood", 2))
            elif x == xb:
                cv.px(x, ry, rc("darkwood", 0))
            elif x < ridge_x:
                # Broad 3/4 sunlit left wood-shingle slope
                shingle = 5 if (ry % 2 == 0) else 4
                if (x + ry) % 3 == 0:
                    shingle -= 1
                cv.px(x, ry, rc("cedar", shingle))
            elif x == ridge_x:
                cv.px(x, ry, rc("cedar", 6 if ry < 6 else 5))
            else:
                # Shaded right gable bargeboard slope
                cv.px(x, ry, rc("wood", 2 if ry % 2 == 0 else 1))

    # Eave soffit & carved wooden arch opening into deep niche (x=5..10, y=7..14)
    cv.px(2, 9, rc("darkwood", 0))
    cv.px(13, 9, rc("darkwood", 0))
    cv.rect(5, 8, 10, 14, rc("ink", 0))
    cv.hline(6, 9, 7, rc("darkwood", 1))
    cv.px(5, 8, rc("darkwood", 2))
    cv.px(10, 8, rc("darkwood", 1))

    # Hanging bundle of dried wildflowers/herbs under right eave (x=12..13, y=9..12)
    cv.px(12, 9, rc("straw", 3))
    cv.px(13, 10, rc("moss", 3))
    cv.px(12, 10, rc("straw", 4))
    cv.px(13, 11, rc("pink", 3))
    cv.px(12, 11, rc("moss", 2))
    cv.px(13, 12, rc("maple", 3))

    # Tiny carved pale-stone folk guardian figurine inside niche (x=6..7, y=9..13)
    cv.px(6, 9, rc("stone", 5))
    cv.px(7, 9, rc("stone", 4))
    cv.px(6, 10, rc("cream", 4))
    cv.px(7, 10, rc("stone", 3))
    cv.rect(6, 11, 7, 13, rc("stone", 4))
    cv.vline(7, 11, 13, rc("stone", 3))
    cv.hline(6, 7, 14, rc("stone", 2))

    # Dried flower offering on left sill + tiny brass/clay oil cup on right (x=8..9, y=14)
    cv.px(5, 14, rc("moss", 3))
    cv.px(5, 13, rc("maple", 4))
    cv.px(8, 14, rc("cedar", 4))
    cv.px(9, 14, rc("wood", 3))

    return cv


def build_wayside_shrine() -> None:
    """Build 8-frame `bd-v4-wayside-shrine` (`16x32`px, `y=16..31` 100% static)."""
    base = _build_wayside_shrine_static_base()
    n_frames = 8
    frames: list[Canvas] = []

    flame_h = [3, 4, 3, 2, 4, 3, 4, 3]
    flame_dx = [0, 0, 1, 0, 0, -1, 0, 1]

    for f in range(n_frames):
        cv = base.clone()
        fh = flame_h[f]
        dx = flame_dx[f]

        glow_strong = fh >= 4
        cv.px(8, 13, rc("yellow", 5))
        cv.px(9, 13, rc("orange", 4 if glow_strong else 3))
        cv.px(8 + (1 if dx > 0 else 0), 12, rc("yellow", 4 if glow_strong else 3))
        if fh >= 3:
            cv.px(8 + (1 if dx > 0 else 0), 11, rc("orange", 4 if glow_strong else 3))
        if fh >= 4:
            cv.px(8, 10, rc("red", 3))

        # Dynamic warm rim-light strictly inside upper cell (`y <= 15`)
        cv.px(7, 10, rc("cream", 6 if glow_strong else 5))
        cv.px(7, 11, rc("cream", 5 if glow_strong else 4))
        cv.px(7, 12, rc("cream", 5 if glow_strong else 4))
        cv.px(10, 12, rc("wood", 4 if glow_strong else 3))
        cv.px(10, 13, rc("cedar", 4 if glow_strong else 3))
        cv.px(8, 15, rc("cream", 5 if glow_strong else 4))
        cv.px(9, 15, rc("stone", 6 if glow_strong else 5))

        frames.append(cv)

    save_png_kit("bd-v4-wayside-shrine", frames, rep_frame=2)


# ==============================================================================
# 5. `bd-v4-mire-skull-stake` (1x2 = 16x32px, 8 frames, shoreline/land)
# ==============================================================================


def _build_drowners_totem_static_base() -> Canvas:
    """Static marsh mud, cattail reeds, notched warning stake, hemp bindings & skull."""
    cv = Canvas(16, 32)

    # 1) Wet shoreline mud & dark marsh water puddle base (x=2..14, y=25..30)
    draw_ground_shadow(
        cv,
        7.5,
        29.2,
        6.2,
        2.1,
        outer=rc("asphalt", 0),
        inner=rc("ink", 0),
    )
    for y in range(25, 30):
        xa = 3 if y in (25, 29) else 2
        xb = 12 if y in (25, 29) else 13
        for x in range(xa, xb + 1):
            h = hash2d(x, y, 501)
            if y == 29 or x in (xa, xb):
                cv.px(x, y, rc("soil", 0))
            elif y <= 26 and x < 9:
                cv.px(x, y, rc("soil", 2 + (h % 2)))
            else:
                cv.px(x, y, rc("soil", 1))
    # Wet marsh water ripples & sheen in mud
    cv.px(9, 28, rc("teal", 3))
    cv.px(10, 28, rc("teal", 2))
    cv.px(11, 28, rc("teal", 1))
    cv.px(4, 28, rc("midori", 2))

    # Marsh reeds & velvety brown cattails flanking stake
    cv.line(2, 28, 1, 20, rc("moss", 3))
    cv.line(3, 28, 3, 19, rc("foliage", 2))
    cv.line(4, 27, 2, 23, rc("midori", 3))
    cv.vline(3, 20, 22, rc("wood", 2))
    cv.px(3, 19, rc("straw", 4))
    cv.line(9, 28, 11, 22, rc("moss", 3))
    cv.line(10, 28, 13, 24, rc("midori", 3))
    cv.line(8, 28, 9, 24, rc("foliage", 2))
    cv.vline(11, 22, 24, rc("wood", 2))
    cv.px(11, 21, rc("straw", 3))

    # 2) Weathered diagonal-notched bog-oak timber post (x=4..7, y=7..28)
    for y in range(7, 29):
        for x in range(4, 8):
            if x == 4:
                c = rc("wood", 4 if y < 21 else 3)
            elif x == 5:
                c = rc("wood", 3 if (y % 3 != 0) else 4)
            elif x == 6:
                c = rc("darkwood", 3 if (y % 2 == 0) else 2)
            else:
                c = rc("darkwood", 0)
            cv.px(x, y, c)

    # Diagonal axe-cut warning notches carved into left side of post
    for ny in (15, 20):
        cv.px(4, ny, TRANSPARENT)
        cv.px(5, ny, rc("darkwood", 0))
        cv.px(4, ny + 1, rc("cedar", 5))
        cv.px(5, ny + 1, rc("cedar", 3))

    for ax, ay, ai in ((4, 25, 3), (5, 26, 2), (6, 27, 1), (5, 24, 2)):
        cv.px(ax, ay, rc("moss", ai))

    # 3) Diagonal cross-arm jutting up-right (x=2..12, y=8..11) + hemp rope bindings
    cv.line(2, 11, 12, 8, rc("wood", 4))
    cv.line(2, 12, 12, 9, rc("darkwood", 1))
    cv.px(12, 8, rc("cedar", 5))
    for rx, ry, ri in (
        (4, 9, 4), (5, 9, 5), (6, 9, 3), (7, 9, 2),
        (4, 10, 3), (5, 10, 4), (6, 10, 4), (7, 10, 2),
        (5, 11, 3), (6, 11, 2),
    ):
        cv.px(rx, ry, rc("straw", ri))

    # Small bleached fishbone/claw warning charm hanging on left cross-arm tip (x=2, y=12..15)
    cv.px(2, 12, rc("straw", 3))
    cv.px(2, 13, rc("cream", 5))
    cv.px(1, 14, rc("cream", 3))
    cv.px(2, 14, rc("cream", 4))
    cv.px(3, 14, rc("stone", 2))
    cv.px(2, 15, rc("cream", 4))

    # 4) Bleached warning skull impaled at top of stake (x=3..8, y=2..8)
    cv.rect(3, 3, 8, 6, rc("stone", 1))
    cv.hline(4, 7, 2, rc("cream", 5))
    cv.hline(4, 6, 3, rc("cream", 6))
    cv.px(7, 3, rc("cream", 4))
    cv.px(3, 4, rc("cream", 5))
    cv.hline(4, 7, 4, rc("cream", 4))
    cv.px(4, 5, rc("ink", 0))
    cv.px(5, 5, rc("cream", 4))
    cv.px(6, 5, rc("cream", 3))
    cv.px(7, 5, rc("ink", 0))
    cv.px(4, 6, rc("cream", 4))
    cv.px(5, 6, rc("ink", 0))
    cv.px(6, 6, rc("stone", 0))
    cv.px(7, 6, rc("cream", 2))
    cv.px(4, 7, rc("cream", 5))
    cv.px(5, 7, rc("stone", 2))
    cv.px(6, 7, rc("cream", 4))
    cv.px(7, 7, rc("stone", 1))
    cv.hline(4, 7, 8, rc("straw", 3))

    return cv


def build_drowners_totem_shore() -> None:
    """Build 8-frame `bd-v4-mire-skull-stake` (`16x32`px) with swaying iron-cage lantern."""
    base = _build_drowners_totem_static_base()
    n_frames = 8
    frames: list[Canvas] = []

    sway_dx_tbl = [0, 1, 1, 0, 0, -1, -1, 0]
    sway_dy_tbl = [0, 0, -1, 0, 0, 0, -1, 0]
    teal_dominant_tbl = [True, False, True, True, False, True, False, True]

    for f in range(n_frames):
        cv = base.clone()
        dx = sway_dx_tbl[f]
        dy = sway_dy_tbl[f]
        teal_dom = teal_dominant_tbl[f]

        lx = 11 + dx  # 10, 11, or 12 -> cage x is [8..12], [9..13], or [10..14]
        ly = 12 + dy

        # 1) Hemp tie & iron chain link from cross-arm tip (11, 9) to lantern ring
        cv.px(11, 9, rc("straw", 4))
        cv.line(11, 10, lx, ly - 1, rc("steel", 3))
        cv.px(lx, ly - 1, rc("steel", 5))

        # 2) Wrought-iron lantern cap (ly .. ly+1)
        cv.hline(lx - 1, lx + 1, ly, rc("steel", 3))
        cv.px(lx - 1, ly, rc("steel", 5))
        cv.hline(lx - 2, lx + 2, ly + 1, rc("kuro", 1))
        cv.hline(lx - 1, lx + 1, ly + 1, rc("steel", 2))

        # 3) Iron cage bars & eerie pale-teal / amber flame interior (ly+2 .. ly+5)
        for row_off in range(2, 6):
            ry = ly + row_off
            cv.px(lx - 2, ry, rc("steel", 2) if row_off < 4 else rc("kuro", 0))
            cv.px(lx + 2, ry, rc("kuro", 0))

            if row_off == 2:
                cv.px(lx - 1, ry, rc("teal", 2))
                cv.px(lx, ry, rc("teal", 5) if teal_dom else rc("orange", 4))
                cv.px(lx + 1, ry, rc("glass", 3))
            elif row_off == 3:
                cv.px(lx - 1, ry, rc("teal", 4) if teal_dom else rc("orange", 4))
                cv.px(lx, ry, rc("glass", 6) if teal_dom else rc("yellow", 5))
                cv.px(lx + 1, ry, rc("teal", 3) if teal_dom else rc("yellow", 4))
            elif row_off == 4:
                cv.px(lx - 1, ry, rc("teal", 4))
                cv.px(lx, ry, rc("yellow", 5) if teal_dom else rc("teal", 5))
                cv.px(lx + 1, ry, rc("orange", 4) if teal_dom else rc("teal", 3))
            else:
                cv.px(lx - 1, ry, rc("steel", 1))
                cv.px(lx, ry, rc("orange", 3))
                cv.px(lx + 1, ry, rc("kuro", 1))

        # 4) Heavy iron bottom pan & spike finial (ly+6 .. ly+7)
        cv.hline(lx - 2, lx + 2, ly + 6, rc("kuro", 0))
        cv.hline(lx - 1, lx + 1, ly + 6, rc("steel", 2))
        cv.px(lx, ly + 7, rc("kuro", 0))

        # 5) Subtle eerie pale-teal reflection on right edge of post & right skull eye socket
        if dx <= 0:
            cv.px(7, 14, rc("teal", 2))
            cv.px(7, 15, rc("midori", 2))
            cv.px(7, 16, rc("teal", 1))
        if f in (1, 2, 5, 6):
            cv.px(7, 5, rc("teal", 4 if teal_dom else 3))

        frames.append(cv)

    save_png_kit("bd-v4-mire-skull-stake", frames, rep_frame=2)


# ==============================================================================
# Batch Entry Point
# ==============================================================================


def build_all() -> None:
    """Generate and mechanically verify all 5 monster_hunter swamp-horror & shrine kits."""
    build_leshen_totem()
    build_crones_effigy()
    build_monster_nest()
    build_wayside_shrine()
    build_drowners_totem_shore()


if __name__ == "__main__":
    build_all()
