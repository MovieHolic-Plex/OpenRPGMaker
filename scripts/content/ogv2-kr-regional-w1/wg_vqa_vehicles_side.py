#!/usr/bin/env python3
"""Wave 1 Korean Regional Cities — Worker G: Unified 3/4 Top-Down Korean Parked Vehicles (5 sprites).

Pure 1-pass pixel-sculpted generator locked to `fable-city.json` (`pv=0`, `av=0`,
`pure_black=0`, `warmY <= 1.0%`, `yellow_bias <= 0.0`), projecting horizontal vehicles
from the exact same 3/4 overhead camera as `wh_vqa_vehicles_nose.py` and
`wm_unified_buses_4dir.py`:
  - Cars (`64x32`, `4x2`):
      * `y=3..10` (`8px` tall): Broad 3/4 roof top plane (`kuro[0]` far contour, far & near
        cant-rail trims, panoramic dark vision glass on `ev-silver-r`, executive tinted
        sunroof on `sedan-silver-l`, two-tone roof rails + crossbars on `hatch-cobalt-r`).
      * `y=4..15` / `y=10..15`: True orthographic 3/4 sloped front windshield & rear glass
        parallelograms + `5px` 3/4 hood top plane & trunk deck top plane (lit 1 step brighter
        than vertical side door panels).
      * `y=16..25`: Sculpted vertical side doors, B/C pillars, beltline crease, lamps & arches.
      * `y=22..30`: `8x8` multi-spoke alloy wheels (`y=22..29`) + 2-step `asphalt` shadow.
  - SUV / MPV (`80x32`, `5x2`):
      * `y=2..10` (`9px` tall): Commanding 3/4 roof top plane (raised silver roof rails +
        twin-pane panoramic sunroof on `suv-white-r`; sleek 3-rib stamped roof on `van-silver-l`).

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
# Shared Primitives: 2-Step Asphalt Shadow, 8x8 Multi-Spoke Wheels, Glass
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
        cv.hline(cx - 3, cx + 4, 20, PB.c("steel", 5))
        cv.set(cx - 4, 21, PB.c("steel", 4))
        cv.set(cx + 5, 21, PB.c("steel", 3))
        cv.hline(cx - 3, cx + 4, 21, PB.c("kuro", 0))
        for wy in range(22, 26):
            cv.set(cx - 5, wy, PB.c("steel", 3) if wy <= 23 else PB.c("kuro", 1))
            cv.set(cx - 4, wy, PB.c("kuro", 0))
            cv.set(cx + 5, wy, PB.c("kuro", 0))
            cv.set(cx + 6, wy, PB.c("kuro", 1) if wy >= 24 else PB.c("steel", 2))
    elif arch_mode == "kei_clad":
        cv.hline(cx - 3, cx + 4, 20, PB.c("asphalt", 2))
        cv.set(cx - 4, 21, PB.c("asphalt", 1))
        cv.set(cx + 5, 21, PB.c("asphalt", 0))
        cv.hline(cx - 3, cx + 4, 21, PB.c("kuro", 0))
        for wy in range(22, 26):
            cv.set(cx - 5, wy, PB.c("asphalt", 1) if wy <= 23 else PB.c("kuro", 0))
            cv.set(cx - 4, wy, PB.c("kuro", 0))
            cv.set(cx + 5, wy, PB.c("kuro", 0))
            cv.set(cx + 6, wy, PB.c("asphalt", 0))
    else:
        cv.hline(cx - 3, cx + 4, 20, PB.c("steel", 5))
        cv.set(cx - 4, 21, PB.c("kawara", 4))
        cv.set(cx + 5, 21, PB.c("kawara", 3))
        cv.hline(cx - 3, cx + 4, 21, PB.c("kuro", 0))
        for wy in range(22, 26):
            cv.set(cx - 4, wy, PB.c("kuro", 0))
            cv.set(cx + 5, wy, PB.c("kuro", 0))

    # 8x8 rounded tire silhouette (y=22..29)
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
        rim = [
            (PB.c("white", 6), PB.c("steel", 5), PB.c("white", 5), PB.c("steel", 4)),
            (PB.c("steel", 5), PB.c("kuro", 1), PB.c("steel", 6), PB.c("kuro", 2)),
            (PB.c("white", 5), PB.c("steel", 6), PB.c("kuro", 1), PB.c("steel", 4)),
            (PB.c("steel", 4), PB.c("kuro", 2), PB.c("steel", 5), PB.c("steel", 3)),
        ]
    elif style == "suv_bold":
        rim = [
            (PB.c("white", 6), PB.c("steel", 5), PB.c("steel", 6), PB.c("steel", 4)),
            (PB.c("steel", 6), PB.c("kuro", 2), PB.c("white", 6), PB.c("steel", 3)),
            (PB.c("steel", 5), PB.c("steel", 6), PB.c("kuro", 1), PB.c("steel", 4)),
            (PB.c("steel", 3), PB.c("steel", 4), PB.c("steel", 5), PB.c("steel", 2)),
        ]
    elif style == "kei_sport":
        rim = [
            (PB.c("white", 6), PB.c("steel", 4), PB.c("white", 5), PB.c("steel", 3)),
            (PB.c("steel", 5), PB.c("kuro", 1), PB.c("steel", 6), PB.c("kuro", 2)),
            (PB.c("kuro", 2), PB.c("steel", 6), PB.c("kuro", 1), PB.c("steel", 4)),
            (PB.c("steel", 4), PB.c("steel", 3), PB.c("steel", 5), PB.c("steel", 2)),
        ]
    else:
        rim = [
            (PB.c("steel", 6), PB.c("white", 6), PB.c("steel", 5), PB.c("steel", 4)),
            (PB.c("white", 5), PB.c("kuro", 2), PB.c("steel", 6), PB.c("steel", 3)),
            (PB.c("steel", 5), PB.c("steel", 6), PB.c("kuro", 2), PB.c("steel", 4)),
            (PB.c("steel", 4), PB.c("steel", 3), PB.c("steel", 5), PB.c("steel", 2)),
        ]

    for dy, row in enumerate(rim):
        for dx, col in enumerate(row):
            cv.set(cx - 1 + dx, 24 + dy, col)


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

            for hx in headrest_xs:
                if hx <= wx <= hx + 1:
                    if wy == y1 - 2:
                        col = htop
                    elif wy == y1 - 1:
                        col = hbody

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

    # 1. 8px 3/4 Liquid-Silver Roof Top Plane + Seamless Panoramic Vision Glass Roof (y=3..10, x=9..41)
    cv.hline(11, 39, 3, PB.c("kuro", 0))               # Far-north roof contour
    cv.hline(10, 40, 4, PB.c("white", 6))              # Far liquid-silver cant-rail (sunlit NW)
    cv.set(10, 4, PB.c("coolwhite", 4))
    cv.set(40, 4, PB.c("coolwhite", 4))
    for wy in range(5, 9):
        cv.hline(9, 41, wy, PB.c("coolwhite", 5 if wy <= 6 else 4))
        cv.set(9, wy, PB.c("kawara", 4))
    cv.hline(9, 41, 9, PB.c("coolwhite", 5))           # Near liquid-silver cant-rail
    cv.hline(10, 41, 10, PB.c("white", 6))             # Crisp near cant-rail specular lip

    # Rear aerodynamic twin-slot roof spoiler + high-mount red stop bar across 3/4 roof (x=8..11, y=4..9)
    cv.vline(8, 5, 9, PB.c("kuro", 0))
    cv.vline(9, 4, 9, PB.c("coolwhite", 5))
    cv.vline(8, 6, 8, PB.c("red", 5))                  # High-mount LED brake strip
    cv.set(10, 5, PB.c("kuro", 1))                     # Aero spoiler slot
    cv.set(10, 8, PB.c("kuro", 1))

    # Seamless dark panoramic vision/solar glass roof inset on 3/4 plane (x=13..39, y=5..8 — matches ev-silver-nose!)
    cv.frame(13, 5, 39, 8, PB.c("ink", 0))
    for wy in range(6, 8):
        for wx in range(14, 39):
            if wx == 26:
                col = PB.c("kuro", 0)                  # Center solar roof division seam
            else:
                diag = (wx - 16) + (wy - 6) * 2
                if diag in (3, 4, 14, 15):
                    col = PB.c("glass", 4 if diag in (3, 14) else 3)
                elif diag in (5, 16):
                    col = PB.c("tile", 3)
                else:
                    col = PB.c("glass", 1 if wy == 6 else 0)
            cv.set(wx, wy, col)
    # Sleek silver shark-fin GPS antenna on rear vision roof (x=14..16, y=5..6)
    cv.hline(14, 15, 5, PB.c("white", 6))
    cv.hline(14, 16, 6, PB.c("steel", 4))

    # 2. Orthographic 3/4 Raked Front Windshield (x=40..48, y=4..15) & Fastback Rear Glass (x=5..11, y=4..14)
    for wy in range(4, 15):
        dy = wy - 4
        # Front 3/4 windshield parallelogram sloping from roof (40, 4..10) to cowl (47, 10..14)
        wx0 = 40 if wy <= 9 else 41 + (wy - 10)
        wx1 = min(47, 41 + (dy * 2) // 3)
        cv.set(wx0, wy, PB.c("coolwhite", 5) if wy >= 10 else PB.c("ink", 0))  # Near A-pillar blade
        for wx in range(wx0 + 1, wx1 + 1):
            rel = (wx - 41) + (dy // 2)
            if rel in (2, 3):
                col = PB.c("glass", 6 if rel == 2 else 5)
            elif rel == 4:
                col = PB.c("glass", 4)
            elif wx == wx1 and wy >= 10:
                col = PB.c("ink", 0)                   # Wiper cowl seam
            else:
                col = PB.c("glass", 2 if wy <= 9 else 1)
            cv.set(wx, wy, col)
        cv.set(wx1 + 1, wy, PB.c("kuro", 0))           # Far A-pillar contour

    # Fastback 3/4 sloped rear hatchback glass (x=5..10, y=5..13) + silver C-pillar blade
    for wy in range(5, 14):
        dy = wy - 5
        lx = max(5, 8 - dy // 2)
        rx = 9 if wy <= 9 else 10 + (wy - 10) // 2
        cv.set(lx, wy, PB.c("kuro", 0))
        for wx in range(lx + 1, rx + 1):
            cv.set(wx, wy, PB.c("glass", 4 if (wx + wy) % 5 == 0 else (2 if wy <= 9 else 1)))
        # Wide angled IONIQ 5 silver C-pillar blade
        cv.hline(rx + 1, rx + 3, wy, PB.c("coolwhite", 5 if wy <= 10 else 4))

    # Side blackout cabin greenhouse (x=13..44, y=11..15)
    for wy in range(11, 15):
        cv.hline(13, 41 + (wy - 11), wy, PB.c("kuro", 0))
    paint_cabin_window(
        cv, 15, 11, 27, 14,
        gleam_x=18,
        headrest_xs=(19,),
        headrest_top=PB.c("coolwhite", 4),
        headrest_body=PB.c("kawara", 3),
    )
    paint_cabin_window(
        cv, 30, 11, 41, 14,
        gleam_x=33,
        headrest_xs=(34,),
        headrest_top=PB.c("coolwhite", 4),
        headrest_body=PB.c("kawara", 3),
    )
    cv.hline(12, 45, 15, PB.c("steel", 6))

    # 3. 5px 3/4 Clamshell Silver Hood Top Plane (x=47..59, y=10..15) & Aero Tail Deck (x=4..9, y=12..15)
    # Visibly lit from top-left (white[6]/coolwhite[5..4]) — 1 step brighter than vertical side panels!
    cv.hline(48, 57, 10, PB.c("kuro", 0))              # Far-north hood contour
    cv.hline(48, 58, 11, PB.c("white", 6))             # Sunlit far clamshell crease
    cv.hline(48, 59, 12, PB.c("coolwhite", 5))         # Bright 3/4 hood top plane
    cv.hline(47, 59, 13, PB.c("coolwhite", 5))
    cv.hline(50, 57, 13, PB.c("coolwhite", 4))         # Subtle center aero dome shading
    cv.hline(47, 59, 14, PB.c("steel", 6))
    cv.hline(46, 59, 15, PB.c("white", 6))             # Near clamshell hood shutline ridge
    cv.set(57, 13, PB.c("white", 6))                   # Minimalist flat EV nose emblem
    cv.set(58, 11, PB.c("kawara", 2))
    cv.set(59, 11, PB.c("kuro", 0))
    cv.vline(60, 12, 15, PB.c("kuro", 0))
    cv.set(59, 12, PB.c("glass", 6))                   # Far-right corner pixel headlamp peek!

    # Rear aero tail deck shelf (x=4..11, y=13..15)
    cv.hline(5, 9, 13, PB.c("kuro", 0))
    cv.hline(4, 10, 14, PB.c("coolwhite", 5))
    cv.hline(4, 11, 15, PB.c("white", 6))
    cv.set(3, 15, PB.c("kuro", 0))

    # Digital slim aero camera mirror at A-pillar base (x=42..45, y=14..15)
    cv.rect(42, 14, 45, 15, PB.c("kuro", 0))
    cv.hline(43, 44, 14, PB.c("white", 6))
    cv.set(45, 14, PB.c("teal", 5))

    # 4. Vertical Sculpted Silver Flanks (1 step darker than hood/roof!) + 2:1 IONIQ Diagonal Slash (y=16..25)
    for wy in range(16, 26):
        for wx in range(3, 61):
            if wx in (3, 60):
                col = PB.c("kuro", 0)
            elif wy == 16:
                col = PB.c("steel", 6)
            elif wy == 17:
                col = PB.c("kawara", 6)
            elif wy == 18:
                col = PB.c("kawara", 5)
            elif wy == 19:
                col = PB.c("steel", 4)
            elif wy == 20:
                col = PB.c("kawara", 4)
            elif wy == 21:
                col = PB.c("kawara", 3)
            elif wy == 22:
                col = PB.c("kawara", 4) if 19 <= wx <= 44 else PB.c("kawara", 3)
            elif wy == 23:
                col = PB.c("kawara", 2)
            elif wy == 24:
                col = PB.c("steel", 5 if wx % 2 == 0 else 3) if 19 <= wx <= 44 else PB.c("asphalt", 2)
            else:
                col = PB.c("kuro", 1) if 19 <= wx <= 44 else PB.c("asphalt", 0)

            # Crisp 2:1 diagonal IONIQ 5 character crease across doors (x=21..39, y=17..22)
            if 21 <= wx <= 39 and 17 <= wy <= 22:
                diag = (wx - 23) - (wy - 17) * 2
                if diag in (0, 1):
                    col = PB.c("kawara", 2)
                elif diag in (2, 3):
                    col = PB.c("coolwhite", 4 if wy <= 19 else 3)

            cv.set(wx, wy, col)

    # Door shutlines, EV charge port & flush pop-out handles
    for sx in (18, 30, 44):
        cv.vline(sx, 16, 23, PB.c("kawara", 2))
    cv.frame(9, 17, 11, 19, PB.c("kawara", 2))
    cv.set(10, 18, PB.c("teal", 4))
    for hx in (21, 33):
        cv.hline(hx, hx + 2, 17, PB.c("white", 6))
        cv.hline(hx, hx + 2, 18, PB.c("kawara", 2))

    # 5. Parametric Pixel-LED Headlight Visor, Sky-Blue EV Plate & Crimson Pixel Taillight Bar
    cv.rect(3, 16, 7, 18, PB.c("ink", 0))
    for px_x in (4, 6):
        cv.set(px_x, 16, PB.c("red", 5))
        cv.set(px_x, 17, PB.c("red", 3))
    cv.set(5, 16, PB.c("aka", 3))
    cv.set(7, 16, PB.c("red", 4))
    cv.rect(3, 23, 7, 25, PB.c("asphalt", 1))
    cv.hline(4, 6, 24, PB.c("steel", 5))

    cv.rect(54, 16, 60, 18, PB.c("ink", 0))
    cv.set(55, 16, PB.c("white", 6))
    cv.set(55, 17, PB.c("glass", 6))
    cv.set(57, 16, PB.c("white", 6))
    cv.set(57, 17, PB.c("teal", 5))
    cv.set(59, 16, PB.c("glass", 6))
    cv.set(59, 17, PB.c("white", 6))
    # Sky-blue Korean EV front license plate (`blue[4..5]`)
    cv.rect(57, 19, 60, 20, PB.c("blue", 4))
    cv.hline(58, 59, 19, PB.c("blue", 5))
    cv.rect(55, 22, 60, 24, PB.c("kuro", 0))
    cv.hline(56, 59, 23, PB.c("steel", 4))

    # 6. 8x8 Aero-Spoke EV Wheels (rear cx=13, front cx=50)
    draw_alloy_wheel_8px(cv, 13, style="ev_parametric", arch_mode="ev_aero")
    draw_alloy_wheel_8px(cv, 50, style="ev_parametric", arch_mode="ev_aero")
    return cv


# ===========================================================================
# 2. mc-prop-kr-sedan-silver-l.png (64x32, 4x2, Sonata / K5 / Grandeur Sedan L)
# ===========================================================================

def gen_sedan_silver_l() -> Canvas:
    cv = Canvas(64, 32)
    draw_ground_shadow(cv, 3, 60)

    # 1. 8px Executive 3/4 Titanium-Silver Roof Top Plane + Tinted Sunroof + Shark-Fin (y=3..10, x=20..46)
    cv.hline(22, 44, 3, PB.c("kuro", 0))               # Far-north roof contour
    cv.hline(21, 45, 4, PB.c("white", 6))              # Far satin-chrome roof rail highlight
    for wy in range(5, 9):
        cv.hline(20, 46, wy, PB.c("coolwhite", 5 if wy <= 6 else 4))
        if wy >= 7:
            cv.hline(35, 45, wy, PB.c("kawara", 6))
    cv.hline(19, 47, 9, PB.c("white", 6))              # Signature Sonata/Grandeur chrome cant-rail
    cv.hline(19, 47, 10, PB.c("coolwhite", 5))

    # Tinted Executive Glass Sunroof on front half of 3/4 roof plane (x=23..34, y=5..8)
    cv.frame(23, 5, 34, 8, PB.c("ink", 0))
    for wy in range(6, 8):
        for wx in range(24, 34):
            diag = (wx - 25) + (wy - 6)
            if diag in (2, 3):
                col = PB.c("glass", 4 if diag == 2 else 3)
            else:
                col = PB.c("glass", 1 if wy == 6 else 0)
            cv.set(wx, wy, col)

    # Rear-roof Shark-Fin GPS Antenna sitting ON the 3/4 roof plane (x=41..43, y=4..6)
    cv.set(42, 4, PB.c("kuro", 2))
    cv.hline(41, 42, 5, PB.c("white", 6))
    cv.hline(41, 43, 6, PB.c("kawara", 3))

    # 2. Orthographic 3/4 Front Windshield (left x=14..20, y=4..15) & Rear Backlight (right x=46..52, y=4..14)
    for wy in range(4, 15):
        dy = wy - 4
        # Left front 3/4 windshield sloping down-left from roof (20, 4..10) to cowl (14, 10..14)
        wx0 = max(14, 20 - (dy * 2) // 3)
        wx1 = 20 if wy <= 9 else 19 - (wy - 10)
        cv.set(wx0 - 1, wy, PB.c("kuro", 0))           # Far A-pillar contour
        for wx in range(wx0, wx1):
            rel = (wx - wx0) + (dy % 3)
            if rel in (1, 2):
                col = PB.c("glass", 6 if rel == 1 else 5)
            elif wx == wx0 and wy >= 10:
                col = PB.c("ink", 0)                   # Wiper cowl
            else:
                col = PB.c("glass", 2 if wy <= 9 else 1)
            cv.set(wx, wy, col)
        cv.set(wx1, wy, PB.c("coolwhite", 5) if wy >= 10 else PB.c("ink", 0))  # Near A-pillar

        # Right rear 3/4 sloped sedan backlight glass (x=46..52, y=4..14) with defroster lines
        rx0 = 46 if wy <= 9 else 47 + (wy - 10) // 2
        rx1 = min(52, 46 + (dy * 2) // 3)
        cv.set(rx0, wy, PB.c("coolwhite", 4) if wy >= 10 else PB.c("ink", 0))  # Near C-pillar
        for wx in range(rx0 + 1, rx1 + 1):
            if wy in (7, 10):
                col = PB.c("tile", 3)                  # Rear defroster filament
            elif (wx + wy) % 5 == 0:
                col = PB.c("glass", 5)
            else:
                col = PB.c("glass", 2 if wy <= 9 else 1)
            cv.set(wx, wy, col)
        cv.set(rx1 + 1, wy, PB.c("kuro", 0))

    # Side Cabin Windows + Executive Headrests + Hofmeister Chrome Trim (x=18..48, y=11..15)
    cv.rect(18, 11, 48, 14, PB.c("kuro", 0))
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
    cv.vline(48, 11, 14, PB.c("steel", 6))
    cv.hline(16, 49, 15, PB.c("white", 6))

    # 3. 5px 3/4 Left Front Hood Top Plane (x=4..15, y=10..15) & 5px Right Trunk Deck Top Plane (x=51..60, y=10..15)
    # Front Hood Top Plane (visibly brighter than side doors!)
    cv.hline(6, 14, 10, PB.c("kuro", 0))               # Far-north hood contour
    cv.hline(5, 14, 11, PB.c("white", 6))              # Sunlit top-left hood leading edge
    cv.hline(4, 15, 12, PB.c("coolwhite", 5))          # Bright titanium 3/4 hood top
    cv.hline(4, 15, 13, PB.c("coolwhite", 4))
    cv.hline(6, 13, 13, PB.c("kawara", 6))             # Sculpted center hood power-dome crease
    cv.hline(4, 15, 14, PB.c("kawara", 6))
    cv.hline(4, 16, 15, PB.c("white", 6))              # Near hood fender crown highlight
    cv.vline(3, 12, 15, PB.c("kuro", 0))
    cv.set(4, 11, PB.c("kuro", 0))
    cv.set(5, 11, PB.c("glass", 6))                    # Far-left corner headlamp peek!

    # Rear 3/4 Trunk Decklid Top Plane (x=51..60, y=11..15) + Ducktail Spoiler Lip
    cv.hline(52, 58, 11, PB.c("kuro", 0))              # Far-north trunk contour
    cv.hline(51, 59, 12, PB.c("coolwhite", 5))
    cv.hline(50, 59, 13, PB.c("kawara", 6))
    cv.hline(49, 59, 14, PB.c("coolwhite", 4))
    cv.hline(49, 59, 15, PB.c("white", 6))              # Crisp ducktail & near quarter crease
    cv.set(59, 12, PB.c("white", 6))                   # Ducktail tip highlight
    cv.vline(60, 12, 15, PB.c("kuro", 0))

    # Body-colored aero side mirror on left front door (x=17..20, y=14..15)
    cv.rect(17, 14, 20, 15, PB.c("kuro", 0))
    cv.hline(18, 19, 14, PB.c("white", 6))
    cv.set(17, 14, PB.c("glass", 6))

    # 4. Sculpted Cool-Grey / Titanium Vertical Side Doors (1 step darker than roof/hood, y=16..25)
    for wy in range(16, 26):
        for wx in range(3, 61):
            if wx in (3, 60):
                col = PB.c("kuro", 0)
            elif wy == 16:
                col = PB.c("kawara", 6)
            elif wy == 17:
                col = PB.c("steel", 5)
            elif wy == 18:
                col = PB.c("kawara", 4)
            elif wy == 19:
                col = PB.c("kawara", 3)
            elif wy == 20:
                col = PB.c("kawara", 2)
            elif wy == 21:
                col = PB.c("steel", 5) if 8 <= wx <= 55 else PB.c("steel", 4)
            elif wy == 22:
                col = PB.c("kawara", 3)
            elif wy == 23:
                col = PB.c("steel", 5) if 20 <= wx <= 43 else PB.c("kawara", 2)
            elif wy == 24:
                col = PB.c("kawara", 2)
            else:
                col = PB.c("ibushi", 1)
            cv.set(wx, wy, col)

    for sx in (18, 33, 47):
        cv.vline(sx, 16, 24, PB.c("kawara", 1))
    for hx in (27, 40):
        cv.hline(hx, hx + 2, 17, PB.c("white", 6))
        cv.set(hx + 1, 18, PB.c("kawara", 2))

    # 5. Left Nose Swept LED DRL + Parametric Grille & Right Ruby Connected Taillight Bar
    cv.hline(4, 9, 16, PB.c("white", 6))
    cv.hline(4, 8, 17, PB.c("glass", 6))
    cv.rect(4, 18, 7, 19, PB.c("glass", 4))
    cv.set(5, 18, PB.c("white", 6))
    cv.rect(3, 19, 6, 23, PB.c("ink", 0))
    cv.set(4, 20, PB.c("steel", 4))
    cv.set(5, 22, PB.c("steel", 4))
    cv.vline(3, 21, 22, PB.c("white", 6))
    cv.set(3, 22, PB.c("blue", 4))

    cv.rect(55, 16, 60, 18, PB.c("red", 2))
    cv.hline(55, 59, 16, PB.c("red", 5))
    cv.hline(56, 59, 17, PB.c("aka", 3))
    cv.hline(55, 59, 18, PB.c("red", 4))
    cv.rect(56, 23, 60, 25, PB.c("kuro", 1))
    cv.hline(57, 59, 24, PB.c("steel", 6))

    # 6. 8x8 Multi-Spoke Executive Alloy Rims (front cx=14, rear cx=49)
    draw_alloy_wheel_8px(cv, 14, style="turbine", arch_mode="metallic")
    draw_alloy_wheel_8px(cv, 49, style="turbine", arch_mode="metallic")
    return cv


# ===========================================================================
# 3. mc-prop-kr-hatch-cobalt-r.png (64x32, 4x2, Casper / Ray / Morning R)
# ===========================================================================

def gen_hatch_cobalt_r() -> Canvas:
    cv = Canvas(64, 32)
    draw_ground_shadow(cv, 5, 58)

    # 1. 8px Upright Boxy Two-Tone Coolwhite 3/4 Roof Cap + Roof Rails & Crossbars (y=3..10, x=7..42)
    cv.hline(9, 40, 3, PB.c("kuro", 0))                # Far-north roof contour
    # Far raised roof rail (y=4, mount feet in kuro[1], anodized silver bar in steel[5])
    cv.hline(8, 41, 4, PB.c("steel", 5))
    for rx in (10, 24, 38):
        cv.set(rx, 4, PB.c("kuro", 1))

    # Broad Coolwhite 3/4 Roof Sheet (y=5..8)
    for wy in range(5, 9):
        cv.hline(7, 42, wy, PB.c("white", 6) if wy == 5 else PB.c("coolwhite", 5 if wy <= 7 else 4))
        cv.set(7, wy, PB.c("coolwhite", 2))

    # Two transverse brushed-aluminum luggage crossbars spanning across 3/4 roof (x=16..17 & x=31..32, y=5..8)
    for cbx in (16, 31):
        cv.vline(cbx, 5, 8, PB.c("white", 6))
        cv.vline(cbx + 1, 5, 8, PB.c("steel", 5))
        cv.vline(cbx + 2, 5, 8, PB.c("coolwhite", 2))   # Crossbar shadow on white roof

    # Near raised roof rail (y=9) + crisp two-tone roof header (y=10)
    cv.hline(8, 42, 9, PB.c("white", 6))
    for rx in (10, 24, 38):
        cv.set(rx, 9, PB.c("kuro", 1))
    cv.hline(7, 42, 10, PB.c("coolwhite", 4))

    # Rear hatch roof spoiler + high-mount stop LED at x=6..7, y=5..9
    cv.vline(6, 5, 9, PB.c("kuro", 0))
    cv.vline(7, 6, 8, PB.c("red", 5))

    # 2. Upright 3/4 Boxy Windshield (x=41..47, y=4..15) & Rear Hatch Glass (x=5..9, y=5..14)
    for wy in range(4, 15):
        dy = wy - 4
        wx0 = 41 if wy <= 9 else 42 + (wy - 10) // 2
        wx1 = min(46, 42 + dy // 2)
        cv.set(wx0, wy, PB.c("blue", 4) if wy >= 10 else PB.c("kuro", 0))
        for wx in range(wx0 + 1, wx1 + 1):
            cv.set(wx, wy, PB.c("glass", 6 if (wx == wx0 + 1 and wy <= 10) else (4 if wx == wx1 else 2)))
        cv.set(wx1 + 1, wy, PB.c("kuro", 0))

    for wy in range(5, 15):
        lx = 6 if wy <= 9 else 5
        cv.set(lx, wy, PB.c("kuro", 0))
        cv.hline(lx + 1, 8, wy, PB.c("glass", 5 if wy in (7, 8) else (2 if wy <= 10 else 1)))
        cv.set(9, wy, PB.c("blue", 4))

    # Boxy Side Cabin Windows with B-Pillar Blackout & Hidden C-Pillar Handle (x=10..42, y=11..15)
    cv.rect(10, 11, 42, 14, PB.c("kuro", 0))
    cv.vline(10, 11, 14, PB.c("blue", 3))
    cv.set(10, 12, PB.c("kuro", 0))
    cv.set(10, 13, PB.c("steel", 5))
    paint_cabin_window(
        cv, 12, 11, 23, 14,
        gleam_x=15,
        headrest_xs=(16,),
        headrest_top=PB.c("coolwhite", 4),
        headrest_body=PB.c("navy", 3),
    )
    cv.vline(25, 11, 14, PB.c("kuro", 1))
    paint_cabin_window(
        cv, 27, 11, 40, 14,
        gleam_x=30,
        headrest_xs=(31,),
        headrest_top=PB.c("coolwhite", 4),
        headrest_body=PB.c("navy", 3),
    )
    cv.hline(10, 42, 15, PB.c("kuro", 1))

    # 3. 5px 3/4 Cobalt Clamshell Kei Hood Top Plane (x=45..57, y=11..15 — occupies tile (3,0)!)
    # Lit 1 step brighter (`blue[5]` + `tile[6]`/`coolwhite[5]` specular) than vertical cobalt doors (`blue[3..1]`)!
    cv.hline(47, 55, 11, PB.c("kuro", 0))              # Far-north hood contour
    cv.hline(46, 56, 12, PB.c("blue", 5))              # Sunlit far hood ridge
    cv.hline(48, 53, 12, PB.c("tile", 6))              # Sky-sheen metallic highlight on top plane
    cv.hline(46, 56, 13, PB.c("blue", 5))
    cv.hline(46, 57, 14, PB.c("blue", 4))
    # Casper-signature twin hood nostril vents on 3/4 hood nose (x=54..55, y=13..14)
    cv.set(55, 13, PB.c("kuro", 1))
    cv.set(55, 14, PB.c("kuro", 1))
    cv.hline(45, 57, 15, PB.c("blue", 5))              # Near fender crown ridge
    cv.set(56, 11, PB.c("kuro", 0))
    cv.set(57, 12, PB.c("kuro", 0))
    cv.vline(58, 13, 15, PB.c("kuro", 0))
    cv.set(57, 13, PB.c("white", 6))                   # Far-right corner DRL peek

    # Two-tone coolwhite side mirror at A-pillar (x=39..42, y=14..15)
    cv.rect(39, 14, 42, 15, PB.c("kuro", 0))
    cv.hline(40, 41, 14, PB.c("white", 6))
    cv.set(42, 14, PB.c("glass", 6))

    # 4. Metallic Cobalt-Blue Vertical Body Flanks (1 step deeper than hood top, y=16..25, x=5..58)
    for wy in range(16, 26):
        for wx in range(5, 59):
            if wx in (5, 58):
                col = PB.c("kuro", 0)
            elif wy == 16:
                col = PB.c("blue", 4)
            elif wy == 17:
                col = PB.c("blue", 3)
            elif wy == 18:
                col = PB.c("navy", 3)
            elif wy == 19:
                col = PB.c("blue", 2)
            elif wy == 20:
                col = PB.c("navy", 1) if 19 <= wx <= 42 else PB.c("blue", 2)
            elif wy == 21:
                col = PB.c("blue", 3) if 20 <= wx <= 41 else PB.c("navy", 2)
            elif wy == 22:
                col = PB.c("blue", 1)
            elif wy == 23:
                col = PB.c("navy", 1)
            elif wy == 24:
                col = PB.c("steel", 4) if 20 <= wx <= 41 else (PB.c("steel", 5) if (wx <= 9 or wx >= 53) else PB.c("asphalt", 1))
            else:
                col = PB.c("asphalt", 0)
            cv.set(wx, wy, col)

    for sx in (11, 25, 42):
        cv.vline(sx, 16, 23, PB.c("navy", 0))
    cv.hline(28, 30, 17, PB.c("white", 6))
    cv.set(29, 18, PB.c("navy", 1))

    # 5. Casper Round Halo LED Ring Headlight + Parametric Hatch Taillights
    cv.rect(5, 15, 7, 18, PB.c("red", 3))
    cv.vline(6, 15, 17, PB.c("red", 5))
    cv.set(7, 16, PB.c("aka", 3))
    cv.set(6, 23, PB.c("red", 4))

    cv.hline(53, 57, 16, PB.c("white", 6))             # Upper brow LED DRL slit
    cv.rect(53, 18, 58, 22, PB.c("ink", 0))
    cv.set(55, 18, PB.c("white", 6))
    cv.set(54, 19, PB.c("glass", 6))
    cv.set(55, 19, PB.c("kuro", 1))
    cv.set(56, 19, PB.c("white", 6))
    cv.set(55, 20, PB.c("glass", 5))
    cv.rect(56, 21, 58, 22, PB.c("white", 6))
    cv.set(57, 22, PB.c("blue", 4))

    # 6. 8x8 Dark-Cladded Crossover Alloy Wheels (rear cx=14, front cx=47, y=22..29)
    draw_alloy_wheel_8px(cv, 14, style="kei_sport", arch_mode="kei_clad")
    draw_alloy_wheel_8px(cv, 47, style="kei_sport", arch_mode="kei_clad")
    return cv


# ===========================================================================
# 4. mc-prop-kr-suv-white-r.png (80x32, 5x2, Palisade / Sorento Pearl SUV R)
# ===========================================================================

def gen_suv_white_r() -> Canvas:
    cv = Canvas(80, 32)
    draw_ground_shadow(cv, 3, 76)

    # 1. 9px Commanding 3/4 Pearl-White SUV Roof + Silver Roof Rails + Twin Panoramic Sunroof (y=2..10, x=6..54)
    cv.hline(8, 52, 2, PB.c("kuro", 0))                # Far-north SUV roof contour
    # Far raised anodized silver roof rail (y=3)
    cv.hline(9, 51, 3, PB.c("steel", 5))
    for rx in (11, 30, 49):
        cv.set(rx, 3, PB.c("kuro", 1))
    cv.set(7, 3, PB.c("coolwhite", 4))
    cv.set(52, 3, PB.c("coolwhite", 4))

    # Broad Pearl-Coolwhite 3/4 Roof Sheet (y=4..8)
    for wy in range(4, 9):
        cv.hline(6, 54, wy, PB.c("white", 6) if wy == 4 else PB.c("coolwhite", 5 if wy <= 6 else 4))

    # Rear tailgate aerodynamic roof spoiler + red stop LED bar (x=4..8, y=3..9)
    cv.vline(4, 4, 8, PB.c("kuro", 0))
    cv.vline(5, 3, 8, PB.c("white", 6))
    cv.vline(4, 5, 7, PB.c("red", 5))
    cv.vline(6, 5, 8, PB.c("coolwhite", 3))

    # Wide Twin-Pane Dark Panoramic Sunroof Inset on 3/4 Roof Plane (x=17..47, y=4..8 — matches suv-navy-nose!)
    cv.frame(17, 4, 47, 8, PB.c("ink", 0))
    cv.vline(32, 4, 8, PB.c("kuro", 1))                # Sunroof center cross-bar
    for wx0, wx1, gx in ((18, 31, 21), (33, 46, 36)):
        for wy in range(5, 8):
            for wx in range(wx0, wx1 + 1):
                rel = (wx - gx) + (wy - 5)
                if rel in (1, 2):
                    col = PB.c("glass", 4 if rel == 1 else 3)
                else:
                    col = PB.c("glass", 1 if wy == 5 else 0)
                cv.set(wx, wy, col)
    # Shark-fin roof antenna at rear of roof (x=11..13, y=5..6)
    cv.hline(11, 12, 5, PB.c("white", 6))
    cv.hline(11, 13, 6, PB.c("steel", 4))

    # Near raised silver roof rail (y=9) + crisp pearl cant-rail (y=10)
    cv.hline(9, 52, 9, PB.c("white", 6))
    for rx in (11, 30, 50):
        cv.set(rx, 9, PB.c("kuro", 1))
    cv.hline(6, 8, 9, PB.c("coolwhite", 5))
    cv.hline(53, 55, 9, PB.c("coolwhite", 5))
    cv.hline(6, 55, 10, PB.c("white", 6))

    # 2. 3/4 Raked Front SUV Windshield (x=53..61, y=3..15) + 3-Row Side Glass + Chrome C-Pillar Fin
    for wy in range(3, 15):
        dy = wy - 3
        wx0 = 53 if wy <= 9 else 54 + (wy - 10) // 2
        wx1 = min(60, 54 + (dy * 3) // 5)
        cv.set(wx0, wy, PB.c("white", 6) if wy >= 10 else PB.c("ink", 0))
        for wx in range(wx0 + 1, wx1 + 1):
            rel = (wx - 54) + (dy // 2)
            cv.set(wx, wy, PB.c("glass", 6 if rel in (2, 3) else (4 if rel == 4 else (2 if wy <= 9 else 1))))
        cv.set(wx1 + 1, wy, PB.c("kuro", 0))

    # Wrap-around rear tailgate privacy glass on left (x=4..8, y=9..14)
    cv.rect(4, 9, 8, 14, PB.c("glass", 1))
    cv.vline(4, 9, 14, PB.c("kuro", 0))
    cv.set(6, 10, PB.c("glass", 5))

    # 3-Row Side Glasshouse (x=9..55, y=11..15)
    cv.rect(9, 11, 55, 14, PB.c("kuro", 0))
    paint_cabin_window(
        cv, 10, 11, 20, 14,
        gleam_x=13,
        headrest_xs=(14,),
        headrest_top=PB.c("coolwhite", 3),
        headrest_body=PB.c("kawara", 2),
    )
    for wy in range(11, 16):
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
    cv.hline(9, 56, 15, PB.c("steel", 6))

    # 3. 5px Commanding Muscular 3/4 Clamshell SUV Hood Top Plane (x=59..75, y=10..15)
    cv.hline(61, 73, 10, PB.c("kuro", 0))              # Far-north hood contour
    cv.hline(60, 74, 11, PB.c("white", 6))             # Sunlit far hood power ridge
    cv.hline(60, 75, 12, PB.c("white", 6))             # Bright 3/4 pearl hood top plane
    cv.hline(60, 75, 13, PB.c("coolwhite", 5))
    cv.hline(63, 72, 13, PB.c("coolwhite", 4))         # Sculpted center hood power-dome recess
    cv.hline(59, 75, 14, PB.c("white", 6))             # Near sunlit clamshell hood lip
    cv.hline(58, 74, 15, PB.c("coolwhite", 2))         # Crisp clamshell hood-to-fender shutline!
    cv.set(75, 15, PB.c("white", 6))
    cv.set(74, 10, PB.c("kuro", 0))
    cv.set(75, 11, PB.c("kuro", 0))
    cv.vline(76, 12, 15, PB.c("kuro", 0))
    cv.set(75, 12, PB.c("glass", 6))                   # Far-right corner DRL peek

    # Pearl-white aero side mirror with LED repeater (x=51..55, y=14..15)
    cv.rect(51, 14, 55, 15, PB.c("kuro", 0))
    cv.hline(52, 54, 14, PB.c("white", 6))
    cv.set(55, 14, PB.c("glass", 6))

    # 4. Vertical Pearl-Coolwhite SUV Flanks (1 step shaded vs top planes) + Cladding (y=16..25)
    for wy in range(16, 26):
        for wx in range(3, 77):
            if wx in (3, 76):
                col = PB.c("kuro", 0)
            elif wy == 16:
                col = PB.c("coolwhite", 4)
            elif wy == 17:
                col = PB.c("coolwhite", 3)
            elif wy == 18:
                col = PB.c("coolwhite", 3)
            elif wy == 19:
                col = PB.c("coolwhite", 2)
            elif wy == 20:
                col = PB.c("steel", 5) if 10 <= wx <= 69 else PB.c("coolwhite", 2)
            elif wy == 21:
                col = PB.c("coolwhite", 4) if 10 <= wx <= 69 else PB.c("coolwhite", 3)
            elif wy == 22:
                col = PB.c("coolwhite", 2)
            elif wy == 23:
                col = PB.c("asphalt", 1)
            elif wy == 24:
                col = PB.c("steel", 5) if 26 <= wx <= 53 else (PB.c("steel", 6) if (wx <= 9 or wx >= 70) else PB.c("asphalt", 1))
            else:
                col = PB.c("steel", 4) if (wx <= 9 or wx >= 70) else PB.c("asphalt", 0)
            cv.set(wx, wy, col)

    for sx in (24, 40, 56):
        cv.vline(sx, 16, 22, PB.c("coolwhite", 1))
    for hx in (28, 44):
        cv.hline(hx, hx + 3, 17, PB.c("white", 6))
        cv.hline(hx, hx + 3, 18, PB.c("coolwhite", 2))

    # 5. Vertical Palisade LED DRLs + Dark-Chrome Grille (Right) & Vertical Tail Lamps (Left)
    cv.rect(3, 15, 6, 20, PB.c("red", 2))
    cv.vline(4, 15, 19, PB.c("red", 5))
    cv.vline(5, 16, 19, PB.c("red", 4))
    cv.set(6, 17, PB.c("aka", 3))
    cv.set(5, 18, PB.c("white", 6))

    cv.rect(74, 15, 76, 21, PB.c("ink", 0))
    cv.vline(75, 15, 20, PB.c("steel", 5))
    cv.hline(70, 73, 15, PB.c("white", 6))
    cv.vline(72, 15, 21, PB.c("white", 6))
    cv.vline(71, 16, 20, PB.c("glass", 6))
    cv.set(73, 17, PB.c("glass", 5))
    cv.set(73, 19, PB.c("glass", 5))
    cv.rect(74, 21, 76, 22, PB.c("white", 6))
    cv.set(74, 22, PB.c("blue", 4))

    # 6. 8x8 Muscular Dark-Cladded SUV Wheels (rear cx=17, front cx=62)
    draw_alloy_wheel_8px(cv, 17, style="suv_bold", arch_mode="suv_clad")
    draw_alloy_wheel_8px(cv, 62, style="suv_bold", arch_mode="suv_clad")
    return cv


# ===========================================================================
# 5. mc-prop-kr-van-silver-l.png (80x32, 5x2, Staria / Carnival MPV Van L)
# ===========================================================================

def gen_van_silver_l() -> Canvas:
    cv = Canvas(80, 32)
    draw_ground_shadow(cv, 3, 76)

    # 1. 9px Sleek Ribbed Cool-Silver 3/4 MPV Roof Top Plane (y=2..10, x=16..75)
    cv.hline(19, 73, 2, PB.c("kuro", 0))                # Far-north MPV roof contour
    cv.hline(18, 74, 3, PB.c("white", 6))               # Sunlit far roof crown
    for wy in range(4, 9):
        cv.hline(16, 75, wy, PB.c("coolwhite", 5 if wy <= 5 else 4))
    # Stamped longitudinal structural roof ribs across 3/4 top deck (y=5 & y=7, x=20..71)
    cv.hline(20, 71, 5, PB.c("steel", 5))
    cv.hline(20, 71, 6, PB.c("white", 6))
    cv.hline(20, 71, 7, PB.c("kawara", 5))
    for tx in (36, 54):
        cv.vline(tx, 4, 8, PB.c("coolwhite", 3))        # Transverse roof panel seams
    cv.hline(15, 75, 9, PB.c("kawara", 6))              # Near metallic roof rail
    cv.hline(15, 75, 10, PB.c("white", 6))              # Crisp near cant-rail specular lip

    # Rear aerodynamic tailgate spoiler + high-mount red LED stop strip (x=73..76, y=3..9)
    cv.vline(76, 4, 9, PB.c("kuro", 0))
    cv.vline(75, 3, 8, PB.c("white", 6))
    cv.vline(76, 5, 7, PB.c("red", 5))

    # 2. 3/4 Mono-Volume Panoramic Windshield (x=8..18, y=3..14) & 5px Hood Nose (x=4..14, y=11..16)
    for wy in range(3, 14):
        dy = wy - 3
        wx0 = max(8, 17 - (dy * 4) // 5)
        wx1 = (18 - (9 - wy) // 3) if wy <= 9 else 15 - (wy - 10) // 2
        cv.set(wx0 - 1, wy, PB.c("kuro", 0))
        for wx in range(wx0, wx1 + 1):
            rel = (wx - wx0) + (dy % 3)
            if rel in (1, 2):
                col = PB.c("glass", 6 if rel == 1 else 5)
            elif wx == wx0 and wy >= 10:
                col = PB.c("ink", 0)
            else:
                col = PB.c("glass", 2 if wy <= 8 else 1)
            cv.set(wx, wy, col)
        cv.set(wx1 + 1, wy, PB.c("coolwhite", 5) if wy >= 9 else PB.c("steel", 4))

    # 5px 3/4 Mono-Volume Sloped Silver Hood Nose Plane (x=4..14, y=11..16)
    cv.hline(6, 12, 11, PB.c("kuro", 0))
    cv.hline(5, 13, 12, PB.c("white", 6))
    cv.hline(4, 13, 13, PB.c("coolwhite", 5))
    cv.hline(4, 14, 14, PB.c("coolwhite", 4))
    cv.hline(5, 14, 15, PB.c("kawara", 3))              # Crisp clamshell nose shutline above DRL!
    cv.set(4, 15, PB.c("white", 6))
    cv.vline(3, 13, 16, PB.c("kuro", 0))
    cv.set(4, 12, PB.c("kuro", 0))

    # 3. Huge Low-Beltline Panoramic Side Passenger Windows (y=11..16, x=15..74)
    cv.rect(15, 11, 74, 16, PB.c("kuro", 0))
    paint_cabin_window(
        cv, 16, 11, 26, 15,
        gleam_x=18,
        headrest_xs=(22,),
        headrest_top=PB.c("coolwhite", 4),
        headrest_body=PB.c("blue", 2),
    )
    paint_cabin_window(
        cv, 29, 11, 49, 15,
        gleam_x=32,
        headrest_xs=(37, 45),
        headrest_top=PB.c("coolwhite", 4),
        headrest_body=PB.c("blue", 2),
    )
    cv.vline(35, 11, 15, PB.c("kuro", 1))
    cv.vline(43, 11, 15, PB.c("kuro", 1))
    paint_cabin_window(
        cv, 52, 11, 72, 15,
        gleam_x=56,
        headrest_xs=(59, 67),
        headrest_top=PB.c("coolwhite", 3),
        headrest_body=PB.c("navy", 2),
    )
    cv.hline(28, 73, 16, PB.c("steel", 6))

    # Large MPV aero side mirror at left A-pillar (x=13..16, y=14..16)
    cv.rect(13, 14, 16, 16, PB.c("kuro", 0))
    cv.hline(14, 15, 14, PB.c("white", 6))
    cv.set(13, 15, PB.c("glass", 6))

    # 4. Cool-Silver Vertical MPV Flanks (1 step darker than 3/4 roof & hood, y=17..25, x=3..76)
    for wy in range(17, 26):
        for wx in range(3, 77):
            if wx in (3, 76):
                col = PB.c("kuro", 0)
            elif wy == 17:
                col = PB.c("kawara", 6)
            elif wy == 18:
                col = PB.c("steel", 5)
            elif wy == 19:
                col = PB.c("kawara", 5)
            elif wy == 20:
                col = PB.c("kawara", 4)
            elif wy == 21:
                col = PB.c("kawara", 2) if 12 <= wx <= 70 else PB.c("kawara", 3)
            elif wy == 22:
                col = PB.c("steel", 5) if 12 <= wx <= 70 else PB.c("kawara", 3)
            elif wy == 23:
                col = PB.c("kawara", 3)
            elif wy == 24:
                col = PB.c("steel", 4) if 24 <= wx <= 53 else PB.c("kawara", 2)
            else:
                col = PB.c("ibushi", 1)
            cv.set(wx, wy, col)

    for sx in (15, 28, 50):
        cv.vline(sx, 17, 24, PB.c("kawara", 2))
    cv.hline(50, 73, 17, PB.c("kuro", 1))
    cv.hline(50, 73, 18, PB.c("steel", 3))
    for hx in (23, 30):
        cv.hline(hx, hx + 2, 18, PB.c("white", 6))
        cv.set(hx + 1, 19, PB.c("kawara", 2))

    # 5. Left Seamless Horizontal LED DRL Bar + Low Headlamp Pods & Right Vertical Pixel Tail Lamps
    cv.hline(4, 12, 16, PB.c("white", 6))
    cv.hline(4, 10, 17, PB.c("glass", 6))
    cv.rect(3, 18, 8, 23, PB.c("ink", 0))
    cv.rect(5, 19, 7, 21, PB.c("glass", 5))
    cv.set(6, 19, PB.c("white", 6))
    cv.set(4, 20, PB.c("steel", 3))
    cv.vline(3, 21, 22, PB.c("white", 6))
    cv.set(3, 22, PB.c("blue", 4))

    cv.rect(74, 10, 76, 21, PB.c("kuro", 0))
    for ty in range(11, 21):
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

    # 6. 8x8 Multi-Spoke MPV Alloy Wheels (front cx=16, rear cx=61)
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
    # Verify 100% 16x16 tile cell occupancy for dist-pack local index stability
    tw, th = im.width // 16, im.height // 16
    for ty in range(th):
        for tx in range(tw):
            cell = im.crop((tx * 16, ty * 16, (tx + 1) * 16, (ty + 1) * 16))
            if cell.getbbox() is None:
                raise AssertionError(f"{filename} empty 16x16 tile cell ({tx}, {ty})")
    print(f"       min_colors>={min_colors} OK | cells={tw}x{th} full | sha256={rep.pixel_sha256}")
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
    print("Summary: 5/5 Unified 3/4 Korean parked vehicles PASSED all VQA, cell & palette gates!")


if __name__ == "__main__":
    main()
