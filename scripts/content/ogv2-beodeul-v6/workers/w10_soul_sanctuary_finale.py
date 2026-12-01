#!/usr/bin/env python3
"""Worker W10 — Chapter 8B Finale Sanctuary & Northern Journey Props (`beodeul-ogv2-v6`).

Produces 6 Carbon Medium 1-Pass kits strictly locked to `fable-city.json`:
1. `bd-v6-soul-dialogue-gazebo`      (4x4 = 64x64px, 12f, walk-in sanctuary center)
2. `bd-v6-eternal-flower-hill-mound` (3x3 = 48x48px, 12f, walk-over flower knoll)
3. `bd-v6-starry-reflection-bridge`  (4x3 = 64x48px, 12f, 100% opaque row-1 lower deck)
4. `bd-v6-royal-banquet-stage`       (4x2 = 64x32px,  8f, royal victory banquet table)
5. `bd-v6-seed-rat-granary`          (2x2 = 32x32px,  8f, raised log seed storehouse)
6. `bd-v6-snow-buried-signpost`      (1x2 = 16x32px,  1f, snow-drifted road signpost)
"""
from __future__ import annotations

import math
from pathlib import Path
from PIL import Image

from ogv2_craft_v6 import (
    Canvas,
    Color,
    PIECES_DIR,
    TRANSPARENT,
    draw_foliage_cluster,
    draw_ground_shadow,
    draw_sparkle,
    hash2d,
    rc,
    save_png_kit,
)


def _assert_static_cells(
    kit_id: str,
    frames: list[Canvas],
    animated_cells: set[tuple[int, int]],
) -> None:
    """Verify every 16x16 cell outside `animated_cells` is byte-identical across frames."""
    if len(frames) <= 1:
        return
    ref = frames[0]
    tw, th = ref.w // 16, ref.h // 16
    for cy in range(th):
        for cx in range(tw):
            if (cx, cy) in animated_cells:
                continue
            x0, y0 = cx * 16, cy * 16
            patch0 = [ref.buf[y][x0 : x0 + 16] for y in range(y0, y0 + 16)]
            for f_idx, cv in enumerate(frames[1:], start=1):
                patch_f = [cv.buf[y][x0 : x0 + 16] for y in range(y0, y0 + 16)]
                if patch_f != patch0:
                    raise AssertionError(
                        f"{kit_id}: stationary cell ({cx},{cy}) changed in frame {f_idx}"
                    )


def _draw_moonflower(
    cv: Canvas,
    cx: int,
    cy: int,
    *,
    large: bool = True,
    sway: int = 0,
    bounds: tuple[int, int, int, int] | None = None,
) -> None:
    """Crisp sky-blue 4-petal moonflower with golden-white heart."""
    def put(px_x: int, px_y: int, col: Color) -> None:
        if bounds is not None:
            bx0, by0, bx1, by1 = bounds
            if not (bx0 <= px_x <= bx1 and by0 <= px_y <= by1):
                return
        cv.px(px_x, px_y, col)

    fx = cx + sway
    if large:
        put(fx, cy + 2, rc("foliage", 1))
        put(fx - 1, cy + 1, rc("blue", 2))
        put(fx + 1, cy + 1, rc("blue", 2))
        put(fx, cy - 1, rc("glass", 6))
        put(fx - 1, cy, rc("glass", 5))
        put(fx + 1, cy, rc("blue", 4))
        put(fx, cy + 1, rc("blue", 3))
        put(fx - 1, cy - 1, rc("blue", 5))
        put(fx + 1, cy - 1, rc("glass", 4))
        put(fx, cy, rc("yellow", 5))
    else:
        put(fx, cy + 1, rc("blue", 3))
        put(fx - 1, cy, rc("glass", 5))
        put(fx + 1, cy, rc("blue", 4))
        put(fx, cy - 1, rc("glass", 6))
        put(fx, cy, rc("white", 6))


def _draw_white_blossom(
    cv: Canvas,
    cx: int,
    cy: int,
    *,
    large: bool = True,
    sway: int = 0,
    bounds: tuple[int, int, int, int] | None = None,
) -> None:
    """Radiant pure-white meadow blossom with warm cream-gold stamen."""
    def put(px_x: int, px_y: int, col: Color) -> None:
        if bounds is not None:
            bx0, by0, bx1, by1 = bounds
            if not (bx0 <= px_x <= bx1 and by0 <= px_y <= by1):
                return
        cv.px(px_x, px_y, col)

    fx = cx + sway
    if large:
        put(fx, cy + 2, rc("foliage", 1))
        put(fx - 1, cy + 1, rc("coolwhite", 2))
        put(fx + 1, cy + 1, rc("coolwhite", 2))
        put(fx, cy - 1, rc("white", 6))
        put(fx - 1, cy, rc("white", 6))
        put(fx + 1, cy, rc("white", 4))
        put(fx, cy + 1, rc("coolwhite", 3))
        put(fx - 1, cy - 1, rc("white", 5))
        put(fx + 1, cy - 1, rc("coolwhite", 4))
        put(fx, cy, rc("cream", 5))
    else:
        put(fx, cy - 1, rc("white", 6))
        put(fx - 1, cy, rc("white", 5))
        put(fx + 1, cy, rc("coolwhite", 3))
        put(fx, cy + 1, rc("coolwhite", 2))
        put(fx, cy, rc("yellow", 4))


# ==============================================================================
# 1. bd-v6-soul-dialogue-gazebo (64x64, 12f)
# ==============================================================================


def _draw_jade_column(
    cv: Canvas,
    x0: int,
    x1: int,
    y_top: int,
    y_bot: int,
    *,
    depth_tier: int = 0,
) -> None:
    """Fluted white-jade column with golden lotus capital & molded torus base.
    `depth_tier`: 0 = foreground sunlit, 1 = mid-outer, 2 = recessed inner-back.
    """
    w = x1 - x0 + 1
    # Shaft (`y_top+2 .. y_bot-2`)
    for y in range(y_top + 2, y_bot - 1):
        drum_joint = (y - y_top) % 8 == 0
        for dx in range(w):
            x = x0 + dx
            if dx == 0:
                c = rc("coolwhite", 1 if depth_tier == 0 else 0)
            elif dx == w - 1:
                c = rc("coolwhite", 0)
            else:
                if depth_tier == 2:
                    tone = 3 if dx == 1 else 2
                    c = rc("coolwhite", tone - (1 if drum_joint else 0))
                elif depth_tier == 1:
                    c = rc("white", 5 if dx == 1 else 3) if not drum_joint else rc("coolwhite", 2)
                else:
                    if dx == 1:
                        c = rc("white", 6 if not drum_joint else 4)
                    elif dx == 2 and w >= 5:
                        c = rc("coolwhite", 3 if not drum_joint else 2)
                    elif dx == 3 and w >= 5:
                        c = rc("white", 5 if not drum_joint else 3)
                    else:
                        c = rc("coolwhite", 2)
            cv.px(x, y, c)

    # Golden Corinthian / lotus capital (`y_top .. y_top+2`)
    cap_l, cap_r = max(0, x0 - 1), min(cv.w - 1, x1 + 1)
    for x in range(cap_l, cap_r + 1):
        rel = (x - cap_l) / max(1, cap_r - cap_l)
        if x in (cap_l, cap_r):
            c_top = rc("yellow", 1)
            c_mid = rc("yellow", 0)
        elif rel < 0.45:
            c_top = rc("yellow", 5 if depth_tier == 0 else 4)
            c_mid = rc("yellow", 4 if depth_tier == 0 else 3)
        else:
            c_top = rc("yellow", 3 if depth_tier < 2 else 2)
            c_mid = rc("yellow", 2 if depth_tier < 2 else 1)
        cv.px(x, y_top, c_top)
        cv.px(x, y_top + 1, c_mid)
    if depth_tier == 0 and w >= 4:
        cv.hline(x0, x1, y_top + 2, rc("yellow", 3))
        cv.px(x0 + 1, y_top, rc("white", 6))

    # Molded golden & white-marble torus base (`y_bot-2 .. y_bot`)
    for x in range(cap_l, cap_r + 1):
        rel = (x - cap_l) / max(1, cap_r - cap_l)
        if x in (cap_l, cap_r):
            cv.px(x, y_bot - 1, rc("yellow", 1))
            cv.px(x, y_bot, rc("coolwhite", 0))
        else:
            cv.px(x, y_bot - 2, rc("yellow", 4 if rel < 0.5 and depth_tier == 0 else 3))
            cv.px(x, y_bot - 1, rc("white", 5 if rel < 0.5 else 3))
            cv.px(x, y_bot, rc("coolwhite", 1 if rel < 0.5 else 0))


def build_soul_dialogue_gazebo() -> list[Canvas]:
    """64x64 12f Northernmost Sanctuary White-Jade Rotunda Gazebo (walk-in center)."""
    base = Canvas(64, 64)

    # 1. Grounded contact shadow beneath the circular marble podium
    draw_ground_shadow(
        base, 31.5, 56.2, 29.8, 6.8, outer=rc("pavement", 1), inner=rc("concrete", 0)
    )

    # 2. Stepped circular white-marble & gold-inlaid sanctuary dais (`y=46..62`)
    cx_d, cy_low, rx_low, ry_low = 31.5, 54.6, 28.4, 7.6
    # Lower circular step riser & rim
    for y in range(47, 63):
        for x in range(2, 62):
            d_top = ((x - cx_d) / rx_low) ** 2 + ((y - cy_low) / ry_low) ** 2
            d_riser = ((x - cx_d) / rx_low) ** 2 + ((y - (cy_low + 1.8)) / ry_low) ** 2
            if d_top <= 1.0:
                ang = math.atan2((y - cy_low) / ry_low, (x - cx_d) / rx_low)
                wedge = int((ang + math.pi) / (math.pi / 10))
                joint = abs(((ang + math.pi) % (math.pi / 10)) - 0.15) < 0.045
                if d_top > 0.90:
                    c = rc("white", 6 if x < 32 else 4)
                elif joint:
                    c = rc("coolwhite", 3)
                else:
                    c = rc("white", 5 if (wedge + x) % 2 == 0 else 4)
                base.px(x, y, c)
            elif y >= 54 and d_riser <= 1.0:
                joint_v = (x - 2) % 6 == 0
                if d_riser > 0.91 or y == 62:
                    c = rc("coolwhite", 0)
                elif joint_v:
                    c = rc("coolwhite", 1)
                else:
                    c = rc("coolwhite", 3 if x < 30 else (2 if x < 44 else 1))
                base.px(x, y, c)

    # Upper circular walkable mosaic floor (`y=46..59`, flush across `x=16..47`)
    cy_up, rx_up, ry_up = 52.5, 24.8, 6.3
    for y in range(46, 60):
        for x in range(6, 58):
            d = ((x - cx_d) / rx_up) ** 2 + ((y - cy_up) / ry_up) ** 2
            if d <= 1.0:
                r_norm = math.sqrt(d)
                ang = math.atan2((y - cy_up) / ry_up, (x - cx_d) / rx_up)
                h = hash2d(x // 3, y // 2, 31)
                if 0.91 <= r_norm <= 1.0:
                    c = rc("coolwhite", 2 if y < 52 else 1)
                elif 0.72 <= r_norm <= 0.81:
                    # Inlaid golden sanctuary ring
                    c = rc("yellow", 4 if (x + y) % 3 != 0 else 3)
                elif r_norm <= 0.24:
                    # Central golden star-lotus medallion
                    c = rc("yellow", 5 if r_norm < 0.11 else 4)
                elif r_norm <= 0.44 and abs(math.sin(ang * 4.0)) < 0.22:
                    c = rc("cream", 4)
                else:
                    # Low-contrast serene white-jade mosaic slabs
                    c = rc("white", 5 if h % 3 != 0 else 6) if x < 36 else rc("coolwhite", 4 if h % 2 == 0 else 5)
                base.px(x, y, c)
            elif y >= 53 and ((x - cx_d) / rx_up) ** 2 + ((y - (cy_up + 1.3)) / ry_up) ** 2 <= 1.0:
                # Upper step riser (interrupted cleanly at front stairs `x=20..43`)
                if not (20 <= x <= 43):
                    base.px(x, y, rc("coolwhite", 1 if x > 32 else 2))

    # Welcoming flush front threshold stairs (`x=20..43, y=56..62`) inside `(1,3),(2,3)`
    for step_i, sy in enumerate((56, 58, 60)):
        sx0 = 20 + step_i
        sx1 = 43 - step_i
        base.hline(sx0, sx1, sy, rc("white", 6 if step_i == 0 else 5))
        base.hline(sx0 + 1, sx1 - 1, sy, rc("white", 6))
        base.px(sx0, sy, rc("yellow", 4))
        base.px(sx1, sy, rc("yellow", 3))
        base.hline(sx0, sx1, sy + 1, rc("coolwhite", 3 if step_i < 2 else 1))
        # Subtle gold carpet-inlay guide marks at step edges
        base.px(sx0 + 2, sy, rc("cream", 4))
        base.px(sx1 - 2, sy, rc("cream", 4))
    base.hline(22, 41, 62, rc("coolwhite", 0))

    # Base moonflower & foliage beds framing the outer plinth (`x<=15` and `x>=48`)
    for cx_f, cy_f, rad in ((8, 57, 4), (13, 59, 3), (55, 57, 4), (50, 59, 3)):
        draw_foliage_cluster(base, cx_f, cy_f, rad, ramp="foliage", seed=cx_f * 7)
    for fx, fy, big in ((6, 56, True), (11, 58, False), (14, 57, False), (57, 56, True), (52, 58, False), (49, 57, False)):
        if (fx + fy) % 2 == 0:
            _draw_moonflower(base, fx, fy, large=big)
        else:
            _draw_white_blossom(base, fx, fy, large=big)

    # 3. Six slender fluted white-jade columns (`x=4..15` and `x=48..59`, 100% static!)
    # Drawn back-to-front along the elliptical rotunda plan so capitals sit cleanly below architrave:
    _draw_jade_column(base, 12, 15, 25, 49, depth_tier=2)   # Back-left
    _draw_jade_column(base, 48, 51, 25, 49, depth_tier=2)   # Back-right
    _draw_jade_column(base, 4, 7, 25, 53, depth_tier=1)     # Outer-left
    _draw_jade_column(base, 56, 59, 25, 53, depth_tier=1)   # Outer-right

    # 4. Airy openwork white-marble & gold celestial dome (`y=1..25`)
    # Starry openwork dome interior + 7 curved white-jade meridian ribs
    dome_cx = 31.5
    for y in range(6, 21):
        t = (20.5 - y) / 15.0  # ~0 at base y=20 -> ~0.97 at y=6
        hw = math.sqrt(max(0.0, 1.0 - t * t)) * 27.0
        xl = int(round(dome_cx - hw))
        xr = int(round(dome_cx + hw))
        for x in range(xl, xr + 1):
            u = (x - dome_cx) / max(1.0, hw)  # -1..1 across dome width
            # Check if on outer shell, horizontal ring (`y=13..14`), or meridian rib
            rib_dist = min(abs(u - r_pos) for r_pos in (-0.72, -0.36, 0.0, 0.36, 0.72))
            is_outer_edge = x in (xl, xr) or (y == 6 and abs(x - dome_cx) <= hw)
            is_outer_rim = abs(u) > 0.88 or y in (6, 7)
            is_lat_ring = y in (13, 14)
            is_rib = rib_dist * hw <= 1.05

            if is_outer_edge:
                c = rc("coolwhite", 1 if x < dome_cx else 0)
            elif is_lat_ring and abs(u - round(u / 0.36) * 0.36) * hw <= 1.2:
                # Golden rib-boss studs along latitude ring
                c = rc("yellow", 5 if x < dome_cx else 3)
            elif is_outer_rim or is_lat_ring or is_rib:
                if x < dome_cx - 4:
                    c = rc("white", 6 if y < 13 else 5)
                elif x < dome_cx + 8:
                    c = rc("white", 4) if (x + y) % 2 == 0 else rc("coolwhite", 4)
                else:
                    c = rc("coolwhite", 3 if is_rib else 2)
            else:
                # Deep celestial openwork vault with starlight constellation
                sh = hash2d(x, y, 97)
                if y == 11 and abs(x - dome_cx) <= 7 and (x % 3 == 0):
                    c = rc("yellow", 4)
                elif sh % 19 == 0:
                    c = rc("yellow", 5)
                elif sh % 23 == 0:
                    c = rc("glass", 6)
                else:
                    c = rc("navy", 2 if y > 15 else 1) if abs(u) < 0.55 else rc("tile", 1)
            base.px(x, y, c)

    # Curved white-marble & gold entablature with raised central sanctuary arch (`y=19..25`)
    for x in range(3, 61):
        # Arch rises smoothly in `x=15..48` up to `y_arch=21` at center so sanctuary interior is tall
        if 15 <= x <= 48:
            au = (x - 31.5) / 16.5
            arch_lift = int(round((1.0 - au * au) * 3.2))
        else:
            arch_lift = 0
        y_top_e = 19 - (1 if 24 <= x <= 39 else 0)
        y_bot_e = 25 - arch_lift
        for y in range(y_top_e, y_bot_e + 1):
            if x in (3, 60) or y == y_bot_e:
                c = rc("coolwhite", 0 if x >= 32 else 1)
            elif y == y_top_e:
                c = rc("coolwhite", 1 if x < 32 else 0)
            elif y == y_top_e + 1:
                c = rc("white", 6 if x < 34 else 4)
            elif y == y_top_e + 2:
                # Golden metope & star frieze
                if x % 4 == 0:
                    c = rc("yellow", 5 if x < 32 else 3)
                elif x % 4 == 1:
                    c = rc("yellow", 3 if x < 32 else 2)
                else:
                    c = rc("coolwhite", 3 if x < 32 else 2)
            elif y == y_bot_e - 1 and 15 <= x <= 48:
                c = rc("yellow", 4 if x < 34 else 3)
            else:
                c = rc("white", 4 if x < 32 else 3)
            base.px(x, y, c)

    # Foreground columns (`x=8..12` and `x=51..55`) drawn after entablature so golden capitals gleam!
    _draw_jade_column(base, 8, 12, 25, 56, depth_tier=0)    # Foreground-left
    _draw_jade_column(base, 51, 55, 25, 56, depth_tier=0)   # Foreground-right

    # Golden winged-star keystone at central arch crown (`x=29..34, y=18..22`)
    base.rect(30, 18, 33, 21, rc("yellow", 4))
    base.frame(29, 18, 34, 21, rc("yellow", 2))
    base.px(31, 19, rc("white", 6))
    base.px(32, 19, rc("yellow", 5))
    base.px(28, 19, rc("yellow", 4))
    base.px(35, 19, rc("yellow", 3))

    # Golden lotus dome spire finial (`x=28..35, y=1..6`)
    base.hline(28, 35, 6, rc("yellow", 2))
    base.hline(29, 34, 5, rc("yellow", 4))
    base.px(30, 5, rc("white", 6))
    base.hline(30, 33, 4, rc("yellow", 3))
    base.hline(30, 33, 3, rc("yellow", 5))
    base.px(29, 3, rc("yellow", 2))
    base.px(34, 3, rc("yellow", 2))
    base.px(31, 2, rc("white", 6))
    base.px(32, 2, rc("yellow", 4))
    base.px(31, 1, rc("yellow", 5))
    base.px(32, 1, rc("yellow", 3))

    # 5. Sky-blue moonflower garlands draped on dome eaves (trailing vines strictly in `x<=15` / `x>=48`)
    for cx_g, cy_g, rad in ((9, 17, 4), (14, 19, 3), (54, 18, 4), (49, 19, 3)):
        draw_foliage_cluster(base, cx_g, cy_g, rad, ramp="foliage", seed=cx_g * 11)
    # Trailing outer column vines (`x<=14` and `x>=49`)
    for vy in range(21, 34):
        vx_l = 6 + int(round(math.sin(vy * 0.55) * 1.3))
        base.px(vx_l, vy, rc("foliage", 2 if vy % 2 else 4))
        base.px(vx_l + 1, vy, rc("foliage", 0))
    for vy in range(21, 32):
        vx_r = 56 + int(round(math.cos(vy * 0.55) * 1.3))
        base.px(vx_r, vy, rc("foliage", 2 if vy % 2 else 3))
        base.px(vx_r + 1, vy, rc("foliage", 0))
    for fx, fy, big in (
        (8, 16, True),
        (13, 18, False),
        (6, 20, False),
        (7, 26, False),
        (54, 17, True),
        (49, 19, False),
        (57, 25, False),
    ):
        _draw_moonflower(base, fx, fy, large=big)
    _draw_white_blossom(base, 11, 16, large=False)
    _draw_white_blossom(base, 52, 16, large=False)

    # 6. 12-frame rising golden & sky-azure soul-light wisps inside `(1,1),(2,1),(1,2),(2,2)`
    # Bounds strictly clamped to `18 <= x <= 45, 24 <= y <= 47`!
    n_frames = 12
    frames: list[Canvas] = []
    sanctuary_bounds = (18, 24, 45, 47)

    def put_s(cv: Canvas, px_x: int, px_y: int, col: Color) -> None:
        if 18 <= px_x <= 45 and 24 <= px_y <= 47:
            cv.px(px_x, px_y, col)

    for f in range(n_frames):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / n_frames)

        # Subtle pulsing golden-azure resonance along the back floor rim (`y=46..47`)
        pulse = 0.5 + 0.5 * math.sin(phase * 2.0)
        for rx in range(26, 38):
            if (rx + f) % 3 == 0:
                put_s(cv, rx, 47, rc("yellow", 5 if pulse > 0.5 else 4))
            elif (rx + f) % 4 == 0:
                put_s(cv, rx, 46, rc("glass", 6 if pulse <= 0.5 else 5))

        # Two communing soul-wisp ribbons (Golden-Amber & Sky-Azure) rising face-to-face
        for m_idx in range(4):
            prog_gold = ((f / n_frames) + m_idx * 0.25) % 1.0
            yg = int(round(45.0 - prog_gold * 19.0))
            xg = int(round(27.0 + math.sin(prog_gold * math.pi * 1.8) * 2.8 + prog_gold * 3.2))
            if prog_gold < 0.90:
                put_s(cv, xg, yg, rc("white", 6) if prog_gold < 0.65 else rc("yellow", 5))
                put_s(cv, xg, yg + 1, rc("yellow", 4))
                if prog_gold < 0.68:
                    put_s(cv, xg - 1, yg, rc("yellow", 4))
                    put_s(cv, xg + 1, yg, rc("cream", 5))

            prog_azure = ((f / n_frames) + m_idx * 0.25 + 0.125) % 1.0
            ya = int(round(45.0 - prog_azure * 19.0))
            xa = int(round(36.0 - math.sin(prog_azure * math.pi * 1.8) * 2.8 - prog_azure * 3.2))
            if prog_azure < 0.90:
                put_s(cv, xa, ya, rc("white", 6) if prog_azure < 0.65 else rc("glass", 6))
                put_s(cv, xa, ya + 1, rc("glass", 5))
                if prog_azure < 0.68:
                    put_s(cv, xa + 1, ya, rc("glass", 5))
                    put_s(cv, xa - 1, ya, rc("blue", 4))

        # Central soul-communion star glint where the two streams cross (`x=30..33, y=32..36`)
        star_str = [1, 2, 3, 2, 1, 0, 1, 2, 2, 1, 0, 1][f]
        sx_c = 31 + (1 if f in (2, 3, 4) else 0)
        sy_c = 34 - (1 if f >= 6 else 0)
        if star_str > 0:
            arm_c = rc("yellow", 5) if f < 6 else rc("glass", 6)
            put_s(cv, sx_c, sy_c, rc("white", 6))
            if star_str >= 2:
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    put_s(cv, sx_c + dx, sy_c + dy, arm_c)
            if star_str >= 3:
                for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
                    put_s(cv, sx_c + dx, sy_c + dy, rc("glass", 5))

        # Ambient outer sanctuary memory motes inside `x=20..43, y=26..44`
        mote_anchors = ((21, 41, 0), (42, 40, 3), (22, 31, 6), (41, 30, 9))
        for mx0, my0, m_off in mote_anchors:
            mp = ((f + m_off) % n_frames) / n_frames
            my = my0 - int(round(mp * 5.0))
            mx = mx0 + (1 if 0.25 <= mp < 0.75 else 0)
            if mp < 0.75:
                col_m = rc("glass", 6) if (m_off % 2 == 0) else rc("yellow", 5)
                put_s(cv, mx, my, col_m if mp < 0.45 else rc("blue", 4))
        _ = sanctuary_bounds
        frames.append(cv)

    _assert_static_cells(
        "bd-v6-soul-dialogue-gazebo",
        frames,
        {(1, 1), (2, 1), (1, 2), (2, 2)},
    )
    return frames


# ==============================================================================
# 2. bd-v6-eternal-flower-hill-mound (48x48, 12f)
# ==============================================================================


def build_eternal_flower_hill_mound() -> list[Canvas]:
    """48x48 12f Walk-Over Sky-Moonflower & White-Blossom Meadow Knoll (only `(1,1)` animates)."""
    base = Canvas(48, 48)

    # 1. Multi-lobed scalloped meadow knoll silhouette (zero oval lollipop!)
    lobes: list[tuple[float, float, float, float]] = [
        (23.5, 24.5, 17.5, 15.5),
        (14.0, 17.0, 9.5, 8.5),
        (24.0, 13.0, 10.5, 8.0),
        (33.5, 17.5, 9.5, 8.5),
        (10.5, 25.5, 8.5, 8.0),
        (37.0, 26.0, 8.5, 8.0),
        (13.5, 34.0, 9.5, 7.8),
        (24.0, 36.0, 11.0, 7.8),
        (34.5, 33.5, 9.5, 7.8),
        (18.5, 11.5, 6.5, 5.5),
        (30.0, 12.0, 6.5, 5.5),
        (8.5, 30.5, 5.8, 5.2),
        (39.0, 30.5, 5.8, 5.2),
        (18.5, 39.0, 6.8, 4.8),
        (29.5, 39.0, 6.8, 4.8),
    ]

    inside: set[tuple[int, int]] = set()
    for y in range(2, 46):
        for x in range(2, 46):
            for lx, ly, rx, ry in lobes:
                if ((x - lx) / rx) ** 2 + ((y - ly) / ry) ** 2 <= 1.0:
                    inside.add((x, y))
                    break

    # Soft down-right ground shadow tucked under scalloped grass skirt
    for x, y in list(inside):
        if y >= 30:
            if (x + 1, y + 1) not in inside:
                base.px(x + 1, y + 1, rc("pavement", 1))
            if (x, y + 1) not in inside and (x + y) % 2 == 0:
                base.px(x, y + 1, rc("foliage", 0))

    # Sculpt 3/4 mounded grass & clover weave (`lawn[1..5]`, `foliage[0..6]`, `moss[3..4]`)
    for x, y in inside:
        is_edge = any((x + dx, y + dy) not in inside for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            sun_edge = (x - 23.5) * 0.6 + (y - 24.5) * 0.8 < -2.0
            base.px(x, y, rc("lawn", 1) if sun_edge else rc("foliage", 0))
            continue

        # 3/4 mound illumination: sunlit upper-left dome crest, lush shaded lower-right skirt
        nx = (x - 23.5) / 20.0
        ny = (y - 24.5) / 18.5
        dome_h = max(0.0, 1.0 - (nx * nx + ny * ny))
        light = -nx * 0.58 - ny * 0.76 + dome_h * 0.36
        # 3px horizontal Beodeul turf-tuft runs (never 1px pepper noise!)
        tuft_h = hash2d(x // 3, y // 2, 53)
        blade_tip = hash2d(x, y, 79) % 11 == 0

        if light > 0.48:
            c = rc("foliage", 6) if (tuft_h % 4 == 0 and blade_tip) else rc("lawn", 5 if tuft_h % 2 == 0 else 4)
        elif light > 0.16:
            c = rc("lawn", 4 if tuft_h % 3 != 0 else 3)
            if tuft_h % 7 == 0:
                c = rc("moss", 4)
        elif light > -0.20:
            c = rc("lawn", 3 if tuft_h % 2 == 0 else 2)
            if blade_tip:
                c = rc("foliage", 4)
        else:
            c = rc("foliage", 2 if tuft_h % 3 != 0 else 1)
        base.px(x, y, c)

    # 2. Static outer-ring blossoms (every pixel strictly OUTSIDE `16..31 x 16..31`!)
    outer_flowers: list[tuple[int, int, str, bool]] = [
        # Top row `(0,0),(1,0),(2,0)` (`y <= 13`)
        (13, 12, "blue", False),
        (18, 9, "white", True),
        (24, 8, "blue", True),
        (30, 10, "white", False),
        (34, 13, "blue", False),
        (15, 13, "blue", False),
        # Left column `(0,1)` (`x <= 13`)
        (9, 21, "white", False),
        (12, 17, "blue", True),
        (8, 27, "blue", True),
        (12, 24, "white", True),
        (11, 31, "blue", False),
        (8, 35, "white", True),
        # Right column `(2,1)` (`x >= 34`)
        (35, 18, "white", True),
        (39, 22, "blue", True),
        (35, 25, "blue", False),
        (39, 28, "white", True),
        (35, 31, "white", False),
        (38, 34, "blue", True),
        # Bottom row `(0,2),(1,2),(2,2)` (`y >= 34`)
        (13, 35, "blue", True),
        (18, 35, "white", True),
        (23, 35, "blue", False),
        (27, 35, "white", True),
        (32, 35, "blue", True),
        (20, 39, "blue", True),
        (25, 40, "white", False),
        (30, 39, "blue", False),
        (15, 39, "white", False),
    ]
    for fx, fy, kind, big in outer_flowers:
        if kind == "blue":
            _draw_moonflower(base, fx, fy, large=big)
        else:
            _draw_white_blossom(base, fx, fy, large=big)

    # Extra tiny outer petal buds (strictly outside `16..31 x 16..31`)
    for bx, by, bc in (
        (14, 15, rc("glass", 5)),
        (21, 12, rc("glass", 6)),
        (27, 13, rc("white", 6)),
        (13, 29, rc("white", 5)),
        (37, 20, rc("glass", 6)),
        (17, 39, rc("glass", 5)),
        (28, 38, rc("yellow", 5)),
    ):
        base.px(bx, by, bc)

    # 3. Animated center cell `(1,1)` (`16 <= x <= 31, 16 <= y <= 31`) across 12 frames
    center_bounds = (16, 16, 31, 31)
    center_blossoms: list[tuple[int, int, str, bool, float]] = [
        (19, 19, "blue", True, 0.0),
        (25, 18, "white", True, 0.9),
        (29, 21, "blue", False, 1.7),
        (22, 23, "blue", True, 2.4),
        (18, 25, "white", False, 3.1),
        (27, 25, "white", True, 3.9),
        (21, 28, "white", True, 4.6),
        (26, 29, "blue", True, 5.3),
    ]
    pollen_seeds = (
        (20, 27, True),
        (25, 26, False),
        (23, 22, True),
        (28, 28, False),
        (18, 22, False),
    )

    n_frames = 12
    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / n_frames)

        # Gentle breeze wave across the 8 center blossoms
        for fx, fy, kind, big, ph_off in center_blossoms:
            w_val = math.sin(phase + ph_off)
            sway = 1 if w_val > 0.45 else (-1 if w_val < -0.55 else 0)
            if kind == "blue":
                _draw_moonflower(cv, fx, fy, large=big, sway=sway, bounds=center_bounds)
            else:
                _draw_white_blossom(cv, fx, fy, large=big, sway=sway, bounds=center_bounds)

        # Rising golden-cyan starlight pollen strictly within `(1,1)` (`16..31 x 16..31`)
        for p_i, (px0, py0, is_gold) in enumerate(pollen_seeds):
            prog = ((f / n_frames) + p_i * 0.20) % 1.0
            py = py0 - int(round(prog * 8.0))
            px_x = px0 + int(round(math.sin(phase + p_i * 1.6) * 1.4))
            if 17 <= px_x <= 30 and 17 <= py <= 30 and prog < 0.85:
                if prog < 0.35:
                    col = rc("white", 6)
                elif is_gold:
                    col = rc("yellow", 5 if prog < 0.62 else 4)
                else:
                    col = rc("glass", 6 if prog < 0.62 else 5)
                cv.px(px_x, py, col)
                # Brief star cross twinkle at peak bloom
                if p_i in (0, 2) and 0.22 <= prog <= 0.42:
                    arm = rc("yellow", 4) if is_gold else rc("glass", 5)
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        nx, ny = px_x + dx, py + dy
                        if 16 <= nx <= 31 and 16 <= ny <= 31:
                            cv.px(nx, ny, arm)

        frames.append(cv)

    _assert_static_cells("bd-v6-eternal-flower-hill-mound", frames, {(1, 1)})
    return frames


# ==============================================================================
# 3. bd-v6-starry-reflection-bridge (64x48, 12f)
# ==============================================================================


def _draw_bridge_balustrade_pier(
    cv: Canvas,
    x0: int,
    x1: int,
    y_top: int,
    y_bot: int,
    *,
    with_finial: bool = True,
    finial_glow: int = 1,
) -> None:
    """Carved white-marble & gold balustrade pier with optional faceted sapphire finial."""
    for y in range(y_top, y_bot + 1):
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y in (y_top, y_bot):
                c = rc("coolwhite", 0 if (x == x1 or y == y_bot) else 1)
            elif y == y_top + 1:
                c = rc("white", 6 if x <= (x0 + x1) // 2 else 5)
            elif y == y_bot - 1:
                c = rc("yellow", 3 if x > (x0 + x1) // 2 else 4)
            elif x0 + 1 < x < x1 - 1 and y_top + 2 < y < y_bot - 2:
                c = rc("yellow", 4 if (x + y) % 2 == 0 else 3)
            else:
                c = rc("white", 5 if x <= (x0 + x1) // 2 else 3)
            cv.px(x, y, c)

    if with_finial:
        fcx = (x0 + x1) // 2
        # Golden lotus cup (`y_top - 1`)
        cv.hline(fcx - 1, fcx + 1, y_top - 1, rc("yellow", 3))
        cv.px(fcx - 1, y_top - 1, rc("yellow", 5))
        # Faceted sapphire crystal (`y_top - 4 .. y_top - 2`)
        cv.px(fcx, y_top - 4, rc("glass", 6 if finial_glow >= 1 else 5))
        cv.px(fcx - 1, y_top - 3, rc("glass", 6 if finial_glow >= 2 else 5))
        cv.px(fcx, y_top - 3, rc("white", 6 if finial_glow >= 1 else 5))
        cv.px(fcx + 1, y_top - 3, rc("blue", 4))
        cv.px(fcx - 1, y_top - 2, rc("blue", 4))
        cv.px(fcx, y_top - 2, rc("blue", 5 if finial_glow >= 2 else 3))
        cv.px(fcx + 1, y_top - 2, rc("blue", 2))


def build_starry_reflection_bridge() -> list[Canvas]:
    """64x48 12f Walkable East-West White-Jade Sanctuary Bridge.
    Row 1 (`x=0..63, y=16..31`) is 100% opaque (`alpha == 255`) and 100% static!
    """
    base = Canvas(64, 48)

    # ------------------------------------------------------------------
    # Row 0 (`y=0..15`): White-Marble & Gold-Filigree Back Balustrade
    # ------------------------------------------------------------------
    for x in range(64):
        base.px(x, 6, rc("coolwhite", 0))
        base.px(x, 7, rc("white", 6 if x % 8 != 0 else 5))
        base.px(x, 8, rc("yellow", 4) if x % 4 == 2 else rc("coolwhite", 4))
        # Openwork carved balusters & gold filigree (`y=9..13`)
        for y in range(9, 14):
            xm = x % 4
            if xm == 0:
                c = rc("white", 5 if y < 12 else 4)
            elif xm == 1:
                c = rc("coolwhite", 2 if y < 13 else 1)
            elif y in (9, 13):
                c = rc("coolwhite", 1)
            elif y == 11 and xm == 2:
                c = rc("yellow", 4)
            elif y in (10, 12) and xm == 3:
                c = rc("yellow", 3)
            else:
                # Deep starry aperture shadow
                c = rc("navy", 1 if y < 12 else 0)
            base.px(x, y, c)
        base.px(x, 14, rc("yellow", 3 if x % 2 == 0 else 4))
        base.px(x, 15, rc("coolwhite", 1))

    # Row 0 static outer piers (`x=0..4`, `x=59..63`) + inner piers (`x=18..22`, `x=29..34`, `x=41..45`)
    _draw_bridge_balustrade_pier(base, 0, 4, 5, 15, with_finial=True, finial_glow=1)
    _draw_bridge_balustrade_pier(base, 59, 63, 5, 15, with_finial=True, finial_glow=1)
    _draw_bridge_balustrade_pier(base, 18, 22, 6, 15, with_finial=True, finial_glow=1)
    _draw_bridge_balustrade_pier(base, 29, 34, 5, 15, with_finial=True, finial_glow=1)
    _draw_bridge_balustrade_pier(base, 41, 45, 6, 15, with_finial=True, finial_glow=1)

    # ------------------------------------------------------------------
    # Row 1 (`y=16..31`): LOWER WALKABLE DECK — 100% OPAQUE & STATIC
    # ------------------------------------------------------------------
    for y in range(16, 32):
        for x in range(64):
            if y == 16:
                c = rc("coolwhite", 2 if x % 8 != 0 else 1)
            elif y == 17:
                c = rc("yellow", 4) if x % 4 == 1 else rc("cream", 4)
            elif y == 30:
                c = rc("yellow", 4) if x % 4 == 3 else rc("cream", 5)
            elif y == 31:
                c = rc("white", 5 if x % 8 != 0 else 4)
            else:
                # Staggered serene white-marble courses (`slab_w=8, slab_h=3`)
                course = (y - 18) // 3
                ry = (y - 18) % 3
                stagger = 4 if (course % 2 == 1) else 0
                rx = (x + stagger) % 8
                sx = (x + stagger) // 8
                sh = hash2d(sx % 8, course, 113)
                if ry == 0 and y > 18:
                    c = rc("coolwhite", 3)
                elif rx == 0:
                    c = rc("coolwhite", 4)
                else:
                    c = rc("white", 5 if (sh + x) % 3 != 0 else 6)
                    if (sh + y) % 5 == 0:
                        c = rc("coolwhite", 5)
            base.px(x, y, c)

    # 16px-periodic East-West inlaid pale-gold & sky-jade star-mosaic down deck center (`y=22..25`)
    for tile_i in range(4):
        ox = tile_i * 16
        # Linking pale-gold fillet
        for dx in range(16):
            if dx in (0, 1, 2, 13, 14, 15):
                base.px(ox + dx, 23, rc("cream", 4))
                base.px(ox + dx, 24, rc("cream", 5))
        # Star-diamond medallion centered at `ox + 7..8, y=22..25`
        base.hline(ox + 6, ox + 9, 22, rc("cream", 4))
        base.hline(ox + 6, ox + 9, 25, rc("cream", 4))
        base.hline(ox + 4, ox + 11, 23, rc("yellow", 4))
        base.hline(ox + 4, ox + 11, 24, rc("cream", 5))
        base.px(ox + 7, 21, rc("cream", 4))
        base.px(ox + 8, 21, rc("cream", 4))
        base.px(ox + 7, 26, rc("cream", 4))
        base.px(ox + 8, 26, rc("cream", 4))
        # Sky-jade & white star heart
        base.px(ox + 7, 23, rc("white", 6))
        base.px(ox + 8, 23, rc("glass", 6))
        base.px(ox + 7, 24, rc("glass", 5))
        base.px(ox + 8, 24, rc("yellow", 5))

    # ------------------------------------------------------------------
    # Row 2 (`y=32..47`): Front Balustrade + Graceful Twin Arches
    # ------------------------------------------------------------------
    for x in range(64):
        base.px(x, 32, rc("coolwhite", 1))
        base.px(x, 33, rc("white", 6 if x % 6 != 0 else 5))
        for y in range(34, 37):
            xm = x % 4
            if xm == 0:
                c = rc("white", 5 if y == 34 else 4)
            elif xm == 1:
                c = rc("coolwhite", 2)
            elif y == 35 and xm == 2:
                c = rc("yellow", 4)
            else:
                c = rc("tile", 2 if y == 34 else 1)
            base.px(x, y, c)
        base.px(x, 37, rc("yellow", 3 if x % 3 == 0 else 4))

    # Front parapet piers (`y=32..37`, matching Row 0 positions)
    for px0, px1 in ((0, 4), (18, 22), (29, 34), (41, 45), (59, 63)):
        _draw_bridge_balustrade_pier(base, px0, px1, 32, 37, with_finial=False)
        fc = (px0 + px1) // 2
        base.px(fc, 33, rc("glass", 6))
        base.px(fc + 1, 33, rc("blue", 4))

    # Spandrel white-marble masonry (`y=38..47`) before carving twin arches
    for y in range(38, 48):
        course = (y - 38) // 3
        ry = (y - 38) % 3
        stagger = 3 if (course % 2 == 1) else 0
        for x in range(64):
            if y == 38:
                c = rc("coolwhite", 1)
            elif ry == 0:
                c = rc("white", 5)
            elif (x + stagger) % 6 == 0:
                c = rc("coolwhite", 2)
            else:
                c = rc("white", 4 if (x + course) % 2 == 0 else 3)
            base.px(x, y, c)

    # Carve twin graceful elliptical arches (`cx=16.5` and `cx=46.5`)
    for arch_cx in (16.5, 46.5):
        rx_out, ry_out = 10.6, 9.8
        rx_ring, ry_ring = 9.1, 8.4
        rx_open, ry_open = 7.7, 7.1
        cy_a = 47.8
        for y in range(38, 48):
            for x in range(int(arch_cx - 11), int(arch_cx + 12) + 1):
                if not (0 <= x < 64):
                    continue
                d_out = ((x - arch_cx) / rx_out) ** 2 + ((y - cy_a) / ry_out) ** 2
                d_ring = ((x - arch_cx) / rx_ring) ** 2 + ((y - cy_a) / ry_ring) ** 2
                d_open = ((x - arch_cx) / rx_open) ** 2 + ((y - cy_a) / ry_open) ** 2
                # Shaded inner bridge soffit shifted +1.9px right
                d_soffit = ((x - (arch_cx + 1.9)) / rx_open) ** 2 + ((y - (cy_a + 0.5)) / ry_open) ** 2
                if d_open <= 1.0:
                    if d_soffit > 1.0:
                        # 3D under-arch barrel vault thickness (matching gold anchor!)
                        base.px(x, y, rc("navy", 1 if y < 44 else 0))
                    else:
                        base.px(x, y, TRANSPARENT)
                elif d_ring <= 1.0:
                    # Golden & dark-marble intrados collar
                    base.px(x, y, rc("yellow", 4 if x < arch_cx else 2) if d_ring > 0.86 else rc("coolwhite", 0))
                elif d_out <= 1.0:
                    # Radial white-marble voussoirs + golden apex keystone
                    if abs(x - arch_cx) <= 1.1 and y <= 39:
                        base.px(x, y, rc("yellow", 5 if x <= arch_cx else 3))
                    else:
                        ang = math.atan2(y - cy_a, x - arch_cx)
                        v_joint = int((ang + math.pi) * 9.0) % 2 == 0
                        base.px(x, y, rc("white", 6 if x < arch_cx else 4) if v_joint else rc("coolwhite", 3))

    # Central cutwater pier (`x=28..35, y=38..47`) with golden star emblem
    for y in range(38, 48):
        for x in range(28, 36):
            if x in (28, 35):
                c = rc("coolwhite", 0)
            elif x <= 31:
                c = rc("white", 5 if y > 38 else 6)
            else:
                c = rc("coolwhite", 2 if x == 34 else 3)
            base.px(x, y, c)
    # Golden star-crest on central cutwater (`x=30..33, y=40..43`)
    base.px(31, 40, rc("yellow", 5))
    base.px(32, 40, rc("yellow", 3))
    base.hline(30, 33, 41, rc("yellow", 4))
    base.px(31, 41, rc("white", 6))
    base.hline(30, 33, 42, rc("yellow", 3))
    base.px(31, 43, rc("yellow", 4))
    base.px(32, 43, rc("yellow", 2))

    # Static cyan water-reflection glints at outer abutment piers (`x=0..8` and `x=55..63`)
    for x in list(range(0, 9)) + list(range(55, 64)):
        if base.get(x, 46)[3] != 0:
            base.px(x, 46, rc("glass", 5 if x % 2 == 0 else 4))
        if base.get(x, 47)[3] != 0:
            base.px(x, 47, rc("white", 6) if x % 3 == 1 else rc("glass", 6 if x % 2 == 0 else 4))

    # ------------------------------------------------------------------
    # 12-Frame Twinkling Finials `(1,0),(2,0)` & Pier Water Glints `(1,2),(2,2)`
    # ------------------------------------------------------------------
    n_frames = 12
    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / n_frames)

        # 1) Twinkling sapphire finials strictly inside `16 <= x <= 47, 0 <= y <= 15`
        g_left = [2, 3, 2, 1, 1, 1, 2, 1, 1, 1, 2, 2][f]
        g_mid = [1, 1, 2, 3, 2, 1, 1, 2, 3, 2, 1, 1][f]
        g_right = [1, 1, 1, 1, 2, 3, 2, 1, 1, 2, 2, 1][f]
        _draw_bridge_balustrade_pier(cv, 18, 22, 6, 15, with_finial=True, finial_glow=g_left)
        _draw_bridge_balustrade_pier(cv, 29, 34, 5, 15, with_finial=True, finial_glow=g_mid)
        _draw_bridge_balustrade_pier(cv, 41, 45, 6, 15, with_finial=True, finial_glow=g_right)

        if g_left >= 2:
            draw_sparkle(cv, 20, 2, g_left - 1, core=rc("white", 6), arm=rc("glass", 6))
        if g_mid >= 2:
            draw_sparkle(cv, 31, 1, g_mid - 1, core=rc("white", 6), arm=rc("yellow", 5))
        if g_right >= 2:
            draw_sparkle(cv, 43, 2, g_right - 1, core=rc("white", 6), arm=rc("glass", 6))

        # 2) Starry cyan water-reflection glints at central pier & arch toes (`16 <= x <= 47, 45 <= y <= 47`)
        for x in range(25, 39):
            wave = math.sin(phase + x * 0.65)
            if cv.get(x, 45)[3] != 0 and 27 <= x <= 36 and wave > 0.35:
                cv.px(x, 45, rc("glass", 5))
            if 26 <= x <= 37:
                cv.px(x, 46, rc("glass", 6 if wave > 0.1 else 4))
                if wave > 0.68:
                    cv.px(x, 47, rc("white", 6))
                elif wave > 0.25:
                    cv.px(x, 47, rc("yellow", 5) if x in (30, 33) else rc("glass", 6))
                else:
                    cv.px(x, 47, rc("blue", 4))

        frames.append(cv)

    # CRITICAL INVARIANT: Verify ALL 1,024 pixels in `x=0..63, y=16..31` have `alpha == 255`!
    for f_idx, cv in enumerate(frames):
        opaque_deck = sum(
            1 for y in range(16, 32) for x in range(64) if cv.get(x, y)[3] == 255
        )
        if opaque_deck != 1024:
            raise AssertionError(
                f"bd-v6-starry-reflection-bridge f{f_idx}: row 1 opaque={opaque_deck}/1024"
            )

    _assert_static_cells(
        "bd-v6-starry-reflection-bridge",
        frames,
        {(1, 0), (2, 0), (1, 2), (2, 2)},
    )
    return frames


# ==============================================================================
# 4. bd-v6-royal-banquet-stage (64x32, 8f)
# ==============================================================================


def _draw_goblet(cv: Canvas, x: int, y_base: int) -> None:
    """3x4 golden royal goblet brimmed with ruby victory wine."""
    cv.hline(x - 1, x + 1, y_base, rc("yellow", 3))
    cv.px(x, y_base, rc("yellow", 5))
    cv.px(x, y_base - 1, rc("yellow", 2))
    cv.px(x - 1, y_base - 2, rc("yellow", 5))
    cv.px(x, y_base - 2, rc("yellow", 4))
    cv.px(x + 1, y_base - 2, rc("yellow", 2))
    cv.px(x - 1, y_base - 3, rc("yellow", 4))
    cv.px(x, y_base - 3, rc("red", 2))
    cv.px(x + 1, y_base - 3, rc("yellow", 3))


def build_royal_banquet_stage() -> list[Canvas]:
    """64x32 8f Royal Castle Victory-Toast Banquet Stage (candelabras flicker in `(1,0),(2,0)`)."""
    base = Canvas(64, 32)

    # 1. Grounded contact shadow & stepped palace cream-stone dais (`x=2..61, y=20..30`)
    base.hline(3, 61, 30, rc("pavement", 1))
    base.hline(5, 59, 30, rc("concrete", 0))
    for y in range(20, 30):
        for x in range(2, 62):
            if x in (2, 61) or y in (20, 29):
                c = rc("stone", 0 if (x == 61 or y == 29) else 1)
            elif y == 21:
                c = rc("cream", 5 if x < 34 else 4)
            elif y <= 25:
                c = rc("stone", 6 if (x // 6 + y) % 2 == 0 else 5)
            elif y == 26:
                c = rc("cream", 5 if x % 8 != 0 else 3)
            else:
                # Front carved step riser (`y=27..28`)
                c = rc("stone", 2 if x % 8 == 0 else (4 if x < 34 else 3))
            base.px(x, y, c)

    # Royal crimson velvet carpet with golden bullion border (`x=9..54, y=20..29` + runner step `x=24..39`)
    for y in range(20, 30):
        for x in range(9, 55):
            if x in (9, 54):
                c = rc("yellow", 4 if y < 26 else 3)
            elif x in (10, 53):
                c = rc("maple", 1)
            elif y == 26:
                c = rc("red", 4)
            elif y >= 27 and not (24 <= x <= 39):
                continue
            elif y >= 27 and x in (24, 39):
                c = rc("yellow", 4 if y == 27 else 3)
            elif y == 29 and 24 <= x <= 39:
                c = rc("yellow", 3 if x % 2 == 0 else 2)
            else:
                weave = hash2d(x, y, 137) % 4
                c = rc("red", 3 if weave < 2 else 2) if y < 26 else rc("maple", 2 if weave else 3)
            base.px(x, y, c)

    # 2. Long White-Silk & Gold-Fringed Banquet Table (`x=5..58, y=10..26`)
    # Carved walnut & gilt table legs (`y=21..26`)
    for lx in (7, 25, 37, 55):
        base.rect(lx, 21, lx + 1, 25, rc("wood", 2))
        base.vline(lx, 21, 25, rc("wood", 4))
        base.vline(lx + 2, 21, 25, rc("wood", 0))
        base.hline(lx, lx + 1, 26, rc("yellow", 4))
        base.px(lx + 2, 26, rc("yellow", 2))

    # Crimson brocade under-skirt (`x=6..57, y=19..24`)
    for y in range(19, 25):
        for x in range(6, 58):
            if x in (6, 57) or y == 24:
                c = rc("maple", 0)
            else:
                c = rc("maple", 2 if (x + y) % 3 != 0 else 1)
            base.px(x, y, c)

    # 3/4 Ivory-white damask silk tabletop (`x=5..58, y=10..17`)
    for y in range(10, 18):
        for x in range(5, 59):
            if x in (5, 58) or y == 10:
                c = rc("coolwhite", 1 if y == 10 else 0)
            elif y in (13, 14) and 8 <= x <= 55:
                # Royal crimson & gold brocade center table runner
                if x in (8, 55) or (x % 4 == 0):
                    c = rc("yellow", 4 if y == 13 else 3)
                else:
                    c = rc("red", 3 if y == 13 else 2)
            elif y == 17:
                c = rc("white", 6)
            else:
                damask = (x + y) % 5 == 0
                c = rc("cream", 5) if damask else rc("white", 6 if x < 40 else 5)
            base.px(x, y, c)

    # Scalloped white-silk front swags (`4 swags` across `x=6..57, y=18..23`) + golden fringe & tassels
    swag_spans = ((6, 18), (19, 31), (32, 44), (45, 57))
    for sx0, sx1 in swag_spans:
        scx = 0.5 * (sx0 + sx1)
        shw = 0.5 * (sx1 - sx0)
        for x in range(sx0, sx1 + 1):
            u = (x - scx) / max(1.0, shw)
            drop = int(round(18.5 + (1.0 - u * u) * 3.8))  # hangs down to y=22 at swag center
            for y in range(18, drop + 1):
                fold = abs(x - int(scx)) % 3 == 0
                if y == drop:
                    c = rc("yellow", 4 if (x % 2 == 0) else 3)
                elif y == drop - 1:
                    c = rc("coolwhite", 2 if fold else 3)
                else:
                    c = rc("white", 5 if not fold else 4)
                base.px(x, y, c)
        # Golden tassels at swag corners
        for tx in (sx0, sx1):
            base.px(tx, 19, rc("yellow", 5))
            base.px(tx, 20, rc("yellow", 4))
            base.px(tx, 21, rc("orange", 3))

    # 3. Lavish Victory-Toast Feast Spread
    # Centerpiece (`x=26..37, y=10..16`): silver platter + glazed golden roast + herb garnish
    base.ellipse(31.5, 14.5, 6.2, 2.2, rc("steel", 2))
    base.ellipse(31.5, 14.2, 5.4, 1.8, rc("steel", 5))
    base.hline(28, 34, 13, rc("white", 6))
    # Glazed golden roast (`x=28..35, y=10..14`)
    base.ellipse(31.5, 12.2, 3.8, 2.2, rc("cedar", 2))
    base.ellipse(31.3, 11.9, 3.2, 1.8, rc("orange", 3))
    base.hline(29, 32, 11, rc("orange", 4))
    base.px(30, 11, rc("yellow", 5))
    base.px(35, 11, rc("white", 6))  # paper frill on roast bone
    base.px(35, 12, rc("cream", 5))
    for gx, gy in ((27, 14), (29, 14), (33, 14), (35, 14)):
        base.px(gx, gy, rc("foliage", 4))
    base.px(31, 14, rc("red", 3))

    # Central royal toast goblets (`x=24`, `x=39`)
    _draw_goblet(base, 24, 15)
    _draw_goblet(base, 39, 15)

    # Left wing (`x=7..15`, static inside `(0,0..1)`): silver fruit compote + bread + goblet
    base.hline(9, 13, 14, rc("steel", 3))
    base.px(11, 13, rc("steel", 4))
    base.hline(8, 14, 12, rc("steel", 5))
    base.px(9, 12, rc("white", 6))
    # Piled grapes, apples, golden pears (`y=9..11`)
    base.px(9, 11, rc("red", 3))
    base.px(10, 11, rc("red", 4))
    base.px(11, 11, rc("navy", 3))
    base.px(12, 11, rc("pink", 2))
    base.px(13, 11, rc("yellow", 4))
    base.px(10, 10, rc("yellow", 5))
    base.px(11, 10, rc("navy", 4))
    base.px(12, 10, rc("foliage", 4))
    base.px(11, 9, rc("pink", 3))
    # Braided golden loaf & left goblet
    base.ellipse(9.0, 15.5, 2.2, 1.2, rc("cedar", 4))
    base.px(9, 15, rc("cedar", 6))
    _draw_goblet(base, 14, 16)

    # Right wing (`x=48..56`, static inside `(3,0..1)`): ruby wine carafe + celebration cake + goblet
    _draw_goblet(base, 49, 16)
    # Crystal wine decanter (`x=50..52, y=8..14`)
    base.rect(50, 11, 52, 13, rc("red", 2))
    base.px(50, 11, rc("glass", 6))
    base.px(51, 12, rc("red", 4))
    base.px(52, 13, rc("maple", 1))
    base.px(51, 10, rc("glass", 5))
    base.px(51, 9, rc("glass", 6))
    base.px(51, 8, rc("yellow", 4))
    # Royal berry cream tart (`x=53..56, y=11..15`)
    base.hline(53, 56, 15, rc("steel", 4))
    base.rect(53, 13, 56, 14, rc("cream", 4))
    base.hline(53, 56, 12, rc("white", 6))
    base.px(54, 11, rc("red", 3))
    base.px(55, 11, rc("red", 4))

    # Two 3-arm golden candelabra frames (`cx=20` in `(1,0)` and `cx=43` in `(2,0)`, `y=7..14`)
    for ccx in (20, 43):
        base.hline(ccx - 2, ccx + 2, 14, rc("yellow", 2))
        base.hline(ccx - 1, ccx + 1, 13, rc("yellow", 4))
        base.px(ccx - 1, 14, rc("yellow", 4))
        base.vline(ccx, 8, 13, rc("yellow", 4))
        base.px(ccx, 11, rc("yellow", 5))
        # Scrolling 3-arm branches (`ccx-3 .. ccx+3`)
        base.hline(ccx - 3, ccx + 3, 10, rc("yellow", 3))
        base.px(ccx - 2, 11, rc("yellow", 2))
        base.px(ccx + 2, 11, rc("yellow", 2))
        for arm_x, cup_y in ((ccx - 3, 9), (ccx, 8), (ccx + 3, 9)):
            base.px(arm_x, cup_y, rc("yellow", 5))
            # White wax taper (`2px` tall)
            base.px(arm_x, cup_y - 1, rc("cream", 5))
            base.px(arm_x, cup_y - 2, rc("white", 6))

    # 4. 8-Frame Flickering Candelabra Flames strictly inside `(1,0)` & `(2,0)` (`16..47 x 0..15`)
    n_frames = 8
    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / n_frames)

        for c_i, ccx in enumerate((20, 43)):
            tapers = ((ccx - 3, 6, 0.0), (ccx, 5, 1.1), (ccx + 3, 6, 2.3))
            for ax, wick_y, p_off in tapers:
                wv = math.sin(phase + p_off + c_i * 1.5)
                lean = 1 if wv > 0.52 else (-1 if wv < -0.52 else 0)
                tall = 1 if math.cos(phase + p_off) > 0.25 else 0
                # Base core & warm body
                cv.px(ax, wick_y, rc("white", 6))
                cv.px(ax, wick_y - 1, rc("yellow", 5))
                cv.px(ax + lean, wick_y - 2, rc("orange", 4))
                if tall:
                    cv.px(ax + lean, wick_y - 3, rc("red", 3))
                # Soft warm side lick
                if abs(wv) > 0.25:
                    side = 1 if wv > 0 else -1
                    cv.px(ax + side, wick_y - 1, rc("yellow", 4))

            # Subtle warm glint on nearby golden goblet rim inside `y <= 15`
            gob_x = 24 if c_i == 0 else 39
            if (f + c_i * 2) % 4 in (0, 1):
                cv.px(gob_x - 1, 12, rc("white", 6))

        frames.append(cv)

    _assert_static_cells("bd-v6-royal-banquet-stage", frames, {(1, 0), (2, 0)})
    return frames


# ==============================================================================
# 5. bd-v6-seed-rat-granary (32x32, 8f)
# ==============================================================================


def _draw_squirrel(cv: Canvas, tail_pose: int, nibble: bool) -> None:
    """Cute tiny russet forest squirrel in `(1,1)` (`18 <= x <= 30, 21 <= y <= 30`)."""
    # Ground shadow under squirrel
    cv.hline(20, 26, 30, rc("pavement", 1))
    # Dark-russet back separation contour so squirrel stands out against stone stilt
    cv.vline(20, 26, 28, rc("cha", 1))
    cv.hline(21, 24, 25, rc("cha", 1))
    # Hind haunch & plump russet body (`x=21..25, y=26..29`)
    cv.hline(21, 24, 29, rc("cha", 1))
    cv.px(20, 29, rc("cha", 4))  # front paw
    cv.rect(21, 26, 24, 28, rc("orange", 3))
    cv.px(22, 26, rc("orange", 4))
    cv.px(24, 27, rc("cha", 3))
    cv.px(24, 28, rc("cha", 2))
    cv.px(21, 27, rc("cream", 5))
    cv.px(21, 28, rc("cream", 6))

    # Head & perky ear (`y` dips 1px when nibbling!)
    hy = 25 if nibble else 24
    cv.px(19, hy - 1, rc("cha", 1))
    cv.rect(19, hy, 21, hy + 1, rc("orange", 4))
    cv.px(19, hy + 1, rc("cream", 5))
    cv.px(20, hy, rc("cha", 0))      # bright dark berry eye
    cv.px(21, hy - 1, rc("orange", 4))  # pointed russet ear
    cv.px(22, hy - 1, rc("cha", 1))
    # Tiny golden flower-seed / acorn held in paws
    cv.px(18, hy + 1, rc("yellow", 5 if nibble else 4))
    cv.px(18, hy + 2, rc("cha", 3))

    # Fluffy S-curved russet tail (`x=25..29, y=22..28`) twitching across poses `-1, 0, 1, 2`
    dy_tip = -1 if tail_pose >= 1 else (1 if tail_pose < 0 else 0)
    dx_tip = 1 if tail_pose == 2 else 0
    tail_pts = [
        (25, 28, rc("cha", 2)),
        (26, 28, rc("cha", 1)),
        (25, 27, rc("orange", 3)),
        (26, 27, rc("orange", 4)),
        (27, 27, rc("cha", 2)),
        (25, 26, rc("cha", 1)),
        (26, 26, rc("orange", 4)),
        (27, 26, rc("orange", 5)),
        (28, 26, rc("cha", 2)),
        (25 + dx_tip, 25 + dy_tip, rc("cha", 1)),
        (26 + dx_tip, 25 + dy_tip, rc("orange", 5)),
        (27 + dx_tip, 25 + dy_tip, rc("orange", 4)),
        (28 + dx_tip, 25 + dy_tip, rc("cha", 3)),
        (26 + dx_tip, 24 + dy_tip, rc("cream", 5)),
        (27 + dx_tip, 24 + dy_tip, rc("orange", 5)),
        (28 + dx_tip, 24 + dy_tip, rc("cha", 2)),
        (25 + dx_tip, 23 + dy_tip, rc("cream", 6)),
        (26 + dx_tip, 23 + dy_tip, rc("orange", 4)),
    ]
    for tx, ty, tc in tail_pts:
        if 16 <= tx <= 31 and 16 <= ty <= 31:
            cv.px(tx, ty, tc)


def build_seed_rat_granary() -> list[Canvas]:
    """32x32 8f Raised Forest-Village Log Seed Granary with Squirrel in `(1,1)`."""
    base = Canvas(32, 32)

    # 1. Grounded contact shadow & forest turf tufts (`y=25..30`)
    draw_ground_shadow(
        base, 15.0, 27.5, 12.2, 3.2, outer=rc("pavement", 1), inner=rc("concrete", 0)
    )
    for gx, gy, gc in (
        (4, 28, rc("lawn", 3)),
        (5, 29, rc("foliage", 4)),
        (17, 29, rc("lawn", 4)),
        (18, 28, rc("yellow", 4)),  # spilled seed
        (19, 29, rc("yellow", 5)),  # spilled seed
    ):
        base.px(gx, gy, gc)

    # 2. Four stone-mushroom stilts (`staddle stones`, rodent-proof forest granary piers)
    # Recessed back stilts (`x=9..11` and `x=18..20`, `y=22..26`)
    for bx in (9, 18):
        base.hline(bx, bx + 2, 22, rc("stone", 3))
        base.rect(bx + 1, 23, bx + 1, 26, rc("stone", 1))
    # Foreground mushroom-stone stilts (`x=5..8` and `x=21..24`, `y=22..29`)
    for fx in (5, 21):
        # Tapered stone stem (`y=24..28`)
        base.rect(fx + 1, 24, fx + 2, 28, rc("stone", 3))
        base.vline(fx + 1, 24, 28, rc("stone", 4))
        base.vline(fx + 3, 24, 28, rc("stone", 0))
        base.hline(fx + 1, fx + 2, 29, rc("stone", 0))
        # Broad flat round mushroom cap stone (`y=22..23`)
        base.hline(fx, fx + 3, 22, rc("stone", 6))
        base.px(fx - 1, 22, rc("stone", 4))
        base.px(fx + 4, 22, rc("stone", 2))
        base.hline(fx - 1, fx + 4, 23, rc("stone", 1))
        base.hline(fx, fx + 2, 23, rc("stone", 3))

    # 3. Plump burlap sacks of flower seeds tucked under left-center stilts (`x=8..15, y=23..29`)
    # Sack 1 (open mouth showing sky-blue & golden flower seeds!)
    base.rect(8, 25, 11, 28, rc("straw", 3))
    base.vline(8, 25, 28, rc("straw", 4))
    base.vline(11, 25, 28, rc("straw", 1))
    base.hline(8, 11, 29, rc("straw", 0))
    base.hline(9, 10, 24, rc("red", 3))  # hemp/red tie cord
    base.px(9, 23, rc("glass", 6))       # sky-blue moonflower seeds
    base.px(10, 23, rc("yellow", 5))     # golden seeds
    base.px(8, 23, rc("straw", 5))
    # Sack 2 (leaning beside Sack 1, strictly `x <= 15`)
    base.rect(12, 26, 15, 28, rc("straw", 2))
    base.hline(12, 14, 25, rc("straw", 4))
    base.px(13, 24, rc("straw", 5))
    base.hline(12, 15, 29, rc("straw", 0))

    # 4. Raised horizontal log storehouse cabin (`x=4..26, y=13..21`)
    # Heavy floor sill beams (`y=20..21`)
    base.hline(4, 26, 20, rc("cedar", 4))
    base.hline(4, 26, 21, rc("wood", 1))
    base.px(4, 20, rc("wood", 0))
    base.px(26, 20, rc("wood", 0))

    # Interlocking round horizontal logs (`y=13..19`) + notched end-grain corners
    for y in range(13, 20):
        is_top_half = (y - 13) % 2 == 0
        for x in range(5, 26):
            if x in (5, 25):
                c = rc("wood", 0)
            elif is_top_half:
                c = rc("cedar", 4 if x < 18 else 3)
            else:
                c = rc("wood", 3 if x < 18 else 2)
            base.px(x, y, c)
    # Protruding notched log-end rounds at `x=4..5` and `x=24..26`
    for ly in (14, 16, 18):
        base.px(4, ly, rc("cedar", 5))
        base.px(4, ly + 1, rc("wood", 2))
        base.px(3, ly, rc("wood", 1))
        base.px(25, ly, rc("cedar", 4))
        base.px(25, ly + 1, rc("wood", 1))
        base.px(26, ly, rc("wood", 0))

    # Small arched cedar hatch door (`x=12..16, y=14..19`) + brass latch
    base.frame(12, 14, 16, 19, rc("wood", 0))
    base.rect(13, 15, 15, 19, rc("cedar", 4))
    base.vline(13, 15, 19, rc("cedar", 5))
    base.vline(14, 15, 19, rc("wood", 3))
    base.px(15, 17, rc("yellow", 5))  # brass latch
    base.px(15, 18, rc("yellow", 2))

    # Hanging bundle of dried herbs & sky-flowers (`x=8..10, y=14..18`)
    base.px(9, 14, rc("straw", 4))
    base.vline(9, 15, 17, rc("foliage", 3))
    base.px(8, 16, rc("foliage", 4))
    base.px(10, 16, rc("foliage", 2))
    base.px(8, 18, rc("glass", 6))
    base.px(9, 18, rc("yellow", 5))
    base.px(10, 17, rc("glass", 5))

    # 5. Steep 3/4 Pitched Cedar-Shingle Roof (`x=2..28, y=2..13`)
    # Eave shadow (`y=13`)
    base.hline(4, 26, 13, rc("wood", 0))
    for y in range(3, 13):
        t = (y - 3) / 9.0
        xl = int(round(5 - t * 3.0))
        xr = int(round(23 + t * 4.0))
        course_end = (y - 3) % 3 == 2
        for x in range(xl, xr + 1):
            stagger = 2 if ((y - 3) // 3) % 2 else 0
            shingle_seam = (x + stagger) % 4 == 0
            if x == xl or y == 3:
                c = rc("wood", 1)
            elif x >= xr - 2:
                # 3/4 right gable vergeboard & shaded overhang
                c = rc("wood", 0 if x == xr else (3 if x == xr - 2 else 1))
            elif y == 12:
                c = rc("wood", 1 if x % 2 == 0 else 0)
            elif course_end:
                c = rc("wood", 2 if x < 16 else 1)
            elif shingle_seam:
                c = rc("cedar", 2 if x < 16 else 1)
            else:
                c = rc("cedar", 5 if (x < 14 and y < 8) else (4 if x < 19 else 3))
            base.px(x, y, c)

    # Sunlit ridge beam (`x=5..23, y=2..3`) + mossy forest tufts
    base.hline(6, 22, 2, rc("wood", 1))
    base.hline(6, 22, 3, rc("cedar", 6))
    for mx, my, mc in (
        (8, 3, rc("moss", 4)),
        (9, 3, rc("foliage", 4)),
        (9, 4, rc("moss", 3)),
        (18, 3, rc("moss", 3)),
        (19, 4, rc("foliage", 3)),
    ):
        base.px(mx, my, mc)

    # 6. 8-Frame Squirrel Tail-Twitch & Seed-Nibble strictly in `(1,1)` (`16..31 x 16..31`)
    poses = [
        (0, False),
        (1, False),
        (2, True),
        (1, True),
        (0, False),
        (-1, False),
        (0, True),
        (1, False),
    ]
    frames: list[Canvas] = []
    for tail_pose, nibble in poses:
        cv = base.clone()
        _draw_squirrel(cv, tail_pose, nibble)
        frames.append(cv)

    _assert_static_cells("bd-v6-seed-rat-granary", frames, {(1, 1)})
    return frames


# ==============================================================================
# 6. bd-v6-snow-buried-signpost (16x32, 1f)
# ==============================================================================


def build_snow_buried_signpost() -> list[Canvas]:
    """16x32 1f Northern Road Wooden Signpost Half-Buried in Deep Snowdrift (ZERO text)."""
    cv = Canvas(16, 32)

    # 1. Deep waist-high wind-sculpted snowdrift mound (`x=1..14, y=15..30`)
    for y in range(15, 31):
        # Asymmetric alpine drift crest peaking around `x=6, y=15..16`
        for x in range(1, 15):
            crest_y = 15.6 + 0.14 * ((x - 6.2) ** 2) + (0.6 if x > 9 else 0.0)
            bot_y = 29.8 - 0.08 * ((x - 7.5) ** 2)
            if y < crest_y or y > bot_y:
                continue
            is_top = y - crest_y < 1.15
            is_bot = bot_y - y < 1.05
            if is_bot:
                c = rc("coolwhite", 1 if x < 8 else 0)
            elif x in (1, 14):
                c = rc("coolwhite", 2 if x == 1 else 0)
            elif is_top:
                c = rc("coolwhite", 2 if x < 9 else 1)
            else:
                # 3/4 snow illumination: bright `white[6]` upper-left, cool blue-grey leeward hollow
                light = -(x - 7.0) * 0.45 - (y - 22.5) * 0.55
                if light > 2.2:
                    c = rc("white", 6)
                elif light > 0.6:
                    c = rc("white", 5) if (x + y) % 3 != 0 else rc("coolwhite", 5)
                elif light > -1.2:
                    c = rc("coolwhite", 4 if x < 10 else 3)
                elif light > -2.8:
                    c = rc("coolwhite", 2)
                else:
                    c = rc("coolwhite", 1)
            cv.px(x, y, c)

    # Tiny buried winter stone corner peeking at lower-left (`x=3..4, y=27..28`)
    cv.px(3, 27, rc("stone", 3))
    cv.px(4, 27, rc("stone", 2))
    cv.px(3, 28, rc("stone", 1))

    # 2. Weathered wooden road signpost (`x=1..14, y=3..18`, ZERO text/letters!)
    # Vertical chamfered timber post (`x=6..9, y=4..18`)
    for y in range(4, 19):
        cv.px(6, y, rc("cedar", 4 if y % 4 != 0 else 3))
        cv.px(7, y, rc("wood", 4 if y % 3 != 0 else 3))
        cv.px(8, y, rc("wood", 2))
        cv.px(9, y, rc("wood", 0))

    # Wind-scoured snow collar hugging the buried post base (`x=4..11, y=15..19`)
    cv.hline(5, 7, 15, rc("coolwhite", 2))
    cv.hline(4, 8, 16, rc("white", 6))
    cv.px(4, 16, rc("coolwhite", 2))
    cv.px(9, 16, rc("coolwhite", 2))
    cv.hline(4, 9, 17, rc("white", 6))
    cv.px(9, 17, rc("coolwhite", 3))
    cv.hline(5, 9, 18, rc("coolwhite", 4))
    cv.px(5, 18, rc("white", 5))
    cv.px(10, 18, rc("coolwhite", 2))
    cv.hline(6, 9, 19, rc("white", 5))

    # Pointed directional wooden arrow-board (`x=1..14, y=6..11`, pure wood grain, ZERO text!)
    for y in range(6, 12):
        if y in (6, 11):
            xa, xb = 2, 11
        elif y in (7, 10):
            xa, xb = 1, 12
        elif y == 8:
            xa, xb = 2, 13
        else:  # y == 9 arrow point!
            xa, xb = 2, 14
        for x in range(xa, xb + 1):
            if y == 11 or x == xb:
                c = rc("wood", 0)
            elif x == xa:
                c = rc("wood", 1)
            elif y == 7:
                c = rc("cedar", 5 if x < 10 else 4)
            elif y == 9:
                # Clean horizontal plank seam + iron bolt at x=7
                c = rc("wood", 2)
            elif y == 8:
                c = rc("cedar", 4 if (x % 4 != 0) else 3)
            else:
                c = rc("wood", 3 if x < 9 else 2)
            cv.px(x, y, c)

    # Iron mounting bolt head at center of post (`x=7, y=8..9`)
    cv.px(7, 8, rc("steel", 5))
    cv.px(7, 9, rc("steel", 2))

    # 3. Thick snow cap crusted atop post & arrow-board (`y=3..7`) + tiny cyan icicles (`y=11..15`)
    cv.hline(6, 9, 3, rc("coolwhite", 2))
    cv.hline(5, 10, 4, rc("white", 6))
    cv.px(10, 4, rc("coolwhite", 3))
    cv.hline(2, 12, 5, rc("coolwhite", 2))
    cv.hline(5, 9, 5, rc("white", 6))
    cv.hline(1, 12, 6, rc("white", 6))
    cv.px(12, 6, rc("coolwhite", 4))
    cv.px(13, 7, rc("white", 5))
    cv.px(2, 7, rc("white", 5))
    cv.px(3, 7, rc("coolwhite", 4))

    # Sparkling icicles (`glass[4..6]` & `white[6]`) hanging beneath the weathered board
    icicles = (
        (3, (12, 13, 14)),
        (5, (12, 13)),
        (10, (12, 13, 14, 15)),
        (12, (11, 12, 13)),
    )
    for ix, iys in icicles:
        for k, iy in enumerate(iys):
            if k == 0:
                col = rc("white", 6)
            elif k == len(iys) - 1:
                col = rc("glass", 5)
            else:
                col = rc("glass", 6)
            cv.px(ix, iy, col)

    return [cv]


# ==============================================================================
# Entrypoint & 4x QA Contact Sheet
# ==============================================================================


def _render_qa_sheet(out_path: Path) -> None:
    """Render a 4x NEAREST contact sheet of all 6 W10 kits for visual QA."""
    kit_ids = [
        "bd-v6-soul-dialogue-gazebo",
        "bd-v6-eternal-flower-hill-mound",
        "bd-v6-starry-reflection-bridge",
        "bd-v6-royal-banquet-stage",
        "bd-v6-seed-rat-granary",
        "bd-v6-snow-buried-signpost",
    ]
    scale = 4
    pad = 16
    cols = 3
    cell_w = 68 * scale
    cell_h = 68 * scale
    rows = (len(kit_ids) + cols - 1) // cols
    sheet = Image.new("RGBA", (cols * cell_w + pad * 2, rows * cell_h + pad * 2), (34, 38, 48, 255))

    for idx, kid in enumerate(kit_ids):
        im = Image.open(PIECES_DIR / f"{kid}.png").convert("RGBA")
        up = im.resize((im.width * scale, im.height * scale), Image.Resampling.NEAREST)
        gx = pad + (idx % cols) * cell_w + (cell_w - up.width) // 2
        gy = pad + (idx // cols) * cell_h + (cell_h - up.height) // 2
        # Subtle 8px checkerboard behind sprite so binary alpha & contours read clearly
        bg = Image.new("RGBA", up.size)
        bg_px = bg.load()
        for py in range(up.height):
            for px in range(up.width):
                c_chk = (52, 58, 72, 255) if ((px // 8 + py // 8) % 2 == 0) else (42, 47, 60, 255)
                bg_px[px, py] = c_chk
        bg.alpha_composite(up)
        sheet.paste(bg, (gx, gy))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path)


def build_all() -> None:
    save_png_kit("bd-v6-soul-dialogue-gazebo", build_soul_dialogue_gazebo(), rep_frame=2)
    save_png_kit("bd-v6-eternal-flower-hill-mound", build_eternal_flower_hill_mound(), rep_frame=2)
    save_png_kit("bd-v6-starry-reflection-bridge", build_starry_reflection_bridge(), rep_frame=2)
    save_png_kit("bd-v6-royal-banquet-stage", build_royal_banquet_stage(), rep_frame=2)
    save_png_kit("bd-v6-seed-rat-granary", build_seed_rat_granary(), rep_frame=2)
    save_png_kit("bd-v6-snow-buried-signpost", build_snow_buried_signpost(), rep_frame=0)


if __name__ == "__main__":
    import sys

    build_all()
    if "--qa" in sys.argv:
        _render_qa_sheet(Path("/tmp/w10_v6_qa.png"))

