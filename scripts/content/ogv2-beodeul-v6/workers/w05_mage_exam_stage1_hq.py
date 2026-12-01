#!/usr/bin/env python3
"""Worker W05 — Continental Magic HQ, Rain-Barrier Pylon, Spirit-Bird Spring,
Staff Repair Bench, Folk-Grimoire Cart & Privilege Scroll Podium (`beodeul-ogv2-v6`).

Strictly locked to `fable-city.json` (`pv=0, av=0, #000000=0px`):
- Material-native dark contours (`navy[0]`, `coolwhite[0]`, `stone[0]`, `wood[0]`,
  `foliage[0]`, `teal[0]`, `maple[0]`, `cha[0]`) — zero uniform black sticker outlines.
- Top-left directional daylight with crisp 3/4 visible top planes, architectural depth,
  and grounded two-step contact shadows.
- Stationary 16x16 cells remain 100% byte-identical across animation frames via `base.clone()`.
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from ogv2_craft_v6 import (  # noqa: E402
    Canvas,
    Color,
    TRANSPARENT,
    draw_foliage_cluster,
    draw_ground_shadow,
    draw_sparkle,
    fill_ashlar,
    fill_stone_top,
    fill_wood_planks,
    hash2d,
    rc,
    save_png_kit,
    scatter_moss,
)


def _assert_static_cells(
    kit_id: str,
    frames: list[Canvas],
    animated_cells: set[tuple[int, int]],
) -> None:
    """Guarantee all non-animated 16x16 cells are 100% byte-identical across every frame."""
    if len(frames) <= 1:
        return
    ref = frames[0]
    cols = ref.w // 16
    rows = ref.h // 16
    for cy in range(rows):
        for cx in range(cols):
            if (cx, cy) in animated_cells:
                continue
            x0, y0 = cx * 16, cy * 16
            ref_patch = [ref.buf[y][x0 : x0 + 16] for y in range(y0, y0 + 16)]
            for f_idx, fr in enumerate(frames[1:], start=1):
                cur_patch = [fr.buf[y][x0 : x0 + 16] for y in range(y0, y0 + 16)]
                if cur_patch != ref_patch:
                    raise AssertionError(
                        f"{kit_id}: cell ({cx},{cy}) mutated in frame {f_idx} "
                        f"(allowed={sorted(animated_cells)})"
                    )


# ==============================================================================
# 1. bd-v6-bld-magic-association-hq (6x6 tiles = 96x96px, 12 frames)
#    Double door at (2,5),(3,5) = x=32..63, y=80..95.
#    Rotating golden celestial ring finial ONLY in (2,0),(3,0) = x=32..63, y=0..15.
# ==============================================================================


def _draw_arched_stained_window(
    cv: Canvas,
    x0: int,
    y0: int,
    w: int,
    h: int,
    *,
    shaded: bool = False,
) -> None:
    """Sculpted classical arched stained-glass mage window with stone surround & sill."""
    frame_ramp = "coolwhite" if shaded else "white"
    hi_idx = 4 if shaded else 6
    mid_idx = 2 if shaded else 4
    low_idx = 0 if shaded else 1

    # Stone architrave surround
    for dy in range(h):
        y = y0 + dy
        inset = 2 if dy == 0 else (1 if dy <= 2 else 0)
        xa, xb = x0 + inset, x0 + w - 1 - inset
        for x in range(xa, xb + 1):
            if x == xa or dy == 0:
                cv.px(x, y, rc(frame_ramp, hi_idx))
            elif x == xb:
                cv.px(x, y, rc(frame_ramp, low_idx))
            else:
                cv.px(x, y, rc(frame_ramp, mid_idx))

    # Interior stained glass aperture
    gx0, gx1 = x0 + 1, x0 + w - 2
    gy0, gy1 = y0 + 1, y0 + h - 2
    for y in range(gy0, gy1 + 1):
        dy = y - gy0
        inset = 2 if dy == 0 else (1 if dy == 1 else 0)
        xa, xb = gx0 + inset, gx1 - inset
        for x in range(xa, xb + 1):
            if x == xa or x == xb or y == gy0:
                cv.px(x, y, rc("navy", 0))
            else:
                # Diagonal sky sheen across lapis & cyan leaded panes
                diag = (x - gx0) + (y - gy0)
                if (y - gy0) == (gy1 - gy0) // 2:
                    cv.px(x, y, rc("navy", 1))
                elif x == (gx0 + gx1) // 2:
                    cv.px(x, y, rc("yellow", 3 if shaded else 4))
                elif diag % 5 in (1, 2):
                    cv.px(x, y, rc("glass", 4 if shaded else 6))
                elif (y - gy0) < 3:
                    cv.px(x, y, rc("blue", 3 if shaded else 5))
                else:
                    cv.px(x, y, rc("blue", 2 if shaded else 3))

    # Center golden diamond tracery node
    mcx = (gx0 + gx1) // 2
    mcy = gy0 + 2
    cv.px(mcx, mcy, rc("yellow", 4 if shaded else 5))

    # Projecting stone sill + under-shadow
    cv.hline(x0 - 1, x0 + w, y0 + h - 1, rc(frame_ramp, hi_idx))
    cv.hline(x0, x0 + w - 1, y0 + h, rc("coolwhite", 0))


def _sculpt_dome_hq(cv: Canvas) -> None:
    """Magnificent ribbed lapis-blue & gold dome + stone clerestory tambour (y=16..44)."""
    cx = 47.5

    # Circular stone tambour drum (y=33..43, x=22..73)
    for y in range(33, 44):
        for x in range(22, 74):
            nx = (x - cx) / 26.0
            if abs(nx) > 1.0:
                continue
            # Slight 3/4 curvature drop in front
            front_drop = int(round((1.0 - nx * nx) * 2.2))
            if y > 41 + front_drop:
                continue
            if abs(nx) > 0.93 or y == 33:
                cv.px(x, y, rc("coolwhite", 0))
            elif nx < -0.35:
                cv.px(x, y, rc("white", 5 if (x + y) % 3 else 6))
            elif nx < 0.25:
                cv.px(x, y, rc("white", 4 if (x % 4) else 5))
            elif nx < 0.68:
                cv.px(x, y, rc("coolwhite", 3))
            else:
                cv.px(x, y, rc("coolwhite", 1))

    # Golden drum cornice ring at y=33..34
    for x in range(21, 75):
        nx = (x - cx) / 27.0
        if abs(nx) <= 1.0:
            arc_y = 33 + int(round((1.0 - nx * nx) * 1.6))
            g_idx = 5 if nx < -0.2 else (4 if nx < 0.35 else (3 if nx < 0.75 else 1))
            cv.px(x, arc_y, rc("yellow", g_idx))
            cv.px(x, arc_y + 1, rc("yellow", max(1, g_idx - 2)))

    # Drum clerestory arched windows + pilasters (y=36..41)
    for wx in (26, 33, 40, 47, 54, 61, 67):
        shaded_w = wx >= 54
        for dy in range(5):
            for dx in range(3):
                if dy == 0 and dx in (0, 2):
                    continue
                px_x, px_y = wx + dx, 36 + dy
                if dx == 1 and dy in (1, 2):
                    cv.px(px_x, px_y, rc("glass", 4 if shaded_w else 5))
                elif dy == 4:
                    cv.px(px_x, px_y, rc("yellow", 2 if shaded_w else 4))
                else:
                    cv.px(px_x, px_y, rc("navy", 1 if shaded_w else 2))

    # Hemispherical lapis-blue dome shell (y=16..34)
    rib_angles = [-1.18, -0.78, -0.39, 0.0, 0.39, 0.78, 1.18]
    for y in range(16, 35):
        # Normalized height t=0 at base (y=34) -> t=1 at crown (y=15.2)
        t = (34.5 - y) / 19.2
        t_clamped = max(0.0, min(0.995, t))
        half_w = 26.2 * math.sqrt(1.0 - (t_clamped**1.72) * 0.88)
        x_min = int(math.ceil(cx - half_w))
        x_max = int(math.floor(cx + half_w))
        for x in range(x_min, x_max + 1):
            nx = (x - cx) / max(1.0, half_w)
            # Outer contour of dome in deep navy[0]
            if x == x_min or x == x_max or (y == 16 and abs(x - cx) > 7.5):
                cv.px(x, y, rc("navy", 0))
                continue

            # Check proximity to golden meridian ribs
            ang = math.asin(max(-1.0, min(1.0, nx)))
            on_rib = any(abs(ang - ra) < (0.085 + 0.04 * t_clamped) for ra in rib_angles)
            if on_rib:
                if nx < -0.22:
                    cv.px(x, y, rc("yellow", 5 if t_clamped > 0.35 else 4))
                elif nx < 0.35:
                    cv.px(x, y, rc("yellow", 4 if (x + y) % 2 == 0 else 3))
                else:
                    cv.px(x, y, rc("yellow", 2 if nx < 0.75 else 1))
                continue

            # Top-left sunlit lapis-lazuli dome shading + horizontal lead seam courses
            light = -nx * 0.72 + (t_clamped - 0.35) * 0.55
            seam = (y % 4 == 0) and ((x + y) % 2 == 0)
            if light > 0.52:
                c = rc("glass", 6 if light > 0.68 else 5)
            elif light > 0.24:
                c = rc("blue", 4 if seam else 5)
            elif light > -0.04:
                c = rc("blue", 3 if seam else 4)
            elif light > -0.32:
                c = rc("blue", 2 if seam else 3)
            elif light > -0.58:
                c = rc("navy", 2 if not seam else 1)
            else:
                c = rc("navy", 1)
            cv.px(x, y, c)

    # Golden cupola ring collar at y=16..17 (x=39..56, inside center static/anim join)
    cv.hline(40, 55, 16, rc("yellow", 4))
    cv.hline(39, 56, 17, rc("yellow", 2))
    cv.hline(41, 54, 16, rc("yellow", 5))
    cv.px(39, 16, rc("cha", 1))
    cv.px(56, 16, rc("cha", 1))


def build_magic_association_hq() -> list[Canvas]:
    """Monumental 6x6 (96x96) Continental Magic Association HQ Hall (12 frames)."""
    w, h, n_frames = 96, 96, 12
    base = Canvas(w, h)

    # 1. Grounded contact shadows beneath wings & central portico stairs
    draw_ground_shadow(base, 17, 89, 14, 4, outer=rc("pavement", 1), inner=rc("ink", 0))
    draw_ground_shadow(base, 78, 89, 14, 4, outer=rc("pavement", 1), inner=rc("ink", 0))
    draw_ground_shadow(base, 47.5, 92, 22, 3.2, outer=rc("pavement", 1), inner=rc("ink", 0))

    # 2. 3/4 Recessed Palace Roof Terrace Deck across both wings (y=34..47, x=6..89)
    fill_stone_top(base, 6, 34, 89, 47, ramp="tile", base=4, slab_w=8, slab_h=4, seed=501)
    fill_stone_top(base, 8, 36, 32, 43, ramp="tile", base=5, slab_w=7, slab_h=3, seed=503)
    # Crisp white marble roof parapet coping framing the 3/4 slate roof deck
    base.hline(6, 89, 34, rc("white", 6))
    base.hline(6, 89, 35, rc("coolwhite", 3))
    base.vline(6, 34, 47, rc("white", 5))
    base.vline(89, 34, 47, rc("coolwhite", 2))
    base.frame(5, 34, 90, 47, rc("coolwhite", 0))

    # 3. Sculpted Dome + Clerestory Drum rising from the roof terrace (y=16..44)
    _sculpt_dome_hq(base)

    # 4. Left & Right Classical Limestone Ashlar Wings (y=48..88)
    fill_ashlar(base, 6, 48, 28, 87, ramp="white", base=4, course_h=5, block_w=7, seed=509)
    fill_ashlar(base, 67, 48, 89, 87, ramp="coolwhite", base=3, course_h=5, block_w=7, seed=511)

    # Rusticated lower basement plinth on both wings (y=82..89)
    fill_ashlar(base, 5, 82, 28, 89, ramp="stone", base=4, course_h=4, block_w=8, seed=515)
    fill_ashlar(base, 67, 82, 90, 89, ramp="stone", base=3, course_h=4, block_w=8, seed=517)

    # Horizontal entablature & belt-course moldings across wings
    base.hline(5, 28, 48, rc("white", 6))
    base.hline(5, 28, 49, rc("coolwhite", 2))
    base.hline(67, 90, 48, rc("coolwhite", 4))
    base.hline(67, 90, 49, rc("coolwhite", 1))
    base.hline(5, 28, 66, rc("white", 6))
    base.hline(5, 28, 67, rc("coolwhite", 2))
    base.hline(67, 90, 66, rc("coolwhite", 4))
    base.hline(67, 90, 67, rc("coolwhite", 1))

    # Classical roof balustrade along wing fronts (y=43..47) + corner acroteria finials
    for bx0, bx1, shaded_b in ((6, 24, False), (71, 89, True)):
        br = "coolwhite" if shaded_b else "white"
        base.hline(bx0, bx1, 43, rc(br, 4 if shaded_b else 6))
        base.hline(bx0, bx1, 47, rc(br, 3 if shaded_b else 5))
        for x in range(bx0 + 1, bx1):
            if (x - bx0) % 3 == 0:
                base.vline(x, 44, 46, rc("coolwhite", 0 if shaded_b else 1))
            else:
                base.vline(x, 44, 46, rc(br, 3 if shaded_b else 5))
    for fx in (6, 88):
        base.rect(fx, 40, fx + 1, 43, rc("white", 5 if fx < 48 else 3))
        base.px(fx, 39, rc("yellow", 4))

    # Wing corner quoins
    for qy in range(50, 82, 4):
        base.rect(6, qy, 8, qy + 2, rc("white", 6))
        base.hline(6, 8, qy + 3, rc("coolwhite", 2))
        base.rect(87, qy, 89, qy + 2, rc("coolwhite", 2))
        base.hline(87, 89, qy + 3, rc("coolwhite", 0))

    # Tall arched stained-glass windows on 2F and 1F of left & right wings
    _draw_arched_stained_window(base, 12, 52, 10, 12, shaded=False)
    _draw_arched_stained_window(base, 12, 70, 10, 11, shaded=False)
    _draw_arched_stained_window(base, 74, 52, 10, 12, shaded=True)
    _draw_arched_stained_window(base, 74, 70, 10, 11, shaded=True)

    # Trimmed palace shrubbery planters at left & right wing bases
    base.rect(8, 86, 20, 90, rc("stone", 4))
    base.frame(8, 86, 20, 90, rc("stone", 0))
    draw_foliage_cluster(base, 11, 84, 4, ramp="foliage", seed=521)
    draw_foliage_cluster(base, 17, 85, 3, ramp="foliage", seed=523)
    base.px(12, 83, rc("yellow", 4))
    base.px(17, 84, rc("white", 6))

    base.rect(75, 86, 87, 90, rc("stone", 3))
    base.frame(75, 86, 87, 90, rc("stone", 0))
    draw_foliage_cluster(base, 79, 85, 3, ramp="foliage", seed=527)
    draw_foliage_cluster(base, 84, 84, 4, ramp="foliage", seed=529)
    base.px(83, 83, rc("yellow", 4))

    # 5. Central Projecting Classical Portico, 6 Fluted Columns & Pediment (x=23..72, y=40..95)
    # 3/4 pitched portico roof slopes behind pediment (y=39..51)
    for y in range(39, 52):
        half_span = 6 + (y - 39) * 2
        xa = max(23, 47 - half_span)
        xb = min(72, 48 + half_span)
        for x in range(xa, xb + 1):
            if x < 48:
                base.px(x, y, rc("tile", 5 if (x + y) % 3 else 4))
            else:
                base.px(x, y, rc("tile", 2 if (x + y) % 3 else 3))

    # Deep shaded portico interior behind colonnade (x=25..70, y=56..87)
    base.rect(25, 56, 70, 87, rc("coolwhite", 0))
    fill_ashlar(base, 27, 57, 68, 86, ramp="coolwhite", base=1, course_h=5, block_w=6, seed=533)

    # Grand Arched Double Brass-and-Oak Entrance Doors at x=38..57, y=68..91
    # Molded white-marble portal arch & semicircular stained fanlight (y=59..90)
    for y in range(59, 91):
        for x in range(36, 60):
            if y < 68:
                dx = (x - 47.5) / 11.5
                dy = (68.0 - y) / 9.0
                d2 = dx * dx + dy * dy
                if d2 > 1.08:
                    continue
                if d2 > 0.76:
                    base.px(x, y, rc("white", 6 if x < 48 else 4))
                elif d2 > 0.62:
                    base.px(x, y, rc("yellow", 4 if x < 48 else 3))
                else:
                    # Radiant azure-and-gold fanlight
                    ang_spoke = abs(x - 47.5) < 1.0 or abs(abs(x - 47.5) - (68 - y)) <= 1
                    base.px(x, y, rc("yellow", 4) if ang_spoke else rc("glass", 5 if x < 48 else 3))
            else:
                if x in (36, 37):
                    base.px(x, y, rc("white", 5))
                elif x in (58, 59):
                    base.px(x, y, rc("coolwhite", 2))

    # Double oak door leaves (x=38..57, y=68..90) — squarely inside (2,5),(3,5)!
    fill_wood_planks(base, 38, 68, 47, 90, ramp="wood", base=3, plank_size=3, vertical=True, seed=541)
    fill_wood_planks(base, 48, 68, 57, 90, ramp="wood", base=2, plank_size=3, vertical=True, seed=543)
    base.vline(47, 68, 90, rc("darkwood", 0))
    base.vline(48, 68, 90, rc("darkwood", 1))
    base.hline(38, 57, 68, rc("yellow", 4))
    # Ornate coffers & horizontal brass hinge straps
    for strap_y in (71, 77, 84, 88):
        base.hline(39, 46, strap_y, rc("yellow", 4))
        base.hline(49, 56, strap_y, rc("yellow", 3))
    # Recessed door panels
    for py0, py1 in ((72, 76), (78, 83)):
        base.frame(40, py0, 45, py1, rc("darkwood", 1))
        base.frame(50, py0, 55, py1, rc("darkwood", 1))
    # Twin golden ring knockers / handles at center meeting stile
    base.rect(45, 79, 46, 81, rc("yellow", 5))
    base.rect(49, 79, 50, 81, rc("yellow", 4))

    # 6 Fluted Front Colonnade Pillars (3 flanking left, 3 flanking right of double doorway)
    pillar_xs = [25, 30, 34, 59, 63, 68]
    for px0 in pillar_xs:
        is_right = px0 >= 58
        # Molded Attic column base (y=85..87)
        base.rect(px0 - 1, 86, px0 + 3, 87, rc("white", 4 if is_right else 6))
        base.hline(px0, px0 + 2, 85, rc("coolwhite", 3 if is_right else 5))
        # Fluted marble shaft (y=58..84)
        for y in range(58, 85):
            base.px(px0, y, rc("white", 5 if is_right else 6))
            base.px(px0 + 1, y, rc("coolwhite", 3) if (y % 2 == 0 and is_right) else rc("white", 4))
            base.px(px0 + 2, y, rc("coolwhite", 1 if is_right else 2))
        # Gilded Corinthian capital (y=55..57)
        base.hline(px0 - 1, px0 + 3, 55, rc("yellow", 3 if is_right else 5))
        base.hline(px0, px0 + 2, 56, rc("yellow", 2 if is_right else 4))
        base.hline(px0, px0 + 2, 57, rc("white", 4 if is_right else 6))

    # Classical Entablature Frieze (y=52..55, x=23..72)
    base.rect(23, 52, 72, 54, rc("white", 5))
    base.hline(23, 72, 52, rc("white", 6))
    base.hline(23, 72, 55, rc("coolwhite", 0))
    for tx in range(25, 71, 4):
        base.px(tx, 53, rc("yellow", 4 if tx < 48 else 3))
        base.px(tx + 1, 53, rc("coolwhite", 2))

    # Triangular Pediment (apex at x=47..48, y=41 down to x=22..73, y=52)
    for y in range(41, 52):
        dy = y - 41
        span = int(round(dy * 2.35))
        xa, xb = 47 - span, 48 + span
        for x in range(xa, xb + 1):
            dist_edge = min(x - xa, xb - x)
            if dist_edge == 0:
                base.px(x, y, rc("coolwhite", 0))
            elif dist_edge <= 2:
                base.px(x, y, rc("white", 6 if x <= 48 else 4))
            else:
                # Recessed tympanum field
                base.px(x, y, rc("coolwhite", 2 if x > 48 else 3))

    # Golden Starburst Emblem inside Pediment Tympanum (cx=47.5, cy=48, ZERO text!)
    base.disc(47.5, 48.0, 3.2, rc("navy", 1))
    base.ring_ellipse(47.5, 48.0, 3.6, 3.2, 1.0, rc("yellow", 3))
    for dx, dy in ((-4, 0), (5, 0), (0, -3), (0, 3), (-3, -2), (4, -2), (-3, 2), (4, 2)):
        base.px(47 + dx, 48 + dy, rc("yellow", 4))
    for cx_s in (47, 48):
        base.px(cx_s, 48, rc("white", 6))
        base.px(cx_s, 47, rc("yellow", 5))
        base.px(cx_s, 49, rc("yellow", 4))
    base.px(46, 48, rc("yellow", 5))
    base.px(49, 48, rc("yellow", 4))

    # Wide Ceremonial Stone Steps spanning (2,5),(3,5) right to bottom edge (x=26..69, y=88..95)
    for step_i, sy in enumerate(range(88, 96)):
        grow = step_i // 2
        sx0, sx1 = 28 - grow, 67 + grow
        is_riser = (step_i % 2 == 1)
        for x in range(sx0, sx1 + 1):
            if x in (sx0, sx0 + 1) or x in (sx1 - 1, sx1):
                # Cheek-wall balustrades flanking steps
                base.px(x, sy, rc("white", 5 if x < 48 else 3))
            elif is_riser:
                base.px(x, sy, rc("coolwhite", 2 if x < 48 else 1))
            else:
                if x in (39, 56):
                    base.px(x, sy, rc("yellow", 3))
                else:
                    base.px(x, sy, rc("white", 6 if (x < 50 and (x + sy) % 5 != 0) else 5))
        base.px(sx0 - 1, sy, rc("coolwhite", 0))
        base.px(sx1 + 1, sy, rc("coolwhite", 0))

    # Twin Warm Brass Pedestal Lanterns atop outer stair cheek-walls (leaving all 6 columns clear!)
    for lx in (21, 72):
        base.rect(lx, 85, lx + 2, 88, rc("white", 5 if lx < 48 else 3))
        base.vline(lx + 1, 82, 84, rc("steel", 1))
        base.rect(lx, 79, lx + 2, 82, rc("yellow", 4))
        base.px(lx + 1, 80, rc("white", 6))
        base.px(lx + 1, 81, rc("yellow", 5))
        base.hline(lx - 1, lx + 3, 79, rc("cha", 1))

    # 6. Frame loop — ONLY animate top-center cells (2,0),(3,0) = x=32..63, y=0..15!
    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / n_frames)

        # Static-looking spire stem inside (32..63, 12..15) drawn cleanly before rings
        cv.rect(44, 14, 51, 15, rc("yellow", 3))
        cv.hline(45, 50, 14, rc("yellow", 5))
        cv.rect(46, 11, 49, 13, rc("yellow", 4))
        cv.px(43, 15, rc("cha", 1))
        cv.px(52, 15, rc("cha", 1))

        # Outer fixed golden crescent cradle horns (x=38..57, y=5..13)
        for ang_deg in range(-155, -24, 6):
            rad = math.radians(ang_deg)
            hx = int(round(47.5 + 8.5 * math.cos(rad)))
            hy = int(round(7.5 - 5.5 * math.sin(rad)))
            if 33 <= hx <= 62 and 1 <= hy <= 14:
                cv.px(hx, hy, rc("yellow", 5 if hx < 48 else 3))
                if hy + 1 <= 15:
                    cv.px(hx, hy + 1, rc("cha", 2 if hx < 48 else 1))
        # Horn tips
        cv.px(39, 5, rc("yellow", 5))
        cv.px(56, 5, rc("yellow", 4))

        # Rotating Celestial Ring A & Orthogonal Ring B around (cx=47.5, cy=7.0)
        rx_a = 1.2 + 5.6 * abs(math.cos(phase))
        tilt_a = 0.35 * math.sin(phase)
        rx_b = 1.2 + 5.6 * abs(math.sin(phase))
        tilt_b = -0.35 * math.cos(phase)

        for ring_rx, ring_tilt, c_hi, c_sh in (
            (rx_b, tilt_b, rc("yellow", 4), rc("yellow", 2)),
            (rx_a, tilt_a, rc("yellow", 5), rc("yellow", 3)),
        ):
            for step in range(40):
                th = 2.0 * math.pi * (step / 40.0)
                ux = ring_rx * math.cos(th)
                uy = 5.4 * math.sin(th)
                px_x = int(round(47.5 + ux - uy * ring_tilt))
                px_y = int(round(7.0 + uy + ux * ring_tilt * 0.4))
                if 33 <= px_x <= 62 and 1 <= px_y <= 14:
                    cv.px(px_x, px_y, c_hi if (uy < 0 or ux < 0) else c_sh)

        # Radiant levitating azure-white celestial star core at (47..48, 6..7)
        cv.rect(46, 6, 49, 8, rc("blue", 4))
        cv.rect(47, 6, 48, 7, rc("white", 6))
        cv.px(46, 7, rc("glass", 6))
        cv.px(49, 7, rc("glass", 5))
        cv.px(47, 5, rc("glass", 6))
        cv.px(48, 8, rc("glass", 5))
        # Pinnacle star tip at y=1..2
        cv.px(47, 1, rc("yellow", 5 if f % 2 == 0 else 4))
        cv.px(48, 1, rc("white", 6 if f % 3 == 0 else 5))

        # Orbiting celestial glints strictly inside x=34..61, y=2..13
        gx1 = int(round(47.5 + 9.5 * math.cos(phase)))
        gy1 = int(round(7.0 + 3.2 * math.sin(phase)))
        if 35 <= gx1 <= 60 and 2 <= gy1 <= 13:
            draw_sparkle(cv, gx1, gy1, 2 if f % 3 == 0 else 1, core=rc("white", 6), arm=rc("glass", 5))

        gx2 = int(round(47.5 - 9.0 * math.cos(phase + 0.8)))
        gy2 = int(round(6.5 - 3.0 * math.sin(phase + 0.8)))
        if 35 <= gx2 <= 60 and 2 <= gy2 <= 13:
            draw_sparkle(cv, gx2, gy2, 1 + (1 if f % 4 == 1 else 0), core=rc("yellow", 5), arm=rc("yellow", 3))

        frames.append(cv)

    _assert_static_cells("bd-v6-bld-magic-association-hq", frames, {(2, 0), (3, 0)})
    return frames


# ==============================================================================
# 2. bd-v6-barrier-rain-dome-pylon (2x3 tiles = 32x48px, 12 frames)
#    Heavy carved rune boundary stone at base (y=26..46, 100% static),
#    projecting upward (y=2..25) a shattering cyan-azure barrier lattice + rain.
# ==============================================================================


def build_barrier_rain_dome_pylon() -> list[Canvas]:
    """First-Stage Exam Grand Barrier Boundary Pylon & Shattering Shards (2x3, 12f)."""
    w, h, n_frames = 32, 48, 12
    base = Canvas(w, h)

    # 1. Static Grounded Contact Shadow & Stepped Boundary Plinth (y=26..46)
    draw_ground_shadow(base, 16, 44.5, 13.0, 2.8, outer=rc("pavement", 1), inner=rc("ink", 0))

    # Wide lower octagonal stone slab (x=4..27, y=41..45)
    fill_ashlar(base, 4, 41, 27, 45, ramp="stone", base=3, course_h=3, block_w=6, seed=601)
    fill_stone_top(base, 5, 40, 26, 42, ramp="stone", base=5, slab_w=6, slab_h=3, seed=603)
    base.px(4, 41, TRANSPARENT)
    base.px(27, 41, TRANSPARENT)
    base.px(5, 41, rc("stone", 0))
    base.px(26, 41, rc("stone", 0))

    # Main heavy carved monolith shaft (x=7..24, y=28..41)
    for y in range(28, 42):
        for x in range(7, 25):
            if x == 7 or x == 24:
                base.px(x, y, rc("stone", 0))
            elif x in (8, 9):
                # Sunlit left bevel
                base.px(x, y, rc("coolwhite", 4 if (y % 4 != 0) else 3))
            elif x in (22, 23):
                # Shaded right bevel
                base.px(x, y, rc("stone", 1 if x == 23 else 2))
            else:
                h_val = hash2d(x, y, 607)
                idx = 3 + (1 if (h_val % 5 == 0) else (-1 if y % 5 == 0 else 0))
                base.px(x, y, rc("stone", idx))

    # Brass corner reinforcement clamps at y=31..32 and y=39..40
    for cy_clamp in (31, 39):
        base.rect(7, cy_clamp, 10, cy_clamp + 1, rc("yellow", 4))
        base.px(7, cy_clamp, rc("cha", 1))
        base.rect(21, cy_clamp, 24, cy_clamp + 1, rc("yellow", 2))
        base.px(24, cy_clamp, rc("cha", 1))

    # Chiseled geometric arcane circuit seal on front face (x=12..19, y=33..39, NO text!)
    base.frame(12, 33, 19, 39, rc("stone", 1))
    # Glowing recessed cyan diamond + vertical conduit channel
    for dx, dy in ((0, -2), (-2, 0), (2, 0), (0, 2), (-1, -1), (1, -1), (-1, 1), (1, 1)):
        base.px(15 + dx, 36 + dy, rc("blue", 4))
    base.rect(15, 35, 16, 37, rc("glass", 6))
    base.vline(15, 32, 34, rc("glass", 5))
    base.vline(16, 38, 40, rc("blue", 3))

    # 3/4 Beveled Pylon Crown & Recessed Mana Emitter Basin (x=6..25, y=26..30, static!)
    fill_stone_top(base, 6, 26, 25, 30, ramp="coolwhite", base=4, slab_w=5, slab_h=3, seed=611)
    base.px(6, 26, TRANSPARENT)
    base.px(25, 26, TRANSPARENT)
    base.px(7, 26, rc("coolwhite", 0))
    base.px(24, 26, rc("coolwhite", 0))
    # Hexagonal mana lens socket inside crown (x=10..21, y=27..29)
    base.rect(10, 27, 21, 29, rc("navy", 1))
    base.rect(11, 27, 20, 28, rc("blue", 4))
    base.hline(13, 18, 27, rc("glass", 6))
    base.hline(12, 19, 28, rc("glass", 5))

    # Creeping woodland moss at foot of boundary stone (y=41..46)
    scatter_moss(base, 5, 41, 12, 45, density=3, seed=613, ramp="moss")
    scatter_moss(base, 20, 42, 26, 45, density=3, seed=617, ramp="moss")
    base.px(6, 44, rc("foliage", 3))
    base.px(7, 45, rc("foliage", 4))
    base.px(25, 44, rc("foliage", 2))

    # 2. Animated Shattering Cyan-Azure Barrier Lattice & Rain (STRICTLY y=2..25)
    shard_anchors = [
        (7.5, 9.0, 1, -1.0, -1.3),
        (23.5, 8.5, 0, 1.1, -1.2),
        (13.0, 6.0, 1, -0.4, -1.5),
        (19.5, 11.5, 0, 0.9, -1.0),
        (10.0, 15.0, 0, -0.8, -0.8),
    ]
    rain_tracks = [
        (5, 3, 4),
        (13, 2, 5),
        (18, 4, 5),
        (26, 3, 4),
        (15, 10, 4),
    ]

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / n_frames)
        pulse = 0.5 + 0.5 * math.sin(phase)

        # Upward-fanning 3/4 barrier dome lattice plane (y=6..25, x=3..28)
        for y in range(6, 26):
            t = (25 - y) / 19.0  # 0 at socket -> 1 at sky top
            half_w = 6.5 + t * 6.5
            xa = max(3, int(round(15.5 - half_w)))
            xb = min(28, int(round(15.5 + half_w)))

            # Wide jagged fracture breach splitting the upper dome open
            breach_cx = 15.5 + 1.4 * math.sin(y * 0.55)
            breach_r = (4.8 + 1.0 * pulse) if y < 15 else max(0.0, (21 - y) * 0.72)

            for x in range(xa, xb + 1):
                dist_b = abs(x - breach_cx)
                if dist_b < breach_r:
                    # Crisp glowing fracture rim along cracked barrier glass
                    if dist_b >= breach_r - 1.1:
                        cv.px(x, y, rc("white", 6) if (y + f) % 3 == 0 else rc("glass", 6))
                    continue

                # Outer left/right boundary rib of projected barrier section
                if x == xa or x == xb:
                    cv.px(x, y, rc("navy", 2) if y < 12 else rc("blue", 4))
                    continue

                # Clean 8px-spaced diagonal diamond barrier ribs in rich azure & cyan
                d1 = (x + y) % 8 == 0
                d2 = (x - y) % 8 == 0
                if d1 and d2:
                    cv.px(x, y, rc("white", 6))
                elif d1 or d2:
                    cv.px(x, y, rc("glass", 5) if y > 14 else rc("blue", 4))
                elif y >= 19 and ((x + y) % 3 == 0):
                    # Translucent azure aura rising from emitter basin
                    cv.px(x, y, rc("blue", 3 if y >= 22 else 2))

        # Distinct faceted polygonal mana-glass shards tumbling out of the breach (y=2..22)
        for s_i, (sx0, sy0, shape_kind, vx, vy) in enumerate(shard_anchors):
            cyc = ((f / n_frames) + s_i * 0.2) % 1.0
            sx = int(round(sx0 + vx * cyc * 3.8))
            sy = int(round(sy0 + vy * cyc * 4.0))
            if sy < 3 or sy > 22 or sx < 4 or sx > 27 or cyc >= 0.85:
                continue
            spin = (f + s_i) % 4
            # Dark facet contour + azure body + cyan/white specular bevel
            cv.rect(sx - 1, sy - 1, sx + 1, sy + 1, rc("blue", 3))
            cv.px(sx + 1, sy + 1, rc("navy", 1))
            cv.px(sx - 1, sy + 1, rc("navy", 2))
            cv.px(sx - 1, sy - 1, rc("white", 6))
            cv.px(sx, sy - 1, rc("glass", 6))
            cv.px(sx - 1, sy, rc("glass", 5))
            if shape_kind == 1 and sy - 2 >= 2:
                cv.px(sx + (1 if spin % 2 == 0 else 0), sy - 2, rc("glass", 6))

        # Clean diagonal falling rain streaks pouring down through the open breach (y=2..25)
        for r_i, (rx0, ry0, r_len) in enumerate(rain_tracks):
            prog = ((f + r_i * 2) % n_frames) / n_frames
            ry_head = int(round(ry0 + prog * 18.0))
            rx_head = rx0 + int(round(prog * 2.5))
            for seg in range(r_len):
                py = ry_head - seg
                px_x = rx_head - (seg // 2)
                if 2 <= py <= 25 and 3 <= px_x <= 28:
                    cv.px(
                        px_x,
                        py,
                        rc("white", 6) if seg == 0 else (rc("glass", 5) if seg == 1 else rc("blue", 4)),
                    )

        # Emitter flare & rain splash droplets just above pylon socket (y=24..25)
        splash_x = 12 + ((f * 3) % 8)
        cv.px(splash_x, 25, rc("white", 6))
        cv.px(splash_x - 1, 24, rc("glass", 5))
        cv.px(splash_x + 1, 24, rc("glass", 6))

        frames.append(cv)

    _assert_static_cells(
        "bd-v6-barrier-rain-dome-pylon",
        frames,
        {(0, 0), (1, 0), (0, 1), (1, 1)},
    )
    return frames


# ==============================================================================
# 3. bd-v6-meteor-bird-roost-spring (3x2 tiles = 48x32px, 12 frames)
#    Woodland rock spring; crimson-and-cream spirit bird at (x=18..25, y=8..15)
#    dipping beak & sending concentric mana ripples across (x=16..31, y=14..26).
# ==============================================================================


def _draw_spirit_bird(cv: Canvas, dip_level: int) -> None:
    """Tiny plump crimson-and-cream supersonic spirit bird inside x=17..26, y=7..15.
    `dip_level`: 0 = upright alert, 1 = mid-tilt, 2 = beak dipping into spring water.
    """
    # Slender orange legs gripping the center mossy perch stone (x=20..22, y=13..14)
    cv.px(20, 14, rc("orange", 2))
    cv.px(22, 14, rc("orange", 3))

    if dip_level == 0:
        # Upright plump posture (x=18..25, y=7..13)
        # Swept-back supersonic tail & twin crest plumes
        cv.px(17, 10, rc("maple", 2))
        cv.px(18, 10, rc("red", 4))
        cv.px(18, 11, rc("maple", 1))
        cv.px(20, 7, rc("red", 5))
        cv.px(21, 7, rc("yellow", 4))  # golden crest tip

        # Plump crimson body & folded wing
        cv.rect(19, 9, 23, 13, rc("red", 4))
        cv.hline(20, 23, 8, rc("red", 5))
        cv.px(19, 8, rc("maple", 2))
        cv.px(18, 12, rc("maple", 1))
        cv.hline(19, 23, 13, rc("maple", 1))
        # Wing feather highlight
        cv.px(20, 10, rc("red", 5))
        cv.px(21, 11, rc("red", 3))
        cv.px(20, 12, rc("maple", 2))

        # Fluffy warm cream throat & round belly
        cv.rect(22, 10, 24, 12, rc("cream", 5))
        cv.px(23, 11, rc("cream", 6))
        cv.px(24, 9, rc("red", 4))

        # Crisp dark eye + tiny yellow beak
        cv.px(23, 9, rc("ink", 0))
        cv.px(25, 10, rc("yellow", 4))

    elif dip_level == 1:
        # Tilting forward toward water (x=17..25, y=8..13)
        cv.px(17, 8, rc("red", 4))
        cv.px(18, 9, rc("red", 5))
        cv.px(18, 10, rc("maple", 2))
        # Crest swept back horizontally
        cv.px(21, 8, rc("yellow", 4))
        cv.px(22, 8, rc("red", 5))

        cv.rect(19, 9, 24, 13, rc("red", 4))
        cv.hline(19, 22, 13, rc("maple", 1))
        cv.px(20, 10, rc("red", 5))
        cv.px(21, 11, rc("red", 3))

        # Cream breast tilted right-down
        cv.rect(22, 11, 24, 12, rc("cream", 5))
        cv.px(23, 11, rc("cream", 6))
        cv.px(24, 10, rc("ink", 0))
        cv.px(25, 12, rc("yellow", 4))

    else:
        # Drinking pose — tail flicked high, head & beak dipped to (25, 14)
        cv.px(17, 7, rc("red", 4))
        cv.px(18, 8, rc("red", 5))
        cv.px(18, 9, rc("maple", 2))

        cv.rect(19, 9, 23, 13, rc("red", 4))
        cv.px(20, 9, rc("red", 5))
        cv.px(21, 10, rc("red", 5))
        cv.hline(19, 22, 13, rc("maple", 1))

        # Lowered head & cream throat at x=22..25, y=10..13
        cv.px(22, 9, rc("yellow", 4))  # crest tip
        cv.rect(23, 10, 24, 12, rc("red", 4))
        cv.rect(22, 11, 23, 13, rc("cream", 5))
        cv.px(23, 12, rc("cream", 6))
        cv.px(24, 11, rc("ink", 0))
        # Beak touching spring surface!
        cv.px(25, 13, rc("yellow", 4))
        cv.px(25, 14, rc("yellow", 5))


def build_meteor_bird_roost_spring() -> list[Canvas]:
    """Quiet woodland mana-infused rock spring + drinking spirit bird (3x2, 12f)."""
    w, h, n_frames = 48, 32, 12
    base = Canvas(w, h)

    # 1. Grounded Contact Shadow under outer mossy boulders
    draw_ground_shadow(base, 24, 26.5, 21.0, 4.2, outer=rc("pavement", 1), inner=rc("ink", 0))

    # 2. Outer Ring of Natural 3/4 Woodland Boulders & Mossy Banks
    # Shaded dark slate rock & fern overhang behind center perch so crimson bird pops!
    rock_masses = [
        (9, 12, 7.2, 5.8, 4),
        (16, 9, 5.5, 4.2, 2),
        (28, 9, 6.4, 4.4, 2),
        (38, 13, 7.5, 6.0, 3),
        (8, 21, 6.5, 5.2, 3),
        (39, 21, 6.8, 5.2, 3),
        (16, 26, 6.5, 3.4, 4),
        (25, 27, 6.8, 3.2, 4),
        (33, 26, 6.2, 3.3, 3),
    ]
    for rcx, rcy, rrx, rry, base_tone in rock_masses:
        for y in range(int(rcy - rry - 1), int(rcy + rry + 2)):
            for x in range(int(rcx - rrx - 1), int(rcx + rrx + 2)):
                d = ((x - rcx) / rrx) ** 2 + ((y - rcy) / rry) ** 2
                if d > 1.0:
                    continue
                if d > 0.78:
                    base.px(x, y, rc("stone", 0 if (y > rcy or x > rcx) else 1))
                else:
                    light = -(x - rcx) * 0.55 - (y - rcy) * 0.85
                    jitter = (hash2d(x, y, 701) % 3) - 1
                    step_l = 1 if (base_tone <= 2 and light > 1.2) else (2 if light > 1.8 else (1 if light > 0.2 else (-1 if light < -1.6 else 0)))
                    base.px(x, y, rc("stone", max(1, min(6, base_tone + step_l + (jitter if light < 1.5 else 0)))))

    # Lush woodland fern/foliage clusters on rock banks + dark mossy backdrop behind bird
    draw_foliage_cluster(base, 8, 7, 5, ramp="foliage", seed=709)
    draw_foliage_cluster(base, 27, 7, 4, ramp="foliage", seed=711)
    draw_foliage_cluster(base, 40, 8, 4, ramp="foliage", seed=713)
    draw_foliage_cluster(base, 5, 17, 3, ramp="foliage", seed=719)
    draw_foliage_cluster(base, 43, 17, 3, ramp="foliage", seed=723)

    # Creeping moss across damp rock rims
    scatter_moss(base, 3, 6, 15, 26, density=3, seed=727, ramp="moss")
    scatter_moss(base, 33, 7, 45, 26, density=3, seed=731, ramp="moss")
    scatter_moss(base, 12, 24, 36, 29, density=4, seed=733, ramp="moss")

    # Tiny woodland star-flowers on outer left & right banks (static!)
    for fx, fy in ((6, 15), (10, 24), (39, 15), (41, 23)):
        base.px(fx, fy, rc("white", 6))
        base.px(fx + 1, fy, rc("blue", 4))
        base.px(fx, fy + 1, rc("yellow", 4))

    # 3. Crystal-Clear Mana-Infused Spring Pool Basin (x=9..38, y=12..25)
    water_mask: set[tuple[int, int]] = set()
    for y in range(12, 26):
        for x in range(9, 39):
            d = ((x - 24.0) / 15.2) ** 2 + ((y - 19.0) / 6.8) ** 2
            wobble = 0.08 * math.sin(x * 0.55 + y * 0.4)
            if d + wobble <= 1.0:
                water_mask.add((x, y))

    for x, y in water_mask:
        # Shaded back rock lip overhang along top of pool
        if (x, y - 1) not in water_mask:
            base.px(x, y, rc("teal", 0))
            base.px(x, y - 1, rc("stone", 1))
        elif (x, y - 2) not in water_mask:
            base.px(x, y, rc("teal", 2))
        elif (x, y + 1) not in water_mask:
            base.px(x, y, rc("teal", 3))
            base.px(x, y + 1, rc("stone", 5 if x < 26 else 4))
        else:
            # Luminous clear mana gradient + subtle submerged river pebbles
            depth_d = ((x - 24.5) / 11.0) ** 2 + ((y - 19.5) / 4.8) ** 2
            h_w = hash2d(x, y, 739)
            if h_w % 23 == 0:
                base.px(x, y, rc("teal", 2))  # submerged pebble
            elif depth_d < 0.42:
                base.px(x, y, rc("glass", 4 if (x + y) % 3 else 5))
            elif depth_d < 0.78:
                base.px(x, y, rc("teal", 4 if (h_w % 4 == 0) else 3))
            else:
                base.px(x, y, rc("teal", 2))

    # Static trickling rock spout on left bank feeding pool (x=10..13, y=10..14 — static!)
    base.vline(11, 10, 13, rc("glass", 5))
    base.vline(12, 11, 14, rc("white", 6))
    base.px(11, 14, rc("glass", 6))
    base.px(13, 14, rc("teal", 5))

    # 4. Center Mossy Perch Stone at (x=17..24, y=11..16) inside center column!
    for y in range(11, 17):
        for x in range(17, 25):
            d = ((x - 20.5) / 4.2) ** 2 + ((y - 14.0) / 2.9) ** 2
            if d > 1.0:
                continue
            water_mask.discard((x, y))
            if d > 0.72:
                base.px(x, y, rc("stone", 1 if y < 15 else 0))
            elif y <= 13:
                base.px(x, y, rc("moss", 4 if (x + y) % 2 == 0 else 3))
            else:
                base.px(x, y, rc("stone", 5 if x < 21 else 3))

    # 5. Frame loop — Spirit bird & concentric ripples STRICTLY inside x=16..31!
    dip_schedule = [0, 0, 0, 1, 2, 2, 2, 2, 1, 1, 0, 0]
    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()

        # Two staggered concentric mana ripple waves originating at beak touch (cx=25.0, cy=15.5)
        for wave_offset in (0, 6):
            age = (f - 4 + wave_offset) % n_frames
            if age < 9:
                prog = (age + 0.5) / 9.0
                rx = 1.4 + prog * 6.8
                ry = 0.8 + prog * 3.4
                c_rip = rc("white", 6) if age < 3 else (rc("glass", 6) if age < 6 else rc("teal", 5))
                for y in range(14, 26):
                    for x in range(16, 32):
                        if (x, y) not in water_mask:
                            continue
                        nd = math.sqrt(((x - 25.0) / rx) ** 2 + ((y - 16.5) / ry) ** 2)
                        if abs(nd - 1.0) <= 0.16 and ((x + y + age) % 2 == 0 or age < 4):
                            cv.px(x, y, c_rip)

        # Draw perched spirit bird on top of perch stone & water edge
        _draw_spirit_bird(cv, dip_schedule[f])

        # Tiny water-drop glint as bird drinks / lifts beak (frames 5..7)
        if f == 5:
            cv.px(26, 15, rc("white", 6))
        elif f == 6:
            cv.px(26, 14, rc("white", 6))
            cv.px(27, 16, rc("glass", 6))
        elif f == 7:
            cv.px(25, 13, rc("glass", 6))

        # Subtle floating mana mote over center pool (inside x=16..31)
        mote_y = 19 - ((f + 2) % 6)
        mote_x = 28 if (f % 4 < 2) else 29
        if (mote_x, mote_y) in water_mask or mote_y >= 13:
            cv.px(mote_x, mote_y, rc("glass", 6 if f % 2 == 0 else 5))

        frames.append(cv)

    _assert_static_cells("bd-v6-meteor-bird-roost-spring", frames, {(1, 0), (1, 1)})
    return frames


# ==============================================================================
# 4. bd-v6-broken-staff-repair-bench (2x2 tiles = 32x32px, 8 frames)
#    Wandmaker's workbench + tool rack + magnifying lens; shattered mage staff
#    in brass cradles fused by glowing golden-cyan mana threads (y <= 15).
# ==============================================================================


def build_broken_staff_repair_bench() -> list[Canvas]:
    """Old wandmaker's repair workbench fusing a shattered staff (2x2, 8f)."""
    w, h, n_frames = 32, 32, 8
    base = Canvas(w, h)

    # 1. Grounded Contact Shadow & Wood Shavings on Floor (y=27..30)
    draw_ground_shadow(base, 16, 28.8, 13.8, 2.4, outer=rc("pavement", 1), inner=rc("ink", 0))

    # 2. Trestle Legs & Lower Stretcher Shelf (y=20..29, static!)
    # Left & right sturdy legs
    for lx in (4, 25):
        base.rect(lx, 20, lx + 2, 29, rc("wood", 2))
        base.vline(lx, 20, 29, rc("wood", 4 if lx < 16 else 3))
        base.vline(lx + 2, 20, 29, rc("wood", 0))
        base.hline(lx, lx + 2, 29, rc("wood", 0))

    # Lower stretcher shelf (x=7..24, y=25..27) + spare wand blanks & brass wire spool
    fill_wood_planks(base, 7, 25, 24, 27, ramp="wood", base=3, plank_size=3, seed=801)
    # Spare cedar wand rods on shelf
    base.hline(9, 16, 24, rc("cedar", 5))
    base.hline(10, 17, 25, rc("cedar", 3))
    # Brass wire spool on right of shelf
    base.rect(20, 23, 22, 25, rc("yellow", 4))
    base.hline(20, 22, 23, rc("yellow", 5))
    # Curled wood shavings on floor
    base.px(9, 29, rc("cream", 5))
    base.px(10, 29, rc("cedar", 5))
    base.px(22, 29, rc("cream", 4))

    # 3. Front Apron & Twin Tool Drawers (x=3..28, y=17..21, static!)
    base.rect(3, 17, 28, 21, rc("wood", 2))
    base.frame(3, 17, 28, 21, rc("wood", 0))
    for dx0, dx1 in ((5, 14), (17, 26)):
        base.rect(dx0, 18, dx1, 20, rc("cedar", 3))
        base.hline(dx0, dx1, 18, rc("cedar", 4))
        # Brass drawer pull
        mid_x = (dx0 + dx1) // 2
        base.hline(mid_x, mid_x + 1, 19, rc("yellow", 4))

    # 4. Broad 3/4 Cedar/Oak Workbench Tabletop (x=2..29, y=10..17, static below y=16!)
    fill_wood_planks(base, 2, 10, 29, 16, ramp="cedar", base=4, plank_size=3, seed=809)
    # Dark indigo-slate craftsman leather work-mat (x=5..26, y=11..15) for high staff contrast
    base.rect(5, 11, 26, 15, rc("asphalt", 1))
    base.frame(5, 11, 26, 15, rc("wood", 1))
    base.hline(6, 25, 11, rc("asphalt", 2))
    base.hline(3, 28, 16, rc("cedar", 6))  # crisp front sunlit bevel lip
    base.hline(2, 29, 17, rc("wood", 1))
    base.vline(2, 10, 17, rc("wood", 0))
    base.vline(29, 10, 17, rc("wood", 0))

    # 5. Back Raised Craftsman Tool Rack (x=3..28, y=2..10)
    base.rect(3, 2, 28, 10, rc("darkwood", 2))
    base.frame(3, 2, 28, 10, rc("wood", 0))
    base.hline(4, 27, 3, rc("darkwood", 4))

    # Mounted chisels & gouges on left rack (x=5..10, y=4..8)
    for cx_t, blade_len in ((5, 3), (7, 4), (9, 3)):
        base.vline(cx_t, 4, 5, rc("cedar", 5))
        base.vline(cx_t, 6, 5 + blade_len, rc("steel", 5))
    # Amber resin bottle at x=11..12, y=6..9
    base.rect(11, 7, 12, 9, rc("orange", 4))
    base.px(11, 7, rc("yellow", 5))
    base.px(11, 6, rc("wood", 4))

    # Right rack tools: brass mallet (x=22..24) + azure mana oil vial (x=25..26)
    base.rect(22, 4, 24, 5, rc("yellow", 4))
    base.vline(23, 6, 8, rc("cedar", 4))
    base.rect(25, 7, 26, 9, rc("blue", 4))
    base.px(25, 7, rc("glass", 6))
    base.px(26, 6, rc("cream", 5))

    # Articulated Brass Arm & Magnifying Glass Lens angled over center break (x=14..20, y=3..8)
    base.line(20, 4, 18, 5, rc("yellow", 3))
    base.ring_ellipse(16.0, 6.0, 2.8, 2.4, 1.0, rc("yellow", 4))
    base.ellipse(16.0, 6.0, 1.8, 1.4, rc("glass", 4))
    base.px(15, 5, rc("white", 6))
    base.px(16, 6, rc("glass", 6))

    # 6. Twin Brass V-Cradles + Shattered Mage Staff Halves on Tabletop (y=10..15)
    for cr_x in (8, 23):
        base.vline(cr_x, 12, 15, rc("yellow", 3))
        base.px(cr_x - 1, 11, rc("yellow", 5))
        base.px(cr_x + 1, 11, rc("yellow", 4))
        base.hline(cr_x - 1, cr_x + 1, 15, rc("cha", 1))

    # Left staff half (x=4..13, y=10..14): golden crescent head + crimson focus gem + splintered shaft
    base.rect(4, 11, 6, 13, rc("red", 4))
    base.px(5, 11, rc("pink", 5))
    base.px(4, 10, rc("yellow", 5))
    base.px(5, 10, rc("yellow", 4))
    base.px(4, 14, rc("yellow", 3))
    base.px(5, 14, rc("yellow", 4))
    base.hline(7, 12, 11, rc("wood", 5))
    base.hline(7, 13, 12, rc("wood", 3))
    base.hline(7, 11, 13, rc("darkwood", 1))
    # Pale jagged wood splinters on left break
    base.px(13, 11, rc("cedar", 6))
    base.px(12, 13, rc("cedar", 5))

    # Right staff half (x=19..28, y=11..13): jagged splintered shaft + brass butt cap
    base.hline(20, 26, 11, rc("wood", 5))
    base.hline(19, 26, 12, rc("wood", 3))
    base.hline(20, 26, 13, rc("darkwood", 1))
    base.px(19, 11, rc("cedar", 6))
    base.px(20, 13, rc("cedar", 5))
    base.rect(27, 11, 28, 13, rc("yellow", 4))
    base.px(27, 11, rc("yellow", 5))

    # 7. Frame loop — Pulsing Golden-Cyan Mana Threads fusing splinters (STRICTLY y <= 15!)
    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / n_frames)

        # Warm ambient glow on tabletop directly beneath fracture (y=14..15, never y>=16!)
        glow_c = rc("glass", 5) if f % 2 == 0 else rc("yellow", 4)
        cv.hline(14, 18, 14, glow_c)
        if f in (1, 2, 5, 6):
            cv.px(15, 15, rc("yellow", 5))
            cv.px(17, 15, rc("glass", 5))

        # Weaving golden & cyan mana filaments stitching x=13..19 across y=10..13
        for x in range(13, 20):
            wave_a = int(round(11.8 + 1.1 * math.sin(phase + (x - 13) * 0.95)))
            wave_b = int(round(11.8 - 1.1 * math.sin(phase + (x - 13) * 0.95)))
            ya = max(10, min(14, wave_a))
            yb = max(10, min(14, wave_b))
            cv.px(x, ya, rc("yellow", 5 if (x + f) % 2 == 0 else 4))
            cv.px(x, yb, rc("glass", 6 if (x + f) % 2 == 1 else 5))

        # Suspended wood splinter being pulled smoothly into alignment at (15..16, 12)
        splinter_y = 12 if f in (2, 3, 6, 7) else (11 if f < 2 else 13)
        cv.px(16, splinter_y, rc("cedar", 6))
        cv.px(15, 12, rc("white", 6))  # hot fusion core

        # Magnified refraction glint inside lens (y=5..7) + tiny starlight sparks (y=8..10)
        if f % 2 == 0:
            cv.px(16, 6, rc("white", 6))
            cv.px(17, 6, rc("yellow", 5))
        spark_positions = [
            (14, 9),
            (18, 9),
            (16, 9),
            (13, 10),
            (19, 10),
            (15, 9),
            (17, 9),
            (16, 8),
        ]
        sx, sy = spark_positions[f]
        draw_sparkle(
            cv,
            sx,
            sy,
            2 if f % 4 in (1, 3) else 1,
            core=rc("white", 6),
            arm=rc("yellow", 4) if f % 2 == 0 else rc("glass", 5),
        )

        frames.append(cv)

    _assert_static_cells("bd-v6-broken-staff-repair-bench", frames, {(0, 0), (1, 0)})
    return frames


# ==============================================================================
# 5. bd-v6-grimoire-peddler-cart (3x2 tiles = 48x32px, 8 frames)
#    Folk-grimoire peddler's pushcart + green patched awning + quirky spellbooks
#    + magic flowerpot & fluttering ribbon bookmarks in center cell (x=16..31).
# ==============================================================================


def _draw_spoked_wheel(cv: Canvas, cx: int, cy: int, r: int, *, dark_back: bool = False) -> None:
    """Crisp pixel-art spoked wooden cartwheel with iron tire rim."""
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            d = math.sqrt((x - cx) ** 2 + (y - cy) ** 2)
            if d > r + 0.45:
                continue
            if d >= r - 0.65:
                cv.px(x, y, rc("steel", 1 if dark_back else (3 if y < cy else 1)))
            elif d >= r - 1.55:
                cv.px(x, y, rc("darkwood" if dark_back else "wood", 2 if dark_back else 4))
            elif d <= 1.2:
                cv.px(x, y, rc("yellow", 2 if dark_back else 4))
            elif abs(x - cx) == 0 or abs(y - cy) == 0 or abs(abs(x - cx) - abs(y - cy)) <= 0:
                cv.px(x, y, rc("darkwood" if dark_back else "wood", 1 if dark_back else 3))


def build_grimoire_peddler_cart() -> list[Canvas]:
    """Wandering folk-grimoire peddler's two-wheeled pushcart (3x2, 8f)."""
    w, h, n_frames = 48, 32, 8
    base = Canvas(w, h)

    # 1. Grounded Contact Shadow
    draw_ground_shadow(base, 24, 28.2, 19.5, 2.8, outer=rc("pavement", 1), inner=rc("ink", 0))

    # Far-side rear cartwheel peeking under left-center bed (x=9..15, y=22..29, static!)
    _draw_spoked_wheel(base, 12, 25, 4, dark_back=True)

    # Angled wooden prop leg supporting parked cart on right (x=35..38, y=22..29)
    base.line(35, 22, 37, 29, rc("wood", 3))
    base.line(36, 22, 38, 29, rc("wood", 1))
    base.px(37, 29, rc("steel", 2))

    # 2. Wooden Pushcart Bed & Planked Sideboards (x=5..38, y=15..23)
    # Recessed interior tray depth
    base.rect(6, 13, 37, 17, rc("darkwood", 1))
    # Sideboard planks (y=17..23)
    fill_wood_planks(base, 5, 17, 38, 23, ramp="cedar", base=4, plank_size=3, seed=901)
    base.hline(5, 38, 17, rc("cedar", 6))  # bright top rail
    base.hline(5, 38, 23, rc("wood", 0))
    # Wrought-iron corner brackets & bolts
    for bx in (5, 37):
        base.rect(bx, 17, bx + 1, 23, rc("steel", 2))
        base.px(bx, 18, rc("steel", 5))
        base.px(bx, 21, rc("steel", 4))

    # Twin wooden push handles extending right (x=38..45, y=16..20)
    base.line(38, 17, 44, 15, rc("wood", 3))
    base.line(38, 19, 45, 18, rc("cedar", 5))
    base.line(38, 20, 45, 19, rc("wood", 1))
    base.px(45, 18, rc("yellow", 4))  # brass handle cap

    # 3. Overflowing Folk-Grimoires, Scrolls & Odd Trinkets inside Cart (y=10..17)
    # Left cell (x=7..15, static!): wooden scroll tub + rolled parchments + thick tomes
    base.rect(7, 13, 11, 16, rc("wood", 3))
    base.hline(7, 11, 14, rc("steel", 3))
    for sx, sy in ((8, 10), (10, 9), (9, 11)):
        base.rect(sx, sy, sx + 1, 13, rc("cream", 5))
        base.px(sx, sy, rc("cream", 6))
        base.px(sx, sy + 2, rc("red", 4))  # red cord tie
    # Stacked emerald & crimson grimoires at x=12..15
    base.rect(12, 13, 15, 16, rc("green", 3))
    base.hline(12, 15, 13, rc("green", 5))
    base.rect(12, 11, 15, 12, rc("maple", 4))
    base.hline(13, 15, 12, rc("cream", 5))

    # Right cell (x=32..37, static!): navy spellbooks + brass tea-warming curio kettle
    base.rect(32, 13, 35, 16, rc("navy", 3))
    base.hline(32, 35, 13, rc("blue", 4))
    base.hline(32, 34, 15, rc("yellow", 4))
    # Brass curio kettle / trinket at x=34..37, y=11..15
    base.disc(35.5, 13.5, 2.0, rc("yellow", 4))
    base.px(35, 12, rc("yellow", 5))
    base.px(35, 11, rc("white", 6))
    base.px(37, 13, rc("cha", 2))

    # Center cell cargo (x=16..31): quirky colorful spellbook stacks + terracotta flowerpot
    # Stacked spellbooks on left-center (x=16..24, y=11..16) with crisp cover contours
    base.rect(16, 14, 23, 16, rc("navy", 2))
    base.hline(17, 22, 15, rc("cream", 6))
    base.hline(16, 23, 14, rc("blue", 4))
    base.rect(17, 11, 23, 13, rc("maple", 2))
    base.rect(18, 11, 20, 13, rc("cream", 6))
    base.rect(21, 11, 22, 13, rc("cream", 5))
    base.vline(20, 11, 13, rc("cream", 2))
    base.px(19, 12, rc("blue", 4))  # miniature arcane dot (no letters!)
    base.px(21, 12, rc("yellow", 4))

    # Terracotta flowerpot on right-center (x=25..29, y=13..16)
    base.rect(25, 13, 29, 14, rc("brick", 5))
    base.rect(26, 15, 28, 16, rc("brick", 3))
    base.px(25, 13, rc("brick", 6))
    # Leafy green stem rising from pot (y=11..13)
    base.px(27, 12, rc("foliage", 4))
    base.px(26, 11, rc("foliage", 5))
    base.px(28, 11, rc("foliage", 3))

    # 4. Awning Corner Posts & Green Patched 3/4 Cloth Canopy (x=4..39, y=2..11)
    for px_post in (6, 37):
        base.vline(px_post, 9, 17, rc("wood", 2))
        base.vline(px_post + 1, 9, 17, rc("wood", 0))

    # Slanted 3/4 green cloth roof (y=2..9, x=4..39)
    for y in range(2, 10):
        dy = y - 2
        xa = 7 - (dy // 3)
        xb = 38 + (dy // 4)
        for x in range(xa, xb + 1):
            if x == xa or x == xb or y == 2:
                base.px(x, y, rc("foliage", 0))
            elif y <= 4:
                base.px(x, y, rc("foliage", 5 if (x + y) % 4 != 0 else 6))
            elif y <= 7:
                base.px(x, y, rc("foliage", 4 if (x % 6 != 0) else 3))
            else:
                base.px(x, y, rc("foliage", 3 if x < 26 else 2))

    # Sewn tan/straw patch on upper-left of cloth awning (x=10..15, y=4..7, static!)
    base.rect(10, 4, 15, 7, rc("straw", 4))
    base.hline(10, 15, 4, rc("straw", 5))
    base.frame(10, 4, 15, 7, rc("straw", 1))
    for sx in (10, 12, 14):
        base.px(sx, 4, rc("wood", 2))
        base.px(sx + 1, 7, rc("wood", 2))

    # Scalloped front valance along y=9..10
    for x in range(4, 40):
        scallop = (x % 4) in (1, 2)
        base.px(x, 9, rc("foliage", 4 if scallop else 2))
        if scallop:
            base.px(x, 10, rc("foliage", 2))
            base.px(x, 11, rc("foliage", 0))
        else:
            base.px(x, 10, rc("foliage", 0))

    # Small hanging brass lantern on right post (x=38..40, y=10..13, static!)
    base.rect(38, 11, 39, 13, rc("yellow", 4))
    base.px(38, 12, rc("white", 6))
    base.px(38, 10, rc("cha", 1))

    # 5. Foreground Spoked Wooden Cartwheel at (cx=21, cy=25, r=5, y=20..30)
    _draw_spoked_wheel(base, 21, 25, 5, dark_back=False)

    # 6. Frame loop — Fluttering Ribbon Bookmarks & Blooming Magic Flower in x=16..31!
    ribbon_sway = [-1, 0, 1, 2, 1, 0, -1, -1]
    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        sway = ribbon_sway[f]

        # Blooming pink-and-white magic flower atop flowerpot (x=25..30, y=8..11)
        fl_x = 27 + (1 if sway > 0 else 0)
        fl_y = 9
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            cv.px(fl_x + dx, fl_y + dy, rc("pink", 4 if dy <= 0 else 3))
        cv.px(fl_x - 1, fl_y - 1, rc("pink", 5))
        cv.px(fl_x + 1, fl_y - 1, rc("white", 6))
        cv.px(fl_x, fl_y, rc("white", 6) if f % 2 == 0 else rc("yellow", 5))

        # Tiny floating blossom sparkle strictly inside x=24..31, y=6..10
        if f in (1, 2, 5, 6):
            sp_x = 25 if f < 4 else 30
            sp_y = 7 if f % 2 == 1 else 8
            cv.px(sp_x, sp_y, rc("white", 6) if f in (1, 5) else rc("pink", 5))

        # Twin fluttering ribbon bookmarks hanging over front rail (x=17..26, y=15..19, above wheel y=20!)
        # Crimson ribbon bookmark (anchored at x=19, y=15)
        for ry_i in range(4):
            rx = 19 + int(round(sway * (ry_i + 1) * 0.45))
            rx = max(17, min(29, rx))
            ry = 15 + ry_i
            if ry >= 17:
                cv.px(rx + 1, ry, rc("wood", 1))  # crisp drop shadow on cedar rail
            cv.px(rx, ry, rc("red", 5 if ry_i < 2 else 4))
            if ry_i == 3:
                cv.px(max(16, rx - 1), ry, rc("red", 3))  # swallowtail tip

        # Golden ribbon bookmark (anchored at x=23, y=15)
        for ry_i in range(4):
            rx2 = 23 + int(round((sway + (1 if f % 2 else 0)) * (ry_i + 1) * 0.4))
            rx2 = max(17, min(30, rx2))
            ry2 = 15 + ry_i
            if ry2 >= 17:
                cv.px(min(31, rx2 + 1), ry2, rc("wood", 1))
            cv.px(rx2, ry2, rc("yellow", 5 if ry_i < 2 else 4))
            if ry_i == 3:
                cv.px(max(16, rx2 - 1), ry2, rc("yellow", 3))

        frames.append(cv)

    _assert_static_cells("bd-v6-grimoire-peddler-cart", frames, {(1, 0), (1, 1)})
    return frames


# ==============================================================================
# 6. bd-v6-first-class-scroll-podium (2x2 tiles = 32x32px, 12 frames)
#    Stepped white-marble & gold-inlaid pedestal (y=16..30, 100% static);
#    unrolled ancient parchment scroll + twin gold ribbons levitating in y=1..15.
# ==============================================================================


def _draw_levitating_scroll(cv: Canvas, top_y: int, ribbon_sway: int, shimmer: int) -> None:
    """Unrolled ancient parchment privilege scroll with golden rollers & twin seal ribbons.
    Guaranteed strictly inside y=1..15 so pedestal at y=16..31 stays 100% static!
    """
    # Top golden-and-cedar cylindrical scroll roller (y = top_y .. top_y+1, x=7..24)
    cv.hline(8, 23, top_y, rc("cedar", 5))
    cv.hline(8, 23, top_y + 1, rc("wood", 3))
    # Gleaming gold end finials on top roller
    cv.rect(6, top_y, 7, top_y + 1, rc("yellow", 5))
    cv.rect(24, top_y, 25, top_y + 1, rc("yellow", 4))
    cv.px(6, top_y, rc("white", 6))

    # Unrolled parchment body (7px tall: top_y+2 .. top_y+8, x=9..22)
    for dy in range(7):
        py = top_y + 2 + dy
        # Subtle inward waist curve of suspended parchment
        inset = 1 if dy in (3, 4) else 0
        xa, xb = 9 + inset, 22 - inset
        for x in range(xa, xb + 1):
            if x == xa or x == xb:
                cv.px(x, y=py, c=rc("cream", 1))
            elif dy == 0 or x <= xa + 2:
                cv.px(x, py, rc("cream", 6))
            elif dy >= 5 or x >= xb - 2:
                cv.px(x, py, rc("cream", 4))
            else:
                cv.px(x, py, rc("cream", 5))

    # Purely geometric golden & azure arcane privilege sigil (ZERO text/lines!)
    scx, scy = 15, top_y + 5
    # Outer golden diamond ring
    for dx, dy in ((0, -2), (0, 2), (-3, 0), (4, 0), (-2, -1), (3, -1), (-2, 1), (3, 1)):
        cv.px(scx + dx, scy + dy, rc("yellow", 4 if shimmer == 0 else 5))
    # Luminous azure-white sigil core
    cv.rect(scx, scy - 1, scx + 1, scy + 1, rc("blue", 4))
    cv.px(scx, scy, rc("white", 6) if shimmer else rc("glass", 6))
    cv.px(scx + 1, scy, rc("glass", 5))

    # Bottom golden-and-cedar scroll roller (y = top_y+9 .. top_y+10, x=7..24)
    by = top_y + 9
    cv.hline(8, 23, by, rc("cedar", 4))
    cv.hline(8, 23, by + 1, rc("wood", 2))
    cv.rect(6, by, 7, by + 1, rc("yellow", 4))
    cv.rect(24, by, 25, by + 1, rc("yellow", 3))
    cv.px(7, by, rc("yellow", 5))

    # Crimson & gold wax seal medallion at center of lower roller
    cv.rect(15, by, 16, by + 1, rc("red", 4))
    cv.px(15, by, rc("red", 5))

    # Twin flowing gold seal ribbons trailing from center wax seal down to at most y=15!
    for step_r in range(1, 4):
        ry = by + 1 + step_r
        if ry > 15:
            break
        shift = ribbon_sway if step_r >= 2 else 0
        lx = 15 - step_r + shift
        rx = 16 + step_r + shift
        cv.px(lx, ry, rc("yellow", 5 if step_r == 1 else 4))
        cv.px(rx, ry, rc("yellow", 4 if step_r == 1 else 3))


def build_first_class_scroll_podium() -> list[Canvas]:
    """First-Class Privilege Ceremonial Podium & Levitating Scroll (2x2, 12f)."""
    w, h, n_frames = 32, 32, 12
    base = Canvas(w, h)

    # 1. Static Ceremonial White-Marble & Gold Pedestal (STRICTLY y=16..30!)
    draw_ground_shadow(base, 16, 29.0, 12.2, 2.2, outer=rc("pavement", 1), inner=rc("ink", 0))

    # Broad stepped marble base plinth (x=4..27, y=26..29)
    fill_stone_top(base, 4, 26, 27, 29, ramp="white", base=5, slab_w=6, slab_h=3, seed=951)
    base.hline(5, 26, 26, rc("yellow", 4))  # gold base trim inlay
    base.hline(4, 27, 29, rc("coolwhite", 0))
    base.px(4, 26, TRANSPARENT)
    base.px(27, 26, TRANSPARENT)
    base.px(5, 26, rc("coolwhite", 0))
    base.px(26, 26, rc("coolwhite", 0))

    # Sculpted marble podium body (x=6..25, y=19..26)
    for y in range(19, 26):
        for x in range(6, 26):
            if x == 6 or x == 25:
                base.px(x, y, rc("coolwhite", 0))
            elif x in (7, 8):
                base.px(x, y, rc("white", 6 if x == 7 else 5))
            elif x in (23, 24):
                base.px(x, y, rc("coolwhite", 2 if x == 23 else 1))
            else:
                base.px(x, y, rc("white", 4 if x < 16 else 3))

    # Lapis-blue & gold inlaid ceremonial crest on front panel (x=10..21, y=20..25)
    base.rect(10, 20, 21, 25, rc("navy", 1))
    base.frame(10, 20, 21, 25, rc("yellow", 3))
    base.hline(11, 20, 20, rc("yellow", 4))
    # Golden winged-star emblem on front plaque (matching birdcage-pedestal anchor!)
    base.hline(12, 19, 22, rc("yellow", 3))
    base.hline(13, 18, 23, rc("yellow", 4))
    base.rect(15, 21, 16, 24, rc("yellow", 5))
    base.px(15, 22, rc("white", 6))

    # 3/4 Stepped Marble Podium Table + Royal Azure Cushion (x=5..26, y=16..19)
    fill_stone_top(base, 5, 16, 26, 19, ramp="white", base=5, slab_w=7, slab_h=3, seed=953)
    base.hline(6, 25, 19, rc("yellow", 4))
    # Velvet & gold presentation cushion on top plane (x=9..22, y=16..18)
    base.rect(9, 16, 22, 18, rc("blue", 3))
    base.hline(10, 21, 16, rc("blue", 5))
    base.px(9, 17, rc("yellow", 5))
    base.px(22, 17, rc("yellow", 4))

    # 2. Animated Levitating Scroll & Starlight Glints (STRICTLY y=1..15!)
    # Smooth 12-frame levitation bob keeping top_y in {2, 3, 4} -> bottom roller at {12, 13, 14}!
    bob_table = [3, 2, 2, 2, 3, 3, 4, 4, 4, 3, 3, 3]
    sway_table = [0, 0, 1, 1, 1, 0, 0, -1, -1, -1, 0, 0]
    glint_orbits = [
        (4, 5),
        (27, 4),
        (5, 12),
        (26, 11),
        (15, 1),
        (27, 8),
    ]

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        top_y = bob_table[f]
        sway = sway_table[f]

        # Subtle rising golden-cyan mana motes between podium top and scroll (y=13..15)
        for m_i in range(3):
            mx = 11 + m_i * 5 + ((f + m_i) % 2)
            my = 15 - ((f + m_i * 4) % 4)
            if 1 <= my <= 15:
                cv.px(mx, my, rc("yellow", 4) if m_i != 1 else rc("glass", 5))

        # Levitating unrolled privilege scroll
        _draw_levitating_scroll(cv, top_y=top_y, ribbon_sway=sway, shimmer=(f % 3 == 0))

        # Radiant golden-white starlight glints around scroll inside y=1..14
        for g_i, (gx, gy) in enumerate(glint_orbits):
            phase_g = (f + g_i * 2) % n_frames
            strength = 2 if phase_g == 0 else (1 if phase_g in (1, 11) else 0)
            if strength > 0 and 1 <= gy <= 14:
                draw_sparkle(
                    cv,
                    gx,
                    gy,
                    strength,
                    core=rc("white", 6),
                    arm=rc("yellow", 4) if g_i % 2 == 0 else rc("glass", 5),
                )

        frames.append(cv)

    _assert_static_cells("bd-v6-first-class-scroll-podium", frames, {(0, 0), (1, 0)})
    return frames


# ==============================================================================
# Batch Entry Point + Optional 4x QA Contact Sheet
# ==============================================================================


def _write_qa_sheet(rendered: list[tuple[str, list[Canvas]]], out_path: Path) -> None:
    """Compose a 4x nearest-neighbor visual QA strip showing rep frame + mid-anim frame."""
    scale = 4
    pad = 16
    cards: list[Image.Image] = []
    for _, frames in rendered:
        f_rep = frames[min(2, len(frames) - 1)].to_image()
        f_alt = frames[(min(2, len(frames) - 1) + max(1, len(frames) // 2)) % len(frames)].to_image()
        cw = (f_rep.width * 2 + 8) * scale
        ch = f_rep.height * scale
        card = Image.new("RGBA", (cw, ch), (34, 32, 46, 255))
        # Subtle 16px tile grid lines for alignment verification
        for ty in range(0, f_rep.height, 16):
            for x in range(cw):
                card.putpixel((x, ty * scale), (52, 50, 68, 255))
        for tx in range(0, f_rep.width, 16):
            for y in range(ch):
                card.putpixel((tx * scale, y), (52, 50, 68, 255))
                card.putpixel(((f_rep.width + 8 + tx) * scale, y), (52, 50, 68, 255))
        r4 = f_rep.resize((f_rep.width * scale, f_rep.height * scale), Image.Resampling.NEAREST)
        a4 = f_alt.resize((f_alt.width * scale, f_alt.height * scale), Image.Resampling.NEAREST)
        card.alpha_composite(r4, (0, 0))
        card.alpha_composite(a4, ((f_rep.width + 8) * scale, 0))
        cards.append(card)

    sheet_w = max(c.width for c in cards) + pad * 2
    sheet_h = sum(c.height for c in cards) + pad * (len(cards) + 1)
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (24, 22, 34, 255))
    cur_y = pad
    for c in cards:
        sheet.alpha_composite(c, (pad, cur_y))
        cur_y += c.height + pad
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path)


def build_all(qa_path: Path | None = None) -> None:
    builders = [
        ("bd-v6-bld-magic-association-hq", build_magic_association_hq),
        ("bd-v6-barrier-rain-dome-pylon", build_barrier_rain_dome_pylon),
        ("bd-v6-meteor-bird-roost-spring", build_meteor_bird_roost_spring),
        ("bd-v6-broken-staff-repair-bench", build_broken_staff_repair_bench),
        ("bd-v6-grimoire-peddler-cart", build_grimoire_peddler_cart),
        ("bd-v6-first-class-scroll-podium", build_first_class_scroll_podium),
    ]
    rendered: list[tuple[str, list[Canvas]]] = []
    for kit_id, fn in builders:
        frames = fn()
        save_png_kit(kit_id, frames, rep_frame=2)
        rendered.append((kit_id, frames))
    if qa_path is not None:
        _write_qa_sheet(rendered, qa_path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--qa", type=Path, default=None, help="Optional 4x QA sheet path")
    args = parser.parse_args()
    build_all(qa_path=args.qa)
