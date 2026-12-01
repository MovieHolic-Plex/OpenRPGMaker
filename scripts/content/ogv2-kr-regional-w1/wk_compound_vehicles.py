#!/usr/bin/env python3
"""Wave 1 Korean Regional Cities — Worker K: Bus Terminal, Academy & Emergency Vehicles (9 sprites).

Pure 1-pass pixel-sculpted generator locked to `fable-city.json` (`pv=0`, `av=0`,
`pure_black=0`, `warmY <= 2.5..3.0%`), matching the 3/4 top-down proportions,
`y=26..30` 2-step `asphalt` shadow baseline, wheel arches, multi-spoke rims, and
foreshortened roof/hood planes of Wave 1 Korean vehicles.

Outputs (9 pieces -> `tiledata/modern-city/ogv2-kr-regional-w1/pieces/`):
  1. `mc-prop-kr-express-bus-l.png`    (96x32, 6x2, urban_class="bus-side", >= 30 colors)
  2. `mc-prop-kr-city-bus-blue-r.png`  (80x32, 5x2, urban_class="truck-side", >= 28 colors)
  3. `mc-prop-kr-bus-nose-a.png`       (48x48, 3x3, urban_class=None, >= 28 colors)
  4. `mc-prop-kr-bus-nose-b.png`       (48x48, 3x3, urban_class=None, >= 28 colors)
  5. `mc-prop-kr-edu-car-r.png`        (64x32, 4x2, urban_class="car-side", >= 28 colors, warmY <= 2.5%)
  6. `mc-prop-kr-edu-car-nose.png`     (32x48, 2x3, urban_class="car-nose", >= 26 colors, warmY <= 2.5%)
  7. `mc-prop-kr-firetruck-r.png`      (96x32, 6x2, urban_class="bus-side", max_bias=42.0, >= 30 colors, warmY <= 2.5%)
  8. `mc-prop-kr-ambulance-119-l.png`  (80x32, 5x2, urban_class="truck-side", >= 28 colors)
  9. `mc-prop-kr-patrol-car-r.png`     (64x32, 4x2, urban_class="car-side", >= 28 colors)
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from common import Canvas, PB, RGBA, SpriteReport, color_temp_stats, save_and_verify  # noqa: E402


# ===========================================================================
# Shared Primitives: Shadows, Wheels, Glass & Plates
# ===========================================================================

def draw_ground_shadow_side(cv: Canvas, x0: int, x1: int) -> None:
    """Two-step opaque asphalt ground contact shadow at y=26..30 (+1px bottom-right)."""
    cv.hline(x0 + 2, x1 - 1, 26, PB.c("asphalt", 1))
    cv.rect(x0 + 1, 27, x1, 29, PB.c("asphalt", 0))
    cv.set(x0, 28, PB.c("asphalt", 1))
    cv.set(x1 + 1, 27, PB.c("asphalt", 1))
    cv.set(x1 + 1, 28, PB.c("asphalt", 1))
    cv.set(x1, 29, PB.c("asphalt", 1))
    cv.hline(x0 + 2, x1 - 1, 30, PB.c("asphalt", 1))


def draw_nose_shadow_2step(cv: Canvas, x_left: int, x_right_body: int, y_top_shadow: int, y_bottom_tire: int) -> None:
    """Canonical 2-step opaque `asphalt` right & ground cast shadow for 3/4 nose vehicles."""
    sx0 = x_right_body + 1
    sx1 = x_right_body + 2
    for y in range(y_top_shadow, y_bottom_tire + 1):
        cv.set(sx0, y, PB.c("asphalt", 0))
        if y >= y_top_shadow + 2:
            cv.set(sx1, y, PB.c("asphalt", 1))
    cv.hline(x_left + 2, sx0, y_bottom_tire, PB.c("asphalt", 0))
    cv.hline(x_left + 3, sx1, y_bottom_tire + 1, PB.c("asphalt", 1))


def draw_wheel_8px(
    cv: Canvas,
    cx: int,
    *,
    style: str = "coach",
    arch_col_top: RGBA | None = None,
    arch_col_side: RGBA | None = None,
) -> None:
    """Sculpted flared wheel arch + 8x8 tire (y=22..29) + 4x4 rim."""
    top_c = arch_col_top if arch_col_top is not None else PB.c("steel", 5)
    side_c = arch_col_side if arch_col_side is not None else PB.c("steel", 3)
    cv.hline(cx - 3, cx + 4, 20, top_c)
    cv.set(cx - 4, 21, top_c)
    cv.set(cx + 5, 21, side_c)
    cv.hline(cx - 3, cx + 4, 21, PB.c("kuro", 0))
    for wy in range(22, 26):
        cv.set(cx - 5, wy, side_c if wy <= 23 else PB.c("kuro", 1))
        cv.set(cx - 4, wy, PB.c("kuro", 0))
        cv.set(cx + 5, wy, PB.c("kuro", 0))
        cv.set(cx + 6, wy, PB.c("asphalt", 0) if wy >= 24 else side_c)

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
            elif wy == 24 and wx == lx + 1:
                cv.set(wx, wy, PB.c("kuro", 2))
            elif wy >= 28 or wx == lx or wx == rx:
                cv.set(wx, wy, PB.c("kuro", 0))
            else:
                cv.set(wx, wy, PB.c("kuro", 1))

    if style == "transit":
        # Multi-spoke 10-lug brushed transit bus hub
        rim = [
            (PB.c("steel", 5), PB.c("white", 5), PB.c("steel", 6), PB.c("steel", 3)),
            (PB.c("white", 5), PB.c("blue", 2), PB.c("steel", 4), PB.c("steel", 5)),
            (PB.c("steel", 6), PB.c("steel", 4), PB.c("kuro", 1), PB.c("steel", 3)),
            (PB.c("steel", 3), PB.c("steel", 5), PB.c("steel", 4), PB.c("steel", 2)),
        ]
    elif style == "fire":
        # Heavy-duty steel fire apparatus hub with crimson axle cap
        rim = [
            (PB.c("white", 6), PB.c("steel", 5), PB.c("steel", 6), PB.c("steel", 4)),
            (PB.c("steel", 6), PB.c("red", 3), PB.c("red", 4), PB.c("steel", 3)),
            (PB.c("steel", 5), PB.c("maple", 2), PB.c("steel", 6), PB.c("steel", 4)),
            (PB.c("steel", 4), PB.c("steel", 3), PB.c("steel", 5), PB.c("steel", 2)),
        ]
    elif style == "sedan":
        # Diamond-cut 5-spoke passenger sedan alloy rim
        rim = [
            (PB.c("steel", 6), PB.c("white", 6), PB.c("steel", 5), PB.c("steel", 4)),
            (PB.c("white", 5), PB.c("kuro", 2), PB.c("steel", 6), PB.c("steel", 3)),
            (PB.c("steel", 5), PB.c("steel", 6), PB.c("kuro", 2), PB.c("steel", 4)),
            (PB.c("steel", 4), PB.c("steel", 3), PB.c("steel", 5), PB.c("steel", 2)),
        ]
    else:
        # Sculpted 5-spoke silver coach alloy rim
        rim = [
            (PB.c("white", 6), PB.c("steel", 5), PB.c("steel", 6), PB.c("steel", 4)),
            (PB.c("steel", 6), PB.c("kuro", 2), PB.c("white", 5), PB.c("steel", 3)),
            (PB.c("steel", 5), PB.c("steel", 6), PB.c("kuro", 1), PB.c("steel", 4)),
            (PB.c("steel", 4), PB.c("steel", 3), PB.c("steel", 5), PB.c("steel", 2)),
        ]
    for dy, row in enumerate(rim):
        for dx, col in enumerate(row):
            cv.set(cx - 1 + dx, 24 + dy, col)


def verify_piece(
    cv: Canvas,
    filename: str,
    *,
    urban_class: str | None,
    min_colors: int,
    max_bias: float = 0.0,
    max_wy: float = 3.0,
) -> SpriteReport:
    rep = save_and_verify(cv.img, filename, urban_class=urban_class, max_bias=max_bias)
    bias, wy_pct = color_temp_stats(cv.img)
    if rep.unique_colors < min_colors:
        raise AssertionError(
            f"{filename} FAILED min_colors: {rep.unique_colors} < {min_colors}"
        )
    if wy_pct > max_wy:
        raise AssertionError(
            f"{filename} FAILED max_wy: warmY={wy_pct:.2f}% > {max_wy:.1f}%"
        )
    return rep


# ===========================================================================
# 1. mc-prop-kr-express-bus-l.png (96x32, 6x2, urban_class="bus-side")
# "한국 프리미엄 고속버스(왼쪽 향함)" — 6x2 coach facing LEFT (-x)
# ===========================================================================

def gen_express_bus_l() -> Canvas:
    cv = Canvas(96, 32)
    draw_ground_shadow_side(cv, 3, 92)

    # 1. Sleek 3/4 High-Decker Roof Top Plane (y=2..8, x=6..91)
    cv.hline(9, 89, 3, PB.c("coolwhite", 1))          # Far cant-rail contour
    cv.hline(7, 90, 4, PB.c("white", 6))              # Sunlit crown highlight
    cv.hline(6, 91, 5, PB.c("coolwhite", 5))
    cv.hline(5, 91, 6, PB.c("coolwhite", 4))
    cv.hline(5, 91, 7, PB.c("coolwhite", 3))          # Longitudinal roof rib
    cv.hline(4, 91, 8, PB.c("white", 5))              # Near cant-rail specular lip

    # Rear aerodynamic spoiler wing + high-mount brake LED (right tail x=89..92, y=3..6)
    cv.rect(89, 3, 91, 5, PB.c("navy", 3))
    cv.set(90, 3, PB.c("blue", 4))
    cv.vline(92, 4, 5, PB.c("red", 5))
    cv.set(88, 5, PB.c("coolwhite", 2))

    # 2 Rooftop AC Pods (x=20..41 and x=54..75, y=2..6)
    for px0, px1 in ((20, 41), (54, 75)):
        cv.hline(px0 + 2, px1 + 2, 6, PB.c("coolwhite", 1))
        cv.hline(px0 + 3, px1 + 1, 7, PB.c("coolwhite", 2))
        cv.vline(px1 + 1, 4, 6, PB.c("coolwhite", 1))
        cv.hline(px0 + 3, px1 - 3, 2, PB.c("white", 6))
        cv.hline(px0 + 1, px1 - 1, 3, PB.c("coolwhite", 5))
        cv.rect(px0, 4, px1, 5, PB.c("coolwhite", 4))
        cv.hline(px0 + 1, px1, 5, PB.c("steel", 5))
        cv.set(px0, 3, PB.c("coolwhite", 2))
        cv.set(px1, 3, PB.c("steel", 3))
        for gi in range(3):
            gx = px0 + 3 + gi * 6
            cv.rect(gx, 3, gx + 3, 4, PB.c("kuro", 1))
            cv.set(gx + 1, 3, PB.c("steel", 4))
            cv.set(gx + 2, 4, PB.c("steel", 2))

    # Emergency Escape Hatch (x=45..50 and x=79..84, y=4..6)
    for hx in (45, 79):
        cv.hline(hx + 1, hx + 6, 7, PB.c("coolwhite", 2))
        cv.rect(hx, 4, hx + 5, 5, PB.c("coolwhite", 5))
        cv.hline(hx, hx + 5, 4, PB.c("white", 6))
        cv.set(hx, 5, PB.c("steel", 4))
        cv.set(hx + 3, 5, PB.c("steel", 2))
        cv.set(hx + 5, 5, PB.c("steel", 3))

    # 2. Front Brow, LED Destination Sign & Left-Facing Nose (x=3..12, y=5..24)
    cv.hline(6, 9, 5, PB.c("navy", 3))
    cv.hline(5, 10, 6, PB.c("navy", 2))
    # Recessed LED destination sign on front brow (x=4..10, y=7..9)
    cv.rect(4, 7, 10, 9, PB.c("kuro", 0))
    cv.set(5, 8, PB.c("red", 4))       # Express class badge
    cv.set(6, 8, PB.c("yellow", 4))    # Glowing destination glyph
    cv.set(8, 8, PB.c("teal", 4))
    cv.set(9, 8, PB.c("white", 6))

    # Wraparound front windshield (x=3..10, y=10..17) + bug-horn mirror (x=2..4, y=10..13)
    for y in range(10, 18):
        lx = 4 if y <= 11 else 3
        cv.set(lx, y, PB.c("kuro", 0))
        for x in range(lx + 1, 10):
            if x + y in (16, 17):
                cv.set(x, y, PB.c("glass", 5))
            elif y <= 13:
                cv.set(x, y, PB.c("glass", 2))
            else:
                cv.set(x, y, PB.c("glass", 1))
        cv.set(10, y, PB.c("kuro", 0))
        cv.set(11, y, PB.c("navy", 1))
    # Bug-horn left mirror overhanging front nose
    cv.hline(2, 4, 10, PB.c("white", 6))
    cv.set(2, 11, PB.c("navy", 2))
    cv.set(2, 12, PB.c("kuro", 0))
    cv.set(3, 11, PB.c("coolwhite", 4))

    # Front swing boarding door (x=12..17, y=9..24)
    cv.frame(12, 9, 17, 24, PB.c("kuro", 0))
    for y in range(10, 24):
        for x in range(13, 17):
            if y == 17:
                cv.set(x, y, PB.c("steel", 4))
            elif y < 17:
                cv.set(x, y, PB.c("glass", 4 if (x + y) == 26 else (2 if y <= 13 else 1)))
            elif y <= 21:
                cv.set(x, y, PB.c("glass", 1 if x < 15 else 0))
            else:
                cv.set(x, y, PB.c("navy", 2))

    # 3. Panoramic Dark-Tinted Side Glass Band (y=9..16, x=18..88) with diagonal sky glints
    cv.hline(18, 89, 9, PB.c("kuro", 0))
    cv.hline(18, 89, 16, PB.c("kuro", 0))
    for y in range(10, 16):
        for x in range(18, 89):
            if x in (18, 32, 46, 60, 74, 88):
                col = PB.c("kuro", 0 if x in (18, 88) else 1)
            else:
                bay_dx = (x - 18) % 14
                diag = bay_dx + (y - 10)
                if diag == 5:
                    col = PB.c("glass", 6)
                elif diag == 6:
                    col = PB.c("glass", 4)
                elif diag == 9:
                    col = PB.c("teal", 2)
                elif y == 10:
                    col = PB.c("ink", 0)
                elif y == 14 and bay_dx in (4, 5, 9, 10):
                    # Subtle VIP seat headrest silhouette behind tint
                    col = PB.c("navy", 2)
                elif y <= 12:
                    col = PB.c("glass", 1)
                else:
                    col = PB.c("glass", 0)
            cv.set(x, y, col)

    # Rear C-pillar & tail contour (x=89..92, y=9..25)
    for y in range(9, 26):
        cv.set(92, y, PB.c("kuro", 0) if y >= 11 else PB.c("navy", 1))
        cv.set(91, y, PB.c("navy", 2) if y < 17 else PB.c("red", 4))
        cv.set(90, y, PB.c("red", 3) if y < 17 else PB.c("navy", 1))
        cv.set(89, y, PB.c("red", 4) if y < 15 else PB.c("coolwhite", 3))

    # 4. Silver-White & Deep-Navy Body + Dynamic Crimson/Cobalt Express Diagonal Livery (y=17..25)
    cv.hline(3, 91, 17, PB.c("steel", 6))  # Chrome beltline molding
    for y in range(18, 26):
        for x in range(3, 91):
            if 12 <= x <= 17 and y <= 24:
                continue  # Keep boarding door intact
            if x == 3:
                col = PB.c("kuro", 0)
            elif y == 25:
                col = PB.c("navy", 0) if x > 10 else PB.c("kuro", 0)
            elif y >= 23:
                col = PB.c("navy", 2 if y == 23 else 1)
            else:
                # Diagonal express swoosh parameter (sweeps up-right toward rear)
                s = (x - 22) + (y - 18) * 3
                if 34 <= s <= 41:
                    col = PB.c("red", 4 if y <= 19 else 3)
                elif 42 <= s <= 45:
                    col = PB.c("maple", 2)
                elif 46 <= s <= 48:
                    col = PB.c("white", 6)
                elif 49 <= s <= 57:
                    col = PB.c("blue", 4 if y <= 19 else 3)
                elif 58 <= s <= 63:
                    col = PB.c("navy", 3 if y <= 20 else 2)
                else:
                    if y == 18:
                        col = PB.c("white", 6)
                    elif y <= 20:
                        col = PB.c("coolwhite", 5)
                    elif y == 21:
                        col = PB.c("coolwhite", 4)
                    else:
                        col = PB.c("steel", 5)
            cv.set(x, y, col)

    # Diagonal swoosh extension onto rear window C-pillar (x=80..89, y=10..16)
    for y in range(10, 17):
        for x in range(79, 90):
            s = (x - 79) + (16 - y)
            if 5 <= s <= 7:
                cv.set(x, y, PB.c("red", 4 if s == 6 else 3))
            elif s == 8:
                cv.set(x, y, PB.c("white", 6))
            elif 9 <= s <= 11:
                cv.set(x, y, PB.c("blue", 4 if s == 10 else 3))

    # 3 Underfloor Luggage Bay Doors (y=19..24 at x=31..42, x=44..55, x=57..68)
    for bx0, bx1 in ((31, 42), (44, 55), (57, 68)):
        cv.vline(bx0, 19, 24, PB.c("steel", 2))
        cv.vline(bx1, 19, 24, PB.c("steel", 2))
        cv.hline(bx0, bx1, 19, PB.c("steel", 3))
        cv.hline(bx0 + 1, bx1 - 1, 24, PB.c("navy", 0))
        # Recessed chrome bay latch
        mx = (bx0 + bx1) // 2
        cv.set(mx, 22, PB.c("kuro", 0))
        cv.set(mx + 1, 22, PB.c("white", 5))

    # Rear engine cooling louver grille (x=86..89, y=19..23) & tail-lamps (x=91..92, y=18..23)
    for ly in (19, 21, 23):
        cv.hline(86, 89, ly, PB.c("kuro", 1))
    cv.vline(91, 18, 22, PB.c("red", 5))
    cv.set(91, 20, PB.c("orange", 3))
    cv.set(91, 23, PB.c("white", 6))

    # Left front projector headlamps & chrome garnish (x=3..7, y=19..23)
    cv.hline(4, 7, 19, PB.c("white", 6))
    cv.rect(4, 20, 6, 21, PB.c("glass", 6))
    cv.set(4, 20, PB.c("white", 6))
    cv.set(5, 22, PB.c("yellow", 3))  # Fog/turn dot
    cv.hline(4, 9, 23, PB.c("steel", 4))

    # 5. Front Wheel + Dual Rear Axle (6x2 express coach: cx=23, cx=73, cx=82)
    draw_wheel_8px(cv, 23, style="coach")
    draw_wheel_8px(cv, 73, style="coach")
    draw_wheel_8px(cv, 82, style="coach")
    return cv


# ===========================================================================
# 2. mc-prop-kr-city-bus-blue-r.png (80x32, 5x2, urban_class="truck-side")
# "한국 파란 간선 저상 시내버스(오른쪽 향함)" — cobalt-blue low-floor trunk bus R
# ===========================================================================

def gen_city_bus_blue_r() -> Canvas:
    cv = Canvas(80, 32)
    draw_ground_shadow_side(cv, 4, 75)

    # 1. Low-Floor Boxy Roof & CNG/EV Battery Fairing Pod (y=2..8, x=5..73)
    cv.hline(7, 71, 4, PB.c("blue", 2))
    cv.hline(6, 72, 5, PB.c("coolwhite", 5))
    cv.hline(5, 73, 6, PB.c("coolwhite", 4))
    cv.hline(5, 73, 7, PB.c("blue", 4))
    cv.hline(5, 74, 8, PB.c("blue", 5))               # Sunlit cobalt cant-rail

    # Iconic full-length CNG / EV battery rooftop fairing pod (x=14..55, y=2..6)
    cv.hline(16, 56, 6, PB.c("blue", 1))              # Pod shadow on roof
    cv.hline(17, 52, 2, PB.c("white", 6))             # Sunlit pod crown
    cv.hline(15, 54, 3, PB.c("coolwhite", 5))
    cv.rect(14, 4, 55, 5, PB.c("coolwhite", 4))
    cv.hline(15, 54, 5, PB.c("blue", 4))              # Blue EV/CNG trim band
    cv.set(14, 3, PB.c("coolwhite", 2))
    cv.set(55, 3, PB.c("steel", 4))
    for vx in (21, 31, 41, 49):
        cv.rect(vx, 3, vx + 3, 4, PB.c("steel", 2))
        cv.set(vx + 1, 3, PB.c("kuro", 1))

    # Secondary rear HVAC unit (x=58..66, y=3..5)
    cv.rect(58, 3, 66, 5, PB.c("coolwhite", 4))
    cv.hline(59, 65, 3, PB.c("white", 6))
    cv.rect(60, 4, 64, 4, PB.c("kuro", 1))

    # 2. Cobalt-Blue Boxy Body Shell (x=4..75, y=9..25)
    for y in range(9, 26):
        for x in range(4, 76):
            if x in (4, 75):
                col = PB.c("kuro", 0)
            elif y <= 16:
                col = PB.c("blue", 3)
            elif y == 17:
                col = PB.c("white", 6) if 6 <= x <= 73 else PB.c("coolwhite", 4)
            elif y in (18, 19):
                col = PB.c("blue", 4)
            elif y in (20, 21, 22):
                col = PB.c("blue", 3)
            elif y in (23, 24):
                col = PB.c("navy", 2 if y == 23 else 1)
            else:
                col = PB.c("kuro", 1)
            cv.set(x, y, col)

    # Front header amber/cyan LED route sign (x=69..74, y=6..8) + bug mirror (x=75..77, y=9..12)
    cv.rect(69, 6, 74, 8, PB.c("kuro", 0))
    cv.set(70, 7, PB.c("yellow", 4))
    cv.set(71, 7, PB.c("orange", 3))
    cv.set(73, 7, PB.c("teal", 4))
    cv.hline(75, 77, 9, PB.c("steel", 5))
    cv.vline(77, 10, 12, PB.c("kuro", 0))
    cv.set(76, 11, PB.c("blue", 4))

    # Upright panoramic front transit windshield (x=70..74, y=9..17)
    cv.frame(69, 9, 75, 17, PB.c("kuro", 0))
    for y in range(10, 17):
        for x in range(70, 75):
            if (x - 70) + (y - 10) in (3, 4):
                cv.set(x, y, PB.c("glass", 6))
            elif y <= 13:
                cv.set(x, y, PB.c("glass", 3))
            else:
                cv.set(x, y, PB.c("glass", 2))

    # 3. Wide Front & Center Sliding Transit Doors with Full-Height Glass
    # Center dual-leaf sliding door (x=37..46, y=9..24) + Front boarding door (x=61..68, y=9..24)
    for dx0, dx1 in ((37, 46), (61, 68)):
        cv.frame(dx0, 9, dx1, 24, PB.c("kuro", 0))
        mid = (dx0 + dx1) // 2
        for y in range(10, 24):
            for x in range(dx0 + 1, dx1):
                if x == mid:
                    col = PB.c("kuro", 1)
                elif y == 17:
                    col = PB.c("steel", 5)
                elif (x - dx0) + (y - 10) in (4, 5):
                    col = PB.c("glass", 5)
                elif y < 17:
                    col = PB.c("glass", 2 if y <= 13 else 1)
                elif y <= 22:
                    col = PB.c("glass", 1 if x < mid else 0)
                else:
                    col = PB.c("steel", 3)
                cv.set(x, y, col)
        # Low-floor boarding step indicator trim
        cv.hline(dx0 + 1, dx1 - 1, 24, PB.c("yellow", 3) if dx0 == 37 else PB.c("steel", 5))

    # 4. Large Low-Floor Passenger Windows (x=7..35 and x=48..59, y=9..16) + Side LED Route Box
    for wx0, wx1 in ((7, 35), (48, 59)):
        cv.frame(wx0, 9, wx1, 16, PB.c("kuro", 0))
        for y in range(10, 16):
            for x in range(wx0 + 1, wx1):
                if x in (16, 26) and wx0 == 7:
                    col = PB.c("kuro", 1)
                elif y == 11:
                    col = PB.c("kuro", 2)  # Upper Hopper transom bar
                else:
                    diag = ((x - wx0) % 10) + (y - 10)
                    if diag == 5:
                        col = PB.c("glass", 6)
                    elif diag == 6:
                        col = PB.c("glass", 4)
                    elif y == 14 and (x % 5 in (1, 2)):
                        col = PB.c("blue", 4)  # Transit seat back
                    elif y <= 13:
                        col = PB.c("glass", 2)
                    else:
                        col = PB.c("glass", 1)
                cv.set(x, y, col)

    # Side Amber/Cyan LED Route Number Display Box (x=49..58, y=10..12)
    cv.rect(49, 10, 58, 12, PB.c("kuro", 0))
    for lx, lcol in ((50, "yellow"), (51, "orange"), (53, "yellow"), (55, "teal"), (56, "blue"), (57, "white")):
        cv.set(lx, 11, PB.c(lcol, 4 if lcol != "white" else 6))

    # Crisp Trunk Fleet Number & Seoul/Ganseon Badge Markings on Blue Body
    for fx in (25, 27, 29, 31):
        cv.set(fx, 19, PB.c("white", 6))
        cv.set(fx, 20, PB.c("coolwhite", 4))
    cv.rect(8, 19, 12, 23, PB.c("navy", 1))           # Rear engine vent grille
    for vy in (19, 21, 23):
        cv.hline(8, 12, vy, PB.c("kuro", 0))
    # Rear vertical tail-lamp stack (x=4..5, y=17..22) & front headlamps (x=73..75, y=19..22)
    cv.vline(5, 18, 22, PB.c("red", 4))
    cv.set(5, 18, PB.c("red", 5))
    cv.set(5, 20, PB.c("orange", 3))
    cv.rect(73, 19, 74, 21, PB.c("white", 6))
    cv.set(73, 21, PB.c("glass", 6))
    cv.set(74, 23, PB.c("teal", 4))

    # 5. Multi-Spoke Transit Wheels (rear cx=19, front cx=54)
    draw_wheel_8px(cv, 19, style="transit", arch_col_top=PB.c("blue", 5), arch_col_side=PB.c("navy", 2))
    draw_wheel_8px(cv, 54, style="transit", arch_col_top=PB.c("blue", 5), arch_col_side=PB.c("navy", 2))
    return cv


# ===========================================================================
# 3. mc-prop-kr-bus-nose-a.png (48x80, 3x5, urban_class=None)
# "한국 터미널 승강장 대기 고속버스(정면)" — elongated 3/4 front-top 12m express coach
# ===========================================================================

def gen_bus_nose_a() -> Canvas:
    cv = Canvas(48, 80)
    # Sleek 34px coach body width (x=7..40, matching 2.5m bus vs 24px 1.8m sedan) + 75px length (y=2..76)
    draw_nose_shadow_2step(cv, x_left=7, x_right_body=40, y_top_shadow=7, y_bottom_tire=76)

    # 1. Long 3/4 High-Deck Coach Roof Plane (y=2..52, 51px long!)
    for y in range(2, 53):
        taper = 2 if y == 2 else (1 if y in (3, 4) else 0)
        lx, rx = 7 + taper, 40 - taper
        for x in range(lx, rx + 1):
            if x in (lx, rx):
                col = PB.c("kuro", 0) if y >= 5 else PB.c("navy", 1)
            elif y == 2:
                col = PB.c("navy", 3) if 12 <= x <= 35 else PB.c("red", 3)
            elif y == 3:
                col = PB.c("red", 4) if x in (lx + 1, lx + 2, rx - 2, rx - 1) else PB.c("white", 6)
            elif x == lx + 1:
                col = PB.c("red", 4) if (y <= 10 or y >= 45) else PB.c("white", 6)
            elif x == rx - 1:
                col = PB.c("red", 2) if (y <= 10 or y >= 45) else PB.c("coolwhite", 2)
            elif x in (lx + 2, rx - 2) and (y <= 9 or y >= 46):
                col = PB.c("blue", 4 if x < 24 else 3)
            elif y >= 49:
                # Aerodynamic front roof brow curving down to LED destination header
                if x < 12 or x > 35:
                    col = PB.c("red", 4 if y <= 50 else 3)
                elif y == 49:
                    col = PB.c("white", 6 if x < 26 else 5)
                elif y == 50:
                    col = PB.c("coolwhite", 5 if x < 26 else 3)
                elif y == 51:
                    col = PB.c("navy", 3 if x < 26 else 2)
                else:
                    col = PB.c("navy", 1)
            else:
                # Full-length straight coach roof sheet with longitudinal seam ribs at x=12, x=35
                if x in (12, 35):
                    col = PB.c("coolwhite", 2 if y % 8 != 0 else 3)
                elif y in (14, 28, 42) and 13 <= x <= 34:
                    col = PB.c("coolwhite", 3)  # Subtle transverse roof panel seams
                elif x < 19:
                    col = PB.c("white", 6 if y <= 26 else 5)
                elif x < 30:
                    col = PB.c("coolwhite", 5 if y <= 34 else 4)
                else:
                    col = PB.c("coolwhite", 3)
            cv.set(x, y, col)

    # Rear Emergency Escape Hatch (x=19..28, y=6..10)
    cv.rect(20, 7, 29, 11, PB.c("coolwhite", 1))
    cv.frame(19, 6, 28, 10, PB.c("steel", 3))
    cv.rect(20, 7, 27, 9, PB.c("white", 6))
    cv.hline(22, 25, 8, PB.c("steel", 4))

    # Rear Rooftop HVAC Pod (x=13..34, y=13..23)
    cv.rect(14, 14, 35, 24, PB.c("coolwhite", 1))
    cv.frame(13, 13, 34, 23, PB.c("steel", 3))
    cv.hline(14, 33, 13, PB.c("white", 6))
    cv.rect(14, 14, 33, 22, PB.c("coolwhite", 4))
    cv.hline(14, 33, 14, PB.c("coolwhite", 5))
    for fx in (16, 21, 27):
        cv.rect(fx, 16, fx + 3, 20, PB.c("kuro", 1))
        cv.set(fx + 1, 17, PB.c("steel", 5))
        cv.set(fx + 2, 18, PB.c("kuro", 0))
        cv.set(fx + 1, 19, PB.c("steel", 3))

    # Center Emergency Escape Hatch (x=19..28, y=26..30)
    cv.rect(20, 27, 29, 31, PB.c("coolwhite", 1))
    cv.frame(19, 26, 28, 30, PB.c("steel", 3))
    cv.rect(20, 27, 27, 29, PB.c("coolwhite", 5))
    cv.hline(22, 25, 28, PB.c("steel", 3))

    # Front Primary Rooftop HVAC Pod (x=12..35, y=33..45)
    cv.rect(13, 34, 36, 46, PB.c("coolwhite", 1))
    cv.frame(12, 33, 35, 45, PB.c("steel", 3))
    cv.hline(13, 34, 33, PB.c("white", 6))
    cv.rect(13, 34, 34, 44, PB.c("coolwhite", 4))
    cv.hline(13, 34, 34, PB.c("coolwhite", 5))
    cv.hline(13, 34, 43, PB.c("red", 4))  # Express accent trim on front pod
    for fx in (15, 20, 25, 30):
        cv.rect(fx, 36, fx + 2, 41, PB.c("kuro", 1))
        cv.set(fx + 1, 37, PB.c("steel", 5))
        cv.set(fx + 1, 39, PB.c("kuro", 0))

    # 2. Hanging Rabbit-Ear Exterior Coach Mirrors (x=4..6 & x=41..43, y=53..60)
    cv.hline(5, 7, 53, PB.c("white", 6))
    cv.hline(4, 6, 54, PB.c("navy", 3))
    cv.rect(4, 55, 5, 59, PB.c("kuro", 0))
    cv.vline(5, 55, 58, PB.c("coolwhite", 5))

    cv.hline(40, 42, 53, PB.c("coolwhite", 4))
    cv.hline(41, 43, 54, PB.c("navy", 2))
    cv.rect(42, 55, 43, 59, PB.c("kuro", 0))
    cv.vline(42, 55, 58, PB.c("steel", 4))

    # 3. Glowing LED Destination Header & Tall Panoramic Windshield (y=53..65, x=7..40)
    cv.rect(7, 53, 40, 56, PB.c("kuro", 0))
    cv.frame(10, 53, 37, 56, PB.c("navy", 1))
    cv.rect(11, 54, 36, 55, PB.c("kuro", 0))
    for lx in (12, 13):
        cv.set(lx, 54, PB.c("red", 5))
    for lx in (16, 17, 19, 21, 22):
        cv.set(lx, 54, PB.c("yellow", 4) if lx in (16, 21) else PB.c("white", 6))
    cv.set(24, 54, PB.c("teal", 4))
    for lx in (27, 28, 30, 32, 33, 35):
        cv.set(lx, 54, PB.c("teal", 5) if lx in (27, 32) else PB.c("glass", 6))

    for y in range(57, 66):
        for x in range(7, 41):
            if x in (7, 40):
                col = PB.c("kuro", 0)
            elif x in (8, 39):
                col = PB.c("navy", 1)
            else:
                diag = (x - 9) + (y - 57) * 2
                if diag in (7, 8, 9):
                    col = PB.c("glass", 6 if diag == 8 else 5)
                elif diag in (10, 11):
                    col = PB.c("glass", 4)
                elif 12 <= x <= 17 and 61 <= y <= 63:
                    col = PB.c("navy", 2)
                elif 29 <= x <= 35 and 61 <= y <= 63:
                    col = PB.c("steel", 4) if (y == 62 and 31 <= x <= 33) else PB.c("kuro", 2)
                elif y <= 59:
                    col = PB.c("glass", 1)
                elif y <= 63:
                    col = PB.c("glass", 2 if x < 24 else 1)
                else:
                    col = PB.c("ink", 0)
            cv.set(x, y, col)

    # Twin pantograph wipers (y=64..65)
    cv.hline(11, 21, 64, PB.c("kuro", 0))
    cv.hline(26, 36, 64, PB.c("kuro", 0))
    cv.set(16, 65, PB.c("steel", 3))
    cv.set(31, 65, PB.c("steel", 3))
    cv.hline(8, 39, 65, PB.c("kuro", 0))

    # 4. Express V-Livery Nose, Chrome Shield, Projector Headlamps & Bumper (y=66..74)
    for y in range(66, 75):
        for x in range(7, 41):
            if x in (7, 40):
                col = PB.c("kuro", 0)
            elif y == 74:
                col = PB.c("navy", 0)
            elif y <= 69:
                dist = abs(x - 23.5)
                if dist > 11 - (y - 66) * 1.3:
                    col = PB.c("red", 4 if x < 24 else 3) if dist < 14 else PB.c("navy", 2 if x < 24 else 1)
                elif dist > 8.5 - (y - 66) * 1.3:
                    col = PB.c("blue", 4 if x < 24 else 3)
                else:
                    col = PB.c("white", 6) if y == 66 else PB.c("coolwhite", 5 if x < 24 else 4)
            elif y <= 71:
                col = PB.c("navy", 2 if x < 24 else 1)
            else:
                col = PB.c("steel", 5 if x < 24 else 4) if y == 72 else PB.c("navy", 1)
            cv.set(x, y, col)

    cv.rect(22, 68, 25, 68, PB.c("steel", 6))
    cv.rect(16, 70, 31, 71, PB.c("kuro", 0))
    cv.hline(17, 30, 70, PB.c("steel", 3))

    for hx0, hx1, is_left in ((8, 14, True), (33, 39, False)):
        cv.frame(hx0, 69, hx1, 71, PB.c("kuro", 0))
        cv.hline(hx0 + 1, hx1 - 1, 69, PB.c("white", 6))
        cv.rect(hx0 + 1, 70, hx1 - 1, 70, PB.c("glass", 6))
        cv.set(hx0 + 2 if is_left else hx1 - 2, 70, PB.c("blue", 5))
        cv.set(hx0 + 1 if is_left else hx1 - 1, 71, PB.c("orange", 3))

    # Yellow commercial express bus plate (x=20..27, y=72..73)
    cv.frame(19, 72, 28, 73, PB.c("kuro", 0))
    cv.hline(20, 27, 72, PB.c("yellow", 4))
    cv.hline(20, 27, 73, PB.c("yellow", 3))
    for px in (22, 24, 26):
        cv.set(px, 73, PB.c("kuro", 1))
    cv.rect(9, 73, 10, 73, PB.c("glass", 6))
    cv.rect(37, 73, 38, 73, PB.c("glass", 6))

    # 5. Front Coach Tires & Undercarriage Shadow (y=74..76)
    cv.rect(8, 74, 13, 76, PB.c("kuro", 0))
    cv.rect(9, 74, 11, 75, PB.c("kuro", 2))
    cv.rect(34, 74, 39, 76, PB.c("kuro", 0))
    cv.rect(35, 74, 37, 75, PB.c("kuro", 1))
    cv.rect(14, 75, 33, 76, PB.c("asphalt", 0))
    return cv


# ===========================================================================
# 4. mc-prop-kr-bus-nose-b.png (48x80, 3x5, urban_class=None)
# "한국 터미널 승강장 대기 시외직행버스(정면)" — elongated 3/4 two-tone teal/cobalt intercity coach
# ===========================================================================

def gen_bus_nose_b() -> Canvas:
    cv = Canvas(48, 80)
    draw_nose_shadow_2step(cv, x_left=7, x_right_body=40, y_top_shadow=7, y_bottom_tire=76)

    # 1. Long 3/4 Two-Tone Cool-White + Teal/Cobalt Intercity Roof Plane (y=2..51, 50px long!)
    for y in range(2, 52):
        taper = 2 if y == 2 else (1 if y in (3, 4) else 0)
        lx, rx = 7 + taper, 40 - taper
        for x in range(lx, rx + 1):
            if x in (lx, rx):
                col = PB.c("kuro", 0)
            elif y == 2:
                col = PB.c("teal", 3)
            elif x in (lx + 1, lx + 2):
                col = PB.c("teal", 4 if y <= 38 else 3)
            elif x in (rx - 2, rx - 1):
                col = PB.c("teal", 2)
            elif x in (lx + 3, rx - 3):
                col = PB.c("blue", 4 if x < 24 else 3)
            elif y >= 48:
                col = PB.c("white", 6) if y == 48 else PB.c("teal", 3 if x < 24 else 2)
            else:
                if y in (16, 32) and 12 <= x <= 35:
                    col = PB.c("coolwhite", 3)
                elif x < 20:
                    col = PB.c("white", 6 if y <= 26 else 5)
                elif x < 29:
                    col = PB.c("coolwhite", 5)
                else:
                    col = PB.c("coolwhite", 4 if y <= 28 else 3)
            cv.set(x, y, col)

    # Rear Escape Hatch (x=19..28, y=5..9)
    cv.rect(20, 6, 29, 10, PB.c("coolwhite", 1))
    cv.frame(19, 5, 28, 9, PB.c("steel", 3))
    cv.rect(20, 6, 27, 8, PB.c("white", 6))

    # Rear HVAC Pod (x=14..33, y=12..21)
    cv.rect(15, 13, 34, 22, PB.c("coolwhite", 1))
    cv.frame(14, 12, 33, 21, PB.c("steel", 3))
    cv.hline(15, 32, 12, PB.c("white", 6))
    cv.rect(15, 13, 32, 20, PB.c("coolwhite", 4))
    for fx in (17, 22, 27):
        cv.rect(fx, 15, fx + 2, 18, PB.c("teal", 1))
        cv.set(fx + 1, 15, PB.c("steel", 5))

    # Center Escape Hatch (x=19..28, y=24..28)
    cv.rect(20, 25, 29, 29, PB.c("coolwhite", 1))
    cv.frame(19, 24, 28, 28, PB.c("steel", 3))
    cv.rect(20, 25, 27, 27, PB.c("coolwhite", 5))

    # Front Primary HVAC Pod (x=12..35, y=32..44)
    cv.rect(13, 33, 36, 45, PB.c("coolwhite", 1))
    cv.frame(12, 32, 35, 44, PB.c("steel", 3))
    cv.hline(13, 34, 32, PB.c("white", 6))
    cv.rect(13, 33, 34, 43, PB.c("coolwhite", 5))
    cv.hline(13, 34, 42, PB.c("teal", 4))
    for fx in (15, 20, 25, 30):
        cv.rect(fx, 35, fx + 2, 40, PB.c("kuro", 1))
        cv.set(fx + 1, 36, PB.c("steel", 4))

    # 2. Color-Keyed Teal & White Rabbit-Ear Mirrors (x=4..6 & x=41..43, y=52..59)
    cv.hline(5, 7, 52, PB.c("teal", 4))
    cv.hline(4, 6, 53, PB.c("white", 6))
    cv.rect(4, 54, 5, 58, PB.c("kuro", 0))
    cv.vline(5, 54, 57, PB.c("teal", 3))

    cv.hline(40, 42, 52, PB.c("teal", 3))
    cv.hline(41, 43, 53, PB.c("coolwhite", 4))
    cv.rect(42, 54, 43, 58, PB.c("kuro", 0))
    cv.vline(42, 54, 57, PB.c("teal", 2))

    # 3. Intercity LED Header + Panoramic Windshield with Route Placard (y=52..65)
    cv.rect(7, 52, 40, 55, PB.c("kuro", 0))
    cv.rect(11, 53, 36, 54, PB.c("ink", 0))
    for lx in (12, 13, 14):
        cv.set(lx, 53, PB.c("teal", 5))
    for lx in (17, 18, 20, 22, 24, 26, 28, 30, 32, 34):
        cv.set(lx, 53, PB.c("white", 6) if lx % 2 == 0 else PB.c("blue", 5))

    for y in range(56, 66):
        for x in range(7, 41):
            if x in (7, 40):
                col = PB.c("kuro", 0)
            elif x in (8, 39):
                col = PB.c("teal", 1)
            elif 10 <= x <= 17 and 62 <= y <= 63:
                col = PB.c("white", 6) if y == 62 else PB.c("blue", 4)
            elif 29 <= x <= 35 and 60 <= y <= 63:
                col = PB.c("steel", 5) if (y == 62 and 31 <= x <= 33) else PB.c("kuro", 2)
            else:
                diag = (x - 9) + (y - 56) * 2
                if diag in (9, 10, 11):
                    col = PB.c("glass", 6 if diag == 10 else 5)
                elif diag in (12, 13):
                    col = PB.c("glass", 4)
                elif y <= 58:
                    col = PB.c("glass", 2)
                elif y <= 63:
                    col = PB.c("glass", 3 if x < 23 else 1)
                else:
                    col = PB.c("kuro", 1)
            cv.set(x, y, col)

    cv.hline(10, 20, 64, PB.c("kuro", 0))
    cv.hline(27, 37, 64, PB.c("kuro", 0))
    cv.hline(8, 39, 65, PB.c("kuro", 0))

    # 4. Two-Tone Cool-White + Teal/Cobalt Front Fascia, Chrome Garnish & Quad Headlamps (y=66..74)
    for y in range(66, 75):
        for x in range(7, 41):
            if x in (7, 40):
                col = PB.c("kuro", 0)
            elif y == 74:
                col = PB.c("navy", 0)
            elif y in (66, 67, 68):
                dist = abs(x - 23.5)
                if dist > 10:
                    col = PB.c("teal", 4 if x < 24 else 3)
                elif dist > 7.5:
                    col = PB.c("blue", 4 if x < 24 else 3)
                else:
                    col = PB.c("white", 6) if y == 66 else PB.c("coolwhite", 5 if x < 24 else 4)
            elif y == 69:
                col = PB.c("white", 6) if 10 <= x <= 37 else PB.c("teal", 3)
            elif y == 70:
                col = PB.c("steel", 5 if x < 24 else 4) if 10 <= x <= 37 else PB.c("blue", 3)
            elif y in (71, 72):
                col = PB.c("blue", 3 if x < 24 else 2)
            else:
                col = PB.c("teal", 2 if x < 24 else 1)
            cv.set(x, y, col)

    cv.rect(22, 67, 25, 68, PB.c("blue", 3))
    cv.set(23, 67, PB.c("white", 6))
    cv.rect(16, 70, 31, 71, PB.c("kuro", 1))
    cv.hline(17, 30, 70, PB.c("steel", 4))

    for hx0, hx1 in ((8, 14), (33, 39)):
        cv.frame(hx0, 69, hx1, 71, PB.c("kuro", 0))
        cv.rect(hx0 + 1, 70, hx0 + 2, 70, PB.c("white", 6))
        cv.rect(hx0 + 3, 70, hx1 - 1, 70, PB.c("glass", 6))

    cv.frame(19, 72, 28, 73, PB.c("kuro", 0))
    cv.hline(20, 27, 72, PB.c("yellow", 4))
    cv.hline(20, 27, 73, PB.c("yellow", 3))
    for px in (21, 24, 26):
        cv.set(px, 73, PB.c("kuro", 1))
    for fx in (9, 36):
        cv.frame(fx, 72, fx + 2, 73, PB.c("kuro", 0))
        cv.set(fx + 1, 72, PB.c("white", 6))
        cv.set(fx + 1, 73, PB.c("teal", 5))

    # 5. Front Coach Tires & Undercarriage (y=74..76)
    cv.rect(8, 74, 13, 76, PB.c("kuro", 0))
    cv.rect(9, 74, 11, 75, PB.c("kuro", 2))
    cv.rect(34, 74, 39, 76, PB.c("kuro", 0))
    cv.rect(35, 74, 37, 75, PB.c("kuro", 1))
    cv.rect(14, 75, 33, 76, PB.c("asphalt", 0))
    return cv


# ===========================================================================
# 5. mc-prop-kr-edu-car-r.png (64x32, 4x2, urban_class="car-side")
# "한국 운전전문학원 기능교육 교습차(오른쪽 향함)" — warmY <= 2.5%
# ===========================================================================

def gen_edu_car_r() -> Canvas:
    cv = Canvas(64, 32)
    draw_ground_shadow_side(cv, 4, 59)

    # 1. Rooftop Student-Driver Topper Sign ("도로주행 / 교육중", y=3..6, x=24..34)
    # Kept crisp and compact (~16 warmY pixels -> ~1.5% warmY <= 2.5%!)
    cv.hline(23, 35, 7, PB.c("steel", 2))              # Roof rack mounting rail
    cv.hline(25, 33, 3, PB.c("kuro", 0))
    cv.vline(24, 4, 6, PB.c("kuro", 0))
    cv.vline(34, 4, 6, PB.c("kuro", 0))
    cv.hline(25, 33, 4, PB.c("yellow", 4))
    cv.hline(25, 33, 5, PB.c("yellow", 3))
    cv.hline(25, 33, 6, PB.c("yellow", 2))
    # Dark pixel glyph strokes inside topper sign ("교육")
    for gx in (26, 28, 30, 32):
        cv.set(gx, 5, PB.c("navy", 0))

    # 2. 3/4 Sedan Roof (y=7..10, x=16..39), Trunk (x=5..13, y=14..16) & Hood (x=43..57, y=14..17)
    cv.hline(18, 37, 7, PB.c("coolwhite", 2))
    cv.hline(17, 38, 8, PB.c("white", 6))
    cv.hline(16, 39, 9, PB.c("coolwhite", 5))
    cv.hline(15, 40, 10, PB.c("white", 6))

    # Cabin Greenhouse (x=13..44, y=10..15)
    for y in range(10, 16):
        lx = 15 - (y - 10) // 2
        rx = 40 + (y - 10)
        for x in range(lx, rx + 1):
            if x in (lx, rx) or x in (28, 29):
                col = PB.c("kuro", 0 if x != 29 else 1)
            else:
                diag = (x - lx) + (y - 10)
                if diag in (5, 6, 19, 20):
                    col = PB.c("glass", 6 if diag in (5, 19) else 4)
                elif y == 14 and x in (21, 22, 33, 34):
                    col = PB.c("kuro", 3)              # Student & instructor headrests
                elif y <= 12:
                    col = PB.c("glass", 2)
                else:
                    col = PB.c("glass", 1)
            cv.set(x, y, col)

    # Dual Instructor + Student Side Mirrors (x=41..44, y=13..15)
    cv.set(42, 13, PB.c("blue", 4))                    # Auxiliary instructor spotter mirror
    cv.hline(41, 43, 14, PB.c("white", 6))
    cv.hline(41, 43, 15, PB.c("kuro", 0))

    # 3/4 Cobalt-Blue Hood Top Plane (x=44..57, y=14..16) + White Center Stripe
    cv.hline(44, 55, 14, PB.c("blue", 3))
    cv.hline(45, 57, 15, PB.c("blue", 5))
    cv.hline(46, 58, 16, PB.c("white", 6))             # White academy hood accent
    # 3/4 Cobalt-Blue Rear Trunk Deck (x=5..13, y=14..15)
    cv.hline(6, 13, 14, PB.c("blue", 4))
    cv.hline(5, 13, 15, PB.c("blue", 5))

    # 3. Cool-White & Cobalt-Blue Two-Tone Academy Body + Stripe & Fleet Number (y=16..25)
    for y in range(16, 26):
        lx = 4
        rx = 58 if y == 16 else 59
        for x in range(lx, rx + 1):
            if x in (lx, rx):
                col = PB.c("kuro", 0)
            elif y == 25:
                col = PB.c("navy", 0)
            elif x <= 14 or x >= 45:
                # Cobalt-blue front fender & rear quarter two-tone blocks
                if y == 16:
                    col = PB.c("blue", 5)
                elif y <= 19:
                    col = PB.c("blue", 4)
                elif y <= 22:
                    col = PB.c("blue", 3)
                else:
                    col = PB.c("navy", 2)
            else:
                # Crisp cool-white center doors with cobalt/crimson academy stripe
                if y == 16:
                    col = PB.c("white", 6)
                elif y == 20:
                    col = PB.c("blue", 4)              # Cobalt horizontal door stripe
                elif y == 21:
                    col = PB.c("red", 3)               # Crisp red academy pinstripe
                elif y <= 19:
                    col = PB.c("coolwhite", 5)
                elif y == 22:
                    col = PB.c("coolwhite", 4)
                elif y == 23:
                    col = PB.c("steel", 5)
                else:
                    col = PB.c("navy", 2)
            cv.set(x, y, col)

    # Door seam (x=28) + Bold Academy Number "07" on front door (x=32..38, y=17..19)
    cv.vline(28, 16, 23, PB.c("steel", 3))
    cv.hline(24, 26, 17, PB.c("steel", 4))             # Door handles
    cv.hline(30, 31, 17, PB.c("steel", 4))
    # "0" at x=33..35, "7" at x=37..39 in deep navy
    cv.frame(33, 17, 35, 19, PB.c("navy", 1))
    cv.set(34, 18, PB.c("white", 6))
    cv.hline(37, 39, 17, PB.c("navy", 1))
    cv.set(39, 18, PB.c("navy", 1))
    cv.set(38, 19, PB.c("navy", 1))

    # Rear ruby tail-lamp, front projector headlamp, and black learner bumper rub-guards
    cv.rect(4, 16, 7, 18, PB.c("red", 4))
    cv.set(5, 16, PB.c("red", 5))
    cv.set(6, 18, PB.c("white", 6))
    cv.rect(56, 17, 59, 19, PB.c("white", 6))
    cv.rect(56, 18, 58, 19, PB.c("glass", 6))
    # Learner car rubber corner bumper protectors
    cv.rect(4, 21, 6, 23, PB.c("kuro", 0))
    cv.rect(57, 21, 59, 23, PB.c("kuro", 0))

    # 4. 8px Alloy Wheels (cx=16, cx=48)
    draw_wheel_8px(cv, 16, style="sedan", arch_col_top=PB.c("blue", 5), arch_col_side=PB.c("navy", 2))
    draw_wheel_8px(cv, 48, style="sedan", arch_col_top=PB.c("blue", 5), arch_col_side=PB.c("navy", 2))
    return cv


# ===========================================================================
# 6. mc-prop-kr-edu-car-nose.png (32x48, 2x3, urban_class="car-nose")
# "한국 운전전문학원 기능교육 교습차(정면)" — 3/4 front-top matching edu-car-r, warmY <= 2.5%
# ===========================================================================

def gen_edu_car_nose() -> Canvas:
    cv = Canvas(32, 48)
    draw_nose_shadow_2step(cv, x_left=3, x_right_body=28, y_top_shadow=10, y_bottom_tire=45)

    # 1. Cobalt-Blue Rear Trunk Peek & Rear Window Sliver (y=5..8, x=5..26)
    cv.hline(7, 24, 5, PB.c("navy", 1))
    cv.hline(6, 25, 6, PB.c("blue", 4))
    cv.set(6, 6, PB.c("red", 4))
    cv.set(25, 6, PB.c("red", 3))
    cv.rect(5, 7, 26, 8, PB.c("kuro", 1))
    cv.rect(7, 7, 24, 8, PB.c("glass", 1))
    cv.hline(9, 14, 7, PB.c("glass", 3))

    # 2. Cool-White 3/4 Roof Plane (y=9..18, x=4..27) + Yellow Student-Driver Topper Sign
    for y in range(9, 19):
        cv.set(4, y, PB.c("kuro", 0))
        cv.set(5, y, PB.c("blue", 4 if y <= 15 else 3))
        cv.set(26, y, PB.c("blue", 2))
        cv.set(27, y, PB.c("navy", 0))
        for x in range(6, 26):
            if y == 9:
                col = PB.c("white", 6 if x < 18 else 5)
            elif y == 18:
                col = PB.c("white", 6 if x < 18 else 4)
            elif x < 15:
                col = PB.c("coolwhite", 5)
            elif x < 21:
                col = PB.c("coolwhite", 4)
            else:
                col = PB.c("coolwhite", 3)
            cv.set(x, y, col)

    # Rooftop Yellow Student-Driver Topper Sign (x=10..21, y=11..15)
    # 14 warmY pixels -> ~1.4% warmY (<= 2.5%!)
    cv.rect(11, 12, 22, 16, PB.c("coolwhite", 1))      # Cast shadow on roof
    cv.hline(8, 23, 14, PB.c("steel", 3))              # Roof rack bar
    cv.frame(10, 11, 21, 15, PB.c("kuro", 0))
    cv.hline(11, 20, 12, PB.c("yellow", 4))
    cv.hline(11, 20, 13, PB.c("yellow", 3))
    cv.hline(11, 20, 14, PB.c("yellow", 2))
    for gx in (12, 14, 17, 19):
        cv.set(gx, 13, PB.c("navy", 0))                # Dark "교육" sign strokes
        cv.set(gx, 12, PB.c("steel", 5))               # Keeps warmY super crisp (~18px = 1.7%)

    # 3. Sloped Front Windshield (y=19..27, x=4..27) + Dual Auxiliary Learner Mirrors
    for y in range(19, 28):
        for x in range(4, 28):
            if x in (4, 27):
                col = PB.c("kuro", 0)
            elif x in (5, 26):
                col = PB.c("blue", 3 if x == 5 else 1)
            elif 8 <= x <= 12 and 23 <= y <= 25:
                col = PB.c("kuro", 2)                  # Instructor auxiliary brake/seat side
            elif 19 <= x <= 23 and 23 <= y <= 25:
                col = PB.c("steel", 4) if y == 24 else PB.c("blue", 3)  # Student steering wheel & seat
            else:
                diag = (x - 6) + (y - 19)
                if diag in (5, 6):
                    col = PB.c("glass", 6 if diag == 5 else 5)
                elif diag == 7:
                    col = PB.c("glass", 4)
                elif y <= 22:
                    col = PB.c("glass", 2)
                elif y <= 25:
                    col = PB.c("glass", 1)
                else:
                    col = PB.c("ink", 0)
            cv.set(x, y, col)
    cv.hline(7, 15, 26, PB.c("kuro", 0))
    cv.hline(17, 24, 26, PB.c("kuro", 0))
    cv.hline(5, 26, 27, PB.c("kuro", 0))

    # Dual learner side mirrors (with extra upper instructor spotter mirror on left x=1..3!)
    cv.set(2, 21, PB.c("blue", 4))
    cv.hline(1, 3, 22, PB.c("white", 6))
    cv.rect(1, 23, 3, 24, PB.c("kuro", 0))
    cv.set(29, 21, PB.c("blue", 3))
    cv.hline(28, 30, 22, PB.c("coolwhite", 4))
    cv.rect(28, 23, 30, 24, PB.c("kuro", 0))

    # 4. Two-Tone Cool-White Center Hood & Cobalt-Blue Fenders + Headlamps (y=28..42)
    for y in range(28, 43):
        lx = 3 if y >= 31 else 4
        rx = 28 if y >= 31 else 27
        for x in range(lx, rx + 1):
            if x in (lx, rx):
                col = PB.c("kuro", 0)
            elif y == 42:
                col = PB.c("navy", 0)
            elif y <= 36:
                # Cobalt outer fenders + cool-white center hood V-panel
                if x <= 9 or x >= 22:
                    col = PB.c("blue", 5 if (x < 10 and y <= 31) else (4 if x < 10 else 3))
                elif x in (10, 21):
                    col = PB.c("red", 3) if y in (33, 34) else PB.c("blue", 2)
                else:
                    col = PB.c("white", 6) if y == 28 else PB.c("coolwhite", 5 if x < 17 else 4)
            elif y <= 39:
                col = PB.c("blue", 3 if x < 16 else 2)
            else:
                col = PB.c("navy", 2 if x < 16 else 1)
            cv.set(x, y, col)

    # Hood "07" academy number badge (x=13..18, y=30..32)
    cv.frame(13, 30, 15, 32, PB.c("navy", 1))
    cv.hline(17, 19, 30, PB.c("navy", 1))
    cv.set(18, 31, PB.c("navy", 1))
    cv.set(17, 32, PB.c("navy", 1))

    # Crisp Angular Headlamps (x=4..9 & x=22..27, y=36..38) + Grille + White KR Plate
    for hx0, hx1 in ((4, 9), (22, 27)):
        cv.frame(hx0, 36, hx1, 38, PB.c("kuro", 0))
        cv.hline(hx0 + 1, hx1 - 1, 36, PB.c("white", 6))
        cv.rect(hx0 + 1, 37, hx1 - 1, 37, PB.c("glass", 6))
    cv.rect(10, 37, 21, 39, PB.c("kuro", 0))
    cv.hline(11, 20, 37, PB.c("steel", 5))
    cv.set(15, 38, PB.c("white", 6))
    cv.set(16, 38, PB.c("steel", 4))

    # Korean passenger/academy plate (x=11..20, y=40..41) + black corner bumper guards
    cv.hline(11, 20, 40, PB.c("white", 6))
    cv.hline(11, 20, 41, PB.c("coolwhite", 5))
    cv.set(11, 40, PB.c("blue", 4))
    cv.set(11, 41, PB.c("blue", 3))
    for dx in (13, 15, 17, 19):
        cv.set(dx, 41, PB.c("kuro", 1))
    cv.rect(4, 40, 6, 41, PB.c("kuro", 0))
    cv.rect(25, 40, 27, 41, PB.c("kuro", 0))

    # 5. Front Tires & Undercarriage (y=42..45)
    cv.rect(4, 42, 8, 45, PB.c("kuro", 0))
    cv.rect(5, 42, 7, 44, PB.c("kuro", 2))
    cv.rect(23, 42, 27, 45, PB.c("kuro", 0))
    cv.rect(24, 42, 26, 44, PB.c("kuro", 1))
    cv.rect(9, 43, 22, 44, PB.c("asphalt", 0))
    return cv


# ===========================================================================
# 7. mc-prop-kr-firetruck-r.png (96x32, 6x2, urban_class="bus-side", max_bias=42.0)
# "한국 119 소방펌프차(오른쪽 향함)" — crimson 119 fire engine R, warmY <= 2.5%
# ===========================================================================

def gen_firetruck_r() -> Canvas:
    cv = Canvas(96, 32)
    draw_ground_shadow_side(cv, 3, 92)

    # 1. Rooftop Equipment Deck, Silver Extension Ladder, Water Monitor & Lightbar (y=2..8)
    # Rear apparatus diamond-plate aluminum deck (x=5..59, y=4..8)
    cv.hline(6, 59, 4, PB.c("steel", 4))
    cv.rect(5, 5, 59, 7, PB.c("steel", 5))
    cv.hline(5, 59, 8, PB.c("white", 6))

    # Rooftop Silver Extension Ladder Rack (x=6..45, y=2..6)
    cv.hline(7, 46, 6, PB.c("kuro", 1))                # Ladder shadow on deck
    cv.hline(6, 45, 2, PB.c("white", 6))               # Top aluminum ladder rail
    cv.hline(6, 45, 5, PB.c("steel", 6))               # Bottom aluminum ladder rail
    for rx in range(8, 45, 4):
        cv.vline(rx, 3, 4, PB.c("steel", 5))
        cv.vline(rx + 1, 3, 4, PB.c("kuro", 1))
    cv.rect(6, 2, 7, 5, PB.c("red", 4))                # Safety ladder end-caps

    # Rooftop Water Monitor Cannon ("방수포", x=48..59, y=2..6)
    cv.rect(49, 4, 54, 6, PB.c("kuro", 1))
    cv.rect(50, 3, 53, 5, PB.c("steel", 4))
    cv.hline(53, 58, 2, PB.c("white", 6))              # Elevated monitor barrel
    cv.hline(53, 58, 3, PB.c("steel", 5))
    cv.vline(59, 2, 3, PB.c("yellow", 3))              # Brass nozzle tip (2px warmY)

    # Double Cab 3/4 Crimson Roof (x=61..88, y=4..8) + Red/Blue Emergency Lightbar (x=76..86, y=2..4)
    cv.hline(62, 86, 4, PB.c("maple", 2))
    cv.hline(61, 87, 5, PB.c("red", 5))
    cv.rect(61, 6, 88, 7, PB.c("red", 4))
    cv.hline(61, 89, 8, PB.c("red", 5))
    # Aerial "119" roof markings (x=66..72, y=5..6)
    for ax in (66, 68, 70, 71):
        cv.vline(ax, 5, 6, PB.c("white", 6))
    # Red/Blue Lightbar on cab roof (x=76..86, y=2..4)
    cv.hline(76, 86, 4, PB.c("kuro", 0))
    cv.rect(76, 2, 79, 3, PB.c("red", 5))
    cv.set(77, 2, PB.c("pink", 4))
    cv.rect(80, 2, 81, 3, PB.c("white", 6))
    cv.rect(82, 2, 86, 3, PB.c("blue", 4))
    cv.set(84, 2, PB.c("glass", 6))

    # 2. Rich Crimson Body & Double Crew Cab Shell (x=4..91, y=9..25)
    for y in range(9, 26):
        for x in range(4, 92):
            if x in (4, 91) or x == 60:
                col = PB.c("kuro", 0)
            elif y == 25:
                col = PB.c("kuro", 1) if x < 60 else PB.c("maple", 0)
            elif x >= 61 and y in (17, 18):
                # Crisp white horizontal "119" reflective stripe across double cab
                col = PB.c("white", 6) if y == 17 else PB.c("coolwhite", 5)
            elif y <= 12:
                col = PB.c("red", 4 if y == 9 else 3)
            elif y <= 20:
                col = PB.c("red", 3 if y <= 16 else 2)
            else:
                col = PB.c("maple", 2 if y <= 22 else 1)
            cv.set(x, y, col)

    # Bold white "119" strip on upper pump valence (x=21..35, y=10..12) + scene floodlights
    for wx in (22, 24, 27, 28, 29):
        cv.vline(wx, 10, 12, PB.c("white", 6))
    cv.set(27, 11, PB.c("red", 3))
    for lx in (13, 42):
        cv.frame(lx, 10, lx + 4, 12, PB.c("kuro", 0))
        cv.rect(lx + 1, 11, lx + 3, 11, PB.c("glass", 6))
        cv.set(lx + 1, 11, PB.c("white", 6))

    # 3. 3 Silver Aluminum Roll-Up Equipment Compartment Shutters (y=14..23) + Pump Control Panel
    for sx0, sx1 in ((7, 19), (22, 34), (37, 49)):
        cv.frame(sx0, 13, sx1, 24, PB.c("kuro", 0))
        for sy in range(14, 23):
            slat = PB.c("steel", 6) if sy % 2 == 0 else PB.c("coolwhite", 3)
            shade = PB.c("steel", 4) if sy % 2 == 0 else PB.c("steel", 2)
            cv.hline(sx0 + 1, sx1 - 2, sy, slat)
            cv.set(sx1 - 1, sy, shade)
        # Bottom chrome/yellow latch bar
        cv.hline(sx0 + 1, sx1 - 1, 23, PB.c("steel", 5))
        cv.set((sx0 + sx1) // 2, 23, PB.c("yellow", 4))

    # Dark Recessed Pump Gauge & Hose Valve Panel (x=51..58, y=13..23)
    cv.frame(51, 13, 58, 23, PB.c("kuro", 0))
    cv.rect(52, 14, 57, 22, PB.c("kuro", 1))
    cv.set(53, 15, PB.c("white", 6))                   # Pressure dials
    cv.set(55, 15, PB.c("teal", 4))
    cv.set(56, 15, PB.c("red", 4))
    cv.rect(53, 18, 54, 19, PB.c("steel", 6))          # Large hose intake coupling
    cv.rect(56, 18, 57, 19, PB.c("blue", 4))
    cv.hline(52, 57, 21, PB.c("steel", 4))

    # 4. Double Cab Windows (x=63..72 & x=75..84) + Upright Windshield (x=86..90) + Mirror
    for wx0, wx1 in ((63, 72), (75, 84)):
        cv.frame(wx0, 9, wx1, 15, PB.c("kuro", 0))
        for y in range(10, 15):
            for x in range(wx0 + 1, wx1):
                if (x - wx0) + (y - 10) in (3, 4):
                    cv.set(x, y, PB.c("glass", 6))
                elif y <= 12:
                    cv.set(x, y, PB.c("glass", 2))
                else:
                    cv.set(x, y, PB.c("glass", 1))
    cv.vline(73, 16, 24, PB.c("maple", 1))             # Crew door seam
    cv.hline(65, 66, 16, PB.c("steel", 6))             # Crew door handles
    cv.hline(76, 77, 16, PB.c("steel", 6))

    # Front cab windshield (x=86..90, y=9..16) & heavy bracket mirror (x=91..93, y=9..13)
    cv.frame(85, 9, 91, 16, PB.c("kuro", 0))
    for y in range(10, 16):
        for x in range(86, 91):
            cv.set(x, y, PB.c("glass", 5 if (x + y) == 98 else (3 if y <= 12 else 2)))
    cv.hline(91, 93, 9, PB.c("steel", 5))
    cv.vline(93, 10, 13, PB.c("kuro", 0))
    cv.set(92, 11, PB.c("steel", 6))

    # Heavy Front Grille, Rescue Bumper & Rear Chevron Step
    cv.rect(88, 19, 91, 24, PB.c("kuro", 0))
    cv.hline(89, 91, 19, PB.c("white", 6))             # Bi-LED headlamp
    cv.hline(89, 90, 20, PB.c("glass", 6))
    cv.set(89, 22, PB.c("blue", 5))                    # Front emergency strobe
    cv.set(90, 22, PB.c("red", 5))
    cv.rect(89, 23, 92, 25, PB.c("steel", 5))          # Heavy steel rescue bumper
    # Rear safety chevron & tail-lights (x=3..5, y=15..25)
    for ry in range(15, 24, 2):
        cv.set(4, ry, PB.c("white", 6))
        cv.set(4, ry + 1, PB.c("red", 5))
    cv.rect(3, 24, 5, 25, PB.c("steel", 4))

    # 5. Heavy-Duty Fire Apparatus Wheels (rear cx=21, front cx=78)
    draw_wheel_8px(cv, 21, style="fire", arch_col_top=PB.c("white", 6), arch_col_side=PB.c("steel", 4))
    draw_wheel_8px(cv, 78, style="fire", arch_col_top=PB.c("white", 6), arch_col_side=PB.c("steel", 4))
    return cv


# ===========================================================================
# 8. mc-prop-kr-ambulance-119-l.png (80x32, 5x2, urban_class="truck-side")
# "한국 119 특수구급차(왼쪽 향함)" — high-roof white 119 ambulance van L
# ===========================================================================

def gen_ambulance_119_l() -> Canvas:
    cv = Canvas(80, 32)
    draw_ground_shadow_side(cv, 4, 75)

    # 1. High-Roof Medical Module Cap & Integrated Red/Blue Lightbar Domes (y=2..8)
    cv.hline(15, 73, 3, PB.c("coolwhite", 2))
    cv.hline(13, 74, 4, PB.c("white", 6))
    cv.hline(12, 74, 5, PB.c("coolwhite", 5))
    cv.hline(11, 74, 6, PB.c("coolwhite", 4))
    cv.hline(10, 74, 7, PB.c("coolwhite", 5))
    cv.hline(9, 74, 8, PB.c("white", 6))

    # Front aero lightbar brow (x=11..20, y=2..4) + Rear warning beacons (x=69..74, y=2..4)
    cv.rect(11, 2, 14, 4, PB.c("red", 5))
    cv.set(12, 2, PB.c("pink", 4))
    cv.rect(15, 2, 16, 4, PB.c("white", 6))
    cv.rect(17, 2, 20, 4, PB.c("blue", 4))
    cv.set(18, 2, PB.c("glass", 6))
    cv.hline(11, 20, 5, PB.c("kuro", 0))

    cv.rect(69, 2, 71, 3, PB.c("blue", 4))
    cv.rect(72, 2, 74, 3, PB.c("red", 5))
    # Rooftop medical ventilator hatch (x=44..51, y=3..5) & side scene floodlamps
    cv.rect(44, 3, 51, 5, PB.c("steel", 4))
    cv.hline(45, 50, 3, PB.c("white", 6))
    for fx in (33, 58):
        cv.rect(fx, 6, fx + 3, 7, PB.c("glass", 6))
        cv.set(fx + 1, 6, PB.c("white", 6))

    # 2. Left-Facing Sloped Cab Nose (x=4..22) + High-Roof White Medical Box (x=23..75)
    for y in range(9, 26):
        lx = 10 - (y - 9) if y <= 14 else (5 if y == 15 else 4)
        for x in range(lx, 76):
            if x in (lx, 75):
                col = PB.c("kuro", 0)
            elif y == 25:
                col = PB.c("navy", 1) if x > 10 else PB.c("kuro", 0)
            elif y in (17, 18) and x >= 11:
                # Vivid 119 Crimson Emergency Reflective Stripe
                col = PB.c("red", 5 if y == 17 else 4)
            elif y == 19 and x >= 11:
                # Cobalt-Blue Secondary Emergency Reflective Stripe
                col = PB.c("blue", 4)
            elif y == 24 and 24 <= x <= 73:
                # Lower red/cobalt Battenburg safety sill
                col = PB.c("red", 4) if ((x // 4) % 2 == 0) else PB.c("blue", 4)
            elif y <= 16:
                col = PB.c("white", 6 if y == 9 else 5) if x < 45 else PB.c("coolwhite", 5)
            elif y <= 21:
                col = PB.c("coolwhite", 5 if y == 20 else 4)
            else:
                col = PB.c("coolwhite", 3)
            cv.set(x, y, col)

    # Sloped cab windshield (x=7..13, y=9..15) + driver window (x=14..21, y=9..15) + mirror
    for y in range(9, 16):
        lx = max(6, 11 - (y - 9))
        for x in range(lx, 22):
            if x in (lx, 13, 21) or y in (9, 15):
                col = PB.c("kuro", 0)
            elif (x + y) in (21, 29):
                col = PB.c("glass", 6)
            elif y <= 12:
                col = PB.c("glass", 3)
            else:
                col = PB.c("glass", 1)
            cv.set(x, y, col)
    cv.hline(5, 7, 13, PB.c("white", 6))
    cv.rect(5, 14, 6, 15, PB.c("kuro", 0))

    # 3. Tinted Medical Bay Window with Frosted Privacy Band (x=26..44, y=10..15)
    cv.frame(26, 10, 44, 15, PB.c("kuro", 0))
    for y in range(11, 15):
        for x in range(27, 44):
            if x == 35:
                col = PB.c("kuro", 1)
            elif y == 13:
                # Signature Korean 119 frosted white/ice privacy band
                col = PB.c("white", 6) if (x % 3 != 0) else PB.c("glass", 6)
            elif (x + y) in (40, 48):
                col = PB.c("glass", 5)
            elif y <= 12:
                col = PB.c("glass", 2)
            else:
                col = PB.c("glass", 1)
            cv.set(x, y, col)

    # Sliding medical door seam (x=25, x=45) + oxygen compartment door (x=64..70, y=20..23)
    cv.vline(25, 9, 23, PB.c("steel", 3))
    cv.vline(45, 9, 23, PB.c("steel", 3))
    cv.hline(42, 43, 16, PB.c("kuro", 1))
    cv.frame(64, 20, 70, 23, PB.c("steel", 3))
    cv.set(65, 21, PB.c("kuro", 1))

    # 4. Crisp Star-of-Life Cobalt-Blue Cross Emblem ("생명의 별", x=52..60, y=9..15)
    # 9x7 6-arm medical star + white Rod of Asclepius center
    star_rows = [
        "000111000",
        "011010110",
        "001111100",
        "011111110",
        "001111100",
        "011010110",
        "000111000",
    ]
    for dy, row in enumerate(star_rows):
        for dx, bit in enumerate(row):
            if bit == "1":
                c = PB.c("white", 6) if (dx == 4 and 1 <= dy <= 5) else PB.c("blue", 4 if dy <= 3 else 3)
                cv.set(52 + dx, 9 + dy, c)

    # Crisp White "119" Digits Breaking Across the Red/Blue Stripe (x=31..39, y=17..19)
    for wx in (31, 33, 35, 36, 37):
        cv.vline(wx, 17, 19, PB.c("white", 6))
    cv.set(36, 18, PB.c("red", 5))

    # Left front projector headlamp, grille strobes & rear tail-lamps
    cv.rect(4, 18, 7, 20, PB.c("white", 6))
    cv.rect(5, 19, 7, 20, PB.c("glass", 6))
    cv.set(5, 21, PB.c("red", 5))
    cv.set(6, 21, PB.c("blue", 5))
    cv.set(7, 22, PB.c("yellow", 4))
    cv.vline(74, 11, 16, PB.c("red", 4))
    cv.vline(74, 20, 22, PB.c("red", 5))
    cv.set(74, 21, PB.c("orange", 3))

    # 5. Heavy Van Alloy/Steel Wheels (front cx=16, rear cx=61)
    draw_wheel_8px(cv, 16, style="coach", arch_col_top=PB.c("coolwhite", 5), arch_col_side=PB.c("steel", 4))
    draw_wheel_8px(cv, 61, style="coach", arch_col_top=PB.c("coolwhite", 5), arch_col_side=PB.c("steel", 4))
    return cv


# ===========================================================================
# 9. mc-prop-kr-patrol-car-r.png (64x32, 4x2, urban_class="car-side")
# "한국 경찰 112 순찰차(오른쪽 향함)" — Korean National Police 112 sedan R
# ===========================================================================

def gen_patrol_car_r() -> Canvas:
    cv = Canvas(64, 32)
    draw_ground_shadow_side(cv, 4, 59)

    # 1. Rooftop V-Bar Red & Blue Police Lightbar (y=3..6, x=24..36)
    cv.hline(25, 35, 6, PB.c("kuro", 0))               # Black aerodynamic mounting pylon
    cv.hline(27, 33, 7, PB.c("steel", 2))
    # Rear/left crimson strobe wing (x=24..28, y=3..5)
    cv.rect(24, 3, 28, 5, PB.c("red", 4))
    cv.hline(25, 28, 3, PB.c("red", 5))
    cv.set(26, 4, PB.c("pink", 4))
    # Center white takedown/alley strobe module (x=29..31, y=3..5)
    cv.rect(29, 3, 31, 5, PB.c("white", 6))
    cv.set(30, 5, PB.c("steel", 4))
    # Front/right cobalt-blue strobe wing (x=32..36, y=3..5)
    cv.rect(32, 3, 36, 5, PB.c("blue", 4))
    cv.hline(32, 35, 3, PB.c("blue", 5))
    cv.set(34, 4, PB.c("glass", 6))

    # 2. Sleek Fastback White Roof (y=7..10), Hood (x=44..57, y=14..16) & Sky-Tinted Glass
    cv.hline(17, 37, 7, PB.c("coolwhite", 3))
    cv.hline(16, 38, 8, PB.c("white", 6))
    cv.hline(15, 39, 9, PB.c("coolwhite", 5))
    cv.hline(14, 40, 10, PB.c("white", 6))

    # Sky-Tinted Cabin Greenhouse (x=12..44, y=10..15)
    for y in range(10, 16):
        lx = 15 - (y - 10) // 2
        rx = 40 + (y - 10)
        for x in range(lx, rx + 1):
            if x in (lx, rx) or x == 28:
                col = PB.c("kuro", 0)
            elif x == 27:
                col = PB.c("steel", 4)                 # Interior prisoner partition cage bar
            else:
                diag = (x - lx) + (y - 10)
                if diag in (5, 6, 18, 19):
                    col = PB.c("glass", 6 if diag in (5, 18) else 5)
                elif diag in (7, 20):
                    col = PB.c("teal", 4)              # Crisp sky-tinted sheen
                elif y == 14 and x in (20, 21, 33, 34):
                    col = PB.c("navy", 2)              # Officer headrests
                elif y <= 12:
                    col = PB.c("glass", 3)
                else:
                    col = PB.c("glass", 2)
            cv.set(x, y, col)

    # Aerodynamic side mirror (x=41..43, y=14..15)
    cv.hline(41, 43, 14, PB.c("white", 6))
    cv.hline(41, 43, 15, PB.c("navy", 1))

    # 3/4 Pearl-White Hood Plane (x=44..57, y=14..16) with Police Crest + Trunk (x=5..12)
    cv.hline(44, 55, 14, PB.c("coolwhite", 4))
    cv.hline(45, 57, 15, PB.c("white", 6))
    cv.hline(46, 58, 16, PB.c("coolwhite", 5))
    cv.set(52, 15, PB.c("blue", 4))                    # Hood police eagle emblem
    cv.set(53, 15, PB.c("yellow", 4))
    cv.hline(6, 12, 14, PB.c("navy", 3))
    cv.hline(5, 12, 15, PB.c("blue", 4))

    # 3. Crisp White Body + Iconic Cobalt-Blue/Navy Diagonal Police Livery Swoosh (y=16..25)
    for y in range(16, 26):
        lx = 4
        rx = 58 if y == 16 else 59
        for x in range(lx, rx + 1):
            if x in (lx, rx):
                col = PB.c("kuro", 0)
            elif y == 25:
                col = PB.c("navy", 0)
            else:
                # Diagonal Korean National Police swoosh rises toward rear quarter (left -x)
                # At front door (x=38, y=23) -> rear C-pillar/trunk (x=8, y=16)
                sw = x + (y - 16) * 4
                if 20 <= sw <= 27:
                    col = PB.c("navy", 2 if y >= 21 else 3)
                elif 28 <= sw <= 36:
                    col = PB.c("blue", 4 if y <= 19 else 3)
                elif sw in (37, 38) and 17 <= y <= 22:
                    # Golden-amber Podori/eagle ribbon accent (~10px total -> warmY < 1.0%)
                    col = PB.c("yellow", 4 if sw == 37 else 3)
                elif y == 24:
                    col = PB.c("navy", 1)
                elif y == 16:
                    col = PB.c("white", 6)
                elif y <= 20:
                    col = PB.c("coolwhite", 5)
                elif y <= 22:
                    col = PB.c("coolwhite", 4)
                else:
                    col = PB.c("steel", 5)
            cv.set(x, y, col)

    # Door seam (x=28), handles & crisp "112" dark-navy door badge (x=33..39, y=17..19)
    cv.vline(28, 16, 23, PB.c("steel", 3))
    cv.hline(24, 25, 17, PB.c("steel", 4))
    cv.hline(30, 31, 17, PB.c("steel", 4))
    # "112" markings on white front door
    cv.vline(34, 17, 19, PB.c("navy", 1))
    cv.vline(36, 17, 19, PB.c("navy", 1))
    cv.hline(38, 39, 17, PB.c("navy", 1))
    cv.set(39, 18, PB.c("navy", 1))
    cv.hline(38, 39, 19, PB.c("navy", 1))

    # Sonata/Avante DRL & Projector Headlamp, Front Intake & Rear LED Tail-Lamp
    cv.hline(54, 59, 17, PB.c("white", 6))             # Signature DRL light signature
    cv.rect(56, 18, 59, 19, PB.c("glass", 6))
    cv.rect(56, 21, 59, 24, PB.c("kuro", 0))           # Aggressive dark lower intake
    cv.set(57, 22, PB.c("blue", 5))                    # Grille strobe
    cv.rect(4, 16, 8, 18, PB.c("red", 4))
    cv.hline(4, 7, 16, PB.c("red", 5))
    cv.set(6, 18, PB.c("white", 6))

    # 4. 8px 5-Spoke Alloy Patrol Wheels (cx=16, cx=48)
    draw_wheel_8px(cv, 16, style="sedan", arch_col_top=PB.c("coolwhite", 5), arch_col_side=PB.c("navy", 2))
    draw_wheel_8px(cv, 48, style="sedan", arch_col_top=PB.c("coolwhite", 5), arch_col_side=PB.c("steel", 4))
    return cv


def main() -> None:
    specs = [
        ("mc-prop-kr-express-bus-l.png",   gen_express_bus_l,   "bus-side",   30, 0.0,  3.0),
        ("mc-prop-kr-city-bus-blue-r.png", gen_city_bus_blue_r, "truck-side", 28, 0.0,  3.0),
        ("mc-prop-kr-bus-nose-a.png",      gen_bus_nose_a,      None,         28, 0.0,  3.0),
        ("mc-prop-kr-bus-nose-b.png",      gen_bus_nose_b,      None,         28, 0.0,  3.0),
        ("mc-prop-kr-edu-car-r.png",       gen_edu_car_r,       "car-side",   28, 0.0,  2.5),
        ("mc-prop-kr-edu-car-nose.png",    gen_edu_car_nose,    "car-nose",   26, 0.0,  2.5),
        ("mc-prop-kr-firetruck-r.png",     gen_firetruck_r,     "bus-side",   30, 42.0, 2.5),
        ("mc-prop-kr-ambulance-119-l.png", gen_ambulance_119_l, "truck-side", 28, 0.0,  3.0),
        ("mc-prop-kr-patrol-car-r.png",    gen_patrol_car_r,    "car-side",   28, 0.0,  3.0),
    ]
    for filename, builder, uclass, min_cols, max_bias, max_wy in specs:
        cv = builder()
        verify_piece(
            cv,
            filename,
            urban_class=uclass,
            min_colors=min_cols,
            max_bias=max_bias,
            max_wy=max_wy,
        )
    print(f"ALL {len(specs)} Worker K compound vehicle sprites verified!")


if __name__ == "__main__":
    main()
