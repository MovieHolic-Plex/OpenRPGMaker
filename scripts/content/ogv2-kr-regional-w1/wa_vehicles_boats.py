#!/usr/bin/env python3
"""Wave 1 Korean Regional Cities — Worker A: Intercity Coach, Coastal Vessels & Harbor Props.

Pure 1-pass pixel-sculpted generator locked to `fable-city.json` (`pv=0`, `av=0`,
`pure_black=0`, `warmY <= 2.5%`), anchored to `mc-prop-kr-porter-blue-r` and
`mc-prop-kr-city-bus-r` craft standards.

Outputs (6 pieces -> `tiledata/modern-city/ogv2-kr-regional-w1/pieces/`):
  1. `mc-prop-kr-intercity-bus-r.png` (96x32, 6x2, urban_class="bus-side", >= 34 colors)
  2. `mc-prop-kr-fishing-boat-r.png`  (80x32, 5x2, >= 32 colors)
  3. `mc-prop-kr-trawler-l.png`       (96x32, 6x2, >= 34 colors)
  4. `mc-prop-kr-lighthouse-red.png`  (32x64, 2x4, max_bias=32.0, >= 26 colors)
  5. `mc-prop-kr-tetrapod-pair.png`   (48x32, 3x2, >= 22 colors)
  6. `mc-prop-kr-mooring-bitt.png`    (32x16, 2x1, >= 18 colors)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import Canvas, PB, color_temp_stats, h2, save_and_verify  # noqa: E402


def draw_line(cv: Canvas, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
    """Crisp Bresenham integer pixel line."""
    dx = abs(x1 - x0)
    sx = 1 if x0 < x1 else -1
    dy = -abs(y1 - y0)
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        cv.set(x, y, col)
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy


# ===========================================================================
# 1. mc-prop-kr-intercity-bus-r.png (96x32, 6x2, urban_class="bus-side")
# ===========================================================================

def _draw_coach_alloy_wheel(cv: Canvas, cx: int) -> None:
    """Sculpted flared coach wheel arch + 8px tire (y=22..29) + 5-spoke silver alloy rim."""
    # Flared metallic wheel-arch lip & dark inner wheel-well shadow
    cv.hline(cx - 3, cx + 4, 20, PB.c("steel", 5))
    cv.px[cx - 4, 21] = PB.c("steel", 4)
    cv.px[cx + 5, 21] = PB.c("steel", 3)
    cv.hline(cx - 3, cx + 4, 21, PB.c("kuro", 0))
    for wy in range(22, 26):
        cv.set(cx - 5, wy, PB.c("steel", 2) if wy < 25 else PB.c("kuro", 1))
        cv.set(cx - 4, wy, PB.c("kuro", 0))
        cv.set(cx + 5, wy, PB.c("kuro", 0))
        cv.set(cx + 6, wy, PB.c("asphalt", 0) if wy >= 24 else PB.c("steel", 2))

    # 8x8 tire silhouette (widths 4, 6, 8, 8, 8, 8, 6, 4 across y=22..29)
    spans = {
        22: (cx - 1, cx + 2),
        23: (cx - 2, cx + 3),
        24: (cx - 3, cx + 4),
        25: (cx - 3, cx + 4),
        26: (cx - 3, cx + 4),
        27: (cx - 3, cx + 4),
        28: (cx - 2, cx + 3),
        29: (cx - 1, cx + 2),
    }
    for wy, (lx, rx) in spans.items():
        for wx in range(lx, rx + 1):
            if wy <= 23 and wx <= cx + 1:
                cv.set(wx, wy, PB.c("kuro", 2))
            elif wy >= 28 or wx == lx or wx == rx:
                cv.set(wx, wy, PB.c("kuro", 0))
            else:
                cv.set(wx, wy, PB.c("kuro", 1))

    # 4x4 5-spoke silver alloy rim (x=cx-1..cx+2, y=24..27)
    rim_map = [
        (PB.c("white", 6), PB.c("steel", 5), PB.c("steel", 6), PB.c("steel", 4)),
        (PB.c("steel", 6), PB.c("kuro", 2), PB.c("white", 5), PB.c("steel", 3)),
        (PB.c("steel", 5), PB.c("steel", 6), PB.c("kuro", 1), PB.c("steel", 4)),
        (PB.c("steel", 4), PB.c("steel", 3), PB.c("steel", 5), PB.c("steel", 2)),
    ]
    for dy, row in enumerate(rim_map):
        for dx, col in enumerate(row):
            cv.set(cx - 1 + dx, 24 + dy, col)


def gen_intercity_bus_r() -> Canvas:
    cv = Canvas(96, 32)

    # 1. Two-step opaque asphalt ground contact shadow (shifted +1px bottom-right)
    cv.hline(5, 91, 26, PB.c("asphalt", 1))
    cv.rect(4, 27, 92, 29, PB.c("asphalt", 0))
    cv.set(3, 28, PB.c("asphalt", 1))
    cv.set(93, 27, PB.c("asphalt", 1))
    cv.set(93, 28, PB.c("asphalt", 1))
    cv.set(92, 29, PB.c("asphalt", 1))
    cv.hline(5, 91, 30, PB.c("asphalt", 1))

    # 2. 3/4 Metallic Silver-White High-Decker Roof (30% depth: y=3..9, x=3..90)
    cv.hline(7, 85, 3, PB.c("coolwhite", 1))          # Far roof cant-rail contour
    cv.hline(5, 87, 4, PB.c("white", 6))              # Sunlit roof crown highlight
    cv.hline(4, 88, 5, PB.c("coolwhite", 5))
    cv.hline(3, 89, 6, PB.c("coolwhite", 4))
    cv.hline(3, 89, 7, PB.c("coolwhite", 3))          # Longitudinal roof rib shade
    cv.hline(3, 90, 8, PB.c("coolwhite", 4))
    cv.hline(3, 90, 9, PB.c("white", 5))              # Near cant-rail specular lip

    # Rear aerodynamic roof spoiler wing + high-mount brake LED (x=3..6, y=3..6)
    cv.rect(3, 3, 5, 5, PB.c("blue", 3))
    cv.set(4, 3, PB.c("blue", 5))
    cv.vline(3, 4, 5, PB.c("red", 5))                 # High-mount LED stop lamp
    cv.set(6, 5, PB.c("coolwhite", 2))

    # 2 Rooftop Emergency Escape Hatches (x=10..15 and x=43..48, y=5..7)
    for hx in (10, 43):
        cv.hline(hx + 1, hx + 6, 7, PB.c("coolwhite", 2))  # Cast roof shadow
        cv.rect(hx, 5, hx + 5, 6, PB.c("coolwhite", 5))
        cv.hline(hx, hx + 5, 5, PB.c("white", 6))
        cv.set(hx, 6, PB.c("steel", 4))
        cv.set(hx + 5, 6, PB.c("steel", 3))
        cv.set(hx + 2, 6, PB.c("steel", 2))                # Latch handle

    # 2 Sculpted Aerodynamic Rooftop HVAC Pods (x=18..39 and x=52..74, y=2..6)
    for px0, px1 in ((18, 39), (52, 74)):
        # Cast roof shadow (+1..2px right-down on roof deck)
        cv.hline(px0 + 2, px1 + 2, 6, PB.c("coolwhite", 1))
        cv.hline(px0 + 3, px1 + 1, 7, PB.c("coolwhite", 2))
        cv.vline(px1 + 1, 4, 6, PB.c("coolwhite", 1))
        # Tapered aerodynamic pod shell
        cv.hline(px0 + 3, px1 - 3, 1, PB.c("coolwhite", 1))
        cv.hline(px0 + 2, px1 - 2, 2, PB.c("white", 6))
        cv.hline(px0 + 1, px1 - 1, 3, PB.c("coolwhite", 5))
        cv.rect(px0, 4, px1, 5, PB.c("coolwhite", 4))
        cv.hline(px0 + 1, px1, 5, PB.c("steel", 5))
        # Tapered front/rear nose bevels
        cv.set(px0, 3, PB.c("coolwhite", 2))
        cv.set(px1, 3, PB.c("steel", 4))
        # Louvered condenser fan grilles (3 bays per pod)
        step = (px1 - px0 - 6) // 3
        for gi in range(3):
            gx = px0 + 3 + gi * (step + 1)
            cv.rect(gx, 3, gx + 3, 4, PB.c("kuro", 1))
            cv.set(gx + 1, 3, PB.c("steel", 4))
            cv.set(gx + 2, 4, PB.c("steel", 2))

    # 3. Curved Aerodynamic Front Nose Brow & LED Destination Header (x=84..92, y=5..10)
    cv.hline(86, 89, 5, PB.c("coolwhite", 4))
    cv.hline(87, 90, 6, PB.c("coolwhite", 3))
    cv.hline(85, 91, 7, PB.c("kuro", 0))
    # Recessed LED route header sign (blue / teal / white cool matrix)
    cv.rect(85, 8, 91, 10, PB.c("kuro", 0))
    cv.set(86, 9, PB.c("blue", 4))
    cv.set(87, 9, PB.c("teal", 5))
    cv.set(88, 9, PB.c("white", 6))
    cv.set(89, 9, PB.c("teal", 4))
    cv.set(90, 9, PB.c("white", 6))

    # 4. Deep Tinted Panoramic Window Band (y=10..17, x=3..85)
    cv.rect(4, 10, 85, 17, PB.c("kuro", 0))
    cv.vline(3, 6, 17, PB.c("blue", 1))  # Rear C-pillar edge

    window_bays = [
        (8, 19, 11),
        (21, 33, 24),
        (35, 47, 38),
        (49, 61, 52),
        (63, 75, 66),
    ]
    for wx0, wx1, gx in window_bays:
        for wy in range(11, 17):
            dy = wy - 11
            for wx in range(wx0, wx1 + 1):
                # Base deep panoramic tint
                col = PB.c("glass", 1 if wy <= 12 else 0)
                if wy == 16:
                    col = PB.c("navy", 0)

                # Gathered pleated curtains at left & right pillar edges
                if wx in (wx0, wx1) and wy <= 15:
                    col = PB.c("kawara", 5 if wy <= 13 else 4)
                elif wx in (wx0 + 1, wx1 - 1) and wy <= 14:
                    col = PB.c("kawara", 3 if (wx + wy) % 2 == 0 else 4)
                # Visible reclining blue seat headrests + white antimacassar tops
                elif wy in (14, 15) and ((wx - wx0 - 3) % 4 in (0, 1)) and (wx0 + 2 <= wx <= wx1 - 2):
                    col = PB.c("coolwhite", 3) if wy == 14 else PB.c("blue", 2)

                # Crisp diagonal sky reflections slicing across outer glass
                rel = (wx - gx) + dy
                if rel in (0, 1):
                    col = PB.c("glass", 6 if (rel == 0 and wy <= 13) else 5)
                elif rel == 2:
                    col = PB.c("glass", 3)
                elif rel == 5:
                    col = PB.c("glass", 4 if wy <= 13 else 3)

                cv.set(wx, wy, col)

    # Electronic side destination display at base of 5th bay (x=69..75, y=15..16)
    cv.rect(69, 15, 75, 16, PB.c("kuro", 0))
    for lx, ccol in ((70, PB.c("teal", 5)), (71, PB.c("white", 6)), (73, PB.c("blue", 4)), (74, PB.c("teal", 4))):
        cv.set(lx, 15, ccol)

    # 5. Raked Aerodynamic Front Windshield & Twin Cantilevered Side Mirrors (x=85..95)
    for wy in range(10, 18):
        dy = wy - 10
        rx = min(93, 90 + (dy + 1) // 2)  # Smooth raked curve x=90 -> 93
        for wx in range(85, rx):
            rel = (wx - 87) + dy
            if rel in (1, 2):
                cv.set(wx, wy, PB.c("glass", 6 if rel == 1 else 5))
            elif wx >= rx - 2:
                cv.set(wx, wy, PB.c("glass", 3))
            else:
                cv.set(wx, wy, PB.c("glass", 2 if wy <= 13 else 1))
        cv.set(rx, wy, PB.c("kuro", 0))

    # Twin cantilevered "rabbit-ear" express coach mirrors (far left peek + near right horn)
    # Far (port) cantilevered mirror peeking ahead of brow (x=90..93, y=6..8)
    cv.hline(90, 92, 6, PB.c("kuro", 1))
    cv.rect(92, 7, 93, 8, PB.c("kuro", 0))
    # Near (starboard) cantilevered mirror arm & housing (x=89..95, y=9..14)
    cv.hline(89, 94, 9, PB.c("kuro", 0))
    cv.set(93, 10, PB.c("steel", 3))
    cv.rect(94, 10, 95, 14, PB.c("kuro", 0))
    cv.vline(94, 11, 13, PB.c("steel", 5))  # Chrome/mirror aerodynamic cap back

    # 6. Brushed-Silver Flanks + Dynamic Diagonal Royal-Blue & Crimson Swooshes (y=18..25)
    for wy in range(18, 26):
        rx = 93 if wy <= 22 else 92
        for wx in range(3, rx + 1):
            # Base metallic brushed-silver vertical cylinder gradient
            if wy == 18:
                col = PB.c("white", 6) if wx < 86 else PB.c("coolwhite", 5)
            elif wy == 19:
                col = PB.c("coolwhite", 4)
            elif wy == 20:
                col = PB.c("steel", 6)
            elif wy == 21:
                col = PB.c("steel", 5)
            elif wy in (22, 23):
                col = PB.c("steel", 4)
            elif wy == 24:
                col = PB.c("steel", 3)
            else:
                col = PB.c("steel", 1)

            # Dynamic diagonal Express Coach Livery Swooshes!
            # Primary rear-rising ribbon + sleek forward speed-lance toward front wheel
            s1 = (wx * 0.20) + (wy - 18) * 1.25
            s2 = ((84 - wx) * 0.22) + (wy - 18) * 1.15
            if 4.6 <= s1 < 7.8:
                # Royal-blue main express ribbon (blue[4] -> blue[2] -> navy[2])
                if wy <= 19 or s1 < 5.4:
                    col = PB.c("blue", 4)
                elif wy <= 22:
                    col = PB.c("blue", 3)
                elif wy <= 24:
                    col = PB.c("blue", 2)
                else:
                    col = PB.c("navy", 1)
            elif 7.8 <= s1 < 8.5:
                # Crisp white pin-stripe separator
                col = PB.c("white", 6) if wy <= 22 else PB.c("coolwhite", 4)
            elif 8.5 <= s1 < 11.0:
                # Crimson express accent swoosh (red[4] -> red[3] -> aka[3] -> aka[2])
                if wy <= 19 or s1 < 9.2:
                    col = PB.c("red", 4)
                elif wy <= 22:
                    col = PB.c("red", 3)
                elif wy <= 24:
                    col = PB.c("aka", 3)
                else:
                    col = PB.c("aka", 2)
            elif 48 <= wx <= 85 and 4.2 <= s2 < 5.8 and wy in (19, 20, 21):
                # Forward royal-blue express speed-lance tapering toward nose
                col = PB.c("blue", 4 if wy == 19 else 3)

            cv.set(wx, wy, col)

    # Soaring rear C-pillar livery fin extending up into window band (x=3..11, y=10..17)
    for wy in range(10, 18):
        fin_w = 5 + (wy - 10) // 2
        for wx in range(3, 3 + fin_w):
            if wx == 3:
                cv.set(wx, wy, PB.c("navy", 1))
            elif wx <= 3 + fin_w - 3:
                cv.set(wx, wy, PB.c("blue", 3 if wy > 12 else 4))
            elif wx == 3 + fin_w - 2:
                cv.set(wx, wy, PB.c("white", 5))
            else:
                cv.set(wx, wy, PB.c("red", 3 if wy <= 14 else 4))

    # 3 Recessed Underfloor Luggage Bay Doors (x=31..41, 42..52, 53..63, y=19..24)
    cv.hline(31, 63, 19, PB.c("steel", 2))  # Upper luggage bay seam
    cv.hline(31, 63, 24, PB.c("steel", 2))  # Lower luggage bay sill
    for bx in (31, 42, 53, 63):
        for wy in range(19, 25):
            # Darken existing painted pixel along vertical recessed panel gap
            r, g, b, _ = cv.px[bx, wy]
            if b > r + 25:
                cv.set(bx, wy, PB.c("navy", 1))
            elif r > b + 25:
                cv.set(bx, wy, PB.c("aka", 1))
            else:
                cv.set(bx, wy, PB.c("steel", 2))
    # Chrome recessed paddle latches on each of the 3 luggage doors
    for lcx in (36, 47, 58):
        cv.rect(lcx - 1, 22, lcx + 1, 23, PB.c("kuro", 1))
        cv.hline(lcx - 1, lcx + 1, 22, PB.c("white", 6))
        cv.set(lcx, 23, PB.c("steel", 5))

    # Front Swing Plug Coach Door ahead of front axle (x=77..83, y=11..25)
    cv.frame(77, 11, 83, 25, PB.c("kuro", 0))
    for wy in range(12, 19):
        for wx in range(78, 83):
            rel = (wx - 79) + (wy - 12)
            if rel in (0, 1):
                cv.set(wx, wy, PB.c("glass", 6 if rel == 0 else 5))
            else:
                cv.set(wx, wy, PB.c("glass", 2 if wy <= 14 else 1))
    # Lower coach door panel, grab rail peek, chrome handle & step-well
    cv.hline(78, 82, 17, PB.c("steel", 6))  # Interior stainless handrail peek
    cv.rect(78, 19, 82, 23, PB.c("coolwhite", 4))
    cv.hline(78, 82, 22, PB.c("blue", 3))
    cv.set(79, 20, PB.c("kuro", 1))         # Door handle recess
    cv.set(80, 20, PB.c("white", 6))
    cv.hline(78, 82, 24, PB.c("kuro", 1))   # Step-well shadow

    # Rear engine louvers (x=6..14, y=20..23), rear LED tail-lamps & front projector headlamps
    for ly in (20, 22):
        cv.hline(7, 14, ly, PB.c("steel", 1))
    cv.vline(3, 18, 21, PB.c("red", 5))
    cv.vline(4, 18, 21, PB.c("aka", 3))
    cv.set(3, 22, PB.c("orange", 4))
    cv.set(3, 23, PB.c("white", 6))
    cv.vline(3, 24, 25, PB.c("kuro", 0))

    # Swept-back projector LED headlamp cluster & front aerodynamic apron (x=88..93, y=19..25)
    cv.hline(88, 92, 20, PB.c("kuro", 1))
    cv.set(88, 20, PB.c("orange", 4))       # Swept corner blinker
    cv.hline(89, 92, 21, PB.c("white", 6))  # DRL & LED projector beam
    cv.set(93, 21, PB.c("glass", 6))
    cv.hline(90, 93, 22, PB.c("glass", 5))
    cv.hline(89, 92, 24, PB.c("kuro", 1))   # Lower air dam grille
    cv.set(91, 24, PB.c("glass", 6))        # Cool fog projector
    cv.vline(93, 18, 24, PB.c("kuro", 0))

    # 4 Side Amber Marker Reflectors (single crisp pixels)
    for mx in (16, 33, 61, 75):
        cv.set(mx, 23, PB.c("orange", 4))

    # 7. Sculpted Wheel Arches + 8px Tires + 5-Spoke Alloy Rims (rear cx=23, front cx=70)
    _draw_coach_alloy_wheel(cv, 23)
    _draw_coach_alloy_wheel(cv, 70)

    return cv


# ===========================================================================
# 2. mc-prop-kr-fishing-boat-r.png (80x32, 5x2, coastal squid/jigging boat)
# ===========================================================================

def gen_fishing_boat_r() -> Canvas:
    cv = Canvas(80, 32)

    # 1. Harbor Water Reflection & Gentle Lap Wake at Base (y=25..30, x=2..78)
    for wy in range(25, 31):
        inset = (wy - 25) * 2
        lx = 3 + inset
        rx = 77 - inset * 2
        for wx in range(lx, rx + 1):
            if wy <= 26:
                col = PB.c("navy", 0) if 8 <= wx <= 67 else PB.c("blue", 2)
            elif wy == 27:
                col = PB.c("blue", 0) if 10 <= wx <= 64 else PB.c("glass", 2)
            elif wy == 28:
                col = PB.c("blue", 1) if (wx + wy) % 3 != 0 else PB.c("teal", 1)
            elif wy == 29:
                col = PB.c("glass", 2) if (wx % 5 != 0) else PB.c("glass", 4)
            else:
                col = PB.c("blue", 2) if (wx % 4 != 0) else PB.c("glass", 3)
            cv.set(wx, wy, col)
    # Crisp white/cyan water-lap foam flecks along waterline & bow ripple
    for fx, fy, fc in (
        (6, 26, PB.c("glass", 5)),
        (15, 26, PB.c("glass", 4)),
        (28, 27, PB.c("glass", 5)),
        (45, 26, PB.c("glass", 4)),
        (64, 26, PB.c("white", 6)),
        (66, 26, PB.c("glass", 6)),
        (69, 25, PB.c("white", 6)),
        (71, 26, PB.c("glass", 5)),
        (74, 26, PB.c("glass", 4)),
        (54, 28, PB.c("glass", 5)),
        (21, 28, PB.c("teal", 3)),
    ):
        cv.set(fx, fy, fc)

    # Helper for curved sheer-line (y of near starboard gunwale across x=5..76)
    def sheer_y(x: int) -> int:
        if x <= 12:
            return 17
        if x <= 42:
            return 18
        if x <= 51:
            return 17
        if x <= 59:
            return 16
        if x <= 66:
            return 15
        if x <= 71:
            return 14
        return 13

    # Raked flaring bow stem right-most x for each y=13..25
    bow_rx = {
        13: 76,
        14: 75,
        15: 74,
        16: 73,
        17: 72,
        18: 71,
        19: 70,
        20: 69,
        21: 68,
        22: 67,
        23: 66,
        24: 65,
        25: 64,
    }

    # 2. 3/4 Inner Working Deck & Far (Port) Royal-Blue Gunwale (visible 3/4 boat width!)
    for wx in range(6, 73):
        sy = sheer_y(wx)
        fy = sy - 4 if wx < 66 else sy - 3
        cv.set(wx, fy, PB.c("blue", 1))
        cv.set(wx, fy + 1, PB.c("blue", 4))  # Far port royal-blue gunwale
        for dy in range(fy + 2, sy):
            # Non-slip marine teal/slate FRP deck floor
            cv.set(wx, dy, PB.c("teal", 2 if (wx + dy) % 4 != 0 else 3))

    # Stainless bow pulpit rail & anchor roller on raised right bow (x=67..77, y=10..13)
    draw_line(cv, 67, 11, 75, 10, PB.c("steel", 5))
    cv.vline(68, 11, 13, PB.c("steel", 4))
    cv.vline(72, 10, 12, PB.c("steel", 4))
    cv.hline(75, 77, 12, PB.c("steel", 6))  # Bow roller bracket
    cv.set(77, 13, PB.c("kuro", 1))

    # 3. Aft Deck Cargo: Coiled Rope & Stacked Blue/Teal Fish Crates (x=7..33, y=12..17)
    # Coiled hawser rope on stern deck (x=8..13, y=14..17)
    cv.rect(8, 15, 13, 17, PB.c("stone", 3))
    cv.hline(9, 12, 14, PB.c("cedar", 5))
    cv.hline(9, 12, 15, PB.c("stone", 5))
    cv.hline(9, 12, 16, PB.c("cedar", 3))
    cv.set(10, 15, PB.c("stone", 1))        # Center hole of rope coil

    # Stacked royal-blue fish crates (x=15..22, y=12..17) with crushed ice peek
    cv.frame(15, 12, 22, 15, PB.c("blue", 1))
    cv.rect(16, 13, 21, 14, PB.c("blue", 4))
    cv.hline(16, 21, 12, PB.c("white", 6))  # Crushed ice in top crate
    cv.set(18, 12, PB.c("glass", 5))
    cv.rect(15, 15, 22, 17, PB.c("blue", 3))
    cv.hline(15, 22, 15, PB.c("blue", 2))
    cv.set(18, 16, PB.c("navy", 1))         # Crate handhold slot

    # Stacked teal fish crates (x=23..30, y=13..17)
    cv.frame(23, 13, 30, 17, PB.c("teal", 1))
    cv.hline(24, 29, 13, PB.c("teal", 5))
    cv.rect(24, 14, 29, 16, PB.c("teal", 3))
    cv.hline(24, 29, 15, PB.c("teal", 2))
    cv.set(26, 14, PB.c("teal", 1))

    # 4. Forward/Midships Wheelhouse Cabin (x=33..56, y=6..17, clear 3/4 roof!)
    # 3/4 Sloped FRP Cabin Roof (x=34..54, y=7..10)
    cv.hline(35, 52, 7, PB.c("coolwhite", 1))
    cv.hline(34, 53, 8, PB.c("white", 6))
    cv.hline(34, 54, 9, PB.c("coolwhite", 5))
    cv.hline(34, 55, 10, PB.c("coolwhite", 4))  # Forward sun-visor brow at x=55
    cv.set(55, 10, PB.c("white", 6))

    # White Marine Radar Dome + Mast Strobe on Cabin Roof (x=40..46, y=4..8)
    cv.hline(41, 46, 8, PB.c("coolwhite", 2))   # Radar cast shadow on roof
    cv.hline(41, 44, 4, PB.c("white", 6))
    cv.rect(40, 5, 45, 6, PB.c("coolwhite", 5))
    cv.set(40, 5, PB.c("white", 6))
    cv.set(45, 6, PB.c("coolwhite", 2))
    cv.hline(41, 44, 7, PB.c("steel", 3))       # Radar pedestal
    # Short VHF whip & cool cyan navigation beacon
    cv.vline(48, 2, 7, PB.c("steel", 4))
    cv.set(48, 2, PB.c("glass", 6))

    # Cabin Bulkhead & Raked Cyan/Blue Windows (y=11..17)
    for wy in range(11, 18):
        rx = 54 + (wy - 11) // 2 if wy <= 14 else 55
        for wx in range(34, rx + 1):
            if wx == 34:
                col = PB.c("coolwhite", 1)
            elif wy <= 14:
                col = PB.c("coolwhite", 4)
            elif wy == 15:
                col = PB.c("white", 6)
            else:
                col = PB.c("coolwhite", 3 if wy == 16 else 2)
            cv.set(wx, wy, col)
        cv.set(rx, wy, PB.c("coolwhite", 1))

    # Side wheelhouse windows (x=36..41 and x=43..49, y=11..14) + raked front windshield (x=51..55)
    cv.rect(36, 11, 49, 14, PB.c("kuro", 1))
    cv.vline(42, 11, 14, PB.c("coolwhite", 4))  # Center pillar
    for wx0, wx1, gx in ((37, 41, 38), (43, 48, 45)):
        for wy in range(11, 14):
            for wx in range(wx0, wx1 + 1):
                rel = (wx - gx) + (wy - 11)
                if rel == 1:
                    cv.set(wx, wy, PB.c("glass", 6))
                elif rel == 2:
                    cv.set(wx, wy, PB.c("glass", 4))
                else:
                    cv.set(wx, wy, PB.c("glass", 2 if wy == 11 else 1))
    # Raked front windshield panes
    for wy in range(11, 15):
        rx = 54 + (wy - 11) // 2
        for wx in range(51, rx):
            cv.set(wx, wy, PB.c("glass", 5 if wx == rx - 1 else 3))

    # Sliding cabin door seam (x=37..40, y=15..17)
    cv.vline(37, 15, 17, PB.c("coolwhite", 1))
    cv.vline(40, 15, 17, PB.c("coolwhite", 1))
    cv.set(39, 16, PB.c("steel", 2))

    # Iconic Red & White Circular Life-Ring (`구명환`) mounted on cabin wall (x=44..48, y=14..18)
    ring_pts = {
        (45, 14): PB.c("red", 4), (46, 14): PB.c("white", 6), (47, 14): PB.c("red", 4),
        (44, 15): PB.c("white", 6),                           (48, 15): PB.c("coolwhite", 4),
        (44, 16): PB.c("red", 3),                             (48, 16): PB.c("aka", 3),
        (44, 17): PB.c("white", 5),                           (48, 17): PB.c("coolwhite", 3),
        (45, 18): PB.c("aka", 2), (46, 18): PB.c("coolwhite", 3), (47, 18): PB.c("aka", 2),
    }
    cv.set(49, 16, PB.c("coolwhite", 1))  # Ring shadow on cabin
    cv.set(49, 17, PB.c("coolwhite", 1))
    for (rxp, ryp), rcol in ring_pts.items():
        cv.set(rxp, ryp, rcol)

    # 5. Curved Sheer-Line Fiberglass Hull (5-tone white/coolwhite + blue gunwale + red/navy boot-top)
    for wy in range(13, 26):
        lx = 4 + (wy - 17) // 3 if wy >= 17 else 68
        rx = bow_rx[wy]
        for wx in range(lx, rx + 1):
            sy = sheer_y(wx)
            if wy < sy:
                continue
            dy = wy - sy
            if wx == lx or wx == rx:
                col = PB.c("navy", 1) if dy == 0 else PB.c("coolwhite", 0)
            elif dy == 0:
                # Royal-blue starboard gunwale trim
                col = PB.c("blue", 4 if wx >= 52 else 3)
            elif dy == 1:
                # Crisp sunlit upper hull flare just beneath gunwale
                col = PB.c("blue", 2) if wx % 12 == 0 else PB.c("white", 6)
            elif wy == 24:
                # Red anti-fouling boot-top stripe
                col = PB.c("red", 4 if wx >= 50 else 3) if wx > lx + 2 else PB.c("aka", 2)
            elif wy == 25:
                # Wet navy waterline
                col = PB.c("navy", 1 if wx >= 45 else 0)
            else:
                # 5-tone curved fiberglass hull shading + molded chine line
                if dy == 2:
                    col = PB.c("coolwhite", 5 if wx >= 54 else 4)
                elif dy == 3:
                    col = PB.c("coolwhite", 2)  # Molded FRP hull chine crease!
                elif dy == 4:
                    col = PB.c("coolwhite", 4 if wx >= 56 else 3)
                elif dy == 5:
                    col = PB.c("coolwhite", 2)
                else:
                    col = PB.c("coolwhite", 1)
            cv.set(wx, wy, col)

    # Blue vessel registration mark on sunlit bow flare (x=61..66, y=17..18)
    for bx in (61, 63, 65, 66):
        cv.set(bx, 17, PB.c("blue", 2))
    cv.set(62, 18, PB.c("blue", 3))
    cv.set(65, 18, PB.c("blue", 2))

    # 2 Automatic Squid-Jigging Rollers (`자동조상기`) perched on gunwale (x=27..29 and x=60..62)
    for jx in (27, 60):
        jy = sheer_y(jx) - 1
        cv.rect(jx, jy - 1, jx + 2, jy, PB.c("blue", 3))
        cv.set(jx + 1, jy - 1, PB.c("steel", 6))
        cv.set(jx + 3, jy, PB.c("steel", 4))  # Outrigger wire guide

    # 6. 3 Black Rubber Fender Tires Hanging Along Hull Side (x=18, 35, 52)
    for fx in (18, 35, 52):
        sy = sheer_y(fx)
        cv.vline(fx, sy, sy + 1, PB.c("steel", 3))  # Lanyard rope to gunwale
        ty = sy + 2
        # Cast shadow on fiberglass hull (+1px right)
        cv.vline(fx + 3, ty + 1, ty + 3, PB.c("coolwhite", 0))
        # 5x5 rounded tire
        for dy in range(5):
            for dx in range(-2, 3):
                if abs(dx) == 2 and dy in (0, 4):
                    continue
                px, py = fx + dx, ty + dy
                if dx == 0 and dy == 2:
                    cv.set(px, py, PB.c("coolwhite", 1))  # Hull peeking through tire center!
                elif dx <= 0 and dy <= 1:
                    cv.set(px, py, PB.c("kuro", 2))
                elif abs(dx) == 2 or dy in (0, 4):
                    cv.set(px, py, PB.c("kuro", 0))
                else:
                    cv.set(px, py, PB.c("kuro", 1))

    # 7. Overhead Steel A-Frame Mast Stringing 6 Squid-Attracting Halogen Bulbs (`집어등`)
    # Aft steel A-frame bipod mast (x=10..15, y=2..17)
    draw_line(cv, 10, 17, 13, 2, PB.c("steel", 4))
    draw_line(cv, 15, 17, 13, 2, PB.c("steel", 2))
    cv.hline(11, 14, 9, PB.c("steel", 3))   # Mast crossbar
    # Forward mast stay rising from wheelhouse roof (x=51..53, y=2..8)
    draw_line(cv, 51, 8, 53, 2, PB.c("steel", 4))
    draw_line(cv, 53, 2, 65, 3, PB.c("steel", 3))  # Forward light boom extension
    # Overhead steel light boom & wire stay (x=13..65, y=2..3)
    draw_line(cv, 13, 2, 53, 2, PB.c("steel", 5))
    draw_line(cv, 14, 3, 64, 3, PB.c("steel", 2))

    # 6 Luminous Cool-White / Cyan Halogen Squid Bulbs (`white[6]` / `glass[6]`) with metal reflector caps
    bulb_xs = (17, 25, 33, 42, 51, 60)
    for idx, bx in enumerate(bulb_xs):
        by = 3 if idx < 5 else 4
        cv.hline(bx - 1, bx + 1, by, PB.c("steel", 1))   # Dark metal lamp shade cap
        cv.set(bx - 1, by + 1, PB.c("glass", 4))         # Outer cyan corona rim
        cv.set(bx, by + 1, PB.c("white", 6))             # Incandescent halogen core
        cv.set(bx + 1, by + 1, PB.c("glass", 6))         # Bright cyan-white bulb
        cv.set(bx, by + 2, PB.c("glass", 5))             # Bottom bulb tip gleam

    return cv


# ===========================================================================
# 3. mc-prop-kr-trawler-l.png (96x32, 6x2, medium steel trawler facing LEFT)
# ===========================================================================

def gen_trawler_l() -> Canvas:
    cv = Canvas(96, 32)

    # 1. Harbor Water Wake & Deep Hull Shadow (y=25..30, x=2..94)
    for wy in range(25, 31):
        inset = (wy - 25) * 2
        lx = 3 + inset * 2
        rx = 94 - inset
        for wx in range(lx, rx + 1):
            if wy <= 26:
                col = PB.c("navy", 0) if 13 <= wx <= 89 else PB.c("glass", 3)
            elif wy == 27:
                col = PB.c("glass", 0) if 15 <= wx <= 87 else PB.c("blue", 2)
            elif wy == 28:
                col = PB.c("blue", 1) if (wx + wy) % 4 != 0 else PB.c("teal", 1)
            elif wy == 29:
                col = PB.c("tile", 1) if (wx % 5 != 0) else PB.c("glass", 3)
            else:
                col = PB.c("blue", 2) if (wx % 4 != 0) else PB.c("glass", 4)
            cv.set(wx, wy, col)
    # Bow forefoot foam & stern wake highlights
    for fx, fy, fc in (
        (8, 25, PB.c("white", 6)),
        (10, 26, PB.c("glass", 6)),
        (12, 26, PB.c("glass", 5)),
        (24, 27, PB.c("glass", 4)),
        (46, 28, PB.c("teal", 3)),
        (72, 27, PB.c("glass", 4)),
        (88, 26, PB.c("white", 6)),
        (90, 26, PB.c("glass", 6)),
        (92, 27, PB.c("glass", 5)),
    ):
        cv.set(fx, fy, fc)

    # Sheer-line profile: high raised forecastle on LEFT (x=3..26), main waist (x=27..92)
    def sheer_y(x: int) -> int:
        if x <= 7:
            return 11
        if x <= 15:
            return 12
        if x <= 23:
            return 13
        if x <= 26:
            return 15  # Forecastle break step-down
        if x <= 84:
            return 17
        return 16      # Slight stern sheer rise

    # Raked flared steel bow stem on LEFT (x_left for y=11..25)
    bow_lx = {
        11: 3,
        12: 4,
        13: 5,
        14: 6,
        15: 7,
        16: 8,
        17: 9,
        18: 10,
        19: 11,
        20: 12,
        21: 12,
        22: 13,
        23: 13,
        24: 14,
        25: 14,
    }

    # 2. 3/4 Forecastle Deck (left) & Aft Working Deck (right) + Far Railings
    # Raised forecastle 3/4 deck (x=5..25, y=9..12)
    for wx in range(5, 25):
        sy = sheer_y(wx)
        fy = sy - 3
        cv.set(wx, fy, PB.c("steel", 5))     # Sunlit far forecastle rail
        for dy in range(fy + 1, sy):
            cv.set(wx, dy, PB.c("tile", 3 if (wx + dy) % 2 == 0 else 2))
    # Anchor windlass capstan on forecastle deck (x=11..15, y=9..11)
    cv.rect(11, 9, 15, 11, PB.c("steel", 2))
    cv.hline(12, 14, 9, PB.c("steel", 6))
    cv.set(11, 10, PB.c("kuro", 1))
    cv.set(15, 10, PB.c("kuro", 1))

    # Aft working deck (x=55..90, y=13..16)
    for wx in range(55, 91):
        sy = sheer_y(wx)
        cv.set(wx, sy - 4, PB.c("steel", 3))  # Far port steel bulwark top
        for dy in range(sy - 3, sy):
            cv.set(wx, dy, PB.c("tile", 2 if (wx + dy) % 3 != 0 else 3))

    # 3. Two-Tier White/Coolwhite & Steel Bridge Superstructure (x=26..55, y=0..16)
    # Funnel exhaust stack aft of bridge (x=50..54, y=4..11)
    cv.rect(50, 5, 54, 11, PB.c("steel", 3))
    cv.vline(50, 5, 11, PB.c("steel", 5))
    cv.vline(54, 5, 11, PB.c("steel", 1))
    cv.hline(50, 54, 7, PB.c("blue", 3))     # Shipping/fishery band on funnel
    cv.hline(50, 54, 8, PB.c("white", 6))
    cv.hline(50, 54, 4, PB.c("kuro", 0))     # Soot-blackened funnel cap

    # Lower Deckhouse Tier (x=27..55, y=11..16)
    cv.hline(27, 54, 11, PB.c("white", 6))   # 3/4 walkway trim ledge
    for wy in range(12, 17):
        for wx in range(27, 55):
            if wx <= 30:
                # Sunlit left-facing front bulkhead
                col = PB.c("white", 6 if wy <= 13 else 5)
            elif wx == 54:
                col = PB.c("steel", 2)
            else:
                col = PB.c("coolwhite", 4 if wy <= 14 else 3)
            cv.set(wx, wy, col)
    # Watertight steel crew door (x=42..45, y=12..16) + 2 portholes + red/white life-ring
    cv.frame(42, 12, 45, 16, PB.c("steel", 2))
    cv.rect(43, 13, 44, 15, PB.c("coolwhite", 3))
    cv.set(43, 13, PB.c("glass", 2))         # Door porthole
    cv.set(44, 14, PB.c("steel", 1))         # Dogged latch
    for px_port in (33, 50):
        cv.rect(px_port, 13, px_port + 1, 14, PB.c("kuro", 1))
        cv.set(px_port, 13, PB.c("glass", 5))
    # Life-ring on bridge deckhouse (x=36..39, y=12..15)
    cv.set(37, 12, PB.c("red", 4))
    cv.set(38, 12, PB.c("white", 6))
    cv.set(36, 13, PB.c("white", 6))
    cv.set(39, 13, PB.c("red", 3))
    cv.set(36, 14, PB.c("red", 4))
    cv.set(39, 14, PB.c("coolwhite", 3))
    cv.set(37, 15, PB.c("coolwhite", 4))
    cv.set(38, 15, PB.c("aka", 2))

    # Upper Wheelhouse Bridge Tier (x=27..48, y=5..10, clear 3/4 roof deck!)
    cv.hline(29, 47, 5, PB.c("coolwhite", 2))
    cv.hline(28, 48, 6, PB.c("white", 6))    # Sunlit 3/4 bridge roof deck
    cv.hline(27, 48, 7, PB.c("coolwhite", 4))
    cv.set(26, 7, PB.c("white", 6))          # Forward-slanted bridge visor brow
    # Forward-raked & side bridge windows (y=8..10)
    cv.rect(27, 8, 47, 10, PB.c("kuro", 1))
    for wx in range(27, 31):
        # Forward-facing wheelhouse windshield catching bright sky glare
        cv.set(wx, 8, PB.c("glass", 6 if wx <= 28 else 5))
        cv.set(wx, 9, PB.c("glass", 5 if wx == 27 else 3))
        cv.set(wx, 10, PB.c("glass", 2))
    for wx0, wx1, gx in ((32, 37, 33), (39, 44, 41)):
        for wy in range(8, 11):
            for wx in range(wx0, wx1 + 1):
                rel = (wx - gx) + (wy - 8)
                cv.set(wx, wy, PB.c("glass", 6 if rel == 1 else (4 if rel == 2 else 1)))
    cv.vline(46, 8, 10, PB.c("coolwhite", 3))
    cv.vline(48, 7, 10, PB.c("steel", 3))

    # Rotating X-Band Radar Bar (x=32..38, y=3..5) & Navigation Mast with Port/Starboard Lights
    cv.vline(35, 4, 5, PB.c("steel", 3))
    cv.hline(32, 38, 3, PB.c("white", 6))
    cv.hline(33, 37, 4, PB.c("coolwhite", 3))

    # Steel lattice navigation mast (x=42..45, y=0..5) + red/green sidelights
    cv.vline(43, 0, 5, PB.c("steel", 5))
    cv.vline(44, 1, 5, PB.c("steel", 2))
    cv.hline(40, 46, 2, PB.c("steel", 4))    # Mast yardarm
    cv.set(40, 2, PB.c("kuro", 0))
    cv.set(40, 1, PB.c("red", 5))            # Port red navigation light!
    cv.set(46, 2, PB.c("kuro", 0))
    cv.set(46, 1, PB.c("green", 4))          # Starboard green navigation light!
    cv.set(43, 0, PB.c("white", 6))          # Masthead white steaming light

    # 4. Aft Deck Gear: Hydraulic Winch, Stacked Blue Fish Boxes & Folded Teal Net
    # Hydraulic trawl winch drum (x=56..62, y=12..16)
    cv.rect(56, 12, 62, 16, PB.c("steel", 2))
    cv.vline(56, 12, 16, PB.c("steel", 5))
    cv.vline(62, 12, 16, PB.c("kuro", 1))
    cv.rect(57, 13, 61, 15, PB.c("ibushi", 4))  # Wound steel wire cable drum
    cv.hline(57, 61, 13, PB.c("steel", 6))
    cv.hline(57, 61, 15, PB.c("ibushi", 2))

    # Stacked royal-blue fish boxes on deck (x=64..73, y=11..16)
    for bx0, bx1, by0 in ((64, 68, 11), (69, 73, 12)):
        cv.frame(bx0, by0, bx1, 16, PB.c("blue", 1))
        cv.hline(bx0 + 1, bx1 - 1, by0, PB.c("white", 6))  # Ice peek
        cv.rect(bx0 + 1, by0 + 1, bx1 - 1, 15, PB.c("blue", 4))
        cv.hline(bx0 + 1, bx1 - 1, by0 + 2, PB.c("blue", 2))
        cv.set(bx0 + 2, by0 + 1, PB.c("blue", 5))

    # Organic Folded Teal Fishing Net Pile (`그물 더미`) on stern deck (x=75..87, y=11..16)
    for wy in range(11, 17):
        half = 3 + (wy - 11)
        nx0 = max(75, 81 - half)
        nx1 = min(87, 81 + half)
        for wx in range(nx0, nx1 + 1):
            n = h2(wx, wy, 71)
            if wy == 11 or wx == nx0:
                col = PB.c("teal", 4 if n < 60 else 5)
            elif (wx + wy) % 2 == 0:
                col = PB.c("teal", 3 if wy <= 14 else 2)
            else:
                col = PB.c("midori", 3 if wy <= 13 else 2)
            cv.set(wx, wy, col)
    # Tiny cork/plastic net floats tucked into mesh
    for fx, fy, fc in ((78, 13, PB.c("red", 4)), (81, 12, PB.c("orange", 4)), (84, 14, PB.c("red", 5)), (79, 15, PB.c("white", 5))):
        cv.set(fx, fy, fc)

    # 5. Diagonal Rigging Cables & Aft Steel A-Frame Trawl Gantry (x=44..91, y=2..16)
    # Rigging stays & trawl warps (drawn before near hull bulwark so hull overlaps cleanly)
    draw_line(cv, 44, 2, 85, 3, PB.c("kawara", 4))   # Overhead mast-to-gantry stay
    draw_line(cv, 60, 12, 85, 4, PB.c("steel", 4))   # Winch-to-gantry warp wire
    draw_line(cv, 44, 3, 22, 11, PB.c("kawara", 4))  # Forward forestay to bow

    # Heavy Steel A-Frame Trawl Gantry leaning aft over stern (x=80..91, y=3..16)
    draw_line(cv, 80, 16, 85, 3, PB.c("steel", 5))   # Sunlit forward gantry leg
    draw_line(cv, 81, 16, 86, 3, PB.c("steel", 2))
    draw_line(cv, 89, 16, 87, 3, PB.c("steel", 4))   # Aft gantry leg
    draw_line(cv, 90, 16, 88, 3, PB.c("steel", 1))
    cv.hline(84, 90, 3, PB.c("white", 5))            # Top gantry crossbeam
    cv.hline(84, 90, 4, PB.c("steel", 3))
    # Hanging steel trawl blocks / pulleys under gantry crossbar
    cv.rect(86, 5, 87, 6, PB.c("kuro", 1))
    cv.set(86, 5, PB.c("orange", 4))

    # 6. Multi-Tone Weathered Navy/Steel Hull + Dark Crimson Anti-Fouling Boot-Top
    for wy in range(11, 26):
        lx = bow_lx[wy]
        rx = 92 - max(0, (wy - 18) // 2)  # Slight raked transom overhang
        for wx in range(lx, rx + 1):
            sy = sheer_y(wx)
            if wy < sy:
                continue
            dy = wy - sy

            if wx == lx:
                # Sunlit raked steel bow stem edge!
                col = PB.c("white", 6) if dy <= 1 else (PB.c("blue", 4) if wy < 23 else PB.c("aka", 4))
            elif wx == rx:
                col = PB.c("navy", 0) if wy < 24 else PB.c("aka", 0)
            elif dy == 0:
                # Crisp white/coolwhite steel bulwark cap rail
                col = PB.c("white", 6) if wx <= 30 else PB.c("coolwhite", 4)
            elif wy == 23 and (wx <= 36 or wx % 2 == 0):
                # Crisp white load-line / boot-top separator
                col = PB.c("coolwhite", 4 if wx <= 45 else 2)
            elif wy in (24, 25):
                # Dark crimson anti-fouling boot-top (`aka[1..3]`)
                if wy == 25:
                    col = PB.c("aka", 1 if wx <= 55 else 0)
                else:
                    col = PB.c("aka", 3 if wx <= 32 else (2 if wx <= 70 else 1))
            else:
                # Multi-tone weathered navy/steel hull (`navy[1..4]`, `steel[2..5]`)
                n = h2(wx, wy, 37)
                if wx <= 24 and dy <= 4:
                    # High flared left bow catching top-left sun!
                    col = PB.c("navy", 4) if n < 60 else PB.c("steel", 4)
                elif dy <= 2:
                    col = PB.c("navy", 3) if n < 70 else PB.c("tile", 3)
                elif dy == 3:
                    # Horizontal welded steel hull strake seam!
                    col = PB.c("navy", 1) if wx % 8 != 0 else PB.c("steel", 3)
                elif dy <= 5:
                    col = PB.c("navy", 2) if n < 65 else PB.c("steel", 2)
                else:
                    col = PB.c("navy", 1)

                # Subtle vertical hull rib frame ticks every 7px
                if wx > 26 and wx % 7 == 0 and 2 <= dy <= 5:
                    col = PB.c("steel", 3 if dy <= 3 else 2)
                # Subtle rust/salt weathering below scuppers
                if wx in (35, 56, 78) and dy in (3, 4):
                    col = PB.c("aka", 2)

            cv.set(wx, wy, col)

    # Freeing port drainage slots along aft bulwark (y=19)
    for spx in (58, 66, 74, 82):
        cv.hline(spx, spx + 2, 19, PB.c("kuro", 0))

    # Port Bow Hawsepipe & Stowed Steel Stockless Anchor (x=9..15, y=13..18)
    cv.rect(10, 14, 13, 16, PB.c("kuro", 0))         # Recessed hawsepipe pocket
    cv.vline(11, 14, 18, PB.c("steel", 6))           # Anchor shank
    cv.hline(9, 13, 17, PB.c("steel", 5))            # Anchor crown & flukes
    cv.set(9, 16, PB.c("white", 6))                  # Sunlit left fluke tip
    cv.set(13, 16, PB.c("steel", 4))
    cv.hline(10, 13, 18, PB.c("navy", 0))            # Anchor cast shadow on bow
    # Crisp white vessel registry mark on forecastle bow (`x=17..23, y=14..15`)
    for mx in (17, 18, 20, 22, 23):
        cv.set(mx, 14, PB.c("white", 6))
    for mx in (17, 20, 21, 23):
        cv.set(mx, 15, PB.c("coolwhite", 4))

    # 4 Cylindrical Black Rubber Side Fenders hanging along main waist (x=31, 46, 62, 76)
    for fx in (31, 46, 62, 76):
        cv.set(fx, 17, PB.c("steel", 4))             # Chain hanger
        cv.vline(fx + 2, 19, 22, PB.c("navy", 0))    # Cast shadow
        for wy in range(18, 23):
            cv.set(fx - 1, wy, PB.c("kuro", 2 if wy <= 20 else 1))
            cv.set(fx, wy, PB.c("kuro", 1 if wy <= 21 else 0))
            cv.set(fx + 1, wy, PB.c("kuro", 0))

    return cv


# ===========================================================================
# 4. mc-prop-kr-lighthouse-red.png (32x64, 2x4, max_bias=32.0)
# ===========================================================================

def gen_lighthouse_red() -> Canvas:
    cv = Canvas(32, 64)

    # 1. Ground & Breakwater Contact Shadow (y=57..62, x=4..30)
    for wy, (lx, rx, cidx) in {
        57: (25, 28, 1),
        58: (5, 29, 1),
        59: (4, 30, 0),
        60: (5, 30, 0),
        61: (6, 29, 0),
        62: (8, 27, 1),
    }.items():
        cv.hline(lx, rx, wy, PB.c("asphalt", cidx))

    # 2. Beveled Octagonal Weathered Concrete & Granite Pedestal (y=48..60, x=4..27)
    # Top beveled 3/4 octagonal collar (y=48..50)
    cv.hline(7, 24, 48, PB.c("kuro", 1))
    for wx in range(6, 26):
        if wx <= 11:
            c49, c50 = PB.c("white", 5), PB.c("coolwhite", 4)
        elif wx <= 19:
            c49, c50 = PB.c("pavement", 5), PB.c("concrete", 4)
        else:
            c49, c50 = PB.c("pavement", 3), PB.c("ibushi", 2)
        cv.set(wx, 49, c49)
        cv.set(wx, 50, c50)
    cv.set(5, 50, PB.c("ibushi", 1))
    cv.set(26, 50, PB.c("kuro", 0))

    # Three visible vertical octagonal granite facets (left x=5..10, front x=11..20, right x=21..26)
    for wy in range(51, 60):
        for wx in range(5, 27):
            n = h2(wx, wy, 19)
            if wx == 5:
                col = PB.c("ibushi", 1)
            elif wx == 26:
                col = PB.c("kuro", 0)
            elif wx <= 10:
                # Sunlit left-front granite facet
                col = PB.c("pavement", 5 if n < 65 else 4)
                if wy in (54, 57) or wx == 10:
                    col = PB.c("pavement", 3)
            elif wx <= 20:
                # Center front granite facet
                col = PB.c("pavement", 4 if n < 55 else 3)
                if wy in (54, 57):
                    col = PB.c("pavement", 2)
            else:
                # Shaded right-front granite facet
                col = PB.c("ibushi", 2 if n < 65 else 1)
                if wy in (54, 57) or wx == 21:
                    col = PB.c("kawara", 1)

            # Lower coastal salt-spray, wet tide-zone & subtle sea-moss weathering (y=57..59)
            if wy >= 57:
                if wy == 59:
                    col = PB.c("tarmac", 1 if wx <= 18 else 0)
                elif n > 78 and wx in (6, 7, 22, 23, 24):
                    col = PB.c("midori", 2 if wx < 12 else 1)  # Sea-moss tuft
                elif n < 18 and wy == 57:
                    col = PB.c("coolwhite", 3)                  # Dried salt-spray fleck
                elif wx >= 20:
                    col = PB.c("kawara", 1)

            cv.set(wx, wy, col)

    # Recessed Steel Maintenance Door (x=13..18, y=51..58) & 3 Granite Entrance Steps (y=58..61)
    cv.frame(13, 51, 18, 58, PB.c("kuro", 1))
    cv.hline(14, 17, 51, PB.c("pavement", 5))        # Stone lintel
    for wy in range(52, 58):
        cv.set(14, wy, PB.c("steel", 4))
        cv.set(15, wy, PB.c("steel", 3))
        cv.set(16, wy, PB.c("steel", 2))
        cv.set(17, wy, PB.c("steel", 1))
    cv.hline(15, 16, 53, PB.c("white", 5))           # Harbor ID plaque on door
    cv.set(17, 55, PB.c("white", 6))                 # Stainless door handle
    # 3 beveled granite stairs stepping forward at y=58..61
    for sy_step, sx0, sx1 in ((58, 12, 19), (59, 11, 20), (60, 11, 20)):
        cv.hline(sx0, sx1, sy_step, PB.c("coolwhite", 3) if sy_step == 58 else PB.c("pavement", 4))
        cv.set(sx0, sy_step, PB.c("ibushi", 2))
        cv.set(sx1, sy_step, PB.c("kuro", 1))
    cv.hline(11, 20, 61, PB.c("ibushi", 1))

    # 3. True 3D Cylindrical Tapered Crimson Tower (y=16..48)
    for wy in range(16, 49):
        # Smooth authentic taper: width 11px at top (x=10..20) -> 17px at base (x=7..23)
        t = (wy - 16) / 32.0
        half_w = 5.2 + t * 2.8
        lx = int(round(15.5 - half_w))
        rx = int(round(15.5 + half_w))
        span = max(1, rx - lx)

        for wx in range(lx, rx + 1):
            u = (wx - lx) / span
            # Curved cylinder ellipse sag (+1px in center columns) for bands & seams!
            sag = 1 if (0.24 <= u <= 0.76) else 0
            eff_y = wy - sag

            is_white_band = 28 <= eff_y <= 31
            is_seam = eff_y in (21, 37, 43)

            if is_white_band:
                # 6-step cylindrical white daymark stripe with reflected right rim!
                if wx == lx:
                    col = PB.c("coolwhite", 1)
                elif wx == rx:
                    col = PB.c("coolwhite", 0)
                elif u < 0.28:
                    col = PB.c("white", 6)          # Specular highlight
                elif u < 0.50:
                    col = PB.c("coolwhite", 5)
                elif u < 0.68:
                    col = PB.c("coolwhite", 3)
                elif u < 0.84:
                    col = PB.c("coolwhite", 1)      # Core shadow
                else:
                    col = PB.c("coolwhite", 2)      # Right-edge reflected sky light!
            else:
                # 6-step crimson cylindrical ramp + reflected rim light!
                if wx == lx:
                    col = PB.c("maple", 1)
                elif wx == rx:
                    col = PB.c("aka", 0)
                elif u < 0.16:
                    col = PB.c("red", 4)
                elif u < 0.30:
                    col = PB.c("pink", 5) if (wy % 3 != 0 and u < 0.23) else PB.c("red", 4)
                elif u < 0.48:
                    col = PB.c("red", 3)
                elif u < 0.65:
                    col = PB.c("aka", 3)
                elif u < 0.82:
                    col = PB.c("aka", 1)            # Deep core shadow
                else:
                    col = PB.c("aka", 2)            # Right-edge reflected harbor light!

                # Horizontal steel plate seams (1-step darker along cylinder)
                if is_seam and lx < wx < rx:
                    if u < 0.35:
                        col = PB.c("red", 2)
                    elif u < 0.68:
                        col = PB.c("aka", 2)
                    else:
                        col = PB.c("aka", 0)

            # Cast overhang shadow directly beneath circular gallery deck (y=16..17)
            if wy == 16 or (wy == 17 and sag == 1):
                col = PB.c("aka", 0) if wx > lx + 1 else PB.c("maple", 1)

            cv.set(wx, wy, col)

    # 2 Recessed Tower Porthole / Casement Windows (y=23..26 and y=39..42, x=14..17)
    for wy0 in (23, 39):
        cv.frame(14, wy0, 17, wy0 + 3, PB.c("aka", 0))
        cv.hline(14, 17, wy0 + 3, PB.c("pink", 4))   # Sunlit curved window sill
        cv.set(15, wy0 + 1, PB.c("glass", 5))        # Sky reflection in glass
        cv.set(16, wy0 + 1, PB.c("glass", 2))
        cv.set(15, wy0 + 2, PB.c("glass", 3))
        cv.set(16, wy0 + 2, PB.c("glass", 1))

    # 4. Cantilevered Circular Steel Gallery Deck & Individual Handrail Posts (y=11..15, x=7..24)
    # Gallery corbel brackets & underside lip (y=15, x=9..22)
    cv.hline(9, 22, 15, PB.c("kuro", 1))
    for bx in (10, 13, 16, 19, 21):
        cv.set(bx, 15, PB.c("steel", 2 if bx < 17 else 1))
    # Circular 3/4 steel gallery deck slab (y=13..14, x=7..24)
    for wx in range(7, 25):
        if wx in (7, 24):
            cv.set(wx, 14, PB.c("steel", 2))
        elif wx <= 13:
            cv.set(wx, 13, PB.c("white", 6))
            cv.set(wx, 14, PB.c("steel", 5))
        elif wx <= 19:
            cv.set(wx, 13, PB.c("coolwhite", 4))
            cv.set(wx, 14, PB.c("steel", 3))
        else:
            cv.set(wx, 13, PB.c("steel", 3))
            cv.set(wx, 14, PB.c("steel", 1))

    # Cylindrical Glass Lantern Room (`등명기실`, y=7..12, x=11..20) drawn BEFORE front railing!
    for wy in range(7, 13):
        for wx in range(11, 21):
            if wx in (11, 20):
                col = PB.c("steel", 3 if wx == 11 else 1)
            elif wx in (14, 17):
                # Storm-pane vertical steel astragals
                col = PB.c("kuro", 2 if wx == 14 else 1)
            else:
                # Curved glass cylinder housing faceted white/cyan Fresnel lens!
                in_lens = (8 <= wy <= 11) and (13 <= wx <= 18)
                if in_lens:
                    if wy in (9, 10) and wx in (15, 16):
                        col = PB.c("white", 6)       # Blazing Fresnel bullseye core
                    elif (wx + wy) % 2 == 0:
                        col = PB.c("glass", 6)       # Cyan prismatic ring
                    else:
                        col = PB.c("teal", 5)
                else:
                    col = PB.c("glass", 4 if wx < 15 else 2)
            cv.set(wx, wy, col)

    # Individual gallery handrail posts & curved top rail wrapping in front (y=11..13, x=7..24)
    for wx in range(7, 25):
        rail_y = 11 if wx in (7, 8, 23, 24) else 11
        rcol = PB.c("white", 5) if wx <= 12 else (PB.c("steel", 5) if wx <= 18 else PB.c("steel", 3))
        cv.set(wx, rail_y, rcol)
    for post_x in (7, 10, 13, 16, 19, 22, 24):
        pcol = PB.c("steel", 5 if post_x <= 13 else (3 if post_x <= 19 else 2))
        cv.vline(post_x, 11, 13, pcol)

    # 5. Domed Crimson Cupola Roof Cap & Lightning Rod (y=0..6)
    # Lightning rod & finial ball (y=0..3)
    cv.set(15, 0, PB.c("white", 6))
    cv.set(15, 1, PB.c("steel", 6))
    cv.set(15, 2, PB.c("steel", 5))
    cv.set(16, 2, PB.c("steel", 2))
    cv.hline(14, 17, 3, PB.c("red", 3))
    cv.set(14, 3, PB.c("pink", 5))

    # Curved 3D crimson dome (y=4..6)
    dome_spans = {4: (12, 19), 5: (11, 20), 6: (10, 21)}
    for wy, (lx, rx) in dome_spans.items():
        for wx in range(lx, rx + 1):
            u = (wx - lx) / (rx - lx)
            if wy == 6:
                col = PB.c("aka", 0 if u > 0.5 else 1)  # Dark overhanging eaves rim
            elif u < 0.22:
                col = PB.c("red", 4)
            elif u < 0.38:
                col = PB.c("pink", 5) if wy == 4 else PB.c("red", 4)
            elif u < 0.62:
                col = PB.c("red", 3)
            elif u < 0.82:
                col = PB.c("aka", 2)
            else:
                col = PB.c("aka", 1)
            cv.set(wx, wy, col)

    return cv


# ===========================================================================
# 5. mc-prop-kr-tetrapod-pair.png (48x32, 3x2, interlocking concrete tetrapods)
# ===========================================================================

def _eval_frustum(
    px: float,
    py: float,
    pz: float,
    ax: float,
    ay: float,
    az: float,
    bx: float,
    by: float,
    bz: float,
    r0: float,
    r1: float,
) -> tuple[float, float, float, float, bool]:
    """Signed distance & surface normal to a 3D truncated cone (frustum) from A(r0) to B(r1).

    Returns `(sdf, nx, ny, nz, is_endcap)`.
    """
    vx, vy, vz = bx - ax, by - ay, bz - az
    seg_len2 = vx * vx + vy * vy + vz * vz
    seg_len = math.sqrt(seg_len2)
    ux, uy, uz = vx / seg_len, vy / seg_len, vz / seg_len

    wx, wy, wz = px - ax, py - ay, pz - az
    proj = wx * ux + wy * uy + wz * uz
    t = max(0.0, min(1.0, proj / seg_len))
    cx, cy, cz = ax + ux * (t * seg_len), ay + uy * (t * seg_len), az + uz * (t * seg_len)
    rx, ry, rz = px - cx, py - cy, pz - cz
    rad_dist = math.sqrt(rx * rx + ry * ry + rz * rz)
    r_at = r0 + (r1 - r0) * t

    # Radial unit vector
    if rad_dist > 1e-5:
        erx, ery, erz = rx / rad_dist, ry / rad_dist, rz / rad_dist
    else:
        erx, ery, erz = 0.0, 0.0, 1.0

    # Side-wall distance & cone-slope normal
    slope = (r0 - r1) / seg_len
    inv_n = 1.0 / math.sqrt(1.0 + slope * slope)
    side_d = (rad_dist - r_at) * inv_n
    snx = (erx + slope * ux) * inv_n
    sny = (ery + slope * uy) * inv_n
    snz = (erz + slope * uz) * inv_n

    # Cap at B (flat truncated end of tetrapod leg!) and spherical hub at A
    cap_b = proj - seg_len
    cap_a = -proj - r0 * 0.45

    sdf = max(side_d, cap_b, cap_a)
    if cap_b >= side_d - 0.55 and rad_dist <= r1 + 0.4:
        # Blend outer rim bevel smoothly near rad_dist ~ r1
        if rad_dist > r1 - 0.85:
            nx = ux * 0.65 + erx * 0.35
            ny = uy * 0.65 + ery * 0.35
            nz = uz * 0.65 + erz * 0.35
        else:
            nx, ny, nz = ux, uy, uz
        nm = math.sqrt(nx * nx + ny * ny + nz * nz)
        return sdf, nx / nm, ny / nm, nz / nm, True

    return sdf, snx, sny, snz, False


def _render_tetrapod_3d(
    cv: Canvas,
    cx: float,
    cy: float,
    scale: float,
    yaw_deg: float,
    shade_bias: int,
    salt: int,
) -> set[tuple[int, int]]:
    """Ray-march a true 4-legged 3D concrete tetrapod in orthographic 3/4 projection."""
    # Camera basis: X = right, Y = into screen (away), Z = world up.
    # 3/4 top-down camera looks along (0, +cos(32°), -sin(32°)):
    pitch = math.radians(33.0)
    cp, sp = math.cos(pitch), math.sin(pitch)
    # Screen mapping: sx = cx + X, sy = cy - Z*cp - Y*sp; depth along view ray `s`:
    # Y = -sy_rel*sp + s*cp, Z = -sy_rel*cp - s*sp (smaller `s` = closer to viewer!)
    yaw = math.radians(yaw_deg)
    cyw, syw = math.cos(yaw), math.sin(yaw)

    def rot_z(vx: float, vy: float, vz: float) -> tuple[float, float, float]:
        return (vx * cyw - vy * syw) * scale, (vx * syw + vy * cyw) * scale, vz * scale

    # Canonical 4 tetrahedral legs (top vertical, front-left, front-right, rear shoulder)
    raw_legs = [
        # (bx, by, bz, r0_hub, r1_tip)
        (-0.3, -0.4, 9.8, 4.35, 2.85),   # 0: Top-vertical truncated cone (elliptical flat top!)
        (-8.8, -5.4, -5.5, 4.35, 2.85),  # 1: Front-left angled leg planted on breakwater
        (8.6, -5.2, -5.5, 4.35, 2.85),   # 2: Front-right angled leg planted on breakwater
        (2.0, 8.8, -3.8, 4.20, 2.75),    # 3: Rear shoulder cone peeking behind hub
    ]
    legs = [(rot_z(bx, by, bz), r0 * scale, r1 * scale) for (bx, by, bz, r0, r1) in raw_legs]

    # Top-left-front sun direction in world space (X=-left, Y=-front, Z=+up)
    lx, ly, lz = -0.58, -0.40, 0.71
    lm = math.sqrt(lx * lx + ly * ly + lz * lz)
    lx, ly, lz = lx / lm, ly / lm, lz / lm

    painted: dict[tuple[int, int], tuple[int, float]] = {}

    for py_scr in range(1, cv.h - 2):
        for px_scr in range(1, cv.w - 1):
            x_w = px_scr - cx
            y_rel = py_scr - cy
            if abs(x_w) > 15.5 * scale or abs(y_rel) > 15.0 * scale:
                continue

            # March along orthographic view ray s in [-16..+16]
            hit_s: float | None = None
            best_leg = 0
            best_n = (0.0, 0.0, 1.0)
            best_cap = False
            best_p = (0.0, 0.0, 0.0)
            best_seam_hub = False

            s = -15.5 * scale
            step = 0.42
            while s <= 15.5 * scale:
                y_w = -y_rel * sp + s * cp
                z_w = -y_rel * cp - s * sp

                min_d = 999.0
                cur_n = (0.0, 0.0, 1.0)
                cur_cap = False
                cur_leg = 0
                second_d = 999.0

                for li, ((bx, by, bz), r0, r1) in enumerate(legs):
                    d, nx, ny, nz, is_cap = _eval_frustum(x_w, y_w, z_w, 0.0, 0.0, 0.0, bx, by, bz, r0, r1)
                    if d < min_d:
                        second_d = min_d
                        min_d = d
                        cur_n = (nx, ny, nz)
                        cur_cap = is_cap
                        cur_leg = li
                    elif d < second_d:
                        second_d = d

                # Smooth concrete fillet at central tetrahedral hub!
                hub_crease = False
                if second_d < 2.1:
                    h_k = max(0.0, 2.1 - abs(min_d - second_d)) / 2.1
                    min_d -= 0.38 * h_k * h_k
                    if abs(min_d - second_d) < 0.55:
                        hub_crease = True

                if min_d <= 0.0:
                    hit_s = s
                    best_leg = cur_leg
                    best_n = cur_n
                    best_cap = cur_cap
                    best_p = (x_w, y_w, z_w)
                    best_seam_hub = hub_crease
                    break

                s += max(step, min_d * 0.68)

            if hit_s is None:
                continue

            nx, ny, nz = best_n
            ndotl = nx * lx + ny * ly + nz * lz
            xw, yw, zw = best_p
            n_hash = h2(px_scr, py_scr, salt)

            # Concrete cylindrical lighting value (balanced so white[6] is specular only!)
            lit = (ndotl + 0.46) / 1.52
            if best_cap and best_leg == 0:
                lit += 0.24  # Sun-catching flat elliptical top collar!
            elif best_cap:
                lit -= 0.06  # Angled front/side truncated circular end-faces!
            elif best_leg == 3:
                lit -= 0.16  # Atmospheric depth on rear shoulder cone

            if best_seam_hub:
                lit -= 0.14  # Ambient occlusion in central tetrahedral crotch!

            # Cast concrete steel-mold formwork seam line along each leg
            seam_v = abs(xw * 0.46 + zw * 0.84) if best_leg in (1, 2) else abs(xw + 0.3 * scale)
            is_seam = (not best_cap) and (0.28 <= seam_v <= 0.72) and (best_leg in (0, 1, 2))
            if is_seam:
                lit -= 0.12

            # Fine concrete surface pitting
            if n_hash < 15:
                lit -= 0.06
            elif n_hash > 86:
                lit += 0.05

            lit -= shade_bias * 0.07

            # Coastal tide-zone darkening & sea-moss/barnacle weathering near base (py_scr >= 22)
            in_tide = (zw < -3.6 * scale) or (py_scr >= 22)
            if in_tide:
                if py_scr >= 23 and (20 <= n_hash <= 48):
                    col = PB.c("midori", 3 if lit > 0.56 else (2 if lit > 0.34 else 1))
                elif py_scr >= 23 and n_hash > 85:
                    col = PB.c("coolwhite", 4 if lit > 0.45 else 2)  # Pale barnacle speck
                elif lit > 0.54:
                    col = PB.c("kawara", 4)
                elif lit > 0.38:
                    col = PB.c("kawara", 3)
                elif lit > 0.24:
                    col = PB.c("kawara", 2)
                else:
                    col = PB.c("tarmac", 1 if lit > 0.14 else 0)
            else:
                # Curved concrete cylindrical ramp:
                # white[6]/coolwhite[5] -> coolwhite[4] -> coolwhite[3] -> steel[5] -> steel[4] -> steel[3] -> steel[2] -> ibushi[1]
                if lit >= 0.88:
                    col = PB.c("white", 6)
                elif lit >= 0.75:
                    col = PB.c("coolwhite", 5)
                elif lit >= 0.63:
                    col = PB.c("coolwhite", 4)
                elif lit >= 0.51:
                    col = PB.c("coolwhite", 3)
                elif lit >= 0.41:
                    col = PB.c("ibushi", 5) if n_hash % 3 == 0 else PB.c("steel", 5)
                elif lit >= 0.31:
                    col = PB.c("steel", 4) if n_hash % 4 != 0 else PB.c("ibushi", 4)
                elif lit >= 0.21:
                    col = PB.c("steel", 3) if n_hash % 3 != 0 else PB.c("ibushi", 3)
                elif lit >= 0.13:
                    col = PB.c("steel", 2)
                else:
                    col = PB.c("ibushi", 1)

            # Center lifting-eye dimple & elliptical bevel on top-vertical frustum cap
            if best_cap and best_leg == 0:
                bx0, by0, bz0 = legs[0][0]
                tip_d = math.sqrt((xw - bx0) ** 2 + (yw - by0) ** 2 + (zw - bz0) ** 2)
                if tip_d < 0.95:
                    col = PB.c("steel", 3)
                elif tip_d > legs[0][2] - 0.75:
                    col = PB.c("white", 6) if xw <= bx0 else PB.c("coolwhite", 3)

            cv.set(px_scr, py_scr, col)
            painted[(px_scr, py_scr)] = (best_leg, lit)

    # Crisp material-colored concrete contour around entire silhouette & leg overlaps!
    # Sunlit top/left edges get cool concrete contour (`coolwhite[0]`/`steel[3]`),
    # shaded right/bottom edges get deep `ibushi[0]`/`kuro[1]` (zero #000000!).
    for (px_scr, py_scr), (leg_id, lit) in list(painted.items()):
        is_border = False
        is_bottom_or_right = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nb = (px_scr + dx, py_scr + dy)
            if nb not in painted:
                is_border = True
                if dx > 0 or dy > 0:
                    is_bottom_or_right = True
        if is_border:
            if py_scr >= 23:
                cv.set(px_scr, py_scr, PB.c("kuro", 0) if is_bottom_or_right else PB.c("tarmac", 1))
            elif is_bottom_or_right or lit < 0.42:
                cv.set(px_scr, py_scr, PB.c("ibushi", 0 if lit < 0.28 else 1))
            else:
                cv.set(px_scr, py_scr, PB.c("coolwhite", 1 if lit > 0.72 else 0))
        else:
            # Subtle internal leg-overlap crease where front leg crosses hub/rear leg
            right_nb = painted.get((px_scr + 1, py_scr))
            down_nb = painted.get((px_scr, py_scr + 1))
            if right_nb and right_nb[0] != leg_id and leg_id in (0, 1, 2) and right_nb[0] == 3:
                cv.set(px_scr, py_scr, PB.c("steel", 2))
            elif down_nb and down_nb[0] != leg_id and leg_id == 0:
                cv.set(px_scr + 0, py_scr, PB.c("steel", 3 if lit > 0.5 else 2))

    return set(painted.keys())


def gen_tetrapod_pair() -> Canvas:
    cv = Canvas(48, 32)

    # 1. Wet Breakwater Base & Tide-Pool Contact Shadow (y=20..30, x=2..46)
    for wy in range(20, 31):
        for wx in range(2, 46):
            dx_l = (wx - 16.5) / 14.5
            dy_l = (wy - 26.2) / 4.2
            dx_r = (wx - 30.5) / 14.0
            dy_r = (wy - 25.0) / 4.6
            d = min(dx_l * dx_l + dy_l * dy_l, dx_r * dx_r + dy_r * dy_r)
            if d <= 1.05:
                if d < 0.58:
                    col = PB.c("asphalt", 0)
                elif d < 0.84:
                    col = PB.c("tarmac", 0) if (wx + wy) % 2 == 0 else PB.c("kawara", 0)
                else:
                    col = PB.c("asphalt", 1)
                cv.set(wx, wy, col)

    # Subtle harbor tide-pool glints tucked in the breakwater crevice
    for gx, gy, gcol in (
        (22, 28, PB.c("glass", 3)),
        (23, 28, PB.c("glass", 5)),
        (24, 29, PB.c("blue", 2)),
        (8, 28, PB.c("kawara", 2)),
        (40, 27, PB.c("glass", 3)),
    ):
        cv.set(gx, gy, gcol)

    # 2. Rear-Right Interlocking Tetrapod (Pod B: nestled tightly so its left cone interlocks!)
    pod_b = _render_tetrapod_3d(cv, cx=29.5, cy=16.0, scale=0.96, yaw_deg=24.0, shade_bias=1, salt=53)

    # 3. Foreground-Left Hero Tetrapod (Pod A: overlaps & interlocks with Pod B!)
    pod_a = _render_tetrapod_3d(cv, cx=16.2, cy=16.6, scale=1.02, yaw_deg=-12.0, shade_bias=0, salt=17)

    # Cast contact/interlock shadow from Pod A onto Pod B where their cones cross
    for (ax, ay) in pod_a:
        for ox, oy in ((ax + 1, ay), (ax + 2, ay + 1), (ax + 1, ay + 1)):
            if (ox, oy) in pod_b and (ox, oy) not in pod_a:
                cv.set(ox, oy, PB.c("ibushi", 1 if ox == ax + 2 else 0))

    return cv


# ===========================================================================
# 6. mc-prop-kr-mooring-bitt.png (32x16, 2x1, cast-iron twin mooring bitt)
# ===========================================================================

def gen_mooring_bitt() -> Canvas:
    cv = Canvas(32, 16)

    # 1. Ground Contact Shadow on Quay Apron (y=12..15, x=2..30)
    cv.hline(3, 27, 13, PB.c("asphalt", 1))
    cv.hline(3, 29, 14, PB.c("asphalt", 0))
    cv.hline(5, 28, 15, PB.c("asphalt", 1))
    cv.set(30, 14, PB.c("asphalt", 1))

    # 2. Beveled Granite Quay Curb Block (`화강석 연석 블록`, x=2..25, y=8..13)
    cv.hline(4, 24, 8, PB.c("ibushi", 2))             # Far stone edge
    cv.hline(3, 24, 9, PB.c("coolwhite", 4))          # Sunlit 3/4 granite top bevel
    for wx in range(3, 25):
        n = h2(wx, 10, 11)
        cv.set(wx, 10, PB.c("pavement", 5 if n < 45 else 4))
        cv.set(wx, 11, PB.c("pavement", 4 if wx < 18 else 3))
        # Front vertical granite curb face (y=12..13) with damp salt base
        cv.set(wx, 12, PB.c("pavement", 3 if wx < 14 else 2))
        cv.set(wx, 13, PB.c("ibushi", 1) if wx % 5 != 0 else PB.c("kawara", 1))
    # Masonry block joint seam & outer dark stone contour
    cv.vline(14, 11, 13, PB.c("ibushi", 2))
    cv.vline(2, 9, 13, PB.c("ibushi", 1))
    cv.vline(25, 9, 13, PB.c("kuro", 0))

    # 3. Sculpted Dark Steel/Cast-Iron Baseplate + 4 Corner Anchor Bolts (x=5..22, y=7..10)
    cv.hline(6, 21, 7, PB.c("steel", 4))              # Sunlit top-left bevel
    cv.rect(5, 8, 22, 9, PB.c("steel", 2))
    cv.hline(6, 21, 8, PB.c("ibushi", 3))
    cv.hline(5, 22, 10, PB.c("kuro", 0))              # Cast-iron bedplate front lip
    cv.set(5, 8, PB.c("steel", 4))
    cv.set(22, 9, PB.c("steel", 1))
    # 4 Corner Hex Anchor Bolts (specular bolt heads + dark washer shadows)
    for bx, by in ((6, 8), (21, 8), (6, 9), (21, 9)):
        if by == 8:
            cv.set(bx, by, PB.c("white", 5) if bx == 6 else PB.c("steel", 6))
        else:
            cv.set(bx, by, PB.c("steel", 1))
    for bx, by in ((7, 7), (20, 7)):
        cv.set(bx, by, PB.c("steel", 5))

    # 4. Twin Cylindrical Cast-Iron Horn Posts + Flared Mushroom Caps (left cx=9, right cx=18)
    for pcx in (9, 18):
        # Post cast shadow on steel baseplate
        cv.hline(pcx + 1, pcx + 3, 9, PB.c("kuro", 0))

        # Cylindrical post shaft (x=pcx-2..pcx+2, y=3..8)
        for wy in range(3, 9):
            cv.set(pcx - 2, wy, PB.c("steel", 1))
            cv.set(pcx - 1, wy, PB.c("steel", 5))     # Vertical specular stripe
            cv.set(pcx, wy, PB.c("ibushi", 3))        # Mid cast-iron body
            cv.set(pcx + 1, wy, PB.c("ibushi", 1))    # Core shadow
            cv.set(pcx + 2, wy, PB.c("steel", 2))     # Right reflected rim

        # Side mooring horn ears (`계선주 뿔`, protruding 1px at y=4..5)
        horn_x = pcx - 3 if pcx == 9 else pcx + 3
        cv.set(horn_x, 4, PB.c("steel", 5 if pcx == 9 else 4))
        cv.set(horn_x, 5, PB.c("kuro", 1))

        # Flared Mushroom Cap (width 5 at y=1, width 7 at y=2..3) with specular rim!
        cv.hline(pcx - 2, pcx + 2, 1, PB.c("steel", 4))
        cv.set(pcx - 1, 1, PB.c("white", 6))          # Bright sun-kissed dome crown!
        cv.set(pcx, 1, PB.c("coolwhite", 5))
        cv.set(pcx + 2, 1, PB.c("ibushi", 2))

        cv.set(pcx - 3, 2, PB.c("steel", 4))
        cv.set(pcx - 2, 2, PB.c("white", 6))          # Specular mushroom rim highlight
        cv.set(pcx - 1, 2, PB.c("steel", 6))
        cv.set(pcx, 2, PB.c("steel", 4))
        cv.set(pcx + 1, 2, PB.c("ibushi", 2))
        cv.set(pcx + 2, 2, PB.c("steel", 2))
        cv.set(pcx + 3, 2, PB.c("kuro", 1))

        # Dark mushroom overhang lip at y=3
        cv.set(pcx - 3, 3, PB.c("kuro", 1))
        cv.hline(pcx - 2, pcx + 2, 3, PB.c("kuro", 0))
        cv.set(pcx - 1, 3, PB.c("steel", 2))
        cv.set(pcx + 3, 3, PB.c("kuro", 0))

    # 5. Thick Braided Blue/Teal Marine Hawser Rope in Diagonal Figure-8 Turns + Trailing Tail
    figure8_pixels = [
        # Upper-left wrap around left post (x=6..11, y=5..7)
        (6, 6, PB.c("teal", 3)), (7, 5, PB.c("blue", 5)), (8, 5, PB.c("teal", 4)),
        (9, 5, PB.c("blue", 4)), (10, 6, PB.c("blue", 3)), (11, 6, PB.c("teal", 3)),
        (7, 6, PB.c("blue", 3)), (8, 6, PB.c("blue", 4)), (9, 6, PB.c("teal", 3)),
        (7, 7, PB.c("navy", 1)), (8, 7, PB.c("blue", 2)), (9, 7, PB.c("navy", 1)),
        (10, 7, PB.c("blue", 2)),
        # Diagonal X-crossing in clear 4px center gap (x=11..16, y=4..7)
        (11, 5, PB.c("blue", 5)), (12, 5, PB.c("teal", 4)), (13, 6, PB.c("white", 5)),
        (14, 6, PB.c("blue", 4)), (15, 7, PB.c("teal", 3)),
        (12, 7, PB.c("blue", 3)), (13, 7, PB.c("navy", 1)), (14, 5, PB.c("blue", 5)),
        (15, 5, PB.c("teal", 4)),
        # Diagonal figure-8 wrap across right post (x=16..21, y=4..7)
        (16, 4, PB.c("blue", 5)), (17, 4, PB.c("teal", 4)), (18, 5, PB.c("blue", 4)),
        (19, 5, PB.c("teal", 3)), (20, 5, PB.c("blue", 3)), (21, 6, PB.c("teal", 3)),
        (16, 6, PB.c("teal", 4)), (17, 6, PB.c("blue", 4)), (18, 6, PB.c("blue", 3)),
        (19, 6, PB.c("blue", 2)), (20, 6, PB.c("navy", 1)),
        (16, 7, PB.c("navy", 1)), (17, 7, PB.c("blue", 2)), (18, 7, PB.c("teal", 2)),
        (19, 7, PB.c("blue", 3)), (20, 7, PB.c("navy", 1)),
        # Trailing hawser tail draping off right post over granite curb onto deck (x=21..30, y=8..13)
        (21, 8, PB.c("blue", 4)), (22, 8, PB.c("teal", 3)),
        (21, 9, PB.c("navy", 1)), (22, 9, PB.c("blue", 4)), (23, 9, PB.c("teal", 4)),
        (23, 10, PB.c("blue", 2)), (24, 10, PB.c("blue", 5)), (25, 11, PB.c("teal", 3)),
        (24, 11, PB.c("navy", 1)), (25, 12, PB.c("blue", 3)), (26, 12, PB.c("blue", 4)),
        (27, 13, PB.c("teal", 3)), (28, 13, PB.c("blue", 4)), (29, 13, PB.c("teal", 2)),
        (30, 13, PB.c("blue", 2)), (26, 13, PB.c("navy", 1)),
    ]
    for rx, ry, rcol in figure8_pixels:
        cv.set(rx, ry, rcol)

    return cv


# ===========================================================================
# Main Entry — Generate & Verify All 6 Sprites
# ===========================================================================

def main() -> None:
    jobs = [
        ("mc-prop-kr-intercity-bus-r.png", gen_intercity_bus_r, "bus-side", 0.0, 34),
        ("mc-prop-kr-fishing-boat-r.png", gen_fishing_boat_r, None, 0.0, 32),
        ("mc-prop-kr-trawler-l.png", gen_trawler_l, None, 0.0, 34),
        ("mc-prop-kr-lighthouse-red.png", gen_lighthouse_red, None, 32.0, 26),
        ("mc-prop-kr-tetrapod-pair.png", gen_tetrapod_pair, None, 0.0, 22),
        ("mc-prop-kr-mooring-bitt.png", gen_mooring_bitt, None, 0.0, 18),
    ]

    for filename, fn, uclass, max_bias, min_colors in jobs:
        cv = fn()
        bias, wy_pct = color_temp_stats(cv.img)
        rep = save_and_verify(cv.img, filename, urban_class=uclass, max_bias=max_bias)
        if rep.unique_colors < min_colors:
            raise AssertionError(
                f"{filename} unique_colors={rep.unique_colors} below target >= {min_colors}"
            )
        if wy_pct > 2.5:
            raise AssertionError(
                f"{filename} warmY={wy_pct:.2f}% exceeds strict <= 2.5% guard"
            )
        print(f"       sha256={rep.pixel_sha256}")


if __name__ == "__main__":
    main()
