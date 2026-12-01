#!/usr/bin/env python3
"""Worker W03 — Northern Fortress Siege, Noble Ballroom & Envoy Setpieces (`beodeul-ogv2-v6`).

Produces 6 multi-frame 3/4 top-down pixel-art kits locked 100% to `fable-city.json`
(`pv=0`, `av=0`, `#000000=0px`, material-native dark contours, deterministic static cells):
1. `bd-v6-bld-noble-ballroom-hall`  (6x5 = 96x80,  8f, door at (3,4) = x=48..63, y=64..79)
2. `bd-v6-obedience-scales-altar`   (2x2 = 32x32, 12f, static obsidian lower half)
3. `bd-v6-headless-armor-platoon`   (3x2 = 48x32,  8f, 3 headless knights on mana strings)
4. `bd-v6-stone-dungeon-cell`       (3x2 = 48x32,  8f, left 2 columns static, candle flicker)
5. `bd-v6-crimson-lance-barricade`  (3x2 = 48x32, 12f, 4 crimson crystal lances, center motes)
6. `bd-v6-peace-envoy-carriage`     (4x2 = 64x32,  8f, black-and-gold coach, pulsing lanterns)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from PIL import Image, ImageDraw

WORKER_DIR = Path(__file__).resolve().parent
if str(WORKER_DIR) not in sys.path:
    sys.path.insert(0, str(WORKER_DIR))

from ogv2_craft_v6 import (  # noqa: E402
    Canvas,
    Color,
    draw_flame,
    draw_ground_shadow,
    draw_sparkle,
    fill_ashlar,
    hash2d,
    rc,
    save_png_kit,
)


def _count_static_cells(frames: list[Canvas]) -> tuple[int, int]:
    """Return `(static_cells, total_cells)` across all frames at 16x16 tile granularity."""
    tw = frames[0].w // 16
    th = frames[0].h // 16
    static_n = 0
    for cy in range(th):
        for cx in range(tw):
            ref = [row[cx * 16 : (cx + 1) * 16] for row in frames[0].buf[cy * 16 : (cy + 1) * 16]]
            if all(
                [row[cx * 16 : (cx + 1) * 16] for row in f.buf[cy * 16 : (cy + 1) * 16]] == ref
                for f in frames[1:]
            ):
                static_n += 1
    return static_n, tw * th


# ==============================================================================
# 1. bd-v6-bld-noble-ballroom-hall (6x5 = 96x80px, 8 frames, door at (3,4))
# ==============================================================================


def _draw_ballroom_window(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    with_chandelier: bool = True,
) -> None:
    """Sculpt a tall classical arched palace window with golden glow, drapes & stone mullions."""
    w = x1 - x0 + 1
    cx = (x0 + x1) * 0.5
    arch_r = w * 0.5
    spring_y = y0 + int(round(arch_r))

    # Outer molded limestone surround & keystone
    for y in range(y0 - 1, y1 + 1):
        for x in range(x0 - 1, x1 + 2):
            if y < spring_y:
                dy = (y - spring_y) / max(1.0, arch_r + 1.1)
                dx = (x - cx) / max(1.0, arch_r + 1.1)
                if dx * dx + dy * dy > 1.0:
                    continue
            light = (x < cx) or (y < y0 + 2)
            cv.px(x, y, rc("white", 5 if light else 3))

    # Keystone crest at top of arch
    kx = int(round(cx))
    cv.rect(kx - 1, y0 - 2, kx + 1, y0, rc("white", 6))
    cv.px(kx + 1, y0, rc("cream", 3))

    # Warm golden ballroom interior & crimson side curtains
    for y in range(y0, y1):
        for x in range(x0, x1 + 1):
            if y < spring_y:
                dy = (y - spring_y) / max(1.0, arch_r - 0.2)
                dx = (x - cx) / max(1.0, arch_r - 0.2)
                if dx * dx + dy * dy > 1.0:
                    continue
            # Recessed dark stone window frame edge
            is_border = (x == x0 or x == x1 or y == y0 or y == y1 - 1)
            if y < spring_y:
                dy_i = (y - spring_y) / max(1.0, arch_r - 1.1)
                dx_i = (x - cx) / max(1.0, arch_r - 1.1)
                if dx_i * dx_i + dy_i * dy_i > 1.0:
                    is_border = True
            if is_border:
                cv.px(x, y, rc("stone", 1))
                continue

            # Draped royal crimson curtains along inner jambs
            edge_dist = min(x - x0, x1 - x)
            sway_w = 2 if (y < y0 + 7 or y > y1 - 5) else 1
            if edge_dist <= sway_w and y > y0 + 2:
                shade = 4 if (x < cx and edge_dist == sway_w) else (3 if edge_dist == sway_w else 2)
                cv.px(x, y, rc("maple", shade))
                if y == y0 + 11 and edge_dist == sway_w:
                    cv.px(x, y, rc("yellow", 4))  # Gold curtain tieback
                continue

            # Warm golden ballroom radial glow
            dist_c = math.hypot((x - cx) * 0.9, (y - (y0 + 7)) * 0.65)
            if dist_c < 2.6:
                c = rc("yellow", 5)
            elif dist_c < 5.0:
                c = rc("yellow", 4)
            elif dist_c < 8.0:
                c = rc("yellow", 3)
            else:
                c = rc("orange", 4 if (x + y) % 2 == 0 else 3)
            cv.px(x, y, c)

    # Crystal chandelier silhouette inside upper arch (before mullion overlay)
    if with_chandelier and w >= 10:
        ch_x = int(round(cx))
        ch_y = y0 + 5
        cv.vline(ch_x, y0 + 1, ch_y, rc("orange", 2))
        cv.hline(ch_x - 2, ch_x + 2, ch_y, rc("yellow", 5))
        cv.hline(ch_x - 3, ch_x + 3, ch_y + 1, rc("white", 6))
        for ox in (-3, -1, 1, 3):
            cv.px(ch_x + ox, ch_y, rc("white", 6))
            cv.px(ch_x + ox, ch_y + 2, rc("yellow", 4))
        cv.px(ch_x, ch_y + 3, rc("yellow", 5))

    # Slender classical transom & mullion lattice
    mid_x = int(round(cx))
    cv.vline(mid_x, y0 + 2, y1 - 2, rc("cream", 2))
    for ty in (spring_y + 1, spring_y + 7):
        if ty < y1 - 2:
            cv.hline(x0 + 1, x1 - 1, ty, rc("cream", 2))

    # Projecting stone windowsill & bracket corbels
    cv.hline(x0 - 1, x1 + 1, y1, rc("white", 6))
    cv.hline(x0 - 1, x1 + 1, y1 + 1, rc("stone", 2))
    cv.px(x0, y1 + 2, rc("stone", 1))
    cv.px(x1, y1 + 2, rc("stone", 1))


def _draw_mansard_dormer(cv: Canvas, cx: int, y_top: int) -> None:
    """Sculpt a classical pedimented stone dormer window set into the Mansard slate slope."""
    # Triangular stone pediment
    for dy in range(4):
        cv.hline(cx - dy - 1, cx + dy + 1, y_top + dy, rc("white", 5 if dy < 2 else 4))
        cv.px(cx - dy - 2, y_top + dy, rc("kawara", 0))
        cv.px(cx + dy + 2, y_top + dy, rc("kawara", 0))
    cv.px(cx, y_top - 1, rc("white", 6))
    # Dormer cheeks & warm amber casement
    cv.rect(cx - 4, y_top + 4, cx + 4, y_top + 10, rc("cream", 4))
    cv.vline(cx - 4, y_top + 4, y_top + 10, rc("stone", 1))
    cv.vline(cx + 4, y_top + 4, y_top + 10, rc("stone", 1))
    cv.rect(cx - 2, y_top + 5, cx + 2, y_top + 9, rc("yellow", 4))
    cv.rect(cx - 1, y_top + 5, cx + 1, y_top + 7, rc("yellow", 5))
    cv.vline(cx, y_top + 5, y_top + 9, rc("stone", 2))
    cv.hline(cx - 2, cx + 2, y_top + 7, rc("stone", 2))
    cv.hline(cx - 4, cx + 4, y_top + 10, rc("white", 5))


def build_noble_ballroom_hall() -> None:
    w, h, n_frames = 96, 80, 8
    base = Canvas(w, h)

    # Grounded shadow under manor footprint
    base.rect(3, 75, 92, 77, rc("pavement", 1))
    base.rect(5, 76, 90, 78, rc("ink", 0))

    # 1. Twin limestone chimneys behind/on Mansard crest
    for chx in (14, 79):
        fill_ashlar(base, chx, 1, chx + 5, 9, ramp="stone", base=4, course_h=3, block_w=4, seed=chx)
        base.hline(chx - 1, chx + 6, 1, rc("white", 5))
        base.hline(chx - 1, chx + 6, 2, rc("stone", 2))
        base.px(chx + 1, 0, rc("kuro", 2))
        base.px(chx + 4, 0, rc("kuro", 2))

    # 2. 3/4 Blue-Slate Mansard Roof: flat upper deck (y=6..12) + steep lower slope (y=13..29)
    # Upper flat terrace deck (kawara/tile)
    for y in range(6, 13):
        for x in range(11, 85):
            hval = hash2d(x // 3, y // 2, 19)
            c = rc("tile", 4 if (y < 9 or hval % 4 == 0) else 3)
            if y == 6:
                c = rc("kawara", 2)
            elif y == 12:
                c = rc("white", 5)  # Molded Mansard curb cornice
            base.px(x, y, c)

    # Ornate stone balustrade crest crowning the Mansard roof (y=3..7)
    base.hline(10, 85, 3, rc("white", 6))
    base.hline(10, 85, 4, rc("cream", 4))
    base.hline(10, 85, 7, rc("stone", 2))
    for x in range(11, 85):
        if x in (11, 12, 34, 35, 47, 48, 63, 64, 83, 84):
            base.vline(x, 2, 7, rc("white", 5 if x % 2 == 1 else 3))
            base.px(x, 1, rc("white", 6))
        elif x % 3 == 0:
            base.vline(x, 5, 6, rc("cream", 5))
            base.px(x + 1, 5, rc("stone", 2))
        else:
            base.vline(x, 5, 6, rc("kawara", 3))
    base.vline(10, 3, 7, rc("stone", 0))
    base.vline(85, 3, 7, rc("stone", 0))

    # Steep lower Mansard slope (y=13..29) flaring from x=10..85 out to x=3..92
    for y in range(13, 30):
        t = (y - 13) / 16.0
        xl = int(round(10 - 7 * t))
        xr = int(round(85 + 7 * t))
        course = (y - 13) // 3
        ry = (y - 13) % 3
        stagger = 3 if (course % 2 == 1) else 0
        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                base.px(x, y, rc("kawara", 0))
                continue
            if x == xl + 1:
                base.px(x, y, rc("tile", 5))  # Sunlit left hip ridge
                continue
            if x == xr - 1:
                base.px(x, y, rc("kawara", 2))  # Shaded right hip ridge
                continue
            sx = (x + stagger) % 6
            sh = hash2d((x + stagger) // 6, course, 31)
            # Slate shingle shading: sunlit left-top, slightly cooler right
            sun_bias = 1 if x < 42 else (0 if x < 72 else -1)
            if ry == 2:
                # Scalloped bottom shadow of slate course
                idx = 1 if sx in (0, 5) else 2
                base.px(x, y, rc("kawara", idx))
            elif sx == 0:
                base.px(x, y, rc("kawara", max(1, 2 + sun_bias)))
            elif ry == 0:
                base.px(x, y, rc("tile", max(2, min(5, 4 + sun_bias - (sh % 2)))))
            else:
                base.px(x, y, rc("kawara", max(2, min(6, 4 + sun_bias + (1 if sh % 5 == 0 else 0)))))
    base.hline(2, 93, 29, rc("kawara", 0))

    # Dormer windows on Mansard slope (left wing & right wing)
    _draw_mansard_dormer(base, 25, 16)
    _draw_mansard_dormer(base, 74, 16)

    # 3. Classical Limestone Entablature & Dentil Cornice (y=30..33)
    base.hline(2, 93, 30, rc("white", 6))
    base.hline(2, 93, 31, rc("cream", 4))
    for x in range(3, 93):
        base.px(x, 32, rc("white", 5) if x % 2 == 0 else rc("stone", 2))
    base.hline(3, 92, 33, rc("stone", 1))
    base.vline(2, 30, 32, rc("stone", 0))
    base.vline(93, 30, 32, rc("stone", 0))

    # 4. Cream-and-Limestone Ashlar Manor Facade (x=3..92, y=34..74)
    for y in range(34, 75):
        course = (y - 34) // 4
        ry = (y - 34) % 4
        stagger = 4 if (course % 2 == 1) else 0
        is_dado = y >= 59
        for x in range(3, 93):
            if x == 3 or x == 92:
                base.px(x, y, rc("stone", 0))
                continue
            bx = (x + stagger) // 8
            rx = (x + stagger) % 8
            bh = hash2d(bx, course, 53)
            if is_dado:
                # Heavier limestone rusticated dado base
                idx = 3 if (ry == 3 or rx == 0) else (5 if ry == 0 else 4 - (bh % 2))
                if x > 70:
                    idx -= 1
                base.px(x, y, rc("stone", idx))
            else:
                # Warm cream-limestone piano nobile ashlar
                if ry == 3 or rx == 0:
                    base.px(x, y, rc("cream", 2 if x < 72 else 1))
                elif ry == 0:
                    base.px(x, y, rc("white", 5 if x < 68 else 4))
                else:
                    c_idx = 5 if (bh % 3 == 0 and x < 64) else (4 if x < 76 else 3)
                    base.px(x, y, rc("cream", c_idx))

    # Molded dado belt course (y=58..59) & stepped plinth (y=72..75)
    base.hline(3, 92, 58, rc("white", 6))
    base.hline(3, 92, 59, rc("stone", 2))
    base.hline(2, 93, 73, rc("white", 5))
    base.hline(2, 93, 74, rc("stone", 3))
    base.hline(2, 93, 75, rc("stone", 0))

    # Corner rusticated quoin piers & classical fluted pilasters
    for qx in (4, 89):
        for y in range(34, 73):
            q_long = ((y - 34) // 3) % 2 == 0
            qw = 3 if q_long else 2
            xa = qx if qx < 50 else (91 - qw + 1)
            xb = xa + qw - 1
            c_top = rc("white", 6 if qx < 50 else 5)
            c_body = rc("white", 4 if qx < 50 else 3)
            base.hline(xa, xb, y, c_top if (y - 34) % 3 == 0 else c_body)
            if (y - 34) % 3 == 2:
                base.hline(xa, xb, y, rc("stone", 2))

    # Fluted pilasters dividing ballroom bays + twin portico pilasters around col 3 (x=48..63)
    for px0, pw in ((18, 2), (32, 2), (44, 4), (64, 4), (80, 2)):
        for y in range(34, 73):
            for dx in range(pw):
                x = px0 + dx
                if y in (34, 35, 57, 71, 72):
                    # Capital & base moldings
                    base.px(x, y, rc("white", 6 if y in (34, 57, 71) else 3))
                else:
                    shade = 5 if dx == 0 else (3 if dx == pw - 1 else (5 if dx % 2 == 0 else 2))
                    base.px(x, y, rc("white" if shade >= 4 else "stone", shade if shade >= 4 else 3))

    # 5. Projecting Entrance Portico Pediment (centered over door x=48..63 -> cx=55.5, y=15..32)
    for dy in range(11):
        py = 18 + dy
        hw = 1 + int(round(dy * 1.15))
        xl, xr = 55 - hw, 56 + hw
        base.hline(xl, xr, py, rc("white", 6 if dy < 3 else 4))
        base.px(xl - 1, py, rc("stone", 0))
        base.px(xr + 1, py, rc("stone", 0))
        if dy >= 3 and xr - xl >= 6:
            base.hline(xl + 2, xr - 2, py, rc("cream", 3 if dy % 2 == 0 else 4))
    # Noble azure-and-gold shield crest inside tympanum
    base.rect(54, 23, 57, 27, rc("blue", 3))
    base.frame(53, 22, 58, 27, rc("yellow", 4))
    base.px(55, 24, rc("yellow", 5))
    base.px(56, 25, rc("yellow", 5))
    base.hline(43, 68, 29, rc("white", 6))
    base.hline(43, 68, 30, rc("stone", 2))
    # Finial urn atop pediment
    base.vline(55, 15, 17, rc("yellow", 5))
    base.vline(56, 15, 17, rc("yellow", 3))

    # 6. Five Tall Arched Ballroom Windows (y=34..54) + Upper Portico Window
    # Note: Windows at x=21..30 (Col 1) and x=69..78 (Col 4) sit cleanly inside 1 cell each for 8f sparkle!
    _draw_ballroom_window(base, 8, 35, 16, 54, with_chandelier=False)
    _draw_ballroom_window(base, 21, 34, 30, 54, with_chandelier=True)   # Animated chandelier in cell (1,2)
    _draw_ballroom_window(base, 35, 35, 42, 54, with_chandelier=False)
    _draw_ballroom_window(base, 50, 35, 61, 49, with_chandelier=False)  # Upper entrance gallery window
    _draw_ballroom_window(base, 69, 34, 78, 54, with_chandelier=True)   # Animated chandelier in cell (4,2)
    _draw_ballroom_window(base, 83, 35, 88, 54, with_chandelier=False)

    # Sculpted Juliet stone balcony below upper entrance window (y=49..52)
    base.hline(48, 63, 49, rc("white", 6))
    for bx in range(49, 63):
        base.vline(bx, 50, 51, rc("white", 5) if bx % 2 == 1 else rc("stone", 2))
    base.hline(48, 63, 52, rc("stone", 2))

    # 7. Trimmed Palace Topiary Hedges & Limestone Planters along Dado Base (y=63..73)
    for hx0, hx1 in ((7, 42), (69, 88)):
        base.rect(hx0, 70, hx1, 73, rc("stone", 4))
        base.hline(hx0, hx1, 70, rc("white", 5))
        base.frame(hx0, 70, hx1, 73, rc("stone", 1))
        for y in range(64, 70):
            for x in range(hx0 + 1, hx1):
                hv = hash2d(x, y, 97)
                if y == 64 and (x % 7 in (0, 6)):
                    continue
                is_edge = (y == 64 or x == hx0 + 1 or x == hx1 - 1)
                if is_edge:
                    base.px(x, y, rc("foliage", 1 if y > 65 else 2))
                else:
                    idx = 5 if (y <= 65 and hv % 3 != 0) else (4 if y <= 67 else 2 + (hv % 2))
                    base.px(x, y, rc("foliage", idx))
                if hv % 19 == 0 and 65 <= y <= 68:
                    base.px(x, y, rc("white", 6))  # Tiny white garden blossoms

    # 8. Grand Double Arched Palace Doors at (3,4) = x=48..63, y=55..77 + Red-Carpeted Steps
    d_cx = 55.5
    d_spring = 61
    for y in range(54, 75):
        for x in range(48, 64):
            if y < d_spring:
                dx = (x - d_cx) / 8.2
                dy = (y - d_spring) / 7.2
                if dx * dx + dy * dy > 1.0:
                    continue
            # Molded limestone archivolt
            is_arch_ring = (x in (48, 49, 62, 63)) or (y <= 55)
            if y < d_spring:
                dx_i = (x - d_cx) / 6.3
                dy_i = (y - d_spring) / 5.3
                if dx_i * dx_i + dy_i * dy_i > 1.0:
                    is_arch_ring = True
            if is_arch_ring:
                base.px(x, y, rc("white", 6 if (x < d_cx or y < 57) else 3))
            elif y < d_spring:
                # Radial gilded fanlight transom
                ang_spoke = abs(x - d_cx) < 0.7 or abs(abs(x - d_cx) - (d_spring - y)) < 0.8
                base.px(x, y, rc("cream", 3) if ang_spoke else rc("yellow", 5 if y > 58 else 4))
            else:
                # Rich dark walnut double palace doors (x=50..61, y=61..73)
                if x in (55, 56):
                    base.px(x, y, rc("darkwood", 0 if x == 55 else 2))
                elif y == 61:
                    base.px(x, y, rc("darkwood", 1))
                else:
                    in_panel = (x in (51, 52, 53, 58, 59, 60)) and (y in (63, 64, 65, 68, 69, 70, 71))
                    if in_panel:
                        base.px(x, y, rc("wood", 4 if y in (63, 68) else 3))
                    else:
                        base.px(x, y, rc("darkwood", 4 if x < 55 else 3))

    # Gilded brass door handles, lockplates & flanking warm coach lanterns (static)
    base.vline(54, 66, 68, rc("yellow", 5))
    base.vline(57, 66, 68, rc("yellow", 5))
    for lx in (46, 65):
        base.rect(lx, 60, lx + 1, 63, rc("yellow", 4))
        base.px(lx, 61, rc("yellow", 5))
        base.hline(lx, lx + 1, 59, rc("kuro", 1))
        base.hline(lx, lx + 1, 64, rc("kuro", 1))

    # Grand Red-Carpeted Palace Entrance Steps in cell (3,4) = x=48..63, y=73..79
    for sy_i, y in enumerate(range(73, 79)):
        pad = sy_i // 2
        xl, xr = max(48, 48 - pad), min(63, 63 + pad)
        # Limestone step cheeks
        base.hline(xl, xr, y, rc("white", 5 if sy_i % 2 == 0 else 3))
        base.px(xl, y, rc("stone", 1))
        base.px(xr, y, rc("stone", 1))
        # Royal crimson velvet stair carpet with gold borders
        base.hline(50, 61, y, rc("red", 3 if sy_i % 2 == 0 else 2))
        base.px(50, y, rc("yellow", 4))
        base.px(61, y, rc("yellow", 4))
        base.hline(52, 59, y, rc("maple", 4 if sy_i % 2 == 0 else 2))
    base.hline(48, 63, 79, rc("stone", 0))

    # 9. Build 8 frames — animate ONLY chandelier glints inside cell (1,2) & cell (4,2)!
    # Cell (1,2) = x=16..31, y=32..47 | Cell (4,2) = x=64..79, y=32..47 -> 28/30 cells static!
    glint_patterns = [
        [(25, 39, 2), (28, 42, 1), (75, 40, 1)],
        [(25, 39, 1), (22, 41, 2), (73, 39, 2)],
        [(26, 40, 2), (28, 38, 1), (73, 39, 2), (76, 42, 1)],
        [(23, 42, 1), (28, 38, 2), (74, 41, 1), (76, 42, 2)],
        [(24, 38, 1), (27, 42, 2), (71, 41, 2)],
        [(24, 38, 2), (22, 41, 1), (74, 39, 2), (72, 42, 1)],
        [(26, 41, 2), (29, 40, 1), (76, 39, 2)],
        [(25, 39, 1), (28, 42, 2), (73, 42, 1), (76, 39, 1)],
    ]
    frames: list[Canvas] = []
    for f_idx in range(n_frames):
        cv = base.clone()
        for gx, gy, strength in glint_patterns[f_idx]:
            # Strictly clamp inside Row 2 (y=35..45) and Col 1 (x=21..30) / Col 4 (x=69..78)
            draw_sparkle(cv, gx, gy, strength, core=rc("white", 6), arm=rc("yellow", 5))
        frames.append(cv)

    st, tot = _count_static_cells(frames)
    assert st >= 28, f"Expected >=28/30 static cells on ballroom hall, got {st}/{tot}"
    save_png_kit("bd-v6-bld-noble-ballroom-hall", frames, rep_frame=2)


# ==============================================================================
# 2. bd-v6-obedience-scales-altar (2x2 = 32x32px, 12 frames, static lower half)
# ==============================================================================


def build_obedience_scales_altar() -> None:
    w, h, n_frames = 32, 32, 12
    base = Canvas(w, h)

    # Grounded contact shadow at y=28..31 (strictly in lower half y=16..31)
    draw_ground_shadow(base, 15.5, 29.0, 13.5, 2.3)

    # Stepped Black-Obsidian Altar Base (y=17..30 — 100% static lower half!)
    # Bottom broad obsidian plinth step (x=3..28, y=26..30)
    base.rect(3, 26, 28, 29, rc("kuro", 1))
    base.hline(4, 27, 26, rc("ibushi", 4))  # 3/4 top bevel of lower step
    base.hline(4, 19, 26, rc("ibushi", 5))
    base.hline(4, 27, 27, rc("kuro", 2))
    base.frame(3, 26, 28, 30, rc("kuro", 0))

    # Main carved obsidian altar block (x=5..26, y=17..26)
    # 3/4 Polished obsidian top plane (y=17..20)
    base.rect(5, 17, 26, 20, rc("kuro", 3))
    base.hline(6, 25, 17, rc("ibushi", 5))
    base.hline(6, 17, 18, rc("kuro", 4))
    base.hline(6, 25, 20, rc("ibushi", 4))  # Crisp front lip catchlight
    base.vline(5, 17, 26, rc("kuro", 0))
    base.vline(26, 17, 26, rc("kuro", 0))

    # Obsidian vertical front face (y=21..26) with recessed gold demonic-rune panel
    base.rect(6, 21, 25, 25, rc("kuro", 1))
    for x in (6, 7, 24, 25):
        base.vline(x, 21, 25, rc("kuro", 2 if x < 16 else 0))
    base.frame(9, 21, 22, 25, rc("yellow", 2))
    base.hline(10, 21, 21, rc("yellow", 4))
    # Ancient soul-glyph & crimson gem eye on altar face
    for gx in (11, 13, 18, 20):
        base.px(gx, 23, rc("yellow", 3))
    base.rect(15, 22, 16, 24, rc("pink", 3))
    base.px(15, 22, rc("pink", 5))
    base.hline(5, 26, 26, rc("kuro", 0))

    # Stepped golden pillar socket anchored on altar top (y=16..19, static!)
    base.hline(12, 19, 19, rc("yellow", 1))
    base.hline(12, 19, 18, rc("yellow", 3))
    base.hline(13, 18, 17, rc("yellow", 4))
    base.hline(13, 16, 17, rc("yellow", 5))
    base.hline(14, 17, 16, rc("yellow", 3))
    base.px(14, 16, rc("yellow", 5))

    # Upper golden column shaft (y=5..15, static center spine before dynamic beam)
    for y in range(5, 16):
        base.px(14, y, rc("yellow", 1))
        base.px(15, y, rc("yellow", 5 if y % 3 != 0 else 4))
        base.px(16, y, rc("yellow", 3))
        base.px(17, y, rc("yellow", 0))

    # 12-frame soul-weighing battle: tilt in [-2..+2]
    # Positive tilt => left miasma pan drops (+tilt) while right mana pan rises (-tilt);
    # Negative tilt => surging azure/white mana pushes right pan down while miasma lifts!
    tilts = [2, 2, 1, 0, -1, -2, -2, -2, -1, 0, 1, 2]
    miasma_h = [10, 9, 8, 7, 6, 6, 6, 7, 8, 8, 9, 10]
    azure_h = [6, 7, 8, 9, 10, 11, 10, 9, 8, 8, 7, 6]

    frames: list[Canvas] = []
    for f_idx in range(n_frames):
        cv = base.clone()
        tilt = tilts[f_idx]
        phase = 2.0 * math.pi * (f_idx / n_frames)

        # Left & right beam tips (pivot at cx=15.5, y=6; everything strictly y <= 15!)
        ly_tip = 6 + tilt
        ry_tip = 6 - tilt
        lx_pan = 6
        rx_pan = 25
        l_pan_y = min(14, ly_tip + 6)  # max 14 -> pan underside 15 (strictly <= 15!)
        r_pan_y = min(14, ry_tip + 6)

        # 1. Hanging golden scale chains drawn FIRST so surging flames blaze vividly in front!
        for cx_p, y_top, y_pan in ((lx_pan, ly_tip, l_pan_y), (rx_pan, ry_tip, r_pan_y)):
            for cy_c in range(y_top + 1, y_pan):
                if 0 <= cy_c <= 15:
                    spread = 1 + ((cy_c - y_top) * 3) // max(2, y_pan - y_top)
                    cv.px(cx_p - spread, cy_c, rc("yellow", 3 if cy_c % 2 == 0 else 2))
                    cv.px(cx_p + spread, cy_c, rc("yellow", 2 if cy_c % 2 == 0 else 1))

        # 2. Custom Dark-Violet Miasma Flame (left pan: ink[0..2] + pink[1..4], zero yellow!)
        tmp_f = Canvas(w, h)
        mh = miasma_h[f_idx]
        for dy in range(mh):
            t = dy / max(1.0, mh - 1.0)
            sway = math.sin(phase - t * 2.5) * (1.4 * (t ** 1.1))
            rcx = lx_pan + sway
            rw = 3.3 * ((1.0 - t) ** 0.62)
            fy = (l_pan_y - 1) - dy
            if fy < 0 or fy > 15:
                continue
            for fx in range(int(math.floor(rcx - rw - 1)), int(math.ceil(rcx + rw + 1)) + 1):
                dist = abs(fx - rcx)
                if dist > rw + 0.35:
                    continue
                if dist > rw - 0.65:
                    tmp_f.px(fx, fy, rc("ink", 0 if t > 0.6 else 1))
                elif dist > rw * 0.48:
                    tmp_f.px(fx, fy, rc("ink", 2) if t > 0.68 else rc("pink", 2))
                elif t < 0.45:
                    tmp_f.px(fx, fy, rc("pink", 4))
                else:
                    tmp_f.px(fx, fy, rc("pink", 3))
        # Orbiting dark-violet miasma wisps
        wisp_y = max(0, (l_pan_y - mh) - (f_idx % 3))
        wisp_x = lx_pan + (1 if f_idx % 4 < 2 else -1)
        if wisp_y <= 15:
            tmp_f.px(wisp_x, wisp_y, rc("pink", 3))
            if wisp_y + 1 <= 15:
                tmp_f.px(wisp_x - 1, wisp_y + 1, rc("ink", 2))

        # Surging Pure-White / Azure Mana Flame (right pan: navy[1]/blue[3]/glass[4..6]/white[5..6])
        draw_flame(
            tmp_f,
            rx_pan,
            r_pan_y - 1,
            8,
            azure_h[f_idx],
            f_idx,
            n_frames,
            style="azure",
            seed=307,
        )
        tmp_f.px(rx_pan, max(1, r_pan_y - 2), rc("white", 6))
        tmp_f.px(rx_pan - 1, max(1, r_pan_y - 3), rc("white", 5))
        tmp_f.px(rx_pan + 1, max(1, r_pan_y - 2), rc("glass", 6))
        if azure_h[f_idx] >= 9:
            draw_sparkle(
                tmp_f,
                rx_pan + (1 if f_idx % 2 == 0 else 0),
                max(2, r_pan_y - azure_h[f_idx] + 2),
                2 if azure_h[f_idx] >= 10 else 1,
                core=rc("white", 6),
                arm=rc("glass", 6),
            )

        # Blit flames strictly above y=16 so lower half never changes a single pixel
        for fy in range(0, 16):
            for fx in range(w):
                c = tmp_f.get(fx, fy)
                if c[3] != 0:
                    cv.px(fx, fy, c)

        # 3. Golden pan dishes drawn over flame bases (7px wide at y_pan, underside at y_pan+1 <= 15)
        for cx_p, y_pan in ((lx_pan, l_pan_y), (rx_pan, r_pan_y)):
            if y_pan <= 15:
                cv.hline(cx_p - 3, cx_p + 3, y_pan, rc("yellow", 4))
                cv.hline(cx_p - 2, cx_p + 1, y_pan, rc("yellow", 5))
                cv.px(cx_p - 4, y_pan, rc("yellow", 1))
                cv.px(cx_p + 4, y_pan, rc("yellow", 0))
            if y_pan + 1 <= 15:
                cv.hline(cx_p - 2, cx_p + 2, y_pan + 1, rc("yellow", 2))
                cv.px(cx_p - 3, y_pan + 1, rc("yellow", 0))
                cv.px(cx_p + 3, y_pan + 1, rc("yellow", 0))

        # 4. Ornate Horned Golden Balance Beam tilting from (lx_pan, ly_tip) to (rx_pan, ry_tip)
        for x in range(lx_pan - 1, rx_pan + 2):
            u = (x - lx_pan) / float(rx_pan - lx_pan)
            by = int(round(ly_tip + u * (ry_tip - ly_tip)))
            if 1 <= by <= 14:
                cv.px(x, by - 1, rc("yellow", 5 if x < 18 else 4))
                cv.px(x, by, rc("yellow", 3 if x < 18 else 2))
                if x in (lx_pan - 1, rx_pan + 1):
                    cv.px(x, max(0, by - 2), rc("yellow", 4))
                    cv.px(x, by, rc("yellow", 1))

        # Horned central pivot medallion at (14..17, 2..7)
        cv.rect(14, 4, 17, 7, rc("yellow", 4))
        cv.px(15, 5, rc("pink", 4))
        cv.px(16, 5, rc("pink", 2))
        cv.px(13, 4, rc("yellow", 4))
        cv.px(12, 3, rc("yellow", 5))
        cv.px(12, 2, rc("yellow", 3))
        cv.px(18, 4, rc("yellow", 3))
        cv.px(19, 3, rc("yellow", 4))
        cv.px(19, 2, rc("yellow", 2))

        frames.append(cv)

    st, tot = _count_static_cells(frames)
    assert st == 2, f"Expected lower 2/4 cells static on scales altar, got {st}/{tot}"
    save_png_kit("bd-v6-obedience-scales-altar", frames, rep_frame=2)


# ==============================================================================
# 3. bd-v6-headless-armor-platoon (3x2 = 48x32px, 8 frames)
# ==============================================================================


def _draw_headless_knight(
    cv: Canvas,
    cx: int,
    by: int,
    *,
    role: str,
    jerk_dy: int = 0,
    arm_glint: bool = False,
) -> dict[str, tuple[int, int]]:
    """Sculpt a headless full-plate knight with hollow dark neck collar & crimson tabard.

    Returns anchor coordinates for the mana puppet threads (`l_sh`, `r_sh`, `l_hand`, `r_hand`, `neck`).
    """
    uy = by - 18 + jerk_dy  # Upper torso y (legs stay planted on ground at `by`!)

    # 1. Grounded steel greaves & sabatons (static feet at `by - 6 .. by`)
    for sx, is_left in ((cx - 3, True), (cx + 2, False)):
        cv.vline(sx - 1, by - 6, by - 1, rc("steel", 1))
        cv.vline(sx, by - 6, by, rc("steel", 5 if is_left else 4))
        cv.vline(sx + 1, by - 6, by, rc("steel", 2))
        cv.px(sx - 1, by, rc("steel", 3))
        cv.px(sx + 2, by, rc("steel", 0))
        # Poleyn knee guard
        cv.hline(sx - 1, sx + 1, by - 5, rc("steel", 5 if is_left else 4))

    # 2. Crimson surcoat / tabard hanging between steel tassets
    cv.rect(cx - 3, uy + 8, cx + 3, by - 4, rc("maple", 2))
    cv.vline(cx - 2, uy + 8, by - 4, rc("maple", 4))
    cv.vline(cx - 1, uy + 8, by - 4, rc("maple", 3))
    cv.vline(cx, uy + 10, by - 4, rc("kuro", 0))  # Split tabard seam
    cv.vline(cx + 1, uy + 8, by - 4, rc("maple", 3))
    cv.hline(cx - 2, cx + 2, by - 4, rc("yellow", 3))  # Gold hem trim
    # Steel hip tassets flanking tabard
    cv.rect(cx - 4, uy + 8, cx - 3, uy + 11, rc("steel", 4))
    cv.rect(cx + 3, uy + 8, cx + 4, uy + 11, rc("steel", 2))
    cv.vline(cx - 5, uy + 8, uy + 11, rc("steel", 0))
    cv.vline(cx + 5, uy + 8, uy + 11, rc("steel", 0))

    # 3. Full-plate steel breastplate & articulated cuirass
    cv.rect(cx - 4, uy + 2, cx + 4, uy + 7, rc("steel", 3))
    cv.rect(cx - 3, uy + 2, cx, uy + 6, rc("steel", 5))
    cv.px(cx - 2, uy + 3, rc("steel", 6))
    cv.vline(cx, uy + 2, uy + 7, rc("steel", 4))
    cv.rect(cx + 1, uy + 3, cx + 3, uy + 6, rc("steel", 2))
    # Crimson chest baldric / tabard yoke + gold buckle belt
    cv.hline(cx - 4, cx + 4, uy + 7, rc("kuro", 1))
    cv.rect(cx - 1, uy + 7, cx + 1, uy + 8, rc("yellow", 4))

    # 4. Heavy layered steel pauldrons (shoulders)
    cv.rect(cx - 6, uy + 1, cx - 4, uy + 5, rc("steel", 5))
    cv.px(cx - 5, uy + 1, rc("steel", 6))
    cv.vline(cx - 7, uy + 2, uy + 5, rc("steel", 0))
    cv.hline(cx - 6, cx - 4, uy + 5, rc("steel", 1))

    cv.rect(cx + 4, uy + 1, cx + 6, uy + 5, rc("steel", 3))
    cv.px(cx + 5, uy + 1, rc("steel", 4))
    cv.vline(cx + 7, uy + 2, uy + 5, rc("steel", 0))
    cv.hline(cx + 4, cx + 6, uy + 5, rc("steel", 1))

    # 5. EERIE HOLLOW DARK NECK COLLAR — ZERO HELMET / ZERO HEAD!
    # Clear empty air above collar, sculpted steel gorget rim + deep dark headless abyss
    cv.clear_rect(cx - 3, uy - 5, cx + 3, uy - 2)
    cv.hline(cx - 3, cx + 3, uy - 1, rc("steel", 4))
    cv.px(cx - 4, uy, rc("steel", 5))
    cv.px(cx + 4, uy, rc("steel", 2))
    cv.rect(cx - 3, uy, cx + 3, uy + 1, rc("kuro", 0))  # Wide hollow headless collar cavity!
    cv.hline(cx - 2, cx + 2, uy + 1, rc("ink", 0))
    cv.hline(cx - 3, cx + 3, uy + 2, rc("steel", 5))
    cv.px(cx + 3, uy + 2, rc("steel", 3))

    # 6. Role-specific weapons, shields & gauntlets (offset cleanly from vertical thread lines)
    g_hi = rc("steel", 6 if arm_glint else 5)
    if role == "halberd":
        # Left gauntlet gripping tall steel halberd at x = cx - 7 (well clear of shoulder threads!)
        hx = cx - 7
        cv.vline(hx, uy - 4, by, rc("darkwood", 3))
        cv.vline(hx + 1, uy - 4, by, rc("darkwood", 1))
        cv.vline(hx, uy - 7, uy - 4, rc("steel", 5))
        cv.px(hx, uy - 8, rc("steel", 6))
        cv.rect(hx - 2, uy - 4, hx - 1, uy - 1, rc("steel", 5))
        cv.vline(hx - 3, uy - 3, uy - 2, g_hi)
        cv.px(hx + 2, uy - 3, rc("steel", 4))
        cv.rect(hx, uy + 5, hx + 1, uy + 7, g_hi)
        cv.rect(cx + 5, uy + 6, cx + 6, uy + 8, rc("steel", 4))
        l_hand = (hx + 1, uy + 5)
        r_hand = (cx + 6, uy + 6)
    elif role == "commander":
        # Diagonal-down-left broadsword held forward so blade stays clear of vertical puppet strings!
        sx = cx - 7
        for i in range(8):
            bx_s = sx - (i // 2)
            by_s = uy + 6 + i
            cv.px(bx_s, by_s, rc("steel", 6 if i < 4 else 5))
            cv.px(bx_s + 1, by_s, rc("steel", 3))
        cv.hline(sx - 1, sx + 2, uy + 5, rc("yellow", 4))  # Golden crossguard
        cv.rect(sx, uy + 4, sx + 1, uy + 6, g_hi)  # Gauntlet
        cv.px(sx + 1, uy + 3, rc("yellow", 4))  # Pommel

        # Heavy steel-rimmed crimson heater shield on right arm (x = cx+3 .. cx+8)
        sh0, sh1, sy0 = cx + 3, cx + 8, uy + 4
        cv.rect(sh0, sy0, sh1, sy0 + 7, rc("maple", 3))
        cv.vline(sh0 + 1, sy0 + 1, sy0 + 6, rc("maple", 4))
        cv.frame(sh0, sy0, sh1, sy0 + 7, rc("steel", 4))
        cv.vline(sh1, sy0, sy0 + 7, rc("steel", 1))
        cv.hline(sh0 + 1, sh1 - 1, sy0 + 8, rc("steel", 3))
        cv.hline(sh0 + 2, sh1 - 2, sy0 + 9, rc("steel", 1))
        cv.rect(sh0 + 2, sy0 + 3, sh0 + 3, sy0 + 4, g_hi)
        l_hand = (sx, uy + 4)
        r_hand = (sh0 + 4, sy0)
    else:
        # Right flank knight: kite buckler on left + angled greatsword on far right (x=44..46)
        cv.rect(cx - 7, uy + 4, cx - 4, uy + 9, rc("steel", 4))
        cv.frame(cx - 7, uy + 4, cx - 4, uy + 9, rc("steel", 1))
        cv.hline(cx - 6, cx - 5, uy + 5, rc("maple", 3))
        cv.px(cx - 6, uy + 6, rc("yellow", 4))

        gx = cx + 7
        cv.vline(gx, uy - 5, uy + 5, rc("steel", 5))
        cv.vline(gx + 1, uy - 4, uy + 5, rc("steel", 2))
        cv.px(gx, uy - 6, g_hi)
        cv.hline(gx - 2, gx + 2, uy + 5, rc("yellow", 4))
        cv.rect(gx - 1, uy + 6, gx + 1, uy + 8, g_hi)
        l_hand = (cx - 6, uy + 4)
        r_hand = (gx - 1, uy + 5)

    return {
        "l_sh": (cx - 5, uy + 1),
        "r_sh": (cx + 5, uy + 1),
        "l_hand": l_hand,
        "r_hand": r_hand,
        "neck": (cx, uy),
    }


def build_headless_armor_platoon() -> None:
    w, h, n_frames = 48, 32, 8
    shadow_base = Canvas(w, h)

    # Grounded contact shadows for 3-knight V-formation
    draw_ground_shadow(shadow_base, 11.0, 27.5, 6.8, 2.0)
    draw_ground_shadow(shadow_base, 37.0, 27.5, 6.8, 2.0)
    draw_ground_shadow(shadow_base, 24.0, 29.5, 7.6, 2.1)

    # Subtle puppet-jerk schedule (0 or -1px torso/arm twitch staggered across the 3 armors)
    jerk_l = [0, -1, -1, 0, 0, 0, 0, 0]
    jerk_c = [0, 0, 0, -1, -1, 0, 0, 0]
    jerk_r = [0, 0, 0, 0, 0, -1, -1, 0]

    frames: list[Canvas] = []
    for f_idx in range(n_frames):
        cv = shadow_base.clone()

        # Draw rear flank knights first, then foreground commander
        anc_l = _draw_headless_knight(
            cv, 11, 27, role="halberd", jerk_dy=jerk_l[f_idx], arm_glint=(f_idx in (1, 2))
        )
        anc_r = _draw_headless_knight(
            cv, 37, 27, role="greatsword", jerk_dy=jerk_r[f_idx], arm_glint=(f_idx in (5, 6))
        )
        anc_c = _draw_headless_knight(
            cv, 24, 29, role="commander", jerk_dy=jerk_c[f_idx], arm_glint=(f_idx in (3, 4))
        )

        # Well-spaced razor-taut glowing violet-pink mana puppet threads descending from y=0
        thread_specs = [
            (7, anc_l["l_sh"], 0),
            (15, anc_l["r_sh"], 2),
            (18, anc_c["l_hand"], 3),
            (21, anc_c["l_sh"], 4),
            (27, anc_c["r_sh"], 5),
            (30, anc_c["r_hand"], 6),
            (33, anc_r["l_sh"], 7),
            (41, anc_r["r_sh"], 1),
        ]

        for top_x, (tx, ty), phase_off in thread_specs:
            span = max(1, ty)
            pulse_y = ((f_idx * 3 + phase_off * 2) % (span + 2))
            for y in range(0, ty + 1):
                u = y / float(span)
                x = int(round(top_x + u * (tx - top_x)))
                dist_p = abs(y - pulse_y)
                if dist_p == 0:
                    c = rc("white", 6)
                elif dist_p == 1:
                    c = rc("pink", 5)
                elif (y + f_idx + phase_off) % 3 == 0:
                    c = rc("pink", 4)
                else:
                    c = rc("pink", 3)
                cv.px(x, y, c)
            cv.px(tx, ty, rc("pink", 5 if (f_idx + phase_off) % 2 == 0 else 4))

        # Faint eerie violet wisp rising 1px inside the active knight's hollow collar
        active_neck = (
            anc_l["neck"]
            if jerk_l[f_idx] < 0
            else (anc_c["neck"] if jerk_c[f_idx] < 0 else (anc_r["neck"] if jerk_r[f_idx] < 0 else None))
        )
        if active_neck is not None:
            cv.px(active_neck[0], active_neck[1], rc("pink", 3))

        frames.append(cv)

    save_png_kit("bd-v6-headless-armor-platoon", frames, rep_frame=2)


# ==============================================================================
# 4. bd-v6-stone-dungeon-cell (3x2 = 48x32px, 8 frames, left 2 cols static!)
# ==============================================================================


def build_stone_dungeon_cell() -> None:
    w, h, n_frames = 48, 32, 8
    base = Canvas(w, h)

    # Grounded sill shadow along bottom
    base.rect(2, 29, 45, 30, rc("ink", 0))
    base.hline(1, 46, 30, rc("pavement", 0))

    # 1. 3/4 Top Dungeon Wall Thickness Slab (x=1..46, y=2..7)
    for y in range(2, 8):
        sy = (y - 2) // 3
        ry = (y - 2) % 3
        stagger = 4 if sy == 1 else 0
        for x in range(1, 47):
            rx = (x + stagger) % 8
            hv = hash2d((x + stagger) // 8, sy, 41)
            if y == 2 or x in (1, 46):
                base.px(x, y, rc("ibushi", 0))
            elif y == 7:
                base.px(x, y, rc("ibushi", 5 if x < 34 else 4))  # Crisp 3/4 front cornice lip
            elif ry == 0 or rx == 0:
                base.px(x, y, rc("pavement", 2))
            else:
                base.px(x, y, rc("ibushi", 4 if (hv % 3 == 0 and x < 34) else 3))

    # 2. Recessed Dark Cell Interior (x=7..41, y=8..28) BEFORE drawing front masonry piers & iron bars
    for y in range(8, 29):
        for x in range(7, 42):
            if y >= 24:
                # Damp dark dungeon flagstone floor
                fh = hash2d(x // 4, y // 2, 67)
                base.px(x, y, rc("tarmac", 1 if fh % 3 == 0 else 0))
            else:
                # Coursed shadowy rear dungeon wall
                cy = (y - 8) % 4
                cx_m = (x + (3 if ((y - 8) // 4) % 2 else 0)) % 6
                if cy == 3 or cx_m == 0:
                    base.px(x, y, rc("kuro", 0))
                else:
                    base.px(x, y, rc("kuro", 2 if cy == 0 else 1))

    # Interior props inside left bay (x=8..20 — 100% static inside Cols 0..1!):
    # (a) Hanging iron wall shackles & chains (x=11..18, y=9..17)
    base.rect(14, 9, 15, 10, rc("steel", 4))
    for dy in range(1, 5):
        base.px(14 - (dy // 2), 9 + dy, rc("steel", 4 if dy % 2 == 0 else 3))
        base.px(15 + (dy // 2), 9 + dy, rc("steel", 4 if dy % 2 == 0 else 3))
    base.frame(11, 14, 13, 16, rc("steel", 5))
    base.px(12, 15, rc("kuro", 0))
    base.frame(16, 14, 18, 16, rc("steel", 4))
    base.px(17, 15, rc("kuro", 0))

    # (b) Low stone prisoner bench (x=8..16, y=20..24) + bright golden-straw heap (x=11..20, y=22..27)
    base.rect(8, 20, 16, 21, rc("ibushi", 4))
    base.hline(8, 15, 20, rc("ibushi", 5))
    base.rect(8, 22, 10, 25, rc("ibushi", 3))
    base.rect(14, 22, 16, 25, rc("ibushi", 2))
    straw_pts = [
        (12, 19, 4), (13, 19, 5), (15, 19, 3),
        (11, 20, 3), (12, 20, 5), (13, 20, 4), (15, 20, 4), (16, 20, 3),
        (13, 23, 4), (15, 23, 5), (16, 23, 4), (17, 23, 3),
        (12, 24, 3), (13, 24, 5), (14, 24, 4), (15, 24, 5), (16, 24, 4), (17, 24, 4), (18, 24, 3),
        (11, 25, 3), (12, 25, 4), (13, 25, 5), (15, 25, 4), (16, 25, 5), (17, 25, 3), (18, 25, 4), (19, 25, 2),
        (9, 26, 2), (11, 26, 4), (12, 26, 3), (13, 26, 4), (15, 26, 3), (16, 26, 4), (17, 26, 3), (19, 26, 3),
    ]
    for sx, sy, s_idx in straw_pts:
        base.px(sx, sy, rc("straw", s_idx))

    # 3. Heavy Coursed Dark-Grey Dungeon Masonry Piers & Threshold
    for px0, px1 in ((1, 7), (21, 23), (41, 46)):
        fill_ashlar(
            base, px0, 8, px1, 29, ramp="ibushi", base=3, course_h=4, block_w=5, seed=px0 + 11, contour=False
        )
        base.vline(px0, 8, 29, rc("ibushi", 0))
        base.vline(px1, 8, 29, rc("ibushi", 0))
        if px1 - px0 >= 3:
            base.vline(px0 + 1, 9, 28, rc("ibushi", 4))

    for x in range(7, 42):
        if not (21 <= x <= 23):
            base.px(x, 8, rc("ibushi", 3 if x % 6 != 0 else 1))
            base.px(x, 9, rc("ibushi", 1))
        base.px(x, 28, rc("pavement", 3 if x % 5 != 0 else 2))
        base.px(x, 29, rc("pavement", 1))

    for mx, my, mi in ((2, 27, 2), (3, 28, 3), (6, 27, 2), (21, 27, 2), (22, 28, 1), (43, 27, 2), (44, 28, 3)):
        base.px(mx, my, rc("moss", mi))

    # 4. Crisp 1px Forged Iron Cell Grille (x=10, 14, 18) so shackles/bench/straw read clearly!
    for gy in (12, 23):
        base.hline(8, 20, gy, rc("kuro", 2))
    for bx in (10, 14, 18):
        base.vline(bx, 9, 27, rc("steel", 3))
        base.px(bx, 12, rc("steel", 5))
        base.px(bx, 23, rc("steel", 4))

    # Central iron cell door (x=24..31 — ends at x=31 so entire gate stays in Col 1!)
    base.frame(24, 9, 31, 28, rc("kuro", 2))
    for gy in (13, 23):
        base.hline(24, 31, gy, rc("steel", 2))
    for bx in (26, 29):
        base.vline(bx, 9, 28, rc("steel", 4 if bx == 26 else 3))
        base.px(bx, 13, rc("steel", 5))
    base.rect(29, 17, 31, 20, rc("steel", 3))
    base.frame(29, 17, 31, 20, rc("kuro", 0))
    base.px(30, 18, rc("yellow", 4))
    base.px(30, 19, rc("kuro", 0))

    # Right cell alcove (`x=32..40`, strictly inside Col 2!) housing the wall-mounted tallow candle
    # Static forged iron sconce cup & dripping cream tallow candle at x=35..39, y=15..21
    base.hline(35, 39, 19, rc("steel", 3))
    base.hline(36, 38, 20, rc("kuro", 1))
    base.vline(39, 18, 21, rc("kuro", 1))  # Wall bracket arm bolted to right pier
    base.rect(36, 15, 38, 18, rc("cream", 5))
    base.vline(38, 15, 18, rc("cream", 3))
    base.px(36, 17, rc("cream", 6))  # Wax drip
    # Outer grille bar at x=33 framing the candle alcove (static bar shaft; warm glint added per frame)
    base.vline(33, 9, 27, rc("steel", 2))
    base.vline(34, 9, 27, rc("kuro", 0))

    # 5. Build 8 frames — candle glow & flame strictly at x in 33..43 (Col 2 ONLY!)
    flame_tips = [
        (37, 11, 4),
        (37, 10, 5),
        (36, 11, 4),
        (37, 11, 4),
        (38, 11, 4),
        (37, 10, 5),
        (37, 12, 3),
        (36, 11, 4),
    ]
    frames: list[Canvas] = []
    for f_idx in range(n_frames):
        cv = base.clone()
        tip_x, tip_y, reach = flame_tips[f_idx]

        # Warm flickering amber halo on rear wall & right stone pier (strictly x >= 33!)
        for y in range(9, 22):
            for x in range(33, 44):
                d = math.hypot(x - 37.0, (y - 13.5) * 0.9)
                if d > reach + 1.4:
                    continue
                cur = cv.get(x, y)
                # Keep wax candle & iron sconce solid; tint surrounding dark masonry & bar edge
                if 36 <= x <= 38 and 15 <= y <= 18:
                    continue
                if 35 <= x <= 39 and 19 <= y <= 20:
                    continue
                if x == 33:
                    if d <= reach + 0.5:
                        cv.px(x, y, rc("orange", 3 if d > 3.2 else 4))
                    continue
                if x >= 41:
                    if cur != rc("ibushi", 0) and d <= reach + 0.8:
                        cv.px(x, y, rc("cha", 4 if d < 3.6 else 3))
                    continue
                # Rear alcove stone glow (x=35..40)
                if d < 2.6:
                    cv.px(x, y, rc("orange", 3))
                elif d < 4.0:
                    cv.px(x, y, rc("cha", 3))
                else:
                    cv.px(x, y, rc("cha", 2))

        # Crisp candle wick & teardrop tallow flame (x=36..38, y=10..14)
        cv.px(37, 14, rc("orange", 3))
        cv.hline(36, 38, 13, rc("orange", 4))
        cv.px(37, 13, rc("white", 6))
        cv.hline(36, 38, 12, rc("yellow", 4))
        cv.px(37, 12, rc("yellow", 5))
        cv.px(tip_x, 11, rc("yellow", 5 if tip_y == 10 else 4))
        if tip_y == 10:
            cv.px(tip_x, 10, rc("orange", 4))
        # Tiny rising warm ember on peak frames
        if f_idx in (1, 5):
            cv.px(tip_x, 9, rc("red", 3))

        frames.append(cv)

    # Verify mathematically that ALL 4 cells in left 2 columns (x=0..31) are 100% static!
    for cy in range(2):
        for cx in range(2):
            ref = [row[cx * 16 : (cx + 1) * 16] for row in frames[0].buf[cy * 16 : (cy + 1) * 16]]
            for f in frames[1:]:
                cur = [row[cx * 16 : (cx + 1) * 16] for row in f.buf[cy * 16 : (cy + 1) * 16]]
                assert cur == ref, f"Dungeon cell left column ({cx},{cy}) mutated!"

    save_png_kit("bd-v6-stone-dungeon-cell", frames, rep_frame=2)


# ==============================================================================
# 5. bd-v6-crimson-lance-barricade (3x2 = 48x32px, 12 frames, center motes)
# ==============================================================================


def _draw_crimson_lance(
    cv: Canvas,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    half_w: float,
) -> None:
    """Sculpt a faceted 3D blood-crimson crystal magic lance with razor specular ridge & barbs."""
    dx = x1 - x0
    dy = y1 - y0
    length = math.hypot(dx, dy)
    ux, uy = dx / length, dy / length
    nx, ny = -uy, ux  # Normal pointing toward top-right (sunlit upper facet is -nx, -ny!)

    xmin = max(0, int(math.floor(min(x0, x1) - half_w - 3)))
    xmax = min(cv.w - 1, int(math.ceil(max(x0, x1) + half_w + 3)))
    ymin = max(0, int(math.floor(min(y0, y1) - half_w - 3)))
    ymax = min(cv.h - 1, int(math.ceil(max(y0, y1) + half_w + 3)))

    for y in range(ymin, ymax + 1):
        for x in range(xmin, xmax + 1):
            px_d = x - x0
            py_d = y - y0
            along = px_d * ux + py_d * uy
            perp = px_d * nx + py_d * ny
            if along < -1.0 or along > length + 1.0:
                continue
            t = max(0.0, min(1.0, along / length))
            # Jagged crystal profile: tapered tail, flared barbed collar at t~0.24, sharp spear point
            if t < 0.18:
                prof = 0.25 + 0.75 * (t / 0.18)
            elif 0.20 <= t <= 0.30:
                prof = 1.28 - abs(t - 0.25) * 3.5
            elif 0.52 <= t <= 0.60:
                prof = 1.12 - abs(t - 0.56) * 2.0
            else:
                prof = max(0.12, (1.0 - t) * 1.25 if t > 0.30 else 1.0)
            w_here = half_w * prof
            if abs(perp) > w_here + 0.45:
                continue

            # Material-colored crimson crystal facets:
            # perp < 0 is upper/sunlit facet, perp ~ 0 is bright pink specular ridge, perp > 0 is deep crimson shadow
            if abs(perp) > w_here - 0.35:
                cv.px(x, y, rc("maple", 0 if perp >= 0 else 1))
            elif abs(perp) <= 0.52 and 0.08 < t < 0.90:
                cv.px(x, y, rc("pink", 5 if t < 0.55 else 4))
            elif perp < 0:
                cv.px(x, y, rc("red", 4 if abs(perp) < w_here * 0.55 else 3))
            else:
                cv.px(x, y, rc("maple", 3 if abs(perp) < w_here * 0.55 else 2))


def build_crimson_lance_barricade() -> None:
    w, h, n_frames = 48, 32, 12
    base = Canvas(w, h)

    # Grounded rubble & barricade contact shadow
    draw_ground_shadow(base, 24.0, 27.5, 20.5, 3.2)

    # 1. Shattered Courtyard Stone Parapet (`x=3..44, y=12..28`)
    # Intact left stone parapet section (x=4..16, y=12..27) with 3/4 stone coping
    fill_ashlar(base, 4, 15, 16, 27, ramp="stone", base=4, course_h=4, block_w=6, seed=19)
    # 3/4 Top stone coping on left pier
    base.rect(3, 12, 14, 15, rc("stone", 5))
    base.hline(4, 13, 12, rc("white", 5))
    base.hline(4, 13, 15, rc("stone", 6))
    base.frame(3, 12, 14, 15, rc("stone", 0))

    # Breached shattered center parapet (x=15..34, y=18..28) — jagged broken V-notch!
    jagged_top = [16, 17, 19, 20, 22, 21, 23, 22, 20, 21, 19, 18, 19, 17, 16, 17, 16, 15, 15, 16]
    for idx_x, x in enumerate(range(15, 35)):
        top_y = jagged_top[idx_x]
        for y in range(top_y, 28):
            hv = hash2d(x, y, 73)
            if y == top_y:
                base.px(x, y, rc("stone", 0))
            elif y == top_y + 1:
                base.px(x, y, rc("stone", 5 if x % 3 != 0 else 6))
            elif (y - 15) % 4 == 3 or (x + ((y // 4) % 2) * 3) % 6 == 0:
                base.px(x, y, rc("stone", 1))
            else:
                base.px(x, y, rc("stone", 3 + (hv % 2)))
        base.px(x, 28, rc("stone", 0))

    # Cracked right stone parapet pier (x=34..44, y=13..28)
    fill_ashlar(base, 34, 16, 44, 28, ramp="stone", base=3, course_h=4, block_w=6, seed=83)
    base.rect(35, 13, 44, 16, rc("stone", 5))
    base.hline(36, 43, 13, rc("stone", 6))
    base.frame(35, 13, 44, 16, rc("stone", 0))
    # Fracture crack down right pier
    base.line(37, 16, 39, 24, rc("stone", 0))

    # Scattered shattered limestone rubble chunks in foreground (y=25..30)
    rubble_boxes = [(7, 26, 11, 29), (16, 26, 20, 29), (26, 27, 31, 30), (35, 26, 39, 29)]
    for rx0, ry0, rx1, ry1 in rubble_boxes:
        base.rect(rx0, ry0, rx1, ry1, rc("stone", 4))
        base.hline(rx0 + 1, rx1 - 1, ry0, rc("stone", 6))
        base.frame(rx0, ry0, rx1, ry1, rc("stone", 0))

    # 2. Four Jagged Solidified Blood-Crimson Crystal Magic Lances Piercing Diagonally (varied angles/lengths!)
    lances = [
        (2.0, 6.0, 15.0, 21.0, 1.9),    # Lance 1: low-angle left flank crystal lance
        (11.0, 1.0, 25.0, 27.0, 2.8),   # Lance 2: massive central hero crystal lance!
        (22.0, 3.0, 32.0, 22.0, 2.1),   # Lance 3: steeper upper-center crystal lance
        (33.0, 5.0, 41.0, 25.0, 1.9),   # Lance 4: steep right-pier impaling lance
    ]
    for lx0, ly0, lx1, ly1, hw in lances:
        _draw_crimson_lance(base, lx0, ly0, lx1, ly1, hw)
        # Glowing crimson crystal impact splinters where lance pierces masonry
        ix, iy = int(round(lx1)), int(round(ly1))
        cv_pts = [
            (ix - 2, iy - 1, rc("red", 4)),
            (ix - 1, iy, rc("pink", 4)),
            (ix, iy, rc("maple", 1)),
            (ix + 1, iy - 1, rc("red", 3)),
            (ix - 1, iy + 1, rc("maple", 2)),
        ]
        for px_i, py_i, pc in cv_pts:
            base.px(px_i, py_i, pc)

    # Secondary sharp crimson crystal barbs jutting at impact breach
    base.line(22, 22, 19, 18, rc("red", 4))
    base.px(19, 18, rc("pink", 5))
    base.line(29, 21, 31, 17, rc("red", 4))
    base.px(31, 17, rc("pink", 4))

    # 3. Build 12 frames — dissipating crimson mana motes STRICTLY in center column (x=16..31)!
    # Outer 4 cells ((0,0),(0,1),(2,0),(2,1)) stay 100% byte-identical static!
    mote_tracks = [
        (18, 17, 7, 0),
        (21, 14, 8, 2),
        (24, 21, 9, 4),
        (27, 16, 8, 6),
        (19, 23, 7, 8),
        (29, 19, 9, 10),
        (23, 11, 7, 5),
    ]
    frames: list[Canvas] = []
    for f_idx in range(n_frames):
        cv = base.clone()

        # Subtle traveling specular mana pulse along Lance 2 & Lance 3 inside x=17..30
        u_pulse = f_idx / float(n_frames)
        px_l2 = int(round(17 + u_pulse * 8))
        py_l2 = int(round(11 + u_pulse * 13))
        if 17 <= px_l2 <= 30:
            cv.px(px_l2, py_l2, rc("white", 6))
            cv.px(px_l2, py_l2 - 1, rc("pink", 5))

        for mx0, my0, rise, ph_off in mote_tracks:
            age = (f_idx + ph_off) % n_frames
            if age >= 9:
                continue  # Dissolve cleanly for 3 frames before re-spawning on crystal facet
            prog = age / 8.0
            sway = int(round(math.sin(prog * math.pi * 1.5 + ph_off) * 1.2))
            mx = max(16, min(31, mx0 + sway))
            my = max(1, my0 - int(round(prog * rise)))
            if age <= 2:
                cv.px(mx, my, rc("pink", 5))
                if my + 1 < 31:
                    cv.px(mx, my + 1, rc("red", 4))
            elif age <= 5:
                cv.px(mx, my, rc("red", 4))
            else:
                cv.px(mx, my, rc("maple", 3))

        frames.append(cv)

    # Verify outer 4 cells are 100% static!
    st, tot = _count_static_cells(frames)
    assert st == 4, f"Expected 4/6 outer cells static on crimson barricade, got {st}/{tot}"
    save_png_kit("bd-v6-crimson-lance-barricade", frames, rep_frame=2)


# ==============================================================================
# 6. bd-v6-peace-envoy-carriage (4x2 = 64x32px, 8 frames, pulsing lanterns)
# ==============================================================================


def _draw_spoked_wheel(
    cv: Canvas,
    cx: int,
    cy: int,
    r: float,
    *,
    foreground: bool = True,
) -> None:
    """Sculpt an aristocratic black-iron & gilded-wood spoked coach wheel."""
    tire_c = rc("kuro", 0)
    rim_hi = rc("yellow", 4 if foreground else 2)
    rim_sh = rc("yellow", 2 if foreground else 1)
    spoke_c = rc("yellow", 3 if foreground else 1)

    # Void interior slightly dark under coach chassis, then spokes, rim & tire
    cv.disc(cx, cy, r - 1.2, rc("kuro", 1) if not foreground else rc("pavement", 1))
    # Clear lower half of foreground wheel openings to show crisp spokes against shadow/ground
    if foreground:
        for y in range(cy - int(r), cy + int(r) + 1):
            for x in range(cx - int(r), cx + int(r) + 1):
                d = math.hypot(x - cx, y - cy)
                if d < r - 1.3 and y > 22:
                    cv.px(x, y, rc("ink", 0) if y >= 27 else rc("kuro", 1))

    # 8 radial spokes (orthogonal + diagonal)
    ri = int(round(r - 1.3))
    cv.hline(cx - ri, cx + ri, cy, spoke_c)
    cv.vline(cx, cy - ri, cy + ri, spoke_c)
    rd = max(1, int(round(ri * 0.7)))
    cv.line(cx - rd, cy - rd, cx + rd, cy + rd, spoke_c)
    cv.line(cx - rd, cy + rd, cx + rd, cy - rd, spoke_c)

    # Gilded wooden felloe rim + iron tire outer ring
    for y in range(cy - int(r) - 1, cy + int(r) + 2):
        for x in range(cx - int(r) - 1, cx + int(r) + 2):
            d = math.hypot(x - cx, y - cy)
            if r - 0.55 <= d <= r + 0.45:
                cv.px(x, y, tire_c)
            elif r - 1.45 <= d < r - 0.55:
                cv.px(x, y, rim_hi if (x + y < cx + cy) else rim_sh)

    # Brass axle hubcap
    cv.rect(cx - 1, cy - 1, cx + 1, cy + 1, rc("yellow", 5 if foreground else 3))
    cv.px(cx + 1, cy + 1, rc("yellow", 2))


def build_peace_envoy_carriage() -> None:
    w, h, n_frames = 64, 32, 8
    base = Canvas(w, h)

    # 1. Grounded contact shadow beneath four-wheeled coach (x=8..58, y=27..30)
    draw_ground_shadow(base, 34.0, 28.2, 25.0, 2.2)

    # 2. Far-side (background) wheels peeking in 3/4 depth
    _draw_spoked_wheel(base, 13, 23, 4.0, foreground=False)
    _draw_spoked_wheel(base, 45, 22, 4.8, foreground=False)

    # 3. Wrought-iron undercarriage chassis beam & scrolled golden C-springs
    base.hline(12, 54, 22, rc("kuro", 1))
    base.hline(12, 54, 23, rc("kuro", 0))
    # Front hitch tongue / draft pole extending left (x=2..11, y=20..22)
    base.line(2, 20, 11, 22, rc("kuro", 2))
    base.line(2, 21, 11, 23, rc("kuro", 0))
    base.rect(2, 20, 3, 21, rc("yellow", 4))  # Gilded hitch ring
    base.px(6, 20, rc("yellow", 3))
    # Rear scrolled golden leaf-spring (x=51..58, y=18..23)
    base.line(52, 22, 57, 19, rc("yellow", 3))
    base.px(57, 18, rc("yellow", 4))
    base.px(58, 19, rc("kuro", 0))

    # 4. Raised Front Coachman's Box Seat (x=9..21, y=12..21, facing left)
    # Curved splash dashboard & footrest at x=9..12
    base.vline(9, 14, 20, rc("kuro", 0))
    base.vline(10, 14, 21, rc("yellow", 4))
    base.rect(11, 17, 20, 21, rc("kuro", 2))
    base.hline(11, 20, 21, rc("kuro", 0))
    # Tufted crimson-velvet driver bench & side armrest
    base.rect(13, 13, 20, 16, rc("maple", 2))
    base.hline(13, 19, 13, rc("maple", 4))
    base.hline(13, 19, 14, rc("pink", 2))
    base.frame(14, 15, 19, 17, rc("yellow", 3))

    # 5. Rear Lacquered Envoy Trunk on Luggage Rack (x=53..60, y=13..20)
    base.rect(53, 13, 60, 19, rc("kuro", 2))
    base.hline(54, 59, 13, rc("kawara", 4))  # 3/4 top of trunk
    base.hline(54, 59, 14, rc("kuro", 4))
    base.frame(53, 13, 60, 20, rc("kuro", 0))
    # Leather straps & brass buckles
    for sx in (55, 58):
        base.vline(sx, 13, 19, rc("cha", 3))
        base.px(sx, 16, rc("yellow", 4))

    # 6. Grand Enclosed Lacquered Black-and-Gold Coach Cabin (x=20..53, y=4..23)
    # (a) Ornate wrought-gold roof crest rail & corner finials (y=3..5)
    base.hline(23, 51, 3, rc("yellow", 4))
    for rx in range(23, 52, 3):
        base.px(rx, 4, rc("yellow", 3))
    for fx in (22, 37, 52):
        base.vline(fx, 2, 4, rc("yellow", 5))

    # (b) 3/4 Domed Glossy Black-Lacquered Roof Top Plane (x=21..52, y=5..10 — ~30% visible top!)
    for y in range(5, 11):
        inset = 2 if y == 5 else (1 if y == 6 else 0)
        xl, xr = 21 + inset, 52 - inset
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 5:
                base.px(x, y, rc("kuro", 0))
            elif y == 6:
                base.px(x, y, rc("kawara", 4 if x < 40 else 3))  # Glossy obsidian lacquer sheen
            elif y == 7:
                base.px(x, y, rc("kuro", 3 if x < 38 else 2))
            elif y in (8, 9):
                base.px(x, y, rc("kuro", 2 if (x + y) % 5 != 0 else 1))
            else:
                # Crisp 1px gold eave pinstripe separating 3/4 roof top from vertical side face
                base.px(x, y, rc("yellow", 4 if x < 42 else 3))

    # (c) Curved Aristocratic Mirror-Black Lacquered Cabin Body (x=20..53, y=11..23)
    for y in range(11, 24):
        in_bot = 2 if y == 23 else (1 if y >= 21 else 0)
        xl, xr = 20 + in_bot, 53 - in_bot
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 23:
                base.px(x, y, rc("kuro", 0))
            elif y == 17 and (x % 2 == 0 or 33 <= x <= 41):
                # Delicate gilded waist pinstripe
                base.px(x, y, rc("yellow", 4 if x < 42 else 3))
            elif y == 22 and (24 <= x <= 49):
                # Lower gold rocker trim
                base.px(x, y, rc("yellow", 3))
            elif x in (33, 41) and 11 <= y <= 21:
                # Slender gold coach door frame seams
                base.px(x, y, rc("yellow", 3 if y < 18 else 2))
            elif y < 17:
                base.px(x, y, rc("kuro", 2 if x < 37 else 1))
            else:
                # Deep mirror-black lower lacquer panels with subtle diagonal sheen
                gloss = (x - y == 14) or (x - y == 26)
                base.px(x, y, rc("kawara", 2) if gloss else rc("kuro", 1 if y < 19 else 0))

    # Gilded corner scrollwork accents on the black lacquer panels
    for gx, gy in ((22, 18), (23, 19), (51, 18), (50, 19)):
        base.px(gx, gy, rc("yellow", 3))

    # (d) Three Arched/Framed Cabin Windows (left, door, right) with Crimson-Purple Velvet Curtains!
    for wx0, wx1 in ((25, 31), (35, 39), (43, 50)):
        base.hline(wx0, wx1, 11, rc("yellow", 4))
        base.hline(wx0, wx1, 16, rc("kuro", 3))
        for wy in range(12, 16):
            for wx in range(wx0, wx1 + 1):
                edge = min(wx - wx0, wx1 - wx)
                if edge == 0:
                    base.px(wx, wy, rc("maple", 4 if wy < 14 else 3))
                elif edge == 1 and (wx1 - wx0 >= 6) and wy <= 14:
                    base.px(wx, wy, rc("pink", 2 if wy == 12 else 1))
                elif edge == 1 and (wx1 - wx0 >= 6) and wy == 15:
                    base.px(wx, wy, rc("yellow", 4))
                else:
                    base.px(wx, wy, rc("glass", 2) if (wx + wy) == (wx0 + 15) else rc("ink", 0))

    # (e) Central Coach Door Crest Medallion & Brass Boarding Step (x=34..40)
    base.rect(36, 18, 38, 20, rc("maple", 3))
    base.frame(35, 18, 39, 20, rc("yellow", 4))
    base.px(37, 19, rc("yellow", 5))
    base.px(39, 16, rc("yellow", 5))  # Gold door handle
    # Folding brass boarding step below door
    base.hline(35, 39, 24, rc("yellow", 4))
    base.hline(35, 39, 25, rc("kuro", 0))

    # 7. Foreground Spoked Gold-Rimmed Wheels (front steering r=4.6 at (16,25), grand rear r=5.6 at (48,24))
    _draw_spoked_wheel(base, 16, 25, 4.6, foreground=True)
    _draw_spoked_wheel(base, 48, 24, 5.6, foreground=True)

    # 8. Static Brass Brackets for Twin Coach Lanterns inside x=16..24, y=10..20
    # Far-left bulkhead lantern housing (x=17..19, y=10..14) + Foreground bulkhead lantern (x=20..23, y=12..18)
    base.hline(17, 19, 10, rc("kuro", 0))
    base.px(18, 9, rc("yellow", 4))  # Static finial above y=10
    base.hline(20, 23, 12, rc("yellow", 4))
    base.px(21, 11, rc("yellow", 5))
    base.hline(20, 23, 18, rc("kuro", 0))
    base.px(21, 19, rc("yellow", 3))

    # 9. Build 8 frames — ONLY twin coach lanterns at x=16..24, y=10..20 pulse violet <-> amber!
    # Notice x=16..24 is 100% inside Column 1 (x=16..31), so Columns 0, 2, 3 (6/8 cells) are 100% static!
    # Even better: y=10..20 spans Row 0 & Row 1 of Column 1 ONLY -> 6/8 cells 100% byte-identical!
    pulse_modes = [
        # (core_c, inner_c, rim_c, halo_level)
        (rc("white", 6), rc("pink", 4), rc("pink", 2), 1),
        (rc("pink", 5), rc("pink", 4), rc("ink", 2), 2),
        (rc("white", 6), rc("pink", 5), rc("pink", 3), 3),   # rep_frame=2: vivid violet-amber surge!
        (rc("yellow", 5), rc("pink", 4), rc("orange", 4), 2),
        (rc("yellow", 5), rc("yellow", 4), rc("orange", 3), 2),
        (rc("white", 6), rc("yellow", 5), rc("yellow", 3), 3),
        (rc("yellow", 5), rc("pink", 4), rc("pink", 2), 2),
        (rc("pink", 5), rc("pink", 3), rc("ink", 2), 1),
    ]
    frames: list[Canvas] = []
    for f_idx in range(n_frames):
        cv = base.clone()
        c_core, c_in, c_rim, halo = pulse_modes[f_idx]

        # Far-side lantern glass (x=17..19, y=11..13)
        cv.rect(17, 11, 19, 13, c_rim)
        cv.px(18, 11, c_in)
        cv.px(18, 12, c_core)
        cv.hline(17, 19, 14, rc("yellow", 3))

        # Foreground ornate lantern glass (x=20..23, y=13..17)
        cv.rect(20, 13, 23, 17, c_rim)
        cv.rect(21, 14, 22, 16, c_in)
        cv.px(21, 14, c_core)
        cv.px(22, 15, rc("yellow", 5) if f_idx % 2 == 0 else rc("pink", 5))
        # Gilded corner cage bars on foreground lantern
        cv.vline(20, 13, 17, rc("yellow", 3))
        cv.vline(23, 13, 17, rc("kuro", 0))

        # Localized eerie aura reflections strictly clamped inside [x=16..24, y=10..20]
        if halo >= 2:
            cv.px(16, 12, rc("pink", 3) if f_idx < 4 else rc("yellow", 3))
            cv.px(19, 19, rc("pink", 2) if f_idx < 4 else rc("orange", 3))
            cv.px(24, 15, c_in)
        if halo >= 3:
            cv.px(16, 11, c_in)
            cv.px(16, 13, c_rim)
            cv.px(24, 14, c_core)
            cv.px(24, 16, c_rim)
            cv.px(22, 20, c_rim)

        frames.append(cv)

    st, tot = _count_static_cells(frames)
    assert st == 6, f"Expected 6/8 cells static on peace envoy carriage, got {st}/{tot}"
    save_png_kit("bd-v6-peace-envoy-carriage", frames, rep_frame=2)


# ==============================================================================
# Batch Entrypoint & 4x Visual QA Contact Sheet
# ==============================================================================


def _write_qa_sheet(out_path: Path) -> None:
    """Render a 4x nearest-neighbor QA contact sheet showing f0, f2 (rep), and mid-frame."""
    kit_ids = [
        ("bd-v6-bld-noble-ballroom-hall", [0, 2, 5]),
        ("bd-v6-obedience-scales-altar", [0, 2, 5]),
        ("bd-v6-headless-armor-platoon", [0, 2, 4]),
        ("bd-v6-stone-dungeon-cell", [0, 2, 5]),
        ("bd-v6-crimson-lance-barricade", [0, 2, 6]),
        ("bd-v6-peace-envoy-carriage", [0, 2, 5]),
    ]
    from ogv2_craft_v6 import KIT_FRAMES_DIR

    scale = 4
    pad = 16
    rows_imgs: list[tuple[str, list[Image.Image]]] = []
    max_row_w = 0
    total_h = pad
    for kid, f_list in kit_ids:
        ims = []
        for fi in f_list:
            im = Image.open(KIT_FRAMES_DIR / f"{kid}-f{fi}.png").convert("RGBA")
            ims.append(im.resize((im.width * scale, im.height * scale), Image.Resampling.NEAREST))
        row_w = pad + sum(i.width + pad for i in ims)
        max_row_w = max(max_row_w, row_w)
        total_h += ims[0].height + 26 + pad
        rows_imgs.append((kid, ims))

    sheet = Image.new("RGBA", (max(640, max_row_w), total_h), (34, 32, 46, 255))
    dr = ImageDraw.Draw(sheet)
    cy = pad
    for kid, ims in rows_imgs:
        dr.text((pad, cy), kid, fill=(238, 234, 224, 255))
        cy += 20
        cx = pad
        for im in ims:
            # Subtle checker backing to verify crisp binary silhouette & zero halos
            for by in range(0, im.height, 8):
                for bx in range(0, im.width, 8):
                    bg = (52, 50, 68, 255) if ((bx // 8 + by // 8) % 2 == 0) else (44, 42, 58, 255)
                    dr.rectangle([cx + bx, cy + by, cx + bx + 7, cy + by + 7], fill=bg)
            sheet.alpha_composite(im, (cx, cy))
            cx += im.width + pad
        cy += ims[0].height + pad

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path)


def build_all() -> None:
    build_noble_ballroom_hall()
    build_obedience_scales_altar()
    build_headless_armor_platoon()
    build_stone_dungeon_cell()
    build_crimson_lance_barricade()
    build_peace_envoy_carriage()


if __name__ == "__main__":
    build_all()
    if "--qa" in sys.argv:
        _write_qa_sheet(Path("/tmp/w03_v6_qa.png"))
