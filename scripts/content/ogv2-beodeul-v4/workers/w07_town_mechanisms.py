#!/usr/bin/env python3
"""Worker W07 — Town Mechanisms & Dynamic Props (`beodeul-ogv2-v4` Pack E).

Produces 7 multi-frame 3/4 pixel-art sprites strictly locked to `fable-city.json`
(`pv=0`, `av=0`, `pure_black=0`, material-native dark contours, zero text/letters):
1. `bd-v4-fountain-grand`   (3x3 = 48x48px, 12f, land)  — Two-tier stone town fountain
2. `bd-v4-wall-spout`       (1x2 = 16x32px,  8f, wall)  — Lion-head relief wall spout
3. `bd-v4-flagpole-crimson` (1x3 = 16x48px, 12f, land)  — Crimson royal swallowtail banner
4. `bd-v4-flagpole-azure`   (1x3 = 16x48px, 12f, land)  — Royal-azure lily heraldic banner
5. `bd-v4-waterwheel-mill`  (3x3 = 48x48px,  8f, shore) — Shoreline mill wall, flume & oak wheel
6. `bd-v4-boat-bobbing`     (3x2 = 48x32px,  8f, water) — Clinker skiff bobbing on water ripples
7. `bd-v4-sign-tavern-sway` (1x2 = 16x32px,  8f, land)  — Swaying tavern mug sign on oak post
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

WORKERS_DIR = Path(__file__).resolve().parent
if str(WORKERS_DIR) not in sys.path:
    sys.path.insert(0, str(WORKERS_DIR))

from ogv2_craft import (  # noqa: E402
    Canvas,
    Color,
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
# 1. bd-v4-fountain-grand (3x3 = 48x48px, 12 frames, land)
# ==============================================================================


def build_fountain_grand() -> None:
    """Monumental town-square two-tier stone fountain (48x48, 12 frames).

    - Octagonal/elliptical 3/4 coursed ashlar outer basin with wide carved coping
      lip, bossed pilasters, shaded exterior courses, and grounded contact shadow.
    - Outer stone rim & basin exterior remain 100% static across all 12 frames.
    - Vivid turquoise water pool (`teal[2..4]` / `glass[3..5]`), sculpted upper
      pedestal dish & bronze-crowned finial shooting a 12-frame cascading crown of
      arching water jets, overflow streams, falling droplets, and concentric ripples.
    """
    w, h, n_frames = 48, 48, 12
    cx, cy = 23.5, 29.5
    rx_out, ry_out = 21.2, 10.2
    rx_in, ry_in = 16.0, 7.0

    base = Canvas(w, h)
    # 1) Grounded 2-step contact shadow shifted down-right (top-left light)
    draw_ground_shadow(base, cx + 0.8, 36.8, 22.0, 10.2)

    # Track static outer stone pixels so water/jets NEVER alter the outer rim
    static_outer_rim: set[tuple[int, int]] = set()

    # 2) Exterior coursed stone basin wall + moulded base plinth (y=29..45)
    for x in range(2, 46):
        nx = (x - cx) / rx_out
        if abs(nx) > 1.0:
            continue
        arc = math.sqrt(max(0.0, 1.0 - nx * nx))
        y_coping_front = int(round(cy + ry_out * arc))
        y_plinth_bot = int(round(cy + 5.8 + ry_out * arc))

        # Radial block index along front wall
        ang = math.atan2(arc, nx)
        seg_idx = int((ang / math.pi) * 14.0)
        is_joint_v = abs((ang / math.pi) * 14.0 - round((ang / math.pi) * 14.0)) < 0.09
        is_pilaster = x in (9, 10, 23, 24, 37, 38)

        # Directional lighting along curved cylinder (top-left sun)
        if nx < -0.35:
            wall_bias = 1
        elif nx < 0.22:
            wall_bias = 0
        elif nx < 0.62:
            wall_bias = -1
        else:
            wall_bias = -2

        for y in range(y_coping_front, min(h - 1, y_plinth_bot) + 1):
            dy_wall = y - y_coping_front
            wall_h = max(1, y_plinth_bot - y_coping_front)
            ph = hash2d(x, y, 701)

            if y == y_plinth_bot or abs(nx) > 0.96:
                c = rc("stone", 0)
            elif dy_wall == 0:
                # Deep undercut shadow directly beneath overhanging coping lip
                c = rc("stone", max(1, 2 + wall_bias))
            elif y == y_plinth_bot - 1:
                # Lower moulded plinth step highlight on sunlit left/center
                c = rc("stone", max(1, min(5, 4 + wall_bias)))
            elif is_pilaster and 1 <= dy_wall <= wall_h - 2:
                # Carved vertical relief boss / pilaster
                p_idx = 5 + wall_bias if x in (9, 23, 37) else 3 + wall_bias
                c = rc("coolwhite" if p_idx >= 5 else "stone", max(1, min(5, p_idx)))
            elif dy_wall == 3 or is_joint_v:
                # Ashlar course mortar joint
                c = rc("stone", max(1, 2 + wall_bias))
            else:
                idx = 4 + wall_bias + ((hash2d(seg_idx, dy_wall // 3, 709) % 2) - (1 if (ph & 7) == 0 else 0))
                c = rc("stone", max(1, min(6, idx)))

            base.px(x, y, c)
            static_outer_rim.add((x, y))

    # 3) Inner north stone wall drop (visible inside the back rim above water level)
    for y in range(19, 32):
        for x in range(6, 42):
            d_in = ((x - cx) / rx_in) ** 2 + ((y - cy) / ry_in) ** 2
            if d_in <= 1.0:
                # Water surface starts slightly lower than inner rim top
                d_water = ((x - cx) / (rx_in - 0.4)) ** 2 + ((y - (cy + 1.5)) / (ry_in - 0.8)) ** 2
                if d_water > 1.0 and y < cy + 1.5:
                    # Wet recessed stone lining inside north rim
                    shade = 2 if x < cx else 1
                    if y == int(round(cy - ry_in * math.sqrt(max(0.0, 1.0 - ((x - cx) / rx_in) ** 2)))) + 2:
                        base.px(x, y, rc("tile", 2))
                    else:
                        base.px(x, y, rc("stone", shade))
                    static_outer_rim.add((x, y))

    # 4) Wide carved octagonal/elliptical stone coping rim
    for y in range(int(cy - ry_out - 2), int(cy + ry_out + 2) + 1):
        for x in range(1, 47):
            d_out = ((x - cx) / rx_out) ** 2 + ((y - cy) / ry_out) ** 2
            d_in = ((x - cx) / rx_in) ** 2 + ((y - cy) / ry_in) ** 2
            if d_out <= 1.0 and d_in > 1.0:
                ang = math.atan2((y - cy) / ry_out, (x - cx) / rx_out)
                # 8 octagonal radial slab seams
                oct_pos = ((ang + math.pi) / (2.0 * math.pi)) * 8.0
                is_seam = abs(oct_pos - round(oct_pos)) < 0.032
                light = -((x - cx) / rx_out) * 0.65 - ((y - cy) / ry_out) * 0.75
                ph = hash2d(x, y, 719)

                if d_out > 0.90:
                    # Outer contour: sunlit top-left gets stone[1], bottom-right stone[0]
                    c = rc("stone", 1 if light > 0.25 else 0)
                elif d_in < 1.16:
                    # Inner coping lip bevel
                    c = rc("white", 6) if light < -0.1 else (rc("stone", 2) if light > 0.2 else rc("coolwhite", 4))
                elif is_seam:
                    c = rc("stone", 3 if light > 0 else 2)
                else:
                    if light > 0.35:
                        c = rc("white", 6 if (ph & 5) == 0 else 5)
                    elif light > -0.10:
                        c = rc("coolwhite", 4) if (ph & 3) == 0 else rc("stone", 6)
                    elif light > -0.50:
                        c = rc("stone", 5 if (ph & 3) != 0 else 4)
                    else:
                        c = rc("stone", 4 if (ph & 3) == 0 else 3)
                base.px(x, y, c)
                static_outer_rim.add((x, y))

    # Helper to draw sculpted central pedestal, upper dish & finial
    def draw_pedestal_and_upper_tier(cv: Canvas, f: int) -> None:
        # Submerged octagonal stone plinth collar in center of lower pool
        for y in range(27, 33):
            for x in range(18, 30):
                d = ((x - cx) / 5.4) ** 2 + ((y - 29.8) / 2.4) ** 2
                if d <= 1.0:
                    if d > 0.74:
                        cv.px(x, y, rc("teal", 1) if y >= 30 else rc("stone", 1))
                    else:
                        cv.px(x, y, rc("stone", 5 if x < cx else 3))

        # Fluted central stone shaft (x=20..27, y=19..29)
        for y in range(19, 30):
            for x in range(20, 28):
                if x in (20, 27):
                    cv.px(x, y, rc("stone", 0))
                elif y == 28:
                    cv.px(x, y, rc("stone", 5 if x < 24 else 3))
                elif x == 21:
                    cv.px(x, y, rc("white", 5) if y > 20 else rc("stone", 4))
                elif x == 22:
                    cv.px(x, y, rc("stone", 5))
                elif x in (23, 25):
                    # Vertical carved flutes
                    cv.px(x, y, rc("stone", 2 if y < 22 else 3))
                elif x == 24:
                    cv.px(x, y, rc("stone", 4))
                else:
                    cv.px(x, y, rc("stone", 1))

        # Upper scalloped dish underside (gadrooned stone bowl, y=16..20)
        for dy_u, rx_u in ((4, 5.2), (3, 7.0), (2, 8.6), (1, 9.6)):
            yu = 16 + dy_u
            for x in range(int(math.floor(cx - rx_u)), int(math.ceil(cx + rx_u)) + 1):
                rel = (x - cx) / rx_u
                if abs(rel) > 0.90:
                    cv.px(x, yu, rc("stone", 0))
                elif int(abs(x - 23)) % 2 == 0 and dy_u in (2, 3):
                    # Gadroon rib highlight/shadow
                    cv.px(x, yu, rc("stone", 5 if rel < -0.1 else (3 if rel < 0.4 else 1)))
                else:
                    cv.px(x, yu, rc("stone", 4 if rel < 0 else 2))

        # Upper stone dish rim & turquoise mini-pool (cy_u = 15.5, rx=9.8, ry=4.0)
        cy_u, rx_u, ry_u = 15.5, 9.8, 3.8
        for y in range(11, 20):
            for x in range(13, 35):
                d_uo = ((x - cx) / rx_u) ** 2 + ((y - cy_u) / ry_u) ** 2
                d_ui = ((x - cx) / 7.2) ** 2 + ((y - cy_u) / 2.3) ** 2
                if d_uo <= 1.0:
                    if d_ui <= 1.0:
                        # Rippling turquoise upper dish water
                        rip = (int(abs(x - cx)) + f) % 4
                        if rip == 0:
                            cv.px(x, y, rc("glass", 6))
                        elif y < cy_u:
                            cv.px(x, y, rc("teal", 3))
                        else:
                            cv.px(x, y, rc("glass", 4) if (x + y + f) % 3 == 0 else rc("teal", 4))
                    elif d_uo > 0.82:
                        cv.px(x, y, rc("stone", 1 if (x < cx and y < cy_u) else 0))
                    else:
                        l_u = -((x - cx) / rx_u) * 0.6 - ((y - cy_u) / ry_u) * 0.7
                        cv.px(x, y, rc("white", 6) if l_u > 0.25 else (rc("stone", 6) if l_u > -0.2 else rc("stone", 4)))

        # Upper carved finial spire & gilded bronze spout nozzle (x=21..26, y=7..15)
        for y in range(10, 16):
            half = 2 if y >= 13 else 1
            for x in range(24 - half - 1, 24 + half + 1):
                if x == 24 - half - 1 or x == 24 + half:
                    cv.px(x, y, rc("stone", 0))
                elif x < 24:
                    cv.px(x, y, rc("white", 5) if y in (11, 14) else rc("stone", 6))
                else:
                    cv.px(x, y, rc("stone", 3 if x == 24 else 2))

        # Gilded bronze lotus nozzle at top (y=7..9)
        cv.hline(22, 25, 9, rc("yellow", 2))
        cv.px(22, 8, rc("yellow", 4))
        cv.px(23, 8, rc("yellow", 5))
        cv.px(24, 8, rc("yellow", 3))
        cv.px(25, 8, rc("yellow", 1))
        cv.px(23, 7, rc("yellow", 5))
        cv.px(24, 7, rc("yellow", 3))

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        phase = f / float(n_frames)

        # Helper to safely paint inside frame without EVER touching outer stone rim
        def wpx(x: int, y: int, c: Color) -> None:
            if (x, y) not in static_outer_rim:
                cv.px(x, y, c)

        # A) Fill lower basin turquoise water pool + animated concentric ripples
        for y in range(22, 37):
            for x in range(7, 41):
                if (x, y) in static_outer_rim:
                    continue
                d_pool = ((x - cx) / (rx_in - 0.2)) ** 2 + ((y - (cy + 1.2)) / (ry_in - 0.5)) ** 2
                if d_pool <= 1.05:
                    r_norm = math.sqrt(max(0.0, d_pool))
                    # Base turquoise depth gradient (deeper near north wall, sunlit toward south-right)
                    if y < 25:
                        c = rc("teal", 2) if (x + y) % 3 else rc("glass", 2)
                    elif y < 29:
                        c = rc("teal", 3) if (x * 3 + y) % 4 else rc("glass", 3)
                    else:
                        c = rc("teal", 4) if (x + y) % 2 == 0 else rc("glass", 4)

                    # Two expanding concentric elliptical ripple waves from center
                    wave_pos = (r_norm * 2.4 - phase * 2.0) % 1.0
                    if 0.22 < r_norm < 0.94:
                        if wave_pos < 0.13:
                            ang_w = math.atan2(y - cy, x - cx)
                            # Broken pixel-art wave arcs for crisp shimmer
                            if int(round((ang_w + math.pi) * 3.5 + f * 0.5)) % 3 != 0:
                                c = rc("white", 6) if wave_pos < 0.05 else rc("glass", 6)
                        elif 0.13 <= wave_pos < 0.24:
                            c = rc("glass", 5)
                    wpx(x, y, c)

        # B) Draw central pedestal, upper scalloped dish, and bronze nozzle
        draw_pedestal_and_upper_tier(cv, f)

        # C) 6 cascading overflow water streams spilling from upper dish rim into lower pool
        spill_xs = [15, 18, 21, 26, 29, 32]
        for s_idx, sx in enumerate(spill_xs):
            y_start = 18 if s_idx in (1, 2, 3, 4) else 17
            y_end = 31 if s_idx in (1, 2, 3, 4) else 29
            # Lip notch sparkle on upper rim
            wpx(sx, y_start - 1, rc("glass", 6) if (f + s_idx) % 2 == 0 else rc("glass", 5))
            for sy in range(y_start, y_end + 1):
                prog = ((sy - y_start) * 0.22 - phase * 2.0 + s_idx * 0.17) % 1.0
                if prog < 0.28:
                    wpx(sx, sy, rc("white", 6))
                elif prog < 0.62:
                    wpx(sx, sy, rc("glass", 6))
                elif prog < 0.86:
                    wpx(sx, sy, rc("glass", 4))
                # Slight lateral droplet bead
                if sy in (23, 27) and ((f + s_idx * 2 + sy) % 4 == 0):
                    side = -1 if sx < cx else 1
                    wpx(sx + side, sy, rc("glass", 6))

            # Foamy impact crown & mini-ripple on lower pool surface
            imp_r = (f + s_idx * 2) % 4
            wpx(sx, y_end, rc("white", 6))
            if imp_r in (0, 1):
                wpx(sx - 1, y_end, rc("glass", 6))
                wpx(sx + 1, y_end, rc("glass", 6))
            else:
                wpx(sx - 2, y_end, rc("glass", 5))
                wpx(sx + 2, y_end, rc("glass", 5))
                wpx(sx, y_end + 1, rc("white", 6))

        # D) Central crown geyser + 4 parabolic arching jets from top finial into upper dish
        # Central vertical plume (y=2..7, pulsing height 1..2px cleanly across 12 frames)
        plume_top = 2 + (1 if f in (3, 4, 9, 10) else 0)
        for py in range(plume_top, 7):
            pulse = ((7 - py) * 0.25 - phase * 2.0) % 1.0
            wpx(23, py, rc("white", 6) if pulse < 0.55 else rc("glass", 6))
            wpx(24, py, rc("glass", 6) if pulse < 0.55 else rc("white", 6))
        wpx(22, plume_top + 1, rc("glass", 5))
        wpx(25, plume_top + 1, rc("glass", 5))

        # 4 graceful parabolic jets arcing from (23.5, 6.5) to upper dish at x = 15, 19, 28, 32
        jet_targets = [
            (23.0, 6.5, 15.0, 15.0, 4.2, 0.00),
            (23.2, 6.2, 18.8, 15.8, 3.6, 0.25),
            (24.0, 6.2, 28.2, 15.8, 3.6, 0.50),
            (24.2, 6.5, 32.0, 15.0, 4.2, 0.75),
        ]
        for x0_j, y0_j, x1_j, y1_j, lift, j_off in jet_targets:
            steps = 16
            for st in range(steps + 1):
                t = st / float(steps)
                jx = int(round(x0_j + (x1_j - x0_j) * t))
                jy = int(round(y0_j + (y1_j - y0_j) * t - 4.0 * lift * t * (1.0 - t)))
                bead = (t * 2.5 - phase * 2.0 + j_off) % 1.0
                if bead < 0.34:
                    wpx(jx, jy, rc("white", 6))
                elif bead < 0.76:
                    wpx(jx, jy, rc("glass", 6))
                else:
                    wpx(jx, jy, rc("glass", 4))
            # Splash dot in upper dish
            if (f + int(j_off * 8)) % 3 != 0:
                wpx(int(round(x1_j)), int(round(y1_j)), rc("white", 6))

        # E) Airborne sparkling water droplets & star glint
        droplets = [
            (13, 10, 0),
            (34, 10, 6),
            (12, 22, 3),
            (35, 22, 9),
            (20, 4, 2),
            (27, 4, 8),
        ]
        for dx_d, dy_d, f_trig in droplets:
            age = (f - f_trig) % 6
            if age < 4:
                wy = dy_d + age
                if (dx_d, wy) not in static_outer_rim:
                    wpx(dx_d, wy, rc("white", 6) if age < 2 else rc("glass", 5))

        # Subtle sunlight glint on crown spray
        glint_pos = [(23, 3), (17, 15), (30, 31), (18, 32)][(f // 3) % 4]
        if f % 3 == 1 and glint_pos not in static_outer_rim:
            draw_sparkle(cv, glint_pos[0], glint_pos[1], 1, core=rc("white", 6), arm=rc("glass", 6))

        frames.append(cv)

    save_png_kit("bd-v4-fountain-grand", frames, rep_frame=2)


# ==============================================================================
# 2. bd-v4-wall-spout (1x2 = 16x32px, 8 frames, wall-mounted, NO ground shadow)
# ==============================================================================


def build_wall_spout() -> None:
    """Carved stone lion-head relief wall spout & cantilevered catch-basin (16x32, 8f).

    - Wall-mounted (`surface: "wall"`): ZERO ground shadow (`y=30..31` transparent).
    - Upper tile (`y=2..15`): pedimented ashlar stone plaque & high-relief carved
      lion head (`cream[2..6]` / `stone[1..6]`) with bronze spout nozzle.
    - Lower tile (`y=17..29`): semicircular cantilevered stone catch-basin with
      gadrooned bowl, tapered corbel bracket, and 8-frame sparkling water stream.
    """
    w, h, n_frames = 16, 32, 8
    base = Canvas(w, h)

    # 1) Upper carved ashlar backplate & pediment cornice (x=2..13, y=2..15)
    fill_ashlar(base, 2, 3, 13, 15, ramp="stone", base=4, course_h=4, block_w=6, seed=721, contour=True)
    # Stepped pediment cap at top (y=2..3)
    base.hline(4, 11, 2, rc("stone", 0))
    base.hline(3, 12, 3, rc("white", 5))
    base.px(2, 3, rc("stone", 1))
    base.px(13, 3, rc("stone", 0))
    # Bronze mounting studs in upper plaque corners
    base.px(3, 4, rc("yellow", 4))
    base.px(12, 4, rc("yellow", 2))
    base.px(3, 14, rc("yellow", 3))
    base.px(12, 14, rc("yellow", 2))

    # 2) Sculpted 3D Lion-Head Relief (x=2..13, y=4..14)
    # Fuller scalloped lion mane silhouette projecting slightly over plaque edges
    for y in range(4, 14):
        x0_m = 4 if y in (4, 13) else (2 if y in (7, 8, 9) else 3)
        x1_m = 11 if y in (4, 13) else (13 if y in (7, 8, 9) else 12)
        for x in range(x0_m, x1_m + 1):
            if x in (x0_m, x1_m) or y in (4, 13):
                base.px(x, y, rc("stone", 1 if (x + y < 14) else 0))
            else:
                # Layered radiating mane locks around crown and cheeks
                light = -(x - 7.5) * 0.65 - (y - 8.2) * 0.75
                curl = (x * 2 + y) % 3
                if light > 1.3:
                    base.px(x, y, rc("cream", 6 if curl != 0 else 5))
                elif light > -0.4:
                    base.px(x, y, rc("cream", 4 if curl == 1 else 3))
                else:
                    base.px(x, y, rc("cream", 2) if curl != 0 else rc("stone", 1))

    # Lion face inner mask (ears, furrowed brow, deep eyes, snout, fangs & bronze spout)
    base.px(4, 5, rc("cream", 6))
    base.px(5, 5, rc("stone", 2))
    base.px(10, 5, rc("stone", 1))
    base.px(11, 5, rc("cream", 4))
    # Heavy sculpted brow ridge (y=6)
    base.px(5, 6, rc("cream", 6))
    base.px(6, 6, rc("cream", 6))
    base.px(7, 6, rc("cream", 4))
    base.px(8, 6, rc("cream", 4))
    base.px(9, 6, rc("cream", 5))
    base.px(10, 6, rc("cream", 3))
    # Deep-set fierce eyes (y=7) + sunlit nose bridge
    base.px(5, 7, rc("stone", 0))   # Left eye outer
    base.px(6, 7, rc("yellow", 4))  # Amber carved eye glint
    base.px(7, 7, rc("cream", 6))   # Nose bridge left
    base.px(8, 7, rc("cream", 5))   # Nose bridge right
    base.px(9, 7, rc("stone", 0))   # Right eye socket
    base.px(10, 7, rc("cream", 2))
    # Mid snout & sculpted cheekbones (y=8)
    base.px(5, 8, rc("cream", 5))
    base.px(6, 8, rc("stone", 2))
    base.px(7, 8, rc("cream", 6))
    base.px(8, 8, rc("cream", 5))
    base.px(9, 8, rc("stone", 2))
    base.px(10, 8, rc("cream", 3))
    # Broad feline nose & puffed whisker pads (y=9..10)
    base.px(5, 9, rc("cream", 6))
    base.px(6, 9, rc("cream", 5))
    base.px(7, 9, rc("stone", 1))   # Nose tip left
    base.px(8, 9, rc("stone", 0))   # Nose tip right
    base.px(9, 9, rc("cream", 4))
    base.px(10, 9, rc("cream", 3))
    base.px(5, 10, rc("cream", 4))
    base.px(6, 10, rc("white", 6))  # Left upper fang
    base.px(7, 10, rc("stone", 0))
    base.px(8, 10, rc("stone", 0))
    base.px(9, 10, rc("cream", 5))  # Right upper fang
    base.px(10, 10, rc("cream", 2))
    # Open roaring jaws with projecting bronze spout pipe (y=11..12)
    base.px(6, 11, rc("stone", 0))
    base.px(7, 11, rc("yellow", 5))
    base.px(8, 11, rc("yellow", 3))
    base.px(9, 11, rc("stone", 0))
    base.px(6, 12, rc("cream", 3))
    base.px(7, 12, rc("stone", 0))
    base.px(8, 12, rc("stone", 0))
    base.px(9, 12, rc("cream", 2))

    # 3) Recessed stone wall apron between plaque and basin (x=3..12, y=15..17)
    for y in range(15, 18):
        for x in range(3, 13):
            if x in (3, 12):
                base.px(x, y, rc("stone", 0))
            elif x in (6, 7, 8, 9):
                # Damp stone channel behind falling water
                base.px(x, y, rc("tile", 2 if x < 8 else 1))
            else:
                base.px(x, y, rc("stone", 4 if x < 6 else 2))

    # 4) Semicircular Cantilevered Stone Catch-Basin (y=17..29, ZERO ground shadow!)
    # Straight back coping against wall (y=17..18, x=1..14)
    base.hline(2, 13, 17, rc("stone", 1))
    base.hline(1, 14, 18, rc("stone", 5))
    base.px(1, 18, rc("stone", 1))
    base.px(14, 18, rc("stone", 0))

    # Semicircular basin rim & gadrooned bowl tapering into corbel bracket (y=19..29)
    bowl_rows = [
        # (y, x0, x1, kind)
        (19, 1, 14, "pool"),
        (20, 1, 14, "pool"),
        (21, 1, 14, "rim_front"),
        (22, 2, 13, "rim_lip"),
        (23, 2, 13, "bowl"),
        (24, 3, 12, "bowl"),
        (25, 4, 11, "corbel"),
        (26, 5, 10, "corbel"),
        (27, 5, 10, "corbel"),
        (28, 6, 9, "finial"),
        (29, 7, 8, "finial_tip"),
    ]
    for y, x0_b, x1_b, kind in bowl_rows:
        for x in range(x0_b, x1_b + 1):
            if x == x0_b:
                base.px(x, y, rc("stone", 1 if y <= 22 else 0))
            elif x == x1_b or kind == "finial_tip":
                base.px(x, y, rc("stone", 0))
            elif kind == "pool":
                if x == x0_b + 1:
                    base.px(x, y, rc("white", 5))
                elif x == x1_b - 1:
                    base.px(x, y, rc("stone", 4))
                else:
                    base.px(x, y, rc("teal", 3))
            elif kind == "rim_front":
                # Sunlit curved front coping lip of catch-basin
                if x < 7:
                    base.px(x, y, rc("white", 6 if x in (3, 4, 5) else 5))
                elif x < 11:
                    base.px(x, y, rc("stone", 6 if x < 9 else 5))
                else:
                    base.px(x, y, rc("stone", 4))
            elif kind == "rim_lip":
                # Moulded overhang lip below coping
                base.px(x, y, rc("stone", 5 if x < 7 else (3 if x < 11 else 2)))
            elif kind == "bowl":
                # Fluted / gadrooned stone bowl ribs
                rib = x % 2 == 0
                if x < 7:
                    base.px(x, y, rc("stone", 5 if rib else 3))
                elif x < 10:
                    base.px(x, y, rc("stone", 4 if rib else 2))
                else:
                    base.px(x, y, rc("stone", 2 if rib else 1))
            elif kind == "corbel":
                # Carved stepped stone corbel bracket against wall
                if y == 25:
                    base.px(x, y, rc("stone", 2))
                elif x in (6, 7):
                    base.px(x, y, rc("stone", 5 if x == 6 else 4))
                else:
                    base.px(x, y, rc("stone", 2))
            elif kind == "finial":
                base.px(x, y, rc("stone", 4 if x == 7 else 2))

    # 5) 8-Frame Animated Sparkling Water Stream & Catch-Basin Ripples
    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        phase = f / float(n_frames)

        # Animated turquoise water pool inside semicircular basin (x=3..12, y=19..20)
        for y in (19, 20):
            for x in range(3, 13):
                dist = abs(x - 7.5)
                rip = (dist * 0.45 - phase * 2.0) % 1.0
                if y == 19 and x in (3, 12):
                    cv.px(x, y, rc("teal", 2))
                elif rip < 0.22 and dist > 0.8:
                    cv.px(x, y, rc("white", 6) if rip < 0.09 else rc("glass", 6))
                elif rip < 0.48:
                    cv.px(x, y, rc("glass", 5) if y == 20 else rc("teal", 4))
                else:
                    cv.px(x, y, rc("teal", 3 if y == 19 else 4))

        # Descending sparkling water stream from lion's mouth (x=7..8, y=11..19)
        for sy in range(11, 20):
            prog = ((sy - 11) * 0.25 - phase * 2.0) % 1.0
            prog_r = ((sy - 11) * 0.25 - phase * 2.0 + 0.35) % 1.0
            # Left thread of water stream (sunlit)
            if prog < 0.35:
                cv.px(7, sy, rc("white", 6))
            elif prog < 0.75:
                cv.px(7, sy, rc("glass", 6))
            else:
                cv.px(7, sy, rc("glass", 5))

            # Right thread of water stream (slightly tapered/aerated mid-fall)
            if sy in (15, 16) and (f + sy) % 4 == 0:
                # Subtle aerated pinch in stream
                cv.px(8, sy, rc("glass", 3))
            elif prog_r < 0.28:
                cv.px(8, sy, rc("white", 6))
            elif prog_r < 0.68:
                cv.px(8, sy, rc("glass", 5))
            else:
                cv.px(8, sy, rc("glass", 4))

        # Frothy white splash crown where stream hits pool (y=19..20)
        cv.px(7, 19, rc("white", 6))
        cv.px(8, 19, rc("white", 6))
        if f % 2 == 0:
            cv.px(6, 19, rc("glass", 6))
            cv.px(9, 20, rc("white", 6))
            cv.px(6, 17, rc("white", 6))  # Left splash droplet
        else:
            cv.px(6, 20, rc("white", 6))
            cv.px(9, 19, rc("glass", 6))
            cv.px(9, 17, rc("glass", 6))  # Right splash droplet

        if f in (2, 6):
            cv.px(5 if f == 2 else 10, 18, rc("glass", 6))

        frames.append(cv)

    save_png_kit("bd-v4-wall-spout", frames, rep_frame=2)


# ==============================================================================
# 3. bd-v4-flagpole-crimson (1x3 = 16x48px, 12 frames, land, ZERO text)
# ==============================================================================


def build_flagpole_crimson() -> None:
    """Stepped stone plinth, turned timber/iron mast & crimson royal banner (16x48, 12f).

    - Lower post & plinth (`y=24..47`) remain 100% static across all 12 frames.
    - Rich crimson swallowtail royal banner (`red[1..5]` / `maple[0..3]`) with
      woven gold trim & geometric radiant-crown/sun heraldry (ZERO text/letters!)
      rippling in a smooth 12-frame traveling sine-wave fold.
    """
    w, h, n_frames = 16, 48, 12
    base = Canvas(w, h)

    # 1) Grounded contact shadow under stepped stone plinth
    draw_ground_shadow(base, 5.2, 45.0, 5.0, 2.2)

    # 2) Stepped carved stone plinth (x=1..8, y=38..46 — completely static)
    # Lower wide plinth step (x=1..8, y=42..46)
    fill_ashlar(base, 1, 42, 8, 46, ramp="stone", base=4, course_h=3, block_w=4, seed=733, contour=True)
    base.hline(2, 7, 42, rc("white", 5))
    base.px(1, 42, rc("stone", 1))
    # Upper pedestal block (x=2..7, y=38..41)
    fill_ashlar(base, 2, 38, 7, 41, ramp="stone", base=4, course_h=3, block_w=4, seed=739, contour=True)
    base.hline(3, 6, 38, rc("white", 6))
    # Cast-iron & brass mast socket collar (x=2..6, y=36..37)
    base.hline(2, 6, 37, rc("steel", 1))
    base.px(3, 37, rc("steel", 4))
    base.px(4, 37, rc("steel", 3))
    base.px(3, 36, rc("yellow", 5))
    base.px(4, 36, rc("yellow", 3))
    base.px(5, 36, rc("yellow", 1))

    # 3) Tall turned timber & iron mast (static lower post y=24..47, upper y=5..23)
    # Thicker turned oak base post (x=3..5, y=26..35)
    for y in range(26, 36):
        if y in (26, 31):
            # Wrought-iron reinforcing bands
            base.px(3, y, rc("steel", 5))
            base.px(4, y, rc("steel", 3))
            base.px(5, y, rc("steel", 0))
        else:
            base.px(3, y, rc("cedar", 5) if y % 3 else rc("wood", 5))
            base.px(4, y, rc("wood", 3))
            base.px(5, y, rc("wood", 0))

    # Upper turned timber shaft (x=3..4, y=5..25)
    for y in range(5, 26):
        if y in (6, 14, 21):
            # Brass hoist rings
            base.px(3, y, rc("yellow", 5))
            base.px(4, y, rc("yellow", 2))
        else:
            base.px(3, y, rc("cedar", 5) if y % 4 != 0 else rc("wood", 5))
            base.px(4, y, rc("wood", 1 if y > 20 else 2))

    # 4) Golden Spear Finial at masthead (x=2..5, y=1..5)
    base.px(3, 1, rc("white", 6))
    base.px(3, 2, rc("yellow", 5))
    base.px(4, 2, rc("yellow", 3))
    base.px(2, 3, rc("yellow", 4))
    base.px(3, 3, rc("yellow", 5))
    base.px(4, 3, rc("yellow", 3))
    base.px(5, 3, rc("yellow", 1))
    base.px(3, 4, rc("yellow", 4))
    base.px(4, 4, rc("yellow", 2))

    # Pictorial Royal Sun-Crown Emblem bitmap (5x7, dx=2..6, ry=4..10) — ZERO text!
    # 1 = bright gold emblem, 2 = inner jewel/accent gold
    crown_sun_emblem = [
        "10101",  # 3-point royal crown tips
        "11111",  # Crown band
        "02120",  # Crown base jewels
        "01210",  # Sunburst upper
        "12221",  # Sunburst core
        "01210",  # Sunburst lower
        "00100",  # Lower ray point
    ]

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / float(n_frames))

        # Traveling wave across fly columns dx = 0..10 (x = 5..15), banner height = 14px
        banner_h = 14
        y_hoist = 7  # Hoist spans y = 7..20; max wave amplitude +/-2 -> strictly y <= 23!

        for dx in range(11):
            x = 5 + dx
            t_fly = dx / 10.0
            # Wave travels left-to-right; hoist is pinned to mast (amp=0 at dx=0)
            wave_arg = phase - dx * 0.62
            amp = 1.95 * (t_fly ** 0.85)
            dy = int(round(math.sin(wave_arg) * amp))
            # Slope determines cloth fold illumination (top-left directional light)
            slope = math.cos(wave_arg) * (0.25 + 0.75 * t_fly)

            if slope > 0.42:
                fold_lv = 2  # Sunlit silk ridge
            elif slope > 0.05:
                fold_lv = 1
            elif slope > -0.38:
                fold_lv = 0  # Mid crimson cloth
            else:
                fold_lv = -1  # Deep fold trough

            # Swallowtail V-notch carved out of fly end (dx = 7..10)
            notch_half = 0
            if dx >= 7:
                notch_half = dx - 6  # 1, 2, 3, 4px half-gap around vertical center

            for ry in range(banner_h):
                # Check swallowtail cutout around center rows (ry = 6..7)
                if notch_half > 0 and (7 - notch_half) <= ry <= (6 + notch_half):
                    continue

                py = y_hoist + ry + dy
                if py < 1 or py >= 24:
                    # Strictly keep y=24..47 untouched & static!
                    continue

                is_top_edge = (ry == 0) or (notch_half > 0 and ry == 7 + notch_half)
                is_bot_edge = (ry == banner_h - 1) or (notch_half > 0 and ry == 6 - notch_half)
                is_fly_tip = (dx == 10) or (dx >= 7 and (ry == 6 - notch_half or ry == 7 + notch_half))

                # Material-native crimson contour & woven gold border trim
                if is_top_edge:
                    c = rc("maple", 1 if fold_lv >= 1 else 0)
                elif is_bot_edge:
                    c = rc("maple", 0)
                elif ry in (1, banner_h - 2) or (is_fly_tip and ry not in (0, banner_h - 1)):
                    # Woven royal gold border trim
                    g_idx = max(2, min(5, 4 + fold_lv - (1 if ry == banner_h - 2 else 0)))
                    c = rc("yellow", g_idx)
                else:
                    # Check woven gold sun-crown heraldry (dx=2..6, ry=3..9)
                    emb_val = "0"
                    if 2 <= dx <= 6 and 3 <= ry <= 9:
                        emb_val = crown_sun_emblem[ry - 3][dx - 2]

                    if emb_val == "1":
                        if fold_lv >= 2:
                            c = rc("white", 6) if ry == 3 else rc("yellow", 5)
                        elif fold_lv == 1:
                            c = rc("yellow", 5)
                        elif fold_lv == 0:
                            c = rc("yellow", 4)
                        else:
                            c = rc("orange", 3)
                    elif emb_val == "2":
                        c = rc("yellow", 5 if fold_lv >= 1 else (3 if fold_lv == 0 else 2))
                    else:
                        # Rich crimson silk body with subtle horizontal weave
                        weave = (dx + ry) % 4 == 0
                        if fold_lv >= 2:
                            c = rc("red", 5 if not weave else 4)
                        elif fold_lv == 1:
                            c = rc("red", 4 if not weave else 3)
                        elif fold_lv == 0:
                            c = rc("red", 3 if ry < 9 else 2)
                        else:
                            c = rc("maple", 2 if ry < 8 else 1)

                cv.px(x, py, c)

        # Hanging golden cord & tassel under hoist (strictly y=21..23 so y>=24 is static!)
        tassel_x = 5 + (1 if math.sin(phase - 0.5) > 0.45 else 0)
        cv.px(5, 21, rc("yellow", 3))
        cv.px(tassel_x, 22, rc("yellow", 5 if tassel_x == 6 else 4))
        cv.px(tassel_x, 23, rc("orange", 3))

        frames.append(cv)

    save_png_kit("bd-v4-flagpole-crimson", frames, rep_frame=2)


# ==============================================================================
# 4. bd-v4-flagpole-azure (1x3 = 16x48px, 12 frames, land, ZERO text)
# ==============================================================================


def build_flagpole_azure() -> None:
    """White-stone plinth, silver-steel mast & royal-azure lily banner (16x48, 12f).

    - Lower post & white-stone plinth (`y=24..47`) remain 100% static across frames.
    - Deep royal-azure banner (`blue[1..5]` / `navy[0..3]`) with gold border trim
      and silver-white stylized fleur-de-lis / lily emblem (`white[4..6]`, ZERO text)
      waving smoothly across 12 frames.
    """
    w, h, n_frames = 16, 48, 12
    base = Canvas(w, h)

    # 1) Grounded contact shadow
    draw_ground_shadow(base, 5.2, 45.0, 5.0, 2.2)

    # 2) Octagonal/stepped White-Marble Plinth (x=1..8, y=38..46 — static)
    fill_ashlar(base, 1, 42, 8, 46, ramp="coolwhite", base=3, course_h=3, block_w=4, seed=743, contour=True)
    base.hline(2, 7, 42, rc("white", 6))
    base.px(1, 42, rc("coolwhite", 1))
    fill_ashlar(base, 2, 38, 7, 41, ramp="coolwhite", base=4, course_h=3, block_w=4, seed=751, contour=True)
    base.hline(3, 6, 38, rc("white", 6))
    # Fluted silver-steel & gold socket collar (x=2..6, y=36..37)
    base.hline(2, 6, 37, rc("steel", 1))
    base.px(3, 37, rc("coolwhite", 5))
    base.px(4, 37, rc("steel", 4))
    base.px(3, 36, rc("yellow", 5))
    base.px(4, 36, rc("yellow", 3))
    base.px(5, 36, rc("steel", 1))

    # 3) Polished Silver-Steel Mast (static lower shaft y=24..47, upper y=5..23)
    for y in range(26, 36):
        if y in (26, 31):
            base.px(3, y, rc("yellow", 5))
            base.px(4, y, rc("yellow", 3))
            base.px(5, y, rc("steel", 0))
        else:
            base.px(3, y, rc("coolwhite", 5) if y % 3 else rc("white", 6))
            base.px(4, y, rc("steel", 4 if y % 2 == 0 else 3))
            base.px(5, y, rc("steel", 0))

    for y in range(5, 26):
        if y in (6, 14, 21):
            base.px(3, y, rc("yellow", 5))
            base.px(4, y, rc("yellow", 2))
        else:
            base.px(3, y, rc("coolwhite", 5) if y % 4 != 0 else rc("white", 6))
            base.px(4, y, rc("steel", 2 if y < 18 else 1))

    # 4) Golden Lily-Halberd Finial at masthead (x=2..5, y=1..5)
    base.px(3, 1, rc("white", 6))
    base.px(3, 2, rc("yellow", 5))
    base.px(2, 2, rc("yellow", 4))
    base.px(4, 2, rc("yellow", 3))
    base.px(2, 3, rc("yellow", 4))
    base.px(3, 3, rc("yellow", 5))
    base.px(4, 3, rc("yellow", 3))
    base.px(5, 3, rc("yellow", 2))
    base.px(3, 4, rc("yellow", 4))
    base.px(4, 4, rc("yellow", 2))

    # Stylized Silver-White Fleur-de-Lis / Lily Emblem (5x8, dx=2..6, ry=3..10) — ZERO text!
    # 1 = silver-white petal, 2 = bright petal spine, 3 = golden clasp band
    lily_emblem = [
        "00200",  # Central spear-petal tip
        "01210",  # Central petal upper
        "10201",  # Side lily petals arching out
        "11211",  # Full 3-petal spread
        "01210",  # Converging petals
        "03330",  # Golden heraldic clasp band
        "10201",  # Flared lower lily roots
        "00100",  # Base tip
    ]

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / float(n_frames))

        banner_h = 14
        y_hoist = 7  # Strictly y <= 23 so y=24..47 never changes

        for dx in range(11):
            x = 5 + dx
            t_fly = dx / 10.0
            wave_arg = phase - dx * 0.60 + 0.4
            amp = 1.95 * (t_fly ** 0.85)
            dy = int(round(math.sin(wave_arg) * amp))
            slope = math.cos(wave_arg) * (0.25 + 0.75 * t_fly)

            if slope > 0.42:
                fold_lv = 2
            elif slope > 0.05:
                fold_lv = 1
            elif slope > -0.38:
                fold_lv = 0
            else:
                fold_lv = -1

            # Pointed double-tongue royal azure cut on fly end (dx = 8..10)
            is_cut = False
            for ry in range(banner_h):
                if dx == 8 and ry in (6, 7):
                    is_cut = True
                elif dx == 9 and (ry in (0, 5, 6, 7, 8, 13)):
                    is_cut = True
                elif dx == 10 and ry not in (2, 3, 10, 11):
                    is_cut = True
                else:
                    is_cut = False
                if is_cut:
                    continue

                py = y_hoist + ry + dy
                if py < 1 or py >= 24:
                    continue

                # Determine top/bottom/fly borders cleanly
                above_empty = (ry == 0) or (dx == 8 and ry == 8) or (dx == 9 and ry in (1, 9)) or (dx == 10 and ry in (2, 10))
                below_empty = (ry == banner_h - 1) or (dx == 8 and ry == 5) or (dx == 9 and ry in (4, 12)) or (dx == 10 and ry in (3, 11))
                fly_trim = (dx == 7 and ry in (6, 7)) or (dx == 8 and ry in (0, 4, 9, 13)) or (dx == 9 and ry in (2, 3, 10, 11)) or dx == 10

                if above_empty:
                    c = rc("navy", 1 if fold_lv >= 1 else 0)
                elif below_empty:
                    c = rc("navy", 0)
                elif ry in (1, banner_h - 2) or fly_trim:
                    g_idx = max(2, min(5, 4 + fold_lv - (1 if ry == banner_h - 2 else 0)))
                    c = rc("yellow", g_idx)
                else:
                    emb_val = "0"
                    if 2 <= dx <= 6 and 3 <= ry <= 10:
                        emb_val = lily_emblem[ry - 3][dx - 2]

                    if emb_val == "2":
                        c = rc("white", 6 if fold_lv >= 0 else 5)
                    elif emb_val == "1":
                        if fold_lv >= 2:
                            c = rc("white", 6)
                        elif fold_lv == 1:
                            c = rc("white", 5)
                        elif fold_lv == 0:
                            c = rc("coolwhite", 4)
                        else:
                            c = rc("coolwhite", 2)
                    elif emb_val == "3":
                        c = rc("yellow", 5 if fold_lv >= 1 else 3)
                    else:
                        weave = (dx + ry) % 4 == 0
                        if fold_lv >= 2:
                            c = rc("blue", 5 if not weave else 4)
                        elif fold_lv == 1:
                            c = rc("blue", 4 if not weave else 3)
                        elif fold_lv == 0:
                            c = rc("blue", 3 if ry < 9 else 2)
                        else:
                            c = rc("navy", 2 if ry < 8 else 1)

                cv.px(x, py, c)

        # Silver & gold cord tassel under hoist (strictly y <= 23)
        tassel_x = 5 + (1 if math.sin(phase - 0.1) > 0.45 else 0)
        cv.px(5, 21, rc("coolwhite", 4))
        cv.px(tassel_x, 22, rc("white", 6 if tassel_x == 6 else 5))
        cv.px(tassel_x, 23, rc("yellow", 4))

        frames.append(cv)

    save_png_kit("bd-v4-flagpole-azure", frames, rep_frame=2)


# ==============================================================================
# 5. bd-v4-waterwheel-mill (3x3 = 48x48px, 8 frames, SHORELINE)
# ==============================================================================


def build_waterwheel_mill() -> None:
    """Shoreline stone mill wall, wooden flume trough & 3/4 oak paddlewheel (48x48, 8f).

    - SHORELINE layout:
      * Top 2 tile rows (`y=0..31`) sit on river-bank masonry (coursed stone mill
        buttress, mossy embankment coping, timber flume chute).
      * Bottom tile row (`y=32..47`) sits IN WATER (submerged wet pier stones,
        ZERO dark land shadow, churning foamy `glass`/`white`/`teal` river splash).
    - 8-spoke / 8-bucket 3/4 foreshortened double-rim oak wheel advances 1/8th
      revolution (`45°`) across 8 frames for a mathematically seamless loop.
    """
    w, h, n_frames = 48, 48, 8
    base = Canvas(w, h)

    # 1) River-bank stone embankment ledge (y=26..31 on land) & submerged pier (y=32..36 in water)
    # Land contact shadow ONLY on y=29..31 (strictly above water row y=32!)
    for y in range(29, 32):
        for x in range(2, 23):
            base.px(x, y, rc("pavement", 1 if y == 31 else 0))

    # Coursed stone mill-house gable / axle buttress on left bank (x=1..17, y=7..31)
    fill_ashlar(base, 1, 9, 16, 31, ramp="stone", base=4, course_h=5, block_w=7, seed=761, contour=True)
    # 3/4 right return face of stone mill wall (x=15..18, y=10..31 — shaded right plane)
    fill_ashlar(base, 15, 10, 18, 31, ramp="stone", base=2, course_h=5, block_w=4, seed=769, contour=True)
    # Sloped 3/4 stone coping cap atop mill wall (x=1..18, y=6..10)
    fill_stone_top(base, 1, 6, 17, 10, ramp="stone", base=5, slab_w=6, slab_h=3, seed=773)
    # Creeping riverside moss on damp lower masonry courses (y=23..30)
    scatter_moss(base, 2, 23, 17, 30, density=4, seed=787)

    # River-bank stone quay coping along shoreline boundary (x=1..24, y=28..31)
    fill_stone_top(base, 1, 28, 22, 31, ramp="flagstone", base=4, slab_w=6, slab_h=3, seed=797)

    # Submerged wet masonry pier base at top of water row (x=2..18, y=32..35)
    for y in range(32, 36):
        for x in range(2 + (y - 32), 19 - (y - 32)):
            if y == 35:
                base.px(x, y, rc("teal", 3) if (x + y) % 2 == 0 else rc("glass", 5))
            elif y == 34:
                base.px(x, y, rc("teal", 2) if x % 3 else rc("tile", 2))
            else:
                base.px(x, y, rc("tile", 2 if x < 11 else 1))

    # Heavy recessed stone archway & cast-iron pillow block on mill wall for main axle
    base.rect(12, 19, 17, 25, rc("stone", 0))
    base.rect(13, 20, 16, 24, rc("steel", 2))
    base.px(13, 20, rc("steel", 5))

    # 2) Elevated Wooden Timber Flume / Aqueduct Trough (x=1..28, y=2..9)
    # Diagonal oak knee-brace struts under flume (anchored into stone wall)
    base.line(8, 15, 14, 9, rc("wood", 1))
    base.line(8, 14, 13, 9, rc("wood", 4))
    base.line(16, 16, 22, 9, rc("darkwood", 1))
    base.line(16, 15, 21, 9, rc("wood", 3))

    # 3/4 flume back rim (y=2..3), interior water bed (y=3..5), front plank wall (y=6..9)
    fill_wood_planks(base, 1, 2, 27, 4, ramp="cedar", base=5, plank_size=6, vertical=False, seed=809, contour=True)
    fill_wood_planks(base, 1, 6, 27, 9, ramp="wood", base=4, plank_size=3, vertical=False, seed=811, contour=True)
    # Wrought-iron U-brackets clamping the wooden flume every 7px
    for bx in (5, 12, 19, 25):
        base.vline(bx, 2, 9, rc("steel", 1))
        base.px(bx, 2, rc("steel", 5))
        base.px(bx, 6, rc("steel", 4))

    # Wheel 3/4 geometry parameters:
    # Back rim centered at (24.0, 23.5), Front rim centered at (29.5, 25.0)
    bx_c, by_c = 24.0, 23.5
    fx_c, fy_c = 29.5, 25.0
    rx_w, ry_w = 12.2, 13.8
    n_paddles = 8

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        phase = f / float(n_frames)
        # 1/8th revolution (45 deg) over 8 frames -> exact seamless loop!
        ang_step = (2.0 * math.pi) / n_paddles
        ang_off = phase * ang_step

        # A) Flowing turquoise water inside the upper wooden flume channel (x=2..27, y=3..5)
        for y in (3, 4, 5):
            for x in range(2, 28):
                flow = ((x - f * 2) % 6)
                if y == 3:
                    cv.px(x, y, rc("teal", 3) if flow > 1 else rc("glass", 5))
                elif y == 4:
                    cv.px(x, y, rc("white", 6) if flow == 0 else (rc("glass", 6) if flow < 3 else rc("teal", 4)))
                else:
                    cv.px(x, y, rc("glass", 5) if flow == 2 else rc("teal", 4))

        # B) Back Wooden Rim & Inner Drum Shroud
        # Back spokes (8 spokes radiating from back hub to back rim)
        for k in range(n_paddles):
            th = k * ang_step + ang_off
            sx1 = int(round(bx_c + (rx_w - 1.5) * math.cos(th)))
            sy1 = int(round(by_c + (ry_w - 1.5) * math.sin(th)))
            cv.line(int(round(bx_c)), int(round(by_c)), sx1, sy1, rc("darkwood", 3 if math.sin(th) < 0 else 2))

        # Back wooden rim ring
        cv.ring_ellipse(bx_c, by_c, rx_w, ry_w, 2.3, rc("darkwood", 3))
        cv.ring_ellipse(bx_c, by_c, rx_w + 0.5, ry_w + 0.5, 1.0, rc("wood", 0))
        # Inner drum shroud ring (keeps buckets solid in 3/4 perspective)
        cv.ring_ellipse((bx_c + fx_c) * 0.5, (by_c + fy_c) * 0.5, rx_w - 2.2, ry_w - 2.2, 2.0, rc("darkwood", 2))

        # Main iron axle shaft connecting stone wall bearing -> back hub -> front hub
        cv.line(15, 22, int(round(fx_c)), int(round(fy_c)), rc("steel", 1))
        cv.line(15, 21, int(round(fx_c)), int(round(fy_c)) - 1, rc("steel", 4))

        # C) 8 Angled 3/4 Oak Paddles / Water Buckets (sorted back-to-front by vertical/depth order)
        paddle_list: list[tuple[float, int, float]] = []
        for k in range(n_paddles):
            th = k * ang_step + ang_off
            # Depth key: upper-left/back first, front-right/bottom last
            depth_key = math.cos(th) * 0.4 + abs(math.sin(th)) * 0.2
            paddle_list.append((depth_key, k, th))
        paddle_list.sort(key=lambda item: item[0])

        for _, k, th in paddle_list:
            ct, st = math.cos(th), math.sin(th)
            # Outer & inner radial anchor points on back and front rims
            b_in_x, b_in_y = bx_c + (rx_w - 2.6) * ct, by_c + (ry_w - 2.6) * st
            b_out_x, b_out_y = bx_c + (rx_w + 0.6) * ct, by_c + (ry_w + 0.6) * st
            f_in_x, f_in_y = fx_c + (rx_w - 2.6) * ct, fy_c + (ry_w - 2.6) * st
            f_out_x, f_out_y = fx_c + (rx_w + 0.6) * ct, fy_c + (ry_w + 0.6) * st

            # Paddle illumination: top-left sunlit, rising left side damp/dark, descending right wet/glistening
            if st < -0.35:
                c_face = rc("cedar", 5) if ct < 0.3 else rc("wood", 5)
                c_lip = rc("cedar", 6)
            elif ct > 0.25:
                c_face = rc("wood", 4 if st < 0.3 else 3)
                c_lip = rc("cedar", 5)
            else:
                c_face = rc("darkwood", 3 if st < 0.2 else 2)
                c_lip = rc("wood", 3)

            cv.poly([
                (b_in_x, b_in_y),
                (b_out_x, b_out_y),
                (f_out_x, f_out_y),
                (f_in_x, f_in_y),
            ], c_face)
            # Crisp outer paddle board edge & dark contour
            cv.line(int(round(b_out_x)), int(round(b_out_y)), int(round(f_out_x)), int(round(f_out_y)), c_lip)
            cv.line(int(round(b_in_x)), int(round(b_in_y)), int(round(f_in_x)), int(round(f_in_y)), rc("wood", 0))

            # Descending right-side buckets (ct > 0.05) carry foaming turquoise water & spill droplets!
            if ct > 0.08 and b_out_y < 38:
                mid_wx = int(round((b_out_x + f_out_x) * 0.5))
                mid_wy = int(round((b_out_y + f_out_y) * 0.5))
                cv.px(mid_wx, mid_wy, rc("white", 6))
                cv.px(mid_wx - 1, mid_wy, rc("glass", 6))
                cv.px(mid_wx + 1, mid_wy + 1, rc("glass", 5))
                # Falling water thread from bucket lip
                drop_len = 2 + ((f + k) % 3)
                for dy_d in range(1, drop_len + 1):
                    if mid_wy + dy_d < 41:
                        cv.px(mid_wx + 1, mid_wy + dy_d, rc("white", 6) if dy_d == 1 else rc("glass", 5))

        # D) Front Wheel 8 Oak Spokes, Segmented Oak Rim & Cast-Iron Hub
        for k in range(n_paddles):
            th = k * ang_step + ang_off
            ct, st = math.cos(th), math.sin(th)
            x0_s = int(round(fx_c + 2.2 * ct))
            y0_s = int(round(fy_c + 2.2 * st))
            x1_s = int(round(fx_c + (rx_w - 2.0) * ct))
            y1_s = int(round(fy_c + (ry_w - 2.0) * st))
            # Thick 2px spoke with directional bevel
            c_sp_hi = rc("cedar", 5) if (ct + st) < 0.2 else rc("wood", 4)
            c_sp_sh = rc("wood", 1) if st > 0.3 else rc("wood", 2)
            cv.line(x0_s, y0_s + 1, x1_s, y1_s + 1, c_sp_sh)
            cv.line(x0_s, y0_s, x1_s, y1_s, c_sp_hi)

        # Front oak rim (`rx_w, ry_w`) with top-left sunlight, felloe joints & iron rivets
        for y in range(int(fy_c - ry_w - 2), int(fy_c + ry_w + 2) + 1):
            for x in range(int(fx_c - rx_w - 2), int(fx_c + rx_w + 2) + 1):
                d_out = ((x - fx_c) / (rx_w + 0.5)) ** 2 + ((y - fy_c) / (ry_w + 0.5)) ** 2
                d_in = ((x - fx_c) / (rx_w - 2.2)) ** 2 + ((y - fy_c) / (ry_w - 2.2)) ** 2
                if d_out <= 1.0 and d_in >= 1.0:
                    ang_r = math.atan2((y - fy_c) / ry_w, (x - fx_c) / rx_w) - ang_off
                    felloe = ((ang_r + 4.0 * math.pi) / ang_step)
                    is_seam = abs(felloe - round(felloe)) < 0.06
                    light = -((x - fx_c) / rx_w) * 0.6 - ((y - fy_c) / ry_w) * 0.7
                    if d_out > 0.85 or d_in < 1.18:
                        # Submerged bottom edge gets wet dark teal/wood contour
                        cv.px(x, y, rc("teal", 1) if y >= 38 else rc("wood", 0))
                    elif is_seam:
                        cv.px(x, y, rc("steel", 4) if light > 0 else rc("wood", 1))
                    elif y >= 37:
                        # Wet darkened oak dipping into river
                        cv.px(x, y, rc("wood", 3 if light > -0.2 else 2))
                    else:
                        if light > 0.35:
                            cv.px(x, y, rc("cedar", 5))
                        elif light > -0.15:
                            cv.px(x, y, rc("wood", 5))
                        elif light > -0.55:
                            cv.px(x, y, rc("wood", 4))
                        else:
                            cv.px(x, y, rc("wood", 2))

        # Cast-iron front hub flange & rotating bolts at (fx_c, fy_c)
        cv.disc(fx_c, fy_c, 3.3, rc("steel", 0))
        cv.disc(fx_c, fy_c, 2.4, rc("steel", 3))
        cv.px(int(fx_c) - 1, int(fy_c) - 1, rc("steel", 6))
        cv.px(int(fx_c), int(fy_c), rc("steel", 1))
        for b_i in range(4):
            b_th = b_i * (math.pi * 0.5) + ang_off
            cv.px(int(round(fx_c + 1.8 * math.cos(b_th))), int(round(fy_c + 1.8 * math.sin(b_th))), rc("coolwhite", 5))

        # E) Overshot Water Cascade pouring from flume mouth (x=26..31, y=4..14) onto upper paddles
        for wy in range(4, 15):
            curve_x = 27 + (0 if wy < 7 else (1 if wy < 10 else 2))
            prog = ((wy - 4) * 0.28 - phase * 2.0) % 1.0
            cv.px(curve_x - 1, wy, rc("glass", 5) if prog > 0.4 else rc("glass", 6))
            cv.px(curve_x, wy, rc("white", 6) if prog < 0.55 else rc("glass", 6))
            cv.px(curve_x + 1, wy, rc("glass", 6) if prog < 0.35 else rc("teal", 4))
            if wy >= 9 and (wy + f) % 3 == 0:
                cv.px(curve_x + 2, wy, rc("white", 6))

        # Splash crown where flume waterfall strikes top of wheel (x=27..32, y=12..15)
        cv.px(29, 13, rc("white", 6))
        cv.px(30, 13, rc("white", 6))
        cv.px(28 - (f % 2), 12, rc("glass", 6))
        cv.px(31 + (f % 2), 12, rc("white", 6))

        # Glistening cascade threads spilling down outer-right arc of wheel into river (y=18..36)
        for wy_r in range(18, 37):
            rel_t = (wy_r - 25.0) / 14.0
            arc_rx = int(round(fx_c + (rx_w + 1.1) * math.sqrt(max(0.08, 1.0 - rel_t * rel_t))))
            bead_r = ((wy_r - 18) * 0.24 - phase * 2.0) % 1.0
            if bead_r < 0.34:
                cv.px(arc_rx, wy_r, rc("white", 6))
            elif bead_r < 0.72:
                cv.px(arc_rx, wy_r, rc("glass", 6 if wy_r < 30 else 5))

        # F) River Water Churn, Foam & Downstream Wake in Bottom Row (y=34..46 — IN WATER!)
        for y in range(35, 47):
            for x in range(8, 46):
                # Elliptical churn zone around wheel immersion (cx_s=29.5, cy_s=40.0)
                d_splash = ((x - 29.5) / 15.5) ** 2 + ((y - 40.2) / 5.5) ** 2
                if d_splash > 1.0:
                    continue
                r_s = math.sqrt(d_splash)
                w_wave = (r_s * 2.6 - phase * 2.0 + (0.15 if x > 30 else 0.0)) % 1.0
                ang_s = math.atan2(y - 40.2, (x - 29.5) * 0.4)
                seg_ok = int(round((ang_s + math.pi) * 3.0 + f * 0.6)) % 3 != 0

                if r_s < 0.38 and y >= 38:
                    # Vigorous whitewater boil right under paddles
                    boil = hash2d(x + f * 3, y, 823) % 4
                    cv.px(x, y, rc("white", 6) if boil < 2 else (rc("glass", 6) if boil == 2 else rc("teal", 4)))
                elif r_s < 0.65 and y >= 37:
                    if w_wave < 0.32 and seg_ok:
                        cv.px(x, y, rc("white", 6) if w_wave < 0.14 else rc("glass", 6))
                    elif cv.get(x, y)[3] == 0:
                        cv.px(x, y, rc("teal", 4) if (x + y + f) % 2 == 0 else rc("glass", 4))
                elif w_wave < 0.20 and seg_ok:
                    # Outer expanding river wake rings (transparent between rings so map water shows through!)
                    cv.px(x, y, rc("glass", 6) if w_wave < 0.08 else rc("teal", 4))

        # Airborne spray droplets kicked up on right side of wheel (x=37..44, y=32..37)
        for sp_i in range(4):
            sp_age = (f + sp_i * 2) % 8
            if sp_age < 5:
                spx = 38 + sp_i * 2 + (sp_age // 2)
                spy = 36 - int(2.5 * math.sin(sp_age * 0.65))
                if 0 <= spx < w and 32 <= spy < h:
                    cv.px(spx, spy, rc("white", 6) if sp_age < 3 else rc("glass", 5))

        frames.append(cv)

    save_png_kit("bd-v4-waterwheel-mill", frames, rep_frame=2)


# ==============================================================================
# 6. bd-v4-boat-bobbing (3x2 = 48x32px, 8 frames, WATER SURFACE — NO land shadow)
# ==============================================================================


def build_boat_bobbing() -> None:
    """3/4 clinker-built wooden rowboat/skiff bobbing on water ripples (48x32, 8f).

    - WATER SURFACE (`surface: "water"`): ZERO dark pavement/ink/stone land shadow!
    - Sculpted clinker lapstrake hull (`wood[0..6]`, `cedar[2..6]`), curved interior
      oak ribs, 2 cross-benches, stowed pair of wooden oars, coiled hemp mooring
      rope (`straw[2..5]`), and warm flickering bow brass lantern (`yellow[3..5]`).
    - Gently rocks/bobs `0..1px` bow-to-stern with animated `teal`/`glass`/`white`
      water-line ripples across 8 frames.
    """
    w, h, n_frames = 48, 32, 8

    # Subtle 8-frame bow vs stern rocking table (0..1px integer bobbing)
    bob_bow_tbl = [0, 0, 1, 1, 1, 0, 0, 0]
    bob_stern_tbl = [1, 0, 0, 0, 0, 1, 1, 1]

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = Canvas(w, h)
        phase = f / float(n_frames)
        b_bow = bob_bow_tbl[f]
        b_stern = bob_stern_tbl[f]

        def hull_dy(x: int) -> int:
            tx = max(0.0, min(1.0, (x - 6.0) / 35.0))
            return int(round(b_bow * (1.0 - tx) + b_stern * tx))

        # 1) Animated Water-Line Ripples & Warm Lantern Reflection (NO dark shadow!)
        for y in range(18, 30):
            for x in range(2, 46):
                d_rip = ((x - 24.5) / 21.5) ** 2 + ((y - 22.8) / 6.2) ** 2
                if d_rip > 1.0 or d_rip < 0.32:
                    continue
                r_rip = math.sqrt(d_rip)
                wave = (r_rip * 2.8 - phase * 2.0) % 1.0
                ang = math.atan2(y - 22.8, (x - 24.5) * 0.35)
                arc_on = int(round((ang + math.pi) * 3.8 + f * 0.5)) % 3 != 0

                if wave < 0.16 and arc_on and y >= 20:
                    cv.px(x, y, rc("white", 6) if (wave < 0.06 and y >= 22) else rc("glass", 6))
                elif 0.16 <= wave < 0.28 and arc_on and y >= 21:
                    cv.px(x, y, rc("teal", 4) if (x + y) % 2 == 0 else rc("glass", 5))

        # Golden lantern shimmer reflected on water ripples beneath bow (x=3..9, y=21..26)
        refl_shift = f % 2
        cv.px(5 + refl_shift, 22 + b_bow, rc("yellow", 4))
        cv.px(6, 23 + b_bow, rc("yellow", 5))
        cv.px(4 + refl_shift, 24 + b_bow, rc("orange", 3))
        cv.px(7 - refl_shift, 25 + b_bow, rc("yellow", 3))

        # 2) Compute 3/4 Skiff Hull Envelope per column x = 5..42
        # Pointed raised stempost bow at left (x=5..12), wide midships (x=15..33),
        # curved transom stern at right (x=37..42)
        y_back_gun: dict[int, int] = {}
        y_front_gun: dict[int, int] = {}
        y_keel: dict[int, int] = {}

        for x in range(5, 43):
            dy = hull_dy(x)
            if x < 13:
                # Curved pointed bow rising up-left
                t = (x - 5.0) / 8.0  # 0 at stem tip -> 1 at fore-quarter
                sheer_lift = int(round((1.0 - t) ** 1.5 * 3.5))
                half_beam = 3.8 * (t ** 0.68)
                cy_mid = 13.0 - sheer_lift * 0.55
                keel_drop = int(round(3.0 + 4.2 * (t ** 0.75)))
            elif x <= 34:
                # Broad curved midships
                t_m = (x - 23.5) / 11.5
                sheer_lift = int(round((t_m * t_m) * 1.0))
                half_beam = 3.9 - 0.5 * (t_m * t_m)
                cy_mid = 13.2 - sheer_lift * 0.3
                keel_drop = int(round(7.2 - 0.8 * (t_m * t_m)))
            else:
                # Narrowing stern quarter to angled wooden transom
                t_s = (x - 34.0) / 8.0  # 0 -> 1 at stern transom
                sheer_lift = int(round(1.0 + t_s * 1.6))
                half_beam = 3.4 * ((1.0 - t_s * 0.58) ** 0.8)
                cy_mid = 12.8 - t_s * 1.1
                keel_drop = int(round(6.4 - t_s * 2.4))

            yb = int(round(cy_mid - half_beam)) + dy
            yf = int(round(cy_mid + half_beam)) + dy
            yk = yf + max(2, keel_drop)
            y_back_gun[x] = yb
            y_front_gun[x] = yf
            y_keel[x] = yk

        # 3) Interior Cavity: Dark Bilge Planks & Subtle Curved Oak Ribs
        rib_xs = {11, 15, 21, 25, 33, 38}
        for x in range(6, 42):
            yb = y_back_gun[x]
            yf = y_front_gun[x]
            # Back gunwale rim (sunlit top-left edge)
            cv.px(x, yb - 1, rc("wood", 0))
            cv.px(x, yb, rc("cedar", 6 if x < 28 else 5))
            if yb + 1 < yf:
                cv.px(x, yb + 1, rc("wood", 3 if x in rib_xs else 2))

            # Interior bilge planks & recessed oak framing ribs
            for y in range(yb + 2, yf):
                if x in rib_xs:
                    cv.px(x, y, rc("darkwood", 3 if y < yb + 4 else 2))
                else:
                    plank = (y - hull_dy(x)) % 2
                    cv.px(x, y, rc("darkwood", 1 if plank == 0 else 2))

        # 4) Two Cross-Benches (Thwarts) spanning interior cavity (x=16..19 & x=27..30)
        for bx0, bx1 in ((16, 19), (27, 30)):
            for x in range(bx0, bx1 + 1):
                yb = y_back_gun[x] + 1
                yf = y_front_gun[x] - 1
                for y in range(yb, yf + 1):
                    if x == bx0:
                        cv.px(x, y, rc("cedar", 6))
                    elif x == bx1:
                        cv.px(x, y, rc("wood", 2))
                    else:
                        cv.px(x, y, rc("cedar", 5 if (x + y) % 2 == 0 else 4))
                # Cast shadow onto bilge floor to the right of bench
                if x == bx1 and x + 1 < 41:
                    for sy in range(yb + 1, yf):
                        cv.px(x + 1, sy, rc("darkwood", 0))

        # 5) Crisp Spiral Coiled Hemp Mooring Rope in Stern (x=34..39, relative to stern bob)
        dy_rope = hull_dy(36)
        rope_pts = [
            (35, 11, 5), (36, 11, 5), (37, 11, 4),
            (34, 12, 5), (35, 12, 2), (36, 12, 5), (37, 12, 3), (38, 12, 4),
            (34, 13, 4), (35, 13, 4), (36, 13, 1), (37, 13, 4), (38, 13, 2),
            (35, 14, 3), (36, 14, 3), (37, 14, 2),
        ]
        for rx_p, ry_p, s_idx in rope_pts:
            if y_back_gun[rx_p] < ry_p + dy_rope < y_front_gun[rx_p]:
                cv.px(rx_p, ry_p + dy_rope, rc("straw", s_idx))

        # 6) Stowed Pair of Wooden Oars resting cleanly across benches (x=11..33)
        for ox in range(11, 34):
            ody = hull_dy(ox)
            # Upper oar: wide sunlit blade at left (x=11..15), slim shaft (x=16..31), grip at 32
            oy1 = 11 + ody + (1 if ox >= 22 else 0)
            if ox <= 15:
                cv.px(ox, oy1, rc("cream", 5) if ox < 14 else rc("cedar", 6))
                cv.px(ox, oy1 + 1, rc("cedar", 5))
                cv.px(ox, oy1 + 2, rc("darkwood", 0))
            elif ox == 20:
                cv.px(ox, oy1, rc("red", 3))  # Leather oarlock wrap
            elif ox <= 32:
                cv.px(ox, oy1, rc("cream", 5) if ox < 25 else rc("cedar", 6))
                if oy1 + 1 < y_front_gun[ox]:
                    cv.px(ox, oy1 + 1, rc("darkwood", 0))

            # Lower oar: grip at left (x=13), slim shaft (x=14..28), wide blade at right (x=29..33)
            oy2 = 14 + ody
            if ox >= 29:
                cv.px(ox, oy2 - 1, rc("cream", 5) if ox < 32 else rc("cedar", 6))
                cv.px(ox, oy2, rc("cedar", 5))
                if oy2 + 1 < y_front_gun[ox]:
                    cv.px(ox, oy2 + 1, rc("darkwood", 0))
            elif ox == 24:
                cv.px(ox, oy2, rc("red", 3))
            elif ox >= 13:
                cv.px(ox, oy2, rc("cream", 5) if ox < 23 else rc("cedar", 6))
                if oy2 + 1 < y_front_gun[ox]:
                    cv.px(ox, oy2 + 1, rc("darkwood", 0))

        # 7) Exterior Clinker-Built Hull Strakes, Front Gunwale, Stempost & Transom
        for x in range(5, 43):
            yf = y_front_gun[x]
            yk = y_keel[x]
            # Front gunwale bright oak rub-rail
            cv.px(x, yf, rc("cedar", 6 if x < 24 else 5))
            cv.px(x, yf + 1, rc("wood", 2 if x < 30 else 1))

            # Overlapping clinker planks from yf+2 down to yk
            hull_h = max(1, yk - (yf + 1))
            for y in range(yf + 2, yk + 1):
                rel_y = y - (yf + 2)
                if y == yk:
                    # Submerged waterline contour (material-native dark wood / wet teal)
                    cv.px(x, y, rc("teal", 1) if (x + f) % 3 == 0 else rc("wood", 0))
                elif y == yk - 1:
                    # Wet darkened lower strake just above water
                    cv.px(x, y, rc("darkwood", 2 if x < 30 else 1))
                else:
                    # 3 clinker strakes with crisp lap-joint shadow & sunlit top edge
                    strake_pos = rel_y % 2
                    light_x = 1 if x < 18 else (0 if x < 34 else -1)
                    if strake_pos == 0:
                        idx = max(2, min(6, 5 + light_x - (rel_y // 3)))
                        cv.px(x, y, rc("wood", idx))
                    else:
                        idx = max(1, min(5, 3 + light_x - (rel_y // 4)))
                        cv.px(x, y, rc("wood", idx))

        # Squared angled wooden transom face at stern (x=41..43)
        dy_st = hull_dy(42)
        for y in range(10 + dy_st, 19 + dy_st):
            cv.px(42, y, rc("wood", 2 if y < 15 + dy_st else 1))
            cv.px(43, y, rc("wood", 0))

        # Raised oak stempost at bow (x=5..7, y=7..14 + b_bow)
        for sy in range(7 + b_bow, 14 + b_bow):
            sx = 5 if sy >= 10 + b_bow else 6
            cv.px(sx, sy, rc("wood", 0))
            cv.px(sx + 1, sy, rc("cedar", 6 if sy < 11 + b_bow else 5))
            cv.px(sx + 2, sy, rc("wood", 3))

        # 8) Waterline Foam Lapping Directly Against the Clinker Hull Bottom
        for x in range(5, 43):
            yk = y_keel[x]
            lap = ((x * 0.32) - phase * 2.0) % 1.0
            if lap < 0.24:
                cv.px(x, yk + 1, rc("white", 6) if lap < 0.10 else rc("glass", 6))
            elif lap < 0.52:
                cv.px(x, yk + 1, rc("teal", 4) if x % 2 == 0 else rc("glass", 5))
        # Crisp bow wave V-crest at left stem (x=3..6)
        cv.px(4 - (f % 2), y_keel[6], rc("white", 6))
        cv.px(3, y_keel[6] + 1, rc("glass", 6))

        # 9) Small Bow Brass Lantern on Iron Swan-Neck Bracket (x=3..7, y=4..10 + b_bow)
        ly = b_bow
        # Iron bracket arching from stempost (6, 8+ly) out-left to (4, 5+ly)
        cv.px(6, 7 + ly, rc("steel", 2))
        cv.px(6, 5 + ly, rc("steel", 4))
        cv.px(5, 4 + ly, rc("steel", 5))
        cv.px(4, 5 + ly, rc("steel", 3))
        # Brass lantern cap, glowing glass cage & brass base (swaying 0..1px on bracket!)
        lx = 4
        cv.hline(lx - 1, lx + 1, 6 + ly, rc("yellow", 3))
        cv.px(lx, 5 + ly, rc("yellow", 5))
        # Flickering warm flame inside lantern cage
        flicker_core = rc("white", 6) if f % 2 == 0 else rc("yellow", 5)
        flicker_side = rc("yellow", 5) if f in (0, 3, 5) else rc("yellow", 4)
        cv.px(lx - 1, 7 + ly, rc("yellow", 2))
        cv.px(lx, 7 + ly, flicker_core)
        cv.px(lx + 1, 7 + ly, flicker_side)
        cv.px(lx - 1, 8 + ly, rc("orange", 3))
        cv.px(lx, 8 + ly, rc("yellow", 5))
        cv.px(lx + 1, 8 + ly, rc("yellow", 3))
        cv.hline(lx - 1, lx + 1, 9 + ly, rc("yellow", 1))
        # Warm lantern glow kissing adjacent bow stempost
        cv.px(6, 8 + ly, rc("orange", 4))
        cv.px(6, 9 + ly, rc("cedar", 6))

        frames.append(cv)

    save_png_kit("bd-v4-boat-bobbing", frames, rep_frame=2)


# ==============================================================================
# 7. bd-v4-sign-tavern-sway (1x2 = 16x32px, 8 frames, land, ZERO text)
# ==============================================================================


def build_sign_tavern_sway() -> None:
    """Grounded stone base, dark-oak post & swaying frothy-mug tavern sign (16x32, 8f).

    - ZERO text/letters/numbers — crisp frothy golden ale mug icon only!
    - Grounded stone plinth & chamfered dark-oak post (`y=1..30`) with static
      wrought-iron scroll bracket (`y=2..8`).
    - Framed wooden signboard (`9x12`px) hangs from two iron chains and sways
      `-1..0..+1`px in the breeze across 8 frames.
    """
    w, h, n_frames = 16, 32, 8
    base = Canvas(w, h)

    # 1) Grounded contact shadow under stone post base
    draw_ground_shadow(base, 4.4, 29.6, 4.2, 1.8)

    # 2) Carved stone plinth at foot of oak post (x=1..6, y=25..30)
    fill_ashlar(base, 1, 25, 6, 30, ramp="stone", base=4, course_h=3, block_w=4, seed=839, contour=True)
    base.hline(2, 5, 25, rc("white", 5))
    base.px(1, 25, rc("stone", 1))
    # Iron post shoe collar at y=24
    base.px(2, 24, rc("steel", 5))
    base.px(3, 24, rc("steel", 3))
    base.px(4, 24, rc("steel", 0))

    # 3) Chamfered Dark-Oak Vertical Post (x=2..4, y=2..23) + Carved Acorn Finial
    for y in range(3, 24):
        if y in (4, 8):
            # Wrought-iron bracket collars around oak post
            base.px(2, y, rc("steel", 5))
            base.px(3, y, rc("steel", 3))
            base.px(4, y, rc("steel", 0))
        else:
            grain = hash2d(3, y, 853) % 3
            base.px(2, y, rc("wood", 5 if grain != 0 else 4))
            base.px(3, y, rc("darkwood", 4 if grain == 1 else 3))
            base.px(4, y, rc("darkwood", 0))

    # Carved oak finial cap at top of post (x=2..4, y=1..2)
    base.px(3, 1, rc("cedar", 6))
    base.px(2, 2, rc("cedar", 5))
    base.px(3, 2, rc("wood", 4))
    base.px(4, 2, rc("darkwood", 1))

    # 4) Static Wrought-Iron Scroll Bracket Arm (x=5..14, y=2..8)
    # Horizontal arm at y=4
    for x in range(5, 14):
        base.px(x, 4, rc("steel", 5 if x < 11 else 4))
        if x in (7, 12):
            # Fixed top chain eyelets under arm
            base.px(x, 5, rc("steel", 3))
    # Upturned spear-scroll finial tip at right end of arm (x=13..15, y=2..4)
    base.px(14, 3, rc("steel", 4))
    base.px(14, 4, rc("steel", 1))
    base.px(13, 2, rc("steel", 5))
    # Upper decorative iron S-curl (x=6..10, y=2..3)
    base.px(6, 3, rc("steel", 2))
    base.px(7, 2, rc("steel", 4))
    base.px(8, 2, rc("steel", 4))
    base.px(9, 3, rc("steel", 2))
    # Lower diagonal iron scroll brace supporting arm (x=5..9, y=5..8)
    base.px(5, 8, rc("steel", 2))
    base.px(5, 7, rc("steel", 4))
    base.px(6, 6, rc("steel", 4))
    base.px(7, 6, rc("steel", 1))
    base.px(8, 5, rc("steel", 3))

    # Helper to draw the 9x12 framed wooden signboard with frothy golden mug icon (ZERO text!)
    def draw_mug_board(cv: Canvas, x0: int, y0: int, sway_dx: int, tilt: int) -> None:
        bw, bh = 9, 12  # Spans x0..x0+8, y0..y0+11

        # Outer framed oak signboard with notched chamfered corners & iron corner studs
        for dy in range(bh):
            # Subtle physical pendulum corner lift (1px at peak swing) only on outer corners
            for dx in range(bw):
                if (dx in (0, bw - 1)) and (dy in (0, bh - 1)):
                    # Chamfered octagonal corners for crisp medieval craft silhouette
                    continue
                px_x = x0 + dx
                px_y = y0 + dy
                is_frame = (
                    dy in (0, bh - 1)
                    or dx in (0, bw - 1)
                    or (dx in (1, bw - 2) and dy in (1, bh - 2))
                )
                if is_frame:
                    if dy == 0:
                        c = rc("cedar", 5 if dx < 6 else 4)
                    elif dy == bh - 1 or dx == bw - 1:
                        c = rc("wood", 0)
                    elif dx == 0:
                        c = rc("cedar", 5 if dy < 8 else 4)
                    else:
                        # Corner iron rivets at (1, 1), (7, 1), (1, 10), (7, 10)
                        c = rc("steel", 5 if (dx == 1 and dy == 1) else 3)
                else:
                    # Dark recessed walnut backboard (dx=1..7, dy=1..10)
                    c = rc("darkwood", 2 if (dx + dy) % 3 == 0 else 1)
                cv.px(px_x, px_y, c)

        # Crisp Pictorial Frothy Golden Ale Mug Icon inside recessed panel (dx=2..7, dy=2..9)
        # ZERO letters, numbers, or symbols!
        glint_hi = rc("white", 6) if sway_dx >= 0 else rc("yellow", 5)

        # Overflowing bubbly white foam head (dy = 2..4, dx = 2..5)
        cv.px(x0 + 3, y0 + 2, rc("white", 6))
        cv.px(x0 + 4, y0 + 2, rc("white", 6))
        cv.px(x0 + 2, y0 + 3, rc("white", 6))
        cv.px(x0 + 3, y0 + 3, rc("white", 6))
        cv.px(x0 + 4, y0 + 3, rc("white", 5))
        cv.px(x0 + 5, y0 + 3, rc("cream", 5))
        # Foam collar + 1px foam drip over left rim (dy = 4)
        cv.px(x0 + 2, y0 + 4, rc("white", 6))
        cv.px(x0 + 3, y0 + 4, rc("white", 5))
        cv.px(x0 + 4, y0 + 4, rc("yellow", 5))
        cv.px(x0 + 5, y0 + 4, rc("yellow", 4))
        cv.px(x0 + 2, y0 + 5, rc("white", 5))  # Cute overflowing foam drip!

        # Golden faceted ale mug barrel (dx = 2..5, dy = 5..8)
        for m_dy in range(5, 9):
            if m_dy > 5:
                cv.px(x0 + 2, m_dy + y0, glint_hi if m_dy in (6, 7) else rc("yellow", 5))
            cv.px(x0 + 3, m_dy + y0, rc("yellow", 5 if m_dy < 8 else 4))
            cv.px(x0 + 4, m_dy + y0, rc("yellow", 4 if m_dy == 5 else 3))
            cv.px(x0 + 5, m_dy + y0, rc("orange", 3))

        # Sturdy mug handle loop on right side (dx = 6..7, dy = 5..8)
        cv.px(x0 + 6, y0 + 5, rc("yellow", 4))
        cv.px(x0 + 7, y0 + 6, rc("yellow", 4))
        cv.px(x0 + 7, y0 + 7, rc("yellow", 3))
        cv.px(x0 + 6, y0 + 8, rc("yellow", 2))

        # Heavy tankard base rim (dx = 2..5, dy = 9)
        cv.px(x0 + 2, y0 + 9, rc("yellow", 4))
        cv.px(x0 + 3, y0 + 9, rc("yellow", 3))
        cv.px(x0 + 4, y0 + 9, rc("yellow", 2))
        cv.px(x0 + 5, y0 + 9, rc("yellow", 1))

        # Subtle top-edge specular shift on peak tilt frames so all 8 frames breathe
        if tilt > 0:
            cv.px(x0 + 2, y0, rc("white", 6))
        elif tilt < 0:
            cv.px(x0 + 5, y0, rc("cedar", 6))

    # 8-frame sway schedule: smooth -1 .. 0 .. +1 pendulum motion with chain lag
    # (sway_dx, chain_mid_shift, tilt_accent)
    sway_schedule = [
        (0, 0, 0),
        (1, 0, 0),
        (1, 1, 1),
        (0, 1, 0),
        (0, 0, 0),
        (-1, 0, 0),
        (-1, -1, -1),
        (0, -1, 0),
    ]

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        sway_dx, chain_mid, tilt = sway_schedule[f]
        board_x0 = 6 + sway_dx  # 5..13 at -1, 6..14 at 0, 7..15 at +1 -> never touches post or clips!
        board_y0 = 9

        # Two dynamic wrought-iron hanging chains from static arm rings (7, 5) & (12, 5)
        for c_top_x, c_bot_rel in ((7, 1), (12, 6)):
            c_bot_x = board_x0 + c_bot_rel
            cv.px(c_top_x, 6, rc("steel", 4))
            cv.px(c_top_x + chain_mid, 7, rc("steel", 5 if c_top_x == 7 else 3))
            cv.px(c_bot_x, 8, rc("steel", 4))

        draw_mug_board(cv, board_x0, board_y0, sway_dx, tilt)
        frames.append(cv)

    save_png_kit("bd-v4-sign-tavern-sway", frames, rep_frame=2)


# ==============================================================================
# Entry Point
# ==============================================================================


def build_all() -> None:
    build_fountain_grand()
    build_wall_spout()
    build_flagpole_crimson()
    build_flagpole_azure()
    build_waterwheel_mill()
    build_boat_bobbing()
    build_sign_tavern_sway()


if __name__ == "__main__":
    build_all()
