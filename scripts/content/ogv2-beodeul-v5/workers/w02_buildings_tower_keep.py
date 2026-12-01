#!/usr/bin/env python3
"""Worker W02 — `beodeul-ogv2-v5` Carbon Medium 1-Pass Architecture & Fortifications.

Sculpts 5 3/4 top-down sprites locked 100% to `fable-city.json` (`pv=0, av=0, #000000=0`):
1. `bd-v5-bld-mage-sanctum-tower` (4x6 = 64x96px, 12f, door at cell (2,5) = x=32..47, y=80..95)
2. `bd-v5-bld-ruined-keep-watch`  (5x5 = 80x80px,  8f, door at cell (2,4) = x=32..47, y=64..79)
3. `bd-v5-bld-checkpoint-gate`    (5x4 = 80x64px,  8f, walk-through center aisle x=32..47, y=32..63)
4. `bd-v5-palisade-watchtower`    (2x4 = 32x64px,  8f, frontier log watchtower + 8f cresset fire)
5. `bd-v5-stairs-ruin-wide`       (2x2 = 32x32px,  1f, full 32x32 walkable ruin sanctuary stairs)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

WORKER_DIR = Path(__file__).resolve().parent
if str(WORKER_DIR) not in sys.path:
    sys.path.insert(0, str(WORKER_DIR))

from ogv2_craft_v5 import (  # noqa: E402
    TRANSPARENT,
    Canvas,
    draw_flame,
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


# ==============================================================================
# 1. bd-v5-bld-mage-sanctum-tower (4x6 = 64x96px, 12 frames)
#    Cylindrical 3/4 Mage Association / Arcane Library Tower
#    Entrance door at cell (2,5) = x=32..47, y=80..95.
# ==============================================================================


def _cyl_droop(x: float, cx: float, radius: float, amp: float) -> int:
    """Downward 3/4 foreshortened ellipse droop across cylinder width."""
    if radius <= 0:
        return 0
    u = max(-1.0, min(1.0, (x - cx) / radius))
    return int(round(amp * math.sqrt(max(0.0, 1.0 - u * u))))


def _draw_lancet_stained_window(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    shade_bias: int = 0,
    rose_top: bool = False,
    seed: int = 11,
) -> None:
    """Carved Gothic lancet stained-glass window with stone frame, mullions & arcane glow."""
    w = x1 - x0 + 1
    cx = (x0 + x1) * 0.5
    arch_h = max(3, w // 2 + 1)

    # Outer stone frame & pointed arch
    for y in range(y0, y1 + 1):
        dy_top = y - y0
        if dy_top < arch_h:
            t = (dy_top + 0.6) / arch_h
            half = max(0.8, (w * 0.5) * (t ** 0.72))
        else:
            half = w * 0.5
        lx = int(math.ceil(cx - half))
        rx_p = int(math.floor(cx + half))
        for x in range(lx, rx_p + 1):
            on_border = (x == lx or x == rx_p or y == y0 or y == y1)
            if on_border:
                if x <= cx and y < y1:
                    c = rc("white", max(1, 5 + shade_bias)) if shade_bias >= 0 else rc("stone", max(2, 5 + shade_bias))
                elif y == y1:
                    c = rc("white", max(2, 5 + shade_bias))
                else:
                    c = rc("ibushi", max(1, 2 + shade_bias))
                cv.px(x, y, c)
            else:
                # Stained glass diamond leadlight interior
                gx = x - lx
                gy = y - y0
                h = hash2d(x, y, seed)
                if ((gx + gy) % 4 == 0) and gy > 2:
                    c = rc("navy", 1)
                elif gy < arch_h + 1 and abs(x - cx) <= 1.1 and rose_top:
                    c = rc("yellow", 5)
                else:
                    glow = 5 - abs(int(round(x - cx))) // 2 + shade_bias
                    if (h % 7) == 0:
                        c = rc("yellow", max(3, min(5, glow)))
                    elif (gy % 5) < 2:
                        c = rc("glass", max(2, min(6, glow + 1)))
                    else:
                        c = rc("blue", max(2, min(5, glow)))
                cv.px(x, y, c)

    # Central stone/gold mullion for wider windows
    if w >= 8:
        mx = int(round(cx))
        cv.vline(mx, y0 + 3, y1 - 1, rc("ibushi", 1))
        cv.hline(x0 + 1, x1 - 1, y0 + arch_h + 2, rc("yellow", 3))
        if rose_top:
            cv.px(mx, y0 + 3, rc("yellow", 5))
            cv.px(mx - 1, y0 + 4, rc("glass", 6))
            cv.px(mx + 1, y0 + 4, rc("glass", 6))

    # Projecting stone sill + under-shadow
    cv.hline(x0 - 1, x1 + 1, y1, rc("coolwhite", max(1, 4 + shade_bias)))
    cv.hline(x0, x1, y1 + 1, rc("ibushi", 1))


def build_mage_sanctum_tower() -> list[Canvas]:
    w, h, n_frames = 64, 96, 12
    base = Canvas(w, h)
    cx = 31.5

    # 1. Grounded 2-step elliptical contact shadow at tower base
    draw_ground_shadow(base, 32.5, 90.5, 27.5, 4.8, outer=rc("pavement", 1), inner=rc("ink", 0))

    # 2. Flared cylindrical stone plinth (y=78..93, x=7..56) curving in 3/4
    plinth_l, plinth_r = 7, 56
    plinth_rad = (plinth_r - plinth_l) * 0.5
    for x in range(plinth_l, plinth_r + 1):
        nx = (x - cx) / plinth_rad
        droop = _cyl_droop(x, cx, plinth_rad, 3.0)
        y_top = 79 + droop
        y_bot = 90 + droop
        for y in range(y_top, y_bot + 1):
            ry = y - y_top
            bh = hash2d((x + (4 if ry >= 5 else 0)) // 7, ry // 4, 201)
            if x == plinth_l or x == plinth_r or y == y_bot:
                c = rc("stone", 1) if x < cx else rc("ibushi", 0)
            elif ry == 0:
                # Top molded bevel of flared plinth
                if nx < -0.35:
                    c = rc("white", 6)
                elif nx < 0.25:
                    c = rc("coolwhite", 4)
                else:
                    c = rc("ibushi", 3)
            elif ry == 5:
                c = rc("stone", 1) if nx < 0.2 else rc("ibushi", 1)
            else:
                if nx < -0.50:
                    c = rc("white", 4 + (bh % 2))
                elif nx < -0.05:
                    c = rc("coolwhite", 3 + (bh % 2))
                elif nx < 0.42:
                    c = rc("stone", 3 + (bh % 2) - 1)
                else:
                    c = rc("ibushi", 1 + (bh % 2))
                if ((x + (3 if ry > 5 else 0)) % 7 == 0) and 1 < ry < y_bot - y_top:
                    c = rc("ibushi", 2 if nx < 0 else 1)
            base.px(x, y, c)

    # 3. Cylindrical coursed limestone & slate masonry shaft (x=10..53, y=38..82)
    shaft_l, shaft_r = 10, 53
    shaft_rad = (shaft_r - shaft_l) * 0.5
    for x in range(shaft_l, shaft_r + 1):
        nx = (x - cx) / shaft_rad
        droop = _cyl_droop(x, cx, shaft_rad, 2.6)
        y_top = 38
        y_bot = 80 + droop
        # Foreshorten horizontal stone block widths near cylinder edges
        bw = 4 if abs(nx) > 0.72 else (6 if abs(nx) > 0.40 else 8)
        for y in range(y_top, y_bot + 1):
            ye = y - droop
            course = (ye - 38) // 5
            ry = (ye - 38) % 5
            stagger = (bw // 2) if (course % 2 == 1) else 0
            bx = (x - shaft_l + stagger) // bw
            rx_m = (x - shaft_l + stagger) % bw
            bh = hash2d(bx, course, 307)
            ph = hash2d(x, y, 311)

            if x == shaft_l:
                c = rc("stone", 1)
            elif x == shaft_r:
                c = rc("ibushi", 0)
            else:
                is_mortar = (ry == 4) or (rx_m == 0 and x > shaft_l + 1)
                if nx < -0.55:
                    ramp, idx = "white", (3 if is_mortar else 5 + (1 if ry == 0 else (bh % 2) - 1))
                elif nx < -0.12:
                    ramp, idx = "coolwhite", (2 if is_mortar else 4 + (1 if ry == 0 else (bh % 2) - 1))
                elif nx < 0.32:
                    ramp, idx = "stone", (2 if is_mortar else 4 + (1 if ry == 0 else (bh % 2) - 1))
                elif nx < 0.72:
                    ramp, idx = "ibushi", (1 if is_mortar else 3 + (1 if ry == 0 else -(bh % 2)))
                else:
                    ramp, idx = "ibushi", (1 if is_mortar else 2 - (bh % 2))
                if not is_mortar and (ph & 19) == 0:
                    idx += 1
                c = rc(ramp, idx)
            base.px(x, y, c)

    # Subtle side pilaster buttresses on lower tier (x=8..10 and x=53..55, y=66..85)
    for y in range(66, 85):
        base.px(8, y, rc("stone", 1))
        base.px(9, y, rc("white", 5 if y % 5 != 4 else 3))
        base.px(10, y, rc("coolwhite", 4))
        base.px(53, y, rc("ibushi", 2))
        base.px(54, y, rc("ibushi", 1))
        base.px(55, y, rc("ibushi", 0))
    base.hline(8, 10, 65, rc("white", 6))
    base.hline(53, 55, 65, rc("ibushi", 3))

    # Two curved 3/4 molded limestone stringcourses (at y=54 and y=69)
    for band_y in (54, 69):
        for x in range(shaft_l - 1, shaft_r + 2):
            nx = (x - cx) / (shaft_rad + 1.0)
            yb = band_y + _cyl_droop(x, cx, shaft_rad + 1.0, 2.6)
            if x == shaft_l - 1 or x == shaft_r + 1:
                base.px(x, yb, rc("ibushi", 1 if x > cx else 2))
                base.px(x, yb + 1, rc("ibushi", 0))
            else:
                top_c = rc("white", 6) if nx < -0.2 else (rc("coolwhite", 4) if nx < 0.35 else rc("ibushi", 3))
                mid_c = rc("coolwhite", 3) if nx < 0.0 else (rc("stone", 3) if nx < 0.45 else rc("ibushi", 2))
                shd_c = rc("stone", 2) if nx < -0.1 else rc("ibushi", 1)
                base.px(x, yb, top_c)
                base.px(x, yb + 1, mid_c)
                base.px(x, yb + 2, shd_c)

    # 4. Corbelled observatory gallery / machicolation ring under roof eaves (y=36..42)
    gal_l, gal_r = 8, 55
    gal_rad = (gal_r - gal_l) * 0.5
    for x in range(gal_l, gal_r + 1):
        nx = (x - cx) / gal_rad
        yg = 37 + _cyl_droop(x, cx, gal_rad, 2.8)
        if x == gal_l or x == gal_r:
            for dy in range(4):
                base.px(x, yg + dy, rc("ibushi", 0 if x > cx else 1))
        else:
            c_hi = rc("white", 6) if nx < -0.2 else (rc("coolwhite", 4) if nx < 0.3 else rc("ibushi", 3))
            c_bd = rc("coolwhite", 3) if nx < 0.1 else rc("ibushi", 2)
            base.px(x, yg, c_hi)
            base.px(x, yg + 1, c_bd)
            # Spaced stone corbel brackets every 4px
            if (x - gal_l) % 4 in (1, 2):
                base.px(x, yg + 2, rc("white", 4) if nx < -0.2 else rc("stone", 3 if nx < 0.35 else 1))
                base.px(x, yg + 3, rc("stone", 2) if nx < 0.1 else rc("ibushi", 1))
            else:
                base.px(x, yg + 2, rc("ibushi", 1))
                base.px(x, yg + 3, rc("ink", 0))

    # 5. Arched Gothic stained-glass lancet windows (curved tier placement)
    _draw_lancet_stained_window(base, 14, 43, 19, 52, shade_bias=1, seed=41)
    _draw_lancet_stained_window(base, 27, 44, 36, 54, shade_bias=0, rose_top=True, seed=43)
    _draw_lancet_stained_window(base, 44, 43, 49, 52, shade_bias=-1, seed=47)

    # Mid-tier grand arcane library window on sunlit left-center & stair lancet on right
    _draw_lancet_stained_window(base, 15, 58, 24, 69, shade_bias=1, rose_top=True, seed=53)
    _draw_lancet_stained_window(base, 45, 59, 49, 67, shade_bias=-1, seed=59)

    # 6. Steep Conical Blue-Slate Roof (y=15..39, x=5..58) — pixel-exact scan (zero gaps!)
    apex_y = 15
    eave_base_y = 35
    for x in range(5, 59):
        dx = x - cx
        abs_dx = abs(dx)
        # Solve cone outer boundary y_min(x) where half_w(t) >= abs_dx
        # At apex (y=15) half_w=2.5; at eave_base_y (y=35) half_w=27.0
        if abs_dx <= 2.5:
            y_start = apex_y
        else:
            t_min = ((abs_dx - 2.5) / 24.5) ** (1.0 / 0.90)
            if t_min > 1.0:
                continue
            y_start = apex_y + int(math.ceil(t_min * (eave_base_y - apex_y)))
        y_end = eave_base_y + _cyl_droop(x, cx, 27.0, 3.4)
        for y in range(y_start, y_end + 1):
            t_cone = max(0.05, min(1.0, (y - apex_y) / float(max(1, y_end - apex_y))))
            half_w_here = 2.5 + 24.5 * (t_cone ** 0.90)
            nx = max(-1.0, min(1.0, dx / max(1.0, half_w_here)))
            on_left_edge = (y == y_start and dx < -2.5) or (x == 5)
            on_right_edge = (y == y_start and dx > 2.5) or (x == 58)
            if on_left_edge:
                c = rc("tile", 1)
            elif on_right_edge or y == y_end:
                c = rc("kawara", 0)
            elif y == y_end - 1:
                c = rc("tile", 5) if nx < -0.15 else (rc("kawara", 5) if nx < 0.35 else rc("kawara", 2))
            else:
                yc = y - _cyl_droop(x, cx, max(3.0, half_w_here), 2.8 * t_cone)
                shingle_row = (yc - apex_y) % 3
                shingle_col = (x + (2 if ((yc - apex_y) // 3) % 2 else 0)) % 4
                is_overlap = (shingle_row == 2) or (shingle_col == 0 and t_cone > 0.25)
                spec = 1.0 - min(1.0, abs(nx + 0.42) / 0.52)
                if spec > 0.66:
                    c = rc("tile", 6 if not is_overlap else 4)
                elif nx < -0.05:
                    c = rc("tile", 5 if not is_overlap else 3)
                elif nx < 0.35:
                    c = rc("kawara", 4 if not is_overlap else 2)
                elif nx < 0.72:
                    c = rc("kawara", 2 if not is_overlap else 1)
                else:
                    c = rc("kawara", 1 if not is_overlap else 0)
            base.px(x, y, c)

    # Crisp roof eave lip + gabled arcane dormer on front-left cone slope (x=18..26, y=23..33)
    for dy in range(6):
        dx = dy
        base.hline(22 - dx, 22 + dx, 23 + dy, rc("kawara", 2))
        if dx >= 1:
            base.hline(22 - dx + 1, 22, 23 + dy, rc("tile", 5))
            base.hline(23, 22 + dx - 1, 23 + dy, rc("kawara", 3))
    base.vline(22, 20, 23, rc("yellow", 4))
    base.px(22, 20, rc("yellow", 5))
    base.rect(19, 28, 25, 33, rc("coolwhite", 4))
    base.frame(19, 28, 25, 33, rc("ibushi", 1))
    base.rect(21, 29, 23, 32, rc("glass", 5))
    base.px(22, 30, rc("yellow", 5))
    base.hline(18, 26, 33, rc("white", 5))

    # 7. Arched Oak & Brass Entrance Portal at Cell (2,5) = x=32..47, y=80..95
    # Projecting Gothic portal gable hood (x=30..47, y=68..93)
    for dy in range(9):
        span = 2 + dy
        lx = max(30, 39 - span)
        rx_p = min(47, 38 + span)
        base.hline(lx, rx_p, 67 + dy, rc("stone", 4))
        base.px(lx, 67 + dy, rc("white", 6))
        base.px(rx_p, 67 + dy, rc("ibushi", 1))
    base.px(38, 66, rc("yellow", 4))
    base.px(39, 66, rc("yellow", 3))

    # Stone portal piers (x=31..46, y=75..91)
    fill_ashlar(base, 31, 75, 46, 91, ramp="stone", base=4, course_h=4, block_w=5, seed=91, contour=False)
    base.vline(30, 75, 91, rc("white", 5))
    base.vline(47, 75, 91, rc("ibushi", 0))

    # Pointed Gothic tympanum with golden arcane astrolabe relief (x=35..42, y=70..74)
    for ty_d, (tlx, trx) in enumerate(((38, 39), (37, 40), (36, 41), (35, 42))):
        base.hline(tlx, trx, 70 + ty_d, rc("navy", 2))
    base.px(38, 71, rc("yellow", 5))
    base.px(39, 72, rc("yellow", 4))
    base.px(37, 72, rc("glass", 5))
    base.px(40, 73, rc("glass", 4))

    # Arched heavy oak & brass double doors (x=34..43, y=75..90)
    for y in range(75, 91):
        dy = y - 75
        half = 3 if dy == 0 else (4 if dy == 1 else 5)
        lx = 39 - half
        rx_p = 38 + half
        # Carved stone archivolt ring around door
        base.px(lx - 1, y, rc("white", 5) if dy > 1 else rc("white", 6))
        base.px(rx_p + 1, y, rc("ibushi", 1))
        for x in range(lx, rx_p + 1):
            if y == 75:
                c = rc("darkwood", 1)
            elif x in (38, 39):
                c = rc("darkwood", 1) if x == 39 else rc("wood", 2)
            else:
                plank = (x - 34) % 2
                c = rc("wood", 4 if (x < 39 and plank == 0) else (3 if x < 39 else 2))
            base.px(x, y, c)

    # Ornate brass strap hinges & twin knockers on the oak door
    for hy in (79, 84, 88):
        base.hline(34, 37, hy, rc("yellow", 3))
        base.hline(40, 43, hy, rc("yellow", 2))
        base.px(35, hy, rc("yellow", 5))
        base.px(42, hy, rc("yellow", 4))
    base.px(37, 82, rc("yellow", 5))
    base.px(40, 82, rc("yellow", 4))

    # Warm brass lantern sconce on left portal pier (x=29..31, y=78..82)
    base.px(30, 78, rc("steel", 1))
    base.rect(29, 79, 30, 81, rc("yellow", 5))
    base.px(29, 80, rc("white", 6))
    base.px(30, 82, rc("steel", 0))

    # 3 Stepped limestone threshold stairs squarely in cell (2,5) (x=32..46, y=90..95)
    for step_i, sy in enumerate((90, 92, 94)):
        sx0 = 33 - step_i
        sx1 = 44 + step_i
        base.hline(sx0, sx1, sy, rc("white", 5 if step_i == 0 else 4))
        base.hline(sx0, sx1, sy + 1, rc("stone", 3 - min(1, step_i)))
        base.px(sx0 - 1, sy, rc("stone", 2))
        base.px(sx1 + 1, sy + 1, rc("ibushi", 0))

    # Left-plinth manicured mana-herb bush & mossy stone joints (x=10..26, y=85..92)
    scatter_moss(base, 9, 84, 29, 92, density=5, seed=97, ramp="moss")
    draw_foliage_cluster(base, 15, 89, 4, ramp="foliage", seed=103)
    draw_foliage_cluster(base, 21, 90, 3, ramp="midori", seed=107)
    base.px(14, 88, rc("glass", 6))
    base.px(17, 89, rc("blue", 5))
    base.px(21, 89, rc("glass", 5))

    # Static golden spire collar & outer cradle prongs (y=7..16)
    base.rect(29, 15, 34, 16, rc("yellow", 3))
    base.hline(29, 34, 15, rc("yellow", 5))
    base.px(28, 16, rc("orange", 2))
    base.px(35, 16, rc("yellow", 1))
    base.vline(31, 12, 15, rc("yellow", 4))
    base.vline(32, 12, 15, rc("orange", 2))
    # Outer astrolabe crescent cradle
    for ang_deg in range(-150, 151, 8):
        rad = math.radians(ang_deg)
        ax = int(round(31.5 + 6.5 * math.sin(rad)))
        ay = int(round(8.8 + 5.2 * math.cos(rad)))
        if ay >= 7:
            base.px(ax, ay, rc("yellow", 4 if ax <= 31 else 2))
    base.px(25, 6, rc("yellow", 5))
    base.px(38, 6, rc("yellow", 3))

    # 8. Generate 12 frames — ONLY y=0..20 animates; lower shaft/roof/door stay 100% static!
    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / n_frames)

        # Rotating golden inner armillary celestial ring
        rx_ring = 0.8 + 4.4 * abs(math.cos(phase))
        tilt = 0.45 * math.sin(phase)
        for step in range(28):
            th = 2.0 * math.pi * (step / 28.0)
            px_f = 31.5 + rx_ring * math.cos(th)
            py_f = 8.5 + 4.2 * math.sin(th) + tilt * rx_ring * math.cos(th)
            ix, iy = int(round(px_f)), int(round(py_f))
            if 2 <= iy <= 14:
                cv.px(ix, iy, rc("yellow", 5 if math.sin(th) < 0 else 3))

        # Top finial needle above armillary
        cv.vline(31, 1, 3, rc("yellow", 5))
        cv.px(32, 2, rc("orange", 3))

        # Floating sapphire mana crystal pulsing & gently bobbing inside the armillary
        bob = int(round(0.9 * math.sin(phase)))
        cy_c = 8 + bob
        pulse = 0.5 + 0.5 * math.sin(phase * 2.0)

        # Faceted 5px tall sapphire crystal at x=30..33
        c_edge = rc("blue", 3 if pulse < 0.5 else 4)
        c_mid = rc("glass", 4 if pulse < 0.5 else 5)
        c_core = rc("white", 6) if pulse > 0.35 else rc("glass", 6)
        cv.px(31, cy_c - 2, c_mid)
        cv.px(32, cy_c - 2, c_edge)
        cv.hline(30, 33, cy_c - 1, c_mid)
        cv.hline(30, 33, cy_c, c_edge)
        cv.px(31, cy_c - 1, c_core)
        cv.px(31, cy_c, c_core)
        cv.px(32, cy_c - 1, rc("glass", 6))
        cv.px(31, cy_c + 1, c_mid)
        cv.px(32, cy_c + 1, c_edge)

        # Two orbiting arcane mana motes + periodic star sparkle at crown
        for m_i in range(2):
            ang = phase + m_i * math.pi
            mx = int(round(31.5 + 5.6 * math.cos(ang)))
            my = int(round(8.5 + 2.2 * math.sin(ang)))
            if 2 <= my <= 13:
                cv.px(mx, my, rc("glass", 6) if m_i == 0 else rc("blue", 5))

        spark_str = 2 if f in (2, 8) else (1 if f in (1, 3, 7, 9) else 0)
        draw_sparkle(cv, 31, 1, spark_str, core=rc("white", 6), arm=rc("glass", 5))

        frames.append(cv)

    return frames


# ==============================================================================
# 2. bd-v5-bld-ruined-keep-watch (5x5 = 80x80px, 8 frames)
#    northern_keep / Northern Fortress Ruined Stone Keep Bastion
#    Arched keep gate at x=32..47, y=56..77 (door cell (2,4) = x=32..47, y=64..79).
# ==============================================================================


def _draw_arrow_slit(cv: Canvas, cx: int, y0: int, y1: int, *, cross_y: int | None = None) -> None:
    """Splayed fortress stone embrasure with deep narrow vertical loop-hole."""
    for y in range(y0 - 1, y1 + 2):
        cv.px(cx - 2, y, rc("ibushi", 2))
        cv.px(cx - 1, y, rc("ibushi", 1))
        cv.px(cx + 1, y, rc("stone", 4))
        cv.px(cx + 2, y, rc("ibushi", 3))
    cv.hline(cx - 2, cx + 2, y0 - 1, rc("ibushi", 1))
    cv.hline(cx - 2, cx + 2, y1 + 1, rc("stone", 5))
    cv.vline(cx, y0, y1, rc("kuro", 0))
    if cross_y is not None:
        cv.hline(cx - 2, cx + 2, cross_y, rc("kuro", 0))
        cv.hline(cx - 2, cx + 2, cross_y + 1, rc("stone", 4))


def _draw_merlon_3d(cv: Canvas, x0: int, y0: int, w: int, h: int, *, ramp: str = "ibushi") -> None:
    """3/4 crenellated merlon showing bright horizontal stone cap + vertical front + right side."""
    # Top 3/4 cap (3px deep)
    fill_stone_top(cv, x0, y0, x0 + w - 1, y0 + 2, ramp="stone", base=5, slab_w=w, slab_h=3, seed=x0)
    # Front face
    fill_ashlar(cv, x0, y0 + 3, x0 + w - 2, y0 + h - 1, ramp=ramp, base=3, course_h=4, block_w=5, seed=x0 + 7, contour=False)
    # Shaded right return thickness (2px)
    cv.rect(x0 + w - 2, y0 + 2, x0 + w - 1, y0 + h - 1, rc(ramp, 1))
    cv.vline(x0, y0, y0 + h - 1, rc(ramp, 1))
    cv.vline(x0 + w - 1, y0 + 1, y0 + h - 1, rc(ramp, 0))
    cv.hline(x0, x0 + w - 1, y0, rc("stone", 2))


def build_ruined_keep_watch() -> list[Canvas]:
    w, h, n_frames = 80, 80, 8
    base = Canvas(w, h)

    # 1. Grounded contact shadows under bastion & collapsed right rubble
    draw_ground_shadow(base, 40.0, 74.0, 36.5, 4.5, outer=rc("pavement", 1), inner=rc("ink", 0))
    draw_ground_shadow(base, 67.0, 74.5, 11.0, 3.5, outer=rc("pavement", 1), inner=rc("ink", 0))

    # 2. Recessed ruined upper courtyard / allure deck (visible 3/4 top depth! y=9..29)
    # Back intact parapet wall across left turret & center keep (x=6..55, y=6..18)
    fill_ashlar(base, 7, 7, 28, 17, ramp="ibushi", base=3, course_h=4, block_w=7, seed=13)
    fill_ashlar(base, 28, 12, 56, 23, ramp="ibushi", base=2, course_h=4, block_w=7, seed=19)
    # Weathered rear battlement merlons along the center keep back wall (y=9..14)
    for mx, mh in ((30, 5), (38, 5), (46, 4)):
        _draw_merlon_3d(base, mx, 9, 5, mh, ramp="ibushi")

    # Sunken dark flagstone watch-deck inside left turret (x=8..26, y=9..17)
    fill_stone_top(base, 8, 9, 26, 17, ramp="flagstone", base=3, slab_w=6, slab_h=4, seed=23)
    # Back merlons on left turret (y=4..8)
    for mx in (6, 14, 22):
        _draw_merlon_3d(base, mx, 4, 6, 6, ramp="ibushi")

    # Tattered northern watch-banner & wooden pike on turret roof (x=19..24, y=3..14)
    base.vline(20, 2, 14, rc("darkwood", 2))
    base.px(20, 2, rc("steel", 4))
    base.poly([(21, 4), (26, 5), (24, 8), (26, 10), (21, 11)], rc("maple", 2))
    base.hline(21, 25, 5, rc("red", 3))
    base.px(22, 7, rc("yellow", 3))

    # Sunken ruined interior roof cavity on center-right (x=29..68, y=16..30)
    base.rect(29, 17, 65, 30, rc("ibushi", 1))
    # Exposed broken oak roof rafters jutting across breached keep top
    for rx0, ry0, rx1, ry1 in ((33, 18, 42, 27), (41, 17, 52, 28), (50, 19, 61, 29), (56, 22, 66, 30)):
        base.line(rx0, ry0, rx1, ry1, rc("darkwood", 3))
        base.line(rx0, ry0 - 1, rx1, ry1 - 1, rc("wood", 4))
    base.hline(31, 58, 22, rc("darkwood", 2))

    # 3. Main Fortress Ashlar Walls — Left Turret (x=6..28, y=18..64) & Center-Right Keep (x=28..72, y=26..65)
    fill_ashlar(base, 6, 18, 28, 65, ramp="ibushi", base=4, course_h=5, block_w=8, seed=31, contour=False)
    fill_ashlar(base, 28, 26, 72, 66, ramp="ibushi", base=3, course_h=6, block_w=9, seed=37, contour=False)

    # Carve jagged collapsed upper-right breach (x=51..74, y=12..36) + 3/4 wall thickness!
    collapse_profile = [
        15, 16, 18, 17, 20, 22, 21, 24, 26, 25, 28, 27,
        30, 32, 31, 34, 33, 35, 36, 38, 37, 39, 41,
    ]  # x=51..73
    for idx, x in enumerate(range(51, 74)):
        y_break = collapse_profile[idx]
        base.clear_rect(x, 0, x, y_break - 1)
        # 3/4 broken horizontal stone core thickness (4px deep sunlit rubble top!)
        base.px(x, y_break, rc("ibushi", 1))
        for t_dy in range(1, 5):
            c_top = rc("stone", 5 if (x + t_dy) % 3 != 0 else 4) if t_dy <= 2 else rc("flagstone", 3)
            base.px(x, y_break + t_dy, c_top)
        base.px(x, y_break + 5, rc("ibushi", 1))

    # Outer vertical contours of walls
    base.vline(6, 18, 63, rc("ibushi", 1))
    base.vline(7, 19, 62, rc("stone", 5))  # Sunlit left fortress edge bevel
    base.vline(28, 18, 64, rc("ibushi", 1))  # Turret-to-curtain shadow seam
    base.vline(72, 39, 65, rc("ibushi", 0))

    # Front 3/4 crenellated battlements & corbels on left turret (y=14..21) & center gatehouse (y=22..31)
    for mx in (5, 13, 21):
        _draw_merlon_3d(base, mx, 14, 7, 6, ramp="ibushi")
    base.hline(5, 28, 20, rc("stone", 4))
    for cx_b in range(7, 28, 4):
        base.rect(cx_b, 21, cx_b + 1, 22, rc("ibushi", 2))
        base.px(cx_b + 2, 21, rc("ink", 0))

    # Center intact battlements above gate (x=29..50, y=22..29) + machicolations
    for mx in (29, 37, 45):
        _draw_merlon_3d(base, mx, 22, 6, 6, ramp="ibushi")
    base.hline(29, 51, 28, rc("stone", 4))
    base.hline(29, 51, 29, rc("ibushi", 2))
    for cx_b in range(30, 50, 4):
        base.rect(cx_b, 30, cx_b + 1, 32, rc("stone", 3))
        base.rect(cx_b + 2, 30, cx_b + 3, 31, rc("ink", 0))

    # 4. Heavy Battered Stone Plinth (x=4..74, y=62..75)
    for y in range(62, 76):
        spread = (y - 62) // 4
        lx = max(4, 6 - spread)
        rx_p = min(75, 72 + spread)
        for x in range(lx, rx_p + 1):
            bh = hash2d((x + (4 if ((y - 62) // 4) % 2 else 0)) // 8, (y - 62) // 4, 401)
            if x == lx or x == rx_p or y == 75:
                c = rc("ibushi", 0 if x > 40 or y == 75 else 1)
            elif y == 62:
                c = rc("stone", 5 if x < 30 else (4 if x < 55 else 3))
            elif (y - 62) % 4 == 3 or (x % 8 == 0):
                c = rc("ibushi", 1)
            else:
                c = rc("flagstone", 3 + (bh % 2) - (1 if x > 50 else 0))
            base.px(x, y, c)

    # Tumbled cut-stone rubble boulders at collapsed bottom-right corner (x=61..78, y=60..76)
    rubble_blocks = [(62, 63, 7, 5), (68, 65, 8, 6), (60, 69, 8, 6), (67, 70, 9, 6), (73, 68, 5, 5)]
    for bx, by, bw, bh_r in rubble_blocks:
        fill_stone_top(base, bx, by, bx + bw - 1, by + 2, ramp="stone", base=4, slab_w=bw, slab_h=3, seed=bx)
        fill_ashlar(base, bx, by + 2, bx + bw - 1, by + bh_r - 1, ramp="ibushi", base=2, course_h=3, block_w=4, seed=by, contour=False)
        base.frame(bx, by, bx + bw - 1, by + bh_r - 1, rc("ibushi", 0))
        base.hline(bx + 1, bx + bw - 2, by + 1, rc("stone", 5))

    # Deep structural fracture cracks meandering down from the right breach
    for x0, y0, x1, y1 in ((56, 29, 53, 41), (53, 41, 56, 52), (63, 35, 65, 48), (65, 48, 62, 59)):
        base.line(x0, y0, x1, y1, rc("kuro", 0))
        base.line(x0 + 1, y0, x1 + 1, y1, rc("stone", 4))

    # 5. Narrow Defensive Arrow-Slits
    _draw_arrow_slit(base, 17, 29, 41, cross_y=34)
    _draw_arrow_slit(base, 17, 49, 57)
    _draw_arrow_slit(base, 59, 42, 52)

    # 6. Iron-Bound Arched Keep Gate at x=32..47, y=56..77 (Door Cell (2,4) = x=32..47, y=64..79)
    # Heavy rusticated stone voussoir arch (x=29..50, y=47..75)
    cx_g = 39.5
    for y in range(47, 75):
        for x in range(29, 51):
            dx = x - cx_g
            dy = y - 58.0
            if y < 58:
                r_dist = math.sqrt(dx * dx + (dy * 1.05) ** 2)
                in_arch = r_dist <= 10.8
                in_open = r_dist <= 7.4
            else:
                in_arch = abs(dx) <= 10.6
                in_open = abs(dx) <= 7.4
            if not in_arch:
                continue
            if not in_open:
                # Voussoir radial arch stones
                ang_bucket = int((math.atan2(dy, dx) + 3.15) * 4.5) if y < 58 else (y // 4)
                if abs(dx) <= 1.6 and y < 52:
                    c = rc("stone", 6 if y < 49 else 5)  # Keystone
                elif ang_bucket % 2 == 0:
                    c = rc("stone", 4 if dx < 0 else 3)
                else:
                    c = rc("ibushi", 4 if dx < 0 else 2)
                if abs(dx) > 9.6 or (y == 47):
                    c = rc("ibushi", 0 if dx > 0 else 1)
                base.px(x, y, c)
            else:
                # Recessed iron-bound double oak doors + upper portcullis spikes
                if y < 55:
                    if int(abs(x - 32)) % 3 == 0 or y == 53:
                        c = rc("steel", 3 if x < 40 else 2)
                    else:
                        c = rc("kuro", 0)
                elif y == 55 and int(abs(x - 32)) % 3 == 0:
                    c = rc("steel", 4)  # Portcullis spike points
                else:
                    if x in (39, 40):
                        c = rc("kuro", 0) if x == 40 else rc("darkwood", 1)
                    else:
                        plank = (x - 33) % 3
                        c = rc("darkwood", 3 if (plank == 1 and x < 40) else 2)
                        if plank == 0:
                            c = rc("darkwood", 1)
                base.px(x, y, c)

    # Heavy horizontal iron gate straps, rivets & iron ring knockers on door (y=58..73)
    for sy in (59, 65, 71):
        base.hline(33, 38, sy, rc("steel", 3))
        base.hline(41, 46, sy, rc("steel", 2))
        for rx_s in (34, 37, 42, 45):
            base.px(rx_s, sy, rc("steel", 5 if rx_s < 40 else 4))
    base.rect(37, 62, 38, 63, rc("steel", 4))
    base.rect(41, 62, 42, 63, rc("steel", 3))

    # Broad worn flagstone threshold steps in cell (2,4) (x=31..48, y=74..79)
    for step_i, sy in enumerate((74, 76, 78)):
        sx0 = 32 - step_i
        sx1 = 47 + step_i
        base.hline(sx0, sx1, sy, rc("stone", 5 - step_i))
        base.hline(sx0, sx1, sy + 1, rc("flagstone", 3 - min(2, step_i)))
        base.px(sx0 - 1, sy + 1, rc("ibushi", 0))
        base.px(sx1 + 1, sy + 1, rc("ibushi", 0))

    # 7. Lush Creeping Ivy, Vines & Moss across shattered battlements & plinth
    scatter_moss(base, 5, 58, 28, 74, density=5, seed=501, ramp="moss")
    scatter_moss(base, 48, 26, 75, 75, density=4, seed=503, ramp="moss")
    for fcx, fcy, fr, framp in (
        (51, 25, 4, "foliage"),
        (56, 29, 5, "foliage"),
        (61, 34, 4, "midori"),
        (54, 36, 3, "moss"),
        (10, 69, 4, "foliage"),
        (16, 72, 3, "moss"),
        (66, 63, 4, "foliage"),
        (72, 71, 4, "moss"),
    ):
        draw_foliage_cluster(base, fcx, fcy, fr, ramp=framp, seed=fcx * 13 + fcy)
    # Hanging vine tendrils down right wall
    for vx, vy0, vy1 in ((50, 28, 42), (55, 33, 47), (58, 36, 44), (63, 37, 46)):
        for vy in range(vy0, vy1 + 1):
            sx = vx + ((vy // 3) % 2)
            base.px(sx, vy, rc("foliage", 3 if vy % 2 == 0 else 1))

    # Static iron wall-brazier basket beside the gate pier (x=25..30, y=58..64)
    base.hline(27, 30, 62, rc("steel", 1))  # Wall bracket arm
    base.vline(27, 61, 64, rc("steel", 0))
    base.hline(24, 30, 58, rc("steel", 4))
    base.rect(25, 59, 29, 61, rc("steel", 1))
    for bx in (25, 27, 29):
        base.vline(bx, 58, 61, rc("steel", 3))
    base.hline(25, 29, 58, rc("red", 3))
    base.hline(26, 28, 58, rc("orange", 4))

    # 8. Generate 8 frames — ONLY the wall-brazier fire & warm stone glint animate!
    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / n_frames)
        glow_r = 4.8 + 0.9 * math.sin(phase)

        # Subtle warm firelight catchlight on adjacent stone pier (x=23..31, y=51..59)
        for gy in range(51, 60):
            for gx in range(23, 32):
                d = math.hypot(gx - 27.0, gy - 55.5)
                if d <= glow_r and ((gx + gy + f) % 3 == 0):
                    cur = cv.get(gx, gy)
                    if cur[3] != 0 and cur != rc("kuro", 0):
                        cv.px(gx, gy, rc("orange", 3) if d < 3.0 else rc("rooftile", 3))

        draw_flame(cv, 27, 57, 6, 9, f, n_frames, style="fire", seed=211)
        frames.append(cv)

    return frames


# ==============================================================================
# 3. bd-v5-bld-checkpoint-gate (5x4 = 80x64px, 8 frames)
#    Border / Witch-Hunt Inquisitor Checkpoint Gatehouse
#    CRITICAL: Walk-through center aisle x=32..47, y=32..63 MUST stay unobstructed!
# ==============================================================================


def _draw_tower_hip_roof(cv: Canvas, x0: int, x1: int, y_apex: int, y_eave: int) -> None:
    """Steep 3/4 blue-slate pyramidal guard-tower roof + wrought-iron finial."""
    cx = (x0 + x1) * 0.5
    half_max = (x1 - x0) * 0.5
    for y in range(y_apex, y_eave + 1):
        t = (y - y_apex) / max(1.0, float(y_eave - y_apex))
        hw = 2.0 + (half_max - 2.0) * (t ** 0.92)
        lx = int(math.floor(cx - hw))
        rx_p = int(math.ceil(cx + hw))
        for x in range(lx, rx_p + 1):
            if x == lx:
                c = rc("tile", 1)
            elif x == rx_p or y == y_eave:
                c = rc("kawara", 0)
            elif y == y_eave - 1:
                c = rc("kawara", 6 if x < cx else 4)
            else:
                row_mod = (y - y_apex) % 3
                if abs(x - cx) <= 0.8:
                    c = rc("kawara", 6)
                elif x < cx:
                    c = rc("tile", 5 if row_mod != 2 else 3)
                else:
                    c = rc("kawara", 3 if row_mod != 2 else 1)
            cv.px(x, y, c)

    # Wrought-iron spire finial above roof peak
    fx = int(round(cx))
    cv.hline(fx - 2, fx + 2, y_eave - (y_eave - y_apex), rc("kawara", 5))
    cv.vline(fx, y_apex - 5, y_apex, rc("steel", 2))
    cv.px(fx - 1, y_apex - 3, rc("steel", 4))
    cv.px(fx + 1, y_apex - 3, rc("steel", 1))
    cv.px(fx, y_apex - 4, rc("yellow", 4))
    cv.px(fx, y_apex - 5, rc("steel", 5))


def _draw_guard_window(cv: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    """Iron-barred guardhouse window with warm interior lantern glow & stone sill."""
    cv.rect(x0 - 1, y0 - 1, x1 + 1, y1, rc("ibushi", 2))
    cv.hline(x0 - 1, x1 + 1, y0 - 1, rc("stone", 5))
    for y in range(y0, y1):
        for x in range(x0, x1 + 1):
            dist = abs(x - (x0 + x1) * 0.5) + abs(y - (y0 + y1) * 0.5) * 0.4
            if (x - x0) % 2 == 1:
                c = rc("steel", 1 if y > y0 + 1 else 0)
            elif y == (y0 + y1) // 2:
                c = rc("steel", 2)
            elif dist < 2.2:
                c = rc("yellow", 5)
            elif dist < 3.6:
                c = rc("orange", 4)
            else:
                c = rc("rooftile", 2)
            cv.px(x, y, c)
    cv.hline(x0 - 1, x1 + 1, y1, rc("stone", 6))
    cv.hline(x0, x1, y1 + 1, rc("ibushi", 1))


def _draw_heraldic_pennant(cv: Canvas, x0: int, y0: int) -> None:
    """Crimson & gold swallowtail border inquisitor pennant (5x14px, ZERO text)."""
    cv.hline(x0 - 1, x0 + 5, y0, rc("steel", 3))
    cv.px(x0 - 1, y0, rc("yellow", 4))
    cv.px(x0 + 5, y0, rc("yellow", 4))
    for dy in range(1, 14):
        y = y0 + dy
        for dx in range(5):
            x = x0 + dx
            # Swallowtail V-notch at bottom
            if dy >= 11 and (
                (dy == 11 and dx == 2)
                or (dy == 12 and dx in (1, 2, 3))
                or (dy == 13 and dx in (1, 2, 3))
            ):
                continue
            if dx in (0, 4):
                c = rc("yellow", 4 if dx == 0 else 2)
            elif dy in (4, 8) or (dy == 5 and dx == 2):
                c = rc("yellow", 5 if dx <= 2 else 3)
            else:
                c = rc("red", 3 if dx <= 2 else 1)
            cv.px(x, y, c)


def build_checkpoint_gate() -> list[Canvas]:
    w, h, n_frames = 80, 64, 8
    base = Canvas(w, h)

    # 1. Grounded contact shadows strictly under Left (x=1..31) & Right (x=48..78) towers
    draw_ground_shadow(base, 17.0, 59.5, 14.5, 3.2, outer=rc("pavement", 1), inner=rc("ink", 0))
    draw_ground_shadow(base, 62.0, 59.5, 14.5, 3.2, outer=rc("pavement", 1), inner=rc("ink", 0))

    # 2. Outer iron-spiked border fence wings (x=0..4 and x=75..79, y=35..59)
    for wing_x in (range(0, 5), range(75, 80)):
        xs = list(wing_x)
        fill_ashlar(base, xs[0], 52, xs[-1], 59, ramp="ibushi", base=3, course_h=4, block_w=5, seed=xs[0] + 5)
        base.hline(xs[0], xs[-1], 52, rc("stone", 5))
        base.hline(xs[0], xs[-1], 39, rc("steel", 2))
        base.hline(xs[0], xs[-1], 49, rc("steel", 1))
        for sx in xs:
            if sx % 2 == 1:
                base.vline(sx, 36, 51, rc("steel", 2))
                base.px(sx, 35, rc("yellow", 4))

    # 3. Overhead Timber Covered Bridge & Archway (x=25..54, y=6..31)
    # 3/4 Pitched slate gallery roof (y=6..14)
    for y in range(6, 15):
        dy = y - 6
        lx = 27 - dy // 3
        rx_p = 52 + dy // 3
        c_row = rc("kawara", 6) if dy == 0 else (rc("tile", 4 if dy % 2 == 0 else 3) if dy < 5 else rc("kawara", 3 if dy % 2 == 0 else 2))
        base.hline(lx, rx_p, y, c_row)
        base.px(lx, y, rc("tile", 1))
        base.px(rx_p, y, rc("kawara", 0))
    base.hline(26, 53, 6, rc("yellow", 3))  # Brass/timber ridge crest
    base.hline(25, 54, 14, rc("kawara", 0))

    # Covered timber sentry bridge gallery (x=27..52, y=15..23)
    fill_wood_planks(base, 27, 15, 52, 23, ramp="wood", base=3, plank_size=3, vertical=True, seed=611)
    base.hline(27, 52, 15, rc("darkwood", 1))
    base.hline(27, 52, 22, rc("cedar", 4))
    base.hline(27, 52, 23, rc("darkwood", 0))
    # Lookout murder-hole slits flanking the center shield
    for sx in (31, 33, 46, 48):
        base.vline(sx, 17, 20, rc("darkwood", 0))

    # Stone arch span & raised iron portcullis teeth (x=28..51, y=24..31 — strictly <= 31!)
    for y in range(24, 32):
        for x in range(28, 52):
            dx = abs(x - 39.5)
            arch_rise = 25.0 + (dx / 9.0) ** 2 * 6.8
            if y <= arch_rise:
                # Stone & timber arch spandrel above the opening
                if abs(y - arch_rise) <= 1.1:
                    c = rc("stone", 5 if x < 40 else 3)
                else:
                    c = rc("ibushi", 3 if (x + y) % 3 != 0 else 2)
                base.px(x, y, c)
            elif 32 <= x <= 47:
                # Deep 3/4 gateway tunnel soffit shadow at y=25..28 + raised iron portcullis teeth down to y=31!
                in_vbar = ((x - 33) % 3 == 0) and (33 <= x <= 46)
                in_hbar = y in (26, 28)
                if y == 31:
                    if in_vbar:
                        base.px(x, y, rc("steel", 4))
                elif y == 30:
                    if in_vbar:
                        base.px(x, y, rc("steel", 2))
                elif in_vbar:
                    base.px(x, y, rc("steel", 3))
                elif in_hbar:
                    base.px(x, y, rc("steel", 1))
                elif y <= 28:
                    base.px(x, y, rc("kuro", 0) if y <= 27 else rc("ibushi", 0))

    # Center Crimson & Gold Heraldic Shield Crest on bridge (x=36..43, y=12..21, ZERO text)
    base.poly([(36, 12), (43, 12), (43, 18), (39.5, 21), (36, 18)], rc("yellow", 4))
    base.poly([(37, 13), (42, 13), (42, 17), (39.5, 20), (37, 17)], rc("red", 2))
    # Gold chevron & starburst emblem inside shield
    base.px(39, 15, rc("yellow", 5))
    base.px(40, 15, rc("yellow", 5))
    base.px(38, 16, rc("yellow", 4))
    base.px(41, 16, rc("yellow", 4))
    base.px(39, 18, rc("red", 4))

    # 4. Twin Stone-and-Timber Guardhouse Towers (Left x=4..31, Right x=48..75, y=9..60)
    for side, (tx0, tx1) in enumerate(((4, 31), (48, 75))):
        # Lower coursed stone bastion story (y=34..60)
        fill_ashlar(base, tx0, 34, tx1, 54, ramp="ibushi", base=4, course_h=5, block_w=7, seed=701 + side * 17)
        # Battered stone plinth (y=53..60)
        fill_ashlar(base, tx0 - 1, 53, tx1, 60, ramp="stone", base=3, course_h=4, block_w=7, seed=733 + side * 19)
        base.hline(tx0 - 1, tx1, 53, rc("stone", 5))
        if side == 1:
            # Keep x=48 strictly crisp on inner aisle wall (do not protrude into x=47!)
            base.clear_rect(47, 32, 47, 63)
            base.vline(48, 34, 60, rc("ibushi", 1))
        else:
            base.vline(31, 34, 60, rc("ibushi", 0))

        # Guardhouse iron-barred lantern window positioned toward outer tower flank
        wx0 = tx0 + 4 if side == 0 else tx1 - 10
        _draw_guard_window(base, wx0, 40, wx0 + 6, 48)

        # Jetted half-timbered upper sentry story (y=22..34)
        base.hline(tx0 - 1, tx1, 33, rc("darkwood", 1))
        base.hline(tx0, tx1, 34, rc("ibushi", 1))
        # Cream plaster panels + heavy dark oak framing & diagonal braces
        base.rect(tx0, 22, tx1, 32, rc("cream", 4))
        for py in range(23, 32):
            for px_i in range(tx0 + 1, tx1):
                if hash2d(px_i, py, 751 + side) % 9 == 0:
                    base.px(px_i, py, rc("cream", 5 if px_i < (tx0 + tx1) // 2 else 3))
        # Timber posts & crossbeams
        base.frame(tx0, 22, tx1, 32, rc("darkwood", 1))
        base.hline(tx0 + 1, tx1 - 1, 23, rc("wood", 4))
        mid_x = (tx0 + tx1) // 2
        for vx in (tx0 + 1, mid_x, tx1 - 1):
            base.vline(vx, 22, 32, rc("darkwood", 2))
        # Diagonal oak braces
        base.line(tx0 + 2, 31, mid_x - 1, 24, rc("wood", 3))
        base.line(mid_x + 1, 24, tx1 - 2, 31, rc("wood", 2))
        # Narrow sentry arrow peep-slit in upper cabin
        base.vline(mid_x - 4, 26, 29, rc("kuro", 0))
        base.vline(mid_x + 4, 26, 29, rc("kuro", 0))

        # Steep 3/4 slate hip roof (y=9..22)
        rx_l = tx0 - 1 if side == 0 else tx0
        rx_r = tx1 if side == 0 else tx1 + 1
        _draw_tower_hip_roof(base, rx_l, rx_r, 9, 22)

        # Creeping moss & border shrub tufts at outer tower plinths
        scatter_moss(base, tx0, 53, tx1, 60, density=5, seed=773 + side * 11, ramp="moss")

    draw_foliage_cluster(base, 8, 57, 3, ramp="foliage", seed=809)
    draw_foliage_cluster(base, 71, 57, 3, ramp="foliage", seed=811)

    # 5. Crimson-and-Gold Heraldic Pennants (clean breathing room from windows & torches!)
    _draw_heraldic_pennant(base, 18, 36)
    _draw_heraldic_pennant(base, 57, 36)

    # Twin iron torch brackets on inner piers (cx=27 and cx=52 — full flame separation!)
    for tcx in (27, 52):
        base.vline(tcx, 41, 45, rc("steel", 1))
        base.hline(tcx - 1, tcx + 1, 41, rc("steel", 3))
        base.px(tcx, 45, rc("steel", 0))

    # Guarantee 100% unobstructed walk-through center aisle (cells (2,2) & (2,3) = x=32..47, y=32..63)
    base.clear_rect(32, 32, 47, 63)

    # 6. Generate 8 frames — twin iron torches flicker cleanly outside x=32..47!
    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        for t_i, tcx in enumerate((27, 52)):
            f_off = (f + t_i * 3) % n_frames
            draw_flame(cv, tcx, 40, 4, 7, f_off, n_frames, style="fire", seed=821 + t_i * 17)
            # Clamp any wide flame sway strictly out of the walk-through star cell x=32..47, y>=32
            cv.clear_rect(32, 32, 47, 63)
            # Warm flickering highlight on stone pier beside torch
            pier_x = 29 if t_i == 0 else 50
            if (f_off % 2) == 0:
                cv.px(pier_x, 38, rc("orange", 4))
                cv.px(pier_x, 39, rc("yellow", 4))
        frames.append(cv)

    return frames


# ==============================================================================
# 4. bd-v5-palisade-watchtower (2x4 = 32x64px, 8 frames)
#    Frontier timber camp watchtower: 4 corner log stilts, X-bracing & rung ladder
#    (y=28..61 100% static), 3/4 platform + notched parapet + canopy + 8f cresset!
# ==============================================================================


def build_palisade_watchtower() -> list[Canvas]:
    w, h, n_frames = 32, 64, 8
    base = Canvas(w, h)

    # 1. Grounded contact shadow & 4 stone footing pads (prevents mud rot, grounds legs)
    draw_ground_shadow(base, 15.5, 59.5, 13.0, 3.2, outer=rc("pavement", 1), inner=rc("ink", 0))
    for fx0, fy0 in ((6, 55), (22, 55), (2, 59), (24, 59)):
        fill_stone_top(base, fx0, fy0, fx0 + 4, fy0 + 2, ramp="flagstone", base=3, slab_w=5, slab_h=3, seed=fx0 + fy0)

    # 2. Back log stilts & recessed back X-bracing (y=29..56 — darkwood depth!)
    for bx in (7, 23):
        for y in range(29, 56):
            base.px(bx, y, rc("darkwood", 3))
            base.px(bx + 1, y, rc("darkwood", 2))
            base.px(bx + 2, y, rc("darkwood", 0))
    base.line(9, 32, 22, 52, rc("darkwood", 1))
    base.line(22, 32, 9, 52, rc("darkwood", 1))
    base.hline(8, 23, 42, rc("darkwood", 2))

    # 3. Front X-bracing & horizontal timber girts (y=31..55, x=5..26)
    for dy in (-1, 0):
        c_br = rc("wood", 4 if dy == -1 else 2)
        base.line(6, 33 + dy, 25, 54 + dy, c_br)
        base.line(25, 33 + dy, 6, 54 + dy, rc("wood", 3 if dy == -1 else 1))
    # Horizontal timber tie-beams at top & mid trestle
    for gy in (31, 45):
        base.hline(5, 26, gy, rc("cedar", 4))
        base.hline(5, 26, gy + 1, rc("wood", 2))
        base.hline(5, 26, gy + 2, rc("darkwood", 0))

    # 4. Heavy Front-Left (x=3..6) & Front-Right (x=25..28) Corner Log Stilts (y=29..60)
    for lx0 in (3, 25):
        for y in range(29, 60):
            grain = 1 if hash2d(lx0, y, 907) % 7 == 0 else 0
            base.px(lx0, y, rc("darkwood", 1))
            base.px(lx0 + 1, y, rc("cedar", 4 + grain))
            base.px(lx0 + 2, y, rc("wood", 3))
            base.px(lx0 + 3, y, rc("darkwood", 0))
        # Cordage / iron lashing bands around log joints
        for ly in (32, 46, 56):
            base.hline(lx0, lx0 + 3, ly, rc("straw", 3))
            base.px(lx0 + 1, ly, rc("straw", 4))

    # 5. Static Wooden Rung Ladder (x=11..19, y=29..61 — 100% static!)
    for rx_l in (11, 18):
        for y in range(29, 62):
            base.px(rx_l, y, rc("cedar", 5 if rx_l == 11 else 4))
            base.px(rx_l + 1, y, rc("darkwood", 1))
    for rung_y in range(33, 60, 5):
        base.hline(12, 18, rung_y, rc("cedar", 5))
        base.hline(12, 18, rung_y + 1, rc("wood", 2))
        base.px(11, rung_y + 2, rc("darkwood", 1))
        base.px(18, rung_y + 2, rc("darkwood", 1))

    # 6. Planked 3/4 Guard Platform & Notched Timber Parapet (y=15..30)
    # Projecting floor joists under deck (y=28..30)
    base.rect(2, 28, 29, 29, rc("darkwood", 2))
    base.hline(2, 29, 30, rc("darkwood", 0))
    for jx in range(3, 29, 4):
        base.rect(jx, 28, jx + 1, 29, rc("cedar", 4))

    # Back log parapet rail (y=15..18) + visible 3/4 planked deck floor (y=17..22)
    fill_wood_planks(base, 4, 15, 25, 18, ramp="darkwood", base=3, plank_size=3, vertical=True, seed=919)
    fill_wood_planks(base, 4, 18, 26, 22, ramp="floorwood", base=4, plank_size=3, vertical=False, seed=929, contour=False)

    # Front sharpened vertical palisade log parapet (x=2..28, y=20..28) with center lookout notch
    for x in range(2, 29):
        log_idx = (x - 2) // 3
        rem = (x - 2) % 3
        in_notch = 12 <= x <= 17
        y_top = (23 if in_notch else (20 if log_idx % 2 == 0 else 21))
        for y in range(y_top, 28):
            if y == y_top:
                c = rc("cedar", 5 if rem == 1 else 3)
            elif rem == 0:
                c = rc("wood", 2)
            elif rem == 1:
                c = rc("cedar", 4 if x < 20 else 3)
            else:
                c = rc("darkwood", 1)
            base.px(x, y, c)
    # Rope lashing band across front palisade logs
    base.hline(2, 28, 25, rc("straw", 3))
    for rx_rope in range(3, 28, 3):
        base.px(rx_rope, 25, rc("straw", 4))
    base.vline(2, 21, 28, rc("darkwood", 1))
    base.vline(28, 21, 28, rc("darkwood", 0))

    # 7. Compact Shingled Canopy (x=1..23, y=4..20) + Corner Iron Cresset Basket (x=24..30)
    # Canopy corner posts
    base.vline(4, 12, 20, rc("wood", 3))
    base.vline(5, 12, 20, rc("darkwood", 1))
    base.vline(20, 12, 21, rc("wood", 3))
    base.vline(21, 12, 21, rc("darkwood", 0))

    # Pitched 3/4 split-cedar shingle canopy roof (x=1..23, y=4..13)
    for y in range(4, 14):
        dy = y - 4
        lx = max(1, 7 - int(dy * 0.75))
        rx_p = min(23, 17 + int(dy * 0.75))
        course_idx = dy // 3
        sh_r = dy % 3
        stagger = (course_idx % 2) * 2
        for x in range(lx, rx_p + 1):
            sh_seam = ((x + stagger) % 4 == 0) and (lx < x < rx_p)
            if x == lx or y == 4:
                c = rc("cedar", 5 if x < 16 else 3)
            elif x == rx_p or y == 13:
                c = rc("darkwood", 0)
            elif sh_r == 2 or sh_seam:
                c = rc("wood", 2) if x < 13 else rc("cha", 1)
            else:
                c = rc("wood", 5 if (x + dy) % 5 != 0 else 6) if x < 13 else rc("cha", 4 if (x + dy) % 4 != 0 else 3)
            base.px(x, y, c)
    base.hline(7, 17, 4, rc("cedar", 6))

    # Corner iron cresset fire-basket mounted at front-right (x=24..30, y=14..21)
    base.vline(26, 18, 22, rc("steel", 1))
    base.vline(27, 18, 22, rc("steel", 0))
    base.hline(24, 30, 14, rc("steel", 4))
    base.rect(25, 15, 29, 17, rc("steel", 1))
    for bx in (25, 27, 29):
        base.vline(bx, 14, 17, rc("steel", 3))
    base.hline(25, 29, 14, rc("red", 3))
    base.hline(26, 28, 14, rc("orange", 4))

    # 8. Generate 8 frames — roaring cresset watchfire (y=2..24), lower stilts/ladder 100% static!
    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        # Subtle firelight catchlight on right canopy eave & top of right parapet logs (y <= 23)
        if f % 2 == 0:
            cv.px(22, 11, rc("orange", 4))
            cv.px(23, 12, rc("yellow", 4))
            cv.px(26, 20, rc("orange", 4))
        else:
            cv.px(22, 12, rc("orange", 3))
            cv.px(27, 20, rc("yellow", 4))

        draw_flame(cv, 27, 13, 6, 10, f, n_frames, style="fire", seed=953)
        frames.append(cv)

    return frames


# ==============================================================================
# 5. bd-v5-stairs-ruin-wide (2x2 = 32x32px, 1 frame static, rep_frame=0)
#    Walkable lower-layer 3/4 ancient sanctuary/ruin stone staircase ascending North:
#    6 clearly stepped limestone/ashlar treads + low stone cheek-walls + moss tufts.
# ==============================================================================


def build_stairs_ruin_wide() -> list[Canvas]:
    w, h = 32, 32
    cv = Canvas(w, h)

    # 6 clearly stepped horizontal treads + 2px vertical risers filling full y=0..31 (x=5..26)
    # Each tuple: (tread_y0, tread_y1, riser_y0, riser_y1)
    steps = [
        (0, 2, 3, 4),
        (5, 7, 8, 9),
        (10, 12, 13, 14),
        (15, 17, 18, 19),
        (20, 22, 23, 24),
        (25, 28, 29, 30),
    ]

    for s_idx, (ty0, ty1, ry0, ry1) in enumerate(steps):
        stagger = 4 if (s_idx % 2 == 1) else 0
        # Horizontal 3/4 limestone/ashlar tread top
        for y in range(ty0, ty1 + 1):
            is_nosing = (y == ty1)
            is_back_tuck = (y == ty0 and s_idx > 0)
            for x in range(5, 27):
                joint = ((x - 5 + stagger) % 7 == 0) and (6 < x < 25)
                bh = hash2d((x - 5 + stagger) // 7, s_idx, 1013)
                ph = hash2d(x, y, 1019)

                # Subtle shadow cast on x=5..6 by left cheek-wall (sun from top-left)
                wall_shd = -1 if x in (5, 6) else 0

                if joint:
                    c = rc("stone", max(2, 3 + wall_shd))
                elif is_nosing:
                    # Bright sunlit horizontal nosing bevel before dropping to vertical riser!
                    if wall_shd < 0:
                        c = rc("stone", 4)
                    elif (bh + x) % 5 == 0:
                        c = rc("white", 4)
                    else:
                        c = rc("stone", 6 if (ph % 4 != 0) else 5)
                elif is_back_tuck:
                    c = rc("stone", max(2, 3 + wall_shd))
                else:
                    idx = 5 + wall_shd - (1 if (bh % 3 == 0) else 0)
                    if (ph % 13) == 0:
                        idx -= 1
                    c = rc("white", 3) if (idx >= 5 and (ph % 7 == 0)) else rc("stone", idx)

                # Subtle ancient sanctuary runner border groove at x=8 and x=23
                if x in (8, 23) and not is_nosing:
                    c = rc("stone", 3)
                cv.px(x, y, c)

        # Darker 2px vertical stone riser facing South
        for y in range(ry0, ry1 + 1):
            under_lip = (y == ry0)
            for x in range(5, 27):
                joint = ((x - 5 + stagger) % 7 == 0) and (6 < x < 25)
                ph = hash2d(x, y, 1031)
                if joint:
                    c = rc("ibushi", 1)
                elif under_lip:
                    c = rc("stone", 1 if x < 7 else 2)
                else:
                    c = rc("ibushi", 2 if (ph % 3 == 0) else 3)
                cv.px(x, y, c)

    # Bottom row y=31 stone threshold bedding so full 32x32 sits seamlessly on terraces
    for x in range(5, 27):
        joint = (x % 6 == 0)
        cv.px(x, 31, rc("ibushi", 2) if joint else rc("flagstone", 3 if (x % 3 != 0) else 4))

    # Ancient weathered chips across a couple of tread edges (realistic ruin character)
    for cx_c, cy_c in ((13, 7), (14, 7), (20, 17), (11, 28), (12, 28)):
        cv.px(cx_c, cy_c, rc("stone", 3))
        cv.px(cx_c, cy_c + 1, rc("ibushi", 1))

    # Flanking weathered low stone cheek-walls / stepped stringers (x=0..4 and x=27..31, y=0..31)
    tiers = [(0, 10, 5), (11, 21, 5), (22, 31, 6)]
    for side, (wx0, wx1) in enumerate(((0, 4), (27, 31))):
        for t_i, (ty0, ty1, top_idx) in enumerate(tiers):
            # Stepped 3/4 stone coping block top (ty0 .. ty1-3) + front vertical drop (ty1-2 .. ty1)
            cap_end = ty1 - 2
            for y in range(ty0, ty1 + 1):
                for x in range(wx0, wx1 + 1):
                    is_outer = (x == 0) if side == 0 else (x == 31)
                    is_inner = (x == 4) if side == 0 else (x == 27)
                    ph = hash2d(x, y, 1061 + side * 17 + t_i * 5)

                    if is_outer:
                        c = rc("ibushi", 2 if side == 0 else 1)
                    elif is_inner:
                        c = rc("ibushi", 1 if side == 0 else 2)
                    elif y == ty0 and t_i > 0:
                        c = rc("stone", top_idx)
                    elif y <= cap_end:
                        if y == cap_end:
                            c = rc("stone", top_idx)
                        else:
                            c = rc("ibushi", 5 if (ph % 4 != 0) else 4)
                    else:
                        # Front vertical riser of stepped cheek-wall pier
                        c = rc("ibushi", 2 if y == ty1 else 3)
                    cv.px(x, y, c)

            # Carved geometric sanctuary recess on bottom newel piers (t_i == 2)
            if t_i == 2:
                mx = wx0 + 2
                cv.px(mx, 25, rc("white", 3))
                cv.px(mx, 30, rc("ibushi", 2))

    # Subtle creeping moss & lichen tufts nestled in tread-to-wall corners
    moss_spots = [
        (4, 3, 2), (5, 3, 3), (5, 4, 2), (6, 4, 3),
        (26, 8, 3), (25, 8, 4), (26, 9, 2), (27, 8, 2),
        (5, 18, 3), (6, 18, 4), (5, 19, 2), (4, 18, 2),
        (26, 23, 3), (25, 23, 4), (26, 24, 2), (24, 24, 3),
        (5, 29, 2), (6, 30, 3), (7, 30, 4), (25, 30, 3), (26, 30, 2),
        (1, 9, 3), (2, 10, 2), (29, 20, 3), (30, 20, 2),
    ]
    for mx, my, midx in moss_spots:
        cv.px(mx, my, rc("moss", midx))
    cv.px(6, 17, rc("foliage", 3))
    cv.px(25, 22, rc("foliage", 4))

    return [cv]


# ==============================================================================
# Batch Entrypoint
# ==============================================================================


def build_all() -> None:
    save_png_kit("bd-v5-bld-mage-sanctum-tower", build_mage_sanctum_tower(), rep_frame=2)
    save_png_kit("bd-v5-bld-ruined-keep-watch", build_ruined_keep_watch(), rep_frame=2)
    save_png_kit("bd-v5-bld-checkpoint-gate", build_checkpoint_gate(), rep_frame=2)
    save_png_kit("bd-v5-palisade-watchtower", build_palisade_watchtower(), rep_frame=2)
    save_png_kit("bd-v5-stairs-ruin-wide", build_stairs_ruin_wide(), rep_frame=0)


if __name__ == "__main__":
    build_all()
