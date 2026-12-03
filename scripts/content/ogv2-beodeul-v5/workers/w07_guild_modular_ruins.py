#!/usr/bin/env python3
"""Worker W07 — `beodeul-ogv2-v5` Carbon Medium 1-Pass Craftsmanship Generator.

Assigned 5 Sprites (Pack K-C Guild Counter & Ancient Stele + Pack L Modular White-Stone Ruin Walls):
1. `bd-v5-guild-reception-counter` (3x2 = 48x32px, 8f, land, ZERO text)
2. `bd-v5-ancient-continent-stele` (2x3 = 32x48px, 12f, land, ZERO text)
3. `bd-v5-ruin-wall-ew`            (3x2 = 48x32px, 1f, land, horizontally tileable)
4. `bd-v5-ruin-wall-ns`            (1x3 = 16x48px, 1f, land, vertically compatible)
5. `bd-v5-ruin-wall-breach`        (3x2 = 48x32px, 1f, land, clear walkthrough at dx=1 x=16..31)

Strictly locked to `fable-city.json` (`pv=0, av=0, #000000=0px`), material-native dark contours,
top-left directional sunlight, crisp 3/4 top planes, and zero text/letters.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

WORKERS_DIR = Path(__file__).resolve().parent
if str(WORKERS_DIR) not in sys.path:
    sys.path.insert(0, str(WORKERS_DIR))

from ogv2_craft_v5 import (  # noqa: E402
    TRANSPARENT,
    Canvas,
    draw_foliage_cluster,
    draw_ground_shadow,
    draw_sparkle,
    fill_wood_planks,
    hash2d,
    rc,
    save_png_kit,
    scatter_moss,
)


# ==============================================================================
# Shared Botanical & White-Marble Ruin Helpers
# ==============================================================================


def _draw_vine_trail(
    cv: Canvas,
    pts: list[tuple[int, int]],
    *,
    seed: int = 11,
    cast_shadow: bool = True,
) -> None:
    """Sculpt a sinuous creeping ivy stem with small 3/4 sunlit leaf clusters."""
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        cv.line(x0, y0, x1, y1, rc("foliage", 1))
    for idx, (vx, vy) in enumerate(pts):
        h = hash2d(vx, vy, seed + idx)
        if cast_shadow and cv.get(vx + 1, vy + 2)[3] != 0:
            cv.px(vx + 1, vy + 2, rc("stone", 1))
        # Leaf triad with top-left sunlit highlight and deep leaf pocket
        cv.px(vx, vy, rc("foliage", 3 + (h % 2)))
        cv.px(vx - 1, vy, rc("foliage", 4 + (h % 2)))
        cv.px(vx, vy - 1, rc("foliage", 5))
        if idx % 2 == 0:
            cv.px(vx + 1, vy, rc("foliage", 2))
            cv.px(vx - 1, vy + 1, rc("foliage", 2 + (h % 2)))
            cv.px(vx + 1, vy + 1, rc("foliage", 1))
        else:
            cv.px(vx, vy + 1, rc("foliage", 1))
            if (h & 3) == 0:
                cv.px(vx - 2, vy, rc("foliage", 4))


def _draw_moonflower(cv: Canvas, cx: int, cy: int, *, large: bool = True) -> None:
    """Delicate azure-white sanctuary moonflower (푸른 달맞이꽃 motif) nestled in dark basal leaves."""
    # Basal dark-green calyx leaves
    cv.px(cx - 1, cy + 1, rc("foliage", 1))
    cv.px(cx + 1, cy + 1, rc("foliage", 2))
    cv.px(cx, cy + 1, rc("foliage", 3))
    if large:
        cv.px(cx - 2, cy + 1, rc("foliage", 2))
        cv.px(cx - 1, cy, rc("blue", 4))
        cv.px(cx + 1, cy, rc("blue", 3))
        cv.px(cx, cy - 1, rc("glass", 6))
        cv.px(cx - 1, cy - 1, rc("blue", 5))
        cv.px(cx, cy, rc("white", 6))
    else:
        cv.px(cx - 1, cy, rc("blue", 5))
        cv.px(cx + 1, cy, rc("blue", 3))
        cv.px(cx, cy, rc("glass", 6))


def _paint_ew_ruin_column(cv: Canvas, x: int, *, seed: int = 307) -> None:
    """Paint one seamless modular column `x` (period 48) of the 3/4 white-marble & limestone wall."""
    xm = x % 48

    # Grounded contact shadow (y=30..31), periodic mod 48
    cv.px(x, 30, rc("ink", 0))
    if (xm + hash2d(xm, 31, seed)) % 3 != 0:
        cv.px(x, 31, rc("pavement", 1))

    # Back coping dark contour (y=4)
    cv.px(x, 4, rc("white", 0) if (xm % 5 != 0) else rc("stone", 1))

    # Broad sunlit 3/4 top coping slabs (y=5..10) + torus cornice molding (y=11)
    # Slab joints at xm in {7, 19, 31, 43} -> cleanly away from x=0 and x=47!
    is_coping_joint = xm in (7, 19, 31, 43)
    slab_id = ((xm + 5) % 48) // 12
    sh = hash2d(slab_id, 0, seed)
    for y in range(5, 10):
        ph = hash2d(xm, y, seed + 5)
        if is_coping_joint:
            c = rc("white", 2) if y < 8 else rc("stone", 3)
        elif y == 5:
            c = rc("white", 6) if (xm % 12 not in (6, 8)) else rc("white", 5)
        else:
            if (ph % 11) == 0:
                c = rc("stone", 6)
            elif (ph % 13) == 1:
                c = rc("white", 4)
            elif (ph % 7) == 0 or (sh % 2 == 0 and y in (6, 7)):
                c = rc("white", 6)
            else:
                c = rc("white", 5)
        cv.px(x, y, c)

    # Crisp sunlit front cornice lip (y=10) & projecting beveled torus (y=11)
    cv.px(x, 10, rc("white", 3) if is_coping_joint else rc("white", 6))
    cv.px(x, 11, rc("stone", 3) if is_coping_joint else rc("white", 3 if (xm % 4 == 0) else 4))

    # 4 courses of white-marble & weathered limestone ashlar on front face (y=12..29)
    # y=12: deep shadow under projecting coping cornice
    cv.px(x, 12, rc("stone", 1) if (xm % 6 == 0) else rc("white", 0))

    # Course 1 (y=13..15), 12px blocks, joints at {5, 17, 29, 41}
    j1 = xm in (5, 17, 29, 41)
    b1 = ((xm + 7) % 48) // 12
    for y in range(13, 16):
        ph = hash2d(xm, y, seed + 19)
        if j1 or y == 15:
            c = rc("white", 1) if (ph & 3) else rc("stone", 2)
        elif y == 13:
            c = rc("white", 5 if (b1 % 2 == 0) else 4)
        else:
            c = rc("stone", 6) if (ph % 7 == 0) else rc("white", 4 if (ph & 3) else 3)
        cv.px(x, y, c)

    # Course 2 (y=16..20), 12px staggered blocks, joints at {11, 23, 35} & {47? -> shift to 2,14,26,38!}
    j2 = xm in (2, 14, 26, 38)
    rx2 = (xm - 2) % 12
    b2 = ((xm - 2) % 48) // 12
    for y in range(16, 21):
        ph = hash2d(xm, y, seed + 31)
        if j2 or y == 20:
            c = rc("white", 1) if (ph & 3) else rc("stone", 2)
        elif y == 16:
            c = rc("white", 6 if (rx2 in (1, 2, 3) and b2 % 2 == 0) else 5)
        else:
            # Subtle sunken classical panel bevel on alternating blocks
            if b2 in (1, 3) and 3 <= rx2 <= 9 and y in (17, 18):
                c = rc("white", 2) if y == 17 else rc("white", 4)
            elif (ph % 8) == 0:
                c = rc("stone", 5)
            elif (ph % 9) == 1:
                c = rc("white", 5)
            else:
                c = rc("white", 3 if y == 19 else 4)
        cv.px(x, y, c)

    # Course 3 (y=21..25), 12px staggered blocks, joints at {8, 20, 32, 44}
    j3 = xm in (8, 20, 32, 44)
    rx3 = (xm - 8) % 12
    for y in range(21, 26):
        ph = hash2d(xm, y, seed + 47)
        if j3 or y == 25:
            c = rc("stone", 2) if (ph & 1) else rc("white", 1)
        elif y == 21:
            c = rc("white", 5 if rx3 < 5 else 4)
        else:
            if (ph % 5) == 0:
                c = rc("stone", 5 if y < 24 else 4)
            else:
                c = rc("white", 3 if y < 24 else 2)
        cv.px(x, y, c)

    # Course 4 / Molded Plinth Base (y=26..29), joints at {3, 15, 27, 39}
    j4 = xm in (3, 15, 27, 39)
    cv.px(x, 26, rc("stone", 3) if j4 else rc("white", 4))
    for y in (27, 28):
        ph = hash2d(xm, y, seed + 61)
        if j4:
            cv.px(x, y, rc("stone", 1))
        else:
            cv.px(x, y, rc("stone", 4 if y == 27 else 3) if (ph & 1) else rc("white", 2))
    cv.px(x, 29, rc("stone", 0) if (xm % 4 != 0) else rc("stone", 1))


# ==============================================================================
# 1. bd-v5-guild-reception-counter (3x2 = 48x32px, 8 frames, ZERO text)
# ==============================================================================


def build_guild_reception_counter() -> None:
    """Outdoor Mercenary / Adventurer Guild Quest & Payout Booth (48x32, 8f)."""
    w, h, n_frames = 48, 32, 8
    base = Canvas(w, h)

    # 1. Grounded 2-step contact shadow beneath oak counter & corner posts
    draw_ground_shadow(base, 23.5, 29.3, 22.0, 2.3)
    for x in range(3, 45):
        base.px_if_empty(x, 30, rc("ink", 0) if 5 <= x <= 42 else rc("pavement", 1))
        if (x % 2 == 0) and 4 <= x <= 43:
            base.px_if_empty(x, 31, rc("pavement", 1))

    # 2. Shaded under-canopy booth back interior (y=9..14) for rich 3/4 depth
    base.rect(5, 9, 42, 14, rc("darkwood", 1))
    base.hline(5, 42, 9, rc("darkwood", 0))
    # Back timber posts & cross-ledger shelf with rolled map scrolls (zero text)
    for bx in (5, 23, 41):
        base.rect(bx, 9, bx + 1, 14, rc("darkwood", 2))
        base.vline(bx, 9, 14, rc("wood", 2))
    base.hline(7, 40, 12, rc("darkwood", 3))
    # Rolled quest scrolls tucked on back shelf (x=14..18, y=10..11)
    for sx in (14, 16, 18):
        base.px(sx, 10, rc("cream", 4))
        base.px(sx, 11, rc("cream", 3))
        base.px(sx + 1, 11, rc("red", 2))

    # 3. Sturdy Front Timber Corner Posts (x=2..4 & x=43..45, y=7..29) + knee braces
    for px0, is_left in ((2, True), (43, False)):
        for y in range(7, 30):
            if is_left:
                base.px(px0, y, rc("wood", 0))
                base.px(px0 + 1, y, rc("wood", 5 if y < 18 else 4))
                base.px(px0 + 2, y, rc("wood", 3 if y < 20 else 2))
            else:
                base.px(px0, y, rc("wood", 4 if y < 18 else 3))
                base.px(px0 + 1, y, rc("wood", 2))
                base.px(px0 + 2, y, rc("wood", 0))
        base.hline(px0, px0 + 2, 29, rc("wood", 0))
        # Wrought-iron post straps & brass rivets
        for sy in (12, 26):
            base.hline(px0, px0 + 2, sy, rc("steel", 1))
            base.px(px0 + 1, sy, rc("steel", 4))
            base.px(px0 + (1 if is_left else 0), sy, rc("yellow", 3))
    # Diagonal timber knee braces under canopy
    base.line(5, 12, 7, 10, rc("wood", 3))
    base.line(5, 11, 6, 10, rc("wood", 4))
    base.line(42, 12, 40, 10, rc("wood", 2))
    base.line(42, 11, 41, 10, rc("wood", 3))

    # 4. Paneled Oak Front Counter (3/4 top slab y=14..19, wainscot body y=20..29)
    fill_wood_planks(base, 4, 15, 43, 18, ramp="wood", base=5, plank_size=2, vertical=False, seed=53, contour=False)
    base.hline(4, 43, 14, rc("wood", 1))
    base.vline(3, 15, 19, rc("wood", 0))
    base.vline(44, 15, 19, rc("wood", 0))
    # Warm sunlit oak polish & overhanging bullnose front lip at y=19
    for x in range(4, 44):
        if (hash2d(x, 16, 91) % 5) == 0:
            base.px(x, 16, rc("cedar", 5))
        base.px(x, 19, rc("cedar", 6 if x < 30 else 5))
    # 1px deep shadow cast by overhanging countertop lip
    base.hline(5, 42, 20, rc("darkwood", 0))

    # Front oak stiles & 3 recessed wainscot panels (y=21..27)
    base.rect(4, 21, 43, 27, rc("wood", 3))
    base.vline(4, 20, 29, rc("wood", 0))
    base.vline(43, 20, 29, rc("wood", 0))
    for sx in (5, 16, 17, 30, 31, 42):
        base.vline(sx, 21, 27, rc("wood", 4 if sx in (5, 17, 31) else 2))

    for p0, p1 in ((6, 15), (18, 29), (32, 41)):
        fill_wood_planks(base, p0 + 1, 22, p1 - 1, 26, ramp="wood", base=3, plank_size=3, vertical=True, seed=p0, contour=False)
        base.hline(p0, p1, 21, rc("darkwood", 1))
        base.vline(p0, 21, 27, rc("darkwood", 1))
        base.hline(p0 + 1, p1, 27, rc("wood", 5))
        base.vline(p1, 22, 27, rc("wood", 4))

    # Wordless Guild Crest Boss on center panel (golden shield + crossed silver blades, ZERO text)
    base.rect(22, 22, 25, 25, rc("yellow", 3))
    base.px(22, 22, rc("yellow", 5))
    base.px(23, 22, rc("yellow", 5))
    base.px(22, 26, rc("darkwood", 1))
    base.px(25, 26, rc("darkwood", 1))
    base.hline(23, 24, 26, rc("yellow", 4))
    base.rect(23, 23, 24, 25, rc("midori", 3))
    base.px(22, 22, rc("steel", 6))
    base.px(25, 22, rc("steel", 5))
    base.px(23, 24, rc("yellow", 5))
    base.px(24, 23, rc("steel", 6))

    # Molded oak/iron plinth kickplate (y=28..29)
    base.hline(5, 42, 28, rc("darkwood", 3))
    base.hline(4, 43, 29, rc("wood", 0))
    for bx in (5, 6, 41, 42):
        base.px(bx, 28, rc("steel", 3))

    # 5. Static Countertop Props (Book, Inkwell, Hourglass frame, Payout Coffer)
    # (A) Open Quest Register Book (x=12..21, y=14..18) — ZERO letters, pure page blocks & bookmark
    base.rect(12, 14, 21, 18, rc("cha", 2))
    base.hline(12, 21, 18, rc("cha", 1))
    # Left & right open parchment pages
    base.rect(13, 14, 16, 17, rc("cream", 6))
    base.rect(17, 14, 20, 17, rc("cream", 5))
    base.vline(16, 14, 17, rc("cream", 3))  # center spine crease
    # Abstract 1px non-text ink rule dots + crimson wax seal + hanging gold ribbon
    base.px(14, 15, rc("cream", 3))
    base.px(15, 16, rc("cream", 3))
    base.px(18, 15, rc("cream", 3))
    base.px(19, 16, rc("red", 3))  # wax seal dot
    base.px(16, 18, rc("red", 4))
    base.px(16, 19, rc("yellow", 4))
    base.px(16, 20, rc("yellow", 3))

    # Inkwell at (22..23, 15..17) — leaves crisp breathing room before brass hourglass at x=29
    base.rect(22, 16, 23, 17, rc("kuro", 2))
    base.px(22, 15, rc("steel", 5))
    base.px(23, 15, rc("kuro", 0))
    base.px(24, 17, rc("wood", 2))  # contact shadow

    # (B) Brass Hourglass Frame (x=29..32, y=12..17)
    base.hline(29, 32, 12, rc("yellow", 4))
    base.px(29, 12, rc("yellow", 5))
    base.hline(29, 32, 17, rc("yellow", 3))
    base.px(32, 17, rc("cha", 2))
    base.vline(29, 13, 16, rc("cha", 4))
    base.vline(32, 13, 16, rc("cha", 3))
    # Upper & lower glass bulbs
    for gy in (13, 14, 15, 16):
        base.px(30, gy, rc("glass", 5))
        base.px(31, gy, rc("glass", 3))
    base.px(30, 13, rc("glass", 6))

    # (C) Iron-Bound Payout Coffer Brimming with Gold Coins (x=34..41, y=11..18)
    # Tilted open arched chest lid at back (y=11..12)
    base.hline(35, 40, 11, rc("steel", 2))
    base.rect(34, 12, 41, 13, rc("darkwood", 1))
    for sx in (34, 37, 41):
        base.px(sx, 12, rc("steel", 3))
    # Overflowing heaped gold coins inside open chest mouth (x=35..40, y=12..14)
    for cx_c in (36, 37, 38, 39):
        base.px(cx_c, 12, rc("yellow", 5 if cx_c in (36, 38) else 4))
    for cx_c in range(35, 41):
        base.px(cx_c, 13, rc("yellow", 5 if (cx_c % 2 == 1) else 4))
        base.px(cx_c, 14, rc("orange", 4) if cx_c in (36, 39) else rc("yellow", 4))
    base.vline(34, 13, 14, rc("steel", 3))
    base.vline(41, 13, 14, rc("steel", 1))
    # Coffer front oak-and-iron body (y=15..18) — crisp iron lip at y=15 separates coins from box!
    base.rect(34, 15, 41, 18, rc("darkwood", 3))
    base.hline(34, 41, 15, rc("steel", 2))
    base.px(35, 15, rc("steel", 4))
    base.px(40, 15, rc("steel", 3))
    base.hline(34, 41, 18, rc("darkwood", 0))
    base.vline(34, 15, 18, rc("steel", 4))
    base.vline(41, 15, 18, rc("steel", 1))
    # Iron & brass front lock hasp (distinct against dark oak front)
    base.px(37, 16, rc("steel", 5))
    base.px(38, 16, rc("yellow", 4))
    base.px(37, 17, rc("steel", 2))
    base.px(38, 17, rc("cha", 3))
    # Neat mini stack of payout gold coins beside coffer at x=33
    base.px(33, 16, rc("yellow", 5))
    base.px(33, 17, rc("yellow", 4))
    base.px(33, 18, rc("yellow", 2))

    # (D) Desk Lantern Cage (x=6..11, y=11..18)
    base.hline(7, 10, 18, rc("kuro", 1))
    base.hline(7, 10, 17, rc("yellow", 3))
    base.vline(7, 13, 16, rc("kuro", 1))
    base.vline(10, 13, 16, rc("kuro", 1))
    base.hline(6, 11, 12, rc("kuro", 2))
    base.hline(7, 10, 11, rc("kuro", 3))
    base.px(8, 11, rc("yellow", 4))

    # 6. Top Wooden Canopy Ridge Pole (y=1, x=3..44) with Brass Acorn Finials
    base.hline(3, 44, 1, rc("wood", 4))
    base.hline(4, 36, 1, rc("wood", 5))
    base.px(2, 1, rc("yellow", 5))
    base.px(3, 1, rc("yellow", 3))
    base.px(44, 1, rc("yellow", 4))
    base.px(45, 1, rc("yellow", 2))

    # 7. Per-Frame Canopy Valance Flutter, Quill Sway, Sand Trickle, Coin Glint & Lantern Flicker
    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / n_frames)

        # (a) Sloped Green-and-Cream Striped Canvas Canopy (y=2..8) + Fluttering Scallops (y=8..10)
        for y in range(2, 9):
            inset = (8 - y) // 3  # x=3..44 at y=2 widening to x=1..46 at y=8
            x_left = 1 + inset
            x_right = 46 - inset
            for x in range(x_left, x_right + 1):
                if x == x_left or x == x_right:
                    cv.px(x, y, rc("midori", 0))
                    continue
                # Perspective-fanned 9 stripes across canopy width
                rel = (x - x_left) / max(1.0, (x_right - x_left))
                s_idx = min(8, int(rel * 9.0))
                s_pos = (rel * 9.0) - s_idx
                is_green = (s_idx % 2) == 0
                is_seam = s_pos < 0.14 and s_idx > 0
                if is_green:
                    if is_seam:
                        c = rc("midori", 2)
                    elif y <= 3:
                        c = rc("midori", 5)
                    elif y <= 6:
                        c = rc("midori", 4)
                    else:
                        c = rc("midori", 3)
                else:
                    if is_seam:
                        c = rc("cream", 3)
                    elif y <= 3:
                        c = rc("cream", 6)
                    elif y <= 6:
                        c = rc("cream", 5)
                    else:
                        c = rc("cream", 4)
                cv.px(x, y, c)

        # Scalloped valance (9 scallops across x=1..45, fluttering 1px in traveling breeze)
        for s_idx in range(9):
            sx0 = 1 + s_idx * 5
            is_green = (s_idx % 2) == 0
            wave = math.sin(phase - s_idx * 0.85)
            lift = 1 if wave > 0.25 else 0  # 1px breeze flutter
            for dx in range(5):
                x = sx0 + dx
                if x < 1 or x > 46:
                    continue
                is_tab_mid = dx in (1, 2, 3)
                drop = (1 if is_tab_mid else 0) + (1 - lift if is_tab_mid else 0)
                y_bot = 8 + drop  # y=8..10
                for vy in range(8, y_bot + 1):
                    if vy == y_bot:
                        c = rc("midori", 1) if is_green else rc("cream", 2)
                    else:
                        bright_lip = lift == 1 and dx == 2
                        if is_green:
                            c = rc("midori", 5 if bright_lip else 3)
                        else:
                            c = rc("cream", 6 if bright_lip else 4)
                    cv.px(x, vy, c)
                # Soft cast shadow immediately under valance tab onto booth interior
                if y_bot + 1 <= 11 and 5 <= x <= 42:
                    cv.px(x, y_bot + 1, rc("darkwood", 0))
        cv.px(46, 8, rc("midori", 0))
        cv.px(46, 9, rc("midori", 1))

        # (b) White Feather Quill in Inkwell (gentle 1px tip sway in breeze)
        q_shift = 1 if f in (2, 3, 4) else 0
        cv.px(23, 15, rc("yellow", 4))  # brass nib collar
        cv.px(23, 14, rc("white", 5))
        cv.px(24, 13, rc("white", 6))
        cv.px(24, 14, rc("white", 4))
        cv.px(25, 12 + q_shift, rc("white", 6))
        cv.px(25, 13 + q_shift, rc("white", 5))
        cv.px(26, 11 + q_shift, rc("white", 6))
        cv.px(26, 12 + q_shift, rc("white", 3))

        # (c) Brass Hourglass Falling Sand Animation
        cv.px(30, 14, rc("yellow", 4 if f < 5 else 3))
        cv.px(31, 14, rc("glass", 4 if f >= 4 else 3) if f >= 6 else rc("yellow", 3))
        if f % 2 == 0:
            cv.px(30, 15, rc("yellow", 5))
        cv.px(30, 16, rc("yellow", 5))
        cv.px(31, 16, rc("yellow", 4 if f >= 3 else 3))

        # (d) Payout Gold Coffer Twinkling Specular Glint
        glint_x = 36 + (f % 4)
        cv.px(glint_x, 12 if (f % 2 == 0) else 13, rc("cream", 6))

        # (e) Warmly Flickering Desk Lantern + Countertop Warm Light Cast
        hot = f in (1, 2, 5, 6)
        cv.px(8, 14, rc("cream", 6) if hot else rc("yellow", 5))
        cv.px(9, 14, rc("yellow", 5 if hot else 4))
        cv.px(8, 15, rc("yellow", 5))
        cv.px(9, 15, rc("orange", 4 if hot else 3))
        cv.px(8, 16, rc("orange", 4))
        cv.px(9, 16, rc("yellow", 4))
        cv.px(8, 13, rc("yellow", 4) if hot else rc("glass", 4))
        cv.px(9, 13, rc("orange", 3) if (f % 3 == 0) else rc("glass", 3))
        # Subtle warm glow pool on oak planks around lantern base
        for gx in (6, 11, 12):
            cv.px(gx, 17, rc("cedar", 6 if hot and gx != 12 else 5))
        if hot:
            cv.px(11, 16, rc("cedar", 6))

        frames.append(cv)

    save_png_kit("bd-v5-guild-reception-counter", frames, rep_frame=2)


# ==============================================================================
# 2. bd-v5-ancient-continent-stele (2x3 = 32x48px, 12 frames, ZERO text)
# ==============================================================================


def build_ancient_continent_stele() -> None:
    """Unknown-Continent Lost-Civilization Arcane Monolith Stele (32x48, 12f)."""
    w, h, n_frames = 32, 48, 12
    base = Canvas(w, h)

    # 1. Grounded 2-step contact shadow beneath stepped stone plinth
    draw_ground_shadow(base, 15.8, 44.8, 14.2, 2.5)
    for x in range(3, 29):
        base.px_if_empty(x, 46, rc("ink", 0) if 6 <= x <= 26 else rc("pavement", 1))

    # 2. Static Stepped Mossy Stone Plinth (y=34..46)
    # Lower broad step: 3/4 sunlit top plane (y=40..42, x=3..28) + ashlar front (y=43..46, x=2..29)
    for y in range(40, 43):
        for x in range(3, 29):
            if x in (3, 28) and y == 40:
                continue
            is_joint = x in (9, 16, 23)
            if is_joint:
                c = rc("stone", 3)
            elif y == 40 or y == 42:
                c = rc("stone", 6 if x < 21 else 5)
            else:
                c = rc("stone", 5 if (hash2d(x, y, 7) % 3) else 6)
            base.px(x, y, c)
    base.hline(4, 27, 39, rc("stone", 1))

    for y in range(43, 47):
        for x in range(2, 30):
            if x in (2, 29) or y == 46:
                base.px(x, y, rc("stone", 0))
                continue
            is_joint = x in (8, 15, 22)
            if is_joint:
                c = rc("stone", 1)
            elif y == 43:
                c = rc("stone", 5 if x < 18 else 4)
            else:
                c = rc("stone", 3 if (x < 20 and y == 44) else 2)
            base.px(x, y, c)
    # Weathered chip on right plinth step
    base.px(27, 40, rc("stone", 2))
    base.px(28, 41, rc("stone", 2))

    # Upper socket pedestal step (x=5..26, y=34..40)
    for y in range(34, 37):
        for x in range(5, 27):
            is_joint = x in (11, 20)
            if x in (5, 26):
                c = rc("stone", 1)
            elif is_joint:
                c = rc("stone", 3)
            elif y in (34, 36):
                c = rc("stone", 6 if x < 19 else 5)
            else:
                c = rc("stone", 5)
            base.px(x, y, c)
    for y in range(37, 41):
        for x in range(5, 27):
            if x in (5, 26):
                base.px(x, y, rc("stone", 0))
            elif y == 40:
                base.px(x, y, rc("stone", 1))
            elif 9 <= x <= 21 and y in (38, 39):
                # Sunken carved plinth frieze groove
                base.px(x, y, rc("stone", 2 if y == 38 else 4))
            else:
                base.px(x, y, rc("stone", 4 if x < 18 else 3))

    # Aged bronze clamp brackets clasping monolith into plinth (cha + midori verdigris)
    for bx0, is_left in ((6, True), (22, False)):
        base.rect(bx0, 34, bx0 + 2, 38, rc("cha", 3 if is_left else 2))
        base.vline(bx0, 34, 38, rc("cha", 5 if is_left else 4))
        base.px(bx0 + 1, 35, rc("midori", 3))
        base.px(bx0 + 1, 37, rc("cha", 1))

    # Static mossy tufts on plinth crevices
    scatter_moss(base, 3, 40, 9, 45, density=3, seed=81)
    scatter_moss(base, 22, 41, 28, 45, density=3, seed=89)
    for mx, my, mc in ((4, 42, 3), (5, 43, 4), (6, 42, 2), (24, 42, 3), (25, 43, 2)):
        base.px(mx, my, rc("moss", mc))

    # 3. Monolith Slab: 3/4 Top Bevel + Right Depth Wall + Aged Bronze Frame + Obsidian Face
    # Front face centered at cx = 15: left frame x=6..8, obsidian x=9..21, right frame x=22..24,
    # 3/4 right slab thickness x=25..26!
    # Stepped Pediment Crown (y=2..7) with visible 3/4 sunlit top thickness plane
    crown_rows = [
        (2, 12, 18, 19),  # (y, x_l, x_r_front, x_r_side)
        (3, 10, 20, 21),
        (4, 8, 22, 23),
        (5, 7, 23, 25),
        (6, 6, 24, 26),
        (7, 6, 24, 26),
    ]
    for y, xl, xrf, xrs in crown_rows:
        for x in range(xl, xrs + 1):
            if x == xl or (y == 2 and x <= xrf):
                base.px(x, y, rc("cha", 1) if y >= 4 else rc("kuro", 0))
            elif x > xrf:
                base.px(x, y, rc("kuro", 0 if x == xrs else 2))
            elif y <= 4:
                # 3/4 sunlit top bevel of dark slate & bronze cap
                base.px(x, y, rc("kawara", 5 if x < 16 else 4))
            else:
                # Stepped aged-bronze crown molding
                base.px(x, y, rc("cha", 6 if (y == 5 and x < 17) else (4 if x < 19 else 3)))

    # Main Monolith Shaft (y=8..34)
    for y in range(8, 35):
        # Left aged-bronze frame molding (x=6..8)
        base.px(6, y, rc("cha", 0))
        base.px(7, y, rc("cha", 5 if y < 22 else 4))
        base.px(8, y, rc("cha", 3 if y < 25 else 2))
        # Right aged-bronze frame molding (x=22..24)
        base.px(22, y, rc("cha", 4 if y < 18 else 3))
        base.px(23, y, rc("cha", 2))
        base.px(24, y, rc("cha", 1))
        # 3/4 Right obsidian-slate thickness plane (x=25..26)
        if y <= 33:
            base.px(25, y, rc("kuro", 2 if (y % 6 != 0) else 1))
            base.px(26, y, rc("kuro", 0))

    # Basal aged-bronze sill (y=33..34, x=7..24)
    base.hline(7, 23, 33, rc("cha", 4))
    base.hline(7, 24, 34, rc("cha", 2))
    # Oxidized sea-green verdigris patina & bronze rivets on frame
    for vx, vy, vi in (
        (7, 9, 4), (8, 10, 3), (7, 19, 3), (8, 28, 3),
        (22, 8, 3), (23, 15, 2), (22, 25, 3), (23, 26, 2), (14, 6, 4), (16, 6, 3),
    ):
        base.px(vx, vy, rc("midori", vi))
    for ry_r in (11, 18, 25, 31):
        base.px(7, ry_r, rc("cha", 6))
        base.px(22, ry_r, rc("cha", 5))

    # Dark Obsidian-Slate Inner Tablet Field (x=9..21, y=7..32)
    for y in range(7, 33):
        for x in range(9, 22):
            if x in (9, 21) or y in (7, 32):
                base.px(x, y, rc("kuro", 0))
                continue
            # Subtle top-left diagonal specular slate sheen
            diag = x + y
            ph = hash2d(x, y, 131)
            if 20 <= diag <= 24 and x <= 15:
                c = rc("kawara", 3 if (ph & 1) else 2)
            elif diag < 30:
                c = rc("kuro", 2 if (ph % 4 != 0) else 3)
            else:
                c = rc("kuro", 1 if (ph % 3 != 0) else 2)
            base.px(x, y, c)

    # 4. Creeping Jungle Vines framing upper-right shoulder & lower-left flank (off circuit center!)
    draw_foliage_cluster(base, 22, 6, 3, ramp="foliage", seed=201)
    _draw_vine_trail(base, [(21, 5), (23, 8), (24, 11), (23, 14), (25, 17)], seed=205, cast_shadow=False)
    _draw_vine_trail(base, [(6, 37), (6, 33), (7, 29), (8, 26), (7, 23)], seed=211, cast_shadow=False)
    # Tiny glowing cyan-amber jungle buds on vines
    base.px(24, 9, rc("teal", 5))
    base.px(6, 31, rc("yellow", 4))

    # 5. Deeply Engraved Concentric Geometric Sun-and-Conduit Circuits (ZERO letters/text!)
    # Purely symmetrical around cx = 15 across x=10..20, y=8..32.
    # Each node tuple: (x, y, tier 0..4, role: 'conduit' | 'ring' | 'node' | 'core')
    circuit_pts: list[tuple[int, int, int, str]] = [
        # Tier 0 (y=29..32): Base Root Socket & Twin Stepped Entry Conduits
        (15, 32, 0, "node"), (14, 31, 0, "ring"), (15, 31, 0, "core"), (16, 31, 0, "ring"), (15, 30, 0, "node"),
        (11, 32, 0, "conduit"), (11, 31, 0, "conduit"), (11, 30, 0, "node"), (12, 29, 0, "conduit"),
        (19, 32, 0, "conduit"), (19, 31, 0, "conduit"), (19, 30, 0, "node"), (18, 29, 0, "conduit"),
        # Tier 1 (y=24..28): Parallel Stepped Bus & Central Crossbar
        (15, 29, 1, "conduit"), (15, 28, 1, "conduit"), (14, 27, 1, "ring"), (15, 27, 1, "node"), (16, 27, 1, "ring"),
        (15, 26, 1, "conduit"), (15, 25, 1, "conduit"), (15, 24, 1, "conduit"),
        (12, 28, 1, "conduit"), (11, 27, 1, "conduit"), (11, 26, 1, "conduit"), (11, 25, 1, "node"), (12, 25, 1, "conduit"),
        (18, 28, 1, "conduit"), (19, 27, 1, "conduit"), (19, 26, 1, "conduit"), (19, 25, 1, "node"), (18, 25, 1, "conduit"),
        # Tier 2 (y=19..23): Interlocked Geometric Rhombus Gate
        (15, 23, 2, "ring"), (14, 22, 2, "ring"), (16, 22, 2, "ring"),
        (13, 21, 2, "node"), (15, 21, 2, "core"), (17, 21, 2, "node"),
        (14, 20, 2, "ring"), (16, 20, 2, "ring"), (15, 19, 2, "ring"),
        (11, 22, 2, "conduit"), (11, 21, 2, "conduit"), (12, 21, 2, "conduit"),
        (19, 22, 2, "conduit"), (19, 21, 2, "conduit"), (18, 21, 2, "conduit"),
        # Tier 3 (y=11..18): Concentric Sun-Disk & Symmetrical Ray Spokes
        (15, 18, 3, "conduit"),
        (14, 17, 3, "ring"), (15, 17, 3, "node"), (16, 17, 3, "ring"),
        (13, 16, 3, "ring"), (17, 16, 3, "ring"),
        (12, 15, 3, "ring"), (18, 15, 3, "ring"),
        (12, 14, 3, "node"), (18, 14, 3, "node"),
        (12, 13, 3, "ring"), (18, 13, 3, "ring"),
        (13, 12, 3, "ring"), (17, 12, 3, "ring"),
        (14, 11, 3, "ring"), (15, 11, 3, "node"), (16, 11, 3, "ring"),
        # Inner Sun Core
        (15, 15, 3, "node"), (14, 14, 3, "node"), (15, 14, 3, "core"), (16, 14, 3, "node"), (15, 13, 3, "node"),
        # Cardinal & Diagonal Sun Rays
        (10, 14, 3, "conduit"), (20, 14, 3, "conduit"),
        (11, 11, 3, "conduit"), (19, 11, 3, "conduit"),
        (11, 17, 3, "conduit"), (19, 17, 3, "conduit"),
        # Tier 4 (y=8..10): Apex Crown Prism Node
        (15, 10, 4, "conduit"), (13, 10, 4, "conduit"), (17, 10, 4, "conduit"),
        (14, 9, 4, "ring"), (15, 9, 4, "core"), (16, 9, 4, "ring"),
        (15, 8, 4, "node"),
    ]
    circuit_xy = {(x, y) for x, y, _, _ in circuit_pts}

    # Carve recessed dark channels into static base first
    for cx_p, cy_p, _, role in circuit_pts:
        base.px(cx_p, cy_p, rc("teal", 0) if role in ("core", "node") else rc("kuro", 0))

    # 6. 12-Frame Sequential Bottom-to-Top Turquoise-Gold Illumination
    # Bottom-to-top surge climbs f11 -> f0 -> f1 -> f2(rep_frame=2, sun-disk lit!) -> f3..f5(apex blaze) -> f6..f10(ebb)
    tier_levels_by_frame = [
        # (t0, t1, t2, t3, t4) where 0=dormant, 1=dim, 2=mid-teal, 3=bright-cyan, 4=peak-gold-cyan
        (3, 2, 0, 0, 0),  # f0: base socket & lower conduits surge upward
        (3, 3, 3, 1, 0),  # f1: lower bus & rhombus gate ignite, sun rim touched
        (4, 4, 4, 4, 2),  # f2: concentric sun-disk & golden sun core illuminate (rep_frame=2!)
        (4, 4, 4, 4, 4),  # f3: surge reaches top apex prism — full turquoise-gold blaze!
        (4, 4, 4, 4, 4),  # f4: sustained zenith resonance
        (3, 4, 4, 4, 4),  # f5: upper sun & crown resonating brightly
        (2, 3, 3, 4, 3),  # f6: lower conduits begin cooling while sun lingers
        (2, 2, 3, 3, 2),  # f7: turquoise afterglow across mid-upper tiers
        (1, 2, 2, 2, 1),  # f8: fading turquoise circuit trace
        (1, 1, 1, 2, 1),  # f9: soft cyan embers in sun-disk
        (1, 1, 0, 1, 0),  # f10: dormant obsidian stillness
        (2, 0, 0, 0, 0),  # f11: root socket awakens at bottom for next upward surge
    ]

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        t_lvls = tier_levels_by_frame[f]

        # Subtle obsidian surface glow adjacent to intensely lit nodes
        for cx_p, cy_p, tier, role in circuit_pts:
            lvl = t_lvls[tier]
            if lvl >= 3 and role in ("core", "node"):
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = cx_p + dx, cy_p + dy
                    if 10 <= nx <= 20 and 8 <= ny <= 31 and (nx, ny) not in circuit_xy:
                        cv.px(nx, ny, rc("teal", 2 if lvl == 4 else 1))

        # Paint engraved circuit channels & luminous cores
        for cx_p, cy_p, tier, role in circuit_pts:
            lvl = t_lvls[tier]
            if lvl == 0:
                c = rc("teal", 1) if role == "core" else rc("kuro", 0)
            elif lvl == 1:
                c = rc("teal", 2 if role in ("core", "node") else 1)
            elif lvl == 2:
                if role == "core":
                    c = rc("glass", 5)
                elif role == "node":
                    c = rc("teal", 4)
                else:
                    c = rc("teal", 3)
            elif lvl == 3:
                if role == "core":
                    c = rc("yellow", 4) if tier >= 3 else rc("glass", 6)
                elif role == "node":
                    c = rc("glass", 5)
                elif role == "ring":
                    c = rc("teal", 5)
                else:
                    c = rc("teal", 4)
            else:  # lvl == 4 (peak turquoise-gold arcane resonance)
                if role == "core":
                    c = rc("yellow", 5)
                elif role == "node":
                    c = rc("yellow", 4) if (tier == 3 and f in (2, 3, 4)) else rc("glass", 6)
                elif role == "ring":
                    c = rc("glass", 5 if (cx_p + cy_p + f) % 2 == 0 else 6)
                else:
                    c = rc("teal", 5)
            cv.px(cx_p, cy_p, c)

        # Peak apex & sun-core star glints during resonance frames f=2..4
        if f == 3:
            draw_sparkle(cv, 15, 9, 2, core=rc("yellow", 5), arm=rc("glass", 6))
            cv.px(15, 14, rc("yellow", 5))
        elif f in (2, 4):
            cv.px(15, 7, rc("teal", 4))
            cv.px(15, 14, rc("yellow", 5))

        frames.append(cv)

    save_png_kit("bd-v5-ancient-continent-stele", frames, rep_frame=2)


# ==============================================================================
# 3. bd-v5-ruin-wall-ew (3x2 = 48x32px, 1 frame static, seamless horizontal)
# ==============================================================================


def build_ruin_wall_ew() -> None:
    """Modular Horizontal Ancient Sanctuary / Ruin Wall (48x32, 1f, x=0..47 seamless)."""
    cv = Canvas(48, 32)

    # 1. Paint seamless white-marble & pale-limestone masonry across x=0..47
    for x in range(48):
        _paint_ew_ruin_column(cv, x, seed=307)

    # 2. Weathered coping chip at x=29..34, y=4..8 (exposing fractured inner limestone)
    for x in range(30, 34):
        cv.px(x, 4, TRANSPARENT)
    cv.px(29, 4, rc("stone", 1))
    cv.px(34, 4, rc("stone", 1))
    cv.hline(30, 33, 5, rc("stone", 1))
    cv.hline(30, 33, 6, rc("stone", 3))
    cv.px(31, 6, rc("stone", 4))
    cv.px(32, 6, rc("white", 3))
    cv.hline(31, 32, 7, rc("stone", 4))
    cv.px(30, 7, rc("white", 3))

    # Subtle weathered hairline stone crack at x=25..26, y=16..23
    for cy_c, cx_c in ((16, 25), (17, 25), (18, 26), (19, 26), (21, 26), (22, 27)):
        cv.px(cx_c, cy_c, rc("stone", 1 if cy_c < 20 else 2))

    # 3. Creeping Green Sanctuary Ivy (kept safely inside x=6..15 & x=36..44 so x=0/47 tile cleanly!)
    draw_foliage_cluster(cv, 10, 8, 3, ramp="foliage", seed=313)
    _draw_vine_trail(cv, [(8, 6), (10, 10), (12, 13), (11, 17), (9, 20)], seed=317)
    _draw_vine_trail(cv, [(12, 9), (14, 12), (14, 15)], seed=321)
    # Right-side basal creeping ivy & moss
    _draw_vine_trail(cv, [(41, 28), (40, 25), (38, 22), (39, 19)], seed=331)
    scatter_moss(cv, 5, 25, 16, 29, density=3, seed=337)
    scatter_moss(cv, 35, 25, 44, 29, density=3, seed=341)

    # 4. Tiny Azure-White Moonflowers (푸른 달맞이꽃) blooming along mossy base
    _draw_moonflower(cv, 9, 28, large=True)
    _draw_moonflower(cv, 13, 29, large=False)
    _draw_moonflower(cv, 38, 28, large=True)
    _draw_moonflower(cv, 42, 29, large=False)

    save_png_kit("bd-v5-ruin-wall-ew", [cv], rep_frame=0)


# ==============================================================================
# 4. bd-v5-ruin-wall-ns (1x3 = 16x48px, 1 frame static)
# ==============================================================================


def build_ruin_wall_ns() -> None:
    """Modular Vertical Ancient Sanctuary / Ruin Wall (16x48, 1f, x=2..13, y=0..47)."""
    cv = Canvas(16, 48)

    # 1. Grounded contact shadow under south end-pier (y=47) & subtle east base shadow (x=14)
    for x in range(2, 15):
        cv.px(x, 47, rc("ink", 0) if 3 <= x <= 12 else rc("pavement", 1))
    for y in range(35, 47):
        if y % 2 == 0 or y >= 42:
            cv.px(14, y, rc("pavement", 1))

    # 2. Sunlit 3/4 Top Coping Plane running North-South (x=2..13, y=0..34)
    # Matches `ew` pale white-marble coping (`white[3..6]` + `stone[6]`), slab joints every 8px!
    for y in range(0, 35):
        is_slab_joint = y in (7, 15, 23, 30)
        cv.px(2, y, rc("white", 0) if y < 33 else rc("stone", 1))
        cv.px(13, y, rc("stone", 0 if y > 28 else 1))
        for x in range(3, 13):
            ph = hash2d(x, y, 401)
            if y == 33:
                # Crisp sunlit southern cornice lip
                c = rc("white", 6 if x <= 10 else 4)
            elif y == 34:
                # Molded southern torus projection
                c = rc("white", 4 if x <= 9 else 3)
            elif is_slab_joint:
                c = rc("white", 2) if x <= 10 else rc("stone", 3)
            elif x == 3:
                # Sunlit western coping bevel
                c = rc("white", 6)
            elif x <= 10:
                if (ph % 9) == 0:
                    c = rc("stone", 6)
                elif (ph % 11) == 1:
                    c = rc("white", 4)
                elif (ph % 5) == 0 or x in (4, 5):
                    c = rc("white", 6)
                else:
                    c = rc("white", 5)
            else:
                # 3/4 eastern shaded coping bevel (x=11..12)
                c = rc("white", 3 if x == 11 else 2)
            cv.px(x, y, c)

    # Weathered ancient chip on eastern coping edge (x=10..13, y=10..13)
    cv.px(13, 11, TRANSPARENT)
    cv.px(13, 12, TRANSPARENT)
    cv.px(12, 11, rc("stone", 1))
    cv.px(12, 12, rc("stone", 1))
    cv.px(11, 11, rc("stone", 3))
    cv.px(11, 12, rc("stone", 4))
    cv.px(10, 11, rc("white", 3))

    # 3. Front End-Pier Ashlar Courses (x=2..13, y=35..46)
    # y=35: cornice overhang shadow
    cv.hline(3, 12, 35, rc("stone", 1))
    cv.px(2, 35, rc("stone", 0))
    cv.px(13, 35, rc("stone", 0))

    courses_ns = [
        (36, 38, (8,), 4),     # Course 1
        (39, 41, (5, 10), 4),  # Course 2
        (42, 44, (7,), 3),     # Course 3
    ]
    for y0, y1, joints, base_idx in courses_ns:
        for y in range(y0, y1 + 1):
            cv.px(2, y, rc("stone", 0))
            cv.px(13, y, rc("stone", 0))
            for x in range(3, 13):
                ph = hash2d(x, y, 419)
                if x in joints or y == y1:
                    c = rc("white", 1) if (ph & 1) else rc("stone", 2)
                elif y == y0:
                    c = rc("white", base_idx + 1 if x < 9 else base_idx)
                else:
                    if x >= 10:
                        c = rc("white", base_idx - 1)
                    elif (ph % 5) == 0:
                        c = rc("stone", base_idx + 1)
                    else:
                        c = rc("white", base_idx)
                cv.px(x, y, c)

    # Molded Plinth Base (y=45..46)
    cv.px(2, 45, rc("stone", 0))
    cv.px(13, 45, rc("stone", 0))
    for x in range(3, 13):
        cv.px(x, 45, rc("stone", 4 if x in (6, 10) else 5) if x >= 9 else rc("white", 3))
    cv.hline(2, 13, 46, rc("stone", 0))

    # 4. Subtle Creeping Ivy, Moss & Tiny Blue Moonflower
    _draw_vine_trail(cv, [(4, 18), (5, 21), (4, 24), (6, 26)], seed=431)
    _draw_vine_trail(cv, [(11, 29), (10, 32), (11, 35)], seed=439)
    scatter_moss(cv, 3, 42, 12, 45, density=3, seed=443)
    _draw_moonflower(cv, 5, 45, large=True)
    _draw_moonflower(cv, 10, 45, large=False)

    save_png_kit("bd-v5-ruin-wall-ns", [cv], rep_frame=0)


# ==============================================================================
# 5. bd-v5-ruin-wall-breach (3x2 = 48x32px, 1f, WALK-THROUGH BREACH AT dx=1 x=16..31)
# ==============================================================================


def _draw_stepped_block(
    cv: Canvas,
    x0: int,
    y_top: int,
    x1: int,
    y_bot: int,
    *,
    top_h: int = 3,
    seed: int = 501,
) -> None:
    """Sculpt a 3/4 fractured limestone/marble block with sunlit top plane & ashlar face."""
    # Sunlit 3/4 top fracture plane
    for y in range(y_top, y_top + top_h):
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == y_top:
                c = rc("stone", 1) if (y == y_top or x == x1) else rc("white", 1)
            elif y == y_top + top_h - 1:
                c = rc("white", 6 if x < (x0 + x1) // 2 + 1 else 5)
            else:
                c = rc("white", 5) if (hash2d(x, y, seed) % 3) else rc("stone", 6)
            cv.px(x, y, c)
    # Vertical fractured stone face
    for y in range(y_top + top_h, y_bot + 1):
        for x in range(x0, x1 + 1):
            ph = hash2d(x, y, seed + 7)
            if y == y_bot or x == x1 or x == x0:
                c = rc("stone", 0 if (y == y_bot or x == x1) else 1)
            elif (y - (y_top + top_h)) % 4 == 0:
                c = rc("white", 4 if x < x1 - 1 else 3)
            else:
                c = rc("stone", 4 if (ph & 1) else 3) if y > y_bot - 3 else rc("white", 3 if (ph & 1) else 2)
            cv.px(x, y, c)


def build_ruin_wall_breach() -> None:
    """Modular 3x2 Ruin Wall with Walk-Through Breach at dx=1 (`x=16..31` 100% clear walkable!)."""
    cv = Canvas(48, 32)

    # 1. Paint intact outer wall piers matching `ew` seamlessly at x=0 and x=47!
    # Left intact core: x=0..10, Right intact core: x=37..47
    for x in range(0, 11):
        _paint_ew_ruin_column(cv, x, seed=307)
    for x in range(37, 48):
        _paint_ew_ruin_column(cv, x, seed=307)

    # Slight weathered dip on right pier inner coping (x=37..39, y=4..5)
    for x in (37, 38):
        cv.px(x, 4, TRANSPARENT)
        cv.px(x, 5, rc("stone", 1))
        cv.px(x, 6, rc("white", 5))
    cv.px(39, 4, rc("stone", 1))

    # Close inner vertical contours of main coping piers before stepping down
    cv.vline(10, 5, 13, rc("stone", 1))
    cv.vline(37, 6, 14, rc("stone", 1))

    # 2. Stepped Tumbled Fractured Stone Blocks on Inner Pier Edges (strictly outside x=16..31!)
    # Left pier inner stepped collapse (x=10..15):
    draw_ground_shadow(cv, 12.5, 29.8, 3.4, 1.6)
    _draw_stepped_block(cv, 10, 13, 13, 29, top_h=3, seed=511)
    _draw_stepped_block(cv, 12, 21, 15, 29, top_h=3, seed=523)

    # Right pier inner stepped collapse (x=32..37):
    draw_ground_shadow(cv, 35.0, 29.8, 3.4, 1.6)
    _draw_stepped_block(cv, 34, 14, 37, 29, top_h=3, seed=541)
    _draw_stepped_block(cv, 32, 22, 35, 29, top_h=3, seed=557)

    # Guarantee zero stray shadow/contour pixels leaked into x=16..31 before laying flat pavers
    cv.clear_rect(16, 0, 31, 31)

    # 3. Center Column dx=1 (`x=16..31, y=0..31`) — CLEAR WALKABLE GROUND
    # ONLY 3 flat, flush, low-contrast worn paving stones embedded in the ground (zero wall height!)
    flush_stones = [
        (19, 11, 24, 13, 601),
        (23, 18, 28, 20, 613),
        (18, 25, 24, 27, 629),
    ]
    for sx0, sy0, sx1, sy1, s_seed in flush_stones:
        for y in range(sy0, sy1 + 1):
            for x in range(sx0, sx1 + 1):
                # Round off 2 corners so stones read as organic worn sanctuary flagstones
                if (x == sx0 and y == sy0) or (x == sx1 and y == sy1):
                    continue
                is_rim = x in (sx0, sx1) or y in (sy0, sy1)
                if is_rim:
                    c = rc("stone", 3 if (y == sy0 or x == sx0) else 2)
                else:
                    c = rc("white", 3) if (hash2d(x, y, s_seed) & 1) else rc("stone", 5)
                cv.px(x, y, c)
        # 1-2 tiny flush moss specks on stone edge
        cv.px(sx0 + 1, sy1, rc("moss", 3))
        cv.px(sx1 - 1, sy0, rc("moss", 2))

    # 4. Creeping Sanctuary Ivy & Tiny Blue Moonflowers on Left & Right Piers
    _draw_vine_trail(cv, [(6, 6), (8, 9), (9, 13), (11, 16)], seed=641)
    _draw_vine_trail(cv, [(42, 6), (40, 10), (39, 14), (36, 17)], seed=653)
    scatter_moss(cv, 2, 25, 14, 29, density=3, seed=661)
    scatter_moss(cv, 33, 25, 45, 29, density=3, seed=673)

    _draw_moonflower(cv, 5, 28, large=True)
    _draw_moonflower(cv, 8, 29, large=False)
    _draw_moonflower(cv, 41, 28, large=True)
    _draw_moonflower(cv, 44, 29, large=False)

    save_png_kit("bd-v5-ruin-wall-breach", [cv], rep_frame=0)


def build_all() -> None:
    """Generate and mechanically verify all 5 Worker W07 sprites."""
    build_guild_reception_counter()
    build_ancient_continent_stele()
    build_ruin_wall_ew()
    build_ruin_wall_ns()
    build_ruin_wall_breach()


if __name__ == "__main__":
    build_all()
