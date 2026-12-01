#!/usr/bin/env python3
"""Carbon Medium object-gen-v2 Worker A17 — Prehistoric Cave Dwelling & Chieftain Lodge Interiors.

Authors 21 authentic 16px-grid 3/4 top-down interior sprites for `theme_slug="prehistoric"`,
`worker_id="a17"`, strictly locked to `fable-city.json` (`pv=0`, `av=0`, `pure_black=0`).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from _pal import TRANSPARENT, Canvas, c, verify_and_publish  # noqa: E402


def draw_line(cv: Canvas, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
    dx = abs(x1 - x0)
    sx = 1 if x0 < x1 else -1
    dy = -abs(y1 - y0)
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        cv.px(x0, y0, col)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def draw_cobble(cv: Canvas, cx: int, cy: int, rx: int, ry: int, ramp: str = "stone", warm_side: str = "") -> None:
    cv.ellipse_fill(cx, cy + 1, rx, ry, c(ramp, 0))
    cv.ellipse_fill(cx, cy, rx, ry, c(ramp, 2))
    cv.ellipse_fill(cx - 1, cy - 1, max(1, rx - 1), max(1, ry - 1), c(ramp, 4))
    cv.px(cx - max(1, rx // 2), cy - max(1, ry // 2), c(ramp, 5))
    if warm_side == "inner_up":
        cv.hline(cx - max(1, rx - 1), cx + max(1, rx - 1), cy - max(1, ry - 1), c("orange", 3))
    elif warm_side == "inner_down":
        cv.hline(cx - max(1, rx - 1), cx + max(1, rx - 1), cy + max(1, ry - 1), c("orange", 2))
    elif warm_side == "inner_left":
        cv.vline(cx - max(1, rx - 1), cy - max(1, ry - 1), cy + max(1, ry - 1), c("orange", 3))
    elif warm_side == "inner_right":
        cv.vline(cx + max(1, rx - 1), cy - max(1, ry - 1), cy + max(1, ry - 1), c("orange", 3))


# 1. ph-f18-in-cave-mural-wall (4x3 = 64x48)
def make_cave_mural_wall() -> Canvas:
    cv = Canvas(4, 3)
    # Irregular top rock silhouette + 3/4 top wall thickness plane (y=1..11)
    for x in range(64):
        top_y = 1 + ((x * 5 + (x // 6) * 3) % 3)
        cv.vline(x, top_y, 48, c("soil", 0))
        cv.px(x, top_y, c("stone", 1))
        # 3/4 horizontal rock crown slab
        for y in range(top_y + 1, 11):
            base_idx = 4 if y < top_y + 4 else 3
            if (x // 5 + y // 3) % 4 == 0:
                col = c("stone", base_idx + 1)
            elif (x + y * 2) % 9 == 0:
                col = c("soil", 2)
            else:
                col = c("stone", base_idx)
            cv.px(x, y, col)
        # Front lip bevel
        cv.px(x, 11, c("earth", 5 if x % 7 != 0 else 3))
        cv.px(x, 12, c("soil", 1))

    # Sandstone strata front wall (y=13..42)
    for y in range(13, 43):
        band = (y - 13) // 5
        for x in range(64):
            wave = (x // 6 + band) % 4
            if (y - 13) % 6 == 5 and (x + band * 5) % 9 != 0:
                col = c("soil", 2)
            elif wave == 0:
                col = c("earth", 4)
            elif wave == 1:
                col = c("earth", 3)
            elif wave == 2:
                col = c("earth", 2)
            else:
                col = c("soil", 4)
            cv.px(x, y, col)

    # Natural cave rock fissures
    for fx, fy in [(3, 14), (31, 13), (60, 15)]:
        for dy in range(10):
            cv.px(fx + (dy // 3) % 2, fy + dy, c("soil", 1))

    # Lascaux Painting 1 (Left: Charging Ochre Bison x=6..26, y=18..35)
    # Charcoal contour & body fill
    cv.ellipse_fill(16, 26, 7, 4, c("red", 2))
    cv.ellipse_fill(13, 24, 5, 4, c("orange", 2))  # shoulder hump
    cv.ellipse_fill(16, 26, 5, 3, c("orange", 3))
    cv.ellipse_fill(9, 26, 3, 3, c("red", 1))  # lowered bison head
    # Charcoal dorsal line & belly
    for bx in range(10, 23):
        cv.px(bx, 21 if bx < 16 else 22, c("kuro", 0))
        cv.px(bx, 30, c("kuro", 1))
    # Curved pale horns
    cv.px(7, 24, c("cream", 5))
    cv.px(6, 23, c("cream", 6))
    cv.px(8, 23, c("cream", 4))
    # Eye & beard
    cv.px(9, 25, c("cream", 5))
    cv.vline(8, 28, 31, c("kuro", 0))
    # Four galloping legs + tail
    draw_line(cv, 11, 30, 8, 35, c("kuro", 0))
    draw_line(cv, 13, 30, 12, 35, c("red", 1))
    draw_line(cv, 19, 30, 18, 35, c("red", 1))
    draw_line(cv, 21, 30, 24, 34, c("kuro", 0))
    draw_line(cv, 23, 24, 26, 21, c("kuro", 0))
    # Flint spear painted across flank
    draw_line(cv, 15, 17, 21, 25, c("kuro", 1))
    cv.px(15, 17, c("red", 4))

    # Lascaux Painting 2 (Center-Right: Woolly Mammoth x=33..52, y=16..36)
    cv.ellipse_fill(43, 26, 7, 5, c("red", 2))
    cv.ellipse_fill(38, 22, 4, 4, c("red", 3))  # high domed mammoth crown
    cv.ellipse_fill(44, 25, 5, 3, c("orange", 2))
    # Charcoal arch back
    draw_line(cv, 36, 18, 41, 20, c("kuro", 0))
    draw_line(cv, 41, 20, 49, 23, c("kuro", 0))
    # Trunk curving down
    for ty, tx in enumerate([35, 34, 34, 33, 33, 34, 35]):
        cv.px(tx, 23 + ty, c("red", 1))
        cv.px(tx - 1, 23 + ty, c("kuro", 0))
    # Long sweeping ivory/ochre tusks
    for dx in range(7):
        ty = 26 + (dx // 2) - (1 if dx >= 5 else 0)
        cv.px(35 - dx, ty, c("cream", 5))
        cv.px(35 - dx, ty + 1, c("orange", 4))
    # Mammoth pillar legs & shaggy fringe
    for lx in [38, 41, 46, 49]:
        cv.rect(lx, 30, lx + 2, 36, c("kuro", 0) if lx in (38, 46) else c("red", 1))
    cv.px(37, 21, c("cream", 5))  # eye

    # Painted stick-hunters & sacred ochre dots (x=53..61, y=22..36 & x=27..31)
    # Hunter 1 with bow on right
    cv.rect(56, 24, 58, 26, c("kuro", 0))  # head
    cv.vline(57, 26, 32, c("kuro", 0))
    draw_line(cv, 57, 31, 55, 35, c("kuro", 0))
    draw_line(cv, 57, 31, 59, 35, c("kuro", 0))
    draw_line(cv, 54, 28, 57, 27, c("red", 3))  # arm
    for by in range(25, 31):
        cv.px(53 if by in (25, 30) else 52, by, c("orange", 3))  # bow arc
    # Sacred ochre constellation dots above bison
    for dx, dy in [(25, 16), (27, 15), (29, 16), (28, 18), (4, 17), (5, 19)]:
        cv.px(dx, dy, c("orange", 4))

    # Rough stone plinth at wall foot (y=42..48)
    for x in range(64):
        stone_top = 42 + ((x // 8) % 2)
        cv.px(x, stone_top, c("stone", 4))
        for y in range(stone_top + 1, 47):
            if x % 11 == 0:
                cv.px(x, y, c("stone", 1))
            else:
                cv.px(x, y, c("stone", 2 if y > 44 else 3))
        cv.px(x, 47, c("ink", 0))
    return cv


# 2. ph-f18-in-hide-lashed-wall (4x3 = 64x48)
def make_hide_lashed_wall() -> Canvas:
    cv = Canvas(4, 3)
    post_xs = [0, 15, 31, 47, 60]

    # Horizontal 3/4 top log beam & pole tips (y=2..11)
    for x in range(64):
        cv.vline(x, 3, 48, c("wood", 0))
        cv.px(x, 3, c("wood", 1))
        cv.px(x, 4, c("wood", 5))
        cv.px(x, 5, c("wood", 6 if (x % 9) < 6 else 5))
        cv.px(x, 6, c("wood", 4))
        cv.px(x, 7, c("wood", 3))
        cv.px(x, 8, c("wood", 2))
        cv.px(x, 9, c("wood", 1))
        cv.px(x, 10, c("darkwood", 1))

    # Vertical structural timber poles poking slightly above top beam
    for px0 in post_xs:
        pw = 4
        cv.rect(px0, 1, px0 + pw, 4, c("wood", 2))
        cv.hline(px0 + 1, px0 + pw - 1, 1, c("cream", 4))  # cut log ring top
        cv.hline(px0 + 1, px0 + pw - 1, 2, c("cedar", 4))
        for y in range(10, 44):
            cv.px(px0, y, c("wood", 1))
            cv.px(px0 + 1, y, c("wood", 4 if y % 7 != 0 else 3))
            cv.px(px0 + 2, y, c("wood", 3))
            cv.px(px0 + 3, y, c("wood", 1))
        # Rawhide X-lashing at top intersection (y=4..10)
        for d in range(4):
            cv.px(px0 + d, 4 + d, c("cream", 5))
            cv.px(px0 + 3 - d, 4 + d, c("cream", 4))
            cv.px(px0 + d, 8 + (d // 2), c("cream", 3))

    # Stretched stitched animal hide bays between posts (y=11..42)
    bays = [(4, 15, 0), (19, 31, 1), (35, 47, 2), (51, 60, 3)]
    for bx0, bx1, b_idx in bays:
        for y in range(11, 43):
            for x in range(bx0, bx1):
                # Patchwork hide division around y=26
                upper_patch = y < (25 + ((b_idx % 2) * 3))
                tone = 6 if upper_patch else 5
                if b_idx % 2 == 1:
                    col = c("cream", 4 if upper_patch else 3) if (x + y) % 13 != 0 else c("cha", 5)
                else:
                    col = c("cha", tone) if (x * 3 + y) % 11 != 0 else c("cha", tone - 1)
                # Edge tension shading near timber poles
                if x in (bx0, bx1 - 1) or y in (11, 42):
                    col = c("cha", 3)
                cv.px(x, y, col)

        # Horizontal stitched hide seam with bone-needle cross-stitches
        seam_y = 25 + ((b_idx % 2) * 3)
        cv.hline(bx0 + 1, bx1 - 1, seam_y, c("wood", 1))
        for sx in range(bx0 + 2, bx1 - 1, 3):
            cv.px(sx, seam_y - 1, c("cream", 5))
            cv.px(sx, seam_y + 1, c("cream", 4))

        # Rawhide tie-laces along left & right poles
        for ly in range(13, 41, 5):
            cv.px(bx0, ly, c("cream", 5))
            cv.px(bx0 + 1, ly + 1, c("cream", 4))
            cv.px(bx1 - 1, ly, c("cream", 5))
            cv.px(bx1 - 2, ly + 1, c("cream", 4))

        # Shaggy fur pelt valance hanging near top of alternating bays
        if b_idx in (0, 2):
            for x in range(bx0 + 1, bx1 - 1):
                fur_len = 15 + ((x * 3 + b_idx) % 4)
                for y in range(11, fur_len):
                    cv.px(x, y, c("cha", 2 if y == fur_len - 1 else (4 if x % 2 == 0 else 3)))

    # Bottom horizontal sill log & stone foundation (y=43..48)
    for x in range(64):
        cv.px(x, 43, c("wood", 4))
        cv.px(x, 44, c("wood", 2))
        cv.px(x, 45, c("stone", 3 if (x // 6) % 2 == 0 else 2))
        cv.px(x, 46, c("stone", 1))
        cv.px(x, 47, c("ink", 0))
    return cv


# 3. ph-f18-in-sabertooth-fur-bed (3x3 = 48x48)
def make_sabertooth_fur_bed() -> Canvas:
    cv = Canvas(3, 3)
    # Ground contact shadow
    cv.drop_shadow(5, 42, 45, 46, c("asphalt", 0))

    # Headboard of lashed logs (x=6..42, y=6..14)
    for ly in (6, 10):
        cv.rect(6, ly, 42, ly + 4, c("wood", 3))
        cv.hline(7, 41, ly, c("wood", 5))
        cv.hline(6, 42, ly + 3, c("wood", 1))

    # Side log rails in 3/4 perspective (x=5..8 and x=39..42, y=12..41)
    for rx in (5, 39):
        cv.rect(rx, 11, rx + 4, 42, c("wood", 3))
        cv.vline(rx, 11, 42, c("wood", 0))
        cv.vline(rx + 1, 11, 42, c("wood", 5))
        cv.vline(rx + 3, 11, 42, c("wood", 1))

    # Lush green fern & bracken bedding filling the frame (x=8..39, y=13..39)
    cv.rect(8, 13, 40, 39, c("foliage", 2))
    for fy in range(13, 39, 3):
        for fx in range(8, 39, 4):
            tone = 4 if (fx + fy) % 3 == 0 else (5 if (fx + fy) % 5 == 0 else 3)
            cv.rect(fx, fy, min(40, fx + 3), min(39, fy + 2), c("foliage", tone))
    # Frond tips poking out along left/right edges
    for fy in range(16, 36, 5):
        cv.rect(6, fy, 9, fy + 2, c("foliage", 4))
        cv.px(7, fy, c("foliage", 5))
        cv.rect(39, fy + 1, 42, fy + 3, c("foliage", 3))

    # Rolled buckskin & fur pillow at top (x=11..37, y=12..18)
    cv.outline_box(11, 12, 37, 18, c("cream", 4), c("cha", 2), hi=c("cream", 6), sh=c("cream", 2))

    # Striped sabertooth tiger pelt blanket (x=9..38, y=17..38)
    for y in range(17, 38):
        for x in range(9, 39):
            # Scalloped natural pelt edge on sides
            margin = 1 if (y // 4) % 2 == 0 else 0
            if x < 9 + margin or x >= 39 - margin:
                continue
            # Cream belly trim along outer margins
            if x in (9 + margin, 10 + margin, 37 - margin, 38 - margin):
                col = c("cream", 5 if x < 24 else 4)
            else:
                # Rich tawny orange coat shaded top-left to bottom-right
                base = 5 if (x + y < 48) else (4 if x + y < 58 else 3)
                col = c("orange", base)
                # Bold darkwood tiger stripes curving outward from spine x=24
                dist = abs(x - 24)
                stripe_phase = (y + dist // 3) % 5
                if dist == 0 and y % 2 == 0:
                    col = c("darkwood", 1)  # dorsal spine
                elif stripe_phase == 0 and 2 <= dist <= 11:
                    col = c("darkwood", 1 if dist < 8 else 2)
                elif stripe_phase == 1 and 4 <= dist <= 9:
                    col = c("orange", 2)
            cv.px(x, y, col)

    # Footboard log rail (x=6..42, y=38..43) + corner posts & sinew lashings
    cv.outline_box(6, 38, 42, 43, c("wood", 3), c("wood", 0), hi=c("wood", 5), sh=c("wood", 1))
    for px0, py0 in [(4, 4), (39, 4), (4, 36), (39, 36)]:
        cv.outline_box(px0, py0, px0 + 5, py0 + 9, c("wood", 4), c("wood", 0), hi=c("cream", 4), sh=c("wood", 1))
        # Sinew lashing bands
        cv.hline(px0 + 1, px0 + 4, py0 + 4, c("cream", 5))
        cv.hline(px0 + 1, px0 + 4, py0 + 5, c("cream", 3))

    # Sabertooth head & twin long ivory canines draped over front rail (x=19..29, y=34..45)
    cv.ellipse_fill(24, 37, 5, 4, c("orange", 4))
    cv.hline(20, 29, 34, c("darkwood", 1))
    cv.px(20, 35, c("orange", 5))
    cv.px(28, 35, c("orange", 3))
    cv.px(22, 37, c("darkwood", 0))  # left eye
    cv.px(26, 37, c("darkwood", 0))  # right eye
    cv.rect(23, 39, 26, 41, c("red", 2))  # nose
    # Iconic sabertooth long curved fangs!
    cv.vline(21, 40, 45, c("cream", 6))
    cv.px(22, 40, c("cream", 4))
    cv.vline(27, 40, 45, c("cream", 6))
    cv.px(26, 40, c("cream", 4))
    return cv


# 4. ph-f18-in-chieftain-bone-throne (3x3 = 48x48)
def make_chieftain_bone_throne() -> Canvas:
    cv = Canvas(3, 3)
    cv.drop_shadow(7, 43, 42, 47, c("asphalt", 0))

    # Stepped stone & hide dais base (x=7..41, y=38..45)
    cv.outline_box(7, 39, 41, 45, c("stone", 3), c("stone", 0), hi=c("stone", 5), sh=c("stone", 1))
    cv.rect(14, 39, 34, 44, c("red", 2))
    cv.hline(15, 33, 40, c("red", 4))

    # Towering mammoth scapula & vertebrae backrest (x=15..33, y=5..28)
    cv.ellipse_fill(24, 15, 9, 10, c("kinari", 1))
    cv.ellipse_fill(24, 15, 8, 9, c("cream", 4))
    cv.ellipse_fill(23, 13, 6, 6, c("cream", 5))
    # Painted red ochre chieftain sun emblem on crest
    cv.ellipse_fill(24, 12, 3, 3, c("red", 3))
    cv.px(24, 12, c("orange", 4))
    for dx, dy in [(-4, 0), (4, 0), (0, -4), (0, 4), (-3, -3), (3, -3)]:
        cv.px(24 + dx, 12 + dy, c("red", 2))

    # Stacked giant vertebrae spine down center (y=16..27)
    for vy in range(16, 27, 3):
        cv.outline_box(20, vy, 28, vy + 3, c("kinari", 4), c("kinari", 0), hi=c("cream", 6))

    # Sweeping colossal mammoth tusks framing left & right (y=2..30)
    for y in range(2, 30):
        curve = int(((y - 16) / 6.0) ** 2 * 1.4)
        lx = 9 + curve
        rx = 38 - curve
        w_tusk = 3 if y > 7 else 2
        # Left tusk
        cv.px(lx - 1, y, c("kinari", 0))
        for k in range(w_tusk):
            cv.px(lx + k, y, c("cream", 6 if k == 0 else (5 if k == 1 else 3)))
        cv.px(lx + w_tusk, y, c("kinari", 1))
        # Right tusk
        cv.px(rx - w_tusk, y, c("kinari", 0))
        for k in range(w_tusk):
            cv.px(rx - w_tusk + 1 + k, y, c("cream", 6 if k == 0 else (4 if k == 1 else 3)))
        cv.px(rx + 1, y, c("kinari", 0))
        # Leather lashings on tusks
        if y in (12, 13, 21, 22):
            cv.hline(lx, lx + w_tusk, y, c("cha", 2 if y % 2 == 0 else 4))
            cv.hline(rx - w_tusk + 1, rx + 1, y, c("cha", 2 if y % 2 == 0 else 4))

    # Plush 3/4 seat cushioned with red-dyed fur & shaggy brown trim (x=12..36, y=25..38)
    cv.outline_box(12, 25, 36, 36, c("red", 3), c("red", 0), hi=c("red", 5), sh=c("red", 1))
    # Shaggy fur tuft texture on cushion
    for fy in range(27, 35, 2):
        for fx in range(14, 34, 3):
            cv.px(fx, fy, c("red", 4 if (fx + fy) % 2 == 0 else 2))
    # Hanging fur skirt fringe at front (y=35..39)
    for fx in range(13, 35):
        flen = 38 + (fx % 2)
        cv.vline(fx, 35, flen, c("cha", 4 if fx % 3 == 0 else 2))

    # Bone femur armrests & front bone legs (x=9..14 and x=34..39, y=24..42)
    for ax in (9, 34):
        # Armrest top bar (3/4 depth)
        cv.outline_box(ax, 23, ax + 5, 31, c("cream", 5), c("kinari", 0), hi=c("cream", 6), sh=c("kinari", 2))
        # Knuckle joint knob at front + heavy bone leg
        cv.ellipse_fill(ax + 2, 30, 3, 2, c("cream", 5))
        cv.outline_box(ax + 1, 31, ax + 4, 42, c("kinari", 3), c("kinari", 0), hi=c("cream", 5))
    return cv


# 5. ph-f18-in-cave-hearth-ring (3x3 = 48x48)
def make_cave_hearth_ring() -> Canvas:
    cv = Canvas(3, 3)
    cv.ellipse_fill(24, 29, 20, 14, c("asphalt", 0))

    # Ash & glowing ember pit interior
    cv.ellipse_fill(24, 28, 16, 10, c("darkwood", 0))
    cv.ellipse_fill(24, 28, 13, 8, c("darkwood", 2))
    cv.ellipse_fill(24, 28, 10, 6, c("red", 1))

    # Back half of cobble ring (drawn before fire & pot for true 3/4 overlap)
    back_stones = [
        (10, 23, 4, 3, "inner_right"),
        (15, 19, 4, 3, "inner_down"),
        (21, 17, 4, 3, "inner_down"),
        (27, 17, 4, 3, "inner_down"),
        (33, 19, 4, 3, "inner_down"),
        (38, 23, 4, 3, "inner_left"),
    ]
    for sx, sy, srx, sry, wside in back_stones:
        draw_cobble(cv, sx, sy, srx, sry, "stone", wside)

    # Crossed charred firewood logs & glowing embers inside pit
    draw_line(cv, 14, 31, 33, 25, c("wood", 1))
    draw_line(cv, 14, 32, 33, 26, c("darkwood", 1))
    draw_line(cv, 15, 25, 32, 32, c("wood", 2))
    for ex, ey, ecol in [(18, 29, 4), (21, 31, 5), (27, 30, 4), (30, 28, 3), (24, 31, 5)]:
        cv.rect(ex, ey, ex + 2, ey + 2, c("orange", ecol))
        cv.px(ex, ey, c("yellow", 4))

    # Three trivet hearth stones around center
    draw_cobble(cv, 17, 27, 3, 2, "flagstone", "inner_right")
    draw_cobble(cv, 31, 27, 3, 2, "flagstone", "inner_left")

    # Flickering tongues of flame licking up around the stew pot (y=19..30)
    flames = [(19, 27, 6), (22, 28, 8), (26, 28, 7), (29, 27, 5)]
    for fx, fy, fh in flames:
        cv.vline(fx, fy - fh, fy + 1, c("orange", 4))
        cv.vline(fx + 1, fy - fh + 2, fy + 1, c("red", 3))
        cv.vline(fx, fy - fh + 2, fy, c("yellow", 4))
        cv.px(fx, fy - fh + 3, c("yellow", 5))

    # Rounded cord-marked clay stew pot sitting over fire (cx=24, cy=21)
    cv.ellipse_fill(24, 22, 7, 6, c("brick", 0))
    cv.ellipse_fill(24, 22, 6, 5, c("brick", 3))
    cv.ellipse_fill(22, 21, 4, 4, c("brick", 5))  # top-left fire/light highlight
    # Cord-marked geometric band around belly
    for px in range(19, 30, 2):
        cv.px(px, 23, c("brick", 1))
        cv.px(px + 1, 24, c("orange", 4))  # warm firelight underbelly
    # 3/4 open rim & bubbling golden meat stew
    cv.ellipse_fill(24, 17, 6, 3, c("brick", 1))
    cv.ellipse_fill(24, 17, 5, 2, c("orange", 4))
    cv.hline(21, 27, 17, c("yellow", 4))
    cv.px(23, 16, c("yellow", 5))  # bubble
    cv.px(26, 17, c("cream", 5))   # marrow bone tip in stew
    # Wooden ladle handle resting out of pot
    draw_line(cv, 26, 16, 31, 11, c("wood", 5))
    draw_line(cv, 27, 16, 32, 11, c("wood", 2))

    # Front half of cobble ring overlapping bottom of fire pit (3/4 depth!)
    front_stones = [
        (9, 28, 4, 3, "inner_right"),
        (13, 33, 5, 3, "inner_up"),
        (20, 36, 5, 3, "inner_up"),
        (28, 36, 5, 3, "inner_up"),
        (35, 33, 5, 3, "inner_up"),
        (39, 28, 4, 3, "inner_left"),
    ]
    for sx, sy, srx, sry, wside in front_stones:
        draw_cobble(cv, sx, sy, srx, sry, "stone", wside)
    return cv


# 6. ph-f18-in-shaman-vision-altar (4x3 = 64x48)
def make_shaman_vision_altar() -> Canvas:
    cv = Canvas(4, 3)
    cv.drop_shadow(5, 42, 61, 46, c("asphalt", 0))

    # Twin monolithic support pillars under megalith slab (x=8..21 and x=43..56, y=29..44)
    for px0 in (8, 43):
        cv.outline_box(px0, 29, px0 + 13, 44, c("stone", 2), c("stone", 0), hi=c("stone", 3), sh=c("stone", 1))
        # Red ochre hand/spiral rune on pillar
        cv.rect(px0 + 5, 34, px0 + 8, 39, c("red", 3))
        cv.px(px0 + 6, 35, c("orange", 4))
    # Dark recessed cave-niche under center of altar with glowing offering bowl
    cv.rect(21, 30, 43, 43, c("ink", 0))
    cv.ellipse_fill(32, 39, 5, 2, c("brick", 3))
    cv.hline(30, 35, 38, c("teal", 4))

    # Massive flat megalith top slab (x=4..60, y=15..31)
    # 3/4 flat stone top surface (y=15..26)
    cv.outline_box(4, 15, 60, 27, c("stone", 4), c("stone", 0), hi=c("stone", 6))
    for y in range(17, 26):
        for x in range(6, 58):
            if (x * 3 + y * 5) % 17 == 0:
                cv.px(x, y, c("stone", 5))
            elif (x + y * 2) % 19 == 0:
                cv.px(x, y, c("stone", 3))
    # Carved glowing turquoise spiral rune in center-front of stone top
    for sx, sy in [(29, 23), (30, 22), (31, 22), (32, 22), (33, 23), (32, 24), (30, 24), (31, 23)]:
        cv.px(sx, sy, c("teal", 4 if (sx + sy) % 2 == 0 else 3))

    # Chiseled thick front edge of megalith slab (y=26..31)
    cv.outline_box(4, 26, 60, 31, c("stone", 2), c("stone", 0), hi=c("stone", 5), sh=c("stone", 1))
    for rx in range(9, 56, 6):
        cv.rect(rx, 28, rx + 2, 30, c("red", 3))  # ochre chevron frieze

    # Back feather fan behind horned skull (x=23..41, y=3..16)
    feather_angles = [-8, -5, -2, 0, 2, 5, 8]
    for dx in feather_angles:
        draw_line(cv, 32, 15, 32 + dx, 4 + abs(dx) // 3, c("cha", 4))
        cv.px(32 + dx, 4 + abs(dx) // 3, c("teal", 4) if dx % 2 == 0 else c("cream", 6))

    # Horned ancestral stag/aurochs skull in center (x=25..39, y=7..21)
    # Sweeping horns left & right
    for k in range(8):
        hy = 11 - (k // 2)
        cv.rect(26 - k, hy, 28 - k, hy + 2, c("cream", 4 if k < 5 else 6))
        cv.rect(37 + k, hy, 39 + k, hy + 2, c("cream", 4 if k < 5 else 6))
    # Skull cranium & snout
    cv.ellipse_fill(32, 14, 5, 5, c("kinari", 0))
    cv.ellipse_fill(32, 13, 4, 4, c("cream", 5))
    cv.rect(30, 16, 35, 21, c("cream", 4))
    cv.px(32, 11, c("red", 3))  # painted third-eye mark
    # Glowing spirit-vision eye sockets
    cv.rect(29, 14, 31, 16, c("ink", 0))
    cv.px(30, 14, c("teal", 5))
    cv.rect(34, 14, 36, 16, c("ink", 0))
    cv.px(34, 14, c("teal", 5))

    # Left cluster of glowing turquoise crystals (x=9..20, y=7..23)
    crystals = [(10, 12, 3, 10), (13, 7, 4, 15), (17, 11, 3, 11)]
    for cx0, cy0, cw, ch in crystals:
        cv.rect(cx0, cy0 + 1, cx0 + cw, cy0 + ch, c("teal", 2))
        cv.vline(cx0, cy0 + 2, cy0 + ch, c("teal", 0))
        cv.vline(cx0 + cw - 1, cy0 + 2, cy0 + ch, c("teal", 1))
        cv.vline(cx0 + 1, cy0 + 1, cy0 + ch - 1, c("teal", 4))
        cv.px(cx0 + 1, cy0, c("teal", 5))
        cv.px(cx0 + 1, cy0 + 2, c("coolwhite", 5))

    # Right stone incense bowl + spirit smoke & ochre pouch (x=44..56, y=5..24)
    cv.ellipse_fill(48, 21, 5, 3, c("brick", 1))
    cv.ellipse_fill(48, 20, 4, 2, c("brick", 4))
    cv.hline(46, 51, 19, c("orange", 4))
    cv.px(48, 19, c("yellow", 5))
    # Curling turquoise & white vision smoke
    for sy, sx in [(17, 48), (15, 49), (13, 47), (11, 46), (9, 48), (7, 50), (5, 49)]:
        cv.px(sx, sy, c("teal", 5))
        cv.px(sx + 1, sy - 1, c("white", 5))
    # Tied red ochre medicine pouch
    cv.ellipse_fill(54, 22, 2, 2, c("red", 3))
    cv.px(54, 20, c("straw", 4))
    return cv


# 7. ph-f18-in-amber-idol-pedestal (2x3 = 32x48)
def make_amber_idol_pedestal() -> Canvas:
    cv = Canvas(2, 3)
    cv.drop_shadow(6, 42, 28, 46, c("asphalt", 0))

    # Stepped stone plinth base (x=5..27, y=38..45)
    cv.outline_box(5, 39, 27, 45, c("stone", 2), c("stone", 0), hi=c("stone", 5), sh=c("stone", 1))
    cv.outline_box(7, 36, 25, 40, c("stone", 3), c("stone", 0), hi=c("stone", 5))

    # Carved monolith stone pillar shaft (x=8..24, y=23..37)
    cv.outline_box(8, 23, 24, 37, c("stone", 3), c("stone", 0), hi=c("stone", 4), sh=c("stone", 1))
    cv.vline(9, 24, 36, c("stone", 5))
    cv.vline(22, 24, 36, c("stone", 1))
    # Engraved ochre sun-wheel & chevron relief on shaft
    cv.ellipse_fill(16, 30, 3, 3, c("orange", 3))
    cv.px(16, 30, c("yellow", 4))
    for dx, dy in [(-4, 0), (4, 0), (0, -4), (0, 4)]:
        cv.px(16 + dx, 30 + dy, c("orange", 2))

    # 3/4 capital top slab of pedestal (x=6..26, y=19..25)
    cv.outline_box(6, 19, 26, 25, c("stone", 4), c("stone", 0), hi=c("stone", 6), sh=c("stone", 2))

    # Votive petals/shells around idol's feet
    cv.rect(9, 20, 11, 22, c("cream", 5))
    cv.rect(21, 20, 23, 22, c("red", 4))

    # Plump ochre Venus/Sun-Goddess fertility idol (x=10..22, y=4..21)
    # Tapered legs/feet (y=17..21)
    cv.outline_box(13, 17, 19, 22, c("earth", 2), c("soil", 0), hi=c("earth", 4))
    cv.vline(16, 18, 21, c("soil", 1))
    # Plump rounded hips & torso (y=9..18)
    cv.ellipse_fill(16, 14, 5, 4, c("soil", 0))
    cv.ellipse_fill(16, 14, 4, 3, c("earth", 3))
    cv.ellipse_fill(15, 13, 3, 2, c("earth", 5))
    # Braided stone head & solar halo crown (y=3..10)
    cv.ellipse_fill(16, 7, 3, 3, c("soil", 0))
    cv.ellipse_fill(16, 7, 2, 2, c("earth", 4))
    cv.hline(14, 19, 6, c("orange", 3))  # braided headband
    # Solar rays crown
    for rx, ry in [(13, 4), (16, 3), (19, 4)]:
        cv.px(rx, ry, c("yellow", 4))
    # Radiant faceted golden-amber sun gem clasped on chest (x=14..18, y=11..15)
    cv.rect(14, 11, 18, 15, c("orange", 2))
    cv.rect(15, 11, 17, 14, c("orange", 4))
    cv.px(15, 11, c("yellow", 5))
    cv.px(16, 12, c("yellow", 4))
    return cv


# 8. ph-f18-in-bone-sewing-mat (3x2 = 48x32)
def make_bone_sewing_mat() -> Canvas:
    cv = Canvas(3, 2)
    cv.drop_shadow(4, 26, 45, 29, c("asphalt", 0))

    # Woven straw work-mat with side fringes (x=4..43, y=5..27)
    for y in range(6, 27, 2):
        cv.hline(2, 5, y, c("straw", 4))
        cv.hline(43, 46, y, c("straw", 3))
    cv.outline_box(4, 5, 44, 27, c("straw", 3), c("cedar", 1), hi=c("straw", 5), sh=c("cedar", 2))
    for y in range(7, 25):
        for x in range(6, 42):
            col = c("straw", 4 if ((x // 2 + y) % 2 == 0) else 3)
            if y % 4 == 0 and x % 3 == 0:
                col = c("straw", 2)
            cv.px(x, y, col)

    # Left: Folded stack of soft tanned hides with half-sewn seam (x=7..23, y=7..23)
    cv.outline_box(7, 12, 23, 23, c("cha", 4), c("cha", 1), hi=c("cha", 6), sh=c("cha", 2))
    cv.outline_box(8, 7, 22, 16, c("cream", 4), c("cha", 2), hi=c("cream", 6), sh=c("cream", 2))
    # Visible bone-needle stitches + trailing sinew thread
    for sx in range(10, 20, 2):
        cv.px(sx, 15, c("cream", 6))
    draw_line(cv, 19, 15, 24, 19, c("cream", 5))

    # Top-right: Shallow bark tray with gleaming bone needles & awls (x=26..41, y=7..15)
    cv.outline_box(26, 7, 41, 15, c("wood", 2), c("wood", 0), sh=c("wood", 1))
    # Slender white bone needles & antler awl
    cv.hline(28, 39, 9, c("cream", 6))
    cv.px(28, 9, c("cedar", 4))  # needle eye end
    cv.hline(29, 38, 11, c("kinari", 5))
    cv.hline(28, 36, 13, c("cream", 5))
    cv.rect(28, 12, 31, 14, c("cedar", 4))  # antler awl grip

    # Bottom-right: Two wound sinew spools & knapped stone hide-scraper (x=26..41, y=17..25)
    for spx in (27, 33):
        cv.outline_box(spx, 17, spx + 5, 24, c("straw", 4), c("wood", 1), hi=c("cream", 5), sh=c("wood", 2))
        cv.hline(spx + 1, spx + 4, 20, c("straw", 2))
    # Dark flint/stone thumb-scraper
    cv.ellipse_fill(39, 21, 3, 3, c("kuro", 1))
    cv.ellipse_fill(38, 20, 2, 2, c("stone", 4))
    cv.px(38, 19, c("coolwhite", 4))
    return cv


# 9. ph-f18-in-herb-mortar-slab (3x2 = 48x32)
def make_herb_mortar_slab() -> Canvas:
    cv = Canvas(3, 2)
    cv.drop_shadow(4, 26, 45, 30, c("asphalt", 0))

    # Chunky boulder feet under rock table
    cv.outline_box(6, 22, 16, 28, c("stone", 2), c("stone", 0), sh=c("stone", 1))
    cv.outline_box(32, 22, 42, 28, c("stone", 2), c("stone", 0), sh=c("stone", 1))

    # Flat 3/4 rock grinding slab (top y=7..20, front edge y=20..25)
    cv.outline_box(3, 7, 45, 21, c("stone", 4), c("stone", 0), hi=c("stone", 6))
    for y in range(9, 20):
        for x in range(5, 43):
            if (x * 5 + y * 3) % 13 == 0:
                cv.px(x, y, c("stone", 5))
            elif (x + y * 7) % 17 == 0:
                cv.px(x, y, c("stone", 3))
    cv.outline_box(3, 20, 45, 25, c("stone", 2), c("stone", 0), hi=c("stone", 5), sh=c("stone", 1))

    # Center: Carved stone mortar filled with crushed green herbs + angled pestle (x=19..29, y=4..18)
    cv.ellipse_fill(24, 13, 5, 4, c("stone", 0))
    cv.ellipse_fill(24, 13, 4, 3, c("stone", 3))
    cv.ellipse_fill(24, 11, 4, 2, c("stone", 1))
    cv.ellipse_fill(24, 11, 3, 1, c("foliage", 5))
    cv.px(23, 11, c("foliage", 6))
    # Stone pestle sticking out to upper-right
    draw_line(cv, 25, 11, 29, 5, c("stone", 5))
    draw_line(cv, 26, 11, 30, 5, c("stone", 2))
    cv.px(29, 4, c("stone", 6))

    # Left: Tied bundle of fresh green medicinal leaves (x=6..17, y=8..18)
    cv.ellipse_fill(12, 13, 5, 3, c("foliage", 1))
    cv.ellipse_fill(11, 12, 4, 3, c("foliage", 4))
    cv.rect(9, 10, 12, 12, c("foliage", 5))
    cv.px(10, 10, c("foliage", 6))
    # Twine tie + cut stems
    cv.vline(13, 11, 16, c("straw", 5))
    cv.rect(14, 12, 17, 15, c("foliage", 3))

    # Right: Red medicinal roots & two shell bowls of yellow/red powder (x=31..42, y=8..19)
    # Gnarled red roots
    draw_line(cv, 32, 9, 39, 11, c("red", 3))
    draw_line(cv, 33, 10, 40, 12, c("brick", 4))
    draw_line(cv, 36, 10, 38, 14, c("red", 2))
    cv.px(33, 9, c("red", 5))
    # Two river-shell bowls
    cv.ellipse_fill(34, 16, 3, 2, c("kinari", 1))
    cv.ellipse_fill(34, 16, 2, 1, c("cream", 5))
    cv.px(34, 16, c("yellow", 4))
    cv.ellipse_fill(40, 15, 3, 2, c("kinari", 1))
    cv.ellipse_fill(40, 15, 2, 1, c("cream", 5))
    cv.px(40, 15, c("red", 4))
    return cv


# 10. ph-f18-in-root-drying-rack (3x3 = 48x48)
def make_root_drying_rack() -> Canvas:
    cv = Canvas(3, 3)
    cv.drop_shadow(5, 42, 44, 46, c("asphalt", 0))

    # Back upright poles (3/4 depth behind front poles: x=9, x=37, y=4..41)
    for bx in (9, 37):
        cv.rect(bx, 4, bx + 3, 41, c("wood", 2))
        cv.vline(bx, 4, 41, c("wood", 0))
        cv.vline(bx + 1, 4, 41, c("wood", 3))

    # Side depth braces connecting front & back poles
    for by in (8, 22, 36):
        draw_line(cv, 6, by + 2, 10, by, c("wood", 3))
        draw_line(cv, 38, by, 41, by + 2, c("wood", 3))

    # Bottom slatted branch shelf (x=6..42, y=35..41)
    cv.outline_box(6, 35, 42, 41, c("wood", 3), c("wood", 0), hi=c("cedar", 4), sh=c("wood", 1))
    for sx in range(9, 40, 4):
        cv.vline(sx, 36, 40, c("wood", 1))

    # Front upright poles (x=5..8 and x=39..42, y=5..45)
    for fx in (5, 39):
        cv.rect(fx, 5, fx + 3, 45, c("wood", 3))
        cv.vline(fx, 5, 45, c("wood", 0))
        cv.vline(fx + 1, 5, 45, c("wood", 5))

    # Horizontal hanging cross-poles (y=8..11 and y=22..25) + rawhide X-lashings
    for ry in (8, 22):
        cv.outline_box(4, ry, 44, ry + 3, c("wood", 4), c("wood", 0), hi=c("cedar", 5))
        for lx in (5, 39):
            cv.rect(lx, ry, lx + 3, ry + 3, c("cream", 4))
            cv.px(lx + 1, ry + 1, c("cream", 6))

    # Top bar hangings (y=11..21): Herb bundle, gnarled orange roots, bottle gourds
    # 1) Green herb bundle (x=10..16)
    cv.vline(13, 10, 13, c("straw", 4))
    cv.ellipse_fill(13, 16, 3, 4, c("foliage", 2))
    cv.ellipse_fill(12, 15, 2, 3, c("foliage", 4))
    cv.px(12, 14, c("foliage", 5))
    # 2) Forked ochre roots (x=19..26)
    cv.vline(22, 10, 14, c("straw", 4))
    draw_line(cv, 22, 13, 20, 20, c("orange", 3))
    draw_line(cv, 22, 13, 24, 20, c("earth", 4))
    draw_line(cv, 23, 16, 26, 19, c("orange", 4))
    # 3) Pair of dried yellow/orange gourds (x=29..37)
    for gx, gy in [(31, 16), (35, 17)]:
        cv.vline(gx, 10, gy - 2, c("straw", 4))
        cv.ellipse_fill(gx, gy - 2, 1, 1, c("orange", 4))
        cv.ellipse_fill(gx, gy + 1, 2, 2, c("orange", 3))
        cv.px(gx - 1, gy, c("yellow", 4))

    # Middle bar hangings (y=25..34): Glowing turquoise cave mushrooms & red berry strings!
    for mx in (13, 23, 33):
        cv.vline(mx, 24, 27, c("straw", 4))
        # Pale stem
        cv.rect(mx - 1, 29, mx + 2, 33, c("cream", 4))
        cv.px(mx, 30, c("cream", 6))
        # Glowing turquoise mushroom cap
        cv.ellipse_fill(mx, 28, 3, 2, c("teal", 2))
        cv.hline(mx - 2, mx + 3, 27, c("teal", 4))
        cv.px(mx - 1, 27, c("teal", 5))
        cv.px(mx + 1, 28, c("coolwhite", 5))
    # Red berry string at x=18 and x=28
    for bx in (18, 28):
        cv.vline(bx, 25, 33, c("straw", 3))
        for by in (27, 29, 31):
            cv.px(bx - 1, by, c("red", 4))
            cv.px(bx + 1, by + 1, c("red", 3))

    # Bottom shelf items: Woven basket of glowing teal shrooms & rolled bark scrolls (y=31..38)
    cv.outline_box(11, 32, 22, 38, c("straw", 3), c("cedar", 1), hi=c("straw", 5))
    cv.ellipse_fill(14, 32, 2, 1, c("teal", 4))
    cv.ellipse_fill(18, 32, 2, 1, c("teal", 5))
    cv.outline_box(26, 33, 36, 38, c("earth", 3), c("soil", 0), hi=c("orange", 4))
    return cv


# 11. ph-f18-in-woven-reed-mat (3x2 = 48x32, low_furniture, NO place="ground")
def make_woven_reed_mat() -> Canvas:
    cv = Canvas(3, 2)
    # 1px ground contact shadow under rolled mat edge so it reads as a distinct low_furniture piece
    cv.hline(5, 44, 28, c("asphalt", 0))
    cv.vline(44, 6, 28, c("asphalt", 0))

    # Fringed straw tassels along left (x=1..4) and right (x=44..47) ends
    for y in range(5, 27):
        if y % 2 == 0:
            cv.hline(1, 5, y, c("straw", 4 if y % 4 == 0 else 3))
            cv.px(1, y, c("straw", 5))
            cv.hline(43, 47, y, c("straw", 3 if y % 4 == 0 else 2))
            cv.px(46, y, c("straw", 4))
        else:
            cv.px(3, y, c("cedar", 2))
            cv.px(44, y, c("cedar", 2))

    # Cedar-bark stitched selvedge frame (x=4..44, y=4..28)
    cv.outline_box(4, 4, 44, 28, c("cedar", 3), c("cedar", 0), hi=c("cedar", 5), sh=c("cedar", 1))
    # Cross-stitch binding ticks on top & bottom borders
    for bx in range(7, 42, 3):
        cv.px(bx, 5, c("straw", 5))
        cv.px(bx, 26, c("straw", 4))

    # Crisp herringbone woven straw interior (x=6..42, y=6..26)
    for y in range(6, 26):
        zig = y % 4 if (y % 8) < 4 else (7 - (y % 8))
        for x in range(6, 42):
            v = (x + zig) % 4
            if v == 0:
                col = c("straw", 5)
            elif v == 1:
                col = c("straw", 4)
            elif v == 2:
                col = c("straw", 3)
            else:
                col = c("cedar", 3)
            # Subtle woven central diamond tribal motif (cx=24, cy=15)
            md = abs(x - 24) + abs(y - 15) * 2
            if md in (8, 9):
                col = c("cedar", 1)
            elif md in (4, 5):
                col = c("red", 2)
            cv.px(x, y, col)
    return cv


# 12. ph-f18-in-mammoth-pelt-rug (3x2 = 48x32)
def make_mammoth_pelt_rug() -> Canvas:
    cv = Canvas(3, 2)
    # Splayed shaggy hide silhouette: body oval + 4 outstretched leg flaps + head on left
    # Contact shadow first
    cv.ellipse_fill(26, 17, 15, 10, c("asphalt", 0))
    for lx, ly in [(14, 7), (37, 7), (14, 26), (37, 26)]:
        cv.ellipse_fill(lx, ly + 1, 5, 3, c("asphalt", 0))
    cv.ellipse_fill(9, 17, 6, 6, c("asphalt", 0))

    # Outstretched leg flaps + 3 curved ivory claws on each paw!
    paws = [
        (14, 6, -1, -1),
        (37, 6, 1, -1),
        (14, 25, -1, 1),
        (37, 25, 1, 1),
    ]
    for px0, py0, dx, dy in paws:
        cv.ellipse_fill(px0, py0, 5, 3, c("darkwood", 1))
        cv.ellipse_fill(px0, py0, 4, 2, c("cha", 3))
        # 3 cream claws at outer tip
        for k in (-2, 0, 2):
            cx = px0 + dx * 5
            cy = py0 + k // 2 + dy
            cv.px(cx, cy, c("cream", 5))
            cv.px(cx + dx, cy, c("cream", 6))

    # Main splayed shaggy pelt body (cx=26, cy=16)
    cv.ellipse_fill(26, 16, 15, 10, c("darkwood", 1))
    cv.ellipse_fill(26, 15, 14, 9, c("cha", 3))
    cv.ellipse_fill(25, 15, 12, 7, c("cha", 4))

    # Directional clustered shaggy fur tufts (2-3px strokes, darker dorsal spine)
    for y in range(8, 24, 2):
        for x in range(13, 39, 3):
            if ((x - 26) / 13.0) ** 2 + ((y - 15) / 8.0) ** 2 <= 1.0:
                dist_y = abs(y - 15)
                if dist_y <= 1:
                    cv.hline(x, x + 2, y, c("darkwood", 2))
                elif (x + y) % 2 == 0:
                    cv.hline(x, x + 2, y, c("cha", 5 if y < 16 else 4))
                else:
                    cv.hline(x, x + 2, y, c("cha", 2))

    # Short furry tail at right (x=40..44, y=15..17)
    cv.ellipse_fill(42, 16, 3, 2, c("darkwood", 1))
    cv.hline(40, 44, 15, c("cha", 4))

    # Shaggy bear/mammoth pelt head on left (x=3..15, y=10..22) with curved ivory tusks/fangs
    cv.ellipse_fill(9, 16, 6, 5, c("darkwood", 0))
    cv.ellipse_fill(9, 15, 5, 4, c("cha", 4))
    cv.ellipse_fill(11, 11, 2, 2, c("cha", 3))  # top ear
    cv.ellipse_fill(11, 20, 2, 2, c("cha", 2))  # bottom ear
    cv.rect(5, 14, 8, 17, c("cha", 5))          # snout bridge
    cv.rect(3, 15, 5, 17, c("darkwood", 1))     # nose tip
    cv.px(8, 13, c("darkwood", 0))              # closed eye slit
    cv.px(8, 18, c("darkwood", 0))
    # Twin curved ivory tusks/fangs flaring from head!
    for d in range(4):
        cv.px(5 - d, 13 - (d // 2), c("cream", 6 if d > 1 else 4))
        cv.px(5 - d, 18 + (d // 2), c("cream", 5 if d > 1 else 4))
    return cv


# 13. ph-f18-in-clay-jar-ledge (3x3 = 48x48)
def make_clay_jar_ledge() -> Canvas:
    cv = Canvas(3, 3)
    cv.drop_shadow(5, 42, 44, 46, c("asphalt", 0))

    # Back timber posts (x=8, x=37, y=4..42)
    for bx in (8, 37):
        cv.rect(bx, 4, bx + 3, 42, c("wood", 2))
        cv.vline(bx, 4, 42, c("wood", 0))

    # Lower timber shelf (x=5..43, y=34..40)
    cv.outline_box(5, 34, 43, 40, c("wood", 3), c("wood", 0), hi=c("cedar", 4), sh=c("wood", 1))

    # Lower shelf contents: Two woven grain baskets + squat clay pot (y=26..37)
    # Basket 1 (x=9..19)
    cv.outline_box(9, 28, 19, 36, c("straw", 3), c("cedar", 1), hi=c("straw", 5), sh=c("cedar", 2))
    cv.ellipse_fill(14, 28, 4, 2, c("yellow", 4))  # golden millet grain mound
    cv.px(13, 27, c("yellow", 5))
    # Basket 2 (x=21..30)
    cv.outline_box(21, 29, 30, 36, c("cedar", 4), c("cedar", 0), hi=c("straw", 4), sh=c("cedar", 2))
    cv.ellipse_fill(25, 29, 3, 2, c("red", 3))     # dried berries/nuts
    # Squat earthenware jar (x=32..39)
    cv.ellipse_fill(35, 32, 4, 4, c("brick", 0))
    cv.ellipse_fill(35, 32, 3, 3, c("brick", 4))
    cv.px(34, 31, c("brick", 5))
    cv.hline(33, 38, 28, c("straw", 4))  # tied straw lid

    # Upper cradle shelf for pointed-bottom comb-patterned amphorae (x=5..43, y=16..22)
    cv.outline_box(5, 16, 43, 22, c("wood", 4), c("wood", 0), hi=c("cedar", 5), sh=c("wood", 2))

    # Three iconic Neolithic comb-patterned pointed-bottom clay jars (빗살무늬토기)!
    jar_xs = [13, 24, 35]
    for j_i, jx in enumerate(jar_xs):
        # Pointed cone bottom poking below cradle shelf (y=21..26)
        for dy in range(5):
            hw = max(1, 3 - dy // 2)
            cv.hline(jx - hw, jx + hw + 1, 21 + dy, c("brick", 2 if dy < 3 else 1))
            cv.px(jx - hw, 21 + dy, c("brick", 0))
            cv.px(jx + hw, 21 + dy, c("brick", 0))
        # Wide rounded upper body & rim above cradle (y=6..18)
        for y in range(7, 19):
            hw = 4 if 9 <= y <= 16 else 3
            cv.px(jx - hw - 1, y, c("brick", 0))
            cv.px(jx + hw, y, c("brick", 0))
            for x in range(jx - hw, jx + hw):
                tone = 5 if x < jx - 1 else (4 if x <= jx + 1 else 2)
                # Diagonal incised comb-pattern herringbone bands!
                if y in (10, 11, 13, 14, 16) and ((x + y) % 2 == 0):
                    col = c("brick", 1)
                else:
                    col = c("brick" if j_i != 1 else "aka", tone)
                cv.px(x, y, col)
        # Open dark mouth rim (or straw plug on middle jar)
        cv.hline(jx - 3, jx + 3, 6, c("brick", 5))
        if j_i == 1:
            cv.hline(jx - 2, jx + 2, 5, c("straw", 5))
            cv.hline(jx - 3, jx + 3, 7, c("straw", 3))
        else:
            cv.hline(jx - 2, jx + 2, 7, c("brick", 0))

    # Front upright timber posts & rawhide corner lashings (x=5..8 and x=39..42, y=6..45)
    for fx in (5, 39):
        cv.rect(fx, 6, fx + 3, 45, c("wood", 3))
        cv.vline(fx, 6, 45, c("wood", 0))
        cv.vline(fx + 1, 6, 45, c("wood", 5))
        for ry in (17, 35):
            cv.rect(fx, ry, fx + 3, ry + 3, c("cream", 4))
            cv.px(fx + 1, ry + 1, c("cream", 6))
    return cv


# 14. ph-f18-in-obsidian-weapon-chest (2x2 = 32x32)
def make_obsidian_weapon_chest() -> Canvas:
    cv = Canvas(2, 2)
    cv.drop_shadow(4, 26, 29, 30, c("asphalt", 0))

    # Tilted open hide-wrapped wooden lid at back (x=4..28, y=3..12)
    cv.outline_box(4, 3, 28, 12, c("cha", 3), c("wood", 0), hi=c("cha", 5), sh=c("wood", 1))
    # Lid vertical hide straps & stitched underside
    cv.rect(6, 6, 26, 11, c("wood", 2))
    for sx in (8, 22):
        cv.rect(sx, 3, sx + 3, 11, c("cha", 5))
        cv.vline(sx + 1, 4, 10, c("cream", 4))

    # Open chest interior lined with pale buckskin (x=4..28, y=11..20)
    cv.outline_box(4, 11, 28, 20, c("cream", 2), c("wood", 0), hi=c("wood", 4))
    cv.rect(6, 12, 26, 19, c("straw", 2))

    # Glossy black knapped obsidian daggers & spearheads inside!
    # Blade 1 (left leaf spearhead): glossy kuro[0..2] + razor coolwhite[5] flake glint
    cv.rect(7, 13, 12, 17, c("kuro", 0))
    cv.hline(8, 11, 14, c("kuro", 2))
    cv.px(8, 13, c("coolwhite", 5))
    cv.px(9, 14, c("kuro", 6))
    cv.rect(9, 17, 11, 19, c("cedar", 4))  # haft

    # Blade 2 (center large obsidian dagger angled across chest)
    draw_line(cv, 13, 17, 19, 12, c("kuro", 0))
    draw_line(cv, 14, 17, 20, 12, c("kuro", 1))
    draw_line(cv, 15, 17, 20, 13, c("kuro", 5))
    cv.px(18, 13, c("coolwhite", 5))
    cv.px(16, 15, c("coolwhite", 4))
    # Antler hilt + red rawhide wrap
    cv.rect(12, 16, 15, 19, c("cream", 5))
    cv.px(14, 17, c("red", 3))

    # Blade 3 (right twin obsidian arrowheads)
    for ax in (21, 24):
        cv.rect(ax, 13, ax + 2, 17, c("kuro", 0))
        cv.px(ax, 13, c("coolwhite", 5))
        cv.px(ax + 1, 15, c("kuro", 5))

    # Front chest box face: split-log planks + hide straps + bone toggle clasp (x=4..28, y=19..28)
    cv.outline_box(4, 19, 28, 28, c("wood", 3), c("wood", 0), hi=c("wood", 5), sh=c("wood", 1))
    cv.hline(5, 27, 23, c("wood", 1))  # plank seam
    for sx in (8, 22):
        cv.rect(sx, 19, sx + 3, 28, c("cha", 4))
        cv.vline(sx, 20, 27, c("cha", 2))
        cv.px(sx + 1, 21, c("cream", 5))
        cv.px(sx + 1, 25, c("cream", 5))
    # Center bone tusk clasp
    cv.rect(14, 19, 18, 24, c("cha", 2))
    cv.hline(14, 18, 21, c("cream", 6))
    cv.px(16, 22, c("cream", 4))
    return cv


# 15. ph-f18-in-stone-slab-feast-table (4x3 = 64x48)
def make_stone_slab_feast_table() -> Canvas:
    cv = Canvas(4, 3)

    def draw_log_stump(cx: int, cy: int) -> None:
        cv.ellipse_fill(cx + 1, cy + 4, 5, 3, c("asphalt", 0))
        # Bark cylinder body
        cv.outline_box(cx - 5, cy - 2, cx + 5, cy + 5, c("wood", 3), c("wood", 0), sh=c("wood", 1))
        cv.vline(cx - 3, cy - 1, cy + 4, c("wood", 4))
        cv.vline(cx + 2, cy - 1, cy + 4, c("wood", 1))
        # 3/4 cut tree-ring top
        cv.ellipse_fill(cx, cy - 2, 5, 2, c("wood", 1))
        cv.ellipse_fill(cx, cy - 2, 4, 2, c("cream", 4))
        cv.px(cx, cy - 2, c("cedar", 3))  # heartwood dot

    # Back 2 log-stump seats peeking behind slab
    draw_log_stump(19, 9)
    draw_log_stump(45, 9)

    # Heavy boulder table supports & table shadow
    cv.drop_shadow(8, 33, 57, 38, c("asphalt", 0))
    for bx0 in (10, 42):
        cv.outline_box(bx0, 27, bx0 + 12, 36, c("stone", 2), c("stone", 0), hi=c("stone", 3), sh=c("stone", 1))
    cv.rect(22, 28, 42, 34, c("ink", 0))

    # Wide flat megalith feast table slab (x=6..58, y=11..29)
    cv.outline_box(6, 11, 58, 26, c("stone", 4), c("stone", 0), hi=c("stone", 6))
    for y in range(13, 25):
        for x in range(8, 56):
            if (x * 3 + y * 7) % 16 == 0:
                cv.px(x, y, c("stone", 5))
            elif (x + y * 5) % 19 == 0:
                cv.px(x, y, c("stone", 3))
    # Chiseled thick front edge of slab (y=25..29)
    cv.outline_box(6, 25, 58, 29, c("stone", 2), c("stone", 0), hi=c("stone", 5), sh=c("stone", 1))

    # Feast centerpiece: Glazed roasted mammoth/bison rib rack on bark platter (x=23..41, y=12..23)
    cv.ellipse_fill(32, 19, 9, 4, c("wood", 1))
    cv.ellipse_fill(32, 18, 8, 3, c("wood", 3))
    # Juicy roasted rib meat
    cv.ellipse_fill(32, 17, 6, 3, c("red", 2))
    cv.ellipse_fill(31, 17, 5, 2, c("orange", 3))
    cv.hline(29, 34, 16, c("orange", 4))
    # 4 curved white rib bones arched up from the roast!
    for rx in (28, 30, 33, 35):
        cv.vline(rx, 12, 17, c("cream", 6))
        cv.px(rx + 1, 12, c("cream", 4))

    # Left place settings: Wooden stew bowl + horn cup (x=11..21, y=14..22)
    cv.ellipse_fill(15, 19, 4, 2, c("wood", 1))
    cv.ellipse_fill(15, 18, 3, 2, c("wood", 4))
    cv.hline(14, 17, 18, c("orange", 4))
    # Horn drinking cup
    draw_line(cv, 19, 14, 21, 17, c("cream", 5))
    cv.px(19, 14, c("wood", 1))

    # Right place settings: Berry & greens bowl + bone knife + second bowl (x=43..53, y=14..22)
    cv.ellipse_fill(48, 18, 4, 2, c("wood", 1))
    cv.ellipse_fill(48, 17, 3, 2, c("wood", 4))
    cv.px(47, 17, c("red", 4))
    cv.px(49, 17, c("foliage", 5))
    cv.px(48, 16, c("red", 3))
    cv.hline(43, 47, 22, c("cream", 5))  # bone eating knife

    # Front 2 log-stump seats (overlapping front of table slightly for 3/4 depth)
    draw_log_stump(19, 39)
    draw_log_stump(45, 39)
    return cv


# 16. ph-f18-in-rattle-drum-corner (2x2 = 32x32)
def make_rattle_drum_corner() -> Canvas:
    cv = Canvas(2, 2)
    cv.drop_shadow(4, 25, 29, 29, c("asphalt", 0))

    # Back-left: Large painted shamanic frame drum leaning at 3/4 angle (cx=12, cy=14, r=8)
    cv.ellipse_fill(13, 14, 8, 9, c("wood", 1))   # bent wood hoop depth
    cv.ellipse_fill(11, 14, 8, 9, c("wood", 0))
    cv.ellipse_fill(11, 14, 7, 8, c("wood", 4))   # wood rim
    cv.ellipse_fill(11, 14, 6, 7, c("cream", 4))  # taut rawhide head
    cv.ellipse_fill(10, 13, 4, 5, c("cream", 5))
    # Rawhide tension lacing ticks around hoop
    for ang_x, ang_y in [(5, 10), (5, 18), (11, 6), (11, 22), (17, 10), (17, 18)]:
        cv.px(ang_x, ang_y, c("cream", 5))
    # Painted red & turquoise shaman sun-spiral on drumhead!
    cv.ellipse_fill(11, 14, 3, 3, c("red", 3))
    cv.px(11, 14, c("teal", 4))
    cv.px(11, 10, c("teal", 3))
    cv.px(11, 18, c("teal", 3))
    cv.px(7, 14, c("red", 4))
    cv.px(15, 14, c("red", 4))

    # Front-center/left: Squat hollowed log kettle drum (x=6..16, y=19..28)
    cv.outline_box(6, 20, 16, 28, c("wood", 3), c("wood", 0), sh=c("wood", 1))
    for lx in range(7, 15, 2):
        draw_line(cv, lx, 21, lx + 1, 26, c("cream", 4))  # rawhide V-lacing
    cv.ellipse_fill(11, 20, 5, 2, c("cream", 5))
    cv.px(11, 20, c("red", 3))

    # Right: Two feathered gourd & bone maraca rattles (x=17..28, y=10..27)
    # Rattle 1 (upright/angled left-to-right)
    draw_line(cv, 19, 26, 23, 17, c("cream", 5))  # bone handle
    draw_line(cv, 20, 26, 24, 17, c("kinari", 2))
    cv.ellipse_fill(24, 15, 3, 3, c("red", 1))
    cv.ellipse_fill(24, 15, 2, 2, c("orange", 4))
    cv.px(23, 14, c("teal", 4))  # painted band on gourd
    cv.px(25, 15, c("teal", 3))
    # Turquoise & red feathers crowning rattle
    draw_line(cv, 24, 12, 22, 9, c("teal", 4))
    draw_line(cv, 25, 12, 27, 9, c("red", 4))
    cv.px(22, 8, c("cream", 6))

    # Rattle 2 (resting across foreground x=17..28, y=22..27)
    cv.hline(17, 23, 25, c("cream", 5))
    cv.hline(17, 23, 26, c("kinari", 2))
    cv.ellipse_fill(25, 24, 3, 2, c("red", 3))
    cv.px(25, 23, c("orange", 5))
    cv.px(28, 23, c("teal", 4))
    return cv


# 17. ph-f18-in-wicker-hamper-tall (2x2 = 32x32)
def make_wicker_hamper_tall() -> Canvas:
    cv = Canvas(2, 2)
    cv.drop_shadow(6, 26, 27, 30, c("asphalt", 0))

    # Cylindrical/barrel-shaped tall woven rattan hamper body (x=6..26, y=11..28)
    for y in range(11, 28):
        bulge = 1 if 15 <= y <= 23 else 0
        x0, x1 = 7 - bulge, 25 + bulge
        cv.px(x0 - 1, y, c("cedar", 0))
        cv.px(x1, y, c("cedar", 0))
        for x in range(x0, x1):
            # 3/4 cylindrical lighting from left -> right
            rel = (x - x0) / max(1, (x1 - x0 - 1))
            if y % 3 == 0:
                # Horizontal coiled rattan rib
                col = c("cedar", 4 if rel < 0.45 else (3 if rel < 0.75 else 1))
            else:
                weave = (x + (y // 3)) % 2
                if rel < 0.30:
                    col = c("straw", 5 if weave == 0 else 4)
                elif rel < 0.70:
                    col = c("straw", 4) if weave == 0 else c("cedar", 4)
                else:
                    col = c("cedar", 2 if weave == 0 else 1)
            cv.px(x, y, col)
    cv.hline(7, 25, 27, c("cedar", 0))

    # Dark bark decorative band around middle (y=18..20)
    for x in range(7, 25):
        if (x + 1) % 3 != 0:
            cv.px(x, 19, c("wood", 1 if x > 18 else 2))

    # Twin braided vine loop handles on left & right sides (y=14..19)
    for hx, dir_s in [(4, -1), (26, 1)]:
        cv.vline(hx, 15, 19, c("cedar", 1))
        cv.px(hx + (1 if dir_s < 0 else -1), 14, c("straw", 4))
        cv.px(hx + (1 if dir_s < 0 else -1), 19, c("cedar", 2))
        cv.vline(hx + (1 if dir_s < 0 else 0), 15, 19, c("straw", 4 if dir_s < 0 else 2))

    # Domed woven rattan lid + rolled rim + top loop finial (y=3..13)
    cv.ellipse_fill(16, 11, 10, 3, c("cedar", 0))
    cv.ellipse_fill(16, 10, 9, 2, c("cedar", 3))
    cv.ellipse_fill(16, 8, 8, 3, c("cedar", 1))
    cv.ellipse_fill(15, 8, 7, 2, c("straw", 4))
    cv.hline(10, 21, 9, c("cedar", 4))
    cv.hline(11, 19, 7, c("straw", 5))
    # Twisted vine top handle loop (x=14..18, y=3..6)
    cv.outline_box(14, 3, 18, 6, c("straw", 4), c("cedar", 1), hi=c("straw", 5))
    cv.px(15, 4, TRANSPARENT)
    cv.px(16, 4, TRANSPARENT)
    return cv


# 18. ph-f18-in-wall-handprint-frieze (3x2 = 48x32, wall_mounted, hang=True)
def make_wall_handprint_frieze() -> Canvas:
    cv = Canvas(3, 2)
    # Bone wall pegs & braided sinew hanging cords at top (no floor shadow!)
    for px0 in (12, 35):
        cv.rect(px0, 2, px0 + 2, 5, c("cream", 5))
        cv.px(px0, 2, c("cream", 6))
        cv.vline(px0, 5, 8, c("straw", 3))
        cv.vline(px0 + 1, 5, 8, c("wood", 1))

    # Chiseled natural sandstone wall slab (x=3..45, y=6..28)
    for y in range(6, 28):
        inset = 1 if y in (6, 27) else 0
        x0 = 3 + inset + (1 if y in (6, 7) else 0)
        x1 = 45 - inset - (1 if y in (6, 27) else 0)
        for x in range(x0, x1):
            if y == 6 or x == x0:
                col = c("earth", 5) if y == 6 else c("soil", 1)
            elif y == 27 or x == x1 - 1:
                col = c("soil", 0)  # tight wall shadow lip
            elif y == 26:
                col = c("soil", 1)
            else:
                v = (x // 5 + y // 4) % 3
                col = c("earth", 3 if v == 0 else (2 if v == 1 else 4))
            cv.px(x, y, col)

    def stamp_handprint(cx: int, cy: int, palm_col: tuple[int, int, int, int], halo_col: tuple[int, int, int, int], left_hand: bool = True) -> None:
        # Blown pigment halo stencil ring around hand
        cv.ellipse_fill(cx, cy, 4, 5, halo_col)
        # Palm (3x3)
        cv.rect(cx - 1, cy, cx + 2, cy + 3, palm_col)
        # 4 upright splayed fingers
        cv.vline(cx - 2, cy - 3, cy, palm_col)
        cv.vline(cx - 1, cy - 4, cy - 1, palm_col)
        cv.vline(cx + 1, cy - 4, cy - 1, palm_col)
        cv.vline(cx + 2, cy - 2, cy, palm_col)
        # Thumb sticking out to side
        tx = cx + 3 if left_hand else cx - 3
        cv.px(tx, cy + 1, palm_col)
        cv.px(tx, cy, palm_col)

    # 4 vivid stenciled prehistoric handprints (red ochre, chalk white, orange ochre, red ochre)
    stamp_handprint(11, 15, c("white", 6), c("red", 2), left_hand=True)
    stamp_handprint(20, 18, c("red", 4), c("soil", 1), left_hand=False)
    stamp_handprint(29, 14, c("white", 5), c("orange", 2), left_hand=True)
    stamp_handprint(38, 17, c("red", 4), c("red", 1), left_hand=False)

    # Sacred ochre dot trail & spiral between hands
    for dx, dy in [(7, 23), (9, 24), (11, 24), (24, 10), (25, 11), (34, 24), (36, 24)]:
        cv.px(dx, dy, c("orange", 4))
    return cv


# 19. ph-f18-in-wall-giant-antlers (3x2 = 48x32, wall_mounted, hang=True)
def make_wall_giant_antlers() -> Canvas:
    cv = Canvas(3, 2)
    # Wooden & hide shield wall plaque (x=18..30, y=10..26, hang=True -> crisp wall shadow, no floor shadow)
    cv.ellipse_fill(24, 18, 6, 8, c("wood", 0))
    cv.ellipse_fill(24, 17, 5, 7, c("cedar", 3))
    cv.ellipse_fill(23, 16, 4, 5, c("cedar", 4))
    # Red ochre rim studs
    for sx, sy in [(24, 11), (20, 15), (28, 15), (21, 22), (27, 22)]:
        cv.px(sx, sy, c("red", 3))

    # Sweeping giant palmate Megaloceros antlers (left x=2..20, right x=28..46, y=3..21)
    for side in (-1, 1):
        # Main beam sweeping outward and upward from skull (x=24)
        for step in range(1, 19):
            bx = 24 + side * (2 + step)
            by = int(14 - math.sin(step / 18.0 * math.pi * 0.85) * 5)
            # Broad palmate shovel blade on outer half (step >= 7)
            palm_h = 4 if 8 <= step <= 15 else 2
            cv.vline(bx, by - palm_h + 1, by + 2, c("cedar", 2))
            cv.vline(bx, by - palm_h + 1, by + 1, c("cream", 4 if step < 12 else 5))
            if palm_h >= 4:
                cv.px(bx, by - 2, c("cream", 5))
            cv.px(bx, by + 1, c("cedar", 1))  # underside shadow

        # Upward & outward palmate tines along each antler!
        tines = [(6, 13, 8), (10, 11, 5), (14, 10, 4), (17, 11, 4), (19, 13, 8)]
        for dist, y_base, y_tip in tines:
            tx = 24 + side * dist
            draw_line(cv, tx, y_base, tx + side * 2, y_tip, c("cedar", 3))
            draw_line(cv, tx, y_base - 1, tx + side * 2, y_tip, c("cream", 6))
        # Brow tine near skull
        draw_line(cv, 24 + side * 4, 14, 24 + side * 6, 18, c("cream", 5))

    # Prehistoric giant elk skull in center (x=20..28, y=12..28)
    cv.ellipse_fill(24, 16, 4, 4, c("kinari", 0))
    cv.ellipse_fill(24, 15, 3, 3, c("cream", 5))
    # Elongated nasal bone tapering down
    for dy in range(9):
        hw = 2 if dy < 5 else 1
        cv.hline(24 - hw - 1, 24 + hw + 2, 18 + dy, c("kinari", 1))
        cv.hline(24 - hw, 24 + hw + 1, 18 + dy, c("cream", 5 if dy < 6 else 4))
    cv.vline(24, 16, 25, c("kinari", 2))  # nasal suture line
    # Dark eye sockets
    cv.rect(20, 16, 22, 18, c("wood", 0))
    cv.rect(26, 16, 28, 18, c("wood", 0))
    # Red forehead totem mark
    cv.px(24, 14, c("red", 3))
    return cv


# 20. ph-f18-in-wall-fat-stone-lamp (1x2 = 16x32, wall_mounted, hang=True)
def make_wall_fat_stone_lamp() -> Canvas:
    cv = Canvas(1, 2)
    # Wooden/leather wall mount plate at top (x=5..11, y=3..11, hang=True -> no floor shadow)
    cv.outline_box(5, 3, 11, 11, c("wood", 3), c("wood", 0), hi=c("wood", 5), sh=c("wood", 1))
    cv.px(8, 5, c("cream", 5))  # bone peg

    # Curved ivory/bone hook jutting out in 3/4 view (x=6..12, y=6..13)
    draw_line(cv, 7, 7, 11, 9, c("cream", 5))
    draw_line(cv, 7, 8, 11, 10, c("kinari", 2))
    cv.px(11, 8, c("cream", 6))

    # Rawhide suspension cords hanging down to stone oil dish (y=10..20)
    draw_line(cv, 10, 10, 4, 20, c("cha", 3))
    draw_line(cv, 11, 10, 12, 20, c("cha", 4))

    # Warm flame flickering in center of tallow dish (x=6..10, y=12..20)
    cv.ellipse_fill(8, 17, 3, 3, c("orange", 3))
    cv.vline(8, 12, 20, c("orange", 5))
    cv.vline(7, 14, 20, c("red", 3))
    cv.vline(8, 14, 19, c("yellow", 4))
    cv.rect(7, 16, 9, 19, c("yellow", 5))

    # Carved boat-shaped limestone fat/oil dish (x=2..14, y=19..27)
    cv.ellipse_fill(8, 23, 6, 4, c("stone", 0))
    cv.ellipse_fill(8, 23, 5, 3, c("stone", 3))
    cv.hline(4, 12, 24, c("stone", 4))
    cv.hline(5, 11, 25, c("stone", 2))
    # Pool of golden melted tallow & moss wick inside 3/4 dish rim
    cv.ellipse_fill(8, 21, 4, 2, c("stone", 1))
    cv.hline(5, 11, 21, c("orange", 4))
    cv.hline(6, 10, 20, c("yellow", 4))
    # Warm under-glow glint on bottom of wall plate
    cv.hline(6, 10, 10, c("orange", 3))
    return cv


# 21. ph-f18-in-smoked-fish-line (3x2 = 48x32)
def make_smoked_fish_line() -> Canvas:
    cv = Canvas(3, 2)
    # Ground shadows under left/right forked stakes & center smoke bowl
    cv.drop_shadow(4, 26, 12, 29, c("asphalt", 0))
    cv.drop_shadow(36, 26, 44, 29, c("asphalt", 0))
    cv.drop_shadow(20, 27, 29, 30, c("asphalt", 0))

    # Stone support cairns at foot of each forked stick
    draw_cobble(cv, 7, 26, 4, 2, "stone")
    draw_cobble(cv, 40, 26, 4, 2, "stone")

    # Twin Y-forked wooden upright stakes (x=6 and x=40, y=4..27)
    for sx in (6, 40):
        cv.rect(sx, 9, sx + 3, 27, c("wood", 3))
        cv.vline(sx, 9, 27, c("wood", 0))
        cv.vline(sx + 1, 9, 27, c("wood", 5))
        # Y-fork branches at top (y=4..10)
        draw_line(cv, sx, 9, sx - 2, 4, c("wood", 2))
        draw_line(cv, sx + 1, 9, sx - 1, 4, c("wood", 5))
        draw_line(cv, sx + 2, 9, sx + 4, 4, c("wood", 4))
        draw_line(cv, sx + 3, 9, sx + 5, 5, c("wood", 1))

    # Horizontal sinew/branch drying pole resting in the Y-forks (x=4..44, y=7..9)
    cv.hline(4, 44, 7, c("cedar", 5))
    cv.hline(4, 44, 8, c("wood", 2))

    # 5 hung dried/smoked fish alternating silver scales & rich terracotta-red smoked salmon!
    fish_specs = [
        (12, "silver", 13),
        (18, "red", 14),
        (24, "silver", 12),
        (30, "red", 14),
        (35, "silver", 13),
    ]
    for fx, kind, flen in fish_specs:
        # Sinew loop tied through tail at top (y=8..11)
        cv.px(fx, 8, c("straw", 5))
        # V-forked fish tail fin at top (y=9..12)
        cv.px(fx - 2, 9, c("steel", 4) if kind == "silver" else c("brick", 4))
        cv.px(fx + 2, 9, c("steel", 3) if kind == "silver" else c("brick", 3))
        cv.hline(fx - 1, fx + 2, 10, c("steel", 4) if kind == "silver" else c("brick", 4))
        # Plump fish body hanging head-down (y=11..11+flen)
        for dy in range(flen - 2):
            y = 11 + dy
            hw = 2 if 2 <= dy <= flen - 5 else 1
            if kind == "silver":
                cv.px(fx - hw - 1, y, c("steel", 1))
                cv.px(fx + hw, y, c("steel", 1))
                for x in range(fx - hw, fx + hw):
                    tone = 6 if (x < fx and dy % 2 == 0) else (5 if x <= fx else 3)
                    cv.px(x, y, c("steel", tone))
            else:
                cv.px(fx - hw - 1, y, c("brick", 1))
                cv.px(fx + hw, y, c("brick", 1))
                for x in range(fx - hw, fx + hw):
                    if x == fx and dy % 2 == 1 and 2 <= dy <= flen - 6:
                        cv.px(x, y, c("cream", 5))  # smoked split-fillet rib bone chevron!
                    else:
                        tone = 5 if x < fx else (4 if x == fx else 2)
                        cv.px(x, y, c("brick" if dy % 3 != 0 else "red", tone))
        # Fish head & eye at bottom
        hy = 9 + flen
        cv.hline(fx - 1, fx + 2, hy, c("steel", 3) if kind == "silver" else c("brick", 3))
        cv.px(fx - 1, hy, c("ink", 0))  # eye

    # Small smoldering stone smoke-bowl on floor below fish (x=20..28, y=24..29)
    cv.ellipse_fill(24, 26, 4, 3, c("stone", 1))
    cv.ellipse_fill(24, 25, 3, 2, c("stone", 4))
    cv.hline(22, 26, 25, c("orange", 4))
    cv.px(24, 24, c("yellow", 4))
    # Faint curling smoke wisps rising toward fish
    cv.px(23, 22, c("white", 3))
    cv.px(25, 20, c("white", 4))
    return cv


def build_all() -> list[dict]:
    return [
        {
            "id": "ph-f18-in-cave-mural-wall",
            "name": "라스코 동굴벽화 암벽 내벽",
            "type": "structure",
            "w": 4,
            "h": 3,
            "tags": ["prehistoric", "interior", "wall", "cave", "mural"],
            "description": "황토빛 사암 암벽 위에 붉은 황토와 숯으로 들소·매머드 사냥 벽화를 그린 4x3 동굴 내벽.",
            "canvas": make_cave_mural_wall(),
        },
        {
            "id": "ph-f18-in-hide-lashed-wall",
            "name": "움집 가죽·통나무 엮음 내벽",
            "type": "structure",
            "w": 4,
            "h": 3,
            "tags": ["prehistoric", "interior", "wall", "lodge", "hide"],
            "description": "통나무 기둥과 가로보를 생가죽 끈으로 결속하고 뼈바늘로 기운 짐승 가죽을 팽팽히 친 4x3 움집 내벽.",
            "canvas": make_hide_lashed_wall(),
        },
        {
            "id": "ph-f18-in-sabertooth-fur-bed",
            "name": "검치호 모피 침상",
            "type": "low_furniture",
            "w": 3,
            "h": 3,
            "tags": ["prehistoric", "interior", "bed", "fur", "sabertooth"],
            "description": "통나무 틀 안에 양치식물 잎을 깔고 줄무늬 검치호 통가죽을 덮은 3x3 원시 침상.",
            "canvas": make_sabertooth_fur_bed(),
        },
        {
            "id": "ph-f18-in-chieftain-bone-throne",
            "name": "족장 매머드뼈 고좌",
            "type": "tall_furniture",
            "w": 3,
            "h": 3,
            "tags": ["prehistoric", "interior", "throne", "bone", "chieftain"],
            "description": "거대한 매머드 척추뼈와 치켜올린 상아 엄니로 등받이를 세우고 붉게 물들인 모피를 깐 3x3 족장 고좌.",
            "canvas": make_chieftain_bone_throne(),
        },
        {
            "id": "ph-f18-in-cave-hearth-ring",
            "name": "실내 돌담 화덕과 돌냄비",
            "type": "low_furniture",
            "w": 3,
            "h": 3,
            "tags": ["prehistoric", "interior", "hearth", "fire", "pot"],
            "description": "둥글게 두른 강돌 화덕 위 세 발 받침돌에 토기 냄비를 얹어 고깃국을 끓이는 3x3 실내 화덕.",
            "canvas": make_cave_hearth_ring(),
        },
        {
            "id": "ph-f18-in-shaman-vision-altar",
            "name": "주술사 정령 교감 제단",
            "type": "tall_furniture",
            "w": 4,
            "h": 3,
            "tags": ["prehistoric", "interior", "altar", "shaman", "crystal"],
            "description": "넓은 거석 상판 위에 발광 청록 수정 군집, 뿔 달린 두개골과 깃털, 향로를 올린 4x3 주술 제단.",
            "canvas": make_shaman_vision_altar(),
        },
        {
            "id": "ph-f18-in-amber-idol-pedestal",
            "name": "태양 여신 석상 좌대",
            "type": "tall_furniture",
            "w": 2,
            "h": 3,
            "tags": ["prehistoric", "interior", "idol", "pedestal", "amber"],
            "description": "문양을 새긴 돌기둥 위에 호박 보석을 품은 풍요·태양 여신 황토 석상을 모신 2x3 좌대.",
            "canvas": make_amber_idol_pedestal(),
        },
        {
            "id": "ph-f18-in-bone-sewing-mat",
            "name": "뼈바늘 가죽 재봉 작업석",
            "type": "low_furniture",
            "w": 3,
            "h": 2,
            "tags": ["prehistoric", "interior", "craft", "sewing", "hide"],
            "description": "왕골 돗자리 위에 접은 무두질 가죽, 뼈바늘과 송곳, 힘줄 실타래, 돌긁개를 갖춘 3x2 재봉 작업석.",
            "canvas": make_bone_sewing_mat(),
        },
        {
            "id": "ph-f18-in-herb-mortar-slab",
            "name": "약초 돌절구 조제석",
            "type": "low_furniture",
            "w": 3,
            "h": 2,
            "tags": ["prehistoric", "interior", "herb", "mortar", "craft"],
            "description": "넓적한 바위 조제대 위에 돌절구와 약초 묶음, 붉은 약뿌리, 조개껍질 그릇을 늘어놓은 3x2 조제석.",
            "canvas": make_herb_mortar_slab(),
        },
        {
            "id": "ph-f18-in-root-drying-rack",
            "name": "실내 약초·버섯 걸이 선반",
            "type": "tall_furniture",
            "w": 3,
            "h": 3,
            "tags": ["prehistoric", "interior", "rack", "herb", "mushroom"],
            "description": "엮은 나뭇가지 선반에 말린 약뿌리와 조롱박, 청록빛 발광 동굴버섯을 매단 3x3 건조 선반.",
            "canvas": make_root_drying_rack(),
        },
        {
            "id": "ph-f18-in-woven-reed-mat",
            "name": "왕골 엮음 바닥 돗자리",
            "type": "low_furniture",
            "w": 3,
            "h": 2,
            "tags": ["prehistoric", "interior", "mat", "reed", "rug"],
            "description": "삼나무 껍질 테두리와 양끝 술 장식을 두르고 빗살 헤링본 무늬로 촘촘히 엮은 3x2 왕골 바닥 돗자리.",
            "canvas": make_woven_reed_mat(),
        },
        {
            "id": "ph-f18-in-mammoth-pelt-rug",
            "name": "통가죽 곰·매머드 러그",
            "type": "low_furniture",
            "w": 3,
            "h": 2,
            "tags": ["prehistoric", "interior", "rug", "pelt", "mammoth"],
            "description": "발톱과 엄니가 달린 거친 갈색 털 통가죽을 바닥에 넓게 펼쳐 놓은 3x2 곰·매머드 러그.",
            "canvas": make_mammoth_pelt_rug(),
        },
        {
            "id": "ph-f18-in-clay-jar-ledge",
            "name": "빗살무늬토기 보관 선반",
            "type": "tall_furniture",
            "w": 3,
            "h": 3,
            "tags": ["prehistoric", "interior", "shelf", "pottery", "storage"],
            "description": "구멍 뚫린 목재 받침틀에 뾰족바닥 빗살무늬토기 세 점과 곡물 바구니를 수납한 3x3 토기 선반.",
            "canvas": make_clay_jar_ledge(),
        },
        {
            "id": "ph-f18-in-obsidian-weapon-chest",
            "name": "흑요석 단검·창촉 보관함",
            "type": "container",
            "w": 2,
            "h": 2,
            "tags": ["prehistoric", "interior", "chest", "obsidian", "weapon"],
            "description": "가죽 끈으로 동여맨 나무 상자를 열어 날카로운 광택의 흑요석 단검과 창촉을 담은 2x2 무기 보관함.",
            "canvas": make_obsidian_weapon_chest(),
        },
        {
            "id": "ph-f18-in-stone-slab-feast-table",
            "name": "거석 식탁과 통나무 걸상",
            "type": "low_furniture",
            "w": 4,
            "h": 3,
            "tags": ["prehistoric", "interior", "table", "feast", "stone"],
            "description": "바위 다리 위에 얹은 거석 상판에 통갈비 구이와 나무 그릇을 차리고 통나무 걸상 4개를 배치한 4x3 식탁.",
            "canvas": make_stone_slab_feast_table(),
        },
        {
            "id": "ph-f18-in-rattle-drum-corner",
            "name": "의식용 가죽북과 조롱박 마라카스",
            "type": "low_furniture",
            "w": 2,
            "h": 2,
            "tags": ["prehistoric", "interior", "drum", "ritual", "music"],
            "description": "태양 나선 문양을 그린 가죽 틀북과 통나무 북, 깃털 달린 조롱박·뼈 마라카스를 모은 2x2 의식 악기석.",
            "canvas": make_rattle_drum_corner(),
        },
        {
            "id": "ph-f18-in-wicker-hamper-tall",
            "name": "대형 덩굴 채집 바구니",
            "type": "container",
            "w": 2,
            "h": 2,
            "tags": ["prehistoric", "interior", "basket", "storage", "wicker"],
            "description": "손잡이와 볼록한 뚜껑을 갖추어 등나무·덩굴 줄기로 촘촘히 엮은 2x2 대형 저장 바구니.",
            "canvas": make_wicker_hamper_tall(),
        },
        {
            "id": "ph-f18-in-wall-handprint-frieze",
            "name": "벽면 주술 손바닥 문양판",
            "type": "wall_mounted",
            "w": 3,
            "h": 2,
            "hang": True,
            "tags": ["prehistoric", "interior", "wall-mounted", "handprint", "mural"],
            "description": "암석 판 위에 붉은 황토와 백토 안료를 뿜어 손바닥 스텐실 문양을 남긴 3x2 벽걸이 주술 문양판.",
            "canvas": make_wall_handprint_frieze(),
        },
        {
            "id": "ph-f18-in-wall-giant-antlers",
            "name": "벽걸이 거대 메갈로케로스 뿔",
            "type": "wall_mounted",
            "w": 3,
            "h": 2,
            "hang": True,
            "tags": ["prehistoric", "interior", "wall-mounted", "antlers", "trophy"],
            "description": "나무 방패판 위에 거대 손바닥 모양 뿔이 좌우로 펼쳐진 메갈로케로스 두개골을 건 3x2 벽걸이 장식.",
            "canvas": make_wall_giant_antlers(),
        },
        {
            "id": "ph-f18-in-wall-fat-stone-lamp",
            "name": "벽걸이 동물기름 돌등잔",
            "type": "wall_mounted",
            "w": 1,
            "h": 2,
            "hang": True,
            "tags": ["prehistoric", "interior", "wall-mounted", "lamp", "light"],
            "description": "벽면 뼈 갈고리에 가죽 끈으로 매단 파낸 돌접시 안에서 동물기름 불꽃이 타오르는 1x2 벽걸이 돌등잔.",
            "canvas": make_wall_fat_stone_lamp(),
        },
        {
            "id": "ph-f18-in-smoked-fish-line",
            "name": "실내 훈제 물고기 건조 줄",
            "type": "tall_furniture",
            "w": 3,
            "h": 2,
            "tags": ["prehistoric", "interior", "fish", "drying", "food"],
            "description": "양쪽 Y자 갈래 나무 기둥 사이에 건 장대에 은빛·적갈색 훈제 물고기 다섯 마리를 매단 3x2 건조 줄.",
            "canvas": make_smoked_fish_line(),
        },
    ]


if __name__ == "__main__":
    verify_and_publish("a17", "prehistoric", build_all())
