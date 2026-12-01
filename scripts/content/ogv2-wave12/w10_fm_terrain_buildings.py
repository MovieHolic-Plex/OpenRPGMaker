#!/usr/bin/env python3
"""Wave 1+2 Worker W10 — `farm-valley` NEW Theme: Terrains (6) & Farm Buildings/Structures (8).

Authors 6 toroidal-seamless 4x4 low-contrast Beodeul-grade ground tiles (`place="ground"`)
and 8 flagship 3/4 top-down pastoral buildings & structures strictly locked to `fable-city.json`.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

SCRIPT_DIR = Path(__file__).resolve().parent
ROOT = SCRIPT_DIR.parents[2]
sys.path.insert(0, str(SCRIPT_DIR))
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from _pal import Canvas, c, verify_and_publish  # noqa: E402
from objectgen_v2.palette import verify_sprite  # noqa: E402


def _h2(x: int, y: int, seed: int = 0) -> int:
    """Deterministic periodic-safe integer hash."""
    v = (x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)
    v = ((v >> 13) ^ v) * 1274126177
    return (v ^ (v >> 16)) & 0xFFFF


# ==============================================================================
# PART 1: 6 SEAMLESS 4x4 (64x64) LOW-CONTRAST GROUND TILES
# ==============================================================================


def build_meadow_grass() -> Canvas:
    """`fm-ter-meadow-grass` (4x4): ONLY `lawn[2..4]` + `moss[3]`, 2-4px leaf clusters, dL<=11, adj<=1.8."""
    cv = Canvas(4, 4, bg=c("lawn", 3))
    w, h = cv.w, cv.h

    def put_wrap(x0: int, y0: int, run_w: int, run_h: int, col: tuple[int, int, int, int]) -> None:
        for dy in range(run_h):
            yy = (y0 + dy) % h
            for dx in range(run_w):
                cv.px((x0 + dx) % w, yy, col)

    # Soft horizontal 3-4px Beodeul-737 grass-blade runs (16x16 & 64x64 toroidal seamless)
    # Layer 1: cool shadow grass pockets (`lawn[2]`)
    for gy in range(0, 64, 4):
        row_shift = ((gy // 4) * 11) % 16
        for gx in range(0, 64, 16):
            jitter_x = _h2(gx // 16, gy // 4, 11) % 5
            px0 = (gx + row_shift + jitter_x) % 64
            rw = 3 + (_h2(gx, gy, 17) % 2)  # 3..4px
            put_wrap(px0, gy, rw, 1, c("lawn", 2))
            if _h2(gx, gy, 23) % 3 == 0:
                put_wrap(px0 + 1, gy + 1, rw - 1, 1, c("lawn", 2))

    # Layer 2: sunlit upper leaf tufts (`lawn[4]`) tucked just above/beside shadow pockets
    for gy in range(0, 64, 4):
        row_shift = ((gy // 4) * 11 + 6) % 16
        for gx in range(0, 64, 16):
            jitter_x = _h2(gx // 16, gy // 4, 31) % 5
            px0 = (gx + row_shift + jitter_x) % 64
            rw = 2 + (_h2(gx, gy, 37) % 3)  # 2..4px
            put_wrap(px0, gy + 2, rw, 1, c("lawn", 4))
            if _h2(gx, gy, 41) % 2 == 0:
                put_wrap(px0 + 1, gy + 1, max(2, rw - 1), 1, c("lawn", 4))

    # Layer 3: warm meadow clover/herb accents (`moss[3]`) in 2-3px clusters
    for k in range(28):
        cx = (_h2(k, 3, 53) * 3) % 64
        cy = (_h2(k, 7, 59) * 5) % 64
        rw = 2 + (k % 2)
        put_wrap(cx, cy, rw, 1, c("moss", 3))
        if k % 3 == 0:
            put_wrap(cx + 1, cy + 1, 2, 1, c("moss", 3))

    return cv


def build_dirt_lane() -> Canvas:
    """`fm-ter-dirt-lane` (4x4): ONLY `earth[1..4]`, tamped ochre farm lane, dL<=14.5."""
    cv = Canvas(4, 4, bg=c("earth", 3))
    w, h = cv.w, cv.h

    def put_wrap(x0: int, y0: int, rw: int, rh: int, col: tuple[int, int, int, int]) -> None:
        for dy in range(rh):
            yy = (y0 + dy) % h
            for dx in range(rw):
                cv.px((x0 + dx) % w, yy, col)

    # Gentle tamped horizontal wheel-track bands & sun-warmed crown (toroidal in x & y)
    for y in range(h):
        band = (y + int(2.0 * math.sin(2.0 * math.pi * y / 32.0))) % 16
        for x in range(w):
            sway = (x // 4 + y // 2) % 8
            if band in (3, 4, 11, 12):
                # Subtle compacted wheel-rut mid-tone
                cv.px(x, y, c("earth", 2))
            elif band in (0, 1, 7, 8) and (sway in (1, 2, 3)):
                # Sun-baked crown patches
                cv.px(x, y, c("earth", 4))

    # Add 3-5px tamped loam patches (`earth[2]` & `earth[4]`) and tiny embedded grit (`earth[1]`)
    for k in range(44):
        px0 = _h2(k, 1, 71) % 64
        py0 = _h2(k, 2, 73) % 64
        rw = 3 + (k % 3)
        put_wrap(px0, py0, rw, 2 if k % 3 == 0 else 1, c("earth", 4 if k % 2 == 0 else 2))

    # Small low-contrast tamped pebbles (`earth[1]` buffered by `earth[2]` so adj_dl stays low)
    for k in range(18):
        px0 = (_h2(k, 5, 83) * 7) % 64
        py0 = (_h2(k, 9, 89) * 3) % 64
        put_wrap(px0 - 1, py0, 4, 2, c("earth", 2))
        put_wrap(px0, py0, 2, 1, c("earth", 1))

    return cv


def build_tilled_soil() -> Canvas:
    """`fm-ter-tilled-soil` (4x4): ONLY `earth[0..3]` horizontal 8px ridge rows, adj <= 2.6."""
    cv = Canvas(4, 4, bg=c("earth", 1))
    w, h = cv.w, cv.h

    # 8 ridges of 8px height (2 ridges per 16px tile), wrapping seamlessly at y=0/63 & x=0/63
    for y in range(h):
        row = y // 8
        ry = y % 8
        for x in range(w):
            # 4px clod buckets along x so horizontal transitions are infrequent and chunky
            clod = _h2((x + row * 6) // 4 % 16, row, 101) % 8
            if ry == 0:
                col = c("earth", 1)
            elif ry == 1:
                col = c("earth", 2 if clod < 5 else 1)
            elif ry == 2:
                col = c("earth", 3 if clod < 5 else 2)
            elif ry == 3:
                col = c("earth", 3 if clod < 6 else 2)
            elif ry == 4:
                col = c("earth", 2 if clod < 6 else 3)
            elif ry == 5:
                col = c("earth", 2 if clod < 4 else 1)
            elif ry == 6:
                col = c("earth", 1)
            else:
                # ry == 7: deep moist furrow shadow `earth[0]` in 4px clod runs (~45% of furrow)
                col = c("earth", 0 if clod < 3 else 1)
            cv.px(x, y, col)

    return cv


def build_cobble_yard() -> Canvas:
    """`fm-ter-cobble-yard` (4x4): ONLY `lane[0..4]` 8px rounded stone courses, dL<=14."""
    cv = Canvas(4, 4, bg=c("lane", 2))
    w, h = cv.w, cv.h

    # Course stone widths summing strictly to 64 -> guaranteed horizontal toroidal seamlessness
    widths_a = [12, 10, 14, 9, 11, 8]  # sum = 64
    widths_b = [9, 13, 10, 12, 9, 11]  # sum = 64

    for row in range(8):
        y0 = row * 8
        widths = widths_a if (row % 2 == 0) else widths_b
        shift = (row * 19) % 64
        cx = shift
        for si, sw in enumerate(widths):
            body_i = 2 if ((row + si) % 3 == 0) else 3
            for dy in range(8):
                yy = (y0 + dy) % h
                for dx in range(sw):
                    xx = (cx + dx) % w
                    # Soft rounded cobblestone mortar & bevel
                    is_top = dy == 0
                    is_bot = dy == 7
                    is_left = dx == 0
                    is_right = dx == sw - 1
                    is_corner = (dy in (1, 6)) and (dx in (1, sw - 2))
                    if is_bot and (dx % 3 != 1):
                        col = c("lane", 0)
                    elif is_top or is_left or is_right or is_bot:
                        col = c("lane", 1)
                    elif is_corner:
                        col = c("lane", 1)
                    elif dy == 1 and 2 <= dx <= sw - 3:
                        # Crisp Beodeul top-edge sunlit bevel (~partial)
                        col = c("lane", 4 if (dx + si) % 5 != 0 else 3)
                    elif dy == 6 and 2 <= dx <= sw - 3:
                        col = c("lane", 2)
                    else:
                        col = c("lane", body_i)
                    cv.px(xx, yy, col)
            cx += sw

    return cv


def build_stream_water() -> Canvas:
    """`fm-ter-stream-water` (4x4): ONLY `glass[2..4]` subtle ripples (`glass[3..4]`), dL<=16."""
    cv = Canvas(4, 4, bg=c("glass", 3))
    w, h = cv.w, cv.h

    def put_wrap(x0: int, y0: int, rw: int, rh: int, col: tuple[int, int, int, int]) -> None:
        for dy in range(rh):
            yy = (y0 + dy) % h
            for dx in range(rw):
                cv.px((x0 + dx) % w, yy, col)

    # Slender horizontal flowing creek-ripple glints (1px ribbons + gentle parallel offset tails)
    # Using `glass[3]` (L=49.96) + `glass[4]` (L=62.19) -> dL = 12.24 <= 16.0, adj ~ 1.15!
    rib_specs = [
        (3, 4, 13, 1), (26, 6, 10, 0), (47, 3, 12, 1),
        (13, 12, 14, 1), (39, 14, 11, 0), (57, 11, 9, 0),
        (2, 20, 11, 0), (22, 22, 14, 1), (49, 19, 12, 1),
        (10, 28, 13, 1), (35, 30, 12, 0), (55, 27, 10, 0),
        (5, 36, 12, 0), (28, 38, 14, 1), (50, 35, 11, 1),
        (15, 44, 13, 1), (41, 46, 12, 0), (58, 43, 8, 0),
        (3, 52, 14, 1), (25, 54, 11, 0), (47, 51, 13, 1),
        (12, 60, 11, 0), (36, 61, 13, 1),
    ]
    for rx, ry, rw, has_tail in rib_specs:
        put_wrap(rx, ry, rw, 1, c("glass", 4))
        if has_tail:
            put_wrap(rx + 4, ry + 2, max(4, rw - 6), 1, c("glass", 4))

    return cv


def build_pine_floor() -> Canvas:
    """`fm-ter-pine-floor` (4x4): ONLY `darkwood[4..5]` + `wood[3..5]`, warm pine planks, dL<=16."""
    # Using `darkwood[5]` (46.12), `wood[4]` (48.70), `wood[5]` (57.70) -> dL = 11.58 <= 16.0!
    cv = Canvas(4, 4, bg=c("wood", 4))
    w, h = cv.w, cv.h

    plank_sets = [
        [22, 20, 22],  # sum = 64
        [18, 24, 22],
    ]
    for row in range(8):
        y0 = row * 8
        widths = plank_sets[row % 2]
        shift = (row * 21) % 64
        cx = shift
        for pi, pw in enumerate(widths):
            warm_plank = (row + pi) % 2 == 0
            knot_x = 5 + ((row * 5 + pi * 7) % max(4, pw - 9))
            for dy in range(8):
                yy = (y0 + dy) % h
                for dx in range(pw):
                    xx = (cx + dx) % w
                    if dy == 7 or dx == 0:
                        # Soft low-contrast board seam (`darkwood[5]`, buffered by `wood[4]`)
                        col = c("darkwood", 5)
                    elif dy == 0 or dy == 6 or dx == 1 or dx == pw - 1:
                        col = c("wood", 4)
                    elif dy == 1 and 2 <= dx <= pw - 2:
                        col = c("wood", 5)
                    else:
                        # Horizontal woodgrain ribbons along `dx` (authentic pine plank grain!)
                        if warm_plank:
                            is_grain_shadow = (dy == 4 and 4 <= dx <= pw - 5) or (dy == 3 and knot_x <= dx <= knot_x + 2)
                            col = c("wood", 4 if is_grain_shadow else 5)
                        else:
                            is_grain_hi = (dy in (2, 4) and 3 <= dx <= pw - 4)
                            col = c("wood", 5 if is_grain_hi else 4)
                    cv.px(xx, yy, col)
            cx += pw

    return cv


# ==============================================================================
# PART 2: SHARED ARCHITECTURAL HELPERS FOR 3/4 FARM VALLEY BUILDINGS
# ==============================================================================


def draw_stone_plinth(cv: Canvas, x0: int, y0: int, x1: int, y1: int, course_h: int = 4) -> None:
    """Coursed rustic fieldstone foundation plinth with top coping & material contour."""
    cv.rect(x0, y0, x1, y1, c("stone", 3))
    cv.hline(x0, x1, y0, c("stone", 5))
    cv.hline(x0, x1, y0 + 1, c("stone", 4))
    for y in range(y0 + 2, y1 - 1):
        ry = (y - (y0 + 2)) % course_h
        r_idx = (y - (y0 + 2)) // course_h
        off = 5 if (r_idx % 2) else 0
        for x in range(x0 + 1, x1 - 1):
            if ry == course_h - 1 or ((x - x0 + off) % 9 == 0):
                cv.px(x, y, c("stone", 1))
            elif ry == 0 and (x + r_idx) % 4 != 0:
                cv.px(x, y, c("stone", 5))
            else:
                shade = 4 if ((x // 9 + r_idx) % 3 == 0) else (2 if x > x1 - 8 else 3)
                cv.px(x, y, c("stone", shade))
    cv.vline(x0, y0, y1, c("stone", 1))
    cv.vline(x1 - 1, y0, y1, c("stone", 0))
    cv.hline(x0, x1, y1 - 1, c("stone", 0))


def draw_flower_window(
    cv: Canvas,
    x0: int,
    y0: int,
    w: int = 18,
    h: int = 16,
    shutter_ramp: str = "midori",
    flower_cols: tuple[tuple[int, int, int, int], ...] = (),
) -> None:
    """Cozy multi-pane farm window with side shutters, warm interior lamp glow, and flower box."""
    x1, y1 = x0 + w, y0 + h
    # Side wooden shutters (3px each side)
    for sx0, sx1, s_hi in ((x0 - 3, x0, 4), (x1, x1 + 3, 3)):
        cv.rect(sx0, y0 + 1, sx1, y1 - 1, c(shutter_ramp, 2))
        cv.vline(sx0, y0 + 1, y1 - 1, c(shutter_ramp, 1))
        cv.vline(sx1 - 1, y0 + 1, y1 - 1, c(shutter_ramp, 1))
        for ly in range(y0 + 3, y1 - 2, 2):
            cv.hline(sx0 + 1, sx1 - 1, ly, c(shutter_ramp, s_hi))

    # Outer white/cream timber casing
    cv.outline_box(x0, y0, x1, y1, c("cream", 5), c("wood", 1))
    cv.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, c("cream", 6))
    # Warm interior glow + curtains
    gx0, gy0, gx1, gy1 = x0 + 2, y0 + 2, x1 - 2, y1 - 2
    cv.rect(gx0, gy0, gx1, gy1, c("orange", 2))
    cv.rect(gx0 + 1, gy0 + 1, gx1 - 1, gy1 - 2, c("yellow", 4))
    cv.rect(gx0 + 2, gy0 + 2, gx1 - 2, gy0 + 6, c("yellow", 5))
    # Curtains on inner edges
    cv.vline(gx0, gy0, gy1, c("cream", 4))
    cv.vline(gx1 - 1, gy0, gy1, c("cream", 3))
    # Cross mullions
    mx = (gx0 + gx1) // 2
    my = (gy0 + gy1) // 2
    cv.vline(mx, gy0, gy1, c("cream", 6))
    cv.hline(gx0, gx1, my, c("cream", 6))

    # Overflowing wooden flower planter box below sill
    bx0, by0, bx1, by1 = x0 - 2, y1 - 1, x1 + 2, y1 + 5
    cv.outline_box(bx0, by0 + 1, bx1, by1, c("cedar", 3), c("wood", 1), hi=c("cedar", 4))
    # Foliage garland spilling over top of planter
    for fx in range(bx0, bx1):
        cv.px(fx, by0, c("foliage", 4 if (fx % 3 != 0) else 5))
        cv.px(fx, by0 + 1, c("foliage", 3 if (fx % 2 == 0) else 2))
        if fx % 4 == 1:
            cv.px(fx, by0 - 1, c("foliage", 5))
    fcols = flower_cols or (c("pink", 4), c("yellow", 5), c("red", 4))
    for i, fx in enumerate(range(bx0 + 2, bx1 - 2, 4)):
        fcol = fcols[i % len(fcols)]
        cv.px(fx, by0 - 1, fcol)
        cv.px(fx + 1, by0, fcol)


# ==============================================================================
# PART 3: 8 FARM VALLEY BUILDINGS & STRUCTURES
# ==============================================================================


def build_farmhouse_cottage() -> Canvas:
    """`fm-bld-farmhouse-cottage` (7x7 = 112x112): Brick chimney, timber porch & flower windows."""
    cv = Canvas(7, 7)

    # 1. Ground contact shadow under main cottage & projecting front porch
    cv.drop_shadow(8, 92, 107, 98, c("asphalt", 0))
    cv.drop_shadow(36, 100, 77, 109, c("asphalt", 0))

    # 2. Tall red-brick chimney rising behind/through right roof slope (x=82..95, y=3..46)
    cv.brick_course(83, 6, 95, 46, ramp="brick", base_i=3, mortar_i=1, hi_i=5, row_h=3, brick_w=6)
    cv.vline(82, 6, 46, c("brick", 0))
    cv.vline(95, 6, 46, c("brick", 0))
    # Corbelled stone/brick chimney cap + flue pots
    cv.outline_box(81, 4, 97, 8, c("stone", 4), c("stone", 1), hi=c("stone", 6))
    cv.rect(85, 2, 88, 5, c("brick", 2))
    cv.rect(90, 2, 93, 5, c("brick", 2))
    cv.px(86, 2, c("ink", 0))
    cv.px(91, 2, c("ink", 0))

    # 3. 3/4 Pitched warm terracotta/cedar shingle main roof (y=12..54, x=4..108)
    for y in range(13, 54):
        prog = (y - 13) / 40.0
        inset = int((1.0 - prog) * 7)
        lx, rx = 4 + inset, 108 - inset
        ry = (y - 13) % 4
        r_idx = (y - 13) // 4
        off = 3 if (r_idx % 2) else 0
        for x in range(lx, rx):
            if x in (lx, rx - 1):
                cv.px(x, y, c("rooftile", 0))
            elif x in (lx + 1, rx - 2):
                cv.px(x, y, c("cream", 5 if x < 56 else 3))
            else:
                # Re-expose chimney where chimney penetrates upper-right roof (y < 32)
                if 82 <= x <= 95 and y < 32:
                    continue
                sun_bias = 1 if (x < 62 and y < 34) else 0
                if ry == 3:
                    cv.px(x, y, c("rooftile", 1))
                elif (x + off) % 6 == 0:
                    cv.px(x, y, c("rooftile", 2))
                elif ry == 0:
                    cv.px(x, y, c("rooftile", 4 + sun_bias))
                else:
                    cv.px(x, y, c("rooftile", 3 + (1 if x < 42 and y < 28 else 0)))
    # Chimney flashing shadow on roof
    cv.hline(82, 96, 32, c("rooftile", 1))
    cv.vline(96, 14, 33, c("rooftile", 1))

    # Ridge cap beam across y=11..14
    cv.outline_box(11, 11, 101, 15, c("rooftile", 4), c("rooftile", 1), hi=c("rooftile", 6))
    # Crisp white eave fascia & eave shadow
    cv.hline(4, 108, 53, c("cream", 6))
    cv.hline(4, 108, 54, c("cream", 4))
    cv.hline(6, 106, 55, c("wood", 1))

    # 4. Cozy Gable Attic Dormer on main roof (center, x=40..72, y=18..48)
    for dy in range(16):
        y = 18 + dy
        hw = 3 + dy
        cv.hline(56 - hw - 1, 56 + hw + 1, y, c("rooftile", 1))
        cv.hline(56 - hw, 56 + hw, y, c("cream", 5 if dy < 3 else 4))
        if dy >= 3:
            cv.hline(56 - hw + 2, 56 + hw - 2, y, c("cream", 5))
    # Dormer pitched roof cap outline
    for dx in range(-17, 18):
        ry = 18 + abs(dx)
        cv.px(56 + dx, ry - 1, c("rooftile", 1))
        cv.px(56 + dx, ry, c("cream", 6))
        cv.px(56 + dx, ry + 1, c("cream", 4))
    cv.outline_box(43, 34, 69, 49, c("cream", 5), c("wood", 2))
    # Arched attic window inside dormer
    cv.outline_box(49, 28, 63, 45, c("wood", 2), c("wood", 0))
    cv.rect(51, 30, 61, 43, c("yellow", 4))
    cv.rect(52, 31, 60, 36, c("yellow", 5))
    cv.vline(56, 30, 43, c("cream", 6))
    cv.hline(51, 61, 36, c("cream", 6))

    # 5. Main Cottage Facade Wall (x=8..104, y=56..94) + Stone Plinth (y=85..95)
    cv.rect(8, 56, 104, 86, c("cream", 5))
    for y in range(57, 86):
        if (y - 56) % 3 == 2:
            cv.hline(9, 103, y, c("cream", 3))
        elif (y - 56) % 3 == 0:
            cv.hline(9, 103, y, c("cream", 6 if y > 60 else 4))
    # Under-eave shadow band
    cv.hline(9, 103, 56, c("cream", 2))
    cv.hline(9, 103, 57, c("cream", 3))
    # Warm cedar corner posts & wall trim
    for cx0, cx1 in ((8, 12), (100, 104)):
        cv.outline_box(cx0, 55, cx1, 86, c("cedar", 3), c("wood", 1), hi=c("cedar", 4))
    draw_stone_plinth(cv, 7, 85, 105, 95, course_h=4)

    # 6. Left & Right Flower-Box Windows
    draw_flower_window(cv, 16, 61, w=18, h=16, shutter_ramp="midori",
                       flower_cols=(c("pink", 4), c("yellow", 5), c("pink", 5)))
    draw_flower_window(cv, 78, 61, w=18, h=16, shutter_ramp="midori",
                       flower_cols=(c("red", 4), c("yellow", 5), c("orange", 4)))

    # 7. Projecting Covered Front Timber Porch (x=36..76, y=50..107)
    # Sloped porch cedar-shingle roof (y=50..63)
    for y in range(50, 63):
        prog = (y - 50) / 12.0
        px0 = 38 - int(prog * 3)
        px1 = 74 + int(prog * 3)
        for x in range(px0, px1):
            if x in (px0, px1 - 1) or y == 50:
                cv.px(x, y, c("wood", 1))
            elif (y - 50) % 3 == 2:
                cv.px(x, y, c("cedar", 2))
            elif (x + (y // 3) * 2) % 5 == 0:
                cv.px(x, y, c("cedar", 3))
            else:
                cv.px(x, y, c("cedar", 4 if y < 57 else 3))
    cv.hline(35, 77, 63, c("cream", 6))
    cv.hline(35, 77, 64, c("wood", 1))

    # Shaded porch recess behind posts
    cv.rect(38, 65, 74, 92, c("cream", 3))
    for y in range(67, 92, 3):
        cv.hline(39, 73, y, c("cream", 2))
    # Hanging brass porch lantern on left & basket on right
    cv.rect(43, 66, 46, 71, c("yellow", 5))
    cv.outline_box(42, 66, 47, 72, c("yellow", 4), c("wood", 1))
    cv.foliage_mound(68, 69, 3, 2, ramp="foliage", seed=3)
    cv.px(67, 68, c("pink", 4))
    cv.px(69, 69, c("yellow", 5))

    # Cozy oak front door (x=50..62, y=67..92) with wreath
    cv.outline_box(49, 66, 63, 92, c("cream", 6), c("wood", 1))
    cv.outline_box(51, 68, 61, 92, c("wood", 4), c("wood", 1), hi=c("wood", 5))
    cv.outline_box(53, 70, 59, 77, c("glass", 4), c("wood", 2))
    # Green welcome wreath + red bow
    cv.ellipse_fill(56, 74, 3, 3, c("foliage", 4))
    cv.px(56, 74, c("glass", 3))
    cv.rect(55, 71, 57, 72, c("red", 4))
    cv.outline_box(53, 79, 59, 89, c("wood", 3), c("wood", 2))
    cv.px(59, 81, c("yellow", 5))

    # Porch timber columns (4 posts: x=37..40, 47..49, 63..65, 72..75)
    for px0, px1 in ((37, 40), (47, 49), (63, 65), (72, 75)):
        cv.rect(px0, 65, px1, 93, c("cream", 5))
        cv.vline(px0, 65, 93, c("cream", 6))
        cv.vline(px1 - 1, 65, 93, c("cream", 2))

    # White porch balustrade railings on left (39..48) & right (64..73)
    for rx0, rx1 in ((39, 48), (64, 73)):
        cv.hline(rx0, rx1, 81, c("cream", 6))
        cv.hline(rx0, rx1, 82, c("cream", 3))
        cv.hline(rx0, rx1, 90, c("cream", 5))
        for bx in range(rx0 + 1, rx1, 2):
            cv.vline(bx, 82, 91, c("cream", 5))

    # Wooden porch deck & 3 welcoming front steps (x=47..65, y=92..107)
    cv.outline_box(36, 92, 76, 98, c("floorwood", 3), c("wood", 1), hi=c("floorwood", 4))
    for sx in range(38, 75, 4):
        cv.vline(sx, 93, 97, c("wood", 2))
    # Front wooden stairs
    for step in range(3):
        sy = 97 + step * 3
        cv.outline_box(46 - step, sy, 66 + step, sy + 4, c("floorwood", 3), c("wood", 1), hi=c("floorwood", 5))

    # Charming side props: terracotta flower pots flanking stairs + firewood stack on left
    for pot_x in (41, 69):
        cv.foliage_mound(pot_x, 96, 4, 3, ramp="foliage", seed=pot_x)
        cv.px(pot_x - 1, 95, c("red", 4))
        cv.px(pot_x + 1, 96, c("yellow", 5))
        cv.outline_box(pot_x - 3, 98, pot_x + 4, 104, c("rooftile", 3), c("brick", 1), hi=c("rooftile", 4))

    # Small stacked firewood logs under left window
    for lx, ly in ((14, 92), (18, 92), (22, 92), (16, 89), (20, 89)):
        cv.outline_box(lx, ly, lx + 4, ly + 4, c("wood", 4), c("wood", 1), hi=c("cream", 5))

    return cv


def build_red_gambrel_barn() -> Canvas:
    """`fm-bld-red-gambrel-barn` (8x8 = 128x128): Classic red Gambrel barn with white X-doors & hayloft."""
    cv = Canvas(8, 8)
    cx = 64

    # 1. Ground contact shadow
    cv.drop_shadow(8, 114, 123, 124, c("asphalt", 0))

    # 2. Cupola vent + golden weathervane on ridge (x=54..74, y=2..22)
    # Weathervane mast & golden arrow/rooster silhouette
    cv.vline(64, 2, 10, c("steel", 1))
    cv.hline(59, 69, 5, c("yellow", 4))
    cv.rect(62, 3, 66, 5, c("yellow", 5))
    cv.px(66, 2, c("red", 4))
    # Cupola mini pitched roof
    for dy in range(6):
        y = 9 + dy
        cv.hline(64 - 5 - dy, 64 + 6 + dy, y, c("ibushi", 1))
        cv.hline(64 - 4 - dy, 64 + 5 + dy, y, c("ibushi", 5 if dy < 3 else 3))
    cv.outline_box(55, 15, 73, 23, c("white", 5), c("steel", 2), hi=c("white", 6))
    for lx in (58, 65):
        cv.rect(lx, 17, lx + 5, 21, c("steel", 2))
        cv.hline(lx, lx + 5, 18, c("white", 4))
        cv.hline(lx, lx + 5, 20, c("white", 4))

    # 3. 3/4 Gambrel Slate/Shingle Roof Volume (y=18..64, x=4..124)
    # Upper shallow gambrel slope (y=18..38) + steep lower gambrel slope (y=38..62)
    for y in range(18, 63):
        if y < 38:
            # Shallow upper slope widening from x=16..112 to x=8..120
            t = (y - 18) / 20.0
            lx = int(16 - t * 8)
            rx = int(112 + t * 8)
            ry = (y - 18) % 4
            shade_base = 4 if y < 28 else 3
        else:
            # Steep lower gambrel slope widening from x=8..120 to x=3..125
            t = (y - 38) / 25.0
            lx = int(8 - t * 5)
            rx = int(120 + t * 5)
            ry = (y - 38) % 5
            shade_base = 2
        off = 3 if ((y // 4) % 2) else 0
        for x in range(lx, rx):
            if x in (lx, rx - 1):
                cv.px(x, y, c("ibushi", 0))
            elif y == 38:
                # Crisp gambrel knuckle break highlight/seam
                cv.px(x, y, c("ibushi", 5 if x < 84 else 4))
            elif ry == 0:
                cv.px(x, y, c("ibushi", min(6, shade_base + (2 if x < 72 else 1))))
            elif ry == 3 or (x + off) % 7 == 0:
                cv.px(x, y, c("ibushi", max(1, shade_base - 1)))
            else:
                cv.px(x, y, c("ibushi", shade_base + (1 if x < 50 and y < 34 else 0)))
    cv.hline(16, 112, 18, c("ibushi", 6))
    cv.hline(16, 112, 17, c("ibushi", 1))

    # 4. Front Red Gambrel Gable Wall + Crisp White Double-Angle Fascia Trim!
    # In 3/4 view, the front gambrel gable peak rises to y=26 at x=64, knuckles at (30, 40) & (98, 40),
    # and flares down to eaves at (10, 64) & (118, 64), showing massive 3/4 roof plane behind & around it!
    def gambrel_half_w(y: int) -> int:
        if y < 26:
            return 0
        if y <= 40:
            # Upper shallow gable slope: hw grows from 2 to 34 over 14px
            return 2 + int((y - 26) * 32 / 14)
        if y <= 64:
            # Lower steeper gambrel slope: hw grows from 34 to 54 over 24px
            return 34 + int((y - 40) * 20 / 24)
        return 54

    # Fill red vertical board-and-batten barn front wall (from gambrel arch down to y=112)
    for y in range(26, 114):
        hw = gambrel_half_w(y) if y <= 64 else 54
        lx, rx = cx - hw, cx + hw
        for x in range(lx, rx):
            # Vertical board-and-batten crimson planks (`red[1..4]` + `brick[2..3]`)
            bx = (x - 10) % 5
            if bx == 0:
                col = c("red", 1)
            elif bx == 1:
                col = c("red", 4 if x < 88 else 3)
            else:
                col = c("red", 3 if x < 96 else 2)
            # Subtle under-gable shadow
            if y <= 64 and (x < lx + 5 or x >= rx - 5):
                col = c("red", 2)
            cv.px(x, y, col)

    # Thick crisp White Gambrel Gable Rake Trim (3px white band + 1px dark outline + eave shadow)
    for y in range(25, 65):
        hw = gambrel_half_w(y)
        prev_hw = gambrel_half_w(y - 1) if y > 25 else 0
        span = max(3, hw - prev_hw + 3)
        for side in (-1, 1):
            for k in range(span):
                tx = cx + side * (hw - k)
                cv.px(tx, y, c("white", 6 if k < span - 1 else 3))
            cv.px(cx + side * (hw + 1), y, c("ibushi", 0))
            if hw - span >= 0:
                cv.px(cx + side * (hw - span), y, c("red", 1))
    # Horizontal white eave trim wings at y=63..65
    cv.hline(3, 14, 63, c("white", 5))
    cv.hline(114, 125, 63, c("white", 4))
    cv.vline(10, 64, 114, c("red", 0))
    cv.vline(117, 64, 114, c("red", 0))
    # Corner white trim pilasters on barn body
    cv.rect(11, 64, 14, 112, c("white", 5))
    cv.rect(114, 64, 117, 112, c("white", 4))

    # Stone foundation plinth across bottom (x=9..119, y=111..120)
    draw_stone_plinth(cv, 9, 111, 119, 120, course_h=4)

    # 5. Projecting Hayloft Peak Beam, Iron Pulley & Open Hayloft Doors with Golden Hay!
    # Timber hoist beam jutting out at peak (x=61..67, y=28..36) + pulley wheel & rope
    cv.outline_box(61, 29, 67, 34, c("wood", 4), c("wood", 1), hi=c("wood", 5))
    cv.vline(64, 34, 41, c("steel", 2))
    cv.ellipse_fill(64, 37, 2, 2, c("steel", 4))

    # Hayloft framed opening (x=50..78, y=42..68)
    cv.outline_box(49, 41, 79, 69, c("white", 6), c("red", 1))
    cv.rect(52, 44, 76, 67, c("wood", 0))
    cv.rect(53, 45, 75, 53, c("wood", 1))
    # Stacked golden hay bales visible inside loft!
    for bx, by, bw, bh, bi in ((53, 56, 11, 10, 4), (64, 57, 11, 9, 3), (57, 49, 12, 8, 5)):
        cv.outline_box(bx, by, bx + bw, by + bh, c("straw", bi), c("straw", 1), hi=c("yellow", 5))
        cv.vline(bx + 3, by + 1, by + bh - 1, c("orange", 2))
        cv.vline(bx + bw - 4, by + 1, by + bh - 1, c("orange", 2))
    # Loose straw wisps spilling over sill
    for sx in (55, 58, 62, 63, 68, 71):
        cv.px(sx, 67, c("yellow", 4))
        cv.px(sx + 1, 68, c("straw", 4))

    # Swung-open red hayloft shutters with mini white cross-bars on left (39..49) & right (79..89)
    for sx0, sx1 in ((39, 49), (79, 89)):
        cv.outline_box(sx0, 42, sx1, 68, c("red", 3), c("white", 5))
        cv.outline_box(sx0 + 1, 43, sx1 - 1, 67, c("red", 3), c("white", 6))
        for d in range(10):
            cv.px(sx0 + 1 + (d * 7) // 10, 44 + d * 2, c("white", 5))
            cv.px(sx1 - 2 - (d * 7) // 10, 44 + d * 2, c("white", 5))

    # 6. Side White-Trimmed 6-Pane Barn Windows (left x=19..33, right x=95..109, y=76..96)
    for wx0 in (19, 95):
        cv.outline_box(wx0, 76, wx0 + 15, 96, c("white", 6), c("red", 1))
        cv.rect(wx0 + 2, 78, wx0 + 13, 94, c("glass", 2))
        cv.rect(wx0 + 3, 79, wx0 + 8, 85, c("glass", 4))
        cv.rect(wx0 + 3, 88, wx0 + 12, 93, c("yellow", 3))
        cv.vline(wx0 + 7, 78, 94, c("white", 6))
        cv.hline(wx0 + 2, wx0 + 13, 83, c("white", 6))
        cv.hline(wx0 + 2, wx0 + 13, 89, c("white", 6))
        cv.hline(wx0 - 1, wx0 + 16, 96, c("white", 5))

    # 7. Grand White X-Braced Sliding Double Barn Doors (x=38..90, y=74..119)
    # Heavy iron overhead sliding track rail & rollers
    cv.rect(34, 71, 94, 74, c("steel", 1))
    cv.hline(34, 94, 72, c("steel", 4))
    for rx in (43, 59, 69, 85):
        cv.rect(rx - 1, 70, rx + 2, 76, c("steel", 2))
        cv.px(rx, 71, c("steel", 5))

    # Outer white portal casing
    cv.outline_box(38, 74, 90, 119, c("white", 6), c("red", 0))
    # Left Door (x=40..63, y=76..118) & Right Door (x=65..88, y=76..118)
    cv.vline(64, 75, 119, c("wood", 0))
    for dx0, dx1 in ((40, 64), (65, 89)):
        # Red recessed plank fill
        for y in range(76, 118):
            for x in range(dx0, dx1):
                cv.px(x, y, c("red", 3 if (x - dx0) % 4 != 0 else 2))
        # Thick 3px crisp White Perimeter Frame
        for t in range(3):
            cv.hline(dx0 + t, dx1 - t, 76 + t, c("white", 6 if t < 2 else 4))
            cv.hline(dx0 + t, dx1 - t, 117 - t, c("white", 5 if t < 2 else 3))
            cv.vline(dx0 + t, 76 + t, 118 - t, c("white", 6 if t < 2 else 4))
            cv.vline(dx1 - 1 - t, 76 + t, 118 - t, c("white", 5 if t < 2 else 3))
        # Horizontal mid-rail (`y=96..98`) + Bold Crisp White X-Braces in upper & lower OR full-door X!
        # Classic full-height bold 3px White X-Brace across the entire door!
        iw = (dx1 - 3) - (dx0 + 3)
        ih = 115 - 79
        for py in range(ih):
            y = 79 + py
            x_diag1 = dx0 + 3 + (py * (iw - 1)) // max(1, ih - 1)
            x_diag2 = dx1 - 4 - (py * (iw - 1)) // max(1, ih - 1)
            for ox in (-1, 0, 1):
                cv.px(x_diag1 + ox, y, c("white", 6 if ox <= 0 else 4))
                cv.px(x_diag2 + ox, y, c("white", 6 if ox <= 0 else 4))
        # Horizontal white mid-band tying the X center cleanly
        cv.rect(dx0 + 2, 95, dx1 - 2, 98, c("white", 6))
        cv.hline(dx0 + 2, dx1 - 2, 98, c("white", 3))

    # Iron door handles at center meet
    cv.rect(61, 94, 63, 100, c("steel", 1))
    cv.rect(66, 94, 68, 100, c("steel", 1))
    # Stone threshold apron in front of barn doors
    cv.outline_box(38, 118, 90, 123, c("lane", 3), c("stone", 1), hi=c("lane", 5))

    # 8. Yard Props: Golden hay bales on left (14..34, y=108..122), galvanized milk cans on right (96..114)
    cv.outline_box(14, 111, 28, 121, c("straw", 4), c("straw", 1), hi=c("yellow", 5))
    cv.vline(18, 112, 120, c("orange", 2))
    cv.vline(24, 112, 120, c("orange", 2))
    cv.outline_box(24, 114, 35, 122, c("straw", 3), c("straw", 1), hi=c("straw", 5))
    # Milk cans on right
    for mx in (97, 106):
        cv.outline_box(mx, 109, mx + 7, 121, c("steel", 4), c("steel", 1), hi=c("steel", 6))
        cv.outline_box(mx + 1, 106, mx + 6, 110, c("steel", 5), c("steel", 2))

    return cv


def build_stone_grain_silo() -> Canvas:
    """`fm-bld-stone-grain-silo` (3x8 = 48x128): Silver conical roof, cylindrical masonry & iron ladder."""
    cv = Canvas(3, 8)
    cx = 24

    # 1. Elliptical ground contact shadow
    cv.ellipse_fill(26, 120, 19, 6, c("asphalt", 0))

    # 2. Cylindrical Coursed Fieldstone Tower Body (x=6..42, y=38..118)
    # 3D cylinder horizontal lighting + downward-curved horizontal masonry courses!
    for y in range(38, 118):
        for x in range(6, 42):
            nx = (x - 23.5) / 18.0  # -1.0 (left) .. +1.0 (right)
            curve_y = int(2.5 * math.sqrt(max(0.0, 1.0 - nx * nx)))
            cy = y - curve_y
            course_idx = cy // 6
            ry = cy % 6
            stagger = 5 if (course_idx % 2) else 0
            # Cylindrical normal shading (sun from top-left nx ~ -0.45)
            if nx < -0.78 or nx > 0.82:
                col = c("stone", 0 if nx > 0 else 1)
            elif ry == 5 or ((x + stagger) % 9 == 0 and abs(nx) < 0.72):
                # Mortar joint shaded by cylinder side
                col = c("stone", 2 if nx < 0.1 else 1)
            else:
                if nx < -0.55:
                    base = 4
                elif nx < -0.05:
                    base = 6 if (ry == 0 and (x + course_idx) % 3 != 0) else 5
                elif nx < 0.38:
                    base = 4 if ry > 0 else 5
                elif nx < 0.68:
                    base = 3
                else:
                    base = 2
                # Subtle stone-by-stone warmth variation (`cream` tint on sunlit stones)
                if base == 5 and ((x // 9 + course_idx) % 4 == 1) and nx < 0.1:
                    col = c("cream", 4)
                else:
                    col = c("stone", base)
            cv.px(x, y, col)

    # 3. Curved Iron Tension Hoop Bands around the stone cylinder (at y=54, 76, 98)
    for hy in (54, 76, 98):
        for x in range(6, 42):
            nx = (x - 23.5) / 18.0
            dy = int(2.5 * math.sqrt(max(0.0, 1.0 - nx * nx)))
            yy = hy + dy
            hi_i = 5 if -0.55 < nx < -0.05 else (4 if nx < 0.3 else 2)
            sh_i = 1 if nx > 0.35 else 2
            cv.px(x, yy, c("steel", hi_i))
            cv.px(x, yy + 1, c("steel", sh_i))
            # Turnbuckle bolt lug at x=29
            if x in (29, 30):
                cv.px(x, yy - 1, c("steel", 3))
                cv.px(x, yy + 2, c("steel", 1))

    # Eave shadow cast by conical silver dome onto top of stone cylinder
    for x in range(6, 42):
        nx = (x - 23.5) / 18.0
        dy = int(2.5 * math.sqrt(max(0.0, 1.0 - nx * nx)))
        cv.px(x, 39 + dy, c("stone", 1))
        cv.px(x, 40 + dy, c("stone", 2 if nx < 0 else 1))

    # 4. Conical Ribbed Silver Metal Roof (y=4..42, x=3..45)
    # Ventilator finial cap at apex (x=20..28, y=3..11)
    cv.vline(24, 2, 5, c("steel", 2))
    cv.outline_box(20, 5, 28, 10, c("steel", 5), c("steel", 1), hi=c("coolwhite", 5))
    cv.hline(21, 27, 10, c("steel", 2))

    for y in range(9, 41):
        t = (y - 9) / 31.0  # 0 at apex -> 1 at eave
        hw = 2 + int(t * 19.5)  # half-width grows from 2 to 21 (x=3..45)
        for dx in range(-hw, hw + 1):
            x = cx + dx
            nx = dx / max(1.0, float(hw))
            # Curved conical eave drop at bottom of cone
            eave_curve = int(3.0 * math.sqrt(max(0.0, 1.0 - nx * nx)))
            yy = y + int(t * eave_curve)
            if abs(dx) == hw:
                col = c("steel", 1)
            else:
                # Radial standing-seam metal ribs!
                angle_rib = int((nx + 1.0) * 6.0)
                rib_edge = abs(((nx + 1.0) * 6.0) - round((nx + 1.0) * 6.0)) < 0.09
                if rib_edge and t > 0.25:
                    col = c("steel", 2 if nx > -0.1 else 3)
                elif -0.58 <= nx <= -0.18:
                    # Bright specular silver sheen band on upper-left cone!
                    col = c("coolwhite", 5 if -0.42 <= nx <= -0.26 else 4)
                elif -0.82 <= nx < -0.58 or -0.18 < nx <= 0.15:
                    col = c("steel", 5 if angle_rib % 2 == 0 else 6)
                elif 0.15 < nx <= 0.55:
                    col = c("steel", 4 if angle_rib % 2 == 0 else 3)
                else:
                    col = c("steel", 2)
            cv.px(x, yy, col)

    # Crisp curved bottom eave rim of conical silver roof
    for dx in range(-21, 22):
        nx = dx / 21.0
        yy = 39 + int(3.0 * math.sqrt(max(0.0, 1.0 - nx * nx)))
        cv.px(cx + dx, yy, c("coolwhite", 5 if nx < 0.1 else 3))
        cv.px(cx + dx, yy + 1, c("steel", 1))

    # Grain loading hatch dormer on upper-right cone slope (x=28..38, y=22..35)
    cv.outline_box(28, 23, 38, 35, c("steel", 4), c("steel", 1), hi=c("coolwhite", 4))
    cv.rect(30, 26, 36, 33, c("wood", 3))
    cv.hline(30, 36, 29, c("steel", 2))

    # 5. Upper Grain Level Inspection Window (x=26..34, y=61..72)
    cv.outline_box(26, 61, 34, 72, c("steel", 2), c("steel", 0), hi=c("steel", 4))
    cv.rect(28, 63, 32, 70, c("glass", 2))
    cv.rect(28, 64, 30, 67, c("yellow", 4))  # golden grain visible behind glass!
    cv.rect(28, 67, 32, 70, c("straw", 4))

    # 6. External Iron Safety Ladder (x=13..21, y=41..116)
    for y in range(41, 116):
        # 1px shadow cast on stone wall at x+1
        cv.px(15, y, c("stone", 1))
        cv.px(21, y, c("stone", 1))
        # Left & right vertical steel rails
        cv.px(13, y, c("steel", 4))
        cv.px(14, y, c("steel", 1))
        cv.px(19, y, c("steel", 4))
        cv.px(20, y, c("steel", 1))
        if (y - 43) % 5 == 0:
            cv.hline(14, 20, y, c("steel", 5))
            cv.hline(14, 20, y + 1, c("steel", 1))

    # 7. Stepped Circular Base Plinth + Grain Unloading Chute & Burlap Grain Sack (y=106..123)
    for x in range(4, 44):
        nx = (x - 23.5) / 20.0
        dy = int(3.0 * math.sqrt(max(0.0, 1.0 - nx * nx)))
        for py in range(112 + dy, 121 + dy):
            shade = 5 if nx < -0.15 else (3 if nx < 0.4 else 2)
            if py == 112 + dy:
                cv.px(x, py, c("stone", min(6, shade + 1)))
            elif py == 120 + dy or x in (4, 43):
                cv.px(x, py, c("stone", 0))
            else:
                cv.px(x, py, c("stone", shade))

    # Galvanized steel unloading chute + lever on front-right (x=24..36, y=102..116)
    cv.outline_box(24, 102, 35, 113, c("steel", 4), c("steel", 1), hi=c("coolwhite", 4))
    cv.outline_box(26, 111, 33, 118, c("steel", 3), c("steel", 1))
    cv.vline(36, 100, 110, c("red", 3))  # red shutoff lever handle
    # Plump burlap grain sack tied at top beside chute (x=33..43, y=112..123)
    cv.ellipse_fill(38, 118, 5, 5, c("straw", 4))
    cv.ellipse_fill(37, 117, 3, 3, c("cream", 4))
    cv.hline(36, 40, 113, c("red", 3))
    cv.rect(36, 111, 40, 113, c("straw", 5))

    return cv


def build_dutch_windmill() -> Canvas:
    """`fm-bld-dutch-windmill` (6x9 = 96x144): 4 canvas lattice sails, smock tower & stone mill base."""
    cv = Canvas(6, 9)
    cx = 48
    hub_x, hub_y = 48, 45

    # 1. Ground contact shadow
    cv.ellipse_fill(50, 136, 32, 6, c("asphalt", 0))

    # 2. Heavy Octagonal Stone Ground-Floor Millhouse Base (x=20..76, y=96..137)
    for y in range(96, 137):
        t = (y - 96) / 41.0
        hw = 25 + int(t * 3)  # slight battered stone base 25 -> 28
        for dx in range(-hw, hw + 1):
            x = cx + dx
            nx = dx / float(hw)
            ry = (y - 96) % 5
            r_idx = (y - 96) // 5
            stagger = 4 if (r_idx % 2) else 0
            if abs(dx) == hw or y == 136:
                cv.px(x, y, c("stone", 0))
            elif ry == 4 or (x + stagger) % 8 == 0:
                cv.px(x, y, c("stone", 1 if nx > 0.2 else 2))
            else:
                if nx < -0.35:
                    cv.px(x, y, c("stone", 5 if ry > 0 else 6))
                elif nx < 0.35:
                    cv.px(x, y, c("stone", 4 if ry > 0 else 5))
                else:
                    cv.px(x, y, c("stone", 2 if nx > 0.65 else 3))

    # Arched wooden miller doorway (x=40..56, y=109..136)
    cv.outline_box(39, 111, 57, 136, c("stone", 5), c("stone", 1))
    cv.ellipse_fill(48, 112, 9, 5, c("stone", 5))
    cv.ellipse_fill(48, 113, 7, 4, c("wood", 3))
    cv.outline_box(41, 113, 55, 136, c("wood", 3), c("wood", 1), hi=c("wood", 5))
    cv.vline(48, 113, 136, c("wood", 1))
    cv.hline(42, 54, 120, c("steel", 2))
    cv.hline(42, 54, 130, c("steel", 2))
    cv.px(46, 125, c("yellow", 4))
    cv.px(50, 125, c("yellow", 4))
    # Stone doorstep
    cv.outline_box(37, 135, 59, 139, c("lane", 4), c("stone", 1), hi=c("lane", 5))

    # 3. Projecting Octagonal Wooden Stage / Gallery Balcony (x=15..81, y=87..98)
    # Diagonal timber support struts beneath stage
    for sx, dir_s in ((24, 1), (36, 1), (60, -1), (72, -1)):
        for k in range(8):
            cv.rect(sx + dir_s * (k // 2), 95 + k, sx + dir_s * (k // 2) + 2, 96 + k, c("wood", 2))
    # Stage deck plank rim
    cv.outline_box(15, 92, 81, 96, c("cedar", 4), c("wood", 1), hi=c("cedar", 6))
    # White & cedar stage handrail + balusters (y=85..92)
    cv.hline(16, 80, 85, c("cream", 6))
    cv.hline(16, 80, 86, c("cedar", 3))
    for bx in range(17, 80, 4):
        cv.vline(bx, 86, 92, c("cream", 5 if bx < 56 else 3))

    # 4. Tapered Octagonal Wooden Smock-Mill Tower (y=46..92, widening from hw=16 to hw=23)
    for y in range(46, 92):
        t = (y - 46) / 46.0
        hw = int(16 + t * 7)
        ry = (y - 46) % 3
        for dx in range(-hw, hw + 1):
            x = cx + dx
            nx = dx / max(1.0, float(hw))
            if abs(dx) == hw:
                cv.px(x, y, c("wood", 0))
            elif abs(nx - (-0.38)) < 0.05 or abs(nx - 0.38) < 0.05:
                # Octagonal white corner trim strips!
                cv.px(x, y, c("cream", 5 if nx < 0 else 4))
            elif ry == 2:
                cv.px(x, y, c("wood", 2 if nx < 0.35 else 1))
            else:
                if nx < -0.38:
                    cv.px(x, y, c("cedar", 4))
                elif nx < 0.38:
                    cv.px(x, y, c("cedar", 3 if ry == 1 else 4))
                else:
                    cv.px(x, y, c("wood", 3 if ry == 0 else 2))

    # Small white-framed tower windows at y=58..67 and y=73..82
    for wy in (58, 73):
        cv.outline_box(43, wy, 53, wy + 9, c("cream", 6), c("wood", 1))
        cv.rect(45, wy + 2, 51, wy + 7, c("yellow", 4))
        cv.vline(48, wy + 2, wy + 7, c("cream", 6))
        cv.hline(45, 51, wy + 4, c("cream", 6))

    # 5. Domed Wooden Ogee Cap at Top of Mill (x=30..66, y=25..47)
    for y in range(26, 47):
        t = (y - 26) / 20.0
        hw = int(5 + math.sin(t * math.pi * 0.52) * 13)  # smooth ogee dome 5 -> 18
        for dx in range(-hw, hw + 1):
            x = cx + dx
            nx = dx / max(1.0, float(hw))
            if abs(dx) == hw or y == 26:
                cv.px(x, y, c("darkwood", 1))
            elif (y - 26) % 3 == 2:
                cv.px(x, y, c("darkwood", 3 if nx < 0.2 else 2))
            else:
                shade = 5 if nx < -0.15 else (4 if nx < 0.35 else 2)
                cv.px(x, y, c("darkwood", shade))
    # Cap cornice trim + spire finial
    cv.outline_box(29, 45, 67, 48, c("cream", 5), c("wood", 1), hi=c("cream", 6))
    cv.vline(48, 21, 26, c("steel", 2))
    cv.ellipse_fill(48, 24, 2, 2, c("yellow", 4))

    # 6. FOUR DIAGONAL CANVAS LATTICE SAILS (X-Configuration around hub (48, 45), radius 41px!)
    # Draw subtle shadow of lower sails on tower first
    for sx_sign, sy_sign in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        # Unit axis u along blade `(sx_sign, sy_sign) / sqrt(2)`, perpendicular v `(-sy_sign, sx_sign) / sqrt(2)`
        # Notice wind-catching canvas trails consistently on one rotational side of each stock!
        ux, uy = sx_sign * 0.70710678, sy_sign * 0.70710678
        vx, vy = -sy_sign * 0.70710678, sx_sign * 0.70710678

        # Fill canvas lattice sail rectangle: r from 8.0 to 41.0, v from +1.0 to +10.5
        for sub_r in range(16, 83):
            r = sub_r * 0.5
            is_crossbar = (int(r) % 5 == 0)
            is_outer_edge = sub_r >= 81 or sub_r <= 17
            for sub_v in range(2, 22):
                v = sub_v * 0.5
                px = int(round(hub_x + r * ux + v * vx))
                py = int(round(hub_y + r * uy + v * vy))
                is_side_frame = sub_v >= 20 or sub_v == 11
                if is_outer_edge or is_side_frame or is_crossbar:
                    # Crisp wooden lattice frame around cream sail panels
                    cv.px(px, py, c("cedar", 2 if sy_sign > 0 else 3))
                else:
                    # Sunlit cream linen canvas (slightly warmer shaded on lower sails)
                    if sy_sign < 0:
                        cv.px(px, py, c("cream", 6 if sub_v < 11 else 5))
                    else:
                        cv.px(px, py, c("cream", 5 if sub_v < 11 else 4))

        # Draw stout main timber wind-stock spine (`v` from -1.5 to +1.5, `r` from 3 to 42.5)
        for sub_r in range(6, 86):
            r = sub_r * 0.5
            for sub_v in (-2, -1, 0, 1, 2):
                v = sub_v * 0.5
                px = int(round(hub_x + r * ux + v * vx))
                py = int(round(hub_y + r * uy + v * vy))
                if abs(sub_v) == 2:
                    cv.px(px, py, c("wood", 1))
                else:
                    cv.px(px, py, c("wood", 4 if sub_v <= 0 else 3))

    # Central cast-iron & brass windshaft hub boss (`(48, 45)`)
    cv.ellipse_fill(hub_x, hub_y, 5, 5, c("steel", 1))
    cv.ellipse_fill(hub_x, hub_y, 4, 4, c("steel", 4))
    cv.ellipse_fill(hub_x - 1, hub_y - 1, 2, 2, c("yellow", 5))

    # 7. Miller Props at Base: Stacked white flour sacks on left (20..36), Carved Millstone on right (62..77)
    for sx, sy, sw in ((20, 129, 10), (28, 130, 9), (23, 124, 9)):
        cv.outline_box(sx, sy, sx + sw, sy + 7, c("cream", 5), c("cream", 1), hi=c("cream", 6))
        cv.hline(sx + 2, sx + sw - 2, sy + 2, c("red", 3))
    # Circular carved stone millwheel leaning on right wall!
    cv.ellipse_fill(69, 129, 7, 7, c("stone", 1))
    cv.ellipse_fill(69, 129, 6, 6, c("stone", 4))
    cv.ellipse_fill(68, 128, 4, 4, c("stone", 5))
    cv.rect(68, 128, 71, 131, c("stone", 1))  # square axle hole in millstone!

    return cv


def build_glass_greenhouse() -> Canvas:
    """`fm-bld-glass-greenhouse` (7x6 = 112x96): White iron frame, translucent lush plants & flowers."""
    cv = Canvas(7, 6)

    # 1. Ground contact shadow
    cv.drop_shadow(6, 80, 108, 89, c("asphalt", 0))
    cv.drop_shadow(42, 84, 72, 92, c("asphalt", 0))

    # 2. Ornamental White Wrought-Iron Ridge Cresting (x=10..102, y=6..12)
    cv.hline(10, 102, 11, c("coolwhite", 2))
    cv.hline(10, 102, 10, c("white", 6))
    for rx in range(12, 101, 6):
        cv.vline(rx, 7, 11, c("white", 5))
        cv.px(rx, 6, c("white", 6))
        if rx + 3 < 101:
            cv.px(rx + 3, 8, c("coolwhite", 4))

    # 3. 3/4 Glazed Sloped Roof (y=12..46, x=6..106) with Translucent Greenery Hint + Specular Glints!
    for y in range(12, 46):
        prog = (y - 12) / 34.0
        inset = int((1.0 - prog) * 5)
        lx, rx = 6 + inset, 106 - inset
        for x in range(lx, rx):
            # 7 glass roof bays (~14px wide each)
            bay_x = (x - 8) % 14
            is_rafter = bay_x in (0, 13)
            is_purlin = y in (12, 23, 34, 45)
            if x in (lx, rx - 1):
                cv.px(x, y, c("coolwhite", 0))
            elif x in (lx + 1, rx - 2) or is_purlin:
                cv.px(x, y, c("white", 6 if y < 34 else 5))
            elif is_rafter:
                cv.px(x, y, c("white", 6 if bay_x == 0 else 3))
            else:
                # Translucent glass pane showing soft foliage canopies + sky reflection!
                diag = (x + y) % 17
                if diag in (2, 3) and y < 38:
                    cv.px(x, y, c("glass", 6))  # bright sky reflection streak
                elif diag == 4:
                    cv.px(x, y, c("glass", 5))
                elif y > 28 and ((x * 3 + y) % 7 in (0, 1, 2)):
                    # Lush tall greenhouse foliage & blossoms softly visible under glass!
                    cv.px(x, y, c("teal", 3 if y > 35 else 4))
                else:
                    cv.px(x, y, c("glass", 4 if y < 26 else 3))

    # Popped-open hinged roof vent windows on Bay 2 (x=23..35, y=15..23) & Bay 5 (x=65..77, y=15..23)
    for vx in (23, 65):
        cv.outline_box(vx, 14, vx + 12, 22, c("glass", 5), c("white", 6), hi=c("white", 6))
        cv.hline(vx + 1, vx + 11, 22, c("teal", 1))  # dark open vent gap underneath!
        cv.hline(vx + 1, vx + 11, 23, c("teal", 2))

    # White roof eave gutter beam
    cv.hline(6, 106, 46, c("white", 6))
    cv.hline(6, 106, 47, c("coolwhite", 2))

    # 4. Glazed Front Greenhouse Wall (x=8..104, y=48..76) Revealing Lush Interior Benches & Crops!
    cv.rect(8, 48, 104, 76, c("glass", 2))
    # Interior warm greenhouse bench & lush rows of tomatoes, ferns, and flowers behind the glass!
    cv.rect(10, 66, 102, 70, c("cedar", 3))  # interior wooden potting bench
    cv.hline(10, 102, 66, c("cedar", 5))
    cv.rect(10, 70, 102, 76, c("glass", 1))

    # Draw lush interior plants behind left bays (10..42) and right bays (70..102)
    for px_c in (16, 26, 36, 76, 86, 96):
        cv.foliage_mound(px_c, 61, 5, 5, ramp="foliage", seed=px_c)
        # Colorful tomatoes / blossoms inside!
        accent = c("red", 4) if px_c < 45 else (c("pink", 4) if px_c != 86 else c("yellow", 5))
        cv.px(px_c - 2, 59, accent)
        cv.px(px_c + 2, 61, accent)
        cv.px(px_c, 57, c("foliage", 6))
    # Hanging fern baskets under eaves inside glass
    for hx in (21, 81):
        cv.vline(hx, 49, 53, c("wood", 3))
        cv.foliage_mound(hx, 54, 4, 2, ramp="green", seed=hx)

    # Overlay crisp white vertical iron mullions, horizontal transoms & glass specular glints!
    for y in range(48, 76):
        for x in range(8, 104):
            if 43 <= x < 69:
                continue  # Central projecting entry gable drawn next
            if (x + y * 2) % 23 == 0 and 50 < y < 65:
                cv.px(x, y, c("glass", 6))
    for mx in (8, 9, 21, 33, 43, 69, 79, 91, 102, 103):
        cv.vline(mx, 48, 76, c("white", 6 if mx % 2 == 0 else 4))
    cv.vline(7, 47, 77, c("coolwhite", 1))
    cv.vline(104, 47, 77, c("coolwhite", 0))
    cv.hline(8, 104, 57, c("white", 5))
    cv.hline(8, 104, 68, c("white", 4))

    # 5. Low Red-Brick Knee Wall Base (x=7..105, y=75..86)
    cv.hline(7, 105, 75, c("white", 6))
    cv.brick_course(8, 76, 104, 86, ramp="brick", base_i=3, mortar_i=1, hi_i=5, row_h=3, brick_w=6)
    cv.vline(7, 76, 86, c("brick", 0))
    cv.vline(104, 76, 86, c("brick", 0))
    cv.hline(7, 105, 85, c("brick", 0))

    # 6. Projecting Central White Iron & Glass Gable Entry Vestibule (x=42..70, y=28..88)
    for dy in range(18):
        y = 28 + dy
        hw = 1 + int(dy * 13 / 17)
        cv.hline(56 - hw - 2, 56 + hw + 2, y, c("coolwhite", 1))
        cv.hline(56 - hw - 1, 56 + hw + 1, y, c("white", 6))
        if hw >= 3:
            for x in range(56 - hw + 1, 56 + hw - 1):
                cv.px(x, y, c("glass", 5 if (x + y) % 7 == 0 else 3))
    cv.vline(56, 30, 46, c("white", 6))  # gable kingpost mullion
    cv.px(56, 26, c("white", 6))
    cv.px(56, 27, c("white", 5))

    # Double French Glass Doors (x=44..68, y=46..86)
    cv.outline_box(43, 46, 69, 86, c("white", 6), c("coolwhite", 1))
    cv.brick_course(44, 76, 68, 86, ramp="brick", base_i=3, mortar_i=1, hi_i=4, row_h=3, brick_w=6)
    # Door frames (x=46..56 and x=56..66, y=49..86)
    for dx0, dx1 in ((46, 56), (56, 66)):
        cv.outline_box(dx0, 49, dx1, 86, c("white", 6), c("coolwhite", 2))
        cv.rect(dx0 + 2, 51, dx1 - 2, 75, c("glass", 3))
        cv.rect(dx0 + 2, 62, dx1 - 2, 74, c("foliage", 4))
        cv.px(dx0 + 4, 65, c("pink", 5))
        cv.px(dx0 + 3, 53, c("glass", 6))
        cv.px(dx0 + 4, 54, c("glass", 6))
        cv.hline(dx0 + 1, dx1 - 1, 61, c("white", 5))
        cv.rect(dx0 + 2, 77, dx1 - 2, 84, c("coolwhite", 4))
    cv.px(54, 71, c("yellow", 4))
    cv.px(57, 71, c("yellow", 4))
    # Stone front threshold step
    cv.outline_box(43, 85, 69, 90, c("stone", 5), c("stone", 1), hi=c("stone", 6))

    # 7. Exterior Props: Potted flowers, teal watering can & potting-soil bag!
    # Left terracotta pots + blooming flowers (x=14..32, y=79..89)
    for px_p, fcol in ((18, c("pink", 5)), (28, c("yellow", 5))):
        cv.foliage_mound(px_p, 80, 4, 3, ramp="foliage", seed=px_p)
        cv.px(px_p - 1, 79, fcol)
        cv.px(px_p + 1, 80, fcol)
        cv.outline_box(px_p - 3, 82, px_p + 4, 88, c("rooftile", 4), c("brick", 1))
    # Right teal metal watering can + soil sack (x=78..98)
    cv.outline_box(79, 82, 86, 88, c("teal", 3), c("teal", 1), hi=c("teal", 5))
    cv.px(86, 84, c("teal", 4))
    cv.px(87, 83, c("teal", 5))  # spout
    cv.outline_box(89, 81, 99, 88, c("straw", 4), c("wood", 1), hi=c("cream", 5))
    cv.rect(91, 83, 97, 86, c("foliage", 4))

    return cv


def build_farmers_market_hall() -> Canvas:
    """`fm-bld-farmers-market-hall` (7x6 = 112x96): Striped awning, signboard & rich produce crates."""
    cv = Canvas(7, 6)

    # 1. Ground contact shadow
    cv.drop_shadow(6, 82, 108, 92, c("asphalt", 0))

    # 2. Roof Clerestory Monitor Vent at Ridge (x=38..74, y=3..14)
    cv.outline_box(37, 3, 75, 8, c("midori", 4), c("midori", 0), hi=c("midori", 6))
    cv.outline_box(39, 8, 73, 14, c("cedar", 4), c("wood", 1))
    for wx in range(42, 70, 7):
        cv.rect(wx, 9, wx + 5, 13, c("yellow", 4))

    # 3. 3/4 Pitched Forest-Green Shingle Market Hall Roof (x=6..106, y=12..40)
    for y in range(12, 39):
        prog = (y - 12) / 27.0
        inset = int((1.0 - prog) * 5)
        lx, rx = 6 + inset, 106 - inset
        ry = (y - 12) % 4
        off = 3 if (((y - 12) // 4) % 2) else 0
        for x in range(lx, rx):
            if x in (lx, rx - 1) or y == 12:
                cv.px(x, y, c("midori", 0))
            elif ry == 3:
                cv.px(x, y, c("midori", 1))
            elif (x + off) % 6 == 0:
                cv.px(x, y, c("midori", 2))
            elif ry == 0:
                cv.px(x, y, c("midori", 5 if x < 68 and y < 26 else 4))
            else:
                cv.px(x, y, c("midori", 3 if y > 26 else 4))
    cv.hline(6, 106, 39, c("cedar", 5))
    cv.hline(6, 106, 40, c("wood", 1))

    # 4. Timber Fascia Band + Framed Farm-Market Signboard (y=41..51)
    cv.rect(8, 41, 104, 51, c("cream", 4))
    for tx in range(8, 105, 16):
        cv.rect(tx, 41, min(104, tx + 3), 51, c("cedar", 3))
    # Framed market signboard (x=21..91, y=34..49) with crisp apple + Korean `농장장터` (9x9 glyphs) + wheat!
    cv.outline_box(21, 34, 91, 49, c("wood", 1), c("wood", 0))
    cv.outline_box(22, 35, 90, 48, c("wood", 2), c("cedar", 5))
    # Red apple icon on left (x=25..32, y=38..46)
    cv.ellipse_fill(28, 43, 3, 3, c("red", 4))
    cv.px(27, 41, c("red", 5))
    cv.px(28, 39, c("foliage", 5))
    cv.px(29, 39, c("foliage", 4))
    # Crisp 9x9 Hangul syllables: `농` `장` `장` `터` (x=34..76, y=37..46)
    hangul_9x9 = [
        # 농
        [
            "010000000",
            "010000000",
            "011111110",
            "000010000",
            "111111111",
            "000000000",
            "001111100",
            "010000010",
            "001111100",
        ],
        # 장
        [
            "111111010",
            "001100010",
            "010010011",
            "100001010",
            "000000010",
            "001111100",
            "010000010",
            "010000010",
            "001111100",
        ],
        # 장
        [
            "111111010",
            "001100010",
            "010010011",
            "100001010",
            "000000010",
            "001111100",
            "010000010",
            "010000010",
            "001111100",
        ],
        # 터
        [
            "111110001",
            "100000001",
            "100000001",
            "111100111",
            "100000001",
            "100000001",
            "100000001",
            "111110001",
            "000000001",
        ],
    ]
    for ci, glyph in enumerate(hangul_9x9):
        gx0 = 34 + ci * 11
        for gy, row_s in enumerate(glyph):
            for gx, ch in enumerate(row_s):
                if ch == "1":
                    cv.px(gx0 + gx + 1, 38 + gy, c("wood", 0))
            for gx, ch in enumerate(row_s):
                if ch == "1":
                    cv.px(gx0 + gx, 37 + gy, c("cream", 6))
    # Golden wheat sheaf emblem on right (x=80..87)
    for wy in range(38, 46):
        cv.px(83, wy, c("yellow", 4))
        if wy < 44:
            cv.px(81, wy, c("yellow", 5))
            cv.px(85, wy, c("yellow", 5))

    # 5. Vibrant Red-and-Cream Striped Sloped Market Awning (x=3..109, y=49..64)
    for y in range(49, 62):
        prog = (y - 49) / 12.0
        lx = 6 - int(prog * 3)
        rx = 106 + int(prog * 3)
        for x in range(lx, rx):
            stripe = ((x - 4) // 7) % 2
            if y == 49 or x in (lx, rx - 1):
                cv.px(x, y, c("red", 1))
            elif stripe == 0:
                cv.px(x, y, c("red", 4 if y < 56 else 3))
            else:
                cv.px(x, y, c("cream", 6 if y < 56 else 5))
    # Scalloped awning valance fringe (y=61..64)
    for x in range(3, 109):
        stripe = ((x - 4) // 7) % 2
        in_scallop = ((x - 4) % 7) in (1, 2, 3, 4, 5)
        cv.px(x, 62, c("red", 2) if stripe == 0 else c("cream", 4))
        if in_scallop:
            cv.px(x, 63, c("red", 3) if stripe == 0 else c("cream", 5))
            cv.px(x, 64, c("red", 1) if stripe == 0 else c("cream", 2))

    # 6. Warm Open-Front Market Hall Interior + Chalkboard & Honey/Jam Shelves (x=8..104, y=64..86)
    cv.rect(8, 64, 104, 86, c("wood", 1))
    cv.rect(11, 65, 101, 76, c("wood", 2))
    # Hanging warm market lanterns
    for lx in (26, 56, 86):
        cv.vline(lx, 64, 67, c("wood", 0))
        cv.rect(lx - 1, 67, lx + 2, 70, c("yellow", 5))
        cv.px(lx, 66, c("orange", 4))
    # Back shelves with colorful honey & jam jars on left/right + dark green chalkboard menu
    cv.outline_box(34, 66, 47, 74, c("tarmac", 1), c("cedar", 4))
    cv.hline(36, 44, 68, c("white", 5))
    cv.hline(36, 45, 70, c("yellow", 4))
    cv.hline(36, 42, 72, c("white", 5))
    # Jam & honey jars on back shelf (x=66..80)
    cv.hline(65, 83, 72, c("cedar", 4))
    for jx, jcol in ((67, c("red", 4)), (71, c("yellow", 4)), (75, c("orange", 4)), (79, c("pink", 3))):
        cv.rect(jx, 68, jx + 3, 72, jcol)
        cv.hline(jx, jx + 3, 68, c("white", 6))

    # Timber support posts at corners & framing central walkway (x=8..11, 47..50, 62..65, 101..104)
    for px0 in (8, 47, 62, 101):
        cv.outline_box(px0, 64, px0 + 3, 87, c("cedar", 3), c("wood", 0), hi=c("cedar", 4))

    # Stone flagstone market floor apron & central aisle (x=6..106, y=83..90)
    draw_stone_plinth(cv, 6, 83, 106, 90, course_h=3)
    cv.rect(50, 76, 62, 84, c("lane", 2))
    cv.hline(50, 62, 76, c("wood", 1))

    # 7. Abundant Angled Produce Display Crates (Left Stall x=11..47 & Right Stall x=65..101, y=73..88)!
    def draw_produce_crate(x0: int, y0: int, w: int, ramp: str, hi_col: tuple[int, int, int, int]) -> None:
        # Angled 3/4 wooden crate filled with 2x2 pixel fruits/veggies
        cv.outline_box(x0, y0, x0 + w, y0 + 12, c("cedar", 3), c("wood", 1), hi=c("cedar", 5))
        cv.rect(x0 + 1, y0 + 1, x0 + w - 1, y0 + 7, c(ramp, 2))
        for fy in range(y0 + 1, y0 + 7, 2):
            for fx in range(x0 + 1, x0 + w - 2, 3):
                cv.rect(fx, fy, fx + 2, fy + 2, c(ramp, 4))
                cv.px(fx, fy, hi_col)
        # Crate front slat + tiny white price tag!
        cv.hline(x0 + 1, x0 + w - 1, y0 + 8, c("wood", 2))
        cv.rect(x0 + w // 2 - 2, y0 + 8, x0 + w // 2 + 2, y0 + 10, c("cream", 6))

    # Left 3 produce crates: Red Apples, Crisp Green Cabbages, Golden Sweetcorn
    draw_produce_crate(11, 74, 12, "red", c("red", 5))
    draw_produce_crate(23, 74, 12, "foliage", c("foliage", 6))
    draw_produce_crate(35, 74, 12, "yellow", c("yellow", 5))
    # Right 3 produce crates: Orange Pumpkins/Carrots, Purple Plums/Grapes, Red Tomatoes
    draw_produce_crate(65, 74, 12, "orange", c("orange", 5))
    draw_produce_crate(77, 74, 12, "pink", c("pink", 5))
    draw_produce_crate(89, 74, 12, "red", c("orange", 5))

    # Foreground wicker harvest baskets & pumpkin on market apron
    for bx, p_ramp in ((16, "straw"), (42, "orange"), (68, "foliage"), (95, "yellow")):
        cv.ellipse_fill(bx, 86, 4, 3, c("straw", 2))
        cv.ellipse_fill(bx, 85, 3, 2, c(p_ramp, 4))
        cv.px(bx - 1, 84, c(p_ramp, 5))

    return cv


def build_winery_brewery() -> Canvas:
    """`fm-bld-winery-brewery` (7x6 = 112x96): Copper kettle vent, grapevine roof & oak barrel arbor."""
    cv = Canvas(7, 6)

    # 1. Ground contact shadow
    cv.drop_shadow(6, 82, 108, 92, c("asphalt", 0))

    # 2. Gleaming Copper Brew-Kettle Vent Stack on Left Roof (x=15..27, y=3..28)
    cv.outline_box(16, 4, 26, 8, c("orange", 4), c("wood", 1), hi=c("yellow", 5))
    cv.vline(21, 2, 5, c("orange", 3))
    for y in range(8, 28):
        for x in range(17, 25):
            nx = x - 20.5
            col = c("yellow", 4) if nx < -1.0 else (c("orange", 4) if nx < 1.5 else c("orange", 2))
            if x in (17, 24):
                col = c("wood", 1)
            cv.px(x, y, col)
    cv.hline(17, 25, 14, c("steel", 2))
    cv.hline(17, 25, 21, c("steel", 2))

    # 3. 3/4 Mediterranean Terracotta Barrel-Tile Winery Roof (`x=6..78`, `y=10..45`)
    for y in range(10, 45):
        prog = (y - 10) / 35.0
        inset = int((1.0 - prog) * 5)
        lx, rx = 6 + inset, 78 - inset // 2
        ry = (y - 10) % 4
        for x in range(lx, rx):
            if 17 <= x <= 24 and y < 24:
                continue  # keep copper stack visible
            if x in (lx, rx - 1) or y == 10:
                cv.px(x, y, c("rooftile", 0))
            elif (x - lx) % 5 == 0:
                cv.px(x, y, c("rooftile", 2))
            elif (x - lx) % 5 in (1, 2):
                cv.px(x, y, c("rooftile", 5 if (ry < 2 and y < 30) else 4))
            else:
                cv.px(x, y, c("rooftile", 3 if ry < 3 else 1))
    cv.hline(6, 79, 44, c("darkwood", 3))
    cv.hline(6, 79, 45, c("darkwood", 1))

    # Sprawling Lush Grapevines & Purple Grape Clusters Draping Across the Roof & Eaves!
    vine_nodes = [
        (36, 26, 7, 4), (46, 30, 8, 5), (56, 34, 9, 5),
        (66, 37, 8, 5), (74, 41, 7, 4), (30, 39, 6, 3),
    ]
    for vx, vy, vrx, vry in vine_nodes:
        cv.foliage_mound(vx, vy, vrx, vry, ramp="foliage", seed=vx)
    # Dangling purple grape clusters along the eaves!
    for gx, gy in ((33, 45), (44, 44), (60, 45), (70, 46)):
        for dx, dy in ((0, 0), (1, 0), (-1, 1), (0, 1), (1, 1), (0, 2), (1, 2), (0, 3)):
            cv.px(gx + dx, gy + dy, c("maple", 1) if dx + dy > 1 else c("pink", 2))
        cv.px(gx, gy, c("pink", 4))

    # 4. Coursed Warm Limestone & Dark-Oak Timber Winery Hall Facade (x=8..76, y=46..86)
    for y in range(46, 86):
        ry = (y - 46) % 5
        r_idx = (y - 46) // 5
        off = 5 if (r_idx % 2) else 0
        for x in range(8, 76):
            if ry == 4 or (x + off) % 10 == 0:
                cv.px(x, y, c("stone", 3))
            elif ry == 0 and (x + r_idx) % 3 != 0:
                cv.px(x, y, c("cream", 6))
            else:
                cv.px(x, y, c("cream", 5 if (x // 10 + r_idx) % 2 == 0 else 4))
    # Heavy dark-oak timber framing posts
    for tx in (8, 37, 67, 74):
        cv.rect(tx, 46, tx + 3, 86, c("darkwood", 3))
        cv.vline(tx, 46, 86, c("darkwood", 1))
    draw_stone_plinth(cv, 6, 82, 106, 90, course_h=4)

    # 5. Left Amber-Lit Brewery Tasting Window showing gleaming copper vat inside (x=14..33, y=54..73)
    cv.outline_box(14, 54, 33, 73, c("darkwood", 2), c("darkwood", 0), hi=c("darkwood", 4))
    cv.rect(16, 56, 31, 71, c("orange", 2))
    cv.ellipse_fill(23, 65, 5, 5, c("orange", 4))  # copper brew kettle silhouette inside
    cv.ellipse_fill(22, 64, 3, 3, c("yellow", 5))
    cv.vline(23, 56, 71, c("darkwood", 3))
    cv.hline(16, 31, 63, c("darkwood", 3))
    cv.outline_box(13, 72, 34, 75, c("stone", 5), c("stone", 2))

    # 6. Arched Heavy Oak Cellar Doors (x=41..65, y=54..87) + Decorative Barrel Emblem Above!
    # Stone arch voussoirs around cellar doorway
    cv.ellipse_fill(53, 58, 13, 8, c("stone", 4))
    cv.ellipse_fill(53, 59, 11, 7, c("darkwood", 1))
    cv.rect(41, 58, 65, 87, c("stone", 4))
    cv.outline_box(43, 58, 63, 87, c("wood", 3), c("darkwood", 1), hi=c("wood", 5))
    cv.vline(53, 53, 87, c("darkwood", 1))
    # Iron strap hinges & brass ring pulls
    for hy in (63, 77):
        cv.hline(44, 51, hy, c("steel", 1))
        cv.hline(55, 62, hy, c("steel", 1))
    cv.px(50, 70, c("yellow", 4))
    cv.px(56, 70, c("yellow", 4))

    # Carved Decorative Oak Barrel Sign Emblem mounted above arch (x=45..61, y=36..49)!
    cv.outline_box(45, 37, 61, 48, c("wood", 4), c("darkwood", 1), hi=c("cedar", 5))
    cv.vline(48, 38, 47, c("steel", 2))
    cv.vline(57, 38, 47, c("steel", 2))
    cv.hline(46, 60, 42, c("wood", 2))
    cv.ellipse_fill(53, 42, 2, 2, c("pink", 3))  # grape seal on sign barrel!

    # 7. Right Timber Grape-Arbor Pergola (`x=76..106, y=28..86`) + Stacked Aging Oak Wine Barrels!
    # Sloped wooden trellis rafters & purlins from y=28 down to front beam y=45 for true 3/4 arbor depth!
    for py in (29, 34, 39):
        cv.hline(75, 105, py, c("darkwood", 2))
        cv.hline(75, 105, py + 1, c("cedar", 3))
    for rx in range(77, 106, 6):
        cv.rect(rx, 28, rx + 2, 46, c("cedar", 4))
        cv.vline(rx + 2, 28, 46, c("darkwood", 1))
    cv.outline_box(75, 45, 107, 49, c("darkwood", 3), c("darkwood", 1), hi=c("cedar", 4))
    cv.foliage_mound(84, 33, 8, 5, ramp="foliage", seed=81)
    cv.foliage_mound(96, 35, 8, 5, ramp="foliage", seed=93)
    cv.foliage_mound(85, 41, 9, 5, ramp="foliage", seed=85)
    cv.foliage_mound(98, 42, 8, 5, ramp="foliage", seed=97)
    # Hanging purple grape clusters under pergola!
    for gx, gy in ((80, 49), (88, 48), (95, 49), (101, 48)):
        for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1), (-1, 1), (0, 2), (0, 3)):
            cv.px(gx + dx, gy + dy, c("maple", 1) if dy >= 2 else c("pink", 2))
        cv.px(gx, gy, c("pink", 4))

    # Pergola timber posts & shaded patio back
    cv.rect(76, 49, 104, 83, c("stone", 2))
    for px0 in (76, 102):
        cv.outline_box(px0, 48, px0 + 3, 86, c("darkwood", 3), c("darkwood", 1), hi=c("cedar", 3))

    # Pyramid of 3 Horizontal Aging Oak Wine Barrels with Iron Hoops & Brass Spigots (x=78..102, y=62..86)!
    def draw_oak_barrel(bx: int, by: int, bw: int = 12, bh: int = 10) -> None:
        cv.ellipse_fill(bx + bw // 2, by + bh // 2, bw // 2 + 1, bh // 2, c("darkwood", 1))
        cv.outline_box(bx + 1, by + 1, bx + bw - 1, by + bh - 1, c("wood", 4), c("darkwood", 2), hi=c("cedar", 5))
        cv.vline(bx + 3, by + 1, by + bh - 1, c("steel", 2))
        cv.vline(bx + bw - 4, by + 1, by + bh - 1, c("steel", 2))
        # Round barrel front head + brass tap spigot
        cv.ellipse_fill(bx + bw // 2, by + bh // 2, 3, 3, c("cedar", 4))
        cv.px(bx + bw // 2, by + bh // 2 + 1, c("yellow", 5))

    draw_oak_barrel(78, 74, 12, 10)
    draw_oak_barrel(90, 74, 12, 10)
    draw_oak_barrel(84, 65, 12, 10)

    # Green glass wine bottles & wooden crate beside cellar door (x=28..40, y=77..88)
    cv.outline_box(28, 80, 39, 88, c("cedar", 3), c("wood", 1), hi=c("cedar", 5))
    for btx in (30, 33, 36):
        cv.vline(btx, 76, 81, c("green", 3))
        cv.px(btx, 75, c("red", 4))  # wax-sealed bottle neck!

    return cv


def build_creek_wood_bridge() -> Canvas:
    """`fm-str-creek-wood-bridge` (5x3 = 80x48): Arched 3/4 timber deck, barked log rails & stone piers."""
    cv = Canvas(5, 3)

    def arch_dy(x: int) -> int:
        """Graceful 4px upward arch camber peaking at bridge center x=40 (`dy = -4` at center, `0` at ends)."""
        t = (x - 39.5) / 38.0
        return -int(round(4.0 * max(0.0, 1.0 - t * t)))

    # 1. Under-bridge bank drop shadow at left & right stone abutments
    cv.drop_shadow(1, 38, 16, 46, c("asphalt", 0))
    cv.drop_shadow(64, 38, 79, 46, c("asphalt", 0))

    # 2. Left & Right River-Stone Masonry Abutment Piers (`x=1..13` and `x=67..79`, `y=15..44`)
    draw_stone_plinth(cv, 1, 16, 13, 44, course_h=4)
    draw_stone_plinth(cv, 67, 16, 79, 44, course_h=4)

    # Diagonal timber knee-brace struts under the arch (`x=12..25` and `x=55..68`)
    for k in range(11):
        cv.rect(12 + k, 41 - (k * 2) // 3, 15 + k, 43 - (k * 2) // 3, c("darkwood", 2))
        cv.rect(65 - k, 41 - (k * 2) // 3, 68 - k, 43 - (k * 2) // 3, c("darkwood", 2))

    # 3. North (Back) Peeled-Log Railing (`x=6..74`, behind deck!)
    for x in range(7, 73):
        ay = arch_dy(x)
        cv.px(x, 6 + ay, c("darkwood", 1))
        cv.px(x, 7 + ay, c("cedar", 5))
        cv.px(x, 8 + ay, c("cedar", 3))
        cv.px(x, 9 + ay, c("darkwood", 2))
        cv.px(x, 12 + ay, c("cedar", 4))
        cv.px(x, 13 + ay, c("wood", 2))

    for px0 in (6, 22, 38, 54, 70):
        ay = arch_dy(px0 + 2)
        cv.outline_box(px0, 4 + ay, px0 + 5, 17 + ay, c("wood", 3), c("darkwood", 1))
        cv.vline(px0 + 1, 5 + ay, 16 + ay, c("cedar", 4))
        cv.rect(px0 + 1, 4 + ay, px0 + 4, 6 + ay, c("cream", 5))

    # 4. Wide Cambered 3/4 Transverse Timber Plank Walkway Deck (`x=2..78`, `y = 15+ay .. 34+ay`)
    for x in range(2, 78):
        ay = arch_dy(x)
        top_y = 15 + ay
        bot_y = 34 + ay
        plank_idx = (x - 2) // 5
        px_in = (x - 2) % 5
        is_gap = px_in == 0 and 5 < x < 75
        for y in range(top_y, bot_y):
            if y == top_y or y == bot_y - 1:
                cv.px(x, y, c("darkwood", 2))
            elif is_gap:
                cv.px(x, y, c("wood", 2))
            else:
                in_track = 4 <= (y - top_y) <= 12
                if px_in == 1:
                    col = c("cedar", 5 if in_track else 4)
                elif (plank_idx + y) % 8 == 0:
                    col = c("wood", 4)
                else:
                    col = c("cedar", 4 if (plank_idx % 2 == 0 or in_track) else 3)
                cv.px(x, y, col)
        # Subtle shadow cast by north & south log curb timbers onto deck edges
        cv.px(x, top_y + 1, c("wood", 2))
        cv.px(x, bot_y - 2, c("wood", 2))

    # 5. Exposed Heavy Arched Timber Stringer Beam beneath Front Edge (`x=4..76`, `y = 34+ay .. 39+ay`)
    for x in range(4, 76):
        ay = arch_dy(x)
        sy = 34 + ay
        cv.px(x, sy, c("wood", 4))
        cv.px(x, sy + 1, c("wood", 3))
        cv.px(x, sy + 2, c("darkwood", 3))
        cv.px(x, sy + 3, c("darkwood", 1))

    # 6. South (Foreground) Sturdy Log Handrail & Posts (`y = 26+ay .. 38+ay`) leaving clean 11px walkway!
    for x in range(7, 73):
        ay = arch_dy(x)
        cv.px(x, 26 + ay, c("darkwood", 1))
        cv.px(x, 27 + ay, c("cedar", 6))
        cv.px(x, 28 + ay, c("cedar", 4))
        cv.px(x, 29 + ay, c("darkwood", 2))
        cv.px(x, 30 + ay, c("wood", 2))  # rail shadow on deck

    for px0 in (6, 22, 38, 54, 70):
        ay = arch_dy(px0 + 2)
        cv.outline_box(px0, 24 + ay, px0 + 5, 38 + ay, c("wood", 4), c("darkwood", 1))
        cv.vline(px0 + 1, 25 + ay, 37 + ay, c("cedar", 4))
        cv.rect(px0 + 1, 24 + ay, px0 + 4, 26 + ay, c("cream", 5))

    return cv


# ==============================================================================
# PART 4: BUILD MANIFEST, STRICT METRIC CHECK, PUBLISH & 3x PREVIEW SHEET
# ==============================================================================


def render_preview_3x(items: list[dict], out_path: Path, scale: int = 3) -> None:
    """Render all 14 pieces at exact `3x` NEAREST onto `/tmp/preview_w10.png` for visual QA."""
    pad = 16
    label_h = 18
    cols = 4
    # Group into rows of 4
    rows: list[list[dict]] = [items[i : i + cols] for i in range(0, len(items), cols)]

    row_heights: list[int] = []
    row_widths: list[int] = []
    for r_items in rows:
        max_h = max(it["canvas"].h * scale + label_h + pad for it in r_items)
        tot_w = pad + sum(max(196, it["canvas"].w * scale) + pad for it in r_items)
        row_heights.append(max_h)
        row_widths.append(tot_w)

    sheet_w = max(row_widths)
    sheet_h = pad + sum(row_heights)
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (30, 32, 42, 255))
    draw = ImageDraw.Draw(sheet)

    cy = pad
    for r_idx, r_items in enumerate(rows):
        cx = pad
        for it in r_items:
            cv: Canvas = it["canvas"]
            sw, sh = cv.w * scale, cv.h * scale
            cell_w = max(196, sw)
            # Subtle checker backdrop inside sprite bounding box so binary silhouette stands out
            bx = cx + (cell_w - sw) // 2
            by = cy + label_h
            for py in range(0, sh, 12):
                for px in range(0, sw, 12):
                    chk = (44, 47, 60, 255) if ((px // 12 + py // 12) % 2 == 0) else (36, 39, 50, 255)
                    draw.rectangle([bx + px, by + py, min(bx + sw - 1, bx + px + 11), min(by + sh - 1, by + py + 11)], fill=chk)
            up = cv.im.resize((sw, sh), Image.Resampling.NEAREST)
            sheet.alpha_composite(up, (bx, by))
            draw.text((cx + 2, cy + 2), f"{it['id']} ({it['w']}x{it['h']})", fill=(230, 232, 240, 255))
            cx += cell_w + pad
        cy += row_heights[r_idx]

    sheet.save(out_path, format="PNG")
    print(f"[w10] Saved 3x visual QA preview -> {out_path} ({sheet.width}x{sheet.height})")


def main() -> None:
    items = [
        {
            "id": "fm-ter-meadow-grass",
            "name": "목초지 푸른 잔디 바닥",
            "type": "terrain",
            "w": 4,
            "h": 4,
            "place": "ground",
            "tags": ["farm-valley", "terrain", "grass", "meadow", "pasture"],
            "description": "목초지 푸른 잔디 바닥 (2-4px 클러스터 저대비 잔디 타일)",
            "canvas": build_meadow_grass(),
        },
        {
            "id": "fm-ter-dirt-lane",
            "name": "다진 농장 황토 흙길",
            "type": "terrain",
            "w": 4,
            "h": 4,
            "place": "ground",
            "tags": ["farm-valley", "terrain", "dirt", "road", "lane"],
            "description": "다진 농장 황토 흙길 바닥 타일",
            "canvas": build_dirt_lane(),
        },
        {
            "id": "fm-ter-tilled-soil",
            "name": "촉촉하게 갈아놓은 밭이랑 흙바닥",
            "type": "terrain",
            "w": 4,
            "h": 4,
            "place": "ground",
            "tags": ["farm-valley", "terrain", "soil", "tilled", "farmland"],
            "description": "촉촉하게 갈아놓은 8px 수평 밭이랑 흙바닥",
            "canvas": build_tilled_soil(),
        },
        {
            "id": "fm-ter-cobble-yard",
            "name": "농장 마당 둥근 돌포석",
            "type": "terrain",
            "w": 4,
            "h": 4,
            "place": "ground",
            "tags": ["farm-valley", "terrain", "cobble", "stone", "yard"],
            "description": "농장 마당 8px 단 높이 둥근 돌포석 바닥",
            "canvas": build_cobble_yard(),
        },
        {
            "id": "fm-ter-stream-water",
            "name": "맑은 시골 개울물 바닥",
            "type": "terrain",
            "w": 4,
            "h": 4,
            "place": "ground",
            "passage": "blocked",
            "tags": ["farm-valley", "terrain", "water", "stream", "creek"],
            "description": "잔물결이 흐르는 맑은 시골 개울물 바닥 (통행 불가)",
            "canvas": build_stream_water(),
        },
        {
            "id": "fm-ter-pine-floor",
            "name": "농가 실내 따뜻한 소나무 널마루",
            "type": "terrain",
            "w": 4,
            "h": 4,
            "place": "ground",
            "tags": ["farm-valley", "terrain", "indoor", "wood", "floor"],
            "description": "농가 실내 따뜻한 소나무 널마루 바닥",
            "canvas": build_pine_floor(),
        },
        {
            "id": "fm-bld-farmhouse-cottage",
            "name": "박공 농가 본채",
            "type": "building",
            "w": 7,
            "h": 7,
            "tags": ["farm-valley", "building", "farmhouse", "cottage", "home"],
            "description": "붉은 벽돌 굴뚝과 나무 포치·꽃창틀이 있는 아늑한 박공 농가 본채",
            "canvas": build_farmhouse_cottage(),
        },
        {
            "id": "fm-bld-red-gambrel-barn",
            "name": "클래식 붉은 외양간",
            "type": "building",
            "w": 8,
            "h": 8,
            "tags": ["farm-valley", "building", "barn", "livestock", "hayloft"],
            "description": "흰색 X자 대문과 건초 다락창이 있는 클래식 붉은 외양간(Gambrel Barn)",
            "canvas": build_red_gambrel_barn(),
        },
        {
            "id": "fm-bld-stone-grain-silo",
            "name": "원통형 석조 곡물 사일로",
            "type": "building",
            "w": 3,
            "h": 8,
            "tags": ["farm-valley", "building", "silo", "grain", "stone"],
            "description": "은빛 원뿔 지붕과 사다리가 달린 원통형 석조 곡물 사일로",
            "canvas": build_stone_grain_silo(),
        },
        {
            "id": "fm-bld-dutch-windmill",
            "name": "네 날개 풍차 방앗간",
            "type": "building",
            "w": 6,
            "h": 9,
            "tags": ["farm-valley", "building", "windmill", "mill", "flour"],
            "description": "캔버스 네 날개 풍차와 석조 기단 제분소 방앗간",
            "canvas": build_dutch_windmill(),
        },
        {
            "id": "fm-bld-glass-greenhouse",
            "name": "백색 철골 유리 온실",
            "type": "building",
            "w": 7,
            "h": 6,
            "tags": ["farm-valley", "building", "greenhouse", "glass", "garden"],
            "description": "내부에 푸른 작물과 꽃이 비치는 백색 철골 유리 온실",
            "canvas": build_glass_greenhouse(),
        },
        {
            "id": "fm-bld-farmers-market-hall",
            "name": "농산물 직판장 상점",
            "type": "building",
            "w": 7,
            "h": 6,
            "tags": ["farm-valley", "building", "market", "shop", "produce"],
            "description": "줄무늬 차양과 청과물 진열대가 펼쳐진 농산물 직판장 상점",
            "canvas": build_farmers_market_hall(),
        },
        {
            "id": "fm-bld-winery-brewery",
            "name": "수제 양조장 공방",
            "type": "building",
            "w": 7,
            "h": 6,
            "tags": ["farm-valley", "building", "winery", "brewery", "barrel"],
            "description": "오크통 장식과 포도 덩굴 지붕이 있는 수제 양조장 공방",
            "canvas": build_winery_brewery(),
        },
        {
            "id": "fm-str-creek-wood-bridge",
            "name": "개울 위 통나무 난간 목조 다리",
            "type": "structure",
            "w": 5,
            "h": 3,
            "tags": ["farm-valley", "structure", "bridge", "wood", "creek"],
            "description": "개울 위 통나무 난간 목조 다리",
            "canvas": build_creek_wood_bridge(),
        },
    ]

    verify_and_publish("w10", "farm-valley", items)

    pieces_dir = ROOT / "tiledata" / "farm-valley" / "ogv2-w12" / "pieces"
    for it in items:
        if it.get("place") == "ground":
            rep = verify_sprite(pieces_dir / f"{it['id']}.png")
            print(
                f"  [ground] {it['id']:24s} colors={rep.unique_colors} "
                f"dL={rep.oklab_dl_span:5.2f} adj={rep.adj_oklab_dl:4.2f}"
            )

    render_preview_3x(items, Path("/tmp/preview_w10.png"), scale=3)


if __name__ == "__main__":
    main()
