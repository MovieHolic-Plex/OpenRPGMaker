#!/usr/bin/env python3
"""Worker W01 — Pack B: Torches, Braziers & Altar Candles (`beodeul-ogv2-v4`).

Produces 6 animated 8-frame 3/4 pixel-art lighting props strictly locked to
`harness/object-gen-v2/palettes/fable-city.json` (`pv=0, av=0, #000000=0px`):
  1. `bd-v4-torch-iron-wall`  (1x2 = 16x32, 8f, wall-mounted, no ground shadow)
  2. `bd-v4-torch-wisp-wall`  (1x2 = 16x32, 8f, wall-mounted, no ground shadow)
  3. `bd-v4-torch-standing`   (1x2 = 16x32, 8f, land)
  4. `bd-v4-brazier-bronze`   (1x2 = 16x32, 8f, land)
  5. `bd-v4-brazier-elven`    (1x2 = 16x32, 8f, land)
  6. `bd-v4-candles-altar`    (1x1 = 16x16, 8f, land)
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
    draw_flame,
    draw_ground_shadow,
    draw_sparkle,
    hash2d,
    rc,
    save_png_kit,
)


def _assert_static_bottom_cell(kit_id: str, frames: list[Canvas]) -> None:
    """Ensure the lower 16x16 cell (y=16..31) is byte-identical across all frames."""
    ref = [row[:] for row in frames[0].buf[16:32]]
    for idx, cv in enumerate(frames[1:], start=1):
        cur = cv.buf[16:32]
        if cur != ref:
            raise AssertionError(f"{kit_id}: bottom cell (y=16..31) mutated on frame {idx}")


# ==============================================================================
# 1. bd-v4-torch-iron-wall (16x32, 8 frames, wall-mounted, NO ground shadow)
# ==============================================================================


def build_torch_iron_wall() -> None:
    """Riveted wrought-iron wall backplate, diagonal forged bracket arm, flared
    3/4 cresset basket with glowing red/orange coal bed, and 8-frame S-curve fire.
    """
    w, h, n_frames = 16, 32, 8
    base = Canvas(w, h)

    st0 = rc("steel", 0)
    st1 = rc("steel", 1)
    st2 = rc("steel", 2)
    st3 = rc("steel", 3)
    st4 = rc("steel", 4)
    st5 = rc("steel", 5)
    st6 = rc("steel", 6)

    wd0 = rc("wood", 0)
    wd1 = rc("wood", 1)
    wd2 = rc("wood", 2)
    wd3 = rc("wood", 3)
    wd4 = rc("wood", 4)

    # --- Stationary Wrought-Iron Wall Backplate (y=17..29, x=4..11) ---
    # Pointed shield-shaped forged iron plate mounted flush against wall
    plate_spans = {
        17: (6, 9),
        18: (5, 10),
        19: (4, 11),
        20: (4, 11),
        21: (4, 11),
        22: (4, 11),
        23: (4, 11),
        24: (4, 11),
        25: (4, 11),
        26: (5, 10),
        27: (5, 10),
        28: (6, 9),
        29: (7, 8),
    }
    for y, (x0, x1) in plate_spans.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y in (17, 29):
                base.px(x, y, st0)
            elif y == 18 and x < x1:
                # Top-left sunlit forged bevel
                base.px(x, y, st5 if x <= 7 else st4)
            elif x == x0 + 1 and y <= 25:
                base.px(x, y, st4 if y <= 21 else st3)
            elif x == x1 - 1 or y >= 27:
                base.px(x, y, st1)
            else:
                grain = hash2d(x, y, 11) % 3
                base.px(x, y, st3 if grain == 0 else st2)

    # Inner recessed vertical fuller groove on wall backplate
    base.vline(7, 20, 26, st1)
    base.vline(8, 20, 26, st1)
    # Four corner iron rivets with crisp top-left glint and bottom-right shadow
    for rx, ry in ((5, 20), (10, 20), (6, 26), (9, 26)):
        base.px(rx, ry, st6 if rx <= 6 else st5)
        if ry + 1 <= 27:
            base.px(rx, ry + 1, st0)

    # --- Diagonal Forged Bracket Arm & Scroll Gusset (y=16..26) ---
    # S-scroll decorative iron brace under main strut
    scroll_pts = [
        (7, 25, st2),
        (6, 25, st3),
        (6, 24, st4),
        (7, 23, st3),
        (8, 22, st2),
        (9, 21, st3),
        (9, 20, st2),
        (8, 19, st3),
    ]
    for sx, sy, sc in scroll_pts:
        base.px(sx, sy, sc)
    base.px(5, 25, st0)
    base.px(10, 21, st0)

    # Main diagonal strut jutting out in 3/4 toward front-center torch collar
    strut_rows = [
        (22, 6, 9),
        (21, 6, 9),
        (20, 6, 9),
        (19, 6, 9),
        (18, 6, 9),
    ]
    for sy, x0, x1 in strut_rows:
        base.px(x0, sy, st0)
        base.px(x0 + 1, sy, st4)
        base.px(x0 + 2, sy, st2)
        base.px(x1, sy, st0)

    # --- Resin-Bound Oak Torch Tail Below Collar (y=18..24, x=6..9) ---
    base.px(7, 19, wd4)
    base.px(8, 19, wd2)
    base.px(7, 20, wd3)
    base.px(8, 20, wd2)
    base.px(7, 21, wd3)
    base.px(8, 21, wd1)
    base.px(7, 22, wd2)
    base.px(8, 22, wd1)
    base.px(6, 19, wd0)
    base.px(9, 19, wd0)
    base.px(6, 20, wd0)
    base.px(9, 20, wd0)
    base.px(6, 21, wd0)
    base.px(9, 21, wd0)
    # Iron pommel cap at bottom of torch shaft (y=23..24)
    base.px(7, 23, st4)
    base.px(8, 23, st2)
    base.px(6, 23, st0)
    base.px(9, 23, st0)
    base.px(7, 24, st0)
    base.px(8, 24, st0)

    # --- Heavy Iron Socket Collar at y=16..18 (top of static cell) ---
    base.hline(5, 10, 16, st0)
    base.px(5, 17, st0)
    base.px(6, 17, st5)
    base.px(7, 17, st4)
    base.px(8, 17, st3)
    base.px(9, 17, st2)
    base.px(10, 17, st0)
    base.hline(5, 10, 18, st0)
    base.px(6, 16, st4)
    base.px(7, 16, st3)
    base.px(8, 16, st2)
    base.px(9, 16, st1)

    # --- Flared Wrought-Iron Cresset Basket (y=11..15, x=3..12) ---
    # Lower basket cage ribs tapering into socket collar (y=14..15)
    base.hline(4, 11, 15, st0)
    base.px(5, 15, st4)
    base.px(6, 15, rc("maple", 2))
    base.px(7, 15, st3)
    base.px(8, 15, rc("red", 3))
    base.px(9, 15, st2)
    base.px(10, 15, st1)

    base.hline(3, 12, 14, st0)
    base.px(4, 14, st4)
    base.px(5, 14, rc("red", 3))
    base.px(6, 14, rc("orange", 4))
    base.px(7, 14, st3)
    base.px(8, 14, st2)
    base.px(9, 14, rc("red", 4))
    base.px(10, 14, rc("maple", 2))
    base.px(11, 14, st2)

    # 3/4 elliptical cresset rim (y=11..13, x=2..13) with forged iron prongs
    base.hline(4, 11, 11, st1)
    base.px(3, 12, st0)
    base.px(12, 12, st0)
    base.px(2, 11, st0)
    base.px(13, 11, st0)
    base.px(2, 12, st4)
    base.px(13, 12, st2)
    base.px(3, 13, st5)
    base.px(4, 13, st4)
    base.px(11, 13, st2)
    base.px(12, 13, st0)

    # --- 8-Frame Animated S-Curve Fire, Glowing Coals & Rim Catchlights ---
    tongue_offsets = [
        (-1, 0, 1),
        (0, -1, 1),
        (1, 0, 0),
        (1, 1, -1),
        (0, 1, -1),
        (-1, 1, 0),
        (-1, 0, 1),
        (0, -1, 0),
    ]
    spark_tracks = [
        [(6, 3), (9, 1)],
        [(6, 2), (10, 4)],
        [(7, 1), (9, 3)],
        [(8, 0), (9, 2)],
        [(5, 4), (8, 1)],
        [(5, 3), (9, 0)],
        [(6, 2), (10, 3)],
        [(6, 1), (9, 2)],
    ]

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / n_frames)
        pulse = math.sin(phase)

        # Animated red/orange coal bed visible inside 3/4 cresset rim (y=12..13)
        for cx_coal in range(4, 12):
            h_c = (hash2d(cx_coal, f, 31) + f) % 5
            if cx_coal in (6, 7, 8, 9):
                c_top = rc("yellow", 4) if h_c == 0 else (rc("orange", 5) if h_c <= 2 else rc("red", 4))
                c_bot = rc("orange", 4) if h_c <= 2 else rc("red", 3)
            else:
                c_top = rc("orange", 4) if h_c <= 1 else rc("red", 3)
                c_bot = rc("red", 3) if h_c <= 2 else rc("maple", 2)
            cv.px(cx_coal, 12, c_top)
            if 5 <= cx_coal <= 10:
                cv.px(cx_coal, 13, c_bot)

        # Front iron rim bars crossing in front of coal bed (3/4 depth)
        cv.px(4, 13, st4)
        cv.px(5, 13, st5 if pulse >= 0 else st4)
        cv.px(7, 13, st3)
        cv.px(8, 13, st2)
        cv.px(10, 13, st3 if pulse < 0 else st2)
        cv.px(11, 13, st2)

        # Multi-layered S-curve swaying flame rising from coal bed (base_y=11)
        draw_flame(cv, 7 + (1 if f in (2, 3) else 0), 11, 7, 9, f, n_frames, style="fire", seed=107)

        # Hand-sculpted secondary flame licks & white-hot pitch heart
        lx, mx, rx_off = tongue_offsets[f]
        cv.px(7, 11, rc("white", 6))
        cv.px(8, 11, rc("yellow", 5))
        cv.px(7 + mx, 10, rc("white", 6) if f % 2 == 0 else rc("yellow", 5))
        cv.px(6 + lx, 9, rc("yellow", 4))
        cv.px(9 + rx_off, 9, rc("orange", 4))
        cv.px(5 + lx, 8, rc("red", 3))
        cv.px(10 + rx_off, 8, rc("maple", 2))
        # Whipping upper crimson-orange tongue tip
        tip_x = 7 + int(round(math.sin(phase - 1.4) * 1.5))
        tip_y = 2 if f in (1, 2, 5, 6) else 3
        cv.px(tip_x, tip_y, rc("orange", 4) if f % 2 == 0 else rc("red", 4))
        cv.px(tip_x + (1 if f < 4 else -1), max(1, tip_y - 1), rc("maple", 2))

        # Pulsing warm firelight catchlights on wrought-iron cresset prongs (y=10..15)
        left_warm = rc("orange", 4) if f in (0, 1, 6, 7) else rc("yellow", 3)
        right_warm = rc("orange", 4) if f in (2, 3, 4, 5) else rc("cha", 5)
        cv.px(2, 10, st0)
        cv.px(3, 11, left_warm)
        cv.px(12, 11, right_warm)
        cv.px(13, 10, st0)
        # Subtle warm glint on upper iron rim bevel at y=14
        cv.px(4, 14, rc("cha", 5) if pulse > 0.3 else st4)
        cv.px(11, 14, rc("cha", 4) if pulse < -0.3 else st2)

        # Custom rising sparks above flame
        (s1x, s1y), (s2x, s2y) = spark_tracks[f]
        cv.px(s1x, s1y, rc("yellow", 5) if f % 2 == 0 else rc("orange", 5))
        cv.px(s2x, s2y, rc("red", 4) if f % 3 == 0 else rc("orange", 4))

        frames.append(cv)

    _assert_static_bottom_cell("bd-v4-torch-iron-wall", frames)
    save_png_kit("bd-v4-torch-iron-wall", frames, rep_frame=2)


# ==============================================================================
# 2. bd-v4-torch-wisp-wall (16x32, 8 frames, wall-mounted, NO ground shadow)
# ==============================================================================


def build_torch_wisp_wall() -> None:
    """Carved ancient silver-stone & dark bronze sconce with teal/gold filigree
    inlay and crescent cradle holding floating sapphire/cyan wisp fire + motes.
    """
    w, h, n_frames = 16, 32, 8
    base = Canvas(w, h)

    ib0 = rc("ibushi", 0)
    ib1 = rc("ibushi", 1)
    ib2 = rc("ibushi", 2)
    ib3 = rc("ibushi", 3)
    ib4 = rc("ibushi", 4)
    ib5 = rc("ibushi", 5)
    ib6 = rc("ibushi", 6)

    ch1 = rc("cha", 1)
    ch3 = rc("cha", 3)
    ch5 = rc("cha", 5)
    yl2 = rc("yellow", 2)
    yl3 = rc("yellow", 3)
    yl4 = rc("yellow", 4)
    tl2 = rc("teal", 2)
    tl3 = rc("teal", 3)
    tl4 = rc("teal", 4)
    tl5 = rc("teal", 5)

    # --- Carved Ancient Silver-Stone Sconce Plaque (y=16..30, x=4..11) ---
    plaque_rows = {
        16: (6, 9),
        17: (5, 10),
        18: (4, 11),
        19: (4, 11),
        20: (4, 11),
        21: (4, 11),
        22: (4, 11),
        23: (4, 11),
        24: (4, 11),
        25: (5, 10),
        26: (5, 10),
        27: (6, 9),
        28: (6, 9),
        29: (7, 8),
    }
    for y, (x0, x1) in plaque_rows.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y in (16, 29):
                base.px(x, y, ib0)
            elif y == 17:
                # Crisp 3/4 top bevel of carved silver-stone wall plaque
                base.px(x, y, ib6 if x <= 7 else ib4)
            elif x == x0 + 1 and y <= 25:
                base.px(x, y, ib5 if y <= 21 else ib4)
            elif x == x1 - 1 or y >= 26:
                base.px(x, y, ib2 if y <= 24 else ib1)
            else:
                # Smooth carved stone planes (left-lit -> right-shaded, zero noisy dither)
                base.px(x, y, ib4 if x <= 7 else ib3)

    # Gold/bronze filigree chevron inlay & glowing arcane teal rune channel on plaque
    base.px(6, 18, yl4)
    base.px(9, 18, yl3)
    base.px(5, 20, yl4)
    base.px(10, 20, yl2)
    base.px(6, 25, yl3)
    base.px(9, 25, yl2)
    # Recessed luminous rune sigil carved vertically down plaque center
    base.px(7, 19, tl4)
    base.px(8, 19, tl3)
    base.px(7, 20, tl5)
    base.px(8, 20, tl2)
    base.px(7, 24, tl3)
    base.px(8, 24, tl2)
    base.px(7, 27, ch5)
    base.px(8, 27, ch3)

    # --- Dark-Bronze Cantilever Arm & Finial Drop (y=16..24) ---
    base.px(6, 22, ch3)
    base.px(7, 22, yl3)
    base.px(8, 22, ch5)
    base.px(9, 22, ch1)
    base.px(7, 21, yl4)
    base.px(8, 21, ch3)
    base.px(7, 23, ch3)
    base.px(8, 23, ch1)

    # Neck pedestal joining static wall cell to upper crescent cradle (y=16..18)
    base.hline(5, 10, 16, ib0)
    base.px(6, 16, yl4)
    base.px(7, 16, ib5)
    base.px(8, 16, ib3)
    base.px(9, 16, yl2)
    base.px(6, 17, ch5)
    base.px(7, 17, yl3)
    base.px(8, 17, ch3)
    base.px(9, 17, ch1)

    # --- Sculpted Silver-Stone & Bronze Crescent Cradle (y=10..15, x=2..13) ---
    base.hline(4, 11, 15, ib0)
    base.px(5, 15, ib5)
    base.px(6, 15, yl4)
    base.px(7, 15, tl4)
    base.px(8, 15, tl3)
    base.px(9, 15, yl3)
    base.px(10, 15, ib2)

    base.hline(3, 12, 14, ib0)
    base.px(4, 14, ib6)
    base.px(5, 14, ib4)
    base.px(6, 14, ch5)
    base.px(7, 14, tl5)
    base.px(8, 14, tl4)
    base.px(9, 14, ch3)
    base.px(10, 14, ib3)
    base.px(11, 14, ib2)

    # Twin upward-curving crescent horns framing floating wisp (x=2..4 & x=11..13, y=10..13)
    base.px(2, 11, ib0)
    base.px(2, 12, ib0)
    base.px(2, 13, ib0)
    base.px(3, 10, ib0)
    base.px(3, 11, yl4)
    base.px(3, 12, ib6)
    base.px(3, 13, ib5)
    base.px(4, 11, ib0)
    base.px(4, 12, ib4)
    base.px(4, 13, yl3)

    base.px(13, 11, ib0)
    base.px(13, 12, ib0)
    base.px(13, 13, ib0)
    base.px(12, 10, ib0)
    base.px(12, 11, yl3)
    base.px(12, 12, ib4)
    base.px(12, 13, ib3)
    base.px(11, 11, ib0)
    base.px(11, 12, ib2)
    base.px(11, 13, yl2)

    # Recessed 3/4 arcane bowl interior (y=12..13, x=5..10) so hovering gap is clear
    for x in range(5, 11):
        base.px(x, 12, ib1)
        base.px(x, 13, ib2 if x >= 8 else ib3)

    # --- 8-Frame Floating Sapphire/Cyan Wisp Fire & Orbiting Mana Motes ---
    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / n_frames)

        # Gentle arcane levitation bob: hovers at y=10..11 above y=13 cradle!
        bob = 0 if f in (0, 1, 4, 5) else -1
        wisp_base_y = 11 + bob

        # Arcane rune glow inside cradle gem (y=13..14) + deep levitation shadow gap at y=12
        gem_core = rc("white", 6) if f % 4 == 0 else rc("glass", 6)
        gem_rim = rc("teal", 5) if f % 2 == 0 else rc("glass", 5)
        cv.px(7, 14, gem_core)
        cv.px(8, 14, gem_rim)
        cv.px(6, 13, ib3)
        cv.px(7, 13, rc("teal", 4) if bob == 0 else rc("blue", 3))
        cv.px(8, 13, rc("glass", 4) if bob == 0 else rc("blue", 2))
        cv.px(9, 13, ib2)
        for xg in range(6, 10):
            cv.px(xg, 12, rc("navy", 1) if xg in (7, 8) else ib1)

        # Core S-curve azure wisp body hovering cleanly above cradle
        draw_flame(cv, 7, wisp_base_y, 6, 8, f, n_frames, style="azure", seed=211)

        # Intertwining teal & sapphire spirit tendrils for rich mystical hue
        sway_mid = int(round(math.sin(phase - 0.9) * 1.2))
        sway_top = int(round(math.sin(phase - 2.1) * 1.6))
        cv.px(7, wisp_base_y - 1, rc("white", 6))
        cv.px(8, wisp_base_y - 1, rc("glass", 6))
        cv.px(7 + sway_mid, wisp_base_y - 3, rc("white", 6))
        cv.px(6 + sway_mid, wisp_base_y - 2, rc("teal", 5))
        cv.px(9 + sway_mid, wisp_base_y - 3, rc("teal", 4))
        cv.px(6 + sway_mid, wisp_base_y - 5, rc("teal", 4))
        cv.px(8 + sway_top, wisp_base_y - 6, rc("glass", 5))
        cv.px(7 + sway_top, wisp_base_y - 8, rc("blue", 4))
        cv.px(7 + sway_top, max(1, wisp_base_y - 9), rc("navy", 2))

        # Cyan/sapphire reflections dancing on inner edges of crescent horns
        cv.px(4, 12, rc("glass", 5) if f in (0, 1, 7) else rc("teal", 4))
        cv.px(11, 12, rc("glass", 5) if f in (3, 4, 5) else rc("blue", 4))
        cv.px(3, 10, rc("teal", 4) if f in (0, 7) else ib0)
        cv.px(12, 10, rc("teal", 4) if f in (3, 4) else ib0)

        # Three orbiting mana motes on tilted 3/4 elliptical paths (y=1..12)
        for m_idx, (rx_m, ry_m, cy_m, dir_s) in enumerate(
            ((4.8, 2.2, 8.0, 1.0), (3.8, 2.8, 5.0, -1.0), (2.6, 1.8, 2.5, 1.0))
        ):
            ang = dir_s * phase + m_idx * 2.1
            mx = int(round(7.5 + math.cos(ang) * rx_m))
            my = int(round(cy_m + math.sin(ang) * ry_m))
            my = max(1, min(12, my))
            mx = max(1, min(14, mx))
            in_front = math.sin(ang) >= 0.0
            mote_c = (
                rc("white", 6)
                if (in_front and (f + m_idx) % 3 == 0)
                else (rc("glass", 6) if in_front else rc("teal", 4))
            )
            if in_front:
                cv.px(mx, my, mote_c)
                if (f + m_idx) % 4 == 0 and 2 <= my <= 10 and 2 <= mx <= 13:
                    cv.px_if_empty(mx, my - 1, rc("blue", 4))
            else:
                cv.px_if_empty(mx, my, rc("blue", 3))

        frames.append(cv)

    _assert_static_bottom_cell("bd-v4-torch-wisp-wall", frames)
    save_png_kit("bd-v4-torch-wisp-wall", frames, rep_frame=2)


# ==============================================================================
# 3. bd-v4-torch-standing (16x32, 8 frames, land)
# ==============================================================================


def build_torch_standing() -> None:
    """Grounded contact shadow, stepped coursed stone plinth, banded oak/iron
    post, wide wrought-iron cresset cage at top (y=10..17) with glowing embers
    between iron bars, and 8-frame roaring campfire-orange flame above (y=1..11).
    """
    w, h, n_frames = 16, 32, 8
    base = Canvas(w, h)

    # 1. Grounded 2-step 3/4 contact shadow (shifted slightly down-right)
    draw_ground_shadow(
        base,
        cx=7.8,
        cy=29.2,
        rx=6.2,
        ry=2.2,
        outer=rc("pavement", 1),
        inner=rc("stone", 0),
    )

    sn0 = rc("stone", 0)
    sn1 = rc("stone", 1)
    sn2 = rc("stone", 2)
    sn3 = rc("stone", 3)
    sn4 = rc("stone", 4)
    sn5 = rc("stone", 5)
    sn6 = rc("stone", 6)

    wd0 = rc("wood", 0)
    wd1 = rc("wood", 1)
    wd2 = rc("wood", 2)
    wd3 = rc("wood", 3)
    wd4 = rc("wood", 4)
    wd5 = rc("wood", 5)

    st0 = rc("steel", 0)
    st1 = rc("steel", 1)
    st2 = rc("steel", 2)
    st3 = rc("steel", 3)
    st4 = rc("steel", 4)
    st5 = rc("steel", 5)

    # 2. Stepped Coursed Stone Plinth (y=23..30, x=3..12)
    # Lower broad stone base block (x=3..12, y=26..30)
    base.hline(4, 11, 26, sn0)
    base.px(3, 27, sn0)
    base.px(12, 27, sn0)
    # 3/4 sunlit horizontal stone top ledge (y=27)
    for x in range(4, 12):
        base.px(x, 27, sn6 if x <= 7 else (sn5 if x <= 9 else sn4))
    # Front vertical coursed ashlar face (y=28..29) + mortar joint at x=7 & x=10
    for y in (28, 29):
        base.px(3, y, sn0)
        base.px(12, y, sn0)
        for x in range(4, 12):
            if (y == 28 and x == 8) or (y == 29 and x in (6, 10)):
                base.px(x, y, sn1)  # staggered vertical mortar seam
            elif x <= 6:
                base.px(x, y, sn4 if y == 28 else sn3)
            elif x <= 9:
                base.px(x, y, sn3 if y == 28 else sn2)
            else:
                base.px(x, y, sn2 if y == 28 else sn1)
    base.hline(3, 12, 30, sn0)
    # Subtle moss touch in damp stone base corner
    base.px(4, 29, rc("moss", 2))
    base.px(5, 29, rc("moss", 3))

    # Upper chamfered stone plinth cap (x=4..11, y=23..26)
    base.hline(5, 10, 23, sn0)
    base.px(4, 24, sn0)
    base.px(11, 24, sn0)
    # Bright 3/4 top plane of upper plinth (y=24)
    for x in range(5, 11):
        base.px(x, 24, sn6 if x <= 7 else sn5)
    # Front bevel of upper plinth (y=25..26)
    base.px(4, 25, sn0)
    base.px(5, 25, sn4)
    base.px(6, 25, sn4)
    base.px(7, 25, sn3)
    base.px(8, 25, sn2)
    base.px(9, 25, sn3)
    base.px(10, 25, sn2)
    base.px(11, 25, sn0)
    base.hline(4, 11, 26, sn1)
    base.px(3, 26, sn0)
    base.px(12, 26, sn0)

    # 3. Banded Oak & Forged-Iron Post (x=6..9, y=17..24)
    for y in range(17, 24):
        base.px(5, y, wd0)
        base.px(6, y, wd5 if y % 3 != 0 else wd4)
        base.px(7, y, wd4 if y % 2 == 0 else wd3)
        base.px(8, y, wd2)
        base.px(9, y, wd1)
        base.px(10, y, wd0)

    # Two forged iron reinforcing bands at y=19 and y=22
    for by in (19, 22):
        base.px(5, by, st0)
        base.px(6, by, st5)
        base.px(7, by, st4)
        base.px(8, by, st3)
        base.px(9, by, st1)
        base.px(10, by, st0)

    # 4. Wide Wrought-Iron Cresset Cage (y=10..17, x=2..13)
    # Lower iron collar + glowing ember base at y=16..17 (inside static bottom cell!)
    base.hline(4, 11, 17, st0)
    base.px(5, 17, st4)
    base.px(6, 17, st5)
    base.px(7, 17, st3)
    base.px(8, 17, st2)
    base.px(9, 17, st2)
    base.px(10, 17, st1)

    base.hline(3, 12, 16, st0)
    base.px(4, 16, st4)
    base.px(5, 16, rc("maple", 2))
    base.px(6, 16, st4)
    base.px(7, 16, rc("red", 3))
    base.px(8, 16, rc("red", 2))
    base.px(9, 16, st2)
    base.px(10, 16, rc("maple", 1))
    base.px(11, 16, st1)

    # Upper cage ribs & middle hoop (y=10..15, x=2..13)
    base.hline(3, 12, 15, st0)
    base.px(3, 14, st0)
    base.px(12, 14, st0)
    base.px(2, 13, st0)
    base.px(13, 13, st0)
    base.px(2, 12, st0)
    base.px(13, 12, st0)
    base.px(2, 11, st4)
    base.px(13, 11, st2)
    base.px(2, 10, st0)
    base.px(13, 10, st0)
    # Back rim of 3/4 cresset basket (y=10..11)
    base.hline(4, 11, 10, st1)
    base.px(3, 11, st3)
    base.px(12, 11, st1)

    # --- 8-Frame Roaring Campfire-Orange Cresset Flame & Cage Embers ---
    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / n_frames)

        # Glowing logs/coals visible through iron cage bars (y=11..15)
        for y_c in range(11, 16):
            x_left = 3 if y_c <= 13 else 4
            x_right = 12 if y_c <= 13 else 11
            for x_c in range(x_left, x_right + 1):
                hv = (hash2d(x_c, y_c + f, 53) + f) % 6
                if y_c <= 12:
                    col = (
                        rc("yellow", 5)
                        if (5 <= x_c <= 10 and hv == 0)
                        else (rc("orange", 5) if hv <= 2 else rc("red", 4))
                    )
                elif y_c == 13:
                    col = rc("orange", 5) if hv <= 1 else (rc("red", 4) if hv <= 3 else rc("maple", 3))
                else:
                    col = rc("orange", 4) if hv == 0 else (rc("red", 3) if hv <= 3 else rc("maple", 2))
                cv.px(x_c, y_c, col)

        # Redraw front wrought-iron vertical ribs & middle hoop OVER glowing coals!
        # Middle horizontal forged band at y=13
        cv.px(3, 13, st4)
        cv.px(4, 13, st5 if f in (0, 1, 7) else st4)
        cv.px(11, 13, st3 if f in (3, 4, 5) else st2)
        cv.px(12, 13, st1)
        # Front vertical cage bars at x=4, 6, 9, 11 (with spiked tips at y=10..11)
        for bx, b_hi, b_lo in ((4, st5, st4), (6, st4, st3), (9, st3, st2), (11, st2, st1)):
            cv.px(bx, 11, rc("orange", 4) if (bx in (6, 9) and f % 2 == (bx % 2)) else b_hi)
            cv.px(bx, 12, b_hi)
            cv.px(bx, 13, b_hi)
            cv.px(bx, 14, b_lo)
            cv.px(bx, 15, st0 if bx in (4, 11) else b_lo)
        # Spiked rim finials along front lip
        cv.px(5, 10, st0)
        cv.px(10, 10, st0)

        # Roaring campfire-orange flame above cresset (y=1..11, width=9)
        draw_flame(cv, 7 + (1 if f in (1, 2, 3) else 0), 11, 9, 10, f, n_frames, style="fire", seed=313)

        # Extra broad roaring shoulder tongues & bright white-yellow blaze core
        sway = int(round(math.sin(phase - 0.8) * 1.3))
        cv.hline(6, 9, 11, rc("yellow", 5))
        cv.px(7, 10, rc("white", 6))
        cv.px(8, 10, rc("white", 6) if f % 2 == 0 else rc("yellow", 5))
        cv.px(5 + sway, 9, rc("orange", 5))
        cv.px(10 + sway, 9, rc("orange", 4))
        cv.px(4 + max(-1, sway), 8, rc("red", 3))
        cv.px(11 + min(1, sway), 8, rc("maple", 2))
        # Twin upper roaring flame licks (y=1..4)
        lick_l = 6 + int(round(math.sin(phase) * 1.2))
        lick_r = 9 + int(round(math.cos(phase) * 1.2))
        cv.px(lick_l, 3 - (f % 2), rc("orange", 4))
        cv.px(lick_l, 2 - (f % 2), rc("red", 3))
        cv.px(lick_r, 4 - ((f + 1) % 2), rc("orange", 4))
        cv.px(lick_r, 3 - ((f + 1) % 2), rc("maple", 2))

        frames.append(cv)

    _assert_static_bottom_cell("bd-v4-torch-standing", frames)
    save_png_kit("bd-v4-torch-standing", frames, rep_frame=2)


# ==============================================================================
# 4. bd-v4-brazier-bronze (16x32, 8 frames, land)
# ==============================================================================


def build_brazier_bronze() -> None:
    """Grounded shadow, three clawed antique-bronze tripod legs, wide 3/4
    hemispherical hammered bronze basin with boss rivets & side ring handles,
    elliptical red-hot coal bed, and 8-frame dancing ritual fire & embers.
    """
    w, h, n_frames = 16, 32, 8
    base = Canvas(w, h)

    # 1. Grounded 2-step 3/4 contact shadow
    draw_ground_shadow(
        base,
        cx=7.8,
        cy=29.1,
        rx=6.7,
        ry=2.3,
        outer=rc("pavement", 1),
        inner=rc("cha", 0),
    )

    ch0 = rc("cha", 0)
    ch1 = rc("cha", 1)
    ch2 = rc("cha", 2)
    ch3 = rc("cha", 3)
    ch4 = rc("cha", 4)
    ch5 = rc("cha", 5)
    ch6 = rc("cha", 6)

    fw2 = rc("floorwood", 2)
    fw3 = rc("floorwood", 3)
    fw4 = rc("floorwood", 4)
    fw5 = rc("floorwood", 5)

    yl2 = rc("yellow", 2)
    yl3 = rc("yellow", 3)
    yl4 = rc("yellow", 4)
    yl5 = rc("yellow", 5)

    # 2. Lower Bronze Stretcher Ring connecting tripod legs (y=24..25, x=4..11)
    base.hline(4, 11, 24, ch3)
    base.hline(4, 11, 25, ch0)
    base.px(5, 24, fw4)
    base.px(6, 24, ch4)
    base.px(9, 24, ch2)
    base.px(10, 24, ch1)

    # 3. Three Clawed Antique-Bronze Tripod Legs (y=21..30)
    # Left splayed leg + lion claw foot (x=1..5, y=21..29)
    left_leg = [
        (4, 21, ch5), (5, 21, ch3), (3, 21, ch0),
        (3, 22, yl3), (4, 22, ch5), (5, 22, ch0), (2, 22, ch0),
        (3, 23, fw4), (4, 23, ch3), (2, 23, ch0), (5, 23, ch0),
        (2, 24, ch5), (3, 24, ch4), (1, 24, ch0),
        (2, 25, ch5), (3, 25, ch2), (1, 25, ch0), (4, 25, ch0),
        (2, 26, fw4), (3, 26, ch2), (1, 26, ch0), (4, 26, ch0),
        (2, 27, ch4), (3, 27, ch2), (1, 27, ch0), (4, 27, ch0),
        # Sculpted 3-toe bronze claw foot (y=28..29)
        (1, 28, yl3), (2, 28, ch5), (3, 28, ch3), (4, 28, ch0),
        (1, 29, ch0), (2, 29, ch0), (3, 29, ch0),
    ]
    for lx, ly, lc in left_leg:
        base.px(lx, ly, lc)

    # Right splayed leg + claw foot in warm shadow (x=10..14, y=21..29)
    right_leg = [
        (10, 21, ch3), (11, 21, ch2), (12, 21, ch0),
        (11, 22, ch4), (12, 22, ch2), (10, 22, ch0), (13, 22, ch0),
        (11, 23, ch3), (12, 23, fw2), (10, 23, ch0), (13, 23, ch0),
        (12, 24, ch3), (13, 24, ch1), (14, 24, ch0),
        (12, 25, ch3), (13, 25, ch1), (11, 25, ch0), (14, 25, ch0),
        (12, 26, fw3), (13, 26, ch1), (11, 26, ch0), (14, 26, ch0),
        (12, 27, ch2), (13, 27, ch1), (11, 27, ch0), (14, 27, ch0),
        # Right bronze claw foot (y=28..29)
        (11, 28, ch0), (12, 28, ch3), (13, 28, ch4), (14, 28, yl2),
        (12, 29, ch0), (13, 29, ch0), (14, 29, ch0),
    ]
    for rx_p, ry_p, rc_p in right_leg:
        base.px(rx_p, ry_p, rc_p)

    # Center-front leg stepping forward in 3/4 depth (x=6..9, y=22..30)
    front_leg = [
        (6, 22, ch0), (7, 22, yl4), (8, 22, ch5), (9, 22, ch0),
        (6, 23, ch0), (7, 23, fw5), (8, 23, ch4), (9, 23, ch0),
        (6, 24, ch0), (7, 24, ch5), (8, 24, ch3), (9, 24, ch0),
        (6, 25, ch0), (7, 25, fw4), (8, 25, ch3), (9, 25, ch0),
        (6, 26, ch0), (7, 26, ch4), (8, 26, ch2), (9, 26, ch0),
        (6, 27, ch0), (7, 27, ch4), (8, 27, ch2), (9, 27, ch0),
        (6, 28, ch0), (7, 28, yl3), (8, 28, ch4), (9, 28, ch0),
        (6, 29, ch5), (7, 29, yl4), (8, 29, ch5), (9, 29, ch2),
        (6, 30, ch0), (7, 30, ch0), (8, 30, ch0), (9, 30, ch0),
    ]
    for fx, fy, fc in front_leg:
        base.px(fx, fy, fc)

    # 4. Wide 3/4 Hemispherical Hammered Bronze Basin (y=12..22, x=1..14)
    # Lower bowl belly (y=16..22 — completely static inside lower cell!)
    bowl_spans = {
        16: (2, 13),
        17: (2, 13),
        18: (2, 13),
        19: (3, 12),
        20: (4, 11),
        21: (5, 10),
        22: (6, 9),
    }
    for y, (x0, x1) in bowl_spans.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 22:
                base.px(x, y, ch0)
                continue
            # Spherical 3/4 bronze shading + hammered facet micro-variation
            nx = (x - 7.5) / 6.0
            ny = (y - 16.5) / 5.5
            light = -nx * 0.72 - ny * 0.58
            facet = (hash2d(x, y, 73) % 3) - 1
            if light > 0.35:
                col = yl3 if (y <= 17 and x <= 5) else ch6
            elif light > 0.08:
                col = fw4 if facet > 0 else ch5
            elif light > -0.22:
                col = ch4 if facet >= 0 else fw3
            elif light > -0.50:
                col = ch3 if facet >= 0 else ch2
            else:
                col = ch1
            base.px(x, y, col)

    # Decorative raised bronze boss rivets around bowl waist (y=17..18)
    for bx, b_col in ((4, yl4), (7, yl4), (10, yl3)):
        base.px(bx, 17, b_col)
        base.px(bx, 18, ch1)
    # Twin hanging bronze ring handles on left & right flanks (x=1 & x=14, y=16..19)
    base.px(1, 16, ch4)
    base.px(1, 17, yl3)
    base.px(1, 18, ch4)
    base.px(1, 19, ch0)
    base.px(14, 16, ch2)
    base.px(14, 17, ch3)
    base.px(14, 18, ch1)
    base.px(14, 19, ch0)

    # Rolled upper bronze rim at y=12..15 (x=1..14)
    base.hline(4, 11, 12, ch0)
    base.px(2, 13, ch0)
    base.px(3, 13, ch4)
    base.px(12, 13, ch2)
    base.px(13, 13, ch0)
    base.px(1, 14, ch0)
    base.px(2, 14, yl3)
    base.px(13, 14, ch3)
    base.px(14, 14, ch0)
    base.px(1, 15, ch0)
    base.px(2, 15, ch5)
    base.px(3, 15, yl4)
    base.px(12, 15, ch3)
    base.px(13, 15, ch2)
    base.px(14, 15, ch0)

    # --- 8-Frame Glowing Red-Hot Coal Bed & Dancing Ritual Fire ---
    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / n_frames)

        # Wide 3/4 elliptical bed of red-hot coals (x=3..12, y=13..15)
        for y_c, (xa, xb) in ((13, (4, 11)), (14, (3, 12)), (15, (4, 11))):
            for x_c in range(xa, xb + 1):
                hv = (hash2d(x_c * 3, y_c + f, 97) + f) % 6
                dist_center = abs(x_c - 7.5)
                if dist_center <= 2.2 and y_c == 14:
                    col = yl5 if hv == 0 else (rc("orange", 5) if hv <= 3 else rc("red", 4))
                elif dist_center <= 3.6:
                    col = rc("orange", 5) if hv == 0 else (rc("red", 4) if hv <= 3 else rc("maple", 2))
                else:
                    col = rc("red", 4) if hv <= 1 else (rc("red", 3) if hv <= 3 else rc("maple", 2))
                cv.px(x_c, y_c, col)

        # Crisp front rolled bronze lip crossing at y=15 (x=4..11) for strong 3/4 rim!
        for x_r in range(4, 12):
            if x_r <= 6:
                cv.px(x_r, 15, yl4 if (x_r == 5 and f % 2 == 0) else ch6)
            elif x_r <= 9:
                cv.px(x_r, 15, fw4 if f in (1, 2, 5, 6) else ch5)
            else:
                cv.px(x_r, 15, ch4)

        # Warm firelight glints pulsing on rear/side bronze lip (y=12..14)
        cv.px(2, 14, yl4 if f in (0, 1, 7) else yl3)
        cv.px(13, 14, fw4 if f in (3, 4, 5) else ch3)

        # Dancing ritual fire rising from center of coal bed (base_y=13, width=7, height=11)
        draw_flame(cv, 7 + (1 if f in (2, 3) else 0), 13, 7, 11, f, n_frames, style="fire", seed=419)

        # Keep outer ring of glowing red-hot coals visibly exposed at (3..5, 14) & (10..12, 14)
        cv.px(3, 14, rc("maple", 2) if f % 2 == 0 else rc("red", 3))
        cv.px(4, 14, rc("red", 4) if f % 3 != 0 else rc("orange", 5))
        cv.px(5, 14, rc("orange", 5) if f % 2 == 0 else rc("red", 4))
        cv.px(10, 14, rc("orange", 5) if f % 2 == 1 else rc("red", 4))
        cv.px(11, 14, rc("red", 4) if f % 3 != 1 else rc("maple", 3))
        cv.px(12, 14, rc("maple", 2) if f % 2 == 1 else rc("red", 3))

        # Twin flanking ritual flame tongues arcing up from y=12..8
        sway_l = int(round(math.sin(phase + 1.1) * 1.0))
        sway_r = int(round(math.cos(phase - 0.7) * 1.0))
        cv.px(5 + sway_l, 12, rc("orange", 5))
        cv.px(4 + sway_l, 11, rc("orange", 4))
        cv.px(4 + sway_l, 10, rc("red", 4))
        cv.px(5 + sway_l, 9, rc("red", 3))
        cv.px(5 + sway_l, 8, rc("maple", 2))
        cv.px(10 + sway_r, 12, rc("orange", 5))
        cv.px(11 + sway_r, 11, rc("orange", 4))
        cv.px(11 + sway_r, 10, rc("red", 3))
        cv.px(10 + sway_r, 9, rc("maple", 2))
        # Intense white-gold central heart right on top of center coals (y=12..13)
        cv.px(7, 13, rc("white", 6))
        cv.px(8, 13, rc("yellow", 5))
        cv.px(7 + (1 if f in (2, 3, 4) else 0), 12, rc("white", 6))

        # Extra ritual ember sparks floating high (y=1..5)
        emb_x = 6 + ((f * 3) % 5)
        emb_y = 4 - (f % 4)
        cv.px(emb_x, emb_y, rc("yellow", 5) if f % 2 == 0 else rc("orange", 5))

        frames.append(cv)

    _assert_static_bottom_cell("bd-v4-brazier-bronze", frames)
    save_png_kit("bd-v4-brazier-bronze", frames, rep_frame=2)


# ==============================================================================
# 5. bd-v4-brazier-elven (16x32, 8 frames, land)
# ==============================================================================


def build_brazier_elven() -> None:
    """elven_journey/Elven sanctuary white-marble fluted pedestal with gold trim & leaf
    reliefs, carved lotus-petal basin (y=11..17), and 8-frame ethereal golden-teal
    mana flame + rising starlight motes.
    """
    w, h, n_frames = 16, 32, 8
    base = Canvas(w, h)

    # 1. Grounded soft sanctuary contact shadow
    draw_ground_shadow(
        base,
        cx=7.8,
        cy=29.2,
        rx=6.2,
        ry=2.2,
        outer=rc("pavement", 1),
        inner=rc("stone", 1),
    )

    cw0 = rc("coolwhite", 0)
    cw1 = rc("coolwhite", 1)
    cw2 = rc("coolwhite", 2)
    cw3 = rc("coolwhite", 3)
    cw4 = rc("coolwhite", 4)
    cw5 = rc("coolwhite", 5)

    wh3 = rc("white", 3)
    wh4 = rc("white", 4)
    wh5 = rc("white", 5)
    wh6 = rc("white", 6)
    sn1 = rc("stone", 1)

    yl1 = rc("yellow", 1)
    yl2 = rc("yellow", 2)
    yl3 = rc("yellow", 3)
    yl4 = rc("yellow", 4)
    yl5 = rc("yellow", 5)

    # 2. Stepped Octagonal White-Marble Sanctuary Plinth (y=25..30, x=2..13)
    base.hline(4, 11, 25, cw0)
    base.px(3, 26, cw0)
    base.px(12, 26, cw0)
    # 3/4 sunlit white-marble upper step plane (y=26)
    for x in range(4, 12):
        base.px(x, 26, wh6 if x <= 7 else (cw5 if x <= 9 else cw4))

    # Gilded sanctuary molding band at y=27
    base.px(2, 27, cw0)
    base.px(3, 27, yl4)
    base.px(4, 27, yl5)
    base.px(5, 27, yl4)
    base.px(6, 27, yl4)
    base.px(7, 27, yl3)
    base.px(8, 27, yl3)
    base.px(9, 27, yl3)
    base.px(10, 27, yl2)
    base.px(11, 27, yl2)
    base.px(12, 27, yl1)
    base.px(13, 27, sn1)

    # Sculpted marble base front faces (y=28..29) + bottom contour (y=30)
    for y in (28, 29):
        base.px(2, y, cw0)
        base.px(13, y, sn1)
        for x in range(3, 13):
            if x <= 5:
                base.px(x, y, wh6 if y == 28 else wh5)
            elif x <= 8:
                base.px(x, y, wh5 if y == 28 else cw4)
            elif x <= 10:
                base.px(x, y, cw3 if y == 28 else cw2)
            else:
                base.px(x, y, cw2 if y == 28 else cw1)
    # Center golden leaf/fleur emblem on plinth front
    base.px(7, 28, yl4)
    base.px(8, 28, yl3)
    base.hline(3, 12, 30, sn1)

    # 3. Fluted White-Marble Column Shaft with Gold Collars & Leaf Relief (y=18..25)
    # Lower gold astragal ring at y=24..25
    base.px(4, 24, cw0)
    base.px(5, 24, yl5)
    base.px(6, 24, yl4)
    base.px(7, 24, yl4)
    base.px(8, 24, yl3)
    base.px(9, 24, yl3)
    base.px(10, 24, yl2)
    base.px(11, 24, sn1)

    # Vertical marble flutes (y=19..23, x=4..11)
    for y in range(19, 24):
        base.px(4, y, cw0)
        base.px(5, y, wh6)   # Sunlit left flute ridge
        base.px(6, y, cw3)   # Flute hollow
        base.px(7, y, wh5)   # Center-left flute ridge
        base.px(8, y, cw2)   # Flute hollow
        base.px(9, y, wh4)   # Center-right ridge
        base.px(10, y, cw1)  # Shaded right edge
        base.px(11, y, sn1)

    # Delicate gold elven leaf relief clasping middle of column (y=20..22)
    base.px(6, 21, yl4)
    base.px(7, 20, yl5)
    base.px(7, 21, yl4)
    base.px(8, 21, yl3)
    base.px(8, 22, yl2)

    # Upper gold capital collar at y=18
    base.px(4, 18, cw0)
    base.px(5, 18, yl5)
    base.px(6, 18, yl4)
    base.px(7, 18, yl4)
    base.px(8, 18, yl3)
    base.px(9, 18, yl2)
    base.px(10, 18, yl2)
    base.px(11, 18, sn1)

    # 4. Carved Lotus-Petal Sanctuary Basin (y=11..17, x=1..14)
    # Lower lotus calyx (y=16..17 — static inside lower cell!)
    base.hline(3, 12, 17, cw0)
    base.px(4, 17, wh5)
    base.px(5, 17, yl4)
    base.px(6, 17, wh6)
    base.px(7, 17, cw4)
    base.px(8, 17, wh4)
    base.px(9, 17, yl3)
    base.px(10, 17, cw2)
    base.px(11, 17, sn1)

    base.px(2, 16, cw0)
    base.px(3, 16, wh6)
    base.px(4, 16, wh5)
    base.px(5, 16, yl5)
    base.px(6, 16, wh6)
    base.px(7, 16, wh5)
    base.px(8, 16, cw4)
    base.px(9, 16, wh4)
    base.px(10, 16, yl3)
    base.px(11, 16, cw3)
    base.px(12, 16, cw2)
    base.px(13, 16, sn1)

    # Upper flaring lotus petals (y=11..15, x=1..14)
    base.px(1, 13, cw0)
    base.px(1, 14, cw0)
    base.px(2, 12, cw0)
    base.px(2, 13, yl5)
    base.px(2, 14, wh6)
    base.px(2, 15, cw0)
    base.px(3, 15, wh6)
    base.px(14, 13, sn1)
    base.px(14, 14, sn1)
    base.px(13, 12, sn1)
    base.px(13, 13, yl3)
    base.px(13, 14, cw3)
    base.px(13, 15, sn1)
    base.px(12, 15, cw2)
    # Rear lotus crown tips (y=11..12)
    base.hline(4, 11, 11, cw1)
    base.px(3, 12, yl4)
    base.px(12, 12, yl2)

    # --- 8-Frame Ethereal Golden-Teal Mana Flame & Starlight Motes ---
    sparkle_sites = [
        (5, 3, 2),
        (10, 2, 1),
        (6, 1, 2),
        (9, 4, 1),
        (4, 4, 1),
        (10, 2, 2),
        (6, 2, 1),
        (9, 1, 2),
    ]

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / n_frames)

        # Luminous mana crystal & golden-teal ember bed inside 3/4 lotus bowl (y=12..14)
        for y_m, (xa, xb) in ((12, (4, 11)), (13, (3, 12)), (14, (4, 11))):
            for x_m in range(xa, xb + 1):
                hv = (hash2d(x_m * 5, y_m + f, 131) + f) % 6
                if 6 <= x_m <= 9 and y_m == 13:
                    col = wh6 if hv == 0 else (yl5 if hv <= 2 else rc("teal", 5))
                elif hv <= 1:
                    col = yl4
                elif hv <= 4:
                    col = rc("teal", 5) if y_m <= 13 else rc("teal", 4)
                else:
                    col = rc("teal", 3)
                cv.px(x_m, y_m, col)

        # Front overlapping gilded marble lotus petals along y=14..15 (3/4 rim!)
        # Petal tips at x=4, 7, 11 rising to y=14 with gold edges
        for px_p, p_hi, p_mid in ((4, yl5, wh6), (7, yl5, wh5), (10, yl4, cw4)):
            cv.px(px_p, 14, p_hi)
            cv.px(px_p, 15, p_mid)
        cv.px(5, 15, wh6)
        cv.px(6, 15, yl4)
        cv.px(8, 15, cw4)
        cv.px(9, 15, yl3)
        cv.px(11, 15, cw3)

        # Ethereal golden-teal mana flame (base_y=12, width=7, height=10)
        draw_flame(cv, 7, 12, 7, 10, f, n_frames, style="elven", seed=521)

        # Keep outer 3/4 mana crystal bed visibly glowing inside lotus petals (x=3..4 & x=11..12, y=13)
        cv.px(3, 13, rc("teal", 4) if f % 2 == 0 else rc("teal", 5))
        cv.px(4, 13, yl4 if f % 3 == 0 else rc("teal", 5))
        cv.px(11, 13, yl4 if f % 3 == 1 else rc("teal", 4))
        cv.px(12, 13, rc("teal", 3) if f % 2 == 0 else rc("teal", 4))

        # Hand-sculpted intertwined soul_sanctuary gold & radiant teal ribbons + pure white heart
        sway_a = int(round(math.sin(phase - 0.7) * 1.3))
        sway_b = int(round(math.cos(phase - 1.2) * 1.2))
        cv.px(7, 12, wh6)
        cv.px(8, 12, wh6)
        cv.px(7, 11, wh6)
        cv.px(8, 11, yl5)
        # Golden ascending ribbon
        cv.px(6 + sway_a, 10, yl5)
        cv.px(7 + sway_a, 8, yl5)
        cv.px(8 + sway_a, 6, yl4)
        cv.px(7 + sway_a, 4, yl5 if f % 2 == 0 else rc("teal", 5))
        # Teal mana counter-spiral ribbon
        cv.px(9 + sway_b, 10, rc("teal", 5))
        cv.px(8 + sway_b, 9, rc("teal", 4))
        cv.px(6 + sway_b, 7, rc("teal", 5))
        cv.px(7 + sway_b, 5, rc("teal", 4))
        cv.px(7 + sway_b, 3, rc("teal", 3))

        # Rising starlight motes & delicate sanctuary glint
        s_x, s_y, s_str = sparkle_sites[f]
        draw_sparkle(
            cv,
            s_x,
            s_y,
            s_str,
            core=wh6,
            arm=rc("teal", 5) if f % 2 == 0 else yl4,
        )
        # Secondary high starlight dust mote
        mote_y = 1 + ((f * 2) % 5)
        mote_x = 10 if f < 4 else 5
        cv.px_if_empty(mote_x, mote_y, yl5 if f % 3 == 0 else rc("teal", 5))

        frames.append(cv)

    _assert_static_bottom_cell("bd-v4-brazier-elven", frames)
    save_png_kit("bd-v4-brazier-elven", frames, rep_frame=2)


# ==============================================================================
# 6. bd-v4-candles-altar (16x16, 8 frames, land)
# ==============================================================================


def _draw_beeswax_pillar(
    cv: Canvas,
    x0: int,
    top_y: int,
    bot_y: int,
    *,
    drip_side: int,
    shaded: bool = False,
) -> None:
    """Sculpt a 3px-wide 3/4 beeswax pillar candle with soft kinari/wood contour,
    cylindrical cream shading, pooled base wax, dripping rivulet, and dark wick.
    """
    cr2 = rc("cream", 2)
    cr3 = rc("cream", 3)
    cr4 = rc("cream", 4)
    cr5 = rc("cream", 5)
    cr6 = rc("cream", 6)
    kn0 = rc("kinari", 0)
    wd0 = rc("wood", 0)

    c_left = cr5 if not shaded else cr4
    c_mid = cr6 if not shaded else cr5
    c_right = cr3 if not shaded else cr2

    for y in range(top_y, bot_y + 1):
        if y == top_y:
            # 3/4 elliptical cupped wax top
            cv.px(x0, y, c_left)
            cv.px(x0 + 1, y, c_mid)
            cv.px(x0 + 2, y, cr4 if not shaded else cr3)
        elif y == bot_y:
            # Melted pooled beeswax foot sitting in altar tray
            cv.px(x0, y, cr4)
            cv.px(x0 + 1, y, c_left)
            cv.px(x0 + 2, y, cr2)
        else:
            cv.px(x0, y, c_left)
            cv.px(x0 + 1, y, c_mid if y <= top_y + 2 else cr4)
            cv.px(x0 + 2, y, c_right)

    # Soft material-colored separation contour on outer vertical edges where empty
    for y in range(top_y + 1, bot_y):
        cv.px_if_empty(x0 - 1, y, kn0)
        cv.px_if_empty(x0 + 3, y, kn0 if y < bot_y - 1 else wd0)

    # Melted beeswax rivulet bead dripping down one side
    drip_x = x0 if drip_side <= 0 else x0 + 2
    drip_len = min(3, max(1, (bot_y - top_y) // 2))
    for dy in range(1, drip_len + 1):
        cv.px(drip_x, top_y + dy, cr6 if drip_side <= 0 else cr4)

    # Charred cotton wick poking 1px above cupped wax rim
    cv.px(x0 + 1, top_y - 1, wd0)


def build_candles_altar() -> None:
    """Grounded stone/brass altar tray holding 5 staggered melted beeswax pillar
    candles whose 5 tiny flames flicker out-of-phase across 8 frames with warm
    subsurface wax-rim glow.
    """
    w, h, n_frames = 16, 16, 8
    base = Canvas(w, h)

    # 1. Grounded contact shadow beneath stone/brass tray (y=13..15)
    draw_ground_shadow(
        base,
        cx=7.8,
        cy=13.8,
        rx=6.8,
        ry=1.6,
        outer=rc("pavement", 1),
        inner=rc("stone", 0),
    )

    ch0 = rc("cha", 0)
    ch1 = rc("cha", 1)
    ch2 = rc("cha", 2)
    ch4 = rc("cha", 4)
    ch5 = rc("cha", 5)
    ch6 = rc("cha", 6)
    sn0 = rc("stone", 0)
    sn2 = rc("stone", 2)
    sn3 = rc("stone", 3)
    yl3 = rc("yellow", 3)
    yl4 = rc("yellow", 4)

    # 2. 3/4 Carved Stone Base & Hammered Antique-Brass Altar Tray (x=1..14, y=11..14)
    # Stone foot rim at y=14
    base.hline(3, 12, 14, sn0)
    for x in range(4, 11):
        base.px(x, 14, sn3 if x <= 6 else (sn2 if x <= 9 else sn0))

    # Recessed dark tray interior at y=11..12
    base.hline(2, 13, 11, ch1)
    base.px(1, 12, ch0)
    base.px(14, 12, ch0)
    for x in range(2, 14):
        base.px(x, 12, ch2 if x <= 7 else ch1)

    # Rolled antique-brass front tray lip at y=13 (x=1..14)
    base.px(1, 13, ch0)
    base.px(2, 13, ch5)
    base.px(3, 13, yl4)
    base.px(4, 13, yl4)
    base.px(5, 13, ch6)
    base.px(6, 13, ch5)
    base.px(7, 13, yl3)
    base.px(8, 13, ch5)
    base.px(9, 13, ch4)
    base.px(10, 13, ch4)
    base.px(11, 13, ch2)
    base.px(12, 13, ch2)
    base.px(13, 13, ch1)
    base.px(14, 13, ch0)

    # 3. Five Staggered Beeswax Pillar Candles (back-to-front painter's order!)
    # (x0, top_y, bot_y, drip_side, shaded, phase_offset)
    # Wick centers: x = 3, 6, 8, 10, 13 — every flame cleanly separated!
    candles_spec = [
        # Back-center-left tallest sanctuary pillar (wick x=6, y=4)
        (5, 5, 11, -1, False, 0),
        # Back-right medium-tall pillar (wick x=10, y=5)
        (9, 6, 11, 1, False, 3),
        # Mid-left pillar (wick x=3, y=6)
        (2, 7, 12, -1, False, 5),
        # Mid-right shorter pillar (wick x=13, y=7)
        (12, 8, 12, 1, True, 1),
        # Front-center stout votive overlapping in foreground (wick x=8, y=8)
        (7, 9, 12, -1, False, 6),
    ]

    for x0, top_y, bot_y, drip_side, shaded, _ in candles_spec:
        _draw_beeswax_pillar(base, x0, top_y, bot_y, drip_side=drip_side, shaded=shaded)

    # Re-ensure crisp separation contour around foreground central votive (x=7..9, y=9..12)
    base.px(6, 10, rc("kinari", 0))
    base.px(6, 11, rc("wood", 0))
    base.px(10, 10, rc("kinari", 0))
    base.px(10, 11, rc("wood", 0))
    # Pooled melted wax droplets on brass tray surface
    base.px(5, 12, rc("cream", 5))
    base.px(11, 12, rc("cream", 3))

    # --- 8-Frame Out-of-Phase Candle Flame Flicker & Subsurface Wax Rim Glow ---
    # 8-step micro-flame choreography: (tip_dx, height_px, rim_hot)
    flame_states = [
        (0, 3, True),    # Tall steady teardrop
        (0, 4, True),    # Stretched bright puff
        (1, 3, False),   # Breeze lean right
        (1, 2, False),   # Low crouch right
        (0, 3, True),    # Recover upright
        (-1, 3, False),  # Breeze lean left
        (-1, 2, False),  # Low crouch left
        (0, 3, True),    # Steady warm glow
    ]

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()

        for x0, top_y, _bot_y, _drip, shaded, offset in candles_spec:
            st_idx = (f + offset) % n_frames
            dx, fh, rim_hot = flame_states[st_idx]
            wx = x0 + 1
            wy = top_y - 1  # Wick position

            # Warm subsurface beeswax rim glow pulsing with flame height
            if rim_hot:
                cv.px(x0, top_y, rc("cream", 6))
                cv.px(wx, top_y, rc("yellow", 5))
                cv.px(x0 + 2, top_y, rc("cream", 5) if not shaded else rc("cream", 4))
            else:
                cv.px(wx, top_y, rc("cream", 6) if not shaded else rc("cream", 5))

            # Sculpt crisp 1x-readable miniature candle flame above wick
            # Base core right on top of wick
            cv.px(wx, wy, rc("white", 6) if rim_hot else rc("yellow", 5))
            if fh == 2:
                cv.px(wx + dx, wy - 1, rc("orange", 4))
                if dx == 0:
                    cv.px_if_empty(wx, wy - 2, rc("red", 3))
            elif fh == 3:
                cv.px(wx, wy - 1, rc("yellow", 5))
                if dx != 0:
                    cv.px_if_empty(wx + dx, wy - 1, rc("orange", 4))
                cv.px(wx + dx, wy - 2, rc("orange", 4) if rim_hot else rc("red", 3))
            else:  # fh == 4 (tallest puff, clamped cleanly inside 16x16 canvas)
                cv.px(wx, wy - 1, rc("yellow", 5))
                cv.px(wx + dx, wy - 2, rc("orange", 4))
                if wy - 3 >= 0:
                    cv.px(wx + dx, wy - 3, rc("red", 3))

        # Subtle warm candlelight shimmer dancing on front brass tray lip (y=13)
        glint_x = 3 + (f % 6)
        cv.px(glint_x, 13, rc("yellow", 5) if f % 2 == 0 else rc("yellow", 4))

        frames.append(cv)

    save_png_kit("bd-v4-candles-altar", frames, rep_frame=2)


# ==============================================================================
# Entry Point
# ==============================================================================


def build_all() -> None:
    build_torch_iron_wall()
    build_torch_wisp_wall()
    build_torch_standing()
    build_brazier_bronze()
    build_brazier_elven()
    build_candles_altar()


if __name__ == "__main__":
    build_all()
