#!/usr/bin/env python3
"""Wave 1 Korean Regional Cities — Worker K: Unified 3/4 Academy & Emergency Vehicles (5 sprites).

Pure 1-pass pixel-sculpted generator locked to `fable-city.json` (`pv=0`, `av=0`,
`pure_black=0`, `warmY <= 2.5..3.0%`), projecting horizontal academy & emergency
vehicles from the exact same 3/4 top-down camera as `wh_vqa_vehicles_nose.py` and
`wm_unified_buses_4dir.py`:
  - `mc-prop-kr-edu-car-r.png` (`64x32`, `4x2`, `urban_class="car-side"`):
      8px 3/4 roof top plane (`y=3..10`) with cobalt cant-rail borders + 3D yellow
      `"기능교육"` roof sign box (`y=1..5`) + 5px two-tone cobalt/white `"07"` hood top
      plane (`y=10..15`), pairing 1:1 with `mc-prop-kr-edu-car-nose.png` (`32x48`, `2x3`).
  - `mc-prop-kr-firetruck-r.png` (`96x32`, `6x2`, `urban_class="bus-side"`, `max_bias=42.0`):
      10px 3/4 fire-engine top deck (`y=2..11`) featuring double-cab crimson roof with
      full-width 3/4 red/white/blue lightbar, black diamond-plate hose bed top, water
      monitor cannon, and a 3D silver aluminum 2-section extension ladder rack lying
      visibly across the top deck above crimson side roll-up shutters (`y=12..24`).
  - `mc-prop-kr-ambulance-119-l.png` (`80x32`, `5x2`, `urban_class="truck-side"`):
      9px 3/4 high-roof medical box top plane (`y=2..10`) with foreshortened front aero
      lightbar brow, far & near rear corner roof beacons, 3D rooftop medical vent hatch,
      and 119 roof stripe/cross.
  - `mc-prop-kr-patrol-car-r.png` (`64x32`, `4x2`, `urban_class="car-side"`):
      8px 3/4 pearl-white roof top plane (`y=3..10`) with 3D V-shaped red/white/blue LED
      lightbar (`y=1..6`), 5px hood top plane with police eagle crest, and 112 livery.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from common import Canvas, PB, RGBA, SpriteReport, color_temp_stats, save_and_verify  # noqa: E402


# ===========================================================================
# Shared Primitives: Shadows, 8x8 Alloy/Apparatus Wheels & Gate Verification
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


def draw_nose_shadow_2step(
    cv: Canvas,
    x_left: int,
    x_right_body: int,
    y_top_shadow: int,
    y_bottom_tire: int,
) -> None:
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
    style: str = "sedan",
    arch_col_top: RGBA | None = None,
    arch_col_side: RGBA | None = None,
) -> None:
    """Sculpted flared wheel arch + 8x8 tire (y=22..29) + 4x4 multi-spoke rim."""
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

    if style == "fire":
        rim = [
            (PB.c("white", 6), PB.c("steel", 5), PB.c("steel", 6), PB.c("steel", 4)),
            (PB.c("steel", 6), PB.c("red", 3), PB.c("red", 4), PB.c("steel", 3)),
            (PB.c("steel", 5), PB.c("maple", 2), PB.c("steel", 6), PB.c("steel", 4)),
            (PB.c("steel", 4), PB.c("steel", 3), PB.c("steel", 5), PB.c("steel", 2)),
        ]
    elif style == "sedan":
        rim = [
            (PB.c("steel", 6), PB.c("white", 6), PB.c("steel", 5), PB.c("steel", 4)),
            (PB.c("white", 5), PB.c("kuro", 2), PB.c("steel", 6), PB.c("steel", 3)),
            (PB.c("steel", 5), PB.c("steel", 6), PB.c("kuro", 2), PB.c("steel", 4)),
            (PB.c("steel", 4), PB.c("steel", 3), PB.c("steel", 5), PB.c("steel", 2)),
        ]
    else:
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
    _, wy_pct = color_temp_stats(cv.img)
    if rep.unique_colors < min_colors:
        raise AssertionError(
            f"{filename} FAILED min_colors: {rep.unique_colors} < {min_colors}"
        )
    if wy_pct > max_wy:
        raise AssertionError(
            f"{filename} FAILED max_wy: warmY={wy_pct:.2f}% > {max_wy:.1f}%"
        )
    tw, th = cv.w // 16, cv.h // 16
    for ty in range(th):
        for tx in range(tw):
            cell = cv.img.crop((tx * 16, ty * 16, (tx + 1) * 16, (ty + 1) * 16))
            if cell.getbbox() is None:
                raise AssertionError(f"{filename} empty 16x16 tile cell ({tx}, {ty})")
    print(f"       min_colors>={min_colors} OK | cells={tw}x{th} full | sha256={rep.pixel_sha256}")
    return rep


# ===========================================================================
# 1. mc-prop-kr-edu-car-r.png (64x32, 4x2, urban_class="car-side", warmY<=2.5%)
# "한국 운전전문학원 기능교육 교습차(오른쪽 향함)" — pairs 1:1 with edu-car-nose!
# ===========================================================================

def gen_edu_car_r() -> Canvas:
    cv = Canvas(64, 32)
    draw_ground_shadow_side(cv, 4, 59)

    # 1. 8px 3/4 Academy Sedan Roof Top Plane (y=3..10, x=15..40) — matches edu-car-nose 1:1!
    cv.hline(17, 38, 3, PB.c("kuro", 0))                # Far-north roof contour
    cv.hline(16, 39, 4, PB.c("blue", 4))                # Far cobalt cant-rail border
    for wy in range(5, 9):
        cv.hline(15, 40, wy, PB.c("white", 6) if wy == 5 else PB.c("coolwhite", 5 if wy <= 7 else 4))
    cv.hline(15, 40, 9, PB.c("blue", 4))                # Near cobalt cant-rail border
    cv.hline(15, 40, 10, PB.c("white", 6))              # Crisp near roof header highlight

    # Transverse silver roof-rack bar across 3/4 roof plane (x=27..28, y=4..9)
    cv.vline(27, 4, 9, PB.c("steel", 5))
    cv.vline(28, 4, 9, PB.c("steel", 3))

    # 3D Yellow "기능교육" Roof Topper Sign Box centered ON the 3/4 roof plane (x=23..33, y=2..6 + shadow y=7)
    cv.hline(25, 34, 7, PB.c("coolwhite", 2))           # Cast shadow inside cool-white roof top!
    cv.frame(23, 2, 33, 6, PB.c("kuro", 0))
    cv.hline(24, 32, 3, PB.c("yellow", 4))              # Sunlit 3/4 top lid of sign box
    cv.hline(24, 32, 4, PB.c("yellow", 3))              # Front-south vertical sign face
    cv.hline(24, 32, 5, PB.c("yellow", 2))
    # Crisp dark "기능교육" glyph strokes inside sign face (~16px yellow -> ~1.3% warmY <= 2.5%!)
    for gx in (25, 27, 29, 31):
        cv.set(gx, 4, PB.c("navy", 0))
        cv.set(gx, 3, PB.c("steel", 5))

    # 2. Orthographic 3/4 Sloped Windshield (x=40..47, y=4..14) & Rear Glass (x=10..16, y=4..14)
    for wy in range(4, 15):
        dy = wy - 4
        # Front 3/4 windshield parallelogram (40, 4..10) -> (47, 10..14)
        wx0 = 40 if wy <= 9 else 41 + (wy - 10)
        wx1 = min(47, 41 + (dy * 2) // 3)
        cv.set(wx0, wy, PB.c("blue", 4) if wy >= 10 else PB.c("kuro", 0))
        for wx in range(wx0 + 1, wx1 + 1):
            rel = (wx - 41) + (dy // 2)
            if rel in (2, 3):
                col = PB.c("glass", 6 if rel == 2 else 5)
            elif wx == wx1 and wy >= 10:
                col = PB.c("ink", 0)
            else:
                col = PB.c("glass", 2 if wy <= 9 else 1)
            cv.set(wx, wy, col)
        cv.set(wx1 + 1, wy, PB.c("kuro", 0))

        # Rear 3/4 sloped sedan backlight glass (x=10..16, y=4..13)
        rx0 = max(10, 15 - (dy * 2) // 3)
        rx1 = 15 if wy <= 9 else 14 - (wy - 10) // 2
        if rx0 <= rx1:
            cv.set(rx0 - 1, wy, PB.c("kuro", 0))
            for wx in range(rx0, rx1 + 1):
                cv.set(wx, wy, PB.c("glass", 4 if (wx + wy) % 5 == 0 else (2 if wy <= 9 else 1)))
            cv.set(rx1 + 1, wy, PB.c("blue", 4) if wy >= 10 else PB.c("kuro", 0))

    # Side Cabin Windows with Student & Instructor Headrests (x=15..44, y=11..15)
    for wy in range(11, 15):
        cv.hline(14, 41 + (wy - 11), wy, PB.c("kuro", 0))
    for wx0, wx1, gx, hx in ((16, 27, 19, 20), (30, 41, 33, 34)):
        for wy in range(11, 15):
            for wx in range(wx0, wx1 + 1):
                rel = (wx - gx) + (wy - 11)
                if rel in (0, 1):
                    col = PB.c("glass", 6 if rel == 0 else 4)
                elif wy in (13, 14) and hx <= wx <= hx + 1:
                    col = PB.c("coolwhite", 4) if wy == 13 else PB.c("blue", 3)
                else:
                    col = PB.c("glass", 2 if wy <= 12 else 1)
                cv.set(wx, wy, col)
    cv.hline(14, 45, 15, PB.c("steel", 6))

    # Dual Instructor Spotter + Student Side Mirrors (x=41..44, y=13..15 — matches edu-car-nose!)
    cv.set(42, 13, PB.c("blue", 4))
    cv.hline(41, 44, 14, PB.c("white", 6))
    cv.hline(41, 44, 15, PB.c("kuro", 0))

    # 3. 5px 3/4 Two-Tone Hood Top Plane (x=46..58, y=10..15) & Cobalt Rear Trunk Deck (x=4..13, y=11..15)
    # Matches edu-car-nose 100%: Cobalt outer fenders + clean Cool-White center hood panel!
    cv.hline(48, 56, 10, PB.c("kuro", 0))               # Far-north hood contour
    cv.hline(47, 57, 11, PB.c("blue", 5))               # Far cobalt fender strip
    cv.hline(47, 58, 12, PB.c("white", 6))              # Cool-white center hood top plane (3px wide!)
    cv.hline(47, 58, 13, PB.c("coolwhite", 5))
    cv.hline(47, 58, 14, PB.c("coolwhite", 4))
    cv.hline(46, 58, 15, PB.c("blue", 5))               # Near sunlit cobalt fender crown ridge
    # Crisp compact "07" emblem on white center hood top plane (x=51..54, y=13)
    cv.set(51, 13, PB.c("navy", 2))
    cv.set(52, 13, PB.c("navy", 2))
    cv.set(54, 13, PB.c("navy", 2))
    cv.set(57, 10, PB.c("kuro", 0))
    cv.set(58, 11, PB.c("kuro", 0))
    cv.vline(59, 12, 15, PB.c("kuro", 0))
    cv.set(58, 12, PB.c("glass", 6))                    # Far-right corner headlamp peek

    # 5px 3/4 Cobalt-Blue Rear Trunk Deck Top Plane (x=4..12, y=11..15)
    cv.hline(6, 10, 11, PB.c("kuro", 0))
    cv.hline(5, 11, 12, PB.c("blue", 5))
    cv.hline(5, 12, 13, PB.c("blue", 4))
    cv.hline(4, 13, 14, PB.c("blue", 5))
    cv.hline(4, 13, 15, PB.c("tile", 6))                # Sunlit rear decklid crease
    cv.set(4, 12, PB.c("red", 4))                       # Far-left tail corner peek
    cv.set(4, 13, PB.c("kuro", 0))

    # 4. Cool-White & Cobalt-Blue Two-Tone Academy Side Body + "07" Fleet Badge (y=16..25)
    for y in range(16, 26):
        for x in range(4, 60):
            if x in (4, 59):
                col = PB.c("kuro", 0)
            elif y == 25:
                col = PB.c("navy", 0)
            elif x <= 14 or x >= 45:
                if y == 16:
                    col = PB.c("blue", 4)
                elif y <= 19:
                    col = PB.c("blue", 3)
                elif y <= 22:
                    col = PB.c("navy", 3)
                else:
                    col = PB.c("navy", 2)
            else:
                if y == 16:
                    col = PB.c("coolwhite", 5)
                elif y == 20:
                    col = PB.c("blue", 4)
                elif y == 21:
                    col = PB.c("red", 3)
                elif y <= 19:
                    col = PB.c("coolwhite", 4)
                elif y == 22:
                    col = PB.c("coolwhite", 3)
                elif y == 23:
                    col = PB.c("steel", 5)
                else:
                    col = PB.c("navy", 2)
            cv.set(x, y, col)

    cv.vline(28, 16, 23, PB.c("steel", 3))
    cv.hline(24, 26, 17, PB.c("white", 6))
    cv.hline(30, 31, 17, PB.c("white", 6))
    # Bold "07" academy door number (x=33..39, y=17..19)
    cv.frame(33, 17, 35, 19, PB.c("navy", 1))
    cv.set(34, 18, PB.c("white", 6))
    cv.hline(37, 39, 17, PB.c("navy", 1))
    cv.set(39, 18, PB.c("navy", 1))
    cv.set(38, 19, PB.c("navy", 1))

    # Lamps + black learner rubber corner bumper guards
    cv.rect(4, 16, 7, 18, PB.c("red", 4))
    cv.set(5, 16, PB.c("red", 5))
    cv.set(6, 18, PB.c("white", 6))
    cv.rect(56, 16, 59, 18, PB.c("white", 6))
    cv.rect(56, 17, 58, 18, PB.c("glass", 6))
    cv.rect(4, 21, 6, 23, PB.c("kuro", 0))
    cv.rect(57, 21, 59, 23, PB.c("kuro", 0))

    # 5. 8x8 Sedan Alloy Wheels (cx=16, 48, y=22..29)
    draw_wheel_8px(cv, 16, style="sedan", arch_col_top=PB.c("blue", 4), arch_col_side=PB.c("navy", 2))
    draw_wheel_8px(cv, 48, style="sedan", arch_col_top=PB.c("blue", 4), arch_col_side=PB.c("navy", 2))
    return cv


# ===========================================================================
# 2. mc-prop-kr-edu-car-nose.png (32x48, 2x3, urban_class="car-nose", warmY<=2.5%)
# "한국 운전전문학원 기능교육 교습차(정면)" — 3/4 vertical twin of edu-car-r!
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

    # 2. Cool-White 3/4 Roof Plane + Cobalt Cant-Rails + 1px Side-Glass Peek (y=9..18, x=4..27)
    for y in range(9, 19):
        cv.set(4, y, PB.c("kuro", 0))
        cv.set(5, y, PB.c("glass", 2) if 11 <= y <= 17 else PB.c("blue", 4))  # 1px side-window reveal
        cv.set(6, y, PB.c("blue", 4 if y <= 15 else 3))                       # Left cobalt cant-rail
        cv.set(25, y, PB.c("blue", 3 if y <= 15 else 2))                      # Right cobalt cant-rail
        cv.set(26, y, PB.c("navy", 1))
        cv.set(27, y, PB.c("kuro", 0))
        for x in range(7, 25):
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

    # Rooftop Yellow "기능교육" Topper Sign Box + Silver Roof-Rack Bar (x=10..21, y=11..15)
    cv.rect(11, 12, 22, 16, PB.c("coolwhite", 2))
    cv.hline(7, 24, 14, PB.c("steel", 4))
    cv.frame(10, 11, 21, 15, PB.c("kuro", 0))
    cv.hline(11, 20, 12, PB.c("yellow", 4))
    cv.hline(11, 20, 13, PB.c("yellow", 3))
    cv.hline(11, 20, 14, PB.c("yellow", 2))
    for gx in (12, 14, 17, 19):
        cv.set(gx, 13, PB.c("navy", 0))
        cv.set(gx, 12, PB.c("steel", 5))

    # 3. Sloped Front Windshield (y=19..27, x=4..27) + Dual Auxiliary Learner Mirrors
    for y in range(19, 28):
        for x in range(4, 28):
            if x in (4, 27):
                col = PB.c("kuro", 0)
            elif x in (5, 26):
                col = PB.c("blue", 4 if x == 5 else 2)
            elif 8 <= x <= 12 and 23 <= y <= 25:
                col = PB.c("kuro", 2)
            elif 19 <= x <= 23 and 23 <= y <= 25:
                col = PB.c("steel", 4) if y == 24 else PB.c("blue", 3)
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

    # Dual learner side mirrors (auxiliary instructor spotter mirror on top!)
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

    # Hood "07" academy number badge (x=13..19, y=30..32)
    cv.frame(13, 30, 15, 32, PB.c("navy", 1))
    cv.hline(17, 19, 30, PB.c("navy", 1))
    cv.set(18, 31, PB.c("navy", 1))
    cv.set(17, 32, PB.c("navy", 1))

    for hx0, hx1 in ((4, 9), (22, 27)):
        cv.frame(hx0, 36, hx1, 38, PB.c("kuro", 0))
        cv.hline(hx0 + 1, hx1 - 1, 36, PB.c("white", 6))
        cv.rect(hx0 + 1, 37, hx1 - 1, 37, PB.c("glass", 6))
    cv.rect(10, 37, 21, 39, PB.c("kuro", 0))
    cv.hline(11, 20, 37, PB.c("steel", 5))
    cv.set(15, 38, PB.c("white", 6))
    cv.set(16, 38, PB.c("steel", 4))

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
# 3. mc-prop-kr-firetruck-r.png (96x32, 6x2, urban_class="bus-side", max_bias=42.0)
# "한국 119 소방펌프차(오른쪽 향함)" — 10px 3/4 top deck + diamond hose bed + 3D ladder!
# ===========================================================================

def gen_firetruck_r() -> Canvas:
    cv = Canvas(96, 32)
    draw_ground_shadow_side(cv, 3, 92)

    # 1. 10px 3/4 Fire-Engine Top Deck (y=2..11): Hose Bed + 3D Ladder Rack + Cab Lightbar!
    # (a) Rear Apparatus Black Diamond-Plate Hose Bed Top Plane (x=5..60, y=2..11)
    cv.hline(6, 59, 2, PB.c("kuro", 0))                 # Far-north apparatus contour
    cv.hline(5, 59, 3, PB.c("steel", 6))                # Far brushed-aluminum coping rail
    for wy in range(4, 10):
        for wx in range(5, 60):
            if wx in (5, 59):
                col = PB.c("steel", 3)
            elif 48 <= wx <= 58 and wy in (7, 8):
                # Packed crimson/white canvas supply fire hose folds in rear hose bed!
                col = PB.c("red", 3) if wy == 7 else PB.c("coolwhite", 4)
            else:
                # Textured black/dark-slate diamond-plate apparatus bed
                col = PB.c("asphalt", 2) if (wx + wy) % 3 == 0 else PB.c("kuro", 1 if wy <= 7 else 0)
            cv.set(wx, wy, col)
    cv.hline(5, 59, 10, PB.c("white", 6))               # Near sunlit aluminum diamond-plate coping
    cv.hline(5, 59, 11, PB.c("red", 5))                 # Upper crimson body bevel

    # 3D Silver Aluminum 2-Section Extension Ladder Rack lying flat across 3/4 top deck (x=7..46, y=4..9)
    cv.hline(8, 47, 9, PB.c("kuro", 0))                 # Cast shadow of ladder rack on hose bed
    cv.hline(7, 46, 4, PB.c("white", 6))                # Far aluminum ladder beam
    cv.hline(7, 46, 6, PB.c("steel", 4))                # Nested inner fly-section rail
    cv.hline(7, 46, 8, PB.c("white", 6))                # Near aluminum ladder beam (top edge)
    cv.hline(7, 46, 9, PB.c("steel", 4))                # Near beam 3D vertical thickness
    for rx in range(10, 44, 4):
        cv.vline(rx, 5, 7, PB.c("coolwhite", 5))        # Aluminum rungs spanning across 3/4 width
        cv.vline(rx + 1, 5, 7, PB.c("kuro", 0))         # Crisp rung shadow
    # Crimson safety end-caps on ladder tips
    cv.rect(7, 4, 8, 8, PB.c("red", 5))
    cv.rect(45, 4, 46, 8, PB.c("red", 4))

    # 3D Rooftop Water Monitor Cannon ("방수포", x=49..58, y=2..7)
    cv.rect(50, 4, 54, 7, PB.c("kuro", 0))
    cv.rect(50, 3, 53, 6, PB.c("steel", 5))
    cv.hline(53, 58, 3, PB.c("white", 6))               # Elevated silver monitor barrel
    cv.hline(53, 58, 4, PB.c("steel", 4))
    cv.vline(59, 3, 4, PB.c("yellow", 4))               # Brass fog nozzle (2px warmY)

    # (b) Double Crew Cab 3/4 Crimson Roof Top Plane (x=61..89, y=2..11)
    cv.hline(62, 87, 2, PB.c("kuro", 0))
    for wy in range(3, 10):
        rx = 88 if wy <= 5 else 89
        for wx in range(61, rx + 1):
            if wx == 61:
                col = PB.c("maple", 1)
            elif wy == 3:
                col = PB.c("red", 4)
            elif wy <= 6:
                col = PB.c("red", 3)
            else:
                col = PB.c("maple", 3) if wx < 76 else PB.c("maple", 2)
            cv.set(wx, wy, col)
    cv.hline(61, 89, 10, PB.c("red", 4))
    cv.hline(61, 89, 11, PB.c("white", 6))              # Crisp cab roof drip-rail highlight

    # White "119" aerial roof markings painted on 3/4 crimson cab roof (x=65..72, y=5..8)
    cv.vline(65, 5, 8, PB.c("white", 6))
    cv.vline(67, 5, 8, PB.c("white", 6))
    cv.frame(69, 5, 72, 6, PB.c("white", 6))
    cv.vline(72, 5, 8, PB.c("white", 6))

    # Full-Width 3/4 Emergency Lightbar spanning across cab roof (x=77..84, y=1..9)
    cv.rect(78, 2, 85, 9, PB.c("maple", 1))             # Lightbar shadow on cab roof
    cv.frame(77, 1, 84, 8, PB.c("kuro", 0))
    # Far ruby-red strobe wing (y=2..3)
    cv.rect(78, 2, 83, 3, PB.c("red", 3))
    cv.hline(79, 82, 2, PB.c("red", 4))
    cv.set(80, 2, PB.c("pink", 5))
    # Center white takedown LED bar (y=4..5)
    cv.rect(78, 4, 83, 5, PB.c("white", 6))
    cv.hline(78, 83, 5, PB.c("steel", 5))
    # Near cobalt-blue strobe wing (y=6..7)
    cv.rect(78, 6, 83, 7, PB.c("blue", 4))
    cv.hline(79, 82, 6, PB.c("blue", 5))
    cv.set(80, 6, PB.c("glass", 6))

    # 2. Crimson Body & Double Crew Cab Shell (x=4..91, y=12..25)
    for y in range(12, 26):
        for x in range(4, 92):
            if x in (4, 91) or x == 60:
                col = PB.c("kuro", 0)
            elif y == 25:
                col = PB.c("kuro", 1) if x < 60 else PB.c("maple", 0)
            elif x >= 61 and y in (18, 19):
                col = PB.c("white", 6) if y == 18 else PB.c("coolwhite", 5)
            elif y <= 14:
                col = PB.c("red", 4 if y == 12 else 3)
            elif y <= 20:
                col = PB.c("red", 3 if y <= 17 else 2)
            else:
                col = PB.c("maple", 2 if y <= 22 else 1)
            cv.set(x, y, col)

    # Upper apparatus valence: "119" badge + 2 halogen/LED scene floodlamps (y=12..13)
    for lx in (12, 42):
        cv.rect(lx, 12, lx + 4, 13, PB.c("kuro", 0))
        cv.hline(lx + 1, lx + 3, 12, PB.c("white", 6))
        cv.hline(lx + 1, lx + 3, 13, PB.c("glass", 6))
    for wx in (25, 27, 29, 30):
        cv.vline(wx, 12, 13, PB.c("white", 6))

    # 3. 3 Silver Aluminum Roll-Up Equipment Compartment Shutters (y=14..23) + Pump Gauge Panel
    for sx0, sx1 in ((7, 19), (22, 34), (37, 49)):
        cv.frame(sx0, 14, sx1, 24, PB.c("kuro", 0))
        for sy in range(15, 23):
            slat = PB.c("steel", 6) if sy % 2 == 1 else PB.c("coolwhite", 3)
            shade = PB.c("steel", 4) if sy % 2 == 1 else PB.c("steel", 2)
            cv.hline(sx0 + 1, sx1 - 2, sy, slat)
            cv.set(sx1 - 1, sy, shade)
        cv.hline(sx0 + 1, sx1 - 1, 23, PB.c("steel", 5))
        cv.set((sx0 + sx1) // 2, 23, PB.c("yellow", 4))

    cv.frame(51, 14, 58, 23, PB.c("kuro", 0))
    cv.rect(52, 15, 57, 22, PB.c("kuro", 1))
    cv.set(53, 16, PB.c("white", 6))
    cv.set(55, 16, PB.c("teal", 4))
    cv.set(56, 16, PB.c("red", 4))
    cv.rect(53, 19, 54, 20, PB.c("steel", 6))
    cv.rect(56, 19, 57, 20, PB.c("blue", 4))
    cv.hline(52, 57, 22, PB.c("steel", 4))

    # 4. Double Cab Side Windows (y=12..17) + 3/4 Front Cab Windshield (x=85..91, y=5..17) + Mirror
    for wx0, wx1 in ((63, 72), (75, 83)):
        cv.frame(wx0, 12, wx1, 17, PB.c("kuro", 0))
        for y in range(13, 17):
            for x in range(wx0 + 1, wx1):
                if (x - wx0) + (y - 13) in (3, 4):
                    cv.set(x, y, PB.c("glass", 6))
                elif y <= 14:
                    cv.set(x, y, PB.c("glass", 2))
                else:
                    cv.set(x, y, PB.c("glass", 1))
    cv.vline(73, 18, 24, PB.c("maple", 1))
    cv.hline(65, 66, 18, PB.c("steel", 6))
    cv.hline(76, 77, 18, PB.c("steel", 6))

    # Wraparound 3/4 cab front windshield (x=85..91, y=5..17) & heavy bracket mirror (x=91..93, y=10..14)
    for y in range(5, 18):
        lx = 88 if y <= 7 else (87 if y <= 10 else 85)
        rx = 90 if y <= 8 else 91
        cv.set(lx, y, PB.c("kuro", 0))
        for x in range(lx + 1, rx):
            cv.set(x, y, PB.c("glass", 6 if (x + y) % 5 == 0 else (3 if y <= 13 else 2)))
        cv.set(rx, y, PB.c("kuro", 0))
    cv.hline(91, 93, 10, PB.c("steel", 5))
    cv.vline(93, 11, 14, PB.c("kuro", 0))
    cv.set(92, 12, PB.c("white", 6))

    # Heavy Front Grille, Bi-LED Headlamp, Rescue Bumper & Rear Chevron
    cv.rect(88, 20, 91, 24, PB.c("kuro", 0))
    cv.hline(89, 91, 20, PB.c("white", 6))
    cv.hline(89, 90, 21, PB.c("glass", 6))
    cv.set(89, 22, PB.c("blue", 5))
    cv.set(90, 22, PB.c("red", 5))
    cv.rect(89, 23, 92, 25, PB.c("steel", 5))
    for ry in range(15, 24, 2):
        cv.set(4, ry, PB.c("white", 6))
        cv.set(4, ry + 1, PB.c("red", 5))
    cv.rect(3, 24, 5, 25, PB.c("steel", 4))

    # 5. 8x8 Fire Apparatus Wheels (rear cx=21, front cx=78, y=22..29)
    draw_wheel_8px(cv, 21, style="fire", arch_col_top=PB.c("white", 6), arch_col_side=PB.c("steel", 4))
    draw_wheel_8px(cv, 78, style="fire", arch_col_top=PB.c("white", 6), arch_col_side=PB.c("steel", 4))
    return cv


# ===========================================================================
# 4. mc-prop-kr-ambulance-119-l.png (80x32, 5x2, urban_class="truck-side")
# "한국 119 특수구급차(왼쪽 향함)" — 9px 3/4 high-roof medical top plane + beacons!
# ===========================================================================

def gen_ambulance_119_l() -> Canvas:
    cv = Canvas(80, 32)
    draw_ground_shadow_side(cv, 4, 75)

    # 1. 9px 3/4 High-Roof Medical Box Top Plane (y=2..10, x=13..75)
    cv.hline(16, 73, 2, PB.c("kuro", 0))                # Far-north high-roof contour
    for wy in range(3, 10):
        lx = 15 if wy == 3 else (14 if wy <= 5 else 13)
        for wx in range(lx, 75):
            if wy == 3:
                col = PB.c("white", 6)
            elif wy <= 6:
                col = PB.c("coolwhite", 5)
            elif wy <= 8:
                col = PB.c("coolwhite", 4)
            else:
                col = PB.c("coolwhite", 3)
            cv.set(wx, wy, col)
    cv.hline(13, 74, 10, PB.c("white", 6))              # Crisp near high-roof cant-rail lip
    cv.vline(75, 3, 10, PB.c("kuro", 0))

    # Foreshortened Front Aero Emergency Lightbar Brow integrated into curved front high-roof cap (x=13..19, y=2..9)
    cv.frame(13, 2, 19, 9, PB.c("kuro", 0))
    # Far cobalt-blue strobe dome (y=3..4)
    cv.rect(14, 3, 18, 4, PB.c("blue", 4))
    cv.hline(15, 17, 3, PB.c("glass", 6))
    # Center white emergency takedown bar (y=5..6)
    cv.rect(14, 5, 18, 6, PB.c("white", 6))
    # Near vivid crimson strobe dome (y=7..8)
    cv.rect(14, 7, 18, 8, PB.c("red", 3))
    cv.hline(15, 17, 7, PB.c("red", 5))

    # Foreshortened Far & Near Rear Corner Roof Warning Beacons (x=70..74, y=2..4 & y=7..9)
    cv.frame(70, 2, 74, 4, PB.c("kuro", 0))
    cv.rect(71, 2, 73, 3, PB.c("blue", 4))
    cv.set(72, 2, PB.c("glass", 6))
    cv.frame(70, 7, 74, 9, PB.c("kuro", 0))
    cv.rect(71, 8, 73, 9, PB.c("red", 3))
    cv.set(72, 8, PB.c("red", 5))

    # 3D Rooftop Medical Ventilator / Solar Hatch on center of roof plane (x=32..42, y=4..8)
    cv.rect(33, 5, 43, 9, PB.c("coolwhite", 2))         # Hatch drop shadow on roof
    cv.frame(32, 4, 42, 8, PB.c("steel", 3))
    cv.hline(33, 41, 5, PB.c("white", 6))
    cv.rect(33, 6, 41, 7, PB.c("coolwhite", 5))
    cv.hline(35, 39, 6, PB.c("kuro", 1))               # Recessed exhaust louver

    # 119 Roof Aerial Identification Stripe & Vivid Crimson Medical Cross on 3/4 Top Plane (x=48..64, y=4..8)
    cv.rect(50, 4, 52, 8, PB.c("red", 3))              # Vertical arm of roof cross
    cv.rect(48, 5, 54, 7, PB.c("red", 3))              # Horizontal arm of roof cross
    cv.hline(49, 53, 5, PB.c("red", 4))
    cv.vline(59, 4, 8, PB.c("red", 3))                 # Transverse 119 roof band
    cv.vline(60, 4, 8, PB.c("red", 4))
    cv.vline(62, 4, 8, PB.c("blue", 4))

    # Side scene floodlights along upper cant-rail (x=27..30 & x=58..61, y=9..10)
    for fx in (27, 58):
        cv.rect(fx, 9, fx + 3, 10, PB.c("kuro", 0))
        cv.hline(fx + 1, fx + 2, 10, PB.c("glass", 6))

    # 2. 3/4 Sloped Cab Windshield (x=8..14, y=8..15) + 5px Cab Hood Nose (x=4..11, y=11..16)
    for wy in range(8, 15):
        dy = wy - 8
        wx0 = max(8, 12 - (dy * 2) // 3)
        wx1 = 13 if wy <= 10 else 14
        cv.set(wx0 - 1, wy, PB.c("kuro", 0))
        for wx in range(wx0, wx1 + 1):
            cv.set(wx, wy, PB.c("glass", 6 if (wx + wy) % 5 == 0 else (3 if wy <= 11 else 1)))

    # 5px 3/4 White Cab Hood Nose with Crimson Chevron (x=4..11, y=11..16)
    cv.hline(6, 9, 11, PB.c("kuro", 0))
    cv.hline(5, 10, 12, PB.c("white", 6))
    cv.hline(4, 11, 13, PB.c("coolwhite", 5))
    cv.hline(5, 9, 13, PB.c("red", 3))                 # Vivid 119 crimson hood chevron on 3/4 top!
    cv.hline(4, 11, 14, PB.c("coolwhite", 4))
    cv.hline(4, 11, 15, PB.c("white", 6))
    cv.vline(3, 13, 16, PB.c("kuro", 0))

    # 3. High-Roof White Medical Box Side & Emergency Reflective Livery (y=11..25, x=4..75)
    for y in range(11, 26):
        lx = 13 if y <= 14 else 4
        for x in range(lx, 76):
            if x in (4, 75):
                col = PB.c("kuro", 0)
            elif y == 25:
                col = PB.c("navy", 1) if x > 10 else PB.c("kuro", 0)
            elif y in (18, 19) and x >= 10:
                col = PB.c("red", 4 if y == 18 else 3)
            elif y == 20 and x >= 10:
                col = PB.c("blue", 4)
            elif y == 24 and 24 <= x <= 73:
                col = PB.c("red", 3) if ((x // 4) % 2 == 0) else PB.c("blue", 4)
            elif y <= 17:
                col = PB.c("coolwhite", 5 if y == 11 else 4) if x < 48 else PB.c("coolwhite", 4)
            else:
                col = PB.c("coolwhite", 4 if y == 21 else 3)
            cv.set(x, y, col)

    # Driver cab side window (x=15..22, y=11..16) + cab mirror (x=6..9, y=14..15)
    cv.frame(15, 11, 22, 16, PB.c("kuro", 0))
    for y in range(12, 16):
        for x in range(16, 22):
            cv.set(x, y, PB.c("glass", 6 if (x + y) == 30 else (2 if y <= 13 else 1)))
    cv.hline(6, 8, 14, PB.c("white", 6))
    cv.rect(6, 15, 8, 16, PB.c("kuro", 0))

    # Tinted Medical Bay Window with Korean 119 Frosted Privacy Band (x=26..44, y=11..16)
    cv.frame(26, 11, 44, 16, PB.c("kuro", 0))
    for y in range(12, 16):
        for x in range(27, 44):
            if x == 35:
                col = PB.c("kuro", 1)
            elif y == 14:
                col = PB.c("white", 6) if (x % 3 != 0) else PB.c("glass", 6)
            elif (x + y) in (41, 49):
                col = PB.c("glass", 5)
            else:
                col = PB.c("glass", 2 if y <= 13 else 1)
            cv.set(x, y, col)

    cv.vline(24, 11, 23, PB.c("steel", 3))
    cv.vline(45, 11, 23, PB.c("steel", 3))
    cv.hline(42, 43, 17, PB.c("kuro", 1))
    cv.frame(64, 21, 70, 23, PB.c("steel", 3))
    cv.set(65, 22, PB.c("kuro", 1))

    # Crisp Star-of-Life Cobalt-Blue Cross Emblem ("생명의 별", x=52..60, y=11..17)
    star_rows = (
        "000111000",
        "011010110",
        "001111100",
        "011111110",
        "001111100",
        "011010110",
        "000111000",
    )
    for dy, row in enumerate(star_rows):
        for dx, bit in enumerate(row):
            if bit == "1":
                c = PB.c("white", 6) if (dx == 4 and 1 <= dy <= 5) else PB.c("blue", 4 if dy <= 3 else 3)
                cv.set(52 + dx, 11 + dy, c)

    # Crisp White "119" Digits across Red/Blue Stripe (x=31..38, y=18..20)
    for wx in (31, 33, 35, 36, 37):
        cv.vline(wx, 18, 20, PB.c("white", 6))
    cv.set(36, 19, PB.c("red", 5))

    # Left front projector headlamp + strobes & right vertical tail-lamps
    cv.rect(4, 18, 7, 20, PB.c("white", 6))
    cv.rect(5, 19, 7, 20, PB.c("glass", 6))
    cv.set(5, 21, PB.c("red", 5))
    cv.set(6, 21, PB.c("blue", 5))
    cv.set(7, 22, PB.c("yellow", 4))
    cv.vline(74, 12, 17, PB.c("red", 4))
    cv.vline(74, 20, 22, PB.c("red", 5))
    cv.set(74, 21, PB.c("orange", 3))

    # 4. 8x8 Heavy Van Wheels (front cx=16, rear cx=61, y=22..29)
    draw_wheel_8px(cv, 16, style="coach", arch_col_top=PB.c("coolwhite", 5), arch_col_side=PB.c("steel", 4))
    draw_wheel_8px(cv, 61, style="coach", arch_col_top=PB.c("coolwhite", 5), arch_col_side=PB.c("steel", 4))
    return cv


# ===========================================================================
# 5. mc-prop-kr-patrol-car-r.png (64x32, 4x2, urban_class="car-side")
# "한국 경찰 112 순찰차(오른쪽 향함)" — 8px 3/4 roof + 3D V-lightbar + eagle hood!
# ===========================================================================

def gen_patrol_car_r() -> Canvas:
    cv = Canvas(64, 32)
    draw_ground_shadow_side(cv, 4, 59)

    # 1. 8px 3/4 Pearl-White Police Sedan Roof Top Plane (y=3..10, x=15..40)
    cv.hline(17, 38, 3, PB.c("kuro", 0))                # Far-north roof contour
    cv.hline(16, 39, 4, PB.c("white", 6))               # Far sunlit pearl cant-rail
    for wy in range(5, 9):
        cv.hline(15, 40, wy, PB.c("coolwhite", 5 if wy <= 6 else 4))
    cv.hline(15, 40, 9, PB.c("coolwhite", 5))
    cv.hline(15, 40, 10, PB.c("white", 6))              # Crisp near cant-rail highlight
    # Rear police radio shark-fin antenna on 3/4 roof (x=17..19, y=5..6)
    cv.hline(17, 18, 5, PB.c("kuro", 2))
    cv.hline(17, 19, 6, PB.c("steel", 4))

    # 3D V-Shaped Red / White / Blue Police LED Lightbar centered ON 3/4 roof plane (x=23..35, y=2..7)
    cv.hline(25, 35, 8, PB.c("coolwhite", 2))           # Cast shadow inside pearl-white roof top!
    cv.hline(24, 33, 7, PB.c("kuro", 0))                # Sleek aerodynamic black roof pylon
    # Far (driver/port) V-wing (x=23..29, y=2..4 -> glowing ruby RED LED dome)
    cv.hline(24, 28, 2, PB.c("kuro", 0))
    cv.set(23, 3, PB.c("kuro", 0))
    cv.hline(24, 28, 3, PB.c("red", 4))
    cv.set(25, 3, PB.c("pink", 5))
    cv.hline(24, 29, 4, PB.c("red", 3))
    # Forward V-apex center takedown strobe (x=29..32, y=3..5 -> crisp WHITE LED)
    cv.hline(29, 32, 3, PB.c("kuro", 0))
    cv.rect(29, 4, 32, 5, PB.c("white", 6))
    cv.set(33, 4, PB.c("kuro", 0))
    # Near (passenger/starboard) V-wing (x=25..34, y=5..6 -> glowing cobalt BLUE LED dome)
    cv.set(24, 5, PB.c("kuro", 0))
    cv.hline(25, 33, 5, PB.c("blue", 5))
    cv.hline(27, 30, 5, PB.c("glass", 6))
    cv.hline(25, 33, 6, PB.c("blue", 4))
    cv.set(34, 5, PB.c("kuro", 0))
    cv.set(34, 6, PB.c("kuro", 0))

    # 2. Orthographic 3/4 Sloped Windshield (x=40..47, y=4..14) & Rear Glass (x=10..16, y=4..13)
    for wy in range(4, 15):
        dy = wy - 4
        wx0 = 40 if wy <= 9 else 41 + (wy - 10)
        wx1 = min(47, 41 + (dy * 2) // 3)
        cv.set(wx0, wy, PB.c("white", 6) if wy >= 10 else PB.c("kuro", 0))
        for wx in range(wx0 + 1, wx1 + 1):
            rel = (wx - 41) + (dy // 2)
            if rel in (2, 3):
                col = PB.c("glass", 6 if rel == 2 else 5)
            elif wx == wx1 and wy >= 10:
                col = PB.c("ink", 0)
            else:
                col = PB.c("glass", 3 if wy <= 9 else 2)
            cv.set(wx, wy, col)
        cv.set(wx1 + 1, wy, PB.c("kuro", 0))

        rx0 = max(10, 15 - (dy * 2) // 3)
        rx1 = 15 if wy <= 9 else 14 - (wy - 10) // 2
        if rx0 <= rx1:
            cv.set(rx0 - 1, wy, PB.c("kuro", 0))
            for wx in range(rx0, rx1 + 1):
                cv.set(wx, wy, PB.c("glass", 5 if (wx + wy) % 5 == 0 else (2 if wy <= 9 else 1)))
            cv.set(rx1 + 1, wy, PB.c("coolwhite", 5) if wy >= 10 else PB.c("kuro", 0))

    # Sky-Tinted Cabin Side Glass + Prisoner Partition Bar + Officer Headrests (x=15..44, y=11..15)
    for wy in range(11, 15):
        cv.hline(14, 41 + (wy - 11), wy, PB.c("kuro", 0))
    for wx0, wx1, gx, hx in ((16, 26, 19, 20), (29, 41, 33, 34)):
        for wy in range(11, 15):
            for wx in range(wx0, wx1 + 1):
                rel = (wx - gx) + (wy - 11)
                if rel in (0, 1):
                    col = PB.c("glass", 6 if rel == 0 else 5)
                elif rel == 2:
                    col = PB.c("teal", 4)
                elif wy in (13, 14) and hx <= wx <= hx + 1:
                    col = PB.c("navy", 2)
                else:
                    col = PB.c("glass", 3 if wy <= 12 else 2)
                cv.set(wx, wy, col)
    cv.vline(27, 11, 14, PB.c("steel", 4))              # Interior prisoner partition cage bar
    cv.hline(14, 45, 15, PB.c("steel", 6))

    # Aerodynamic side mirror (x=41..44, y=14..15)
    cv.hline(41, 44, 14, PB.c("white", 6))
    cv.hline(41, 44, 15, PB.c("navy", 1))

    # 3. 5px 3/4 Pearl-White Hood Top Plane + Police Eagle Crest (x=46..58, y=10..15) & Navy Trunk Deck
    cv.hline(48, 56, 10, PB.c("kuro", 0))
    cv.hline(47, 57, 11, PB.c("white", 6))
    cv.hline(47, 58, 12, PB.c("white", 6))
    cv.hline(47, 58, 13, PB.c("coolwhite", 5))
    cv.hline(47, 58, 14, PB.c("white", 6))
    cv.hline(46, 57, 15, PB.c("coolwhite", 2))          # Crisp clamshell hood-to-fender shutline!
    cv.set(58, 15, PB.c("white", 6))
    # Korean National Police Eagle Hood Emblem on 3/4 hood top (x=51..54, y=12..13)
    cv.hline(51, 54, 12, PB.c("blue", 4))
    cv.hline(52, 53, 13, PB.c("yellow", 4))
    cv.set(57, 10, PB.c("kuro", 0))
    cv.set(58, 11, PB.c("kuro", 0))
    cv.vline(59, 12, 15, PB.c("kuro", 0))
    cv.set(58, 12, PB.c("glass", 6))

    # 5px 3/4 Navy/Cobalt Rear Trunk Deck Top Plane (x=4..12, y=11..15)
    cv.hline(6, 10, 11, PB.c("kuro", 0))
    cv.hline(5, 11, 12, PB.c("blue", 4))
    cv.hline(5, 12, 13, PB.c("navy", 3))
    cv.hline(4, 13, 14, PB.c("blue", 4))
    cv.hline(4, 13, 15, PB.c("blue", 5))
    cv.set(4, 12, PB.c("red", 4))
    cv.set(4, 13, PB.c("kuro", 0))

    # 4. Crisp White Vertical Side Body + Iconic Cobalt/Navy/Gold Police Swoosh + "112" (y=16..25)
    for y in range(16, 26):
        for x in range(4, 60):
            if x in (4, 59):
                col = PB.c("kuro", 0)
            elif y == 25:
                col = PB.c("navy", 0)
            else:
                sw = x + (y - 16) * 4
                if 20 <= sw <= 27:
                    col = PB.c("navy", 2 if y >= 21 else 3)
                elif 28 <= sw <= 36:
                    col = PB.c("blue", 4 if y <= 19 else 3)
                elif sw in (37, 38) and 17 <= y <= 22:
                    col = PB.c("yellow", 4 if sw == 37 else 3)
                elif y == 24:
                    col = PB.c("navy", 1)
                elif y == 16:
                    col = PB.c("coolwhite", 4)
                elif y <= 20:
                    col = PB.c("coolwhite", 3)
                elif y <= 22:
                    col = PB.c("coolwhite", 2)
                else:
                    col = PB.c("steel", 5)
            cv.set(x, y, col)

    cv.vline(28, 16, 23, PB.c("steel", 3))
    cv.hline(24, 25, 17, PB.c("white", 6))
    cv.hline(30, 31, 17, PB.c("white", 6))
    # Crisp "112" door badge (x=34..39, y=17..19)
    cv.vline(34, 17, 19, PB.c("navy", 1))
    cv.vline(36, 17, 19, PB.c("navy", 1))
    cv.hline(38, 39, 17, PB.c("navy", 1))
    cv.set(39, 18, PB.c("navy", 1))
    cv.hline(38, 39, 19, PB.c("navy", 1))

    # DRL + Projector Headlamp, Grille Strobe & Ruby Tail-Lamp
    cv.hline(54, 58, 16, PB.c("white", 6))
    cv.rect(56, 17, 58, 18, PB.c("glass", 6))
    cv.rect(56, 21, 59, 24, PB.c("kuro", 0))
    cv.set(57, 22, PB.c("blue", 5))
    cv.rect(4, 16, 8, 18, PB.c("red", 4))
    cv.hline(4, 7, 16, PB.c("red", 5))
    cv.set(6, 18, PB.c("white", 6))

    # 5. 8x8 5-Spoke Alloy Patrol Wheels (cx=16, 48, y=22..29)
    draw_wheel_8px(cv, 16, style="sedan", arch_col_top=PB.c("coolwhite", 4), arch_col_side=PB.c("navy", 2))
    draw_wheel_8px(cv, 48, style="sedan", arch_col_top=PB.c("coolwhite", 4), arch_col_side=PB.c("steel", 4))
    return cv


def main() -> None:
    specs = [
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
    print(f"ALL {len(specs)} Worker K unified 3/4 compound vehicle sprites verified!")


if __name__ == "__main__":
    main()
