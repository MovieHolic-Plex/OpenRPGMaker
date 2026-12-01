#!/usr/bin/env python3
"""Wave 1 Korean Regional Cities — Worker G: VQA Korean Side-View Parked Vehicles (5 sprites).

Pure 1-pass pixel-sculpted generator locked to `fable-city.json` (`pv=0`, `av=0`,
`pure_black=0`, `warmY <= 1.0%`, `yellow_bias <= 0.0`), matching the exact scale,
`y=26..30` 2-step `asphalt` shadow baseline, wheel arches, multi-spoke alloy rims,
interior headrests, diagonal sky reflections, and 3/4 foreshortened roof/hood top
planes of `mc-prop-kr-intercity-bus-r` and `ogv2-urban-std-v2` passenger cars.

Outputs (5 pieces -> `tiledata/modern-city/ogv2-kr-regional-w1/pieces/`):
  1. `mc-prop-kr-ev-silver-r.png`    (64x32, 4x2, min_colors=28, IONIQ 5 / EV6 crossover R)
  2. `mc-prop-kr-sedan-silver-l.png` (64x32, 4x2, min_colors=26, Sonata / K5 / Grandeur L)
  3. `mc-prop-kr-hatch-cobalt-r.png` (64x32, 4x2, min_colors=28, Casper / Ray / Morning R)
  4. `mc-prop-kr-suv-white-r.png`    (80x32, 5x2, min_colors=30, Palisade / Sorento SUV R)
  5. `mc-prop-kr-van-silver-l.png`   (80x32, 5x2, min_colors=30, Staria / Carnival MPV L)
"""
from __future__ import annotations

import inspect
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from common import Canvas, PB, RGBA, SpriteReport, color_temp_stats, save_and_verify  # noqa: E402


# ===========================================================================
# Shared Primitives: 2-Step Asphalt Shadow, Multi-Spoke Wheels, Tinted Glass
# ===========================================================================

def draw_ground_shadow(cv: Canvas, x0: int, x1: int) -> None:
    """Two-step opaque asphalt ground contact shadow at y=26..30 (+1px bottom-right)."""
    cv.hline(x0 + 2, x1 - 1, 26, PB.c("asphalt", 1))
    cv.rect(x0 + 1, 27, x1, 29, PB.c("asphalt", 0))
    cv.set(x0, 28, PB.c("asphalt", 1))
    cv.set(x1 + 1, 27, PB.c("asphalt", 1))
    cv.set(x1 + 1, 28, PB.c("asphalt", 1))
    cv.set(x1, 29, PB.c("asphalt", 1))
    cv.hline(x0 + 2, x1 - 1, 30, PB.c("asphalt", 1))


def draw_alloy_wheel_8px(
    cv: Canvas,
    cx: int,
    *,
    style: str = "turbine",
    arch_mode: str = "metallic",
) -> None:
    """Sculpted wheel arch + 8x8 tire (y=22..29) + 4x4 multi-spoke alloy rim."""
    if arch_mode == "suv_clad":
        # Squared muscular dark-cladded SUV wheel arch (Palisade / Sorento)
        cv.hline(cx - 4, cx + 5, 19, PB.c("asphalt", 2))
        cv.hline(cx - 5, cx + 6, 20, PB.c("asphalt", 1))
        cv.hline(cx - 4, cx + 5, 21, PB.c("kuro", 0))
        cv.set(cx - 5, 21, PB.c("asphalt", 0))
        cv.set(cx + 6, 21, PB.c("asphalt", 0))
        for wy in range(22, 26):
            cv.set(cx - 6, wy, PB.c("asphalt", 1) if wy <= 23 else PB.c("asphalt", 0))
            cv.set(cx - 5, wy, PB.c("asphalt", 0))
            cv.set(cx - 4, wy, PB.c("kuro", 0))
            cv.set(cx + 5, wy, PB.c("kuro", 0))
            cv.set(cx + 6, wy, PB.c("asphalt", 0))
    elif arch_mode == "ev_aero":
        # Precision silver-ribbed geometric EV crossover arch (IONIQ 5)
        cv.hline(cx - 3, cx + 4, 20, PB.c("steel", 5))
        cv.set(cx - 4, 21, PB.c("steel", 4))
        cv.set(cx + 5, 21, PB.c("steel", 3))
        cv.hline(cx - 3, cx + 4, 21, PB.c("kuro", 0))
        for wy in range(22, 26):
            cv.set(cx - 5, wy, PB.c("steel", 3) if wy <= 23 else PB.c("kuro", 1))
            cv.set(cx - 4, wy, PB.c("kuro", 0))
            cv.set(cx + 5, wy, PB.c("kuro", 0))
            cv.set(cx + 6, wy, PB.c("kuro", 1) if wy >= 24 else PB.c("steel", 2))
    else:
        # Clean flared metallic fender lip (Sedan / MPV)
        cv.hline(cx - 3, cx + 4, 20, PB.c("steel", 5))
        cv.set(cx - 4, 21, PB.c("kawara", 4))
        cv.set(cx + 5, 21, PB.c("kawara", 3))
        cv.hline(cx - 3, cx + 4, 21, PB.c("kuro", 0))
        for wy in range(22, 26):
            cv.set(cx - 4, wy, PB.c("kuro", 0))
            cv.set(cx + 5, wy, PB.c("kuro", 0))

    # 8x8 rounded tire silhouette (widths 4, 6, 8, 8, 8, 8, 6, 4 across y=22..29)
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

    # 4x4 sculpted alloy rim (x=cx-1..cx+2, y=24..27)
    if style == "ev_parametric":
        # Geometric diamond-cut pixel aero rim
        rim = [
            (PB.c("white", 6), PB.c("steel", 5), PB.c("white", 5), PB.c("steel", 4)),
            (PB.c("steel", 5), PB.c("kuro", 1), PB.c("steel", 6), PB.c("kuro", 2)),
            (PB.c("white", 5), PB.c("steel", 6), PB.c("kuro", 1), PB.c("steel", 4)),
            (PB.c("steel", 4), PB.c("kuro", 2), PB.c("steel", 5), PB.c("steel", 3)),
        ]
    elif style == "suv_bold":
        # Muscular 5-twin-spoke flagship SUV alloy rim
        rim = [
            (PB.c("white", 6), PB.c("steel", 5), PB.c("steel", 6), PB.c("steel", 4)),
            (PB.c("steel", 6), PB.c("kuro", 2), PB.c("white", 6), PB.c("steel", 3)),
            (PB.c("steel", 5), PB.c("steel", 6), PB.c("kuro", 1), PB.c("steel", 4)),
            (PB.c("steel", 3), PB.c("steel", 4), PB.c("steel", 5), PB.c("steel", 2)),
        ]
    else:
        # Multi-spoke executive turbine alloy rim
        rim = [
            (PB.c("steel", 6), PB.c("white", 6), PB.c("steel", 5), PB.c("steel", 4)),
            (PB.c("white", 5), PB.c("kuro", 2), PB.c("steel", 6), PB.c("steel", 3)),
            (PB.c("steel", 5), PB.c("steel", 6), PB.c("kuro", 2), PB.c("steel", 4)),
            (PB.c("steel", 4), PB.c("steel", 3), PB.c("steel", 5), PB.c("steel", 2)),
        ]

    for dy, row in enumerate(rim):
        for dx, col in enumerate(row):
            cv.set(cx - 1 + dx, 24 + dy, col)


def draw_compact_wheel_7px(cv: Canvas, cx: int) -> None:
    """Compact 8x7 urban kei-car wheel (y=23..29) + dark crossover arch + 4x3 sporty rim."""
    # Dark crossover fender arch molding (Casper / Ray urban style)
    cv.hline(cx - 3, cx + 4, 21, PB.c("asphalt", 1))
    cv.hline(cx - 3, cx + 4, 22, PB.c("kuro", 0))
    cv.set(cx - 4, 22, PB.c("asphalt", 0))
    cv.set(cx + 5, 22, PB.c("asphalt", 0))
    for wy in range(23, 26):
        cv.set(cx - 4, wy, PB.c("kuro", 0))
        cv.set(cx + 5, wy, PB.c("kuro", 0))

    spans = {
        23: (cx - 1, cx + 2),
        24: (cx - 2, cx + 3),
        25: (cx - 3, cx + 4),
        26: (cx - 3, cx + 4),
        27: (cx - 3, cx + 4),
        28: (cx - 2, cx + 3),
        29: (cx - 1, cx + 2),
    }
    for wy, (lx, rx) in spans.items():
        for wx in range(lx, rx + 1):
            if wy <= 24 and wx <= cx + 1:
                cv.set(wx, wy, PB.c("kuro", 2))
            elif wy >= 28 or wx == lx or wx == rx:
                cv.set(wx, wy, PB.c("kuro", 0))
            else:
                cv.set(wx, wy, PB.c("kuro", 1))

    # Crisp 4x3 4-spoke silver alloy kei hub (x=cx-1..cx+2, y=25..27)
    rim = [
        (PB.c("white", 6), PB.c("steel", 5), PB.c("white", 5), PB.c("steel", 4)),
        (PB.c("steel", 5), PB.c("kuro", 1), PB.c("steel", 6), PB.c("kuro", 2)),
        (PB.c("steel", 4), PB.c("steel", 5), PB.c("steel", 4), PB.c("steel", 3)),
    ]
    for dy, row in enumerate(rim):
        for dx, col in enumerate(row):
            cv.set(cx - 1 + dx, 25 + dy, col)


def paint_cabin_window(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    gleam_x: int,
    headrest_xs: tuple[int, ...] = (),
    headrest_top: RGBA | None = None,
    headrest_body: RGBA | None = None,
) -> None:
    """Paint dark-tinted automotive side window with interior headrests & diagonal sky reflection."""
    htop = headrest_top if headrest_top is not None else PB.c("coolwhite", 3)
    hbody = headrest_body if headrest_body is not None else PB.c("navy", 2)
    for wy in range(y0, y1 + 1):
        dy = wy - y0
        for wx in range(x0, x1 + 1):
            if wy == y0:
                col = PB.c("glass", 2)
            elif wy == y1:
                col = PB.c("navy", 0)
            else:
                col = PB.c("glass", 1 if wy == y0 + 1 else 0)

            # Interior seat headrest silhouette inside cabin
            for hx in headrest_xs:
                if hx <= wx <= hx + 1:
                    if wy == y1 - 2:
                        col = htop
                    elif wy == y1 - 1:
                        col = hbody

            # Crisp diagonal sky reflection streaks across outer glass
            rel = (wx - gleam_x) + dy
            if rel in (0, 1):
                col = PB.c("glass", 6 if (rel == 0 and wy <= y0 + 2) else 5)
            elif rel == 2:
                col = PB.c("glass", 3)
            elif rel == 4 and wy <= y1 - 1:
                col = PB.c("glass", 4 if wy <= y0 + 1 else 3)

            cv.set(wx, wy, col)


# ===========================================================================
# 1. mc-prop-kr-ev-silver-r.png (64x32, 4x2, IONIQ 5 / EV6 Silver Crossover R)
# ===========================================================================

def gen_ev_silver_r() -> Canvas:
    cv = Canvas(64, 32)
    draw_ground_shadow(cv, 3, 60)

    # 1. 3/4 Fastback Liquid-Silver Roof + Panoramic Dark Glass Sunroof (y=4..9, x=9..43)
    cv.set(14, 4, PB.c("kuro", 2))                  # Shark-fin GPS antenna
    cv.hline(13, 15, 5, PB.c("kawara", 4))
    cv.hline(12, 40, 5, PB.c("kawara", 2))          # Far roof contour
    cv.hline(10, 41, 6, PB.c("coolwhite", 5))       # Sunlit metallic silver crown
    cv.hline(10, 42, 7, PB.c("kawara", 6))
    cv.hline(9, 43, 8, PB.c("steel", 5))
    # Rear aerodynamic twin-slot roof spoiler wing + LED stop lamp (x=8..11, y=5..7)
    cv.hline(9, 11, 5, PB.c("coolwhite", 5))
    cv.hline(8, 10, 6, PB.c("kawara", 5))
    cv.set(8, 6, PB.c("red", 5))
    cv.set(8, 7, PB.c("kuro", 1))

    # Wide seamless dark panoramic glass roof inset on 3/4 plane (x=15..38, y=6..8)
    cv.rect(15, 6, 38, 8, PB.c("kuro", 0))
    cv.rect(16, 7, 37, 8, PB.c("glass", 0))
    cv.hline(17, 36, 6, PB.c("glass", 1))
    cv.hline(19, 24, 7, PB.c("glass", 4))
    cv.hline(18, 22, 8, PB.c("glass", 3))
    cv.hline(30, 34, 7, PB.c("glass", 3))
    # Near cant-rail bright liquid-silver specular lip
    cv.hline(9, 44, 9, PB.c("white", 6))
    cv.set(8, 9, PB.c("kawara", 3))

    # 2. Sleek Fastback Raked C-Pillar, Blackout Greenhouse & Aero Windshield (y=10..15)
    for wy in range(10, 16):
        dy = wy - 10
        lx = 8 - ((dy + 1) // 2)                    # Smooth fastback rake x=8 -> 5
        rx = 44 + ((dy + 1) // 2)
        cv.hline(lx + 1, rx, wy, PB.c("kawara", 6 if wy <= 12 else 5))
        # Fastback rear glass peek along left slope
        cv.set(lx, wy, PB.c("kawara", 1))
        cv.set(lx + 1, wy, PB.c("glass", 2 if wy <= 12 else 1))
        # Angled liquid-silver C-pillar blade
        cv.hline(lx + 2, lx + 4, wy, PB.c("coolwhite", 4 if wy <= 12 else 3))

    # Raked front 3/4 windshield on right (x=41..49, y=6..15)
    for wy in range(6, 16):
        dy = wy - 6
        fx0 = 40 + (dy // 2)
        fx1 = 43 + (dy * 2 // 3)
        for wx in range(fx0, fx1 + 1):
            rel = (wx - fx0) + (dy % 3)
            cv.set(wx, wy, PB.c("glass", 6 if (wx == fx0 + 1 and wy <= 11) else (4 if rel == 2 else 2)))
        cv.set(fx1 + 1, wy, PB.c("kuro", 0))

    # Flush blacked-out side window band (x=12..44, y=10..15)
    cv.rect(12, 10, 44, 15, PB.c("kuro", 0))
    # Rising EV6/IONIQ5 rear quarter glass kick-up
    cv.set(12, 14, PB.c("kawara", 5))
    cv.set(12, 15, PB.c("coolwhite", 4))
    cv.set(13, 15, PB.c("kawara", 5))
    cv.set(13, 12, PB.c("glass", 2))
    cv.set(13, 13, PB.c("glass", 1))
    cv.set(14, 12, PB.c("glass", 3))
    cv.set(14, 13, PB.c("glass", 1))
    cv.set(14, 14, PB.c("navy", 0))

    paint_cabin_window(
        cv, 16, 11, 28, 14,
        gleam_x=19,
        headrest_xs=(20,),
        headrest_top=PB.c("coolwhite", 4),
        headrest_body=PB.c("kawara", 3),
    )
    paint_cabin_window(
        cv, 31, 11, 43, 14,
        gleam_x=34,
        headrest_xs=(34,),
        headrest_top=PB.c("coolwhite", 4),
        headrest_body=PB.c("kawara", 3),
    )
    cv.hline(14, 44, 15, PB.c("steel", 5))

    # 3. Sculpted Clamshell EV Hood (x=47..60, y=13..15) & Fastback Tail Deck (x=4..7, y=14..15)
    cv.hline(49, 58, 13, PB.c("kawara", 2))
    cv.hline(48, 59, 14, PB.c("coolwhite", 5))
    cv.hline(50, 57, 14, PB.c("kawara", 6))         # Metallic silver hood top plane
    cv.hline(47, 60, 15, PB.c("steel", 6))
    cv.set(59, 13, PB.c("kawara", 1))
    cv.set(60, 14, PB.c("kawara", 1))

    cv.hline(4, 6, 14, PB.c("kawara", 5))
    cv.hline(4, 7, 15, PB.c("steel", 6))
    cv.set(3, 15, PB.c("kawara", 1))

    # Digital / aero slim side mirror at A-pillar (x=41..44, y=14..15)
    cv.rect(41, 14, 44, 15, PB.c("kuro", 0))
    cv.hline(42, 43, 14, PB.c("coolwhite", 5))
    cv.set(44, 14, PB.c("glass", 6))                # Ice-cyan LED mirror repeater
    cv.set(43, 16, PB.c("kawara", 3))

    # 4. Sculpted Liquid-Silver Flanks + Crisp 2:1 IONIQ 5 Diagonal Slash (y=16..25, x=3..60)
    for wy in range(16, 26):
        for wx in range(3, 61):
            if wx in (3, 60):
                col = PB.c("kawara", 1) if wy <= 23 else PB.c("kuro", 0)
            elif wy == 16:
                col = PB.c("white", 6) if 12 <= wx <= 56 else PB.c("coolwhite", 4)
            elif wy == 17:
                col = PB.c("steel", 6)
            elif wy == 18:
                col = PB.c("kawara", 6)
            elif wy == 19:
                col = PB.c("kawara", 5)
            elif wy == 20:
                col = PB.c("steel", 4)
            elif wy == 21:
                col = PB.c("kawara", 4)
            elif wy == 22:
                col = PB.c("kawara", 5) if 18 <= wx <= 45 else PB.c("kawara", 3)
            elif wy == 23:
                col = PB.c("kawara", 3)
            elif wy == 24:
                # IONIQ 5 grooved silver-rib lower aero garnish between axles
                if 19 <= wx <= 44:
                    col = PB.c("steel", 5 if wx % 2 == 0 else 3)
                else:
                    col = PB.c("asphalt", 2)
            else:
                col = PB.c("kuro", 1) if 19 <= wx <= 44 else PB.c("asphalt", 0)

            # Smooth 2:1 diagonal IONIQ 5 character crease across doors (x=22..37, y=17..22)
            if 21 <= wx <= 40 and 17 <= wy <= 22:
                diag = (wx - 23) - (wy - 17) * 2
                if diag in (0, 1):
                    col = PB.c("kawara", 2)
                elif diag in (2, 3):
                    col = PB.c("coolwhite", 5 if wy <= 19 else 4)

            cv.set(wx, wy, col)

    # Door shutlines, EV charge port door (rear quarter), and flush pop-out handles
    for sx in (18, 30, 45):
        cv.vline(sx, 16, 23, PB.c("kawara", 2))
    cv.frame(9, 17, 11, 19, PB.c("kawara", 3))
    cv.set(10, 18, PB.c("teal", 4))                 # EV pixel charge status indicator
    for hx in (21, 34):
        cv.hline(hx, hx + 3, 17, PB.c("white", 6))
        cv.hline(hx, hx + 3, 18, PB.c("kawara", 3))

    # 5. Parametric Pixel-LED Headlight Bar, Sky-Blue EV Plate & Crimson Pixel Taillight
    cv.rect(3, 15, 7, 18, PB.c("kuro", 0))
    for px_x in (3, 5, 7):
        cv.set(px_x, 16, PB.c("red", 5))
        cv.set(px_x, 17, PB.c("red", 3))
    for px_x in (4, 6):
        cv.set(px_x, 16, PB.c("aka", 3))
        cv.set(px_x, 17, PB.c("red", 1))
    cv.rect(3, 23, 7, 25, PB.c("asphalt", 1))
    cv.hline(4, 6, 24, PB.c("steel", 5))
    cv.set(4, 23, PB.c("red", 4))

    # Front Parametric Pixel-LED twin rectangular headlamp bar (x=54..60, y=16..18)
    cv.rect(54, 16, 60, 18, PB.c("kuro", 0))
    cv.set(55, 17, PB.c("glass", 5))
    cv.set(56, 16, PB.c("white", 6))
    cv.set(56, 17, PB.c("glass", 6))
    cv.set(58, 16, PB.c("white", 6))
    cv.set(58, 17, PB.c("teal", 5))
    cv.set(59, 16, PB.c("glass", 6))
    cv.set(59, 17, PB.c("white", 6))
    cv.rect(56, 22, 60, 24, PB.c("kuro", 0))
    cv.hline(57, 59, 23, PB.c("steel", 4))
    # Signature Korean Sky-Blue EV Front License Plate Accent (`blue[4]`)!
    cv.rect(58, 19, 60, 20, PB.c("blue", 4))
    cv.set(59, 19, PB.c("blue", 5))
    cv.set(60, 20, PB.c("blue", 3))

    # 6. Long-Wheelbase Aero-Spoke EV Wheels (rear cx=13, front cx=50)
    draw_alloy_wheel_8px(cv, 13, style="ev_parametric", arch_mode="ev_aero")
    draw_alloy_wheel_8px(cv, 50, style="ev_parametric", arch_mode="ev_aero")
    return cv


# ===========================================================================
# 2. mc-prop-kr-sedan-silver-l.png (64x32, 4x2, Sonata / K5 / Grandeur Sedan L)
# ===========================================================================

def gen_sedan_silver_l() -> Canvas:
    cv = Canvas(64, 32)
    draw_ground_shadow(cv, 3, 60)

    # 1. Executive 3/4 Titanium-Silver / Cool-Grey Roof Plane (y=4..9, x=20..48) + Shark-Fin
    cv.set(44, 4, PB.c("kuro", 2))
    cv.hline(43, 45, 5, PB.c("kawara", 4))
    cv.hline(22, 45, 5, PB.c("kawara", 1))          # Far roof contour
    cv.hline(20, 46, 6, PB.c("coolwhite", 5))       # Sunlit titanium roof edge
    cv.hline(19, 47, 7, PB.c("kawara", 6))          # Brushed titanium roof plane
    cv.hline(18, 48, 8, PB.c("kawara", 5))
    cv.set(19, 6, PB.c("kawara", 2))
    cv.set(47, 6, PB.c("kawara", 2))
    cv.set(18, 7, PB.c("kawara", 2))
    cv.set(48, 7, PB.c("kawara", 2))
    cv.set(17, 8, PB.c("kawara", 2))
    cv.set(49, 8, PB.c("kawara", 2))
    # Signature Sonata/K5 sweeping bright chrome upper window cant-rail trim
    cv.hline(18, 49, 9, PB.c("white", 6))
    cv.set(50, 9, PB.c("kawara", 2))

    # 2. Sleek 3-Box Cabin Greenhouse, Smooth C-Pillar Slope & Chrome Beltline (y=10..15)
    for wy in range(10, 16):
        dy = wy - 10
        lx = 17 - (dy // 2)
        rx = 50 + ((dy + 1) // 2)                   # Smooth coupe-sedan C-pillar x=50 -> 53
        cv.hline(lx, rx - 1, wy, PB.c("kawara", 5 if wy <= 12 else 4))
        cv.set(rx - 1, wy, PB.c("glass", 2 if wy <= 12 else 1))  # Flush rear backlight peek
        cv.set(rx, wy, PB.c("kawara", 1))

    # Front raked 3/4 windshield on LEFT (x=14..21, y=6..14)
    for wy in range(6, 15):
        dy = wy - 6
        fx0 = 19 - (dy * 2 // 3)
        fx1 = 21 - (dy // 2)
        for wx in range(fx0, fx1 + 1):
            cv.set(wx, wy, PB.c("glass", 6 if (wx == fx0 + 1 and wy <= 10) else (4 if wx == fx0 else 2)))
        cv.set(fx0 - 1, wy, PB.c("kuro", 0))

    # Dark-tinted side windows + interior executive headrests + chrome surround
    cv.rect(18, 10, 49, 15, PB.c("kuro", 0))
    paint_cabin_window(
        cv, 20, 11, 32, 14,
        gleam_x=23,
        headrest_xs=(28,),
        headrest_top=PB.c("coolwhite", 3),
        headrest_body=PB.c("navy", 2),
    )
    paint_cabin_window(
        cv, 35, 11, 46, 14,
        gleam_x=38,
        headrest_xs=(42,),
        headrest_top=PB.c("coolwhite", 3),
        headrest_body=PB.c("navy", 2),
    )
    # Opera C-pillar quarter glass + Hofmeister chrome garnish at x=47..49
    cv.set(47, 12, PB.c("glass", 2))
    cv.set(47, 13, PB.c("glass", 1))
    cv.set(48, 13, PB.c("steel", 6))
    cv.vline(49, 10, 14, PB.c("steel", 6))
    # Crisp full-length chrome window beltline trim
    cv.hline(17, 50, 15, PB.c("steel", 6))
    cv.hline(21, 47, 15, PB.c("white", 6))

    # 3. Distinct 3-Box Left Front Hood (x=4..17, y=13..15) & Right Trunk Decklid (x=52..60, y=13..15)
    # Front Hood (box 1 — titanium silver)
    cv.hline(6, 15, 13, PB.c("kawara", 1))
    cv.hline(4, 16, 14, PB.c("coolwhite", 5))
    cv.hline(7, 14, 14, PB.c("kawara", 6))          # Sculpted titanium hood center plane
    cv.hline(4, 17, 15, PB.c("steel", 5))
    cv.set(3, 15, PB.c("kawara", 1))

    # Rear Trunk Decklid (box 3) with subtle integrated ducktail lip
    cv.hline(53, 59, 13, PB.c("kawara", 1))
    cv.set(59, 13, PB.c("coolwhite", 5))            # Ducktail spoiler tip highlight
    cv.hline(52, 59, 14, PB.c("kawara", 6))
    cv.hline(52, 59, 15, PB.c("steel", 5))
    cv.set(60, 14, PB.c("kawara", 1))
    cv.set(60, 15, PB.c("kawara", 1))

    # Body-colored titanium aero side mirror on left front door (x=18..21, y=14..15)
    cv.rect(18, 14, 21, 15, PB.c("kuro", 0))
    cv.hline(19, 20, 14, PB.c("kawara", 6))
    cv.set(18, 14, PB.c("glass", 6))
    cv.set(20, 16, PB.c("kawara", 2))

    # 4. Titanium-Silver / Cool-Grey Executive Body Flanks (y=16..25, x=3..60)
    for wy in range(16, 26):
        for wx in range(3, 61):
            if wx in (3, 60):
                col = PB.c("kawara", 1) if wy <= 23 else PB.c("kuro", 0)
            elif wy == 16:
                col = PB.c("coolwhite", 5) if 9 <= wx <= 54 else PB.c("kawara", 6)
            elif wy == 17:
                col = PB.c("kawara", 6)
            elif wy == 18:
                col = PB.c("steel", 5)
            elif wy == 19:
                col = PB.c("kawara", 4)
            elif wy == 20:
                col = PB.c("kawara", 2) if 7 <= wx <= 56 else PB.c("kawara", 3)
            elif wy == 21:
                col = PB.c("kawara", 6) if 8 <= wx <= 55 else PB.c("steel", 4)
            elif wy == 22:
                col = PB.c("kawara", 4)
            elif wy == 23:
                col = PB.c("steel", 6) if 20 <= wx <= 43 else PB.c("kawara", 3)
            elif wy == 24:
                col = PB.c("kawara", 2)
            else:
                col = PB.c("ibushi", 1)
            cv.set(wx, wy, col)

    # Crisp door shutlines & chrome-topped pull handles
    for sx in (18, 33, 47):
        cv.vline(sx, 16, 24, PB.c("kawara", 2))
    for hx in (27, 40):
        cv.hline(hx, hx + 2, 17, PB.c("white", 6))
        cv.set(hx + 1, 18, PB.c("kawara", 2))

    # 5. Left Nose LED DRL + Parametric Grille & Right Ruby Wrap-Around Taillight
    cv.hline(4, 9, 16, PB.c("white", 6))            # Swept LED DRL signature brow
    cv.hline(4, 8, 17, PB.c("glass", 6))
    cv.rect(4, 18, 7, 19, PB.c("glass", 4))
    cv.set(5, 18, PB.c("white", 6))
    cv.rect(3, 19, 5, 23, PB.c("kuro", 0))
    cv.set(4, 20, PB.c("steel", 3))
    cv.set(5, 22, PB.c("steel", 4))
    cv.vline(3, 21, 22, PB.c("white", 6))
    cv.set(3, 22, PB.c("blue", 3))

    # Right Rear: Ruby wrap-around LED taillight bar + chrome exhaust tip (x=55..60)
    cv.rect(55, 16, 60, 18, PB.c("red", 2))
    cv.hline(55, 60, 16, PB.c("red", 5))
    cv.hline(56, 60, 17, PB.c("aka", 3))
    cv.hline(55, 59, 18, PB.c("red", 4))
    cv.rect(56, 23, 60, 25, PB.c("kuro", 1))
    cv.hline(57, 59, 24, PB.c("steel", 6))

    # 6. Multi-Spoke Executive Alloy Rims (front cx=14, rear cx=49)
    draw_alloy_wheel_8px(cv, 14, style="turbine", arch_mode="metallic")
    draw_alloy_wheel_8px(cv, 49, style="turbine", arch_mode="metallic")
    return cv


# ===========================================================================
# 3. mc-prop-kr-hatch-cobalt-r.png (64x32, 4x2, Casper / Ray / Morning R)
# ===========================================================================

def gen_hatch_cobalt_r() -> Canvas:
    cv = Canvas(64, 32)
    # Compact kei-car footprint x=5..57 (shorter length + taller upright cabin!)
    draw_ground_shadow(cv, 5, 57)

    # 1. Upright Box-Kei Two-Tone Coolwhite Roof Cap & Roof Rails (y=4..9, x=7..42)
    cv.hline(11, 38, 4, PB.c("steel", 5))
    for rx in (12, 25, 37):
        cv.set(rx, 5, PB.c("kuro", 1))
    cv.hline(9, 40, 5, PB.c("coolwhite", 2))
    cv.hline(8, 41, 6, PB.c("white", 6))
    cv.hline(7, 42, 7, PB.c("coolwhite", 4))
    cv.hline(7, 42, 8, PB.c("coolwhite", 3))
    cv.hline(11, 39, 8, PB.c("steel", 6))
    for rx in (12, 25, 38):
        cv.set(rx, 9, PB.c("kuro", 1))
    cv.hline(7, 43, 9, PB.c("white", 6))
    # Rear hatch roof spoiler lip + high-mount stop LED at x=6..7, y=6..8
    cv.set(7, 6, PB.c("coolwhite", 2))
    cv.set(6, 7, PB.c("red", 5))
    cv.set(6, 8, PB.c("kuro", 0))
    cv.set(6, 9, PB.c("blue", 3))

    # 2. Tall Upright Greenhouse, B-Pillar Blackout & Gently Raked Rear Hatch Window (y=10..15)
    for wy in range(10, 16):
        dy = wy - 10
        lx = 6 if wy <= 12 else 5
        rx = 43 + (dy // 2)
        cv.hline(lx + 1, rx, wy, PB.c("blue", 4))
        cv.set(lx, wy, PB.c("kuro", 0))

    # Upright-raked front windshield on right (x=40..46, y=6..15)
    for wy in range(6, 16):
        dy = wy - 6
        fx0 = 40 + (dy // 2)
        fx1 = 42 + (dy // 2)
        for wx in range(fx0, fx1 + 1):
            cv.set(wx, wy, PB.c("glass", 6 if (wx == fx0 and wy <= 11) else 2))
        cv.set(fx1 + 1, wy, PB.c("kuro", 0))

    # Rear hatch wrap-around glass peek on left (x=6..8, y=10..14)
    for wy in range(10, 15):
        lx = 6 if wy <= 12 else 5
        cv.set(lx, wy, PB.c("kuro", 0))
        cv.hline(lx + 1, 8, wy, PB.c("glass", 2 if wy <= 11 else 1))
    cv.set(7, 11, PB.c("glass", 5))

    # Side glass with crisp B-pillar gloss blackout (x=11..41, y=10..15)
    cv.rect(11, 10, 41, 15, PB.c("kuro", 0))
    cv.vline(9, 10, 15, PB.c("blue", 4))
    cv.vline(10, 10, 15, PB.c("blue", 3))
    # Iconic Casper/Morning hidden C-pillar rear door handle at (10, 12..13)
    cv.set(10, 12, PB.c("kuro", 0))
    cv.set(10, 13, PB.c("steel", 5))

    paint_cabin_window(
        cv, 12, 11, 23, 14,
        gleam_x=15,
        headrest_xs=(16,),
        headrest_top=PB.c("coolwhite", 4),
        headrest_body=PB.c("navy", 3),
    )
    cv.vline(24, 10, 15, PB.c("kuro", 0))
    cv.vline(25, 10, 15, PB.c("kuro", 1))
    cv.vline(26, 10, 15, PB.c("kuro", 0))
    paint_cabin_window(
        cv, 27, 11, 40, 14,
        gleam_x=30,
        headrest_xs=(31,),
        headrest_top=PB.c("coolwhite", 4),
        headrest_body=PB.c("navy", 3),
    )
    cv.hline(11, 41, 15, PB.c("kuro", 1))

    # 3. Stubby High Kei Clamshell Hood on Right (x=45..56, y=13..15)
    cv.hline(46, 54, 13, PB.c("navy", 1))
    cv.hline(45, 55, 14, PB.c("blue", 5))
    cv.hline(45, 56, 15, PB.c("blue", 4))
    cv.set(56, 14, PB.c("navy", 0))
    cv.set(57, 15, PB.c("navy", 0))

    # Two-tone coolwhite side mirror at A-pillar (x=38..41, y=14..15)
    cv.rect(38, 14, 41, 15, PB.c("kuro", 0))
    cv.hline(39, 40, 14, PB.c("white", 6))
    cv.set(41, 14, PB.c("glass", 6))
    cv.set(40, 16, PB.c("navy", 2))

    # 4. Rich Metallic Cobalt-Blue Body (`blue[1..5]` + `navy[0..4]`) (y=16..25, x=5..57)
    for wy in range(16, 26):
        for wx in range(5, 58):
            if wx in (5, 57):
                col = PB.c("navy", 0) if wy <= 22 else PB.c("kuro", 0)
            elif wy == 16:
                col = PB.c("blue", 5)
            elif wy == 17:
                col = PB.c("blue", 4)
            elif wy == 18:
                col = PB.c("blue", 3)
            elif wy == 19:
                col = PB.c("navy", 3)
            elif wy == 20:
                col = PB.c("navy", 1) if 19 <= wx <= 42 else PB.c("blue", 2)
            elif wy == 21:
                col = PB.c("blue", 4) if 20 <= wx <= 41 else PB.c("blue", 2)
            elif wy == 22:
                col = PB.c("blue", 1)
            elif wy == 23:
                col = PB.c("navy", 1)
            elif wy == 24:
                if 20 <= wx <= 41:
                    col = PB.c("steel", 4)
                elif wx <= 9 or wx >= 53:
                    col = PB.c("steel", 5)
                else:
                    col = PB.c("asphalt", 1)
            else:
                col = PB.c("asphalt", 0)
            cv.set(wx, wy, col)

    # Door shutlines & front silver pull handle
    for sx in (11, 25, 42):
        cv.vline(sx, 16, 23, PB.c("navy", 0))
    cv.hline(28, 30, 17, PB.c("white", 6))
    cv.set(29, 18, PB.c("navy", 1))

    # 5. Iconic Casper Round LED Ring Headlight + Parametric Hatch Taillights
    cv.rect(5, 15, 7, 18, PB.c("red", 3))
    cv.vline(6, 15, 17, PB.c("red", 5))
    cv.set(7, 16, PB.c("aka", 3))
    cv.set(5, 17, PB.c("red", 2))
    cv.set(6, 23, PB.c("red", 4))

    # Right nose: thin upper LED DRL strip (y=16) + round circular LED headlight ring (y=18..21)
    cv.hline(53, 56, 16, PB.c("white", 6))
    cv.set(52, 16, PB.c("glass", 5))
    cv.rect(52, 18, 57, 22, PB.c("kuro", 0))
    cv.set(54, 18, PB.c("white", 6))
    cv.set(53, 19, PB.c("glass", 6))
    cv.set(54, 19, PB.c("kuro", 1))
    cv.set(55, 19, PB.c("white", 6))
    cv.set(54, 20, PB.c("glass", 5))
    cv.set(52, 20, PB.c("steel", 3))
    cv.rect(56, 21, 57, 22, PB.c("white", 6))
    cv.set(56, 22, PB.c("blue", 4))

    # 6. Compact Kei-Car Alloy Wheels (rear cx=14, front cx=47)
    draw_compact_wheel_7px(cv, 14)
    draw_compact_wheel_7px(cv, 47)
    return cv


# ===========================================================================
# 4. mc-prop-kr-suv-white-r.png (80x32, 5x2, Palisade / Sorento Pearl SUV R)
# ===========================================================================

def gen_suv_white_r() -> Canvas:
    cv = Canvas(80, 32)
    draw_ground_shadow(cv, 3, 76)

    # 1. Commanding 3/4 Pearl-Coolwhite Roof + Silver Roof Rails + Panoramic Sunroof (y=3..9)
    cv.hline(10, 50, 3, PB.c("steel", 5))
    for rx in (11, 29, 49):
        cv.set(rx, 4, PB.c("kuro", 1))

    cv.hline(8, 52, 4, PB.c("coolwhite", 1))
    cv.hline(6, 53, 5, PB.c("white", 6))
    cv.rect(6, 6, 54, 8, PB.c("coolwhite", 4))
    # Rear tailgate aerodynamic roof spoiler + seamless dark underside into D-pillar (x=4..8, y=4..8)
    cv.hline(5, 8, 4, PB.c("white", 6))
    cv.hline(4, 7, 5, PB.c("coolwhite", 3))
    cv.set(4, 5, PB.c("red", 5))
    cv.set(5, 6, PB.c("kuro", 1))
    cv.set(5, 7, PB.c("kuro", 0))
    cv.set(5, 8, PB.c("kuro", 0))

    # Wide dark twin-pane panoramic sunroof inset on 3/4 roof plane (x=18..46, y=5..7)
    cv.rect(18, 5, 46, 7, PB.c("kuro", 0))
    cv.rect(19, 6, 31, 7, PB.c("glass", 0))
    cv.rect(33, 6, 45, 7, PB.c("glass", 0))
    cv.vline(32, 5, 7, PB.c("kuro", 1))
    cv.hline(21, 26, 6, PB.c("glass", 4))
    cv.hline(20, 24, 7, PB.c("glass", 2))
    cv.hline(36, 41, 6, PB.c("glass", 3))

    # Near raised silver roof rail (y=8..9, x=10..51) + cant-rail highlight
    cv.hline(10, 51, 8, PB.c("white", 6))
    cv.hline(10, 51, 9, PB.c("steel", 5))
    for rx in (11, 30, 50):
        cv.set(rx, 9, PB.c("kuro", 1))
    cv.hline(6, 9, 9, PB.c("white", 6))
    cv.hline(52, 55, 9, PB.c("white", 6))

    # 2. 3-Row Side Glass + Signature Brushed-Chrome C-Pillar Fin + Windshield (y=10..15)
    for wy in range(10, 16):
        dy = wy - 10
        rx = 55 + (dy // 2)
        cv.hline(5, rx, wy, PB.c("coolwhite", 4))
        cv.set(4, wy, PB.c("coolwhite", 1))

    # Raked 3/4 front SUV windshield on right (x=52..60, y=5..15)
    for wy in range(5, 16):
        dy = wy - 5
        fx0 = 52 + (dy // 2)
        fx1 = 54 + (dy * 3 // 5)
        for wx in range(fx0, fx1 + 1):
            cv.set(wx, wy, PB.c("glass", 6 if (wx == fx0 + 1 and wy <= 10) else (4 if wx == fx1 else 2)))
        cv.set(fx1 + 1, wy, PB.c("kuro", 0))

    # Wrap-around rear tailgate privacy glass on left (x=5..8, y=9..14)
    cv.rect(5, 9, 8, 14, PB.c("glass", 1))
    cv.vline(5, 9, 14, PB.c("kuro", 0))
    cv.set(6, 10, PB.c("glass", 4))

    # 3-row side glasshouse (x=9..55, y=10..15)
    cv.rect(9, 10, 55, 15, PB.c("kuro", 0))
    paint_cabin_window(
        cv, 10, 11, 20, 14,
        gleam_x=13,
        headrest_xs=(14,),
        headrest_top=PB.c("coolwhite", 3),
        headrest_body=PB.c("kawara", 2),
    )
    # Signature Palisade / Sorento diagonal chrome C-pillar fin garnish (x=21..24, y=10..15)
    for wy in range(10, 16):
        shift = (15 - wy) // 3
        cv.set(21 + shift, wy, PB.c("white", 6))
        cv.set(22 + shift, wy, PB.c("steel", 6))
        cv.set(23 + shift, wy, PB.c("steel", 4))

    paint_cabin_window(
        cv, 26, 11, 39, 14,
        gleam_x=29,
        headrest_xs=(30,),
        headrest_top=PB.c("coolwhite", 4),
        headrest_body=PB.c("navy", 2),
    )
    paint_cabin_window(
        cv, 42, 11, 54, 14,
        gleam_x=45,
        headrest_xs=(46,),
        headrest_top=PB.c("coolwhite", 4),
        headrest_body=PB.c("navy", 2),
    )
    cv.hline(9, 55, 15, PB.c("steel", 6))

    # 3. Commanding Muscular Clamshell SUV Hood on Right (x=59..75, y=12..15)
    cv.hline(60, 73, 12, PB.c("coolwhite", 1))
    cv.hline(60, 74, 13, PB.c("white", 6))
    cv.hline(60, 75, 14, PB.c("coolwhite", 4))
    cv.hline(63, 72, 14, PB.c("coolwhite", 3))      # Hood power-dome crease
    cv.hline(59, 75, 15, PB.c("coolwhite", 5))
    cv.set(74, 12, PB.c("coolwhite", 0))
    cv.set(75, 13, PB.c("coolwhite", 0))
    cv.set(76, 14, PB.c("coolwhite", 0))
    cv.set(76, 15, PB.c("coolwhite", 0))

    # Pearl-white aero side mirror with LED repeater (x=51..54, y=14..15)
    cv.set(50, 14, PB.c("kuro", 1))
    cv.rect(51, 14, 54, 15, PB.c("white", 6))
    cv.set(54, 14, PB.c("glass", 6))
    cv.hline(51, 53, 15, PB.c("coolwhite", 3))
    cv.set(53, 16, PB.c("coolwhite", 2))

    # 4. Pearl-Coolwhite SUV Body + Dark Lower Cladding & Silver Skid Plates (y=16..25)
    for wy in range(16, 26):
        for wx in range(3, 77):
            if wx in (3, 76):
                col = PB.c("coolwhite", 0) if wy <= 22 else PB.c("asphalt", 0)
            elif wy == 16:
                col = PB.c("white", 6)
            elif wy == 17:
                col = PB.c("coolwhite", 5)
            elif wy == 18:
                col = PB.c("coolwhite", 4)
            elif wy == 19:
                col = PB.c("coolwhite", 3)
            elif wy == 20:
                col = PB.c("coolwhite", 2) if 10 <= wx <= 69 else PB.c("coolwhite", 3)
            elif wy == 21:
                col = PB.c("coolwhite", 5) if 10 <= wx <= 69 else PB.c("coolwhite", 4)
            elif wy == 22:
                col = PB.c("coolwhite", 2)
            elif wy == 23:
                col = PB.c("asphalt", 1)
            elif wy == 24:
                if 26 <= wx <= 53:
                    col = PB.c("steel", 5)
                elif wx <= 9 or wx >= 70:
                    col = PB.c("steel", 6)
                else:
                    col = PB.c("asphalt", 1)
            else:
                if wx <= 9 or wx >= 70:
                    col = PB.c("steel", 4)
                else:
                    col = PB.c("asphalt", 0)
            cv.set(wx, wy, col)

    # Door shutlines & satin-chrome pull handles
    for sx in (24, 40, 56):
        cv.vline(sx, 16, 22, PB.c("coolwhite", 1))
    for hx in (28, 44):
        cv.hline(hx, hx + 3, 17, PB.c("steel", 5))
        cv.hline(hx, hx + 3, 18, PB.c("coolwhite", 2))

    # 5. Vertical Palisade LED DRLs + Dark-Chrome Grille (Right) & Vertical Tail Lamps (Left)
    cv.rect(3, 15, 6, 20, PB.c("red", 2))
    cv.vline(4, 15, 19, PB.c("red", 5))
    cv.vline(5, 16, 19, PB.c("red", 4))
    cv.set(6, 17, PB.c("aka", 3))
    cv.set(5, 18, PB.c("white", 6))

    cv.rect(74, 15, 76, 21, PB.c("kuro", 0))
    cv.vline(75, 15, 20, PB.c("steel", 5))
    cv.hline(70, 73, 15, PB.c("white", 6))
    cv.vline(72, 15, 21, PB.c("white", 6))
    cv.vline(71, 16, 20, PB.c("glass", 6))
    cv.set(73, 17, PB.c("glass", 5))
    cv.set(73, 19, PB.c("glass", 5))
    cv.set(73, 18, PB.c("kuro", 1))
    cv.rect(75, 21, 76, 22, PB.c("white", 6))
    cv.set(75, 22, PB.c("blue", 3))

    # 6. Muscular Dark-Cladded Flagship SUV Wheels (rear cx=17, front cx=62)
    draw_alloy_wheel_8px(cv, 17, style="suv_bold", arch_mode="suv_clad")
    draw_alloy_wheel_8px(cv, 62, style="suv_bold", arch_mode="suv_clad")
    return cv


# ===========================================================================
# 5. mc-prop-kr-van-silver-l.png (80x32, 5x2, Staria / Carnival MPV Van L)
# ===========================================================================

def gen_van_silver_l() -> Canvas:
    cv = Canvas(80, 32)
    draw_ground_shadow(cv, 3, 76)

    # 1. High 3/4 Cool-Silver MPV Roof Plane (y=3..8, x=17..75)
    cv.hline(21, 73, 3, PB.c("kawara", 1))          # Far cant-rail contour
    cv.hline(19, 74, 4, PB.c("coolwhite", 5))       # Sunlit metallic roof edge
    cv.hline(18, 75, 5, PB.c("kawara", 6))
    cv.hline(17, 75, 6, PB.c("steel", 5))           # Stamped longitudinal van roof rib
    cv.hline(16, 75, 7, PB.c("kawara", 6))
    cv.hline(15, 75, 8, PB.c("white", 6))           # Near cant-rail specular lip
    # Rear aerodynamic roof spoiler on right tailgate (x=73..76, y=4..6)
    cv.hline(73, 76, 4, PB.c("coolwhite", 5))
    cv.set(76, 5, PB.c("red", 5))
    cv.set(76, 6, PB.c("kawara", 2))
    cv.set(76, 7, PB.c("kawara", 2))
    cv.set(76, 8, PB.c("kuro", 0))

    # 2. Smooth 1px-Stepped Mono-Volume Nose & Panoramic Windshield Facing LEFT (x=3..20, y=4..16)
    nose_curve = {
        4: 18,
        5: 17,
        6: 16,
        7: 15,
        8: 14,
        9: 13,
        10: 12,
        11: 11,
        12: 10,
        13: 8,
        14: 6,
        15: 5,
        16: 4,
    }
    for wy, lx in nose_curve.items():
        cv.set(lx - 1, wy, PB.c("kawara", 1))
        if wy <= 13:
            w_end = lx + 3
            for wx in range(lx, w_end + 1):
                if wx == lx + 1 and wy <= 11:
                    cv.set(wx, wy, PB.c("glass", 6))
                elif wx == lx + 2:
                    cv.set(wx, wy, PB.c("glass", 5 if wy <= 10 else 3))
                else:
                    cv.set(wx, wy, PB.c("glass", 2 if wy <= 9 else 1))
            cv.set(w_end + 1, wy, PB.c("kuro", 0))
            if w_end + 2 <= 16:
                cv.hline(w_end + 2, 16, wy, PB.c("kawara", 6 if wy <= 10 else 5))
        else:
            # Smooth mono-volume sloped silver hood top plane (y=14..16)
            cv.hline(lx, 14, wy, PB.c("coolwhite", 5 if wy == 14 else 4))
            if wy == 15:
                cv.hline(lx + 1, 13, wy, PB.c("kawara", 6))
            elif wy == 16:
                cv.hline(lx + 1, 14, wy, PB.c("steel", 5))

    # 3. Huge Low-Beltline Panoramic Side Passenger Windows (y=9..16, x=14..74)
    cv.rect(14, 9, 74, 16, PB.c("kuro", 0))
    # Staria signature dipped front driver window (drops to y=15 at x=15..26)
    paint_cabin_window(
        cv, 15, 10, 26, 15,
        gleam_x=18,
        headrest_xs=(22,),
        headrest_top=PB.c("coolwhite", 4),
        headrest_body=PB.c("blue", 2),
    )
    # Huge middle sliding-door panoramic window (x=29..49, y=10..15) with flush vertical vent mullions
    paint_cabin_window(
        cv, 29, 10, 49, 15,
        gleam_x=32,
        headrest_xs=(37, 45),
        headrest_top=PB.c("coolwhite", 4),
        headrest_body=PB.c("blue", 2),
    )
    cv.vline(35, 10, 15, PB.c("kuro", 1))
    cv.vline(43, 10, 15, PB.c("kuro", 1))

    # Huge rear lounge panoramic window (x=52..72, y=10..15)
    paint_cabin_window(
        cv, 52, 10, 72, 15,
        gleam_x=56,
        headrest_xs=(59, 67),
        headrest_top=PB.c("coolwhite", 3),
        headrest_body=PB.c("navy", 2),
    )
    cv.hline(28, 73, 16, PB.c("steel", 6))

    # Large MPV aero side mirror at left A-pillar (x=13..16, y=14..16)
    cv.rect(13, 14, 16, 16, PB.c("kuro", 0))
    cv.hline(14, 15, 14, PB.c("kawara", 6))
    cv.set(13, 15, PB.c("glass", 6))
    cv.set(15, 17, PB.c("kawara", 3))

    # 4. Cool-Silver / Slate Metallic Body & Sliding-Door Track Seam (y=17..25, x=3..76)
    for wy in range(17, 26):
        for wx in range(3, 77):
            if wx in (3, 76):
                col = PB.c("kawara", 1) if wy <= 23 else PB.c("kuro", 0)
            elif wy == 17:
                col = PB.c("coolwhite", 5) if wx >= 14 else PB.c("kawara", 6)
            elif wy == 18:
                col = PB.c("kawara", 6)
            elif wy == 19:
                col = PB.c("steel", 5)
            elif wy == 20:
                col = PB.c("kawara", 5)
            elif wy == 21:
                col = PB.c("kawara", 3) if 12 <= wx <= 70 else PB.c("kawara", 4)
            elif wy == 22:
                col = PB.c("steel", 5) if 12 <= wx <= 70 else PB.c("kawara", 4)
            elif wy == 23:
                col = PB.c("kawara", 3)
            elif wy == 24:
                col = PB.c("steel", 4) if 24 <= wx <= 53 else PB.c("kawara", 2)
            else:
                col = PB.c("ibushi", 1)
            cv.set(wx, wy, col)

    # Vertical front & sliding passenger door shutlines (x=14, 28, 50)
    for sx in (14, 28, 50):
        cv.vline(sx, 17, 24, PB.c("kawara", 2))
    # Signature Minivan Rear Sliding-Door Guide Track Seam (x=50..73, y=17..18)!
    cv.hline(50, 73, 17, PB.c("kuro", 1))
    cv.hline(50, 73, 18, PB.c("steel", 3))
    # Twin adjacent front + sliding door handles (classic MPV cue at x=23..25 and x=30..32)
    for hx in (23, 30):
        cv.hline(hx, hx + 2, 18, PB.c("white", 6))
        cv.set(hx + 1, 19, PB.c("kawara", 2))

    # 5. Left Horizontal Seamless LED Light Bar + Low Headlamp Pods & Right Vertical Pixel Tail Lamps
    cv.hline(4, 10, 17, PB.c("white", 6))
    cv.hline(4, 9, 18, PB.c("glass", 6))
    cv.rect(3, 19, 8, 23, PB.c("kuro", 0))
    cv.rect(5, 20, 7, 21, PB.c("glass", 5))
    cv.set(6, 20, PB.c("white", 6))
    cv.set(4, 20, PB.c("steel", 3))
    cv.set(4, 22, PB.c("steel", 4))
    cv.vline(3, 22, 23, PB.c("white", 6))
    cv.set(3, 23, PB.c("blue", 3))

    # Right Rear: Tall vertical pixel-matrix Staria tail lamps spanning y=9..21 at x=74..76!
    cv.rect(74, 9, 76, 21, PB.c("kuro", 0))
    for ty in range(10, 21):
        if ty == 18:
            cv.set(75, ty, PB.c("white", 6))
            cv.set(76, ty, PB.c("glass", 5))
        elif ty % 2 == 0:
            cv.set(75, ty, PB.c("red", 5))
            cv.set(76, ty, PB.c("red", 3))
        else:
            cv.set(75, ty, PB.c("aka", 3))
            cv.set(76, ty, PB.c("red", 2))
    cv.rect(73, 23, 76, 25, PB.c("kuro", 1))
    cv.hline(74, 75, 24, PB.c("red", 4))

    # 6. Multi-Spoke MPV Alloy Wheels (front cx=16, rear cx=61)
    draw_alloy_wheel_8px(cv, 16, style="turbine", arch_mode="metallic")
    draw_alloy_wheel_8px(cv, 61, style="turbine", arch_mode="metallic")
    return cv


# ===========================================================================
# Verification Helper & Main Entry
# ===========================================================================

def verify_and_write(
    im: Image.Image,
    filename: str,
    *,
    urban_class: str | None,
    min_colors: int,
    max_bias: float = 0.0,
    max_warm_y: float = 1.0,
) -> SpriteReport:
    sig = inspect.signature(save_and_verify)
    kwargs: dict[str, object] = {"urban_class": urban_class, "max_bias": max_bias}
    if "min_colors" in sig.parameters:
        kwargs["min_colors"] = min_colors
    rep = save_and_verify(im, filename, **kwargs)  # type: ignore[arg-type]
    bias, wy_pct = color_temp_stats(im)
    if rep.unique_colors < min_colors:
        raise AssertionError(
            f"{filename} unique_colors={rep.unique_colors} below required min_colors={min_colors}"
        )
    if bias > max_bias:
        raise AssertionError(f"{filename} yellow_bias={bias:+.2f} exceeds <= {max_bias:+.2f}")
    if wy_pct > max_warm_y:
        raise AssertionError(f"{filename} warmY={wy_pct:.2f}% exceeds strict <= {max_warm_y:.2f}%")
    if rep.pure_black_pixels != 0:
        raise AssertionError(f"{filename} pure_black_pixels={rep.pure_black_pixels}")
    print(f"       min_colors>={min_colors} OK | sha256={rep.pixel_sha256}")
    return rep


def main() -> None:
    jobs = [
        ("mc-prop-kr-ev-silver-r.png", gen_ev_silver_r, "car-side", 28),
        ("mc-prop-kr-sedan-silver-l.png", gen_sedan_silver_l, "car-side", 26),
        ("mc-prop-kr-hatch-cobalt-r.png", gen_hatch_cobalt_r, "car-side", 28),
        ("mc-prop-kr-suv-white-r.png", gen_suv_white_r, "truck-side", 30),
        ("mc-prop-kr-van-silver-l.png", gen_van_silver_l, "truck-side", 30),
    ]
    for filename, builder, uclass, min_cols in jobs:
        cv = builder()
        verify_and_write(
            cv.img,
            filename,
            urban_class=uclass,
            min_colors=min_cols,
            max_bias=0.0,
            max_warm_y=1.0,
        )
    print("Summary: 5/5 Korean side-view parked vehicles PASSED all VQA & palette gates!")


if __name__ == "__main__":
    main()
