#!/usr/bin/env python3
"""Worker W08 — Beodeul OGv2 v6 Carbon Medium 1-Pass Sprite Generator.

Chapter 7 Sacred Sanctuary, Woodland Survey, River Log Bridge, Cursed Crystal & Manor Tea:
1. `bd-v6-goddess-monument-obelisk` (3x4 = 48x64px, 12f, land)
2. `bd-v6-illusion-blossom-altar`   (3x3 = 48x48px, 12f, land, (1,2) step-up)
3. `bd-v6-ancient-script-rubbing-tent` (3x2 = 48x32px, 8f, land)
4. `bd-v6-forest-log-crossing-ew`   (4x2 = 64x32px, 1f, walkable EW log bridge, y=0..15 100% opaque)
5. `bd-v6-corrupt-crystal-thorn`    (2x2 = 32x32px, 12f, land)
6. `bd-v6-tea-balcony-golden-table` (2x2 = 32x32px, 8f, land)
"""
from __future__ import annotations

import math
from pathlib import Path
from PIL import Image

from ogv2_craft_v6 import (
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


def _assert_stationary_cells(
    kit_id: str,
    frames: list[Canvas],
    animated_cells: set[tuple[int, int]],
) -> None:
    """Verify every 16x16 cell outside `animated_cells` is 100% byte-identical across frames."""
    if len(frames) <= 1:
        return
    ref = frames[0]
    gw, gh = ref.w // 16, ref.h // 16
    for cx in range(gw):
        for cy in range(gh):
            if (cx, cy) in animated_cells:
                continue
            x0, y0 = cx * 16, cy * 16
            for f_idx, fr in enumerate(frames[1:], start=1):
                for y in range(y0, y0 + 16):
                    if fr.buf[y][x0 : x0 + 16] != ref.buf[y][x0 : x0 + 16]:
                        raise AssertionError(
                            f"{kit_id}: stationary cell ({cx},{cy}) mutated in frame {f_idx} at y={y}"
                        )


def _draw_fern_tuft(
    cv: Canvas,
    cx: int,
    cy: int,
    flip_x: int = 1,
    seed: int = 11,
) -> None:
    """Crisp 3/4 woodland fern fronds fanning outward from `(cx, cy)`."""
    fronds = [
        (-5 * flip_x, -4, 5),
        (-6 * flip_x, -1, 4),
        (-4 * flip_x, 2, 3),
        (3 * flip_x, -3, 4),
        (4 * flip_x, 0, 3),
    ]
    for dx, dy, steps in fronds:
        for s in range(steps + 1):
            t = s / max(1, steps)
            fx = int(round(cx + dx * t))
            fy = int(round(cy + dy * t + (t * t) * 1.1))
            shade = 5 if (fy < cy and s > 1) else (4 if s > 0 else 2)
            if (hash2d(fx, fy, seed) & 3) == 0:
                shade = max(1, shade - 1)
            cv.px(fx, fy, rc("foliage", shade))
            if 0 < s < steps:
                cv.px(fx, fy + 1, rc("foliage", max(1, shade - 2)))
                if s % 2 == 1:
                    cv.px(fx - flip_x, fy, rc("foliage", min(6, shade + 1)))
    cv.px(cx, cy, rc("foliage", 1))
    cv.px(cx, cy + 1, rc("foliage", 0))


def _draw_white_lily(cv: Canvas, cx: int, cy: int, blue_tint: bool = False) -> None:
    """Sculpt a tiny crisp 3/4 white-lily or sky-blossom flowerhead."""
    if blue_tint:
        cv.px(cx, cy - 1, rc("glass", 6))
        cv.px(cx - 1, cy, rc("glass", 6))
        cv.px(cx + 1, cy, rc("glass", 5))
        cv.px(cx, cy + 1, rc("blue", 4))
        cv.px(cx, cy, rc("white", 6))
    else:
        cv.px(cx, cy - 1, rc("white", 6))
        cv.px(cx - 1, cy, rc("white", 6))
        cv.px(cx + 1, cy, rc("white", 5))
        cv.px(cx, cy + 1, rc("coolwhite", 4))
        cv.px(cx, cy, rc("yellow", 4))


# ==============================================================================
# 1. bd-v6-goddess-monument-obelisk (3x4 = 48x64px, 12 frames, land)
# ==============================================================================


def build_goddess_monument_obelisk() -> list[Canvas]:
    """Towering Ancient Monument of the Goddess Time-Slip Stone Stele (`48x64`, `12f`).

    - Mossy stepped sanctuary foundation & forest ferns (`y=46..61`, 100% static).
    - Colossal tapered pale blue-white stone monolith (`coolwhite[1..5]`, `white[3..6]`,
      `glass[2..5]`) carved with a winged-goddess relief & purely geometric dot-bar rows.
    - 12-frame iridescent sky-blue, rose-pink & golden time-ripple halo strictly inside
      center column cells `(1,1)` and `(1,2)` (`16 <= x <= 31, 16 <= y <= 47`).
    """
    w, h, n_frames = 48, 64, 12
    base = Canvas(w, h)

    # 1. Grounded sanctuary contact shadow
    draw_ground_shadow(base, 24.0, 58.8, 19.5, 3.8, outer=rc("pavement", 1), inner=rc("ink", 0))

    # 2. Lower mossy stepped sanctuary plinth (x=6..41, y=53..60)
    fill_stone_top(base, 6, 53, 37, 55, ramp="coolwhite", base=4, slab_w=7, slab_h=3, seed=101)
    # 3/4 shaded right return on lower plinth top
    for y in range(53, 56):
        for x in range(38, 42):
            base.px(x, y, rc("coolwhite", 2 if x < 41 else 0))
    fill_ashlar(base, 6, 56, 36, 60, ramp="stone", base=4, course_h=3, block_w=7, seed=103)
    # Right shaded riser of lower plinth
    for y in range(56, 61):
        for x in range(37, 42):
            idx = 0 if (x == 41 or y == 60) else (2 if y == 56 else 1)
            base.px(x, y, rc("stone", idx))
    # Front ritual threshold step projection (x=17..30, y=55..61)
    fill_stone_top(base, 17, 55, 30, 57, ramp="white", base=4, slab_w=6, slab_h=3, seed=107)
    fill_ashlar(base, 17, 58, 30, 61, ramp="coolwhite", base=3, course_h=3, block_w=6, seed=109)

    # 3. Upper molded pedestal collar (x=10..37, y=46..53)
    fill_stone_top(base, 10, 46, 33, 48, ramp="white", base=4, slab_w=6, slab_h=3, seed=113)
    for y in range(46, 49):
        for x in range(34, 38):
            base.px(x, y, rc("coolwhite", 2 if x < 37 else 0))
    fill_ashlar(base, 10, 49, 33, 53, ramp="coolwhite", base=3, course_h=3, block_w=6, seed=117)
    for y in range(49, 54):
        for x in range(34, 38):
            base.px(x, y, rc("tile", 1 if (x < 37 and y < 53) else 0))
    # Recessed sanctuary decorative band on pedestal front
    for x in range(13, 31):
        if (x - 13) % 4 != 3:
            base.px(x, 51, rc("glass", 3 if x < 24 else 2))

    # Scatter rich creeping moss and woodland ferns on foundation (y=46..61, static)
    scatter_moss(base, 6, 47, 41, 61, density=4, seed=121, ramp="moss")
    draw_foliage_cluster(base, 9, 55, 4, ramp="foliage", seed=131)
    draw_foliage_cluster(base, 38, 56, 4, ramp="foliage", seed=137)
    _draw_fern_tuft(base, 11, 53, flip_x=1, seed=139)
    _draw_fern_tuft(base, 7, 58, flip_x=1, seed=141)
    _draw_fern_tuft(base, 36, 53, flip_x=-1, seed=143)
    _draw_fern_tuft(base, 40, 58, flip_x=-1, seed=145)
    _draw_white_lily(base, 12, 57, blue_tint=True)
    _draw_white_lily(base, 35, 58, blue_tint=False)

    # 4. Colossal Tapered Pale Blue-White Monolith (y=2..46)
    # Capstone pyramidion (y=2..10): apex at (23, 2), front shoulders (15..30) + 3/4 right side (31..33)
    for y in range(2, 11):
        t = (y - 2) / 8.0
        xl = int(round(23.0 - 8.0 * t))
        xr_front = int(round(23.0 + 7.0 * t))
        xr_side = int(round(23.0 + 10.0 * t))
        for x in range(xl, xr_side + 1):
            if x == xl:
                base.px(x, y, rc("coolwhite", 1 if y > 3 else 2))
            elif x == xr_side:
                base.px(x, y, rc("tile", 0))
            elif x > xr_front:
                # 3/4 receding right pyramidal facet
                base.px(x, y, rc("tile", 2 if x == xr_front + 1 else 1))
            elif x <= 23:
                # Sunlit top-left pyramidal facet
                c = rc("white", 6 if x <= xl + 2 or y <= 4 else 5)
                base.px(x, y, c)
            else:
                # Front-right pyramidal facet
                base.px(x, y, rc("coolwhite", 4 if x < xr_front else 3))

    # Tapered monolith shaft (y=11..46)
    for y in range(11, 47):
        t = (y - 11) / 35.0
        xl = int(round(15.0 - 2.0 * t))        # 15 -> 13
        xr_front = int(round(30.0 + 1.0 * t))  # 30 -> 31
        xr_side = xr_front + 3                 # 3px 3/4 side thickness (33 -> 34)
        is_joint = (y in (19, 28, 37))
        for x in range(xl, xr_side + 1):
            ph = hash2d(x, y, 151)
            if x == xl:
                base.px(x, y, rc("coolwhite", 1))
            elif x == xl + 1:
                base.px(x, y, rc("white", 6 if y < 34 else 5))
            elif x == xl + 2:
                base.px(x, y, rc("coolwhite", 5 if (ph & 3) else 4))
            elif x == xr_front:
                base.px(x, y, rc("coolwhite", 2))
            elif x > xr_front and x < xr_side:
                # 3/4 shaded right monolith thickness
                s_idx = 2 if (x == xr_front + 1 and not is_joint) else 1
                base.px(x, y, rc("coolwhite" if x == xr_front + 1 else "tile", s_idx))
            elif x == xr_side:
                base.px(x, y, rc("tile", 0))
            else:
                # Broad ancient pale blue-white front tablet face
                if is_joint and (ph % 5 != 0):
                    base.px(x, y, rc("coolwhite", 2))
                else:
                    dist_c = abs(x - 23.0)
                    if dist_c < 4.5 and 18 <= y <= 41 and (ph % 3 == 0):
                        base.px(x, y, rc("glass", 6 if y < 28 else 5))
                    else:
                        idx = 4 if (x < 24 and (ph & 7) != 0) else 3
                        if (ph & 15) == 0:
                            idx = min(5, idx + 1)
                        base.px(x, y, rc("coolwhite" if (ph & 3) else "white", idx))

    # Subtle creeping ancient moss on outer monolith edges (outside animated center or static shoulder)
    for mx, my, mi in [
        (15, 13, 3), (16, 14, 4), (30, 14, 2), (31, 15, 3),
        (14, 39, 3), (15, 40, 4), (14, 43, 2), (15, 44, 3),
        (32, 41, 2), (33, 42, 1), (31, 45, 3),
    ]:
        base.px(mx, my, rc("moss", mi))

    # 5. Carved Winged-Goddess Sacred Emblem (x=17..29, y=12..23)
    # Celestial crown halo & solar tear at (23, 14)
    base.ring_ellipse(23.0, 14.0, 3.2, 2.4, 1.1, rc("glass", 4))
    base.px(23, 14, rc("yellow", 5))
    base.px(23, 13, rc("white", 6))
    base.px(22, 14, rc("yellow", 4))
    base.px(24, 14, rc("yellow", 3))
    # Goddess robed silhouette pillar (x=22..24, y=16..23)
    for y in range(16, 24):
        base.px(22, y, rc("white", 6 if y < 21 else 5))
        base.px(23, y, rc("white", 5))
        base.px(24, y, rc("glass", 4))
    base.px(23, 18, rc("yellow", 4))  # sacred heart-star clasp
    # Sweeping symmetrical feathered stone wings (x=17..21 and x=25..29, y=14..21)
    wing_offsets = [
        (1, -1, 6), (2, -2, 6), (3, -2, 5), (4, -3, 6), (5, -3, 5),
        (1, 1, 5), (2, 0, 6), (3, 0, 5), (4, -1, 5), (5, 0, 4),
        (2, 2, 5), (3, 2, 5), (4, 2, 4),
    ]
    for dx, dy, w_hi in wing_offsets:
        wy = 18 + dy
        # Left wing
        base.px(22 - dx, wy, rc("white", w_hi))
        base.px(22 - dx, wy + 1, rc("glass", 3))
        # Right wing
        base.px(24 + dx, wy, rc("white", max(4, w_hi - 1)))
        base.px(24 + dx, wy + 1, rc("tile", 3))

    # 6. Carved Geometric Ancient Scripture Tablet (x=17..29, y=25..44 — ZERO letters!)
    base.frame(17, 25, 29, 44, rc("coolwhite", 2))
    base.hline(18, 28, 25, rc("tile", 3))
    base.vline(17, 25, 44, rc("tile", 3))
    # Purely geometric dot-and-bar rhythmic notches along 6 rows
    glyph_notches: list[tuple[int, int]] = []
    row_patterns = [
        [19, 20, 22, 24, 25, 27],
        [19, 21, 22, 24, 26, 27],
        [19, 20, 23, 25, 26],
        [19, 21, 23, 24, 27],
        [19, 20, 22, 23, 26, 27],
        [20, 22, 24, 25, 27],
    ]
    for r_i, xs in enumerate(row_patterns):
        gy = 27 + r_i * 3
        for gx in xs:
            base.px(gx, gy, rc("tile", 2))
            base.px(gx, gy + 1, rc("white", 5))
            glyph_notches.append((gx, gy))

    # 7. Generate 12 frames with iridescent time-ripple halo STRICTLY in (1,1) & (1,2):
    #    16 <= x <= 31 and 16 <= y <= 47
    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        prog = f / n_frames
        # Two staggered concentric elliptical time-ripples centered at (23.0, 31.5)
        for w_idx in range(2):
            wp = (prog + 0.5 * w_idx) % 1.0
            rx = 1.8 + wp * 6.4   # stays comfortably inside x=16..30
            ry = 2.5 + wp * 13.0  # stays comfortably inside y=16..46
            # Iridescent color shift: sky-blue -> rose-pink -> golden-light
            if wp < 0.36:
                c_ring = rc("glass", 6 if wp < 0.2 else 5)
                c_soft = rc("glass", 5)
            elif wp < 0.70:
                c_ring = rc("pink", 5 if wp < 0.52 else 4)
                c_soft = rc("glass", 6)
            else:
                c_ring = rc("yellow", 5)
                c_soft = rc("pink", 4)

            for y in range(16, 48):
                for x in range(16, 32):
                    d = math.sqrt(((x - 23.0) / rx) ** 2 + ((y - 31.5) / ry) ** 2)
                    if abs(d - 1.0) <= 0.13:
                        # Shimmer sparse segmented arc along the monolith face
                        if (x + y + f + w_idx) % 2 == 0:
                            cv.px(x, y, c_ring)
                        elif wp < 0.65 and (x + 2 * y + f) % 3 == 0:
                            cv.px(x, y, c_soft)

        # Illuminate carved geometric notches as ripples sweep past
        wave_y = 18.0 + prog * 28.0
        for gx, gy in glyph_notches:
            if 16 <= gx <= 31 and 16 <= gy <= 47:
                dy = min(abs(gy - wave_y), abs(gy - (wave_y - 28.0)), abs(gy - (wave_y + 28.0)))
                if dy < 2.4:
                    cv.px(gx, gy, rc("yellow", 5))
                elif dy < 5.0:
                    cv.px(gx, gy, rc("glass", 6) if (gx + f) % 2 == 0 else rc("pink", 5))

        # Central sacred heart-clasp pulse at (23, 18) inside (1,1)
        pulse = math.sin(2.0 * math.pi * prog)
        cv.px(23, 18, rc("white", 6) if pulse > 0.2 else rc("yellow", 5))
        if pulse > 0.45:
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                cv.px(23 + dx, 18 + dy, rc("glass", 6) if dy == 0 else rc("pink", 5))

        # 3 rising iridescent time-motes strictly inside [17..29, 17..46]
        mote_specs = [
            (19, 44, 0.0, rc("glass", 6), rc("white", 6)),
            (27, 43, 0.33, rc("pink", 5), rc("yellow", 5)),
            (23, 45, 0.67, rc("yellow", 5), rc("glass", 6)),
        ]
        for mx0, my0, m_off, mc1, mc2 in mote_specs:
            mp = (prog + m_off) % 1.0
            my = int(round(my0 - mp * 26.0))
            mx = int(round(mx0 + math.sin(2.0 * math.pi * mp + m_off * 6.0) * 1.6))
            mx = max(17, min(30, mx))
            my = max(17, min(46, my))
            cv.px(mx, my, mc2 if mp < 0.5 else mc1)
            if 0.22 <= mp <= 0.45 and 18 <= mx <= 29 and 18 <= my <= 45:
                cv.px(mx, my + 1, mc1)

        frames.append(cv)

    _assert_stationary_cells("bd-v6-goddess-monument-obelisk", frames, {(1, 1), (1, 2)})
    return frames


# ==============================================================================
# 2. bd-v6-illusion-blossom-altar (3x3 = 48x48px, 12 frames, (1,2) step-up)
# ==============================================================================


def build_illusion_blossom_altar() -> list[Canvas]:
    """Ethereal Dream-Illusion White-Lily & Blossom Wedding Sanctuary Arch (`48x48`, `12f`).

    - Delicate white-marble & silver-gold filigree arch draped in cascading white lilies,
      pale-blue blossoms & translucent-feel silk ribbons.
    - Bottom-center `(1,2)` (`x=16..31, y=32..47`) step-up marble threshold.
    - Shimmering dream-light motes & rising white petals strictly inside `(1,1)`
      (`16 <= x <= 31, 16 <= y <= 31`), keeping side columns & top/bottom rows 100% static.
    """
    w, h, n_frames = 48, 48, 12
    base = Canvas(w, h)

    # 1. Ground contact shadows under columns and center ceremonial step
    draw_ground_shadow(base, 8.0, 45.2, 6.8, 2.0, outer=rc("pavement", 1), inner=rc("ink", 0))
    draw_ground_shadow(base, 39.0, 45.2, 6.8, 2.0, outer=rc("pavement", 1), inner=rc("ink", 0))
    base.hline(14, 33, 46, rc("pavement", 1))

    # 2. Step-up ceremonial marble threshold in (1,2) (x=13..34, y=39..45)
    fill_stone_top(base, 13, 39, 34, 43, ramp="white", base=5, slab_w=6, slab_h=3, seed=201)
    # Pale-blue & gold wedding aisle runner inlaid in threshold
    base.rect(15, 41, 32, 42, rc("glass", 6))
    base.hline(15, 32, 40, rc("yellow", 4))
    base.hline(15, 32, 43, rc("yellow", 3))
    for rx in (19, 23, 24, 28):
        base.px(rx, 41, rc("yellow", 5 if rx in (23, 24) else 4))
        base.px(rx, 42, rc("white", 6 if rx in (23, 24) else 5))
    # Front marble riser
    base.hline(13, 34, 44, rc("coolwhite", 3))
    base.hline(13, 34, 45, rc("coolwhite", 0))

    # 3. Left & Right Fluted White-Marble Columns (x=4..12 & x=35..43, y=14..44, static)
    for col_x0 in (4, 35):
        # Molded marble & silver-gold plinth base (y=38..44)
        base.rect(col_x0 - 1, 39, col_x0 + 9, 44, rc("coolwhite", 3))
        base.frame(col_x0 - 1, 39, col_x0 + 9, 44, rc("coolwhite", 0))
        base.hline(col_x0, col_x0 + 8, 38, rc("yellow", 4))
        base.hline(col_x0, col_x0 + 8, 40, rc("white", 6))
        base.hline(col_x0, col_x0 + 8, 42, rc("yellow", 3))

        # Fluted cylindrical marble shaft (x=col_x0+1 .. col_x0+7, y=16..37)
        flute_tones = [
            rc("coolwhite", 0),
            rc("white", 5),
            rc("white", 6),
            rc("coolwhite", 3),
            rc("white", 5),
            rc("coolwhite", 2),
            rc("coolwhite", 0),
        ]
        for y in range(16, 38):
            is_seam = y in (23, 30)
            for dx, fc in enumerate(flute_tones):
                c = rc("coolwhite", 2) if (is_seam and 0 < dx < 6) else fc
                base.px(col_x0 + 1 + dx, y, c)

        # Silver-and-gold filigree Corinthian capital (y=13..15)
        base.rect(col_x0, 13, col_x0 + 8, 15, rc("yellow", 4))
        base.hline(col_x0 - 1, col_x0 + 9, 13, rc("white", 6))
        base.hline(col_x0, col_x0 + 8, 15, rc("yellow", 2))
        for dx in (1, 4, 7):
            base.px(col_x0 + dx, 14, rc("white", 6))
        base.px(col_x0 - 1, 14, rc("coolwhite", 1))
        base.px(col_x0 + 9, 14, rc("coolwhite", 0))

    # 4. Graceful White-Marble & Filigree Sanctuary Arch Crown (y=1..20, static!)
    # Note: Over center x=16..31, arch intrados stays strictly at y <= 15 so (1,1) is clean air!
    for x in range(3, 45):
        nx = (x - 23.5) / 20.5  # -1 .. +1
        y_top = int(round(2.5 + 8.5 * (nx * nx)))
        # Intrados curve: y=13 at center, curving down to y=20 only on outer column shoulders
        if abs(nx) <= 0.40:
            y_bot = int(round(12.5 + 8.0 * (nx * nx)))  # <= 14 for x=16..31
        else:
            y_bot = int(round(13.8 + 11.5 * ((abs(nx) - 0.15) ** 1.6)))
        y_bot = min(20, y_bot)
        is_voussoir_joint = ((x - 3) % 5 == 0)
        for y in range(y_top, y_bot + 1):
            if y == y_top:
                base.px(x, y, rc("coolwhite", 1 if x < 28 else 0))
            elif y <= y_top + 2:
                # Crisp 3/4 white-marble outer arch ring with radial voussoir seams
                if is_voussoir_joint and y == y_top + 2:
                    base.px(x, y, rc("coolwhite", 3))
                else:
                    base.px(x, y, rc("white", 6 if (y == y_top + 1 and x < 31) else 5))
            elif y == y_bot:
                base.px(x, y, rc("coolwhite", 1))
            elif y == y_bot - 1:
                base.px(x, y, rc("white", 5) if (x % 4 != 0) else rc("yellow", 4))
            else:
                # Airy deep-azure spandrel recess with delicate gold-and-pearl tracery
                if y == y_top + 3:
                    base.px(x, y, rc("coolwhite", 3))
                elif (x in (15, 19, 23, 24, 28, 32)) or (y == 9 and 15 <= x <= 32):
                    base.px(x, y, rc("yellow", 4 if y <= 9 else 3))
                else:
                    base.px(x, y, rc("tile", 2 if y < 9 else 3))

    # Central sacred lily finial crest at top apex (x=21..26, y=1..6)
    base.vline(23, 1, 5, rc("yellow", 5))
    base.vline(24, 1, 5, rc("yellow", 4))
    base.hline(21, 26, 3, rc("white", 6))
    base.px(23, 2, rc("white", 6))
    base.px(24, 2, rc("glass", 6))

    # 5. Translucent-feel gossamer silk ribbons (static on arch y<=15 & side columns x<16, x>=32)
    # Upper catenary swags under left/center/right arch (y <= 15)
    for x in range(12, 36):
        if x < 24:
            sy = 12 + int(round(2.2 * math.sin(math.pi * (x - 12) / 12.0)))
        else:
            sy = 12 + int(round(2.2 * math.sin(math.pi * (x - 24) / 12.0)))
        sy = min(15, sy)
        base.px(x, sy - 1, rc("white", 6))
        base.px(x, sy, rc("glass", 6) if x % 2 == 0 else rc("coolwhite", 4))
    # Flowing vertical silk streamers beside both columns (strictly x<=15 and x>=32)
    for y in range(15, 35):
        sway = int(round(math.sin((y - 15) * 0.35)))
        lx = max(2, min(14, 13 + sway))
        rx = max(33, min(45, 34 - sway))
        base.px(lx, y, rc("white", 6 if y < 27 else 5))
        base.px(lx + 1, y, rc("glass", 6 if (y % 2 == 0) else 5))
        base.px(rx, y, rc("white", 6 if y < 27 else 5))
        base.px(rx - 1, y, rc("coolwhite", 4))
        # Outer ribbon tails on far sides of columns
        if y < 30:
            ox_l = 3 - (1 if y > 22 else 0)
            ox_r = 44 + (1 if y > 22 else 0)
            base.px(ox_l, y, rc("glass", 6))
            base.px(ox_r, y, rc("coolwhite", 4))

    # 6. Cascading White Lilies & Pale-Blue Blossom Garlands (strictly outside (1,1)!)
    # Upper shoulder & keystone garlands (y <= 15)
    draw_foliage_cluster(base, 9, 10, 4, ramp="foliage", seed=211)
    draw_foliage_cluster(base, 14, 12, 3, ramp="teal", seed=213)
    draw_foliage_cluster(base, 38, 10, 4, ramp="foliage", seed=215)
    draw_foliage_cluster(base, 33, 12, 3, ramp="teal", seed=217)
    draw_foliage_cluster(base, 23, 9, 3, ramp="teal", seed=219)
    for cx_l, cy_l, is_blue in [
        (7, 9, False), (11, 8, True), (9, 12, False), (13, 11, False), (15, 13, True),
        (19, 9, True), (22, 8, False), (25, 8, False), (28, 9, True), (23, 11, False),
        (32, 13, True), (35, 11, False), (38, 9, False), (40, 11, True), (36, 8, True),
    ]:
        _draw_white_lily(base, cx_l, cy_l, blue_tint=is_blue)
    # Blush rose-bud accents on garland
    for bx, by in [(12, 10), (22, 10), (25, 10), (34, 10)]:
        base.px(bx, by, rc("pink", 5))

    # Column base white-lily & blue-blossom sanctuary beds (x=1..15 & x=32..46, y=40..47)
    for bx_c, s_id in [(7, 223), (12, 227), (35, 229), (40, 233)]:
        draw_foliage_cluster(base, bx_c, 44, 3, ramp="foliage", seed=s_id)
    for lx, ly, lb in [
        (4, 43, False), (8, 42, True), (11, 44, False), (14, 43, True),
        (33, 43, True), (36, 44, False), (39, 42, True), (43, 43, False),
    ]:
        _draw_white_lily(base, lx, ly, blue_tint=lb)

    # 7. 12-Frame Dream-Light Motes & Rising White Petals STRICTLY inside (1,1):
    #    16 <= x <= 31 and 16 <= y <= 31
    frames: list[Canvas] = []
    petal_tracks = [
        (19.0, 0.00, False),
        (23.5, 0.17, True),
        (28.0, 0.33, False),
        (21.0, 0.50, True),
        (26.0, 0.67, False),
        (18.5, 0.83, False),
    ]
    glint_spots = [
        (20, 21, 0),
        (27, 19, 3),
        (23, 25, 6),
        (26, 28, 9),
    ]
    for f in range(n_frames):
        cv = base.clone()
        prog = f / n_frames
        # Rising ethereal white & sky-blue blossom petals
        for px0, p_off, is_sky in petal_tracks:
            pp = (prog + p_off) % 1.0
            py = int(round(30.0 - pp * 12.5))
            px = int(round(px0 + math.sin(2.0 * math.pi * pp + p_off * 9.0) * 1.5))
            px = max(17, min(30, px))
            py = max(17, min(30, py))
            cv.px(px, py, rc("white", 6))
            # Fluttering 2px petal tail rotating gently by phase
            tail_dx = 1 if math.cos(2.0 * math.pi * pp * 2.0) >= 0 else -1
            if 16 <= px + tail_dx <= 31:
                cv.px(px + tail_dx, py, rc("glass", 6) if is_sky else rc("pink", 5))
            if pp < 0.75 and py + 1 <= 31:
                cv.px(px, py + 1, rc("coolwhite", 4))

        # Twinkling dream-light star glints strictly clamped to 17..30
        for gx, gy, g_phase in glint_spots:
            age = (f - g_phase) % n_frames
            if age in (0, 2):
                draw_sparkle(cv, gx, gy, 1, core=rc("white", 6))
            elif age == 1:
                draw_sparkle(
                    cv,
                    gx,
                    gy,
                    2,
                    core=rc("white", 6),
                    arm=rc("yellow", 5) if gx % 2 == 0 else rc("glass", 6),
                )

        frames.append(cv)

    _assert_stationary_cells("bd-v6-illusion-blossom-altar", frames, {(1, 1)})
    return frames


# ==============================================================================
# 3. bd-v6-ancient-script-rubbing-tent (3x2 = 48x32px, 8 frames, land)
# ==============================================================================


def build_ancient_script_rubbing_tent() -> list[Canvas]:
    """Woodland Archaeological Monument-Survey Awning (`48x32`, `8f`).

    - Slanted 3/4 canvas lean-to canopy (`cream`/`straw`), timber poles & guy-ropes.
    - Field survey table unrolled with charcoal stone-rubbing scroll (geometric marks only),
      slate inkstone, brass magnifying glass, and stacked scripture lexicons.
    - Hanging brass field lantern flickering strictly in `(1,0)` (`16 <= x <= 31, 0 <= y <= 15`).
    """
    w, h, n_frames = 48, 32, 8
    base = Canvas(w, h)

    # 1. Grounded contact shadow & woodland base tufts
    draw_ground_shadow(base, 24.0, 27.5, 20.5, 3.0, outer=rc("pavement", 1), inner=rc("ink", 0))
    _draw_fern_tuft(base, 5, 27, flip_x=1, seed=301)
    _draw_fern_tuft(base, 43, 27, flip_x=-1, seed=303)

    # 2. Rear poles & guy-ropes
    base.line(5, 12, 1, 27, rc("straw", 3))
    base.line(42, 12, 46, 27, rc("straw", 3))
    base.vline(1, 26, 28, rc("wood", 2))
    base.vline(46, 26, 28, rc("wood", 2))
    for rx_p in (9, 38):
        base.vline(rx_p, 4, 25, rc("darkwood", 2))
        base.vline(rx_p + 1, 4, 25, rc("wood", 1))

    # 3. Slanted 3/4 Canvas Lean-To Canopy (x=4..43, y=1..13)
    # Wooden ridge pole along top (x=6..41, y=1..2)
    base.hline(6, 41, 1, rc("wood", 1))
    base.hline(6, 41, 2, rc("wood", 4))
    base.px(5, 2, rc("yellow", 4))
    base.px(42, 2, rc("yellow", 3))

    # Sloped 3/4 canvas roof plane (y=3..10, widening from x=6..41 at y=3 to x=4..43 at y=10)
    for y in range(3, 11):
        t = (y - 3) / 7.0
        xl = int(round(6.0 - 2.0 * t))
        xr = int(round(41.0 + 2.0 * t))
        for x in range(xl, xr + 1):
            ph = hash2d(x, y, 311)
            if x == xl or x == xr:
                base.px(x, y, rc("cream", 0))
                continue
            # Stitched canvas panel seams
            is_seam = x in (13, 21, 29, 36)
            if is_seam:
                base.px(x, y, rc("cream", 2))
            elif x == 14 or x == 22 or x == 30 or x == 37:
                base.px(x, y, rc("cream", 6 if y < 8 else 5))
            else:
                # Top-left directional sunlight across canvas slope
                sun = 5 if (x < 26 and y < 7) else (4 if x < 35 else 3)
                if (ph & 7) == 0:
                    sun = min(6, sun + 1)
                elif (ph & 11) == 0:
                    sun = max(2, sun - 1)
                base.px(x, y, rc("cream" if (ph & 3) else "straw", sun))

    # Stitched expedition reinforcement patch & fallen woodland moss flecks on right panel
    base.rect(31, 5, 35, 8, rc("straw", 4))
    base.frame(31, 5, 35, 8, rc("straw", 2))
    base.px(38, 4, rc("moss", 3))
    base.px(39, 5, rc("moss", 4))

    # Scalloped front canvas valance (x=4..43, y=11..13) with scholar crimson trim band
    base.hline(4, 43, 10, rc("brick", 4))
    for x in range(4, 44):
        tab_drop = 13 if ((x // 3) % 2 == 0) else 12
        # Arch slightly around center hanging lantern (x=21..26)
        if 21 <= x <= 26:
            tab_drop = 11
        for y in range(11, tab_drop + 1):
            if y == tab_drop:
                base.px(x, y, rc("cream", 1))
            else:
                base.px(x, y, rc("cream", 4 if x < 28 else 3))
        if tab_drop < 14:
            base.px(x, tab_drop + 1, rc("darkwood", 1))

    # Front timber poles (x=5..6 & x=41..42, y=11..29)
    for px0 in (5, 41):
        for y in range(11, 30):
            base.px(px0, y, rc("wood", 4 if y < 24 else 3))
            base.px(px0 + 1, y, rc("wood", 1))
            if y in (13, 14, 25):
                base.px(px0, y, rc("straw", 4))
        base.px(px0 - 1, 29, rc("wood", 0))

    # 4. Field Survey Trestle Table & Archaeological Props (x=10..40, y=15..29, static)
    # Trestle legs & under-table scroll crate
    for lx in (11, 34):
        base.vline(lx, 23, 29, rc("wood", 3))
        base.vline(lx + 1, 23, 29, rc("darkwood", 1))
    base.hline(12, 34, 26, rc("darkwood", 2))
    # Wooden scroll-tube crate beneath table (x=16..24, y=24..29)
    fill_wood_planks(base, 16, 24, 24, 29, ramp="wood", base=3, plank_size=3, seed=317)
    base.px(18, 23, rc("cream", 5))
    base.px(19, 23, rc("cream", 6))
    base.px(21, 23, rc("straw", 5))

    # Broad 3/4 cedar tabletop (x=10..36, y=16..22) + front apron (y=23)
    fill_wood_planks(base, 10, 16, 36, 22, ramp="cedar", base=4, plank_size=3, seed=323)
    base.hline(10, 36, 23, rc("wood", 2))
    base.hline(10, 36, 24, rc("darkwood", 0))

    # Prop A: Unrolled Charcoal Stone-Rubbing Scroll (x=12..24, y=16..21)
    base.rect(12, 16, 24, 21, rc("cream", 6))
    base.vline(12, 16, 21, rc("cream", 4))  # left scroll roll
    base.vline(24, 16, 21, rc("cream", 3))  # right scroll roll
    # Charcoal rubbing impression block with crisp geometric diamond/dot motif (ZERO letters!)
    base.rect(14, 17, 22, 20, rc("kuro", 2))
    base.px(18, 18, rc("white", 6))
    for rx, ry in [(15, 18), (17, 18), (19, 18), (21, 18), (16, 19), (18, 19), (20, 19)]:
        base.px(rx, ry, rc("coolwhite", 4))
    # Brass paperweights pinning scroll corners
    base.px(13, 17, rc("yellow", 5))
    base.px(23, 20, rc("yellow", 4))

    # Prop B: Slate Inkstone & Brass Magnifying Glass (x=25..30, y=17..21)
    base.rect(25, 17, 27, 19, rc("kuro", 1))
    base.px(26, 18, rc("ink", 0))
    base.px(25, 17, rc("kuro", 4))
    # Magnifying glass (lens at 28..29, 19..20; handle at 30, 21)
    base.rect(28, 19, 29, 20, rc("glass", 6))
    base.px(28, 18, rc("yellow", 4))
    base.px(30, 19, rc("yellow", 4))
    base.px(27, 20, rc("yellow", 3))
    base.px(30, 21, rc("wood", 2))

    # Prop C: Stacked Ancient Scripture Lexicons on table right & side crate (x=31..40)
    # Book stack on table (x=31..35, y=15..20)
    base.rect(31, 19, 35, 20, rc("navy", 3))
    base.hline(32, 34, 19, rc("cream", 5))
    base.rect(31, 17, 35, 18, rc("maple", 3))
    base.hline(32, 34, 17, rc("cream", 6))
    base.rect(32, 15, 35, 16, rc("teal", 3))
    base.px(33, 15, rc("yellow", 4))
    # Side expedition chest with extra lexicon (x=37..40, y=22..28)
    fill_wood_planks(base, 37, 22, 40, 28, ramp="wood", base=3, plank_size=3, seed=331)
    base.px(38, 24, rc("yellow", 4))

    # 5. Hanging Brass Field Lantern in (1,0) (cx=23, y=3..13) — 8-frame flicker!
    frames: list[Canvas] = []
    flicker_levels = [2, 3, 2, 1, 2, 3, 1, 2]  # 1=dimmer, 2=steady, 3=bright flare
    for f in range(n_frames):
        cv = base.clone()
        lv = flicker_levels[f]
        sway_dx = 0 if f in (0, 1, 4, 5) else (1 if f in (2, 3) else -1)
        lx = 23 + sway_dx

        # Suspension hook & chain from ridge pole (strictly y=3..14, x=18..28)
        cv.vline(23, 3, 4, rc("steel", 2))
        cv.px(lx, 5, rc("yellow", 3))
        # Brass lantern hood (y=6..7)
        cv.hline(lx - 2, lx + 2, 7, rc("yellow", 4 if lv >= 2 else 3))
        cv.hline(lx - 1, lx + 1, 6, rc("yellow", 5 if lv == 3 else 4))
        # Lantern glass cage & glowing flame core (y=8..11)
        cv.vline(lx - 2, 8, 11, rc("yellow", 2))
        cv.vline(lx + 2, 8, 11, rc("yellow", 2))
        cv.rect(lx - 1, 8, lx + 1, 11, rc("orange", 4 if lv >= 2 else 3))
        cv.px(lx, 9, rc("white", 6) if lv >= 2 else rc("yellow", 5))
        cv.px(lx, 10, rc("yellow", 5))
        if lv == 3:
            cv.px(lx - 1, 9, rc("yellow", 5))
            cv.px(lx + 1, 10, rc("yellow", 5))
            # Warm golden halo glints on surrounding canvas inside (1,0)
            cv.px(lx - 3, 9, rc("yellow", 4))
            cv.px(lx + 3, 9, rc("yellow", 4))
            cv.hline(19, 27, 11, rc("cream", 6))
        elif lv == 2:
            cv.hline(20, 26, 11, rc("cream", 5))
        # Brass lantern base pan (y=12..13)
        cv.hline(lx - 2, lx + 2, 12, rc("yellow", 3))
        cv.px(lx, 13, rc("wood", 1))

        frames.append(cv)

    _assert_stationary_cells("bd-v6-ancient-script-rubbing-tent", frames, {(1, 0)})
    return frames


# ==============================================================================
# 4. bd-v6-forest-log-crossing-ew (4x2 = 64x32px, 1 frame, WALKABLE EW LOG BRIDGE)
# ==============================================================================


def build_forest_log_crossing_ew() -> list[Canvas]:
    """Walkable East-West Fallen Ancient Forest Tree-Trunk Bridge (`64x32`, `1f`).

    CRITICAL LAYER GEOMETRY:
    - Top row `dy=0` (`x=0..63, y=0..15`): LOWER DECK — 100% OPAQUE (`alpha == 255` on
      all `1,024` pixels), seamless EW from `x=0` to `x=63` with mossy bark rims (`y=0..2`,
      `y=13..15`) and broad adze-flattened heartwood deck (`y=3..12`).
    - Bottom row `dy=1` (`x=0..63, y=16..31`): rounded 3/4 barked underside (`y=16..23`)
      with bracket mushrooms & hanging vines over transparent-gap stream ripples (`y=24..28`).
    """
    w, h = 64, 32
    cv = Canvas(w, h)

    # 1. TOP ROW dy=0 (x=0..63, y=0..15) — 100% OPAQUE WALKABLE LOG DECK
    # Periodic wave helper (seamless mod 64 in x!)
    for y in range(0, 16):
        for x in range(0, 64):
            theta = 2.0 * math.pi * (x / 64.0)
            wave1 = math.sin(theta * 2.0 + 0.6)
            wave2 = math.cos(theta * 5.0 - 0.8)
            ph = hash2d(x % 64, y, 401)
            mh = hash2d((x // 2) % 32, y // 2, 409)

            if y == 0:
                # North outer bark contour & creeping moss edge (100% opaque!)
                if mh % 3 == 0:
                    cv.px(x, y, rc("moss", 1 + (ph % 2)))
                else:
                    cv.px(x, y, rc("darkwood", 1 + (1 if (ph & 3) == 0 else 0)))
            elif y in (1, 2):
                # North mossy bark rim
                moss_thresh = 0.15 if y == 1 else 0.42
                if (mh % 5 in (0, 1)) or (wave2 > moss_thresh and (mh % 3 == 0)):
                    m_idx = (3 if y == 1 else 4) + (1 if (ph & 3) == 0 else 0)
                    cv.px(x, y, rc("moss", min(5, m_idx)))
                else:
                    b_idx = 2 + (1 if (y == 2 and (ph & 3) != 0) else 0)
                    cv.px(x, y, rc("darkwood" if y == 1 else "wood", b_idx))
            elif 3 <= y <= 12:
                # Broad flattened walkable ancient trunk heartwood deck
                grain_y = y + 0.55 * wave1 + 0.25 * math.sin(theta * 3.0 + y * 0.7)
                band = int(math.floor(grain_y * 1.35)) % 4
                # Sunlit north-upper chamfer along y=3..4, warm heartwood mid, shaded south y=11..12
                if y == 3:
                    ramp, idx = "cedar", 4 + (1 if (band != 0 and (ph & 3) != 0) else 0)
                elif y == 4:
                    ramp, idx = "cedar", 4 if band % 2 == 0 else 3
                elif y <= 10:
                    if band == 0:
                        ramp, idx = "wood", 3 + (1 if (ph & 7) == 0 else 0)
                    elif band == 1:
                        ramp, idx = "cedar", 3 + (1 if (ph & 5) == 0 else 0)
                    elif band == 2:
                        ramp, idx = "cedar", 4 if (ph & 3) != 0 else 3
                    else:
                        ramp, idx = "wood", 4 if (ph & 3) != 0 else 3
                else:
                    ramp, idx = "wood", 3 if y == 11 else 2
                    if (ph & 3) == 0:
                        ramp, idx = "cedar", 2 if y == 12 else 3
                cv.px(x, y, rc(ramp, idx))
            elif y in (13, 14):
                # South bark lip & lush moss clusters
                if (mh % 4 == 0) or (wave1 < -0.35 and mh % 3 == 0):
                    m_idx = 3 + (1 if y == 13 else 0) - (1 if (ph & 3) == 0 else 0)
                    cv.px(x, y, rc("moss", m_idx))
                else:
                    cv.px(x, y, rc("wood" if y == 13 else "darkwood", 3 if y == 13 else 2))
            else:
                # y == 15: crisp bark shoulder rim separating walkable top from rounded 3/4 belly
                if mh % 6 == 0:
                    cv.px(x, y, rc("moss", 1))
                else:
                    cv.px(x, y, rc("darkwood", 1 if (ph & 3) else 2))

    # Sculpt 3 natural heartwood growth-ring knots on the flattened deck (still 100% opaque!)
    for kx, ky, kr in [(14, 7, 2.6), (37, 9, 2.3), (53, 6, 2.4)]:
        for dy in range(-2, 3):
            for dx in range(-4, 5):
                d = math.sqrt((dx / kr) ** 2 + (dy / 1.3) ** 2)
                px_x = (kx + dx) % 64
                px_y = ky + dy
                if 3 <= px_y <= 12:
                    if d <= 0.55:
                        cv.px(px_x, px_y, rc("darkwood", 3))
                    elif d <= 1.05:
                        cv.px(px_x, px_y, rc("wood", 3))
                    elif d <= 1.45:
                        cv.px(px_x, px_y, rc("cedar", 4))

    # Extra organic moss cushions creeping slightly onto y=3 and y=12 (all alpha==255)
    for mx0, my0, mw in [(6, 3, 4), (24, 2, 5), (45, 3, 4), (16, 12, 5), (49, 12, 4)]:
        for dx in range(mw):
            x = (mx0 + dx) % 64
            cv.px(x, my0, rc("moss", 3 if dx in (0, mw - 1) else 4))

    # 2. BOTTOM ROW dy=1 (x=0..63, y=16..31) — 3/4 ROUNDED UNDERSIDE & WATER RIPPLES
    for x in range(0, 64):
        theta = 2.0 * math.pi * (x / 64.0)
        # Slightly organic rounded bottom silhouette of giant trunk (y_bot in 22..23)
        y_bot = 23 if math.sin(theta * 2.0 - 0.4) > -0.35 else 22
        for y in range(16, y_bot + 1):
            ph = hash2d(x, y, 431)
            furrow = ((y * 2 + int(round(math.sin(theta * 3.0) * 1.5))) % 3 == 0)
            if y == 16:
                cv.px(x, y, rc("wood", 3 if (ph & 3) else 2))
            elif y <= 18:
                if furrow and (ph % 4 != 0):
                    cv.px(x, y, rc("darkwood", 2))
                else:
                    cv.px(x, y, rc("wood", 2 if y == 17 else 1))
            elif y <= 20:
                cv.px(x, y, rc("darkwood", 2 if not furrow else 1))
            elif y < y_bot:
                cv.px(x, y, rc("darkwood", 1))
            else:
                cv.px(x, y, rc("darkwood", 0))

    # Gnarled bark stub & charming shelf/bracket mushrooms on the 3/4 trunk side
    # Knot stub at x=22..26, y=17..21
    cv.ellipse(24.0, 19.0, 2.4, 1.8, rc("wood", 2))
    cv.px(24, 19, rc("darkwood", 1))
    cv.px(23, 18, rc("cedar", 3))
    # Bracket mushroom clusters at x=9..14 and x=46..52
    for mx, my in [(10, 18), (13, 19), (47, 19), (50, 18)]:
        cv.hline(mx - 1, mx + 1, my, rc("rooftile", 5))
        cv.hline(mx - 1, mx + 1, my + 1, rc("cream", 5))
        cv.px(mx, my - 1, rc("orange", 4))

    # Hanging forest vine tufts dipping down from bark toward stream (y=19..25)
    vine_specs = [(6, 5), (7, 3), (29, 4), (30, 6), (31, 3), (56, 5), (57, 3)]
    for vx, vlen in vine_specs:
        for dy in range(vlen):
            vy = 19 + dy
            shade = 4 if dy == 0 else (3 if dy < vlen - 1 else 2)
            cv.px(vx, vy, rc("foliage", shade))

    # Water contact shadow & sparkling river current ripples (y=24..28) WITH transparent water gaps!
    for x in range(0, 64):
        # Broken dark reflection right below trunk
        if (x % 5) not in (0, 3):
            cv.px_if_empty(x, 24, rc("teal", 1 if x % 2 == 0 else 2))

    # Crisp segmented East-West water ripple streaks surrounded by TRANSPARENT water gaps
    ripple_arcs = [
        (2, 11, 25, "glass", 6),
        (16, 26, 26, "glass", 5),
        (33, 44, 25, "glass", 6),
        (49, 60, 26, "teal", 4),
        (6, 15, 27, "teal", 4),
        (21, 30, 28, "glass", 6),
        (38, 47, 27, "glass", 5),
        (53, 62, 28, "glass", 6),
    ]
    for rx0, rx1, ry, rramp, ridx in ripple_arcs:
        for rx in range(rx0, rx1 + 1):
            if (rx - rx0) % 4 != 3:  # segmented sparkle gaps
                c = rc("white", 6) if (rx == (rx0 + rx1) // 2 and ridx == 6) else rc(rramp, ridx)
                cv.px_if_empty(rx % 64, ry, c)

    # Programmatic guarantee: ALL 1,024 pixels in y=0..15 MUST have alpha == 255,
    # and bottom water zone MUST preserve transparent gaps!
    opaque_top = sum(1 for y in range(16) for x in range(64) if cv.get(x, y)[3] == 255)
    if opaque_top != 1024:
        raise AssertionError(
            f"bd-v6-forest-log-crossing-ew top deck must have 1024 opaque px, got {opaque_top}"
        )
    trans_water = sum(1 for y in range(24, 32) for x in range(64) if cv.get(x, y)[3] == 0)
    if trans_water < 200:
        raise AssertionError(
            f"bd-v6-forest-log-crossing-ew bottom water must retain transparent gaps, got {trans_water}"
        )

    return [cv]


# ==============================================================================
# 5. bd-v6-corrupt-crystal-thorn (2x2 = 32x32px, 12 frames, land)
# ==============================================================================


def _draw_crystal_spire(
    cv: Canvas,
    tip: tuple[int, int],
    left_base: tuple[int, int],
    mid_base: tuple[int, int],
    right_base: tuple[int, int],
    *,
    c_left: Color,
    c_right: Color,
    c_ridge: Color,
    c_edge: Color,
) -> None:
    """Sculpt a razor-sharp 3/4 two-facet obsidian-violet crystal thorn with ridge & contour."""
    cv.poly([tip, left_base, mid_base], c_left)
    cv.poly([tip, mid_base, right_base], c_right)
    cv.line(tip[0], tip[1], left_base[0], left_base[1], c_edge)
    cv.line(tip[0], tip[1], right_base[0], right_base[1], rc("kuro", 0))
    cv.line(tip[0], tip[1], mid_base[0], mid_base[1], c_ridge)
    cv.px(tip[0], tip[1], c_ridge)


def build_corrupt_crystal_thorn() -> list[Canvas]:
    """Cursed Jagged Dark-Violet & Obsidian Mineral Thorn Cluster (`32x32`, `12f`).

    - Erupting from cracked dark slate stone (`y=20..30`, 100% static in `(0,1),(1,1)`).
    - Razor-sharp faceted dark-violet & obsidian mineral spires (`ink[0..2]`, `kuro[0..3]`).
    - Eerie crimson-magenta core veins pulsing across 12 frames strictly in `(0,0),(1,0)` (`y=0..15`).
    """
    w, h, n_frames = 32, 32, 12
    base = Canvas(w, h)

    # 1. Grounded cursed contact shadow & cracked stone rupture crater (y=21..30, static)
    draw_ground_shadow(base, 16.0, 27.5, 13.0, 3.0, outer=rc("pavement", 0), inner=rc("ink", 0))
    # Shattered stone collar slabs erupting outward
    base.poly([(3, 27), (8, 22), (16, 23), (15, 29), (5, 29)], rc("pavement", 2))
    base.poly([(16, 23), (24, 22), (29, 27), (26, 29), (15, 29)], rc("asphalt", 2))
    base.line(3, 27, 8, 22, rc("pavement", 4))
    base.line(8, 22, 15, 24, rc("stone", 3))
    base.line(24, 22, 29, 27, rc("kuro", 0))
    base.hline(5, 26, 29, rc("kuro", 0))
    # Cracked stone fissures with dormant deep-crimson glow (static in lower half)
    for fx, fy, fc in [
        (7, 26, rc("ink", 0)), (8, 27, rc("maple", 1)), (9, 27, rc("maple", 2)),
        (14, 27, rc("maple", 2)), (15, 28, rc("pink", 1)), (16, 27, rc("ink", 0)),
        (22, 26, rc("maple", 1)), (23, 27, rc("ink", 0)),
    ]:
        base.px(fx, fy, fc)

    # 2. Rear & Mid-ground Jagged Dark-Violet Obsidian Crystal Thorns
    # Left-upper secondary spike
    _draw_crystal_spire(
        base,
        tip=(11, 5),
        left_base=(8, 20),
        mid_base=(11, 21),
        right_base=(14, 20),
        c_left=rc("ink", 2),
        c_right=rc("ink", 0),
        c_ridge=rc("kuro", 3),
        c_edge=rc("ink", 1),
    )
    # Left angled fang
    _draw_crystal_spire(
        base,
        tip=(5, 9),
        left_base=(4, 23),
        mid_base=(8, 24),
        right_base=(12, 23),
        c_left=rc("kuro", 3),
        c_right=rc("ink", 1),
        c_ridge=rc("pink", 2),
        c_edge=rc("kuro", 1),
    )
    # Right outer barb
    _draw_crystal_spire(
        base,
        tip=(27, 10),
        left_base=(20, 23),
        mid_base=(24, 24),
        right_base=(27, 24),
        c_left=rc("ink", 2),
        c_right=rc("kuro", 0),
        c_ridge=rc("kuro", 3),
        c_edge=rc("ink", 1),
    )
    # Tall right-leaning crystal spear
    _draw_crystal_spire(
        base,
        tip=(22, 4),
        left_base=(16, 23),
        mid_base=(20, 24),
        right_base=(24, 23),
        c_left=rc("kuro", 2),
        c_right=rc("kuro", 0),
        c_ridge=rc("pink", 2),
        c_edge=rc("ink", 1),
    )
    # Central sovereign obsidian-violet thorn (tallest, tip at (15, 2))
    _draw_crystal_spire(
        base,
        tip=(15, 2),
        left_base=(10, 24),
        mid_base=(15, 25),
        right_base=(19, 24),
        c_left=rc("ink", 2),
        c_right=rc("kuro", 1),
        c_ridge=rc("kuro", 3),
        c_edge=rc("ink", 0),
    )
    # Sunlit top-left obsidian-violet facet catchlights
    base.line(15, 3, 12, 13, rc("kuro", 4))
    base.line(22, 5, 18, 14, rc("kuro", 3))
    base.line(5, 10, 7, 16, rc("kuro", 4))

    # Foreground angled basal crystal teeth strictly in y >= 16 (static anchor richness)
    _draw_crystal_spire(
        base,
        tip=(7, 17),
        left_base=(6, 25),
        mid_base=(10, 26),
        right_base=(12, 25),
        c_left=rc("ink", 2),
        c_right=rc("kuro", 0),
        c_ridge=rc("maple", 2),
        c_edge=rc("kuro", 0),
    )
    _draw_crystal_spire(
        base,
        tip=(16, 16),
        left_base=(13, 25),
        mid_base=(15, 26),
        right_base=(19, 25),
        c_left=rc("ink", 1),
        c_right=rc("ink", 0),
        c_ridge=rc("pink", 2),
        c_edge=rc("kuro", 0),
    )
    _draw_crystal_spire(
        base,
        tip=(24, 17),
        left_base=(19, 25),
        mid_base=(22, 26),
        right_base=(25, 25),
        c_left=rc("kuro", 2),
        c_right=rc("kuro", 0),
        c_ridge=rc("maple", 2),
        c_edge=rc("ink", 0),
    )

    # 3. 12-Frame Eerie Crimson-Magenta Core Veins Pulsing STRICTLY in (0,0),(1,0) (y=0..15)
    vein_pixels = [
        # Main sovereign spire veins (x=12..17, y=4..15)
        (15, 4, 1.0), (15, 5, 1.0), (14, 6, 0.9), (15, 7, 1.0), (16, 8, 0.8),
        (15, 8, 1.0), (14, 9, 1.0), (15, 9, 1.2), (13, 10, 0.8), (15, 10, 1.0),
        (16, 11, 0.9), (14, 11, 1.0), (15, 12, 1.1), (13, 13, 0.9), (15, 13, 1.0),
        (16, 14, 0.9), (14, 14, 1.0), (15, 15, 1.1), (13, 15, 0.8),
        # Right tall spear veins (x=18..22, y=6..15)
        (21, 6, 0.9), (21, 7, 1.0), (20, 8, 1.0), (21, 9, 1.1), (19, 10, 0.9),
        (20, 11, 1.0), (21, 12, 0.9), (19, 12, 1.0), (20, 13, 1.1), (19, 14, 1.0),
        (20, 15, 1.0), (25, 12, 0.8), (24, 13, 0.9), (24, 14, 1.0), (23, 15, 0.9),
        # Left fang & secondary spike veins (x=6..11, y=7..15)
        (11, 7, 0.9), (10, 8, 1.0), (10, 9, 0.9), (6, 11, 0.9), (7, 12, 1.0),
        (7, 13, 1.1), (8, 14, 1.0), (7, 15, 1.0), (9, 15, 0.9),
    ]
    cursed_ramp = [
        rc("maple", 1),
        rc("maple", 2),
        rc("pink", 1),
        rc("maple", 3),
        rc("pink", 2),
        rc("maple", 4),
        rc("pink", 3),
        rc("pink", 4),
    ]

    frames: list[Canvas] = []
    mote_anchors = [(8, 10, 0.0), (18, 7, 0.33), (25, 9, 0.67)]
    for f in range(n_frames):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / n_frames)
        for vx, vy, weight in vein_pixels:
            if not (0 <= vy <= 15):
                continue
            # Upward-surging cursed heartbeat wave
            wave = 0.5 + 0.5 * math.sin(phase - vy * 0.35 + (vx % 3) * 0.2)
            energy = wave * weight
            c_idx = max(0, min(len(cursed_ramp) - 1, int(round(energy * 6.5))))
            cv.px(vx, vy, cursed_ramp[c_idx])

        # Hot crimson-magenta core nexus flash at peak frames (strictly y <= 15)
        surge = 0.5 + 0.5 * math.sin(phase)
        if surge > 0.72:
            cv.px(15, 9, rc("pink", 5))
            cv.px(20, 11, rc("pink", 4))
            cv.px(7, 13, rc("pink", 4))

        # Eerie floating miasma sparks strictly inside y=1..15
        prog = f / n_frames
        for mx0, my0, m_off in mote_anchors:
            mp = (prog + m_off) % 1.0
            my = int(round(my0 - mp * 6.0))
            mx = int(round(mx0 + math.sin(2.0 * math.pi * mp) * 1.0))
            if 1 <= mx <= 30 and 1 <= my <= 15 and mp < 0.82:
                cv.px(mx, my, rc("pink", 4 if mp < 0.35 else 2) if mp < 0.65 else rc("ink", 2))

        frames.append(cv)

    _assert_stationary_cells("bd-v6-corrupt-crystal-thorn", frames, {(0, 0), (1, 0)})
    return frames


# ==============================================================================
# 6. bd-v6-tea-balcony-golden-table (2x2 = 32x32px, 8 frames, land)
# ==============================================================================


def build_tea_balcony_golden_table() -> list[Canvas]:
    """Aristocratic Villa Terrace Tea Table & Draped Fur-Trimmed Noble Coat (`32x32`, `8f`).

    - Carved white-and-gold round tea table (`x=2..18, y=10..29`) with gleaming silver
      teapot & porcelain teacups.
    - High-backed carved wooden chair (`x=18..30, y=4..29`) draped with a fur-trimmed
      burgundy noble coat (`maple`/`brick`/`white`/`cream`).
    - 8-frame delicate fragrant steam wafting strictly in `(0,0)` (`0 <= x <= 15, 0 <= y <= 15`).
    """
    w, h, n_frames = 32, 32, 8
    base = Canvas(w, h)

    # 1. Grounded terrace contact shadows
    draw_ground_shadow(base, 10.2, 27.5, 7.2, 2.3, outer=rc("pavement", 1), inner=rc("ink", 0))
    draw_ground_shadow(base, 23.8, 27.0, 6.0, 2.3, outer=rc("pavement", 1), inner=rc("ink", 0))

    # 2. High-Backed Aristocratic Walnut Chair & Draped Burgundy Noble Coat (x=18..30, y=4..28)
    # Carved chair backrest uprights & arched crest (x=20..28, y=4..17)
    base.vline(20, 5, 18, rc("wood", 4))
    base.vline(21, 5, 18, rc("wood", 2))
    base.vline(27, 5, 18, rc("wood", 3))
    base.vline(28, 5, 18, rc("darkwood", 1))
    base.hline(21, 27, 5, rc("wood", 4))
    base.hline(21, 27, 6, rc("wood", 2))
    # Gilded finial acorns atop chair posts
    base.px(20, 4, rc("yellow", 5))
    base.px(28, 4, rc("yellow", 4))
    # Chair cushioned 3/4 seat (x=18..27, y=17..20) & cabriole legs (y=21..28)
    base.rect(18, 17, 25, 19, rc("cream", 5))
    base.hline(18, 25, 17, rc("cream", 6))
    base.hline(18, 26, 20, rc("wood", 3))
    base.hline(18, 26, 21, rc("darkwood", 1))
    # Chair legs
    base.vline(18, 21, 27, rc("wood", 3))
    base.vline(19, 21, 27, rc("darkwood", 1))
    base.vline(22, 22, 26, rc("darkwood", 2))
    base.vline(27, 21, 28, rc("wood", 2))
    base.vline(28, 21, 28, rc("darkwood", 0))

    # Luxurious Fur-Trimmed Burgundy Noble Coat Draped Over Chair Back & Side (x=20..30, y=6..26)
    # Burgundy wool body cascading from backrest down right side
    coat_pts = [(21, 8), (28, 8), (30, 15), (29, 25), (25, 26), (23, 18), (21, 13)]
    base.poly(coat_pts, rc("maple", 3))
    # Sunlit shoulder & sleeve highlights + deep drapery folds + gold trim hem
    for y in range(9, 25):
        base.px(22 if y < 15 else 24, y, rc("brick", 4))
        base.px(25 if y < 17 else 26, y, rc("maple", 2))
        if y >= 12:
            base.px(28 if y < 20 else 27, y, rc("maple", 1))
            base.px(29 if y < 22 else 28, y, rc("maple", 0))
    # Gold braided trim along coat hem & sleeve cuff
    base.line(25, 25, 28, 24, rc("yellow", 4))
    base.hline(25, 28, 26, rc("maple", 0))
    # Plush white-and-cream winter fur collar (x=20..28, y=6..10) + fur cuff (x=25..27, y=21..22)
    for fx, fy, fc in [
        (21, 6, rc("white", 6)), (22, 6, rc("white", 6)), (23, 6, rc("cream", 6)),
        (24, 6, rc("white", 5)), (25, 6, rc("cream", 5)), (26, 7, rc("white", 5)),
        (20, 7, rc("white", 6)), (21, 7, rc("white", 6)), (22, 7, rc("cream", 6)),
        (23, 7, rc("white", 6)), (24, 7, rc("cream", 5)), (25, 7, rc("coolwhite", 4)),
        (21, 8, rc("cream", 5)), (22, 8, rc("white", 5)), (25, 8, rc("cream", 4)),
        (26, 8, rc("coolwhite", 3)), (27, 8, rc("coolwhite", 2)),
        # Fur sleeve cuff
        (25, 21, rc("white", 6)), (26, 21, rc("cream", 5)), (27, 21, rc("coolwhite", 3)),
    ]:
        base.px(fx, fy, fc)
    # Golden noble cloak clasp & chain on chest fold
    base.px(23, 8, rc("yellow", 5))
    base.px(24, 8, rc("yellow", 4))
    base.px(23, 9, rc("yellow", 3))

    # 3. Carved White-and-Gold Round Tea Table (x=2..17, y=11..29)
    # Central turned white-and-gold pedestal & tripod feet (x=6..14, y=21..29)
    base.vline(9, 21, 27, rc("white", 5))
    base.vline(10, 21, 27, rc("coolwhite", 3))
    base.vline(11, 21, 27, rc("coolwhite", 1))
    base.hline(8, 12, 24, rc("yellow", 4))
    # Tripod feet with gilded tips
    base.line(9, 26, 6, 28, rc("white", 4))
    base.line(11, 26, 14, 28, rc("coolwhite", 2))
    base.px(5, 28, rc("yellow", 4))
    base.px(10, 29, rc("yellow", 4))
    base.px(14, 28, rc("yellow", 3))

    # Scalloped white damask tablecloth skirt with golden border (x=2..17, y=15..22)
    for x in range(2, 18):
        nx = (x - 9.5) / 8.0
        y_hem = int(round(20.5 + 1.4 * (1.0 - nx * nx))) + (1 if x % 3 == 1 else 0)
        for y in range(15, y_hem + 1):
            if x == 2 or x == 17:
                base.px(x, y, rc("coolwhite", 1))
            elif y == y_hem:
                base.px(x, y, rc("yellow", 4 if x < 12 else 3))
            elif y == y_hem - 1:
                base.px(x, y, rc("yellow", 5 if (x % 2 == 0 and x < 11) else 3))
            else:
                fold = 5 if (x < 9 and x % 3 != 0) else (4 if x < 13 else 3)
                base.px(x, y, rc("white" if fold >= 5 else "coolwhite", fold))

    # Round 3/4 white-and-gold tabletop surface (cx=9.5, cy=15.0, rx=7.6, ry=3.8)
    for y in range(11, 19):
        for x in range(2, 18):
            d = ((x - 9.5) / 7.6) ** 2 + ((y - 15.0) / 3.8) ** 2
            if d <= 1.0:
                if d >= 0.78:
                    base.px(x, y, rc("yellow", 4 if y <= 15 else 3))
                elif x + y < 24:
                    base.px(x, y, rc("white", 6))
                else:
                    base.px(x, y, rc("white", 5) if x < 13 else rc("coolwhite", 4))

    # Silver-and-gold domed teapot on left of tabletop (x=4..10, y=9..15, inside (0,0))
    base.hline(6, 9, 15, rc("coolwhite", 2))  # crisp contact shadow on white linen
    base.ellipse(7.5, 12.5, 2.5, 2.2, rc("steel", 5))
    base.vline(5, 11, 13, rc("steel", 3))
    base.vline(9, 11, 13, rc("steel", 2))
    base.px(7, 11, rc("white", 6))
    base.px(6, 12, rc("white", 6))
    base.hline(6, 9, 14, rc("yellow", 3))  # gilded base ring
    base.hline(6, 9, 10, rc("yellow", 4))  # gilded lid rim
    base.px(7, 9, rc("yellow", 5))         # lid finial
    # Curved spout on left (4..5, 11..12) & handle on right (10, 11..13)
    base.px(4, 11, rc("steel", 5))
    base.px(5, 12, rc("steel", 3))
    base.vline(10, 11, 13, rc("steel", 2))

    # Porcelain teacup #1 in (0,0) (x=11..14, y=13..15)
    base.hline(11, 14, 15, rc("coolwhite", 2))
    base.rect(11, 13, 13, 14, rc("white", 6))
    base.px(11, 14, rc("coolwhite", 3))
    base.px(12, 13, rc("maple", 3))  # fragrant black tea surface
    base.px(14, 14, rc("yellow", 4))

    # Porcelain teacup #2 & golden scone plate in (0,1) (x=7..14, y=16..18, static)
    base.hline(7, 10, 17, rc("coolwhite", 3))
    base.rect(8, 16, 9, 16, rc("orange", 4))
    base.px(8, 16, rc("yellow", 5))
    base.px(9, 16, rc("red", 3))
    base.hline(11, 14, 17, rc("white", 5))
    base.px(12, 16, rc("maple", 3))
    base.px(13, 16, rc("white", 6))

    # 4. 8-Frame Delicate Tea Steam Wafting STRICTLY inside (0,0): 0 <= x <= 15, 0 <= y <= 15
    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        prog = f / n_frames
        phase = 2.0 * math.pi * prog

        # Primary steam ribbon rising from teapot spout/lid (x=3..8, y=2..8)
        for step in range(6):
            y = 8 - step
            t = step / 5.0
            sx = int(round(5.3 + math.sin(phase - step * 0.85) * (0.9 + 0.5 * t)))
            sx = max(2, min(14, sx))
            # Gap every few steps so wisps drift upward organically
            if (step + f) % 4 == 3 and step >= 3:
                continue
            tone = rc("white", 6) if step <= 1 else (
                rc("coolwhite", 5) if step <= 3 else rc("coolwhite", 4)
            )
            cv.px(sx, y, tone)

        # Secondary delicate wisp rising above teacup #1 (x=11..14, y=7..11)
        for step in range(4):
            y = 11 - step
            if (step + f + 1) % 3 == 0 and step >= 2:
                continue
            cx_s = int(round(12.2 + math.cos(phase - step * 1.0) * 0.8))
            cx_s = max(10, min(15, cx_s))
            cv.px(cx_s, y, rc("white", 6) if step == 0 else rc("coolwhite", 4))

        frames.append(cv)

    _assert_stationary_cells("bd-v6-tea-balcony-golden-table", frames, {(0, 0)})
    return frames


# ==============================================================================
# Batch Entrypoint & 4x Visual QA Sheet Helper
# ==============================================================================


def build_all() -> dict[str, list[Canvas]]:
    """Build and verify all 6 Worker W08 kits via `save_png_kit`."""
    built: dict[str, list[Canvas]] = {}

    kits_and_builders = [
        ("bd-v6-goddess-monument-obelisk", build_goddess_monument_obelisk, 2),
        ("bd-v6-illusion-blossom-altar", build_illusion_blossom_altar, 2),
        ("bd-v6-ancient-script-rubbing-tent", build_ancient_script_rubbing_tent, 2),
        ("bd-v6-forest-log-crossing-ew", build_forest_log_crossing_ew, 0),
        ("bd-v6-corrupt-crystal-thorn", build_corrupt_crystal_thorn, 2),
        ("bd-v6-tea-balcony-golden-table", build_tea_balcony_golden_table, 2),
    ]
    for kit_id, fn, rep_f in kits_and_builders:
        frames = fn()
        save_png_kit(kit_id, frames, rep_frame=rep_f)
        built[kit_id] = frames

    return built


def _write_qa_sheet(built: dict[str, list[Canvas]], out_path: Path) -> None:
    """Render a 4x NEAREST checkerboard QA sheet showing rep + sample animation frames."""
    scale = 4
    pad = 16
    rows_imgs: list[Image.Image] = []

    for kit_id, frames in built.items():
        n = len(frames)
        sample_idxs = [0] if n == 1 else [0, n // 4, n // 2, (3 * n) // 4]
        fw, fh = frames[0].w * scale, frames[0].h * scale
        row_w = pad + len(sample_idxs) * (fw + pad)
        row_h = fh + pad * 2
        row_im = Image.new("RGBA", (row_w, row_h), (36, 38, 48, 255))

        for i, f_idx in enumerate(sample_idxs):
            ox = pad + i * (fw + pad)
            oy = pad
            # Checkerboard backdrop per sprite cell so alpha=0 vs alpha=255 is unmistakable
            for cy in range(0, fh, 8):
                for cx in range(0, fw, 8):
                    chk = (54, 58, 72, 255) if ((cx // 8 + cy // 8) % 2 == 0) else (42, 45, 58, 255)
                    row_im.paste(chk, (ox + cx, oy + cy, min(ox + fw, ox + cx + 8), min(oy + fh, oy + cy + 8)))
            up = frames[f_idx].to_image().resize((fw, fh), Image.Resampling.NEAREST)
            row_im.alpha_composite(up, (ox, oy))
        rows_imgs.append(row_im)

    sheet_w = max(im.width for im in rows_imgs)
    sheet_h = sum(im.height for im in rows_imgs)
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 30, 38, 255))
    cy = 0
    for im in rows_imgs:
        sheet.paste(im, (0, cy))
        cy += im.height
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path)


if __name__ == "__main__":
    import sys

    built_kits = build_all()
    if "--qa" in sys.argv[1:]:
        _write_qa_sheet(built_kits, Path("/tmp/w08_v6_qa.png"))
