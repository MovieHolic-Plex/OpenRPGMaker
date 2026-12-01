#!/usr/bin/env python3
"""Worker M: Unified 4-Direction (동·서·남·북) 3/4 Top-Down Korean Coach Fleet (9 sprites).

Solves the horizontal-vs-vertical camera disconnect by projecting ALL 4 directions
(East `-r`, West `-l`, South `nose`, North `back`) from ONE unified 3D 3/4 coach model:
  - Horizontal (`96x48`, `6x3`, and `80x48`, `5x3` city bus):
      * Broad 13px 3/4 roof top surface (`y=7..19`) showing cant-rail livery borders,
        soft cool-silver cylindrical roof shading, 2 sculpted 3D rooftop HVAC pods with
        top-visible cool-slate fan louvers, and 2 escape hatches.
      * 20px side coach wall (`y=20..39`) + 8px wheels (`y=35..43`, 2-tile ground footprint).
  - Vertical (`48x80`, `3x5` South `nose` & North `back`):
      * Proportional 30px body width (`x=9..38`) with 1px side-window flank reveal,
        44px foreshortened 3/4 roof (`y=6..49`) using the EXACT SAME cool-silver shading,
        cant-rail livery borders, compact 16px HVAC pods, and escape hatches.
      * 25px South front face (`nose`: LED route sign, panoramic windshield, rabbit-ear mirrors,
        V-livery headlamps) OR 25px North rear face (`back`: high-mount brake bar, rear glass,
        engine louvers, vertical LED tail-lamps, dual rear tires).

Generates:
  1. mc-prop-kr-express-bus-r.png      (96x48, 6x3 동향 우등고속버스)
  2. mc-prop-kr-express-bus-l.png      (96x48, 6x3 서향 우등고속버스)
  3. mc-prop-kr-bus-nose-a.png         (48x80, 3x5 남향 우등고속버스 정면)
  4. mc-prop-kr-bus-back-a.png         (48x80, 3x5 북향 우등고속버스 후면)
  5. mc-prop-kr-intercity-bus-3d-r.png (96x48, 6x3 동향 시외직행버스)
  6. mc-prop-kr-intercity-bus-3d-l.png (96x48, 6x3 서향 시외직행버스)
  7. mc-prop-kr-bus-nose-b.png         (48x80, 3x5 남향 시외직행버스 정면)
  8. mc-prop-kr-bus-back-b.png         (48x80, 3x5 북향 시외직행버스 후면)
  9. mc-prop-kr-city-bus-blue-r.png    (80x48, 5x3 동향 파란 간선 저상 시내버스)
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from common import Canvas, PB, color_temp_stats, save_and_verify  # noqa: E402


def _draw_wheel_coach(cv: Canvas, cx: int, cy_top: int = 35, arch_top=None, arch_side=None) -> None:
    """Crisp 9x9 coach wheel (`cx-4..cx+4, cy_top..cy_top+8`, ground at `cy_top+8=43`)."""
    atop = arch_top or PB.c("navy", 2)
    aside = arch_side or PB.c("navy", 1)
    cv.hline(cx - 4, cx + 4, cy_top - 1, atop)
    cv.vline(cx - 5, cy_top, cy_top + 4, aside)
    cv.vline(cx + 5, cy_top, cy_top + 4, aside)
    for dy in range(9):
        for dx in range(-4, 5):
            r2 = dx * dx + (dy - 4) * (dy - 4)
            if r2 > 18:
                continue
            if r2 >= 11:
                col = PB.c("kuro", 0) if dy >= 3 else PB.c("kuro", 1)
            elif r2 >= 5:
                col = PB.c("steel", 5 if (dx + dy) % 2 == 0 else 3)
            else:
                col = PB.c("white", 6) if (dx <= 0 and dy <= 4) else PB.c("kuro", 1)
            cv.set(cx + dx, cy_top + dy, col)


def _draw_hvac_side(cv: Canvas, x0: int, x1: int, accent_col, facing_right: bool) -> None:
    """3/4 rooftop HVAC pod on horizontal 96x48 bus (`y=6..15`, showing top louvers + front lip)."""
    # Drop shadow on roof (south-east +1,+1)
    cv.rect(x0 + 1, 8, x1 + 1, 16, PB.c("coolwhite", 2))
    cv.frame(x0, 6, x1, 15, PB.c("steel", 2))
    # Top lid (y=7..12)
    cv.hline(x0 + 1, x1 - 1, 7, PB.c("white", 6))
    cv.rect(x0 + 1, 8, x1 - 1, 12, PB.c("coolwhite", 5))
    # 3 recessed top fan grilles visible from 3/4 overhead!
    span = x1 - x0 - 4
    step = max(5, span // 3)
    for k in range(3):
        fx = x0 + 2 + k * step
        if fx + 3 <= x1 - 1:
            cv.rect(fx, 8, fx + 3, 11, PB.c("navy", 1))
            cv.hline(fx, fx + 2, 9, PB.c("steel", 4))
            cv.set(fx + 1, 10, PB.c("kuro", 1))
    # South vertical bevel of HVAC pod (y=13..14) with fleet accent stripe
    cv.hline(x0 + 1, x1 - 1, 13, accent_col)
    cv.hline(x0 + 1, x1 - 1, 14, PB.c("coolwhite", 3))
    # Leading aerodynamic chamfer
    lead_x = x1 if facing_right else x0
    cv.vline(lead_x, 6, 7, PB.c("coolwhite", 4))


def _draw_hatch_side(cv: Canvas, x0: int) -> None:
    """3/4 roof escape hatch (`7x5`) on horizontal coach roof (`y=9..13`)."""
    cv.rect(x0 + 1, 10, x0 + 7, 14, PB.c("coolwhite", 2))
    cv.frame(x0, 9, x0 + 6, 13, PB.c("steel", 3))
    cv.rect(x0 + 1, 10, x0 + 5, 12, PB.c("coolwhite", 5))
    cv.hline(x0 + 1, x0 + 5, 10, PB.c("white", 6))
    cv.hline(x0 + 2, x0 + 4, 11, PB.c("steel", 4))


def build_coach_horizontal(kind: str, facing_right: bool) -> Canvas:
    """Unified 96x48 (6x3) 3/4 horizontal coach (`kind` in ('express', 'intercity'))."""
    cv = Canvas(96, 48)
    is_exp = kind == "express"
    c_outer = PB.c("red", 4) if is_exp else PB.c("teal", 4)
    c_outer_sh = PB.c("red", 3) if is_exp else PB.c("teal", 3)
    c_inner = PB.c("blue", 4)
    c_lower = PB.c("navy", 2) if is_exp else PB.c("teal", 2)
    c_lower_dk = PB.c("navy", 1) if is_exp else PB.c("teal", 1)

    # Helper to mirror x when facing right vs facing left:
    # Author in canonical LEFT-facing coordinates (`u=0..95`, front nose at `u=4..11`, tail at `u=86..91`),
    # then map `x = (95 - u) if facing_right else u`, while keeping NW top-left lighting consistent!
    def mx(u: int) -> int:
        return (95 - u) if facing_right else u

    def mrange(u0: int, u1: int) -> range:
        a, b = mx(u0), mx(u1)
        return range(min(a, b), max(a, b) + 1)

    # 1. Grounded 2-step road contact shadow (`y=42..45`, `x=4..92`)
    cv.rect(6, 44, 92, 45, PB.c("asphalt", 0))
    cv.rect(5, 42, 91, 44, PB.c("kuro", 0))

    # 2. Broad 3/4 Coach Roof Top Plane (`y=7..19`, 13px tall! Same cool-silver palette as vertical!)
    for y in range(7, 20):
        u_start = 7 if y in (7, 8) else (5 if y in (9, 10) else 4)
        u_end = 89 if y in (7, 8) else (90 if y == 9 else 91)
        for u in range(u_start, u_end + 1):
            x = mx(u)
            if u in (u_start, u_end) or y == 7:
                col = PB.c("kuro", 0) if y >= 10 else PB.c("navy", 1)
            elif y == 8:
                col = c_outer
            elif y == 9:
                col = PB.c("white", 6) if 10 <= u <= 86 else c_inner
            elif y in (10, 11):
                col = PB.c("coolwhite", 5)
            elif y in (12, 13, 14):
                col = PB.c("coolwhite", 4) if (u % 18 != 0) else PB.c("coolwhite", 3)
            elif y in (15, 16):
                col = PB.c("coolwhite", 3)
            elif y == 17:
                col = c_inner
            elif y == 18:
                col = c_outer if x < 76 else c_outer_sh
            else:
                col = PB.c("white", 6)  # Crisp roof cant-rail highlight above windows
            cv.set(x, y, col)

    # Twin 3/4 Rooftop HVAC Pods & 2 Escape Hatches (canonical u positions)
    # Front HVAC pod: u=18..38, Center hatch: u=43..49, Rear HVAC pod: u=54..73, Rear hatch: u=77..83
    for u0, u1 in ((18, 38), (54, 73)):
        xa, xb = min(mx(u0), mx(u1)), max(mx(u0), mx(u1))
        _draw_hvac_side(cv, xa, xb, c_outer, facing_right)
    for hu in (43, 77):
        hx = min(mx(hu), mx(hu + 6))
        _draw_hatch_side(cv, hx)

    # 3. Side Coach Wall (`y=20..40`)
    # Front wraparound windshield (`u=4..11, y=19..29`) + rabbit-ear mirror (`u=2..4, y=20..24`)
    for y in range(19, 30):
        for u in range(4, 12):
            x = mx(u)
            if u == 4 or y in (19, 29):
                col = PB.c("kuro", 0)
            elif u == 11:
                col = PB.c("navy", 1)
            elif y in (20, 21) and 5 <= u <= 9:
                # Front LED destination header peek
                col = PB.c("yellow", 4) if u == 7 else (c_outer if u == 5 else PB.c("kuro", 0))
            else:
                col = PB.c("glass", 6) if (u + y) % 7 == 0 else (PB.c("glass", 3) if y <= 24 else PB.c("glass", 1))
            cv.set(x, y, col)

    # Hanging rabbit-ear mirror on nose
    cv.hline(min(mx(2), mx(4)), max(mx(2), mx(4)), 20, PB.c("white", 6))
    cv.vline(mx(2), 21, 24, PB.c("kuro", 0))
    cv.vline(mx(3), 21, 23, c_outer)

    # Front boarding swing door (`u=12..18, y=20..39`)
    d0, d1 = min(mx(12), mx(18)), max(mx(12), mx(18))
    cv.frame(d0, 20, d1, 39, PB.c("kuro", 0))
    for y in range(21, 39):
        for x in range(d0 + 1, d1):
            if y == 29:
                col = PB.c("steel", 5)
            elif y < 29:
                col = PB.c("glass", 5 if (x + y) % 6 == 0 else 2)
            elif y <= 35:
                col = PB.c("glass", 1)
            else:
                col = c_lower
            cv.set(x, y, col)

    # Panoramic Dark-Tinted Side Passenger Glass Band (`u=19..87, y=20..28`)
    w0, w1 = min(mx(19), mx(87)), max(mx(19), mx(87))
    cv.hline(w0, w1, 20, PB.c("kuro", 0))
    cv.hline(w0, w1, 28, PB.c("kuro", 0))
    for y in range(21, 28):
        for u in range(19, 88):
            x = mx(u)
            if u in (19, 32, 45, 58, 71, 87):
                col = PB.c("kuro", 0 if u in (19, 87) else 1)
            else:
                bay_dx = (u - 19) % 13
                diag = bay_dx + (y - 21)
                if diag == 5:
                    col = PB.c("glass", 6)
                elif diag == 6:
                    col = PB.c("glass", 4)
                elif y == 21:
                    col = PB.c("ink", 0)
                elif y == 26 and bay_dx in (4, 5, 9, 10):
                    col = PB.c("navy", 2) if is_exp else PB.c("teal", 2)
                elif y <= 24:
                    col = PB.c("glass", 2)
                else:
                    col = PB.c("glass", 1)
            cv.set(x, y, col)

    # Rear C-pillar & diagonal roof-to-belt accent (`u=88..91, y=20..39`)
    for y in range(20, 40):
        for u in range(88, 92):
            x = mx(u)
            if u == 91:
                col = PB.c("kuro", 0)
            elif u == 90 and 30 <= y <= 36:
                col = PB.c("red", 5) if y <= 33 else (PB.c("orange", 3) if y == 34 else PB.c("white", 6))
            elif y < 29:
                col = c_outer if u in (88, 89) else c_lower
            else:
                col = c_outer_sh if y <= 33 else c_lower_dk
            cv.set(x, y, col)

    # Lower Coach Body & Signature Korean Express / Intercity Livery (`y=29..40`)
    for y in range(29, 41):
        for u in range(4, 91):
            if 12 <= u <= 18 and y <= 39:
                continue
            x = mx(u)
            if u == 4:
                col = PB.c("kuro", 0)
            elif y == 29:
                col = PB.c("steel", 6)
            elif y == 40:
                col = PB.c("kuro", 0)
            elif y >= 38:
                col = c_lower_dk if y == 39 else c_lower
            else:
                if is_exp:
                    s = (u - 22) + (y - 30) * 3
                    if 32 <= s <= 39:
                        col = PB.c("red", 4 if y <= 33 else 3)
                    elif 40 <= s <= 43:
                        col = PB.c("white", 6)
                    elif 44 <= s <= 52:
                        col = PB.c("blue", 4 if y <= 33 else 3)
                    elif 53 <= s <= 58:
                        col = PB.c("navy", 2)
                    else:
                        col = PB.c("white", 6) if y == 30 else (PB.c("coolwhite", 5) if y <= 34 else PB.c("coolwhite", 4))
                else:
                    # Intercity: crisp horizontal/sweeping teal + cobalt + white two-tone livery
                    s = (u - 20) + (y - 30) * 2
                    if y in (30, 31) and u < 70:
                        col = PB.c("white", 6) if y == 30 else PB.c("coolwhite", 5)
                    elif 42 <= s <= 52 or y in (32, 33):
                        col = PB.c("teal", 4 if y <= 33 else 3)
                    elif y in (34, 35):
                        col = PB.c("blue", 4 if y == 34 else 3)
                    else:
                        col = PB.c("coolwhite", 4)
            cv.set(x, y, col)

    # Diagonal swoosh onto rear window corner (`u=79..87, y=21..27`)
    for y in range(21, 28):
        for u in range(79, 88):
            s = (u - 79) + (27 - y)
            if 5 <= s <= 7:
                cv.set(mx(u), y, c_outer)
            elif s == 8:
                cv.set(mx(u), y, PB.c("white", 6))
            elif 9 <= s <= 11:
                cv.set(mx(u), y, c_inner)

    # 3 Underfloor Luggage Bay Doors (`u=31..42, 44..55, 57..68, y=31..38`)
    for bu0, bu1 in ((31, 42), (44, 55), (57, 68)):
        bx0, bx1 = min(mx(bu0), mx(bu1)), max(mx(bu0), mx(bu1))
        cv.vline(bx0, 31, 38, PB.c("steel", 2))
        cv.vline(bx1, 31, 38, PB.c("steel", 2))
        cv.hline(bx0, bx1, 31, PB.c("steel", 3))
        mid = (bx0 + bx1) // 2
        cv.set(mid, 36, PB.c("kuro", 0))
        cv.set(mid + 1, 36, PB.c("white", 5))

    # Rear engine cooling louver grille (`u=84..88, y=32..37`) & Front projector headlamps (`u=4..8, y=33..37`)
    for ly in (32, 34, 36):
        for u in range(84, 88):
            cv.set(mx(u), ly, PB.c("kuro", 1))
    for u in range(5, 8):
        cv.set(mx(u), 33, PB.c("white", 6))
        cv.set(mx(u), 34, PB.c("glass", 6))
    cv.set(mx(6), 36, PB.c("yellow", 3))

    # 4. Coach Wheels (`cy_top=35`, touching `y=43`): Express has dual rear axle; Intercity has single rear axle
    _draw_wheel_coach(cv, mx(23), 35, arch_top=c_lower, arch_side=c_lower_dk)
    if is_exp:
        _draw_wheel_coach(cv, mx(73), 35, arch_top=c_lower, arch_side=c_lower_dk)
        _draw_wheel_coach(cv, mx(82), 35, arch_top=c_lower, arch_side=c_lower_dk)
    else:
        _draw_wheel_coach(cv, mx(76), 35, arch_top=c_lower, arch_side=c_lower_dk)
    return cv


def _draw_vertical_roof_common(cv: Canvas, kind: str, y0: int, y1: int, front_south: bool) -> None:
    """Shared 30px-wide (`x=9..38`) x 44px-long (`y0..y1`) 3/4 coach roof matching horizontal `6x3`!"""
    is_exp = kind == "express"
    c_outer = PB.c("red", 4) if is_exp else PB.c("teal", 4)
    c_outer_dk = PB.c("red", 3) if is_exp else PB.c("teal", 3)
    c_inner = PB.c("blue", 4)
    c_inner_dk = PB.c("blue", 3)

    for y in range(y0, y1 + 1):
        # Gentle 2px aerodynamic corner rounding at far end
        dy_far = (y - y0) if front_south else (y1 - y)
        taper = 2 if dy_far == 0 else (1 if dy_far in (1, 2) else 0)
        lx, rx = 9 + taper, 38 - taper
        for x in range(lx, rx + 1):
            if x in (lx, rx) or (dy_far == 0):
                col = PB.c("kuro", 0)
            elif x in (lx + 1, rx - 1):
                # 1px dark-tinted side-window flank peek along outer edge -> instant 3D continuity!
                col = PB.c("glass", 2) if x == lx + 1 else PB.c("navy", 1)
            elif x == lx + 2:
                col = c_outer
            elif x == rx - 2:
                col = c_outer_dk
            elif x == lx + 3:
                col = c_inner
            elif x == rx - 3:
                col = c_inner_dk
            else:
                # Cylindrical cool-silver roof sheet (NOT blinding solid white!)
                if (y - y0) in (14, 29) and 14 <= x <= 33:
                    col = PB.c("coolwhite", 3)
                elif x <= 16:
                    col = PB.c("white", 6) if x in (13, 14) else PB.c("coolwhite", 5)
                elif x <= 27:
                    col = PB.c("coolwhite", 5 if y < (y0 + y1) // 2 else 4)
                else:
                    col = PB.c("coolwhite", 3)
            cv.set(x, y, col)

    # Compact 16px-wide (`x=16..31`) sculpted HVAC pods & 8px hatches (`x=20..27`)
    def pod(py0: int, py1: int, accent: bool) -> None:
        cv.rect(17, py0 + 1, 32, py1 + 1, PB.c("coolwhite", 2))
        cv.frame(16, py0, 31, py1, PB.c("steel", 3))
        cv.hline(17, 30, py0, PB.c("white", 6))
        cv.rect(17, py0 + 1, 30, py1 - 1, PB.c("coolwhite", 5))
        if accent:
            cv.hline(17, 30, py1 - 1 if front_south else py0 + 1, c_outer)
        for fx in (18, 23, 27):
            cv.rect(fx, py0 + 2, fx + 2, py1 - 2, PB.c("navy", 1))
            cv.hline(fx, fx + 1, py0 + 3, PB.c("steel", 4))

    def hatch(hy0: int) -> None:
        cv.rect(21, hy0 + 1, 28, hy0 + 4, PB.c("coolwhite", 2))
        cv.frame(20, hy0, 27, hy0 + 3, PB.c("steel", 3))
        cv.rect(21, hy0 + 1, 26, hy0 + 2, PB.c("white", 6))

    if front_south:
        hatch(y0 + 4)
        pod(y0 + 10, y0 + 19, False)
        hatch(y0 + 22)
        pod(y0 + 28, y0 + 38, True)
    else:
        pod(y0 + 5, y0 + 15, True)
        hatch(y0 + 18)
        pod(y0 + 24, y0 + 33, False)
        hatch(y0 + 36)


def build_coach_south_front(kind: str) -> Canvas:
    """Unified 48x80 (3x5) South-facing (`nose`) coach matching horizontal `6x3`."""
    cv = Canvas(48, 80)
    is_exp = kind == "express"
    c_outer = PB.c("red", 4) if is_exp else PB.c("teal", 4)
    c_outer_dk = PB.c("red", 3) if is_exp else PB.c("teal", 3)
    c_inner = PB.c("blue", 4)
    c_lower = PB.c("navy", 2) if is_exp else PB.c("teal", 2)

    # Ground shadow (`x=9..41, y=10..76`)
    cv.rect(10, 12, 41, 77, PB.c("asphalt", 0))
    cv.rect(9, 10, 40, 76, PB.c("kuro", 0))

    # 1. Unified 3/4 Roof (`y=6..49`, 44px long x 30px wide `x=9..38`)
    _draw_vertical_roof_common(cv, kind, 6, 49, front_south=True)

    # Curved front roof brow (`y=50..52`)
    for y in range(50, 53):
        for x in range(9, 39):
            if x in (9, 38):
                col = PB.c("kuro", 0)
            elif x in (10, 11, 36, 37):
                col = c_outer if x < 24 else c_outer_dk
            elif y == 50:
                col = PB.c("white", 6)
            else:
                col = c_lower
            cv.set(x, y, col)

    # 2. Hanging Rabbit-Ear Mirrors (`x=6..8 & x=39..41, y=53..59`)
    cv.hline(7, 9, 53, PB.c("white", 6))
    cv.hline(6, 8, 54, c_outer)
    cv.rect(6, 55, 7, 58, PB.c("kuro", 0))
    cv.vline(7, 55, 57, PB.c("coolwhite", 5))

    cv.hline(38, 40, 53, PB.c("coolwhite", 4))
    cv.hline(39, 41, 54, c_outer_dk)
    cv.rect(40, 55, 41, 58, PB.c("kuro", 0))
    cv.vline(40, 55, 57, PB.c("steel", 4))

    # 3. LED Route Header (`y=53..55`) + Panoramic Windshield (`y=56..64`)
    cv.rect(9, 53, 38, 55, PB.c("kuro", 0))
    for lx in (12, 13):
        cv.set(lx, 54, PB.c("red", 5) if is_exp else PB.c("teal", 5))
    for lx in (16, 18, 20, 22, 25, 27, 30, 32, 34):
        cv.set(lx, 54, PB.c("yellow", 4) if (is_exp and lx in (16, 20)) else PB.c("white", 6))

    for y in range(56, 65):
        for x in range(9, 39):
            if x in (9, 38):
                col = PB.c("kuro", 0)
            elif x in (10, 37):
                col = PB.c("navy", 1)
            else:
                diag = (x - 11) + (y - 56) * 2
                if diag in (7, 8):
                    col = PB.c("glass", 6)
                elif diag in (9, 10):
                    col = PB.c("glass", 4)
                elif 12 <= x <= 17 and 60 <= y <= 62 and not is_exp:
                    col = PB.c("white", 6) if y == 60 else PB.c("blue", 4)
                elif 28 <= x <= 33 and 60 <= y <= 62:
                    col = PB.c("steel", 4) if (y == 61 and 29 <= x <= 31) else PB.c("kuro", 2)
                elif y <= 59:
                    col = PB.c("glass", 2)
                else:
                    col = PB.c("glass", 1)
            cv.set(x, y, col)
    cv.hline(12, 21, 63, PB.c("kuro", 0))
    cv.hline(26, 35, 63, PB.c("kuro", 0))
    cv.hline(10, 37, 64, PB.c("kuro", 0))

    # 4. Front Livery Fascia, Projector Headlamps & Commercial Plate (`y=65..73`)
    for y in range(65, 74):
        for x in range(9, 39):
            if x in (9, 38):
                col = PB.c("kuro", 0)
            elif y == 73:
                col = PB.c("navy", 0)
            elif y <= 68:
                dist = abs(x - 23.5)
                if dist > 9.5 - (y - 65) * 1.1:
                    col = c_outer if x < 24 else c_outer_dk
                elif dist > 7.0 - (y - 65) * 1.1:
                    col = c_inner
                else:
                    col = PB.c("white", 6) if y == 65 else PB.c("coolwhite", 5 if x < 24 else 4)
            elif y <= 70:
                col = c_lower
            else:
                col = PB.c("steel", 5 if x < 24 else 4) if y == 71 else PB.c("navy", 1)
            cv.set(x, y, col)

    cv.rect(22, 67, 25, 67, PB.c("steel", 6))
    cv.rect(16, 69, 31, 70, PB.c("kuro", 0))
    cv.hline(17, 30, 69, PB.c("steel", 3))

    for hx0, hx1 in ((10, 15), (32, 37)):
        cv.frame(hx0, 68, hx1, 70, PB.c("kuro", 0))
        cv.hline(hx0 + 1, hx1 - 1, 68, PB.c("white", 6))
        cv.rect(hx0 + 1, 69, hx1 - 1, 69, PB.c("glass", 6))
        cv.set(hx0 + 2, 69, PB.c("blue", 5))
        cv.set(hx0 + 1 if hx0 == 10 else hx1 - 1, 70, PB.c("orange", 3))

    cv.frame(19, 71, 28, 72, PB.c("kuro", 0))
    cv.hline(20, 27, 71, PB.c("yellow", 4))
    cv.hline(20, 27, 72, PB.c("yellow", 3))
    for px in (22, 24, 26):
        cv.set(px, 72, PB.c("kuro", 1))

    # 5. Front Tires (`y=73..75`)
    cv.rect(10, 73, 14, 75, PB.c("kuro", 0))
    cv.rect(11, 73, 13, 74, PB.c("kuro", 2))
    cv.rect(33, 73, 37, 75, PB.c("kuro", 0))
    cv.rect(34, 73, 36, 74, PB.c("kuro", 1))
    return cv


def build_coach_north_back(kind: str) -> Canvas:
    """Unified 48x80 (3x5) North-facing (`back` / rear view) coach completing 4-direction set!"""
    cv = Canvas(48, 80)
    is_exp = kind == "express"
    c_outer = PB.c("red", 4) if is_exp else PB.c("teal", 4)
    c_outer_dk = PB.c("red", 3) if is_exp else PB.c("teal", 3)
    c_inner = PB.c("blue", 4)
    c_lower = PB.c("navy", 2) if is_exp else PB.c("teal", 2)

    cv.rect(10, 12, 41, 77, PB.c("asphalt", 0))
    cv.rect(9, 10, 40, 76, PB.c("kuro", 0))

    # Subtle front windshield crown & rabbit-ear mirror tips peeking at far north (`y=5..11`)!
    cv.hline(12, 35, 5, PB.c("kuro", 0))
    cv.hline(11, 36, 6, PB.c("glass", 4))
    cv.rect(6, 9, 8, 11, PB.c("kuro", 0))
    cv.set(7, 9, PB.c("white", 6))
    cv.rect(39, 9, 41, 11, PB.c("kuro", 0))
    cv.set(40, 9, PB.c("coolwhite", 4))

    # 1. Unified 3/4 Roof (`y=7..50`, 44px long x 30px wide `x=9..38`)
    _draw_vertical_roof_common(cv, kind, 7, 50, front_south=False)

    # 2. Rear Spoiler Crown & High-Mount Red LED Brake Bar (`y=51..53`)
    cv.rect(9, 51, 38, 53, PB.c("kuro", 0))
    cv.hline(10, 37, 51, c_outer)
    cv.hline(14, 33, 52, PB.c("red", 5))  # High-mount third brake lamp bar

    # 3. Tinted Rear Coach Glass (`y=54..60`) with wrapping C-pillar livery stripes
    for y in range(54, 61):
        for x in range(9, 39):
            if x in (9, 38) or y == 60:
                col = PB.c("kuro", 0)
            elif x in (10, 11):
                col = c_outer
            elif x in (36, 37):
                col = c_outer_dk
            elif x in (12, 35):
                col = c_inner
            else:
                diag = (x - 13) + (y - 54) * 2
                col = PB.c("glass", 5) if diag in (7, 8) else (PB.c("glass", 2) if y <= 57 else PB.c("glass", 1))
            cv.set(x, y, col)

    # 4. Rear Engine Decklid, Cooling Louver Grilles, Vertical Tail-Lamps & Plate (`y=61..73`)
    for y in range(61, 74):
        for x in range(9, 39):
            if x in (9, 38):
                col = PB.c("kuro", 0)
            elif y == 73:
                col = PB.c("navy", 0)
            elif y <= 63:
                col = PB.c("white", 6) if y == 61 else PB.c("coolwhite", 5 if x < 24 else 4)
            elif y <= 69:
                dist = abs(x - 23.5)
                if dist > 9.5:
                    col = c_outer if x < 24 else c_outer_dk
                else:
                    col = PB.c("coolwhite", 4 if x < 24 else 3)
            elif y <= 71:
                col = c_lower
            else:
                col = PB.c("steel", 4)
            cv.set(x, y, col)

    # Rear engine heat-extraction louver vents (`x=16..31, y=64..68`)
    cv.frame(16, 64, 31, 68, PB.c("steel", 2))
    for ly in (65, 67):
        cv.hline(17, 30, ly, PB.c("kuro", 1))

    # Tall vertical LED tail-lamp stacks (`x=10..13 & x=34..37, y=63..70`: red brake + amber turn + white reverse)
    for tx0, tx1 in ((10, 13), (34, 37)):
        cv.frame(tx0, 63, tx1, 70, PB.c("kuro", 0))
        cv.rect(tx0 + 1, 64, tx1 - 1, 66, PB.c("red", 5))
        cv.rect(tx0 + 1, 67, tx1 - 1, 67, PB.c("orange", 3))
        cv.rect(tx0 + 1, 68, tx1 - 1, 68, PB.c("white", 6))
        cv.rect(tx0 + 1, 69, tx1 - 1, 69, PB.c("red", 4))

    # Yellow commercial rear license plate (`x=19..28, y=70..71`) + twin chrome exhaust pipes
    cv.frame(19, 70, 28, 71, PB.c("kuro", 0))
    cv.hline(20, 27, 70, PB.c("yellow", 4))
    cv.hline(20, 27, 71, PB.c("yellow", 3))
    cv.rect(15, 72, 16, 73, PB.c("steel", 6))

    # 5. Dual Rear Coach Tires (`복륜`, `x=10..16 & x=31..37, y=73..75`)
    cv.rect(10, 73, 16, 75, PB.c("kuro", 0))
    cv.vline(13, 73, 75, PB.c("asphalt", 1))
    cv.rect(31, 73, 37, 75, PB.c("kuro", 0))
    cv.vline(34, 73, 75, PB.c("asphalt", 1))
    return cv


def build_city_bus_blue_3d_r() -> Canvas:
    """80x48 (5x3) East-facing Korean cobalt-blue low-floor trunk bus with full 3/4 roof + EV pod!"""
    cv = Canvas(80, 48)
    cv.rect(6, 44, 76, 45, PB.c("asphalt", 0))
    cv.rect(5, 42, 75, 44, PB.c("kuro", 0))

    # 1. 3/4 Cobalt & Cool-White Roof Top Plane (`y=8..19, x=5..74`)
    for y in range(8, 20):
        lx, rx = (7, 72) if y in (8, 9) else (5, 74)
        for x in range(lx, rx + 1):
            if x in (lx, rx) or y == 8:
                col = PB.c("kuro", 0)
            elif y in (9, 18):
                col = PB.c("blue", 4)
            elif y == 19:
                col = PB.c("blue", 5)
            elif y <= 12:
                col = PB.c("coolwhite", 5)
            else:
                col = PB.c("coolwhite", 4)
            cv.set(x, y, col)

    # Full-length 3/4 EV/CNG rooftop battery pod (`x=16..56, y=6..15`)
    cv.rect(17, 7, 57, 16, PB.c("coolwhite", 2))
    cv.frame(16, 6, 56, 14, PB.c("steel", 3))
    cv.hline(17, 55, 6, PB.c("white", 6))
    cv.rect(17, 7, 55, 12, PB.c("coolwhite", 5))
    cv.hline(17, 55, 13, PB.c("blue", 4))
    for vx in (21, 30, 39, 48):
        cv.rect(vx, 8, vx + 4, 11, PB.c("navy", 1))
        cv.hline(vx + 1, vx + 3, 9, PB.c("steel", 4))

    # 2. Cobalt-Blue Low-Floor Transit Body (`x=4..75, y=20..40`)
    for y in range(20, 41):
        for x in range(4, 76):
            if x in (4, 75) or y == 40:
                col = PB.c("kuro", 0)
            elif y <= 28:
                col = PB.c("blue", 3)
            elif y == 29:
                col = PB.c("white", 6)
            elif y <= 32:
                col = PB.c("blue", 4)
            elif y <= 37:
                col = PB.c("blue", 3)
            else:
                col = PB.c("navy", 2 if y == 38 else 1)
            cv.set(x, y, col)

    # Front route LED header & upright transit windshield (`x=69..75, y=18..29`) + bug mirror
    cv.rect(69, 18, 74, 20, PB.c("kuro", 0))
    cv.set(70, 19, PB.c("yellow", 4))
    cv.set(72, 19, PB.c("teal", 4))
    cv.hline(75, 77, 20, PB.c("steel", 5))
    cv.vline(77, 21, 24, PB.c("kuro", 0))
    cv.frame(69, 20, 75, 29, PB.c("kuro", 0))
    for y in range(21, 29):
        for x in range(70, 75):
            cv.set(x, y, PB.c("glass", 6 if (x + y) % 6 == 0 else 2))

    # Center & Front Sliding Transit Doors (`x=37..46` & `x=61..68, y=20..39`)
    for dx0, dx1 in ((37, 46), (61, 68)):
        cv.frame(dx0, 20, dx1, 39, PB.c("kuro", 0))
        mid = (dx0 + dx1) // 2
        for y in range(21, 39):
            for x in range(dx0 + 1, dx1):
                col = PB.c("kuro", 1) if x == mid else (PB.c("steel", 5) if y == 29 else PB.c("glass", 2 if y < 29 else 1))
                cv.set(x, y, col)
        cv.hline(dx0 + 1, dx1 - 1, 38, PB.c("yellow", 3))

    # Large Low-Floor Side Windows (`x=7..35` & `x=48..59, y=20..28`)
    for wx0, wx1 in ((7, 35), (48, 59)):
        cv.frame(wx0, 20, wx1, 28, PB.c("kuro", 0))
        for y in range(21, 28):
            for x in range(wx0 + 1, wx1):
                if x in (16, 26) and wx0 == 7:
                    col = PB.c("kuro", 1)
                else:
                    diag = ((x - wx0) % 10) + (y - 21)
                    col = PB.c("glass", 6 if diag == 5 else (4 if diag == 6 else 2))
                cv.set(x, y, col)

    # Rear tail-lamps (`x=5, y=31..36`) & front headlamps (`x=73..74, y=33..36`)
    cv.vline(5, 31, 35, PB.c("red", 5))
    cv.rect(73, 33, 74, 35, PB.c("white", 6))

    _draw_wheel_coach(cv, 19, 35, arch_top=PB.c("blue", 5), arch_side=PB.c("navy", 2))
    _draw_wheel_coach(cv, 54, 35, arch_top=PB.c("blue", 5), arch_side=PB.c("navy", 2))
    return cv


def main() -> None:
    specs = [
        ("mc-prop-kr-express-bus-r.png",      build_coach_horizontal("express", True),    None, 26, 0.0, 3.0),
        ("mc-prop-kr-express-bus-l.png",      build_coach_horizontal("express", False),   None, 26, 0.0, 3.0),
        ("mc-prop-kr-bus-nose-a.png",         build_coach_south_front("express"),         None, 26, 0.0, 3.0),
        ("mc-prop-kr-bus-back-a.png",         build_coach_north_back("express"),          None, 22, 0.0, 3.0),
        ("mc-prop-kr-intercity-bus-3d-r.png", build_coach_horizontal("intercity", True),  None, 24, 0.0, 3.0),
        ("mc-prop-kr-intercity-bus-3d-l.png", build_coach_horizontal("intercity", False), None, 24, 0.0, 3.0),
        ("mc-prop-kr-bus-nose-b.png",         build_coach_south_front("intercity"),       None, 24, 0.0, 3.0),
        ("mc-prop-kr-bus-back-b.png",         build_coach_north_back("intercity"),        None, 22, 0.0, 3.0),
        ("mc-prop-kr-city-bus-blue-r.png",    build_city_bus_blue_3d_r(),                 None, 22, 0.0, 3.0),
    ]
    rendered: list[tuple[str, Image.Image]] = []
    for fn, cv, ucls, min_c, max_b, max_wy in specs:
        rep = save_and_verify(cv.img, fn, urban_class=ucls, max_bias=max_b)
        assert rep.unique_colors >= min_c, f"{fn}: colors={rep.unique_colors} < {min_c}"
        _, wy = color_temp_stats(cv.img)
        assert wy <= max_wy, f"{fn}: warmY={wy:.2f}% > {max_wy:.2f}%"
        rendered.append((fn[:-4], cv.img))

    # Build 3x QA contact sheet showing all 9 sprites across dynamically sized rows!
    placements: list[tuple[str, Image.Image, Image.Image, int, int]] = []
    x, y, rh, max_bottom = 20, 28, 0, 0
    for name, im in rendered:
        s = im.resize((im.width * 3, im.height * 3), Image.NEAREST)
        if x + s.width > 960:
            x = 20
            y += rh + 34
            rh = 0
        placements.append((name, im, s, x, y))
        x += s.width + 24
        rh = max(rh, s.height)
        max_bottom = max(max_bottom, y + s.height)

    sheet = Image.new("RGBA", (980, max_bottom + 24), (20, 24, 34, 255))
    d = ImageDraw.Draw(sheet)
    for name, im, s, px_x, px_y in placements:
        d.text((px_x, px_y - 15), f"{name} ({im.width}x{im.height})", fill=(215, 226, 245, 255))
        sheet.paste(s, (px_x, px_y), s)

    default_out = HERE.parents[2] / ".cache" / "ogv2-kr-regional-w1" / "qa_4dir_buses_3x.png"
    out = Path(os.environ.get("OGV2_QA_SHEET", str(default_out)))
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)
    print("ALL 9 Unified 4-Direction Bus Sprites PASSED! Sheet ->", out)


if __name__ == "__main__":
    main()
