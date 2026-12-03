#!/usr/bin/env python3
"""Wave 1 Korean Regional Cities — Worker H: VQA Nose & Rear Parked Vehicles (5 sprites).

Generates 5 distinct 3/4 top-down Korean `2x3` (`32x48`) parked passenger vehicles into
`tiledata/modern-city/ogv2-kr-regional-w1/pieces/` so Korean parking lots (`주차장`) and
building backyards mix executive sedans, midsize SUVs, sleek EVs, boxy compact `경차`,
and reverse-parked (`후면주차`) sedans instead of repeating 4 identical white SUVs:

  1. `mc-prop-kr-sedan-black-nose.png` (32x48, 2x3, min_colors=24) — Obsidian-black executive sedan (G80 / Grandeur)
  2. `mc-prop-kr-suv-navy-nose.png`    (32x48, 2x3, min_colors=26) — Deep-navy midsize SUV (Sorento / Tucson / Sportage)
  3. `mc-prop-kr-ev-silver-nose.png`   (32x48, 2x3, min_colors=26) — Silver-metallic EV crossover (Ioniq 5 / EV6, sky-blue EV plate)
  4. `mc-prop-kr-hatch-mint-nose.png`  (32x48, 2x3, min_colors=26) — Compact seafoam-mint boxy urban car (Casper / Ray)
  5. `mc-prop-kr-sedan-white-back.png` (32x48, 2x3, min_colors=26) — Pearl-coolwhite reverse-parked sedan (rear LED bar facing south)

Strictly locked to `fable-city.json` (`pv=0`, `av=0`, `pure_black=0`, `warmY <= 1.0%`, `yellow_bias <= 0.0`).
"""
from __future__ import annotations

import inspect
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from common import Canvas, PB, SpriteReport, color_temp_stats, save_and_verify as _common_save_and_verify  # noqa: E402


def save_and_verify(
    im: Image.Image,
    filename: str,
    *,
    min_colors: int = 24,
    urban_class: str = "car-nose",
    max_bias: float = 0.0,
) -> SpriteReport:
    """Verify via `common.save_and_verify` and enforce strict `min_colors` and `warmY <= 1.0%`."""
    kwargs: dict[str, object] = {"urban_class": urban_class, "max_bias": max_bias}
    sig = inspect.signature(_common_save_and_verify)
    if "min_colors" in sig.parameters:
        kwargs["min_colors"] = min_colors
    rep = _common_save_and_verify(im, filename, **kwargs)
    bias, wy_pct = color_temp_stats(im)
    if rep.unique_colors < min_colors:
        raise AssertionError(
            f"{filename} FAILED min_colors guard: unique_colors={rep.unique_colors} < {min_colors}"
        )
    if bias > max_bias or wy_pct > 1.0:
        raise AssertionError(
            f"{filename} FAILED strict VQA cool guard: bias={bias:+.2f} (max {max_bias:+.1f}), warmY={wy_pct:.2f}% (max 1.0%)"
        )
    return rep


def _draw_shadow_2step(cv: Canvas, x_left: int, x_right_body: int, y_top_shadow: int, y_bottom_tire: int) -> None:
    """Canonical 2-step opaque `asphalt` right & ground cast shadow matching `mc-prop-kr-suv-white-nose`."""
    sx0 = x_right_body + 1
    sx1 = x_right_body + 2
    for y in range(y_top_shadow, y_bottom_tire + 1):
        cv.set(sx0, y, PB.c("asphalt", 0))
        if y >= y_top_shadow + 2:
            cv.set(sx1, y, PB.c("asphalt", 1))
    cv.hline(x_left + 2, sx0, y_bottom_tire, PB.c("asphalt", 0))
    cv.hline(x_left + 3, sx1, y_bottom_tire + 1, PB.c("asphalt", 1))


def _draw_white_kr_plate(cv: Canvas, x0: int, y0: int, x1: int) -> None:
    """Crisp Korean white rectangular passenger license plate with blue left hologram strip."""
    cv.rect(x0 - 1, y0, x1 + 1, y0 + 2, PB.c("kuro", 0))
    cv.hline(x0, x1, y0, PB.c("white", 6))
    cv.hline(x0, x1, y0 + 1, PB.c("coolwhite", 5))
    cv.set(x0, y0, PB.c("blue", 4))
    cv.set(x0, y0 + 1, PB.c("blue", 3))
    for dx in range(2, (x1 - x0), 2):
        cv.set(x0 + dx, y0 + 1, PB.c("kuro", 2 if dx % 4 == 2 else 1))


def _draw_ev_blue_kr_plate(cv: Canvas, x0: int, y0: int, x1: int) -> None:
    """Crisp Korean sky-blue EV license plate (`친환경 전기차 번호판`, `blue[4..5]`)."""
    cv.rect(x0 - 1, y0, x1 + 1, y0 + 2, PB.c("kuro", 0))
    cv.hline(x0, x1, y0, PB.c("blue", 5))
    cv.hline(x0, x1, y0 + 1, PB.c("blue", 4))
    cv.set(x0, y0, PB.c("blue", 2))
    cv.set(x0, y0 + 1, PB.c("teal", 3))
    cv.set(x0 + 1, y0, PB.c("white", 6))
    for dx in (2, 4, 6, 8):
        if x0 + dx <= x1 - 1:
            cv.set(x0 + dx, y0 + 1, PB.c("navy", 0))


# ===========================================================================
# 1. mc-prop-kr-sedan-black-nose.png (32x48, 2x3)
# Korean executive obsidian-black sedan (제네시스 G80 / 그랜저 silhouette) facing SOUTH
# ===========================================================================
def build_sedan_black_nose() -> Image.Image:
    cv = Canvas(32, 48)
    _draw_shadow_2step(cv, x_left=3, x_right_body=28, y_top_shadow=10, y_bottom_tire=45)

    # 1) Subtle rear trunk edge + rear backlight sliver + 3/4 Obsidian Roof (y=6..18, x=4..27)
    cv.hline(7, 24, 5, PB.c("kuro", 1))
    cv.hline(6, 25, 6, PB.c("kawara", 4))
    cv.set(6, 6, PB.c("aka", 2))   # Subtle rear ruby corner tail peek
    cv.set(25, 6, PB.c("aka", 1))
    # Rear window sliver (y=7..8) + shark-fin antenna (x=15..16, y=6..8)
    cv.rect(5, 7, 26, 8, PB.c("kuro", 1))
    cv.rect(7, 7, 24, 8, PB.c("glass", 1))
    cv.hline(9, 13, 7, PB.c("glass", 3))
    cv.vline(15, 6, 8, PB.c("kawara", 5))
    cv.vline(16, 6, 8, PB.c("kuro", 0))

    # Main 3/4 Obsidian Roof Plane (y=9..18, x=4..27) with satin-chrome DLO trim & dark sunroof
    for y in range(9, 19):
        cv.set(4, y, PB.c("kuro", 0))
        cv.set(5, y, PB.c("steel", 5 if y <= 15 else 4))   # Satin-chrome left roof-rail trim
        cv.set(26, y, PB.c("steel", 2))                    # Shaded right chrome trim
        cv.set(27, y, PB.c("ink", 0))
        for x in range(6, 26):
            if y == 9:
                col = PB.c("kawara", 5 if x < 18 else 3)
            elif y == 18:
                col = PB.c("steel", 5 if x < 17 else 3)    # Crisp front roof header highlight
            elif 9 <= x <= 22 and 11 <= y <= 15:
                # Tinted executive sunroof glass (smooth deep glass + sky glint)
                if x in (9, 22) or y in (11, 15):
                    col = PB.c("ink", 0)
                elif (x - 10) + (y - 12) in (2, 3):
                    col = PB.c("glass", 3 if (x - 10) + (y - 12) == 2 else 2)
                else:
                    col = PB.c("glass", 0) if y <= 13 else PB.c("navy", 0)
            elif x < 13:
                col = PB.c("kawara", 3 if y <= 14 else 2)  # Cool sky sheen on obsidian clearcoat
            elif x < 20:
                col = PB.c("kuro", 2)
            else:
                col = PB.c("kuro", 1)
            cv.set(x, y, col)

    # 2) Sloped Front Windshield (y=19..27, x=4..27) + Side Mirrors (x=1..3 & x=28..30)
    for y in range(19, 28):
        dy = y - 19
        for x in range(4, 28):
            if x == 4:
                cv.set(x, y, PB.c("steel", 4 if y >= 22 else 3))  # Left A-pillar chrome/obsidian edge
            elif x == 27:
                cv.set(x, y, PB.c("ink", 0))
            elif x == 26:
                cv.set(x, y, PB.c("kuro", 2))
            elif x == 5 or y == 19:
                cv.set(x, y, PB.c("ink", 0))
            elif y == 27:
                # Recessed aero wiper cowl + twin wiper blades
                cv.set(x, y, PB.c("kuro", 3) if x in (8, 9, 10, 18, 19, 20) else PB.c("ink", 0))
            else:
                diag = (x - 6) + dy
                if y == 20 and 15 <= x <= 16:
                    col = PB.c("kuro", 2)                         # ADAS camera & mirror mount
                elif y >= 24 and 18 <= x <= 23:
                    # Interior dashboard binnacle & LHD steering wheel silhouette
                    col = PB.c("kawara", 2) if (y == 24 and 19 <= x <= 22) else PB.c("navy", 0)
                elif y == 25 and 8 <= x <= 14:
                    col = PB.c("glass", 1)                        # Passenger dash horizon
                elif diag in (3, 4, 5):
                    col = PB.c("glass", 6 if diag == 4 else 5)
                elif diag in (10, 11):
                    col = PB.c("glass", 5 if diag == 10 else 4)
                else:
                    col = PB.c("glass", 2 if y <= 22 else 1)
                cv.set(x, y, col)

    # Executive side mirrors with satin-chrome spear & cool LED repeater (x=1..3 & x=28..30, y=23..25)
    cv.rect(1, 23, 3, 25, PB.c("kuro", 1))
    cv.hline(1, 3, 23, PB.c("kawara", 4))
    cv.hline(1, 2, 24, PB.c("coolwhite", 5))
    cv.hline(2, 4, 25, PB.c("ink", 0))
    cv.rect(28, 23, 30, 25, PB.c("ink", 0))
    cv.hline(28, 29, 23, PB.c("kuro", 2))
    cv.hline(29, 30, 24, PB.c("coolwhite", 4))
    cv.hline(27, 29, 25, PB.c("ink", 0))

    # 3) Long Mirror-Polished Obsidian Executive Hood (y=28..35, x=3..28) with Power-Dome Creases
    for y in range(28, 36):
        for x in range(3, 29):
            if x == 3:
                col = PB.c("kuro", 1 if y <= 31 else 0)
            elif x == 28:
                col = PB.c("ink", 0)
            elif y == 28 and 4 <= x <= 27:
                col = PB.c("steel", 4 if x < 18 else 2)  # Crisp cowl-to-hood leading highlight
            elif x == 8:
                # Left sculpted power-dome specular crease
                col = PB.c("steel", 5 if y <= 32 else 4)
            elif x == 9:
                col = PB.c("kawara", 4 if y <= 31 else 3)
            elif x == 23:
                # Right power-dome shadow crease
                col = PB.c("ink", 0)
            elif 4 <= x <= 7:
                col = PB.c("kawara", 3 if y <= 31 else 2)
            elif 10 <= x <= 14:
                # Smooth mirror-clearcoat sky reflection dome
                col = PB.c("kawara", 3 if y <= 30 else 2)
            elif 15 <= x <= 18:
                col = PB.c("kuro", 3 if y <= 30 else 2)
            elif 19 <= x <= 22:
                col = PB.c("kuro", 2 if y <= 30 else 1)
            else:
                col = PB.c("kuro", 1 if y <= 30 else 0)
            cv.set(x, y, col)

    # Winged Genesis-style silver hood emblem at nose crown (x=13..18, y=33..34)
    cv.hline(13, 18, 33, PB.c("steel", 4))
    cv.hline(14, 17, 34, PB.c("steel", 6))
    cv.hline(15, 16, 34, PB.c("white", 6))

    # 4) Crest G-Matrix Grille, Twin Two-Line Quad LED Headlamps & White Plate (y=35..43)
    for y in range(35, 44):
        for x in range(3, 29):
            if x in (3, 28) or y == 43:
                cv.set(x, y, PB.c("ink", 0))
            else:
                cv.set(x, y, PB.c("kuro", 1 if x < 16 else 0))

    # Twin Two-Line Quad LED Headlamps (`두 줄 쿼드램프`, x=4..8 & x=23..27, y=35..38)
    for lx0, lx1, is_left in ((4, 8, True), (23, 27, False)):
        for x in range(lx0, lx1 + 1):
            cv.set(x, 35, PB.c("white", 6) if x not in (4, 27) else PB.c("orange", 4))
        cv.hline(lx0, lx1, 36, PB.c("ink", 0))
        cv.set(lx0 + 2, 36, PB.c("glass", 3))
        for x in range(lx0, lx1 + 1):
            cv.set(x, 37, PB.c("white", 6) if (lx0 + 1 <= x <= lx1 - 1) else PB.c("glass", 6))
            cv.set(x, 38, PB.c("glass", 4 if is_left else 3) if x in (lx0 + 1, lx1 - 1) else PB.c("kuro", 1))

    # Crest G-Matrix Chrome Grille (x=9..22, y=35..41, tapering into pentagonal crest at y=40..41)
    for y in range(35, 42):
        gx0 = 9 + (1 if y >= 40 else 0)
        gx1 = 22 - (1 if y >= 40 else 0)
        for x in range(gx0, gx1 + 1):
            if y == 35:
                col = PB.c("steel", 5 if x < 17 else 4)
            elif x == gx0:
                col = PB.c("steel", 5 if y <= 38 else 4)
            elif x == gx1 or y == 41:
                col = PB.c("steel", 3)
            else:
                if (x + y) % 2 == 0:
                    col = PB.c("steel", 3 if x < 17 else 2)
                else:
                    col = PB.c("ink", 0)
            cv.set(x, y, col)

    # White Korean Front License Plate across lower crest grille (x=12..19, y=39..40)
    _draw_white_kr_plate(cv, 12, 39, 19)

    # Lower executive chrome splitter & corner aero air curtains (y=41..43)
    cv.rect(4, 40, 8, 42, PB.c("ink", 0))
    cv.hline(5, 7, 41, PB.c("steel", 3))
    cv.rect(23, 40, 27, 42, PB.c("ink", 0))
    cv.hline(24, 26, 41, PB.c("steel", 2))
    cv.hline(8, 23, 42, PB.c("steel", 4))
    cv.hline(9, 15, 42, PB.c("steel", 5))

    # 5) Front Tires & Undercarriage (y=43..46)
    for tx0, tx1 in ((3, 7), (24, 28)):
        for y in range(43, 47):
            for x in range(tx0, tx1 + 1):
                if y == 46 and x in (tx0, tx1):
                    continue
                tread = (x in (tx0 + 1, tx1 - 1)) and y <= 45
                cv.set(x, y, PB.c("kuro", 2) if tread else PB.c("kuro", 0))
    cv.hline(8, 23, 44, PB.c("ink", 0))

    return cv.img


# ===========================================================================
# 2. mc-prop-kr-suv-navy-nose.png (32x48, 2x3)
# Korean deep-navy / cobalt SUV (투싼 / 스포티지 / 쏘렌토 silhouette) facing SOUTH
# ===========================================================================
def build_suv_navy_nose() -> Image.Image:
    cv = Canvas(32, 48)
    _draw_shadow_2step(cv, x_left=3, x_right_body=28, y_top_shadow=8, y_bottom_tire=45)

    # 1) Taller Deep-Navy SUV Roof (y=4..19, x=4..27) + Silver Roof Rails + Sunroof
    for y in range(4, 20):
        x0 = 6 if y == 4 else (5 if y == 5 else 4)
        x1 = 25 if y == 4 else (26 if y == 5 else 27)
        for x in range(x0, x1 + 1):
            if x == x0:
                col = PB.c("navy", 2 if y > 5 else 1)
            elif x == x1:
                col = PB.c("navy", 0)
            elif y == 4:
                col = PB.c("blue", 4 if x < 18 else 3)
            elif y == 19:
                col = PB.c("blue", 5 if x < 18 else 3)  # Sunlit front roof brow
            elif 9 <= x <= 22 and 7 <= y <= 16:
                # Wide dark panoramic sunroof with center bar at y=11
                if x in (9, 22) or y in (7, 11, 16):
                    col = PB.c("ink", 0)
                else:
                    diag = (x - 10) + (y - 8)
                    if diag in (3, 4, 9):
                        col = PB.c("glass", 4 if diag == 3 else 3)
                    else:
                        col = PB.c("glass", 0) if y in (8, 9, 12, 13) else PB.c("navy", 0)
            elif x + (y - 4) // 3 < 19:
                col = PB.c("blue", 4 if y < 14 else 3)
            elif x < 23:
                col = PB.c("navy", 3)
            else:
                col = PB.c("navy", 2)
            cv.set(x, y, col)

    # Shark-fin roof antenna (x=15..16, y=3..5)
    cv.vline(15, 3, 5, PB.c("blue", 5))
    cv.vline(16, 3, 5, PB.c("navy", 2))

    # Raised Anodized Silver Roof Rails (x=6..7 & x=24..25, y=5..18)
    for y in range(5, 19):
        mount = y in (5, 11, 18)
        cv.set(6, y, PB.c("kuro", 1) if mount else PB.c("coolwhite", 5))
        cv.set(7, y, PB.c("steel", 4) if mount else PB.c("steel", 6))
        cv.set(24, y, PB.c("steel", 5) if not mount else PB.c("steel", 3))
        cv.set(25, y, PB.c("kuro", 1) if mount else PB.c("steel", 4))

    # 2) Wide Sloped SUV Windshield (y=20..28, x=4..27) + Navy Side Mirrors
    for y in range(20, 29):
        dy = y - 20
        for x in range(4, 28):
            if x == 4:
                cv.set(x, y, PB.c("blue", 4 if y >= 23 else 3))
            elif x == 27:
                cv.set(x, y, PB.c("navy", 0))
            elif x == 26:
                cv.set(x, y, PB.c("navy", 2))
            elif x == 5 or y == 20:
                cv.set(x, y, PB.c("ink", 0))
            elif y == 28:
                cv.set(x, y, PB.c("kuro", 2) if x in (8, 9, 10, 18, 19, 20) else PB.c("kuro", 0))
            else:
                diag = (x - 6) + dy
                if y in (21, 22) and 15 <= x <= 16:
                    col = PB.c("kuro", 1)
                elif y >= 26 and 18 <= x <= 23:
                    col = PB.c("kuro", 2) if y == 26 else PB.c("ink", 0)
                elif diag in (3, 4, 5):
                    col = PB.c("glass", 6 if diag == 4 else 5)
                elif diag in (11, 12):
                    col = PB.c("glass", 5 if diag == 11 else 4)
                else:
                    col = PB.c("glass", 2 if y <= 24 else 1)
                cv.set(x, y, col)

    # Muscular Navy SUV Side Mirrors (x=1..3 & x=28..30, y=24..26)
    cv.rect(1, 24, 3, 26, PB.c("blue", 3))
    cv.hline(1, 3, 24, PB.c("blue", 5))
    cv.set(1, 25, PB.c("orange", 4))
    cv.hline(2, 4, 26, PB.c("kuro", 0))
    cv.rect(28, 24, 30, 26, PB.c("navy", 2))
    cv.hline(28, 30, 24, PB.c("blue", 3))
    cv.set(30, 25, PB.c("orange", 4))
    cv.hline(27, 29, 26, PB.c("kuro", 0))

    # 3) Muscular Deep-Navy Clamshell Hood (y=29..34, x=3..28) with Smooth 3D Dome Falloff
    for y in range(29, 35):
        dy = y - 29
        for x in range(3, 29):
            if x == 3:
                col = PB.c("navy", 1)
            elif x == 28:
                col = PB.c("navy", 0)
            elif y == 29 and 4 <= x <= 27:
                col = PB.c("blue", 5 if x < 19 else 4)
            elif x == 8:
                col = PB.c("blue", 5)            # Left muscular hood ridge
            elif x == 9 and y <= 32:
                col = PB.c("tile", 5)            # Metallic cobalt sky sheen along crease
            elif x == 23:
                col = PB.c("navy", 1)            # Right hood shadow crease
            elif 4 <= x <= 7:
                col = PB.c("blue", 4 if y <= 32 else 3)
            elif 9 <= x <= 22:
                # Diagonal sunlit-to-cobalt dome shading (no vertical split!)
                shade = x + dy * 2
                if shade <= 19:
                    col = PB.c("blue", 4)
                elif shade <= 24:
                    col = PB.c("blue", 3)
                else:
                    col = PB.c("navy", 3)
            else:
                col = PB.c("navy", 2)
            cv.set(x, y, col)

    # Brushed satin emblem above parametric grille (x=14..17, y=33)
    cv.hline(14, 17, 33, PB.c("coolwhite", 5))

    # 4) Dark Parametric Grille with Daytime LED Fangs + Silver Skid Plate (y=35..43)
    for y in range(35, 44):
        for x in range(3, 29):
            if x in (3, 28) or y == 43:
                cv.set(x, y, PB.c("kuro", 0))
            else:
                cv.set(x, y, PB.c("navy", 2 if x < 16 else 1))

    # Wide Dark Parametric Grille (x=7..24, y=35..39)
    for y in range(35, 40):
        for x in range(7, 25):
            if y in (35, 39) or x in (7, 24):
                col = PB.c("ink", 0)
            elif (x + y) % 2 == 0:
                col = PB.c("tile", 2) if x < 16 else PB.c("kuro", 2)
            else:
                col = PB.c("kuro", 0)
            cv.set(x, y, col)

    # Signature Daytime LED Fangs (`부메랑 / 파라메트릭 주간주행등`, outer wings stepping inward)
    fang_pixels_left = [
        (4, 35, PB.c("white", 6)), (5, 35, PB.c("white", 6)), (6, 35, PB.c("glass", 6)), (7, 35, PB.c("coolwhite", 5)),
        (5, 36, PB.c("white", 6)), (6, 36, PB.c("glass", 6)), (7, 36, PB.c("glass", 5)),
        (6, 37, PB.c("white", 6)), (7, 37, PB.c("glass", 5)),
        (7, 38, PB.c("coolwhite", 5)),
    ]
    for fx, fy, fcol in fang_pixels_left:
        cv.set(fx, fy, fcol)
        cv.set(31 - fx, fy, fcol)

    # Lower recessed vertical LED projector headlamp pods (x=4..6 & x=25..27, y=38..40)
    for px0 in (4, 25):
        cv.rect(px0, 38, px0 + 1, 40, PB.c("ink", 0))
        cv.set(px0 + 1 if px0 == 4 else px0, 38, PB.c("white", 6))
        cv.set(px0 + 1 if px0 == 4 else px0, 39, PB.c("glass", 5))

    # White Korean License Plate (x=11..20, y=39..40)
    _draw_white_kr_plate(cv, 11, 39, 20)

    # Brushed Silver Lower SUV Skid Plate with 3 Diffuser Slots (x=8..23, y=41..43)
    cv.rect(4, 41, 7, 42, PB.c("kuro", 1))
    cv.rect(24, 41, 27, 42, PB.c("kuro", 1))
    cv.hline(8, 23, 41, PB.c("kuro", 0))
    for x in range(8, 24):
        if x in (11, 15, 16, 20):
            cv.set(x, 42, PB.c("kuro", 1))
            cv.set(x, 43, PB.c("ink", 0))
        else:
            cv.set(x, 42, PB.c("coolwhite", 5 if x < 17 else 4))
            cv.set(x, 43, PB.c("steel", 4 if x < 17 else 3))

    # 5) Chunky SUV Front Tires & Undercarriage (y=42..46)
    for tx0, tx1 in ((3, 7), (24, 28)):
        for y in range(42, 47):
            for x in range(tx0, tx1 + 1):
                if y == 46 and x in (tx0, tx1):
                    continue
                if x in (tx0 + 1, tx1 - 1) and y in (43, 45):
                    col = PB.c("kuro", 2)
                elif x == tx0 + 2 and y == 44:
                    col = PB.c("steel", 1)
                else:
                    col = PB.c("kuro", 0)
                cv.set(x, y, col)
    cv.hline(8, 23, 44, PB.c("kuro", 0))

    return cv.img


# ===========================================================================
# 3. mc-prop-kr-ev-silver-nose.png (32x48, 2x3)
# Korean sleek silver-metallic electric crossover (아이오닉 5 / EV6) facing SOUTH
# ===========================================================================
def build_ev_silver_nose() -> Image.Image:
    cv = Canvas(32, 48)
    _draw_shadow_2step(cv, x_left=3, x_right_body=28, y_top_shadow=10, y_bottom_tire=45)

    # 1) Smooth Dark Vision Panoramic Glass Roof (y=6..18, x=4..27) + Liquid-Silver Cant Rails
    cv.hline(7, 24, 5, PB.c("steel", 3))
    for y in range(6, 19):
        x0 = 5 if y == 6 else 4
        x1 = 26 if y == 6 else 27
        for x in range(x0, x1 + 1):
            if x == x0:
                col = PB.c("steel", 3 if y > 7 else 2)
            elif x == x1:
                col = PB.c("steel", 1)
            elif x in (x0 + 1, x0 + 2):
                col = PB.c("white", 6) if x == x0 + 1 and y <= 14 else PB.c("coolwhite", 5)
            elif x in (x1 - 2, x1 - 1):
                col = PB.c("coolwhite", 4 if x == x1 - 2 else 2)
            elif y == 6:
                col = PB.c("coolwhite", 5 if x < 18 else 3)
            elif y == 18:
                col = PB.c("white", 6 if x < 18 else 5)   # Crisp aero roof-to-windshield header
            else:
                # Sleek frameless dark vision/solar glass roof (smooth bands, zero noisy checkerboard!)
                if x in (7, 24) or y in (7, 17):
                    col = PB.c("ink", 0)
                elif y == 12:
                    col = PB.c("kuro", 0)                 # Solar roof center division seam
                else:
                    diag = (x - 8) + (y - 8)
                    if diag in (3, 4):
                        col = PB.c("glass", 4 if diag == 3 else 3)
                    elif diag in (9, 10):
                        col = PB.c("tile", 3 if diag == 9 else 2)
                    elif y <= 11:
                        col = PB.c("glass", 1 if x < 16 else 0)
                    else:
                        col = PB.c("glass", 0) if x < 16 else PB.c("navy", 0)
            cv.set(x, y, col)

    # Sleek silver shark-fin antenna on rear vision roof (x=15..16, y=6..8)
    cv.vline(15, 6, 8, PB.c("white", 6))
    cv.vline(16, 6, 8, PB.c("steel", 4))

    # 2) Wide Raked Aerodynamic EV Windshield (y=19..27, x=4..27) + Digital Aero Side Mirrors
    for y in range(19, 28):
        dy = y - 19
        for x in range(4, 28):
            if x == 4:
                cv.set(x, y, PB.c("coolwhite", 5 if y >= 22 else 3))
            elif x == 27:
                cv.set(x, y, PB.c("steel", 1))
            elif x == 26:
                cv.set(x, y, PB.c("coolwhite", 2))
            elif x == 5 or y == 19:
                cv.set(x, y, PB.c("kuro", 0))
            elif y == 27:
                cv.set(x, y, PB.c("kuro", 2) if x in (9, 10, 18, 19) else PB.c("ink", 0))
            else:
                diag = (x - 6) + dy
                if y == 20 and 14 <= x <= 17:
                    col = PB.c("kuro", 1)                 # Wide EV ADAS sensor array
                elif y >= 25 and 18 <= x <= 23:
                    col = PB.c("steel", 2) if y == 25 else PB.c("kuro", 0)
                elif y == 25 and 9 <= x <= 16:
                    col = PB.c("tile", 2)                 # Panoramic EV dual-widescreen display glow
                elif diag in (3, 4, 5):
                    col = PB.c("glass", 6 if diag == 4 else 5)
                elif diag in (10, 11):
                    col = PB.c("glass", 5 if diag == 10 else 4)
                else:
                    col = PB.c("glass", 2 if y <= 23 else 1)
                cv.set(x, y, col)

    # Slim Digital Camera / Aero Side Mirrors (x=1..3 & x=28..30, y=23..24)
    cv.rect(1, 23, 3, 24, PB.c("coolwhite", 5))
    cv.set(1, 23, PB.c("white", 6))
    cv.set(1, 24, PB.c("teal", 5))
    cv.set(3, 24, PB.c("kuro", 1))
    cv.rect(28, 23, 30, 24, PB.c("coolwhite", 3))
    cv.set(30, 24, PB.c("teal", 5))
    cv.set(28, 24, PB.c("kuro", 1))

    # 3) Smooth Clamshell Silver-Metallic Aero Hood (y=28..34, x=3..28)
    for y in range(28, 35):
        dy = y - 28
        for x in range(3, 29):
            if x == 3:
                col = PB.c("steel", 2)
            elif x == 28:
                col = PB.c("steel", 1)
            elif y == 28 and 4 <= x <= 27:
                col = PB.c("white", 6 if x < 19 else 5)
            elif x == 5 + dy // 2:
                # Crisp Ioniq-style diagonal clamshell character crease (left)
                col = PB.c("white", 6)
            elif x == 26 - dy // 2:
                # Crisp diagonal clamshell crease (right)
                col = PB.c("steel", 3)
            elif x + dy < 18:
                col = PB.c("coolwhite", 5)
            elif x + dy < 23:
                col = PB.c("coolwhite", 4)
            elif x < 24:
                col = PB.c("steel", 5 if y <= 31 else 4)
            else:
                col = PB.c("kawara", 4 if y <= 31 else 3)
            cv.set(x, y, col)

    # Minimalist flat brushed-silver emblem on clamshell nose (x=15..16, y=33)
    cv.hline(15, 16, 33, PB.c("white", 6))

    # 4) Black Pixel-LED Horizontal Visor Bar + Sky-Blue EV Plate + Active Aero Flaps (y=35..43)
    cv.vline(3, 35, 43, PB.c("steel", 1))
    cv.vline(28, 35, 43, PB.c("kuro", 0))
    cv.rect(4, 35, 27, 38, PB.c("ink", 0))
    cv.hline(4, 27, 35, PB.c("kuro", 1))

    # Twin Rectangular Parametric Pixel-LED Clusters (left x=5..10, right x=21..26, y=36..37)
    for base_x in (5, 8, 21, 24):
        cv.set(base_x, 36, PB.c("white", 6))
        cv.set(base_x + 1, 36, PB.c("glass", 6))
        cv.set(base_x, 37, PB.c("glass", 6))
        cv.set(base_x + 1, 37, PB.c("teal", 5))
    # Illuminated pixel horizon bar linking left & right clusters (x=11..20, y=36)
    for x in range(11, 21):
        cv.set(x, 36, PB.c("glass", 5) if x % 2 == 1 else PB.c("tile", 2))
        cv.set(x, 37, PB.c("kuro", 1) if x in (15, 16) else PB.c("ink", 0))

    # Sculpted silver V-bumper band + clean angled Active Air Flap louvers (y=39..43)
    for y in range(39, 44):
        for x in range(4, 28):
            if y == 39:
                col = PB.c("coolwhite", 5 if x < 17 else 3)
            elif y == 40 and (x <= 9 or x >= 22):
                col = PB.c("coolwhite", 4 if x <= 9 else 2)
            elif y == 43:
                col = PB.c("steel", 3 if 8 <= x <= 23 else 1)
            elif 41 <= y <= 42 and 5 <= x <= 9:
                # Left angled aero louver (`//`)
                col = PB.c("steel", 5) if x in (6, 8) else PB.c("ink", 0)
            elif 41 <= y <= 42 and 22 <= x <= 26:
                # Right angled aero louver (`\\`)
                col = PB.c("steel", 3) if x in (23, 25) else PB.c("ink", 0)
            else:
                col = PB.c("kuro", 1)
            cv.set(x, y, col)

    # Crisp Sky-Blue Korean EV License Plate (`친환경 전기차 번호판`, x=11..20, y=39..40)
    _draw_ev_blue_kr_plate(cv, 11, 39, 20)
    # Brushed silver aero front lip under plate (x=9..22, y=42)
    cv.hline(9, 22, 42, PB.c("coolwhite", 4))
    cv.hline(10, 17, 42, PB.c("white", 6))

    # 5) Aero EV Tires & Flat Battery Undertray (y=43..46)
    for tx0, tx1 in ((3, 7), (24, 28)):
        for y in range(43, 47):
            for x in range(tx0, tx1 + 1):
                if y == 46 and x in (tx0, tx1):
                    continue
                cv.set(x, y, PB.c("kuro", 2) if (x == tx0 + 1 and y <= 45) else PB.c("kuro", 0))
    cv.hline(8, 23, 44, PB.c("ink", 0))

    return cv.img


# ===========================================================================
# 4. mc-prop-kr-hatch-mint-nose.png (32x48, 2x3)
# Compact Korean seafoam-mint / cool-teal boxy urban car (캐스퍼 / 레이, x=4..27, y=6..44) facing SOUTH
# ===========================================================================
def build_hatch_mint_nose() -> Image.Image:
    cv = Canvas(32, 48)
    # Slightly narrower compact `경차` footprint (x=4..27, y=6..44) + 2-step asphalt shadow
    _draw_shadow_2step(cv, x_left=4, x_right_body=27, y_top_shadow=10, y_bottom_tire=44)

    # 1) Coolwhite Two-Tone Contrast Roof (y=6..18, x=5..26) + Luggage Rack Crossbars
    for y in range(6, 19):
        x0 = 6 if y == 6 else 5
        x1 = 25 if y == 6 else 26
        for x in range(x0, x1 + 1):
            if x == x0:
                col = PB.c("teal", 3 if y > 7 else 2)     # Mint-teal roof pillar outer edge
            elif x == x1:
                col = PB.c("teal", 0)
            elif y == 6:
                col = PB.c("coolwhite", 4 if x < 18 else 3)
            elif y == 18:
                col = PB.c("white", 6 if x < 18 else 5)   # Upright boxy front roof brow
            elif x < 16:
                col = PB.c("white", 6 if y <= 13 else 5)
            elif x < 22:
                col = PB.c("coolwhite", 5 if y <= 13 else 4)
            else:
                col = PB.c("coolwhite", 3)
            cv.set(x, y, col)

    # Raised Black Side Roof Rails (x=6 & x=25, y=7..17) + Two Brushed-Aluminum Crossbars (y=9..10 & y=14..15)
    for y in range(7, 18):
        cv.set(6, y, PB.c("kuro", 1) if y in (7, 12, 17) else PB.c("steel", 3))
        cv.set(25, y, PB.c("kuro", 0) if y in (7, 12, 17) else PB.c("steel", 2))
    for cy in (9, 14):
        cv.hline(6, 25, cy, PB.c("steel", 6))
        cv.hline(7, 18, cy, PB.c("white", 6))
        cv.hline(6, 25, cy + 1, PB.c("coolwhite", 2))     # Crisp crossbar shadow on white roof
        cv.set(6, cy, PB.c("kuro", 1))
        cv.set(25, cy, PB.c("kuro", 0))

    # 2) Upright Boxy Compact Windshield (y=19..26, x=5..26) + Cute Side Mirrors (x=2..4 & x=27..29)
    for y in range(19, 27):
        dy = y - 19
        for x in range(5, 27):
            if x == 5:
                col = PB.c("teal", 4 if y >= 21 else 3)   # Upright seafoam-mint left A-pillar
            elif x == 26:
                col = PB.c("teal", 0)
            elif x == 25:
                col = PB.c("teal", 2)
            elif x == 6 or y == 19:
                col = PB.c("kuro", 0)
            elif y == 26:
                cv.set(x, y, PB.c("kuro", 2) if x in (9, 10, 17, 18) else PB.c("kuro", 0))
                continue
            else:
                diag = (x - 7) + dy
                if y == 20 and 15 <= x <= 16:
                    col = PB.c("kuro", 1)
                elif y >= 24 and 18 <= x <= 22:
                    col = PB.c("kuro", 2) if y == 24 else PB.c("ink", 0)
                elif diag in (3, 4):
                    col = PB.c("glass", 6 if diag == 3 else 5)
                elif diag == 9:
                    col = PB.c("glass", 4)
                else:
                    col = PB.c("glass", 2 if y <= 22 else 1)
            cv.set(x, y, col)

    # Compact Rounded Coolwhite/Mint Two-Tone Side Mirrors (x=2..4 & x=27..29, y=22..24)
    cv.rect(2, 22, 4, 23, PB.c("coolwhite", 5))
    cv.set(2, 22, PB.c("white", 6))
    cv.hline(3, 5, 24, PB.c("kuro", 1))
    cv.rect(27, 22, 29, 23, PB.c("coolwhite", 3))
    cv.hline(26, 28, 24, PB.c("kuro", 1))

    # 3) Cohesive Seafoam-Mint Boxy Hood (y=27..33, x=4..27) + Upper Brow LED Turn Strips
    for y in range(27, 34):
        dy = y - 27
        for x in range(4, 28):
            if x == 4:
                col = PB.c("teal", 2)
            elif x == 27:
                col = PB.c("teal", 0)
            elif y == 27 and 5 <= x <= 26:
                col = PB.c("teal", 5 if x < 19 else 4)
            elif x == 8 and 28 <= y <= 32:
                col = PB.c("teal", 5)                     # Left boxy hood crease highlight
            elif x == 23 and 28 <= y <= 32:
                col = PB.c("midori", 2)                   # Subtle cool-sage right hood crease
            else:
                shade = x + dy
                if shade <= 17:
                    col = PB.c("teal", 5)                 # Bright seafoam-mint sunlit dome
                elif shade <= 24:
                    col = PB.c("teal", 4)                 # Mid seafoam-mint
                else:
                    col = PB.c("teal", 3 if x < 25 else 2)
            cv.set(x, y, col)

    # Casper-signature slim upper brow DRL/turn slits & twin intercooler nostrils at y=33
    cv.hline(6, 9, 33, PB.c("white", 6))
    cv.hline(22, 25, 33, PB.c("coolwhite", 5))
    cv.rect(12, 32, 13, 33, PB.c("kuro", 1))
    cv.rect(18, 32, 19, 33, PB.c("kuro", 1))

    # 4) Dark Visor Grille with Cute Round/Ring LED Headlights + Mint Bumper & White Plate (y=34..42)
    for y in range(34, 43):
        for x in range(4, 28):
            if x == 4:
                col = PB.c("teal", 1)
            elif x == 27 or y == 42:
                col = PB.c("kuro", 0)
            elif 5 <= x <= 26 and 34 <= y <= 39:
                col = PB.c("ink", 0)
            elif y <= 40:
                col = PB.c("teal", 4 if x < 14 else 3)
            else:
                col = PB.c("teal", 3 if x < 14 else 2)
            cv.set(x, y, col)

    # Cute Circular Halo/Ring LED Headlights (`캐스퍼 원형 링 LED`, left cx=8, right cx=23)
    for cx in (8, 23):
        cv.hline(cx - 1, cx + 1, 35, PB.c("white", 6))
        cv.hline(cx - 1, cx + 1, 38, PB.c("glass", 6))
        cv.vline(cx - 2, 36, 37, PB.c("white", 6) if cx == 8 else PB.c("glass", 6))
        cv.vline(cx + 2, 36, 37, PB.c("glass", 6) if cx == 8 else PB.c("coolwhite", 5))
        cv.rect(cx - 1, 36, cx + 1, 37, PB.c("glass", 1))
        cv.set(cx, 36, PB.c("glass", 4))

    # Parametric pill-mesh grille slots between round LED rings (x=12..19, y=35..38)
    for y in (35, 37):
        for x in range(12, 20, 2):
            cv.set(x, y, PB.c("steel", 4 if x < 16 else 3))
    cv.hline(15, 16, 36, PB.c("coolwhite", 5))  # Center emblem inside visor
    cv.set(19, 36, PB.c("teal", 4))             # Cute turbo badge ring accent

    # White Korean License Plate (x=11..20, y=39..40) + Silver Mini Skid Trim (y=41)
    _draw_white_kr_plate(cv, 11, 39, 20)
    cv.hline(9, 22, 41, PB.c("steel", 5))
    cv.hline(10, 16, 41, PB.c("coolwhite", 5))

    # 5) Compact Narrow Tires (`경차 타이어`, x=4..7 & x=24..27, y=42..44)
    for tx0, tx1 in ((4, 7), (24, 27)):
        for y in range(42, 45):
            for x in range(tx0, tx1 + 1):
                cv.set(x, y, PB.c("kuro", 2) if (x == tx0 + 1 and y < 44) else PB.c("kuro", 0))
    cv.hline(8, 23, 43, PB.c("ink", 0))

    return cv.img


# ===========================================================================
# 5. mc-prop-kr-sedan-white-back.png (32x48, 2x3)
# Korean pearl-coolwhite sedan REVERSE-PARKED (nose NORTH, rear crimson LED bar SOUTH!)
# ===========================================================================
def build_sedan_white_back() -> Image.Image:
    cv = Canvas(32, 48)
    _draw_shadow_2step(cv, x_left=3, x_right_body=28, y_top_shadow=10, y_bottom_tire=45)

    # 1) Sculpted Front Hood Facing NORTH at Top of Sprite (y=5..12, curved front windshield brow)
    for y in range(5, 13):
        x0 = 7 if y == 5 else (6 if y == 6 else (5 if y <= 8 else 4))
        x1 = 24 if y == 5 else (25 if y == 6 else (26 if y <= 8 else 27))
        for x in range(x0, x1 + 1):
            # Curved front windshield band (arches 1px forward in center x=9..22)
            ws_top = 10 if 9 <= x <= 22 else 11
            if y == 5:
                col = PB.c("coolwhite", 1)
            elif x == x0:
                col = PB.c("coolwhite", 2)
            elif x == x1:
                col = PB.c("coolwhite", 0)
            elif y == 6 and (x in (7, 8) or x in (23, 24)):
                # Subtle ice-white front headlamp corner peek facing north
                col = PB.c("glass", 6) if x in (7, 24) else PB.c("white", 6)
            elif y >= ws_top and 6 <= x <= 25:
                # Foreshortened arched front windshield & wiper cowl ahead of cabin roof
                if y == ws_top:
                    col = PB.c("kuro", 1)
                else:
                    col = PB.c("glass", 4 if x in (9, 10, 11) else (2 if x < 16 else 1))
            elif x in (9, 22) and 7 <= y <= 9:
                col = PB.c("coolwhite", 3 if x == 9 else 2)  # Hood power creases converging north
            elif x < 16:
                col = PB.c("white", 6 if y <= 9 else 5)
            else:
                col = PB.c("coolwhite", 4 if x < 22 else 3)
            cv.set(x, y, col)

    # Forward Side Mirrors near Front A-Pillars (reverse-parked geometry: y=11..13, x=2..3 & x=28..29)
    cv.rect(2, 11, 3, 13, PB.c("coolwhite", 5))
    cv.set(2, 11, PB.c("white", 6))
    cv.hline(3, 4, 13, PB.c("kuro", 1))
    cv.rect(28, 11, 29, 13, PB.c("coolwhite", 3))
    cv.hline(27, 28, 13, PB.c("kuro", 1))

    # 2) Pearl-Coolwhite Cabin Roof (y=13..22, x=4..27) + Sleek Tinted Sunroof + Shark-Fin Antenna
    for y in range(13, 23):
        for x in range(4, 28):
            if x == 4:
                col = PB.c("coolwhite", 2)
            elif x == 27:
                col = PB.c("coolwhite", 0)
            elif x == 5:
                col = PB.c("glass", 2)        # Left side greenhouse window sliver
            elif x == 26:
                col = PB.c("glass", 1)        # Right side greenhouse window sliver
            elif y in (13, 22):
                col = PB.c("white", 6 if x < 17 else 5)
            elif 9 <= x <= 22 and 14 <= y <= 18:
                if x in (9, 22) or y in (14, 18):
                    col = PB.c("kuro", 0)
                elif (x - 10) + (y - 15) in (2, 3):
                    col = PB.c("glass", 4 if (x - 10) + (y - 15) == 2 else 3)
                else:
                    col = PB.c("glass", 0) if y <= 16 else PB.c("navy", 0)
            elif x in (7, 24):
                col = PB.c("coolwhite", 3 if x == 7 else 2)  # Roof drip-molding channels
            elif x < 16:
                col = PB.c("coolwhite", 5) if y >= 19 else PB.c("white", 6)
            elif x < 22:
                col = PB.c("coolwhite", 4)
            else:
                col = PB.c("coolwhite", 3)
            cv.set(x, y, col)

    # Rear-roof Shark-Fin Antenna (`샤크안테나`, x=15..16, y=19..21 + 1px cast shadow)
    cv.vline(15, 19, 21, PB.c("white", 6))
    cv.vline(16, 19, 21, PB.c("coolwhite", 2))
    cv.set(17, 21, PB.c("coolwhite", 1))

    # 3) Sloped Rear Backlight Window (`뒷유리`, y=23..30, x=4..27) with Continuous Defroster Filaments
    for y in range(23, 31):
        dy = y - 23
        for x in range(4, 28):
            if x == 4:
                col = PB.c("coolwhite", 2)
            elif x == 27:
                col = PB.c("coolwhite", 0)
            elif x == 5:
                col = PB.c("white", 6 if y >= 26 else 5)     # Left C-pillar widening into haunch
            elif x == 26:
                col = PB.c("coolwhite", 3 if y <= 26 else 2) # Right C-pillar
            elif x == 6 or y == 23 or y == 30:
                col = PB.c("kuro", 0 if y != 30 else 1)      # Black ceramic frit border & parcel shelf
            else:
                diag = (x - 7) + dy
                if diag in (3, 4, 5):
                    col = PB.c("glass", 6 if diag == 4 else 5)
                elif diag in (10, 11):
                    col = PB.c("glass", 5 if diag == 10 else 4)
                elif y in (26, 28):
                    # Continuous sleek horizontal rear-window defroster lines (`열선`)
                    col = PB.c("tile", 2 if x < 18 else 1)
                else:
                    col = PB.c("glass", 1 if y <= 27 else 0)
            cv.set(x, y, col)
    # High-mount LED third brake light (`보조제동등`) at top inside edge of rear glass
    cv.hline(12, 19, 24, PB.c("aka", 4))
    cv.hline(14, 17, 24, PB.c("red", 5))

    # 4) Sculpted Pearl-Coolwhite Rear Trunk Lid (`트렁크 리드`, y=31..35, x=3..28) + Ducktail Lip
    for y in range(31, 36):
        for x in range(3, 29):
            if x == 3:
                col = PB.c("coolwhite", 1)
            elif x == 28:
                col = PB.c("coolwhite", 0)
            elif y == 35 and 5 <= x <= 26:
                col = PB.c("white", 6 if x < 19 else 5)      # Ducktail spoiler lip highlight
            elif x in (7, 24):
                col = PB.c("coolwhite", 2 if x == 7 else 1)  # Trunk lid shutlines
            elif x < 15:
                col = PB.c("coolwhite", 5)
            elif x < 21:
                col = PB.c("coolwhite", 4)
            else:
                col = PB.c("coolwhite", 3)
            cv.set(x, y, col)
    # Chrome rear trunk emblem above taillight bar (x=15..16, y=34)
    cv.hline(15, 16, 34, PB.c("steel", 5))

    # 5) Crimson-Red Wrap-Around Connected LED Taillight Bar (`일자형 리어램프`, y=36..39, x=3..28)
    for x in range(3, 29):
        if x in (3, 28):
            cv.vline(x, 36, 39, PB.c("aka", 0))
            continue
        cv.set(x, 36, PB.c("red", 3) if (x <= 8 or x >= 23) else PB.c("aka", 1))
        if x in (5, 6, 25, 26):
            cv.set(x, 37, PB.c("pink", 5 if x in (5, 25) else 4))
        elif x <= 9 or x >= 22:
            cv.set(x, 37, PB.c("red", 5))
        else:
            cv.set(x, 37, PB.c("red", 4 if x < 17 else 3))
        if x in (7, 8, 23, 24):
            cv.set(x, 38, PB.c("white", 6) if x in (7, 23) else PB.c("glass", 6))
        elif x <= 6 or x >= 25:
            cv.set(x, 38, PB.c("red", 3 if x <= 6 else 2))
        elif x in (9, 22):
            cv.set(x, 38, PB.c("aka", 1))
        else:
            cv.set(x, 38, PB.c("coolwhite", 4 if x < 17 else 3))
        if x <= 8 or x >= 23:
            cv.set(x, 39, PB.c("coolwhite", 4 if x <= 8 else 2))
        else:
            cv.set(x, 39, PB.c("coolwhite", 2))
    cv.hline(4, 8, 36, PB.c("aka", 2))
    cv.hline(23, 27, 36, PB.c("aka", 1))

    # 6) Rear Bumper, Recessed White Korean Rear License Plate & Dual Chrome Exhaust Tips (y=40..44)
    for y in range(40, 44):
        for x in range(3, 29):
            if x in (3, 28):
                col = PB.c("kuro", 0)
            elif y <= 41 and (x <= 8 or x >= 23):
                col = PB.c("coolwhite", 4 if x <= 8 else 2)
            elif y <= 41 and 9 <= x <= 22:
                col = PB.c("steel", 2)
            else:
                col = PB.c("kuro", 1 if x < 16 else 0)
            cv.set(x, y, col)

    # Rear White Korean License Plate (x=11..20, y=40..41)
    _draw_white_kr_plate(cv, 11, 40, 20)

    # Slim red rear corner reflectors (x=4..5 & x=26..27, y=42)
    cv.hline(4, 5, 42, PB.c("red", 3))
    cv.hline(26, 27, 42, PB.c("red", 2))

    # Dual Brushed-Chrome Exhaust Tips (`듀얼 크롬 머플러 팁`, x=6..8 & x=23..25, y=42..43)
    for ex in (6, 23):
        cv.rect(ex, 42, ex + 2, 43, PB.c("steel", 5 if ex == 6 else 4))
        cv.set(ex, 42, PB.c("white", 6) if ex == 6 else PB.c("coolwhite", 5))
        cv.set(ex + 1, 43, PB.c("ink", 0))
    cv.hline(10, 21, 43, PB.c("steel", 2))
    for fx in (12, 15, 16, 19):
        cv.set(fx, 43, PB.c("ink", 0))

    # 7) Rear Tires & Undercarriage (y=43..46)
    for tx0, tx1 in ((3, 7), (24, 28)):
        for y in range(43, 47):
            for x in range(tx0, tx1 + 1):
                if y == 46 and x in (tx0, tx1):
                    continue
                tread = (x in (tx0 + 1, tx1 - 1)) and y <= 45
                cv.set(x, y, PB.c("kuro", 2) if tread else PB.c("kuro", 0))
    cv.hline(8, 23, 44, PB.c("ink", 0))

    return cv.img


def main() -> None:
    specs = [
        ("mc-prop-kr-sedan-black-nose.png", build_sedan_black_nose, 24),
        ("mc-prop-kr-suv-navy-nose.png", build_suv_navy_nose, 26),
        ("mc-prop-kr-ev-silver-nose.png", build_ev_silver_nose, 26),
        ("mc-prop-kr-hatch-mint-nose.png", build_hatch_mint_nose, 26),
        ("mc-prop-kr-sedan-white-back.png", build_sedan_white_back, 26),
    ]
    for filename, builder, min_cols in specs:
        im = builder()
        rep = save_and_verify(im, filename, min_colors=min_cols, urban_class="car-nose", max_bias=0.0)
        print(f"       sha256={rep.pixel_sha256} adj_dL={rep.adj_oklab_dl:.2f}")
    print("Summary: 5/5 Worker H Korean VQA nose/rear parked vehicles PASSED!")


if __name__ == "__main__":
    main()
