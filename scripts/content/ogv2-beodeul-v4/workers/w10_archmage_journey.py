#!/usr/bin/env python3
"""Worker W10 — Pack G (`beodeul-ogv2-v4`): 『천년 마법사 여정』 Magic & Continental Journey Props.

Assigned 5 Sprites:
1. `bd-v4-grimoire-lectern`  (2x2 = 32x32px, 12 frames, land)
2. `bd-v4-mage-staff-rack`   (2x2 = 32x32px,  8 frames, land)
3. `bd-v4-journey-wagon`     (3x2 = 48x32px,  1 frame,  land)
4. `bd-v4-northern-waystone` (1x2 = 16x32px,  1 frame,  land)
5. `bd-v4-flower-grave-stone`(2x2 = 32x32px, 12 frames, land)

Strictly locked to `fable-city.json` (`pv=0, av=0, #000000=0px`), material-native
dark contours only, crisp 3/4 top-down perspective, and ZERO text/letters.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

WORKER_DIR = Path(__file__).resolve().parent
if str(WORKER_DIR) not in sys.path:
    sys.path.insert(0, str(WORKER_DIR))

from ogv2_craft import (  # noqa: E402
    Canvas,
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
# 1. bd-v4-grimoire-lectern (2x2 = 32x32px, 12 frames)
# ==============================================================================


def _build_lectern_static_base() -> Canvas:
    """Sculpt carved dark-oak standing lectern, crimson/gold runner & side scroll stack."""
    cv = Canvas(32, 32)

    # Grounded 2-step contact shadows under stepped oak plinth & side scroll stack
    draw_ground_shadow(cv, 13.5, 29.0, 10.2, 2.5)
    draw_ground_shadow(cv, 24.5, 29.0, 5.6, 2.1)

    c_dk0 = rc("darkwood", 0)
    c_dk1 = rc("darkwood", 1)
    c_dk2 = rc("darkwood", 2)
    c_dk3 = rc("darkwood", 3)
    c_dk4 = rc("darkwood", 4)
    c_wd2 = rc("wood", 2)
    c_wd3 = rc("wood", 3)
    c_wd4 = rc("wood", 4)
    c_wd5 = rc("wood", 5)
    c_cd4 = rc("cedar", 4)
    c_cd5 = rc("cedar", 5)

    # --- Stepped Octagonal Dark-Oak Plinth Base (x=5..21, y=26..30) ---
    cv.rect(6, 28, 20, 30, c_dk2)
    cv.hline(6, 20, 28, c_wd4)
    cv.hline(7, 14, 28, c_cd4)
    cv.hline(6, 14, 29, c_dk4)
    cv.hline(15, 20, 29, c_dk2)
    cv.vline(5, 29, 30, c_dk0)
    cv.vline(21, 29, 30, c_dk0)
    cv.px(6, 28, c_dk0)
    cv.px(20, 28, c_dk0)
    cv.hline(6, 20, 30, c_dk0)
    # Carved brass paw/rosette accents on plinth front
    cv.px(8, 29, rc("yellow", 3))
    cv.px(18, 29, rc("yellow", 2))
    cv.px(13, 29, rc("yellow", 4))

    # Upper plinth step (x=8..18, y=26..27)
    cv.rect(8, 26, 18, 27, c_dk3)
    cv.hline(9, 15, 26, c_wd5)
    cv.hline(16, 17, 26, c_wd3)
    cv.hline(9, 13, 27, c_wd3)
    cv.hline(14, 17, 27, c_dk2)
    cv.vline(8, 26, 27, c_dk0)
    cv.vline(18, 26, 27, c_dk0)

    # --- Turned Baluster Pillar (x=10..16, y=20..25) ---
    for y in range(20, 26):
        w_extra = 1 if y in (21, 25) else 0
        xa, xb = 11 - w_extra, 15 + w_extra
        cv.px(xa, y, c_dk0)
        cv.px(xb, y, c_dk0)
        for x in range(xa + 1, xb):
            if x == xa + 1:
                cv.px(x, y, c_cd4 if y != 20 else c_wd3)
            elif x <= 13:
                cv.px(x, y, c_wd4 if y in (21, 25) else c_wd3)
            else:
                cv.px(x, y, c_dk2 if y != 20 else c_dk1)
    # Turned golden collar ring around baluster waist
    cv.hline(11, 15, 22, rc("yellow", 3))
    cv.px(12, 22, rc("yellow", 5))
    cv.px(15, 22, rc("yellow", 2))

    # --- Carved Side Bracket Corbels under Desk (x=7..9 & x=17..19, y=20..21) ---
    for cx_l, cx_r in ((7, 9), (17, 19)):
        cv.hline(cx_l, cx_r, 20, c_dk2)
        cv.px(cx_l, 20, c_dk0)
        cv.px(cx_r, 20, c_dk0)
        cv.px((cx_l + cx_r) // 2, 21, c_dk0)

    # --- Slanted 3/4 Reading Desk (x=4..22, y=15..20) ---
    # Leaves a crisp 2..4px transparent levitation gap below the hovering grimoire (y=3..13)!
    for y in range(15, 20):
        inset = (19 - y) // 2
        xa = 4 + inset
        xb = 22 - inset
        cv.px(xa, y, c_dk0)
        cv.px(xb, y, c_dk0)
        for x in range(xa + 1, xb):
            if y == 15:
                cv.px(x, y, c_cd5 if x < 14 else c_wd4)
            else:
                gh = hash2d(x, y, 31)
                tone = 4 if x < 12 else (3 if x < 18 else 2)
                if (gh & 7) == 0 and tone < 5:
                    tone += 1
                elif (gh & 11) == 0 and tone > 2:
                    tone -= 1
                cv.px(x, y, rc("wood", tone))
    cv.hline(6, 20, 14, c_dk0)
    cv.hline(7, 14, 15, c_cd5)

    # Front raised book-stop ledge (x=4..22, y=19..20)
    cv.hline(5, 13, 19, c_cd4)
    cv.hline(14, 21, 19, c_wd3)
    cv.hline(5, 13, 20, c_wd2)
    cv.hline(14, 21, 20, c_dk1)
    cv.px(4, 19, c_dk0)
    cv.px(22, 19, c_dk0)
    cv.px(4, 20, c_dk0)
    cv.px(22, 20, c_dk0)
    # Brass corner book-stops on desk lip
    cv.px(5, 19, rc("yellow", 5))
    cv.px(5, 20, rc("yellow", 3))
    cv.px(21, 19, rc("yellow", 4))
    cv.px(21, 20, rc("yellow", 2))

    # --- Royal Crimson & Gold-Fringed Runner Cloth (x=10..16, y=15..25) ---
    c_mp0 = rc("maple", 0)
    c_mp1 = rc("maple", 1)
    c_rd1 = rc("red", 1)
    c_rd2 = rc("red", 2)
    c_rd3 = rc("red", 3)
    c_rd4 = rc("red", 4)
    c_gd2 = rc("yellow", 2)
    c_gd3 = rc("yellow", 3)
    c_gd4 = rc("yellow", 4)
    c_gd5 = rc("yellow", 5)

    # Upper cloth segment draped flat on slanted reading desk (y=15..19)
    for y in range(15, 20):
        cv.px(10, y, c_gd4 if y < 18 else c_gd3)
        cv.px(16, y, c_gd3 if y < 18 else c_gd2)
        for x in range(11, 16):
            cv.px(x, y, c_rd4 if x <= 13 and y <= 17 else c_rd3)
    cv.hline(10, 16, 14, c_mp1)

    # Vertical hanging banner down front of pillar (y=20..24)
    for y in range(20, 25):
        cv.px(10, y, c_mp0)
        cv.px(16, y, c_mp0)
        cv.px(11, y, c_gd4 if y < 23 else c_gd3)
        cv.px(15, y, c_gd3 if y < 23 else c_gd2)
        cv.px(12, y, c_rd3 if y < 22 else c_rd2)
        cv.px(13, y, c_rd2)
        cv.px(14, y, c_rd1)
    # Embroidered golden diamond crest on front runner
    cv.px(13, 21, c_gd4)
    cv.px(12, 22, c_gd4)
    cv.px(13, 22, c_gd5)
    cv.px(14, 22, c_gd3)
    cv.px(13, 23, c_gd3)
    # Pointed gold-fringed hem & tassels (y=24..25)
    for x in range(11, 16):
        cv.px(x, 24, c_gd4 if x % 2 == 1 else c_mp1)
    cv.px(11, 25, c_gd3)
    cv.px(13, 25, c_gd5)
    cv.px(15, 25, c_gd2)

    # --- Side Stack: Bound Tome & Rolled Parchment Scrolls (x=20..29, y=23..30) ---
    cv.rect(20, 27, 28, 30, rc("navy", 1))
    cv.rect(21, 27, 27, 28, rc("navy", 4))
    cv.hline(21, 27, 29, rc("cream", 5))
    cv.px(27, 29, rc("cream", 3))
    cv.px(24, 29, c_gd4)
    cv.frame(20, 27, 28, 30, rc("navy", 0))
    cv.hline(21, 26, 27, rc("blue", 4))

    scroll_specs = [
        (21, 25, 26),
        (24, 28, 26),
        (22, 27, 24),
    ]
    for sx0, sx1, sy in scroll_specs:
        cv.hline(sx0, sx1, sy - 1, rc("cream", 0))
        cv.hline(sx0, sx1, sy, rc("cream", 6))
        cv.hline(sx0, sx1, sy + 1, rc("cream", 4))
        cv.px(sx0, sy, rc("cha", 2))
        cv.px(sx0, sy + 1, rc("cha", 1))
        cv.px(sx1, sy, rc("cream", 3))
        cv.px(sx1, sy + 1, rc("cha", 2))
        mid_x = (sx0 + sx1) // 2
        cv.px(mid_x, sy, c_rd4)
        cv.px(mid_x, sy + 1, c_rd2)

    return cv


def _draw_hovering_grimoire(cv: Canvas, top_y: int, frame_idx: int) -> None:
    """Draw open crimson-leather & gold-cornered ancient Grimoire at `y = top_y .. top_y+8`."""
    # Spans y = top_y .. top_y+8 (9px tall). With top_y in 2..4, bottom is y=10..12,
    # preserving a crisp 2..4px air gap above the desk back edge (y=14..15)!
    c_mp0 = rc("maple", 0)
    c_mp2 = rc("maple", 2)
    c_mp4 = rc("maple", 4)
    c_rd3 = rc("red", 3)
    c_rd4 = rc("red", 4)
    c_gd2 = rc("yellow", 2)
    c_gd3 = rc("yellow", 3)
    c_gd4 = rc("yellow", 4)
    c_gd5 = rc("yellow", 5)
    c_cr1 = rc("cream", 1)
    c_cr2 = rc("cream", 2)
    c_cr3 = rc("cream", 3)
    c_cr4 = rc("cream", 4)
    c_cr5 = rc("cream", 5)
    c_cr6 = rc("cream", 6)

    # Outer crimson leather cover board in 3/4 perspective (x=4..22)
    for dx in range(-9, 10):
        x = 13 + dx
        adx = abs(dx)
        arch = -1 if 3 <= adx <= 7 else 0
        ya = top_y + 1 + arch
        yb = top_y + 7 + (1 if adx <= 2 else 0)
        cv.px(x, ya - 1, c_mp0)
        cv.px(x, yb + 1, c_mp0)
        for y in range(ya, yb + 1):
            cv.px(x, y, c_rd3 if dx < 0 else c_mp2)
    cv.vline(4, top_y + 1, top_y + 7, c_mp0)
    cv.vline(22, top_y + 1, top_y + 7, c_mp0)

    # Visible thick crimson cover lip along bottom + 4 gleaming gold corner mounts
    for x in range(5, 22):
        yb = top_y + 7 + (1 if abs(x - 13) <= 2 else 0)
        cv.px(x, yb, c_rd4 if x < 13 else c_mp4)
    for gx, gy, hi in (
        (5, top_y + 1, c_gd5),
        (21, top_y + 1, c_gd4),
        (5, top_y + 7, c_gd4),
        (21, top_y + 7, c_gd3),
    ):
        cv.px(gx, gy, hi)
        cv.px(gx + (1 if gx < 13 else -1), gy, c_gd3)
    # Gold central spine clasp boss
    cv.px(13, top_y + 8, c_gd5)
    cv.px(12, top_y + 8, c_gd3)
    cv.px(14, top_y + 8, c_gd2)

    # Plump curved parchment pages: left leaf (x=6..12) and right leaf (x=14..20)
    for side in (-1, 1):
        xs = range(6, 13) if side < 0 else range(14, 21)
        for x in xs:
            adx = abs(x - 13)
            arch = -1 if 2 <= adx <= 6 else 0
            py0 = top_y + 1 + arch
            py1 = top_y + 5 + arch
            for y in range(py0, py1 + 1):
                if side < 0:
                    c = c_cr6 if (x <= 9 and y <= py0 + 2) else c_cr5
                else:
                    c = c_cr5 if y <= py0 + 1 else c_cr4
                cv.px(x, y, c)
            # Layered page block thickness along front-bottom edge
            cv.px(x, py1 + 1, c_cr3 if side < 0 else c_cr2)
            cv.px(x, py1 + 2, c_cr2 if side < 0 else c_cr1)

    # Center spine gutter (x=13)
    for y in range(top_y + 1, top_y + 7):
        cv.px(13, y, c_cr2 if y < top_y + 5 else c_mp2)

    # Abstract geometric magic circle & sparse rune-dot marks (ZERO letters/text!)
    cv.px(9, top_y + 1, c_rd3)
    cv.px(8, top_y + 2, c_gd4)
    cv.px(9, top_y + 2, c_gd5)
    cv.px(10, top_y + 2, c_rd3)
    cv.px(9, top_y + 3, c_gd3)
    for rx in (7, 10):
        cv.px(rx, top_y + 4, c_cr2)

    cv.px(17, top_y + 1, rc("blue", 3))
    cv.px(16, top_y + 2, c_cr2)
    cv.px(17, top_y + 2, c_gd4)
    cv.px(18, top_y + 2, rc("blue", 3))
    cv.px(15, top_y + 4, c_cr2)
    cv.px(18, top_y + 4, c_cr2)

    # Animated page turn across frames f3..f6
    if frame_idx == 3:
        cv.vline(19, top_y, top_y + 4, rc("white", 6))
        cv.vline(18, top_y + 1, top_y + 4, c_cr6)
        cv.vline(20, top_y + 1, top_y + 4, c_cr1)
    elif frame_idx == 4:
        for i in range(5):
            cv.px(14 + i // 2, top_y + 4 - i, rc("white", 6))
            cv.px(15 + i // 2, top_y + 4 - i, c_cr5)
            cv.px(16 + i // 2, top_y + 5 - i, c_cr1)
    elif frame_idx == 5:
        for i in range(5):
            cv.px(13 - i // 2, top_y + 4 - i, rc("white", 6))
            cv.px(12 - i // 2, top_y + 4 - i, c_cr5)
            cv.px(14 - i // 2, top_y + 5 - i, c_cr2)
    elif frame_idx == 6:
        cv.vline(8, top_y, top_y + 4, rc("white", 6))
        cv.vline(9, top_y + 1, top_y + 4, c_cr6)
        cv.vline(7, top_y + 1, top_y + 4, c_cr2)


def build_grimoire_lectern() -> list[Canvas]:
    """Generate all 12 frames of `bd-v4-grimoire-lectern`."""
    static_base = _build_lectern_static_base()
    # Hovering y=3..13 -> always 2..4px clear air gap above desk top (y=15)!
    top_y_table = [3, 3, 2, 2, 2, 3, 4, 4, 4, 4, 3, 3]
    mote_tracks = [
        (8, 8, 0),
        (18, 7, 3),
        (12, 7, 6),
        (16, 8, 9),
    ]

    frames: list[Canvas] = []
    for f in range(12):
        cv = static_base.clone()
        gy = top_y_table[f]

        # Subtle warm mana reflection on the crimson desk runner below the floating tome
        glow_c = rc("yellow", 4 if gy >= 4 else 3)
        cv.px(12, 15, glow_c)
        cv.px(13, 15, rc("yellow", 5 if gy >= 4 else 4))
        cv.px(14, 15, glow_c)

        _draw_hovering_grimoire(cv, gy, f)

        # Rising golden mana motes & star sparkles above the open pages
        for m_idx, (bx, by, offset) in enumerate(mote_tracks):
            step = (f + offset) % 12
            if step >= 10:
                continue
            rise = (step * 6) // 10
            sway = round(math.sin((step + m_idx * 2) * 0.8) * 1.2)
            mx = bx + int(sway)
            my = max(1, (by + (gy - 3)) - rise)
            if step in (2, 3) and m_idx % 2 == 0:
                draw_sparkle(cv, mx, my, 2, core=rc("white", 6), arm=rc("yellow", 4))
            elif step < 6:
                cv.px(mx, my, rc("white", 6) if step % 2 == 0 else rc("yellow", 5))
            else:
                cv.px(mx, my, rc("yellow", 4))

        frames.append(cv)
    return frames


# ==============================================================================
# 2. bd-v4-mage-staff-rack (2x2 = 32x32px, 8 frames)
# ==============================================================================


def _build_staff_rack_static_base() -> Canvas:
    """Sculpt wooden staff rack, elven_journey & apprentice staves, leather trunk & mana flask."""
    cv = Canvas(32, 32)

    # Grounded 2-step contact shadows
    draw_ground_shadow(cv, 9.5, 27.8, 7.8, 2.5)
    draw_ground_shadow(cv, 21.8, 29.0, 8.8, 2.5)

    c_dk0 = rc("darkwood", 0)
    c_dk2 = rc("darkwood", 2)
    c_wd3 = rc("wood", 3)
    c_wd4 = rc("wood", 4)
    c_cd4 = rc("cedar", 4)
    c_cd5 = rc("cedar", 5)

    # --- Left/Back Carved Oak Staff Stand (x=2..16, y=12..28) ---
    cv.rect(3, 25, 15, 27, c_dk2)
    cv.hline(3, 15, 25, c_wd4)
    cv.hline(4, 11, 25, c_cd4)
    cv.hline(3, 15, 27, c_dk0)
    cv.vline(2, 26, 27, c_dk0)
    cv.vline(16, 26, 27, c_dk0)

    # Rolled travel cloak on lower rack shelf (x=5..12, y=22..24)
    cv.rect(5, 22, 12, 24, rc("navy", 2))
    cv.hline(6, 10, 23, rc("blue", 4))
    cv.vline(7, 22, 24, rc("cha", 4))
    cv.vline(10, 22, 24, rc("cha", 3))
    cv.frame(5, 22, 12, 24, rc("navy", 0))
    cv.hline(6, 10, 22, rc("navy", 4))

    # Upright side posts (x=3..4 and x=14..15, y=13..25)
    for px0 in (3, 14):
        cv.vline(px0, 13, 25, c_wd4 if px0 == 3 else c_wd3)
        cv.vline(px0 + 1, 13, 25, c_dk2)
        cv.px(px0, 12, rc("yellow", 4 if px0 == 3 else 3))
        cv.px(px0 + 1, 12, c_dk0)
    cv.vline(2, 13, 25, c_dk0)
    cv.vline(16, 13, 25, c_dk0)

    # Scalloped upper crossbar with crimson-velvet notches (x=3..15, y=15..17)
    cv.rect(3, 15, 15, 17, c_wd3)
    cv.hline(3, 15, 15, c_cd5)
    cv.hline(3, 15, 17, c_dk0)
    cv.hline(7, 8, 15, rc("red", 3))
    cv.hline(12, 13, 15, rc("red", 2))

    # --- Apprentice Darkwood Mage Staff in Right Slot (x=11..16, y=4..27) ---
    cv.vline(12, 9, 27, rc("cha", 4))
    cv.vline(13, 9, 27, c_dk0)
    cv.px(12, 16, rc("steel", 5))
    cv.px(13, 16, rc("steel", 2))
    cv.px(12, 26, rc("steel", 4))
    for x, y, c in (
        (12, 8, rc("cha", 3)), (13, 8, c_dk0),
        (11, 7, rc("cha", 4)), (12, 7, c_dk2), (14, 7, c_dk2), (15, 7, c_dk0),
        (11, 6, rc("cha", 4)), (15, 6, c_dk0),
        (11, 5, rc("cha", 5)), (12, 5, c_dk2), (15, 5, c_dk2),
        (11, 4, c_dk0), (12, 4, rc("cha", 5)), (13, 4, rc("cha", 4)), (14, 4, c_dk0),
        (10, 5, c_dk0), (10, 6, c_dk0),
    ):
        cv.px(x, y, c)
    cv.px(13, 6, rc("glass", 5))
    cv.px(14, 6, rc("blue", 3))

    # --- elven_journey's Iconic Open Golden Crescent-Head Staff in Left Slot (x=2..11, y=1..28) ---
    # Crimson-lacquered shaft (x=7..8, y=10..28) with golden ferrule rings
    cv.vline(7, 10, 28, rc("red", 3))
    cv.vline(8, 10, 28, rc("maple", 1))
    for gy in (10, 14, 20, 27):
        cv.px(7, gy, rc("yellow", 5))
        cv.px(8, gy, rc("yellow", 3))

    # Ornate golden collar & lower cradle wings (x=4..10, y=8..9)
    cv.hline(5, 9, 9, rc("yellow", 3))
    cv.px(4, 9, rc("yellow", 1))
    cv.px(10, 9, rc("yellow", 1))
    cv.hline(5, 9, 8, rc("yellow", 4))
    cv.px(6, 8, rc("yellow", 5))
    cv.px(7, 8, rc("white", 6))

    # Open C-shaped golden crescent curving around left & top (opening on right like elven_journey's staff!)
    # Material-native dark bronze contour (`yellow[0..1]`) ensures high contrast on light & dark ground!
    crescent_contour = [
        (4, 8), (3, 7), (2, 6), (2, 5), (2, 4), (2, 3), (3, 2), (4, 1), (5, 1), (6, 1), (7, 1), (8, 1),
        (9, 2), (9, 3), (8, 3), (5, 3), (4, 4), (4, 5), (5, 6),
        (9, 7), (10, 7), (10, 6),  # lower-right open horn tip
    ]
    for x, y in crescent_contour:
        cv.px(x, y, rc("yellow", 0 if x >= 8 or y >= 7 else 1))

    crescent_body = [
        (4, 7, 4), (3, 6, 4), (3, 5, 5), (3, 4, 5), (3, 3, 5),
        (4, 2, 5), (5, 2, 5), (6, 2, 5), (7, 2, 4), (8, 2, 4),
        (4, 6, 3), (5, 7, 4), (6, 7, 4), (8, 7, 3), (9, 6, 4),
    ]
    for x, y, yi in crescent_body:
        cv.px(x, y, rc("yellow", yi))
    cv.px(4, 2, rc("white", 6))
    cv.px(3, 4, rc("white", 6))

    # --- Front-Right: elven_journey's Vintage Brown Leather Travel Trunk (x=14..26, y=17..29) ---
    c_ch0 = rc("cha", 0)
    c_ch1 = rc("cha", 1)
    c_ch2 = rc("cha", 2)
    c_ch3 = rc("cha", 3)
    c_ch4 = rc("cha", 4)
    c_ch5 = rc("cha", 5)
    c_ch6 = rc("cha", 6)
    c_gd1 = rc("yellow", 1)
    c_gd3 = rc("yellow", 3)
    c_gd4 = rc("yellow", 4)
    c_gd5 = rc("yellow", 5)

    # 3/4 Top leather lid plane (x=14..26, y=18..21) + front body (y=21..29)
    cv.rect(14, 18, 26, 21, c_ch5)
    cv.hline(15, 24, 18, c_ch6)
    cv.hline(15, 22, 19, c_cd5)
    cv.rect(14, 21, 24, 28, c_ch4)
    cv.rect(25, 19, 26, 28, c_ch2)
    cv.hline(14, 24, 21, c_ch5)
    cv.hline(14, 24, 22, c_ch1)
    for y in range(23, 28):
        for x in range(15, 25):
            if (hash2d(x, y, 73) & 7) == 0:
                cv.px(x, y, c_ch3)

    # Twin vertical leather buckle straps (x=16..17 and x=22..23, inside lid contour y=18..28)
    for sx in (16, 22):
        cv.vline(sx, 18, 28, c_ch2)
        cv.vline(sx + 1, 18, 28, c_ch1)
        cv.px(sx, 23, c_gd5)
        cv.px(sx + 1, 23, c_gd4)
        cv.px(sx, 24, c_gd3)
        cv.px(sx + 1, 24, c_gd4)

    # Clean outer suitcase contour (material-native dark leather cha[0])
    cv.hline(15, 25, 17, c_ch0)
    cv.hline(14, 25, 29, c_ch0)
    cv.vline(14, 18, 28, c_ch0)
    cv.vline(26, 18, 28, c_ch0)

    # Arched leather carrying handle + brass mounts on lid center (x=18..22, y=15..18)
    cv.hline(19, 21, 15, c_ch0)
    cv.hline(19, 21, 16, c_ch4)
    cv.px(18, 16, c_ch0)
    cv.px(22, 16, c_ch0)
    cv.px(18, 17, c_ch1)
    cv.px(22, 17, c_ch1)
    cv.px(18, 18, c_gd4)
    cv.px(22, 18, c_gd3)

    # Brass corner caps & central lock latch
    for bx, by, bhi in (
        (14, 18, c_gd5), (15, 18, c_gd4),
        (24, 18, c_gd4), (25, 18, c_gd3),
        (14, 28, c_gd4), (15, 28, c_gd3),
        (24, 28, c_gd3), (25, 28, c_gd1),
    ):
        cv.px(bx, by, bhi)
    cv.px(19, 21, c_gd5)
    cv.px(20, 21, c_gd4)
    cv.px(19, 22, c_gd4)
    cv.px(20, 22, c_gd3)

    # --- Corked Glass Mana Potion Flask at Front-Right (x=25..30, y=21..29) ---
    cv.hline(27, 28, 21, c_cd5)
    cv.hline(27, 28, 22, rc("cedar", 2))
    cv.px(26, 21, rc("darkwood", 1))
    cv.px(29, 21, rc("darkwood", 1))
    cv.hline(26, 29, 23, rc("glass", 5))
    cv.px(25, 23, rc("glass", 1))
    cv.px(30, 23, rc("glass", 1))
    cv.hline(26, 29, 29, rc("glass", 0))
    cv.vline(25, 24, 28, rc("glass", 1))
    cv.vline(30, 24, 28, rc("glass", 0))
    cv.hline(26, 29, 24, rc("glass", 3))
    for y in range(25, 29):
        for x in range(26, 30):
            cv.px(x, y, rc("glass", 4 if x <= 27 else 3))

    return cv


def build_mage_staff_rack() -> list[Canvas]:
    """Generate all 8 frames of `bd-v4-mage-staff-rack`."""
    static_base = _build_staff_rack_static_base()
    frames: list[Canvas] = []

    for f in range(8):
        cv = static_base.clone()

        # 1. Flowing crimson ribbon tassels tied under elven_journey's crescent collar
        sway = 1 if f in (2, 3, 4) else 0
        cv.px(9, 9, rc("red", 4))
        cv.px(9, 10, rc("red", 3))
        cv.px(9 + sway, 11, rc("red", 4))
        cv.px(9 + sway, 12, rc("red", 3))
        cv.px(9 + sway, 13, rc("yellow", 4))
        cv.px(10, 10, rc("maple", 2))
        cv.px(10 + sway, 11, rc("maple", 2))
        cv.px(10 + sway, 12, rc("maple", 1))

        # 2. Faceted crimson gem suspended inside the open golden crescent (x=6..8, y=4..6)
        gem_pulse = [0, 1, 2, 3, 2, 1, 0, 0][f]
        c_hi = rc("white", 6) if gem_pulse >= 2 else rc("red", 5)
        c_mid = rc("red", 5 if gem_pulse >= 2 else 4)
        c_lo = rc("red", 3 if gem_pulse >= 1 else 2)
        cv.px(7, 4, c_hi)
        cv.px(6, 4, c_mid)
        cv.px(8, 4, rc("maple", 2))
        cv.px(6, 5, c_lo)
        cv.px(7, 5, c_mid)
        cv.px(8, 5, rc("maple", 1))
        cv.px(7, 6, rc("maple", 1))

        if gem_pulse == 3:
            cv.px(7, 3, rc("yellow", 5))
            cv.px(9, 4, rc("yellow", 5))
        elif gem_pulse == 2:
            cv.px(9, 3, rc("yellow", 4))

        # Apprentice orb counter-phase shimmer (f5..f7)
        if f in (5, 6):
            cv.px(13, 6, rc("white", 6))
            cv.px(14, 6, rc("glass", 5))
        elif f == 7:
            cv.px(13, 6, rc("glass", 6))

        # 3. Mana potion flask shimmer & rising bubble (x=26..29, y=25..28)
        meniscus_l = rc("glass", 6 if f in (1, 2, 3, 4) else 5)
        meniscus_r = rc("glass", 5 if f in (2, 3, 4, 5) else 4)
        cv.px(26, 25, meniscus_l)
        cv.px(27, 25, meniscus_l)
        cv.px(28, 25, meniscus_r)
        cv.px(29, 25, rc("blue", 4))
        bub_y = 28 - (f % 4)
        bub_x = 27 if (f % 2 == 0) else 28
        cv.px(bub_x, bub_y, rc("white", 6) if bub_y <= 26 else rc("glass", 6))
        cv.px(26, 26, rc("white", 6) if f in (2, 3) else rc("glass", 6))
        cv.px(29, 28, rc("blue", 2))

        frames.append(cv)
    return frames


# ==============================================================================
# 3. bd-v4-journey-wagon (3x2 = 48x32px, 1 frame static)
# ==============================================================================


def _draw_wagon_wheel(cv: Canvas, cx: int, cy: int, r: int) -> None:
    """Sculpt a 3/4 iron-rimmed 8-spoke oak wagon wheel with rear rim depth & hub."""
    c_st0 = rc("steel", 0)
    c_st2 = rc("steel", 2)
    c_st4 = rc("steel", 4)
    c_st5 = rc("steel", 5)
    c_dk0 = rc("darkwood", 0)
    c_dk2 = rc("darkwood", 2)
    c_wd3 = rc("wood", 3)
    c_wd4 = rc("wood", 4)
    c_wd5 = rc("wood", 5)

    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 2):
            if (x - cx) ** 2 + (y - cy) ** 2 <= (r - 1) ** 2 and y <= cy:
                cv.px(x, y, rc("ink", 0))

    # 8 wooden spokes
    for step in range(1, r):
        cv.px(cx, cy - step, c_wd5)
        cv.px(cx, cy + step, c_wd3)
        cv.px(cx - step, cy, c_wd5)
        cv.px(cx + step, cy, c_wd3)
    diag = max(1, int(round(r * 0.68)))
    for step in range(1, diag + 1):
        cv.px(cx - step, cy - step, c_wd5)
        cv.px(cx + step, cy - step, c_wd4)
        cv.px(cx - step, cy + step, c_wd4)
        cv.px(cx + step, cy + step, c_dk2)

    # Outer forged iron tire ring + inner oak felloe ring
    r_out2 = (r + 0.45) ** 2
    r_mid2 = (r - 0.65) ** 2
    r_in2 = (r - 1.65) ** 2
    for y in range(cy - r - 1, cy + r + 2):
        for x in range(cx - r - 1, cx + r + 2):
            d2 = (x - cx) ** 2 + (y - cy) ** 2
            sunlit = (x - cx) + (y - cy) <= 0
            if r_mid2 < d2 <= r_out2:
                cv.px(x + 1, y, c_dk0 if y >= cy - 1 else c_st0)
                cv.px(x, y, c_st5 if (sunlit and y < cy) else (c_st4 if sunlit else c_st2))
            elif r_in2 < d2 <= r_mid2:
                cv.px(x, y, c_wd5 if sunlit else c_wd3)

    # Projecting brass-capped axle hub
    cv.rect(cx - 1, cy - 1, cx + 1, cy + 1, c_dk2)
    cv.px(cx - 1, cy - 1, rc("yellow", 5))
    cv.px(cx, cy - 1, rc("yellow", 4))
    cv.px(cx - 1, cy, rc("yellow", 4))
    cv.px(cx, cy, rc("yellow", 3))
    cv.px(cx + 1, cy + 1, c_dk0)


def build_journey_wagon() -> list[Canvas]:
    """Generate static 1f `bd-v4-journey-wagon` (48x32px) with crisp 3/4 bed & hood depth."""
    cv = Canvas(48, 32)

    # Grounded 2-step road contact shadow
    draw_ground_shadow(cv, 22.5, 29.0, 18.8, 2.7)
    draw_ground_shadow(cv, 41.0, 27.5, 4.5, 1.8)

    # Far-side rear & front wheel hints peeking 2px in 3/4 perspective
    cv.rect(16, 25, 19, 28, rc("darkwood", 1))
    cv.hline(16, 19, 28, rc("steel", 1))
    cv.rect(36, 25, 39, 28, rc("darkwood", 1))
    cv.hline(36, 39, 28, rc("steel", 1))

    # --- Rear Cargo Rack (x=2..6, y=15..21) ---
    fill_wood_planks(cv, 2, 15, 6, 20, ramp="cedar", base=4, plank_size=3, contour=True)
    cv.vline(4, 15, 20, rc("straw", 4))
    cv.px(3, 17, rc("straw", 5))
    cv.hline(2, 6, 21, rc("darkwood", 1))

    # --- Dark Undercarriage Axle Truss & Hitch Shafts (x=9..46, y=21..26) ---
    cv.rect(9, 23, 38, 25, rc("darkwood", 1))
    cv.hline(9, 38, 25, rc("darkwood", 0))
    cv.hline(10, 16, 24, rc("steel", 2))
    cv.hline(30, 36, 24, rc("steel", 2))
    cv.line(38, 22, 45, 24, rc("wood", 4))
    cv.line(38, 23, 45, 25, rc("darkwood", 1))
    cv.line(39, 20, 44, 23, rc("wood", 3))
    cv.px(46, 24, rc("steel", 4))
    cv.px(46, 25, rc("steel", 2))

    # --- Planked Oak Wagon Bed & Sideboard (x=5..41, y=17..23) ---
    fill_wood_planks(cv, 5, 17, 40, 23, ramp="wood", base=4, plank_size=3, contour=True)
    cv.hline(6, 39, 17, rc("cedar", 5))
    cv.hline(6, 39, 23, rc("darkwood", 0))
    for sx in (6, 13, 20, 27, 34, 39):
        cv.vline(sx, 17, 22, rc("darkwood", 2))
        cv.px(sx, 17, rc("steel", 4))
        cv.px(sx, 22, rc("steel", 2))

    # --- Arched Cream-Linen Canvas Tilt Hood in 3/4 View (x=6..36, y=2..17) ---
    # Visible sunlit top vault plane (y=2..9) + vertical side skirt (y=10..17)
    c_cnv_edge = rc("cream", 0)
    for y in range(2, 18):
        if y == 2:
            xa, xb = 10, 33
        elif y == 3:
            xa, xb = 8, 35
        elif y == 4:
            xa, xb = 7, 36
        else:
            xa, xb = 6, 36
        for x in range(xa, xb + 1):
            wh = hash2d(x, y, 91)
            if y <= 6:
                # Bright sunlit 3/4 top canvas plane
                c = rc("cream", 6) if (x < 29 or (wh & 3) != 0) else rc("kinari", 5)
            elif y <= 9:
                # 3/4 shoulder curve transition
                c = rc("cream", 5) if (wh & 3) != 0 else rc("kinari", 4)
            elif y <= 14:
                # Front-side canvas wall
                c = rc("cream", 4) if (wh & 3) != 0 else rc("kinari", 3)
            else:
                c = rc("cream", 3) if (y == 15 and (wh & 1) == 0) else rc("cream", 2)
            cv.px(x, y, c)
        cv.px(xa, y, c_cnv_edge)
    cv.hline(10, 33, 2, c_cnv_edge)
    cv.px(8, 3, c_cnv_edge)
    cv.px(9, 3, c_cnv_edge)
    cv.px(7, 4, c_cnv_edge)

    # Curved 3/4 wooden hoop rib seams arching foreshortened across top & down side
    for rx in (12, 19, 26):
        for y in range(3, 17):
            # Curve leftward across the top vault (y=3..8) to emphasize 3/4 roundness!
            curve_dx = -2 if y <= 4 else (-1 if y <= 7 else 0)
            rib_x = rx + curve_dx
            cv.px(rib_x, y, rc("cream", 2) if y <= 8 else rc("cream", 1))
            cv.px(rib_x + 1, y, rc("cream", 6) if y <= 8 else rc("cream", 5))

    # Rope tie-down lashings fastening canvas hem to wagon bed cleats
    for x in range(7, 32):
        if x % 4 == 0:
            cv.px(x, 16, rc("straw", 4))
            cv.px(x, 17, rc("straw", 3))
            cv.px(x, 18, rc("steel", 3))
        elif x % 2 == 1:
            cv.px(x, 16, rc("straw", 2))

    # --- Open Front 3/4 Peek: Vault Interior, Barrel, Strapped Bedroll & Driver Bench ---
    for y in range(4, 18):
        xa = 33 if y <= 5 else (32 if y <= 8 else 31)
        xb = 36 if y == 4 else (37 if y <= 6 else 38)
        for x in range(xa, xb + 1):
            cv.px(x, y, rc("darkwood", 1) if x < xb - 1 else rc("darkwood", 2))
        cv.px(xa - 1, y, rc("cedar", 4) if y <= 10 else rc("wood", 3))
        cv.px(xb + 1, y, rc("darkwood", 0))
    cv.hline(33, 36, 3, rc("cedar", 5))
    cv.hline(33, 36, 2, c_cnv_edge)

    # Strapped sage-green travel bedroll tucked inside upper rack (x=32..38, y=7..10)
    cv.rect(32, 7, 38, 10, rc("midori", 4))
    cv.hline(32, 37, 7, rc("midori", 6))
    cv.hline(32, 38, 10, rc("midori", 2))
    cv.vline(34, 7, 10, rc("cha", 4))
    cv.vline(37, 7, 10, rc("cha", 3))

    # Wooden supply barrel with iron hoops peeking in front of bedroll (x=32..37, y=11..16)
    for y in range(11, 17):
        for x in range(32, 38):
            cv.px(x, y, rc("cedar", 4) if x <= 34 else rc("wood", 3 if x <= 36 else 2))
    cv.hline(32, 37, 12, rc("steel", 4))
    cv.hline(32, 37, 15, rc("steel", 3))
    cv.hline(33, 36, 11, rc("cedar", 5))

    # Driver bench footboard & tied parcel (x=37..42, y=14..19)
    cv.rect(38, 14, 41, 17, rc("straw", 4))
    cv.hline(38, 40, 14, rc("straw", 5))
    cv.vline(41, 14, 17, rc("straw", 1))
    cv.hline(38, 41, 13, rc("straw", 1))
    cv.px(39, 15, rc("red", 3))
    cv.hline(37, 42, 18, rc("cedar", 4))
    cv.hline(37, 42, 19, rc("darkwood", 1))
    cv.px(42, 18, rc("darkwood", 0))

    # --- Hanging Brass Travel Lantern on Front Hook (x=40..44, y=5..12) ---
    cv.line(37, 5, 42, 6, rc("steel", 2))
    cv.px(42, 7, rc("steel", 3))
    cv.hline(41, 43, 8, rc("yellow", 2))
    cv.px(42, 8, rc("yellow", 4))
    cv.px(40, 9, rc("yellow", 1))
    cv.px(44, 9, rc("yellow", 1))
    cv.px(40, 10, rc("yellow", 1))
    cv.px(44, 10, rc("yellow", 1))
    cv.px(41, 9, rc("yellow", 4))
    cv.px(42, 9, rc("white", 6))
    cv.px(43, 9, rc("orange", 4))
    cv.px(41, 10, rc("orange", 4))
    cv.px(42, 10, rc("yellow", 5))
    cv.px(43, 10, rc("orange", 3))
    cv.hline(41, 43, 11, rc("yellow", 1))
    cv.px(42, 12, rc("yellow", 0))

    # --- Two Foreshortened Iron-Rimmed 8-Spoke Wooden Wheels ---
    _draw_wagon_wheel(cv, 13, 25, 5)
    _draw_wagon_wheel(cv, 33, 25, 5)

    return [cv]


# ==============================================================================
# 4. bd-v4-northern-waystone (1x2 = 16x32px, 1 frame static)
# ==============================================================================


def build_northern_waystone() -> list[Canvas]:
    """Generate static 1f `bd-v4-northern-waystone` (16x32px) — ZERO text/letters."""
    cv = Canvas(16, 32)

    # Grounded 2-step contact shadow
    draw_ground_shadow(cv, 8.0, 29.0, 6.2, 2.2)

    c_st0 = rc("stone", 0)
    c_ib0 = rc("ibushi", 0)
    c_ib1 = rc("ibushi", 1)
    c_ib2 = rc("ibushi", 2)
    c_ib3 = rc("ibushi", 3)
    c_ib4 = rc("ibushi", 4)
    c_cw3 = rc("coolwhite", 3)
    c_cw4 = rc("coolwhite", 4)
    c_cw5 = rc("coolwhite", 5)

    # --- Weathered Mossy Plinth Base (x=2..13, y=24..29) ---
    fill_ashlar(cv, 2, 26, 13, 29, ramp="ibushi", base=3, course_h=3, block_w=5, seed=19, contour=True)
    cv.hline(3, 9, 26, rc("stone", 5))
    cv.rect(3, 24, 12, 25, c_ib3)
    cv.hline(4, 9, 24, c_cw3)
    cv.vline(3, 24, 25, c_ib0)
    cv.vline(12, 24, 25, c_ib0)
    cv.px(11, 25, c_ib1)

    # --- Monolith Ashlar Shaft in 3/4 Perspective (x=4..11, y=9..23) ---
    for y in range(9, 24):
        cv.px(4, y, c_st0)
        cv.px(11, y, c_ib0)
        is_joint = y in (13, 19)
        for x in range(5, 10):
            h = hash2d(x, y, 53)
            if is_joint:
                cv.px(x, y, c_ib2 if x < 8 else c_ib1)
            else:
                tone = 4 if (x <= 6 and y < 18) else 3
                if (h & 7) == 0 and tone < 5:
                    tone += 1
                elif (h & 11) == 0:
                    tone -= 1
                cv.px(
                    x,
                    y,
                    rc("coolwhite", max(1, min(4, tone - 1)))
                    if (h & 3) == 0
                    else rc("stone", tone + 1),
                )
        cv.px(10, y, c_ib1 if is_joint else c_ib2)

    # Weathered nick on left edge at y=18
    cv.px(4, 18, c_ib1)
    cv.px(5, 18, c_cw4)

    # --- Carved 8-Point Northern Star Relief on Front Face (x=5..9, y=11..17, ZERO text!) ---
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if abs(dx) + abs(dy) <= 3:
                cv.px(7 + dx, 14 + dy, c_ib1)
    cv.px(7, 14, rc("white", 6))
    cv.px(7, 11, c_cw5)
    cv.px(7, 12, rc("white", 5))
    cv.px(7, 13, c_cw5)
    cv.px(7, 15, c_cw4)
    cv.px(7, 16, c_cw4)
    cv.px(7, 17, c_ib4)
    cv.px(5, 14, c_cw5)
    cv.px(6, 14, rc("white", 5))
    cv.px(8, 14, c_cw4)
    cv.px(9, 14, c_cw3)
    cv.px(6, 13, rc("glass", 6))
    cv.px(8, 13, c_cw3)
    cv.px(6, 15, c_cw3)
    cv.px(8, 15, c_ib3)

    # Geometric carved compass diamond at y=21 (ZERO letters/text!)
    cv.px(7, 20, c_cw4)
    cv.px(6, 21, c_cw3)
    cv.px(7, 21, c_ib1)
    cv.px(8, 21, c_ib2)
    cv.px(7, 22, c_ib2)

    # --- Pitched 3/4 Monolith Cap + Light Dusting of Snow/Frost (x=3..12, y=3..9) ---
    cap_rows = [
        (3, 5, 9),
        (4, 4, 10),
        (5, 3, 11),
        (6, 3, 12),
        (7, 3, 12),
        (8, 3, 12),
    ]
    for y, xa, xb in cap_rows:
        for x in range(xa, xb + 1):
            if x == xa or x == xb or y == 3:
                cv.px(x, y, rc("coolwhite", 0) if x <= 8 else c_ib0)
            elif x <= 8 and y <= 7:
                # Crisp snow & frost blanket on sunlit top-left 3/4 bevel
                cv.px(x, y, rc("white", 6) if (x + y) <= 12 else rc("white", 5))
            elif x == 9 and y <= 7:
                cv.px(x, y, c_cw4)
            else:
                cv.px(x, y, c_ib3 if x <= 10 else c_ib2)
    cv.hline(5, 8, 4, rc("white", 6))
    cv.px(4, 7, rc("white", 6))
    cv.px(4, 8, c_cw5)
    cv.px(5, 8, rc("white", 5))
    cv.hline(4, 11, 9, c_ib1)
    cv.hline(4, 8, 8, c_cw4)

    # --- Creeping Moss & Hardy Northern Alpine Tuft at Base ---
    scatter_moss(cv, 8, 22, 12, 28, density=3, seed=41, ramp="moss")
    tuft_pixels = [
        (2, 28, rc("foliage", 1)),
        (3, 27, rc("moss", 3)), (3, 28, rc("foliage", 2)), (3, 29, rc("foliage", 0)),
        (4, 26, rc("moss", 4)), (4, 27, rc("foliage", 4)), (4, 28, rc("moss", 2)),
        (5, 27, rc("moss", 5)), (5, 28, rc("foliage", 3)),
        (6, 28, rc("moss", 2)),
        (3, 26, rc("coolwhite", 5)),
        (5, 26, rc("glass", 5)),
    ]
    for x, y, c in tuft_pixels:
        cv.px(x, y, c)

    return [cv]


# ==============================================================================
# 5. bd-v4-flower-grave-stone (2x2 = 32x32px, 12 frames)
# ==============================================================================


def _build_grave_static_base() -> Canvas:
    """Sculpt woodland turf, low stone grave curb & moss-draped arched limestone headstone."""
    cv = Canvas(32, 32)

    # Grounded soft woodland shadow
    draw_ground_shadow(cv, 16.0, 26.8, 13.8, 4.4)

    # Lush outer woodland foliage cushion around the grave so every blossom rests on rich green leaves
    for fcx, fcy, fr, fseed in (
        (6, 21, 4, 11),
        (25, 21, 4, 23),
        (5, 25, 4, 31),
        (26, 25, 4, 43),
        (10, 27, 4, 53),
        (21, 27, 4, 67),
        (16, 27, 4, 71),
    ):
        draw_foliage_cluster(cv, fcx, fcy, fr, ramp="foliage", seed=fseed)

    # --- Low Weathered Stone Grave Curb in 3/4 View (x=6..25, y=19..28) ---
    c_st0 = rc("stone", 0)
    c_st2 = rc("stone", 2)
    c_st3 = rc("stone", 3)
    c_st4 = rc("stone", 4)
    c_st5 = rc("stone", 5)

    for y in range(20, 27):
        for x in range(8, 24):
            h = hash2d(x, y, 83)
            cv.px(x, y, rc("foliage", 2 + (h % 3)) if (h & 3) != 0 else rc("moss", 2 + (h % 2)))

    fill_stone_top(cv, 6, 19, 25, 20, ramp="stone", base=4, slab_w=5, slab_h=2, seed=67)
    for y in range(20, 27):
        cv.px(6, y, c_st0)
        cv.px(7, y, c_st5 if y < 24 else c_st4)
        cv.px(24, y, c_st3)
        cv.px(25, y, c_st0)
    for x in range(6, 26):
        is_joint = x in (11, 17, 22)
        cv.px(x, 26, c_st5 if (6 < x < 20 and not is_joint) else c_st3)
        cv.px(x, 27, c_st2 if is_joint else (c_st4 if x < 16 else c_st3))
        cv.px(x, 28, c_st0)
    cv.px(6, 27, c_st0)
    cv.px(25, 27, c_st0)
    scatter_moss(cv, 18, 25, 24, 27, density=3, seed=79, ramp="moss")

    # --- Stepped Headstone Plinth Socket (x=8..23, y=18..20) ---
    cv.rect(8, 18, 23, 20, c_st3)
    cv.hline(9, 18, 18, rc("coolwhite", 4))
    cv.hline(8, 23, 20, c_st0)
    cv.vline(8, 18, 20, c_st0)
    cv.vline(23, 18, 20, c_st0)

    # --- Arched Weathered Limestone Headstone (x=9..22, y=3..18, ZERO text!) ---
    for y in range(3, 19):
        if y == 3:
            xa, xb = 12, 18
        elif y == 4:
            xa, xb = 11, 20
        elif y == 5:
            xa, xb = 10, 21
        else:
            xa, xb = 9, 22

        cv.px(xa, y, c_st0)
        cv.px(xb, y, c_st0)
        side_start = max(xa + 2, xb - 2)
        for x in range(xa + 1, xb):
            h = hash2d(x, y, 107)
            if y <= 4 or (x == xa + 1 and y <= 14):
                cv.px(x, y, rc("coolwhite", 5) if y <= 5 else rc("coolwhite", 4))
            elif x >= side_start:
                cv.px(x, y, rc("ibushi", 2) if x == xb - 1 else c_st3)
            else:
                base_c = rc("coolwhite", 3) if (x <= 14 and y <= 11) else c_st5
                if (h & 15) == 0:
                    base_c = c_st4
                elif (h & 19) == 1:
                    base_c = rc("coolwhite", 4)
                cv.px(x, y, base_c)
    cv.hline(12, 18, 2, c_st0)

    cv.px(10, 14, c_st3)
    cv.px(11, 15, c_st3)

    # --- Carved Floral / Hero Sword-Cross Relief on Front Face (x=12..17, y=7..16) ---
    for y in range(7, 17):
        cv.px(14, y, rc("coolwhite", 5) if y <= 13 else rc("coolwhite", 4))
        cv.px(15, y, c_st2)
    cv.hline(12, 17, 10, rc("coolwhite", 5))
    cv.hline(12, 17, 11, c_st2)
    cv.px(14, 10, rc("white", 6))
    cv.px(13, 10, rc("coolwhite", 5))
    cv.px(15, 10, rc("coolwhite", 4))
    cv.px(14, 9, rc("coolwhite", 5))

    # --- Moss-Draped Right Shoulder of Headstone (x=16..22, y=4..12) ---
    moss_patches = [
        (16, 4, 4), (17, 4, 5), (18, 4, 4), (19, 4, 3),
        (17, 5, 4), (18, 5, 5), (19, 5, 4), (20, 5, 2),
        (18, 6, 3), (19, 6, 4), (20, 6, 3), (21, 6, 1),
        (19, 7, 3), (20, 7, 4), (21, 7, 2),
        (19, 8, 2), (20, 8, 3), (21, 8, 2),
        (20, 9, 3), (21, 9, 1),
        (20, 10, 2), (21, 10, 2),
        (20, 11, 1),
    ]
    for mx, my, mi in moss_patches:
        cv.px(mx, my, rc("moss", mi))

    return cv


def _draw_blossom(cv: Canvas, cx: int, cy: int, kind: str) -> None:
    """Draw a crisp 5px ancient_hero Blue Moonflower (`blue`) or woodland white flower (`white`)."""
    # Dark foliage leaf backing around transparent edges so white/ice petals pop on light stone too
    for lx, ly in ((cx - 1, cy + 1), (cx + 1, cy + 1), (cx, cy + 2)):
        cv.px_if_empty(lx, ly, rc("foliage", 1))
    cv.px(cx, cy + 1, rc("foliage", 3))
    if kind == "blue":
        # ancient_hero Blue Moonflower (푸른 달맞이꽃): radiant azure-cyan bell petals + golden-white heart
        cv.px(cx, cy - 1, rc("glass", 6))
        cv.px(cx - 1, cy, rc("blue", 5))
        cv.px(cx + 1, cy, rc("blue", 4))
        cv.px(cx, cy + 1, rc("blue", 3))
        cv.px(cx, cy, rc("yellow", 5))
    else:
        # Peaceful white woodland blossom + warm cream-gold center
        cv.px(cx, cy - 1, rc("white", 6))
        cv.px(cx - 1, cy, rc("white", 5))
        cv.px(cx + 1, cy, rc("white", 4))
        cv.px(cx, cy + 1, rc("white", 5))
        cv.px(cx, cy, rc("cream", 4))


def build_flower_grave_stone() -> list[Canvas]:
    """Generate all 12 frames of `bd-v4-flower-grave-stone`."""
    static_base = _build_grave_static_base()

    flowers = [
        (6, 20, "white"),
        (25, 20, "blue"),
        (9, 20, "blue"),
        (22, 20, "white"),
        (13, 19, "blue"),
        (18, 19, "white"),
        (5, 24, "blue"),
        (26, 24, "blue"),
        (10, 23, "white"),
        (16, 22, "blue"),
        (21, 23, "blue"),
        (8, 26, "blue"),
        (23, 26, "white"),
        (13, 25, "white"),
        (19, 25, "blue"),
        (11, 28, "white"),
        (20, 28, "blue"),
    ]

    frames: list[Canvas] = []
    for f in range(12):
        cv = static_base.clone()
        phase = 2.0 * math.pi * (f / 12.0)

        for bx, by, kind in flowers:
            wave = math.sin(phase - bx * 0.24)
            dx = 1 if wave > 0.52 else (-1 if wave < -0.68 else 0)
            _draw_blossom(cv, bx + dx, by, kind)

        # 2 peaceful floating light motes drifting upward & looping cleanly across 12 frames
        t_a = f / 12.0
        ax = 7 + int(round(math.sin(phase) * 1.6))
        ay = int(round(16 - t_a * 11.0))
        if f not in (0, 11):
            cv.px(ax, ay, rc("white", 6) if f in (3, 4, 5, 6) else rc("yellow", 5))
            if f in (4, 5):
                cv.px(ax, ay + 1, rc("yellow", 4))

        f_b = (f + 6) % 12
        t_b = f_b / 12.0
        bx_m = 24 + int(round(math.cos(2.0 * math.pi * t_b) * 1.5))
        by_m = int(round(17 - t_b * 11.0))
        if f_b not in (0, 11):
            cv.px(bx_m, by_m, rc("white", 6) if f_b in (3, 4, 5, 6) else rc("glass", 6))
            if f_b in (4, 5):
                cv.px(bx_m, by_m + 1, rc("glass", 5))

        frames.append(cv)
    return frames


# ==============================================================================
# Entry Point
# ==============================================================================


def build_all() -> None:
    """Build & verify all 5 Pack-G elven_journey sprites."""
    save_png_kit("bd-v4-grimoire-lectern", build_grimoire_lectern(), rep_frame=2)
    save_png_kit("bd-v4-mage-staff-rack", build_mage_staff_rack(), rep_frame=2)
    save_png_kit("bd-v4-journey-wagon", build_journey_wagon(), rep_frame=0)
    save_png_kit("bd-v4-northern-waystone", build_northern_waystone(), rep_frame=0)
    save_png_kit("bd-v4-flower-grave-stone", build_flower_grave_stone(), rep_frame=2)


if __name__ == "__main__":
    build_all()
