#!/usr/bin/env python3
"""Worker W09 — `beodeul-ogv2-v6` Carbon Medium 1-Pass Northern Imperial Capital Suite.

Produces 6 sprites for the Northern Imperial Capital & Plateau Fortress set:
1. `bd-v6-bld-imperial-palace-pavilion` (6x5 = 96x80px, 12f, double door at (2,4),(3,4))
2. `bd-v6-imperial-street-arc-lamp`     (1x3 = 16x48px, 12f, twin-globe magitech streetlamp)
3. `bd-v6-shadow-dagger-alley-cache`    (2x2 = 32x32px,  8f, back-alley operative dead-drop)
4. `bd-v6-magic-detection-gate`         (3x3 = 48x48px, 12f, walk-through center (1,2) clear)
5. `bd-v6-silver-coin-fountain-court`   (3x2 = 48x32px,  8f, white-stone silver-coin basin)
6. `bd-v6-northern-plateau-fort-wall`   (3x2 = 48x32px,  1f, seamless E-W frost basalt wall)

Strictly locked to `fable-city.json` (`pv=0, av=0, #000000=0px`), material-native dark
contours only, zero text/letters, and deterministic byte-identical static 16x16 cells.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from PIL import Image

WORKERS_DIR = Path(__file__).resolve().parent
if str(WORKERS_DIR) not in sys.path:
    sys.path.insert(0, str(WORKERS_DIR))

from ogv2_craft_v6 import (  # noqa: E402
    Canvas,
    Color,
    TRANSPARENT,
    draw_ground_shadow,
    draw_sparkle,
    fill_ashlar,
    fill_stone_top,
    fill_wood_planks,
    hash2d,
    rc,
    save_png_kit,
)


# ==============================================================================
# Shared Northern Imperial 3/4 Architectural & Material Sculpting Helpers
# ==============================================================================


def _draw_banded_pilaster(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    band_h: int = 3,
    seed: int = 11,
) -> None:
    """Sculpt an austere dichromatic black-and-white banded marble pilaster with gilded capital."""
    w = x1 - x0 + 1
    # Moulded black-marble plinth base (`y1-3 .. y1`)
    cv.rect(x0 - 1, y1 - 2, x1 + 1, y1, rc("kuro", 2))
    cv.hline(x0 - 1, x1 + 1, y1 - 3, rc("white", 5))
    cv.hline(x0 - 1, x1 + 1, y1, rc("kuro", 0))

    # Gilded classical capital (`y0 .. y0+3`)
    cv.hline(x0 - 1, x1 + 1, y0, rc("yellow", 5))
    cv.hline(x0 - 1, x1 + 1, y0 + 1, rc("yellow", 3))
    cv.px(x0 - 1, y0 + 1, rc("yellow", 5))
    cv.px(x1 + 1, y0 + 1, rc("yellow", 1))
    cv.hline(x0, x1, y0 + 2, rc("yellow", 2))
    cv.hline(x0, x1, y0 + 3, rc("kuro", 1))

    # Alternating polished dark obsidian-marble (`kuro`) and snow-marble (`white`/`coolwhite`) bands
    for y in range(y0 + 4, y1 - 3):
        band_idx = (y - (y0 + 4)) // max(2, band_h)
        ry = (y - (y0 + 4)) % max(2, band_h)
        is_dark = (band_idx % 2) == 1
        for dx in range(w):
            x = x0 + dx
            h = hash2d(x, y, seed)
            if dx == 0:
                c = rc("kuro", 1 if is_dark else 2)
            elif dx == w - 1:
                c = rc("kuro", 0) if is_dark else rc("coolwhite", 1)
            elif dx == 1:
                # Sunlit left flute bevel
                if is_dark:
                    c = rc("kuro", 5 if ry == 0 else 4)
                else:
                    c = rc("white", 6 if ry == 0 else 5)
            elif dx == w - 2 and w >= 4:
                # Shaded right flute
                c = rc("kuro", 2) if is_dark else rc("coolwhite", 2)
            else:
                if is_dark:
                    c = rc("kuro", 3 + (1 if (h & 7) == 0 else 0))
                else:
                    c = rc("white", 4) if (h & 3) != 0 else rc("coolwhite", 4)
            cv.px(x, y, c)


def _draw_imperial_eagle_crest(cv: Canvas, cx: int, cy: int) -> None:
    """Sculpt a crisp pictorial golden double-wing imperial eagle/griffin crest (ZERO text/letters)."""
    # Outstretched tiered golden wings (`cx-10 .. cx+10`)
    wing_rows = [
        (-4, 10, 4, 5),
        (-3, 9, 3, 5),
        (-2, 8, 2, 4),
        (-1, 6, 2, 4),
        (0, 4, 1, 3),
    ]
    for dy, span, inner, shade in wing_rows:
        y = cy + dy
        for dx in range(inner, span + 1):
            # Sunlit left wing
            l_idx = shade if (dx + dy) % 2 == 0 else max(2, shade - 1)
            cv.px(cx - dx, y, rc("yellow", l_idx))
            cv.px(cx - dx + 1, y, rc("yellow", min(5, l_idx + 1)))
            # Slightly deeper right wing (top-left directional sunlight)
            r_idx = max(1, l_idx - 1)
            cv.px(cx + dx, y, rc("yellow", r_idx))
            cv.px(cx + dx - 1, y, rc("orange", min(4, r_idx)))
        # Dark bronze under-feather contour tips
        cv.px(cx - span, y + 1, rc("yellow", 1))
        cv.px(cx + span, y + 1, rc("yellow", 0))

    # Central heraldic torso & breast shield (`cx-2 .. cx+2, cy-3 .. cy+2`)
    cv.rect(cx - 2, cy - 3, cx + 2, cy + 1, rc("yellow", 4))
    cv.vline(cx - 2, cy - 3, cy + 1, rc("yellow", 5))
    cv.vline(cx + 2, cy - 3, cy + 1, rc("yellow", 2))
    cv.px(cx, cy - 1, rc("white", 6))
    cv.px(cx, cy, rc("glass", 5))
    cv.px(cx, cy + 2, rc("yellow", 3))
    # Tail feathers fanned at base (`cy+2 .. cy+3`)
    for dx in (-2, 0, 2):
        cv.px(cx + dx, cy + 2, rc("yellow", 3 if dx <= 0 else 2))
    cv.px(cx, cy + 3, rc("yellow", 2))
    # Eagle head & imperial crown finial (`cy-6 .. cy-4`)
    cv.rect(cx - 1, cy - 5, cx + 1, cy - 4, rc("yellow", 5))
    cv.px(cx - 2, cy - 5, rc("yellow", 4))  # Profile beak facing left
    cv.px(cx, cy - 6, rc("white", 6))       # Crown jewel glint


# ==============================================================================
# 1. `bd-v6-bld-imperial-palace-pavilion` (6x5 = 96x80px, 12f, double door (2,4),(3,4))
# ==============================================================================


def build_imperial_palace_pavilion() -> list[Canvas]:
    """Austere & Grand Northern Imperial Capital State Ballroom Pavilion (`96x80`, 12f).

    - Striking black-and-white banded marble pilasters (`kuro[1..5]`, `white[2..6]`, `coolwhite[2..5]`).
    - Midnight-navy copper/slate mansard roof (`navy[1..4]`, `kawara[1..5]`) with golden
      double-wing imperial eagle crest on central classical pediment (ZERO text!).
    - Wide double black-iron & brass portal doors at `x=38..57, y=56..77` opening onto
      passable cells `(2,4),(3,4)` (`x=32..63, y=64..79`).
    - Arched crystal ballroom windows where cold azure-gold magic chandeliers twinkle
      STRICTLY inside ONLY 2 cells `(1,2)` (`x=16..31, y=32..47`) and `(4,2)` (`x=64..79, y=32..47`),
      keeping 28/30 (93.3%) of all 16x16 cells 100% byte-identical across 12 frames!
    """
    base = Canvas(96, 80)

    # 1. Ground Contact Shadow & Stepped Marble Terrace Plinth (`y=67..79`)
    base.rect(4, 77, 91, 78, rc("pavement", 0))
    base.hline(5, 90, 79, rc("ink", 0))
    base.hline(3, 92, 76, rc("kuro", 1))

    # Flanking dichromatic marble terrace plinths (`x=4..32` and `x=63..91, y=68..76`)
    for xa, xb in ((4, 32), (63, 91)):
        fill_stone_top(base, xa, 68, xb, 70, ramp="white", base=5, slab_w=6, slab_h=2, seed=103)
        base.rect(xa, 71, xb, 76, rc("kuro", 2))
        base.hline(xa, xb, 71, rc("coolwhite", 4))
        base.hline(xa, xb, 73, rc("white", 4))
        base.hline(xa, xb, 76, rc("kuro", 0))
        base.vline(xa, 68, 76, rc("kuro", 1))
        base.vline(xb, 68, 76, rc("kuro", 0))
        # Carved white marble balustrade railings on wing terraces (`y=64..68`)
        r_xa, r_xb = (xa + 2, xb - 3)
        base.hline(r_xa, r_xb, 64, rc("white", 6))
        base.hline(r_xa, r_xb, 65, rc("coolwhite", 3))
        for bx in range(r_xa + 1, r_xb, 3):
            base.vline(bx, 66, 68, rc("white", 5))
            base.vline(bx + 1, 66, 68, rc("coolwhite", 2))

    # Grand ceremonial entrance steps & navy-gold carpet in `(2,4),(3,4)` (`x=32..63, y=73..79`)
    for step_i, sy in enumerate((73, 75, 77)):
        inset = step_i
        xa, xb = 32 + inset, 63 - inset
        base.hline(xa, xb, sy, rc("white", 6 - (step_i % 2)))
        base.hline(xa, xb, sy + 1, rc("coolwhite", 3 - min(1, step_i)))
        base.px(xa, sy, rc("kuro", 2))
        base.px(xb, sy, rc("kuro", 1))
    # Royal midnight-navy runner carpet with brass trim down center steps (`x=41..54, y=73..79`)
    for y in range(73, 79):
        shade = 4 if (y % 2 == 0) else 2
        base.hline(42, 53, y, rc("navy", shade))
        base.px(41, y, rc("yellow", 4 if y % 2 == 0 else 2))
        base.px(54, y, rc("yellow", 3 if y % 2 == 0 else 1))

    # 2. Main Facade Ashlar Wall Volume (`x=5..90, y=28..72`)
    # Cool snow-marble recessed wall bays with horizontal dark obsidian stringcourses
    fill_ashlar(base, 5, 29, 90, 68, ramp="coolwhite", base=3, course_h=4, block_w=7, seed=109)
    for by in (36, 48, 60):
        base.hline(6, 89, by, rc("kuro", 2))
        base.hline(6, 89, by + 1, rc("white", 5))
    # Central projecting portico wall (`x=30..65, y=26..73`) slightly brighter forward plane
    fill_ashlar(base, 30, 27, 65, 72, ramp="white", base=4, course_h=4, block_w=6, seed=113)
    for by in (35, 47, 55):
        base.hline(31, 64, by, rc("kuro", 2))
    # Vertical shadow drop cast by central portico onto right wing (`x=66..67, y=29..68`)
    base.vline(66, 29, 68, rc("coolwhite", 1))
    base.vline(67, 30, 68, rc("coolwhite", 2))

    # 3. Six Striking Black-and-White Banded Marble Pilasters
    # Outer wings (`x=6..10`, `x=85..89`), portico outer (`x=29..33`, `x=62..66`), portal inner (`x=34..37`, `x=58..61`)
    _draw_banded_pilaster(base, 6, 30, 10, 68, band_h=3, seed=127)
    _draw_banded_pilaster(base, 85, 30, 89, 68, band_h=3, seed=131)
    _draw_banded_pilaster(base, 29, 28, 33, 72, band_h=3, seed=137)
    _draw_banded_pilaster(base, 62, 28, 66, 72, band_h=3, seed=139)
    _draw_banded_pilaster(base, 34, 30, 37, 72, band_h=3, seed=149)
    _draw_banded_pilaster(base, 58, 30, 61, 72, band_h=3, seed=151)

    # Decorative carved wall niches/pilaster strips at `x=11..14` and `x=81..84` framing the crystal bays
    for nx in (12, 82):
        base.vline(nx, 33, 62, rc("coolwhite", 2))
        base.vline(nx + 1, 33, 62, rc("white", 5))

    # 4. Grand Arched Ballroom Crystal Windows
    # Left window at `x=16..27, y=34..62` (upper chandelier bay `x=17..26, y=35..46` sits 100% in cell (1,2)!)
    # Right window at `x=68..79, y=34..62` (upper chandelier bay `x=69..78, y=35..46` sits 100% in cell (4,2)!)
    for wx0, wx1 in ((16, 27), (68, 79)):
        wcx = (wx0 + wx1) * 0.5
        # Banded stone & black-iron arch surround (`wx0-1 .. wx1+1, y=33..63`)
        for y in range(33, 63):
            for x in range(wx0 - 1, wx1 + 2):
                dx = x - wcx
                dy = y - 40.0
                if y < 40 and (dx * dx) / 46.0 + (dy * dy) / 49.0 > 1.0:
                    continue
                is_border = (
                    x in (wx0 - 1, wx1 + 1)
                    or y == 62
                    or (y < 40 and (dx * dx) / 31.0 + (dy * dy) / 34.0 >= 1.0)
                )
                if is_border:
                    band_c = rc("kuro", 1) if ((x + y) // 2) % 2 == 0 else rc("white", 5)
                    base.px(x, y, band_c)
                else:
                    # Deep cold azure-navy ballroom interior glass
                    dist_c = abs(dx)
                    if y < 46:
                        g_c = rc("navy", 2) if dist_c > 3.2 else rc("glass", 2)
                    else:
                        # Lower window shows subtle velvet drapery & marble ballroom floor gleam
                        g_c = rc("glass", 3 if (x + y) % 5 == 0 else 1)
                        if y >= 58:
                            g_c = rc("glass", 4 if abs(dx) < 2.5 else 2)
                    base.px(x, y, g_c)
        # Molded white-marble window sill (`y=62..64`)
        base.hline(wx0 - 1, wx1 + 1, 62, rc("white", 6))
        base.hline(wx0 - 1, wx1 + 1, 63, rc("coolwhite", 2))
        # Lower static golden mullion transom (`y=48..61` in row 3 — completely static!)
        base.hline(wx0, wx1, 48, rc("kuro", 1))
        base.hline(wx0, wx1, 49, rc("yellow", 3))
        base.hline(wx0, wx1, 55, rc("kuro", 1))
        for mx in (wx0 + 3, wx0 + 8):
            base.vline(mx, 49, 61, rc("kuro", 1))
        # Diagonal crystal glass reflection streaks on lower panes
        base.line(wx0 + 1, 53, wx0 + 2, 51, rc("glass", 5))
        base.line(wx0 + 5, 60, wx0 + 7, 57, rc("glass", 5))

    # Central Upper Ballroom Rose/Arched Clerestory Window above Portal (`x=40..55, y=33..46`, static!)
    for y in range(33, 47):
        for x in range(40, 56):
            dx = x - 47.5
            dy = y - 39.0
            if y < 39 and (dx * dx) / 60.0 + (dy * dy) / 36.0 > 1.0:
                continue
            if x in (40, 55) or y == 46 or (y < 39 and (dx * dx) / 42.0 + (dy * dy) / 22.0 >= 1.0):
                base.px(x, y, rc("kuro", 1) if (x + y) % 2 == 0 else rc("yellow", 4))
            else:
                rad = math.hypot(dx, dy + 1.0)
                if rad < 2.3:
                    base.px(x, y, rc("glass", 6))
                elif rad < 4.5:
                    base.px(x, y, rc("glass", 4))
                else:
                    base.px(x, y, rc("navy", 2))
    base.vline(47, 34, 45, rc("yellow", 3))
    base.vline(48, 34, 45, rc("kuro", 1))
    base.hline(41, 54, 40, rc("yellow", 3))

    # 5. Wide Double Black-Iron & Brass Portal Doors (`x=38..57, y=56..77`)
    # Banded marble & gilt portal architrave + crystal fanlight (`x=37..58, y=49..56`)
    for y in range(49, 56):
        for x in range(37, 59):
            dx = x - 47.5
            dy = y - 55.5
            r2 = (dx * dx) / 118.0 + (dy * dy) / 42.0
            if r2 > 1.0:
                continue
            if r2 >= 0.72:
                base.px(x, y, rc("kuro", 1) if (x + y) % 2 == 0 else rc("white", 5))
            else:
                # Cold azure-crystal transom fanlight with radial brass bars
                is_spoke = abs(dx) < 0.8 or abs(abs(dx) - abs(dy) * 1.4) < 0.75
                base.px(x, y, rc("yellow", 4) if is_spoke else rc("glass", 5 if abs(dx) < 4 else 3))
    base.hline(37, 58, 55, rc("yellow", 4))

    # Heavy double wrought black-iron & brass leaves (`x=38..57, y=56..77`)
    base.rect(38, 56, 57, 76, rc("kuro", 1))
    base.frame(38, 56, 57, 76, rc("kuro", 0))
    # Central meeting stile (`x=47..48`) in dark iron + burnished brass astragal
    base.vline(47, 56, 76, rc("yellow", 3))
    base.vline(48, 56, 76, rc("kuro", 0))
    # Left leaf (`x=39..46`) & right leaf (`x=49..56`) coffered iron & brass panels
    for lx0, lx1, light_b in ((40, 45, 1), (50, 55, 0)):
        # Upper leaded azure-glass grille (`y=58..63`)
        base.rect(lx0, 58, lx1, 63, rc("glass", 4 if light_b else 3))
        base.frame(lx0, 58, lx1, 63, rc("yellow", 4 if light_b else 3))
        base.vline(lx0 + 2, 59, 62, rc("kuro", 1))
        base.hline(lx0 + 1, lx1 - 1, 60, rc("kuro", 1))
        # Middle & lower coffered black-iron plates with brass molding (`y=65..69` & `y=71..75`)
        for py0, py1 in ((65, 69), (71, 75)):
            base.rect(lx0, py0, lx1, py1, rc("steel", 2 if light_b else 1))
            base.frame(lx0, py0, lx1, py1, rc("yellow", 3 if light_b else 2))
            base.hline(lx0 + 1, lx1 - 1, py0 + 1, rc("kuro", 3 if light_b else 2))
    # Twin brass ring knockers at `x=44, y=67` and `x=51, y=67` + brass threshold at `y=76..77`
    base.rect(44, 66, 45, 68, rc("yellow", 5))
    base.px(44, 67, rc("kuro", 0))
    base.rect(50, 66, 51, 68, rc("yellow", 4))
    base.px(51, 67, rc("kuro", 0))
    base.hline(38, 57, 76, rc("yellow", 3))
    base.hline(38, 57, 77, rc("white", 5))

    # Static ceremonial iron & brass lanterns flanking the grand portal (`x=31..33` & `x=62..64, y=57..62`)
    for lx in (31, 63):
        base.hline(lx - 1, lx + 1, 57, rc("kuro", 0))
        base.rect(lx - 1, 58, lx + 1, 60, rc("glass", 5))
        base.px(lx, 59, rc("white", 6))
        base.hline(lx - 1, lx + 1, 61, rc("yellow", 3))

    # 6. 3/4 Midnight-Navy Copper/Slate Mansard Roof & Classical Eagle Pediment (`y=2..29`)
    # Moulded white-marble entablature, dentil frieze & navy cornice (`x=3..92, y=26..29`)
    base.hline(3, 92, 26, rc("white", 6))
    for x in range(4, 92):
        base.px(x, 27, rc("kuro", 2) if x % 2 == 0 else rc("white", 4))
    base.hline(4, 91, 28, rc("coolwhite", 3))
    base.hline(4, 91, 29, rc("kuro", 1))

    # Sloped 3/4 midnight-navy & slate mansard roof (`y=7..25`)
    for y in range(7, 26):
        t = (y - 7) / 18.0
        inset = int(round((1.0 - t) * 7.0)) + 3
        xa, xb = inset, 95 - inset
        course = (y - 7) // 3
        ry = (y - 7) % 3
        for x in range(xa, xb + 1):
            stagger = 2 if (course % 2 == 1) else 0
            rx = (x + stagger) % 5
            h = hash2d(x // 3, course, 163)
            if x in (xa, xb):
                c = rc("navy", 0)
            elif y <= 10:
                # Flat 3/4 upper roof deck in oxidized slate/copper (`kawara[4..6]`, `navy[4]`)
                c = rc("kawara", 5 if y == 8 else 4) if (x + y) % 3 != 0 else rc("navy", 4)
            elif ry == 2 or rx == 0:
                c = rc("navy", 1 if x > 56 else 2)
            elif ry == 0:
                c = rc("kawara", 4 if x < 54 else 3) if (h & 3) == 0 else rc("navy", 4 if x < 54 else 3)
            else:
                c = rc("navy", 3 if x < 56 else 2) if (h & 1) == 0 else rc("kawara", 3 if x < 56 else 2)
            base.px(x, y, c)

    # Crisp 3/4 upper roof deck curb & wrought-iron/gold balustrade cresting (`x=11..84, y=4..10`)
    base.hline(10, 85, 7, rc("kawara", 6))
    base.hline(10, 85, 10, rc("yellow", 3))
    for rx in range(12, 85, 4):
        base.vline(rx, 5, 6, rc("kuro", 2))
        base.px(rx, 4, rc("yellow", 4))
    # Corner gilded roof finials (`x=10` and `x=85`)
    for fx in (10, 85):
        base.vline(fx, 3, 6, rc("yellow", 4))
        base.px(fx, 2, rc("white", 6))

    # Flanking Copper-Slate Dormer Windows on Left (`x=17..25, y=13..24`) & Right (`x=70..78, y=13..24`)
    for dx0 in (17, 70):
        dcx = dx0 + 4
        for dy in range(13, 18):
            span = dy - 12
            base.hline(dcx - span, dcx + span, dy, rc("kawara", 5 if dy < 15 else 3))
            base.px(dcx - span, dy, rc("white", 5))
            base.px(dcx + span, dy, rc("kuro", 1))
        base.rect(dx0 + 1, 18, dx0 + 7, 24, rc("white", 4))
        base.rect(dx0 + 2, 19, dx0 + 6, 23, rc("glass", 4))
        base.px(dx0 + 3, 20, rc("glass", 6))
        base.vline(dcx, 19, 23, rc("kuro", 1))

    # Projecting Central Classical Pediment (`x=27..68, y=5..28`) with North-Receding Ridge (`y=4..9`)
    # 3/4 north-receding gable ridge roof planes (`y=4..9`)
    for y in range(4, 10):
        half = 3 + (y - 4) * 3
        base.hline(47 - half, 47, y, rc("kawara", 5))
        base.hline(48, 48 + half, y, rc("navy", 3))
    base.vline(47, 4, 9, rc("white", 6))  # Crisp 3/4 north-receding ridge line!
    base.vline(48, 4, 9, rc("yellow", 4))

    # Classical triangular raking cornice & deep midnight tympanum (`x=27..68, y=9..26`)
    for y in range(9, 27):
        half = int(round((y - 9) * 20.0 / 17.0)) + 1
        xa, xb = 47 - half, 48 + half
        for x in range(xa, xb + 1):
            d_edge = min(x - xa, xb - x)
            if y == 26:
                base.px(x, y, rc("white", 6))
            elif y == 25:
                base.px(x, y, rc("kuro", 1))
            elif d_edge == 0:
                base.px(x, y, rc("kuro", 0))
            elif d_edge == 1:
                base.px(x, y, rc("white", 6 if x < 48 else 4))
            elif d_edge == 2:
                base.px(x, y, rc("coolwhite", 3 if x < 48 else 2))
            else:
                base.px(x, y, rc("navy", 1 if (x + y) % 3 else 2))

    # Golden Double-Wing Imperial Eagle/Griffin Crest on Central Pediment (`cx=47, cy=20`, ZERO text!)
    _draw_imperial_eagle_crest(base, 47, 20)
    # Central pediment apex finial (`x=47..48, y=1..4`)
    base.vline(47, 2, 4, rc("yellow", 5))
    base.vline(48, 2, 4, rc("yellow", 3))
    base.px(47, 1, rc("white", 6))

    # 7. Build 12 Animated Frames — Twinkling Azure-Gold Magic Chandeliers ONLY in `(1,2)` & `(4,2)`!
    #    Cell (1,2) = `x=16..31, y=32..47` (left window upper bay `x=17..26, y=35..46`)
    #    Cell (4,2) = `x=64..79, y=32..47` (right window upper bay `x=69..78, y=35..46`)
    frames: list[Canvas] = []
    # Smooth 12-frame twinkling strengths for 3 crystal candle drops per chandelier
    pulse_seq = [1, 2, 3, 2, 1, 1, 2, 2, 1, 0, 1, 2]

    for f in range(12):
        cv = base.clone()
        for w_idx, wcx in enumerate((21, 73)):
            # Strictly inside `x=17..26, y=35..46` (cell 1,2) and `x=69..78, y=35..46` (cell 4,2)
            p_main = pulse_seq[(f + w_idx * 5) % 12]
            p_left = pulse_seq[(f + 4 + w_idx * 3) % 12]
            p_right = pulse_seq[(f + 8 + w_idx * 3) % 12]

            # Ambient cold azure-cyan chandelier halo inside upper window glass (`y=36..45`)
            halo_r = 3.2 + 0.45 * p_main
            for y in range(36, 46):
                for x in range(wcx - 3, wcx + 5):
                    d = math.hypot(x - (wcx + 0.5), y - 41.0)
                    if d <= halo_r:
                        cv.px(x, y, rc("glass", 4 if d < halo_r * 0.6 else 3))

            # Golden suspension chain & tiered chandelier ring (`y=35..42`)
            cv.vline(wcx, 35, 39, rc("yellow", 3))
            cv.hline(wcx - 2, wcx + 3, 40, rc("yellow", 4))
            cv.hline(wcx - 1, wcx + 2, 42, rc("yellow", 3))
            cv.px(wcx, 43, rc("glass", 6))
            cv.px(wcx + 1, 43, rc("glass", 5))

            # Twinkling cold azure-gold magic crystal candles (strictly inside window interior!)
            cv.px(wcx - 2, 39, rc("white", 6) if p_left >= 2 else rc("glass", 5))
            if p_left >= 2:
                cv.px(wcx - 2, 38, rc("yellow", 5))
                cv.px(wcx - 3, 39, rc("glass", 6))

            cv.px(wcx + 3, 39, rc("white", 6) if p_right >= 2 else rc("glass", 5))
            if p_right >= 2:
                cv.px(wcx + 3, 38, rc("yellow", 5))
                cv.px(wcx + 4, 39, rc("glass", 6))

            # Central star prism twinkle (`wcx, 41`)
            cv.px(wcx, 41, rc("white", 6) if p_main >= 1 else rc("yellow", 5))
            cv.px(wcx + 1, 41, rc("yellow", 5) if p_main >= 2 else rc("glass", 5))
            if p_main >= 3:
                cv.px(wcx, 38, rc("white", 6))
                cv.px(wcx - 1, 41, rc("glass", 6))
                cv.px(wcx + 2, 41, rc("glass", 6))
                cv.px(wcx, 44, rc("glass", 6))

            # Re-draw crisp upper mullion crossbars over the glow so window architecture stays razor-sharp
            cv.hline(wcx - 4, wcx + 5, 46, rc("kuro", 1))

        frames.append(cv)

    return frames


# ==============================================================================
# 2. `bd-v6-imperial-street-arc-lamp` (1x3 = 16x48px, 12f, twin-globe streetlamp)
# ==============================================================================


def build_imperial_street_arc_lamp() -> list[Canvas]:
    """Imperial Capital Magitech Wrought-Iron Twin-Globe Streetlamp (`16x48`, 12f).

    - Fluted cast-iron base & shaft (`y=16..46`, 100% static `kuro`/`steel` with gold bands)
      keeping cells `(0,1)` and `(0,2)` (`y=16..47`) 100% byte-identical across 12 frames.
    - Ornate double S-scroll wrought-iron arms at top (`y=1..15` inside cell `(0,0)`) cradling
      twin glass orbs pulsing with cyan-white magic arc light (`glass[4..6]` / `white[6]`).
    """
    base = Canvas(16, 48)

    # 1. Grounded Contact Shadow & Octagonal Cast-Iron Plinth (`y=36..47`, cell (0,2))
    draw_ground_shadow(base, 8.0, 45.0, 5.5, 2.2)

    # Lower heavy cast-iron foot (`x=3..12, y=43..46`)
    base.rect(3, 44, 12, 45, rc("kuro", 2))
    base.hline(3, 12, 43, rc("steel", 4))
    base.hline(4, 11, 46, rc("kuro", 0))
    base.px(3, 45, rc("kuro", 0))
    base.px(12, 45, rc("kuro", 0))

    # Fluted bell pedestal (`x=4..11, y=38..42`) with 3/4 sunlit top bevel
    base.hline(4, 11, 38, rc("steel", 5))
    for y in range(39, 43):
        base.px(4, y, rc("kuro", 1))
        base.px(5, y, rc("steel", 4))
        base.px(6, y, rc("kuro", 3))
        base.px(7, y, rc("steel", 3))
        base.px(8, y, rc("kuro", 2))
        base.px(9, y, rc("kuro", 2))
        base.px(10, y, rc("kuro", 1))
        base.px(11, y, rc("kuro", 0))
    # Brass corner studs on pedestal
    base.px(5, 41, rc("yellow", 4))
    base.px(9, 41, rc("yellow", 3))

    # Moulded brass & iron transition collar (`x=5..10, y=35..37`)
    base.hline(5, 10, 35, rc("yellow", 5))
    base.px(9, 35, rc("yellow", 3))
    base.px(10, 35, rc("yellow", 1))
    base.hline(5, 10, 36, rc("kuro", 3))
    base.hline(5, 10, 37, rc("kuro", 1))

    # 2. Slender Fluted Cast-Iron Column Shaft (`x=6..9, y=16..34`, cell (0,1) & (0,2) static!)
    for y in range(16, 35):
        base.px(6, y, rc("kuro", 1))
        base.px(7, y, rc("steel", 4 if y % 4 != 0 else 3))
        base.px(8, y, rc("kuro", 2))
        base.px(9, y, rc("kuro", 0))

    # Imperial mid-shaft gilded banner-crossbar & collar (`x=4..11, y=23..26`)
    base.hline(4, 11, 24, rc("yellow", 4))
    base.px(4, 24, rc("yellow", 5))
    base.px(11, 24, rc("yellow", 2))
    base.hline(5, 10, 23, rc("kuro", 3))
    base.hline(5, 10, 25, rc("yellow", 2))
    base.hline(6, 9, 26, rc("kuro", 0))

    # Upper necking gold ring at top of cell (0,1) (`x=5..10, y=16..18`)
    base.hline(5, 10, 16, rc("yellow", 5))
    base.px(9, 16, rc("yellow", 3))
    base.px(10, 16, rc("yellow", 1))
    base.hline(5, 10, 17, rc("kuro", 2))

    # 3. Top Cell `(0,0)` (`y=0..15`): Central Finial, Ornate Double Scroll Arms & Twin Arc Globes
    # Central iron column neck (`x=6..9, y=4..15`) + gilded spear finial (`x=7..8, y=1..4`)
    for y in range(5, 16):
        base.px(6, y, rc("kuro", 1))
        base.px(7, y, rc("steel", 4))
        base.px(8, y, rc("kuro", 2))
        base.px(9, y, rc("kuro", 0))
    base.px(7, 1, rc("white", 6))
    base.px(7, 2, rc("yellow", 5))
    base.px(8, 2, rc("yellow", 3))
    base.hline(6, 9, 3, rc("yellow", 4))
    base.hline(6, 9, 4, rc("kuro", 2))

    # Ornate S-scroll wrought-iron double arms (`y=4..15`)
    # Upper scroll arch (`x=2..6` and `x=9..13` at `y=4..6`) + lower brace volutes (`y=12..15`)
    for sx, sign in ((6, -1), (9, 1)):
        base.px(sx + sign * 1, 5, rc("steel", 3 if sign < 0 else 2))
        base.px(sx + sign * 2, 4, rc("steel", 4 if sign < 0 else 3))
        base.px(sx + sign * 3, 4, rc("kuro", 3 if sign < 0 else 2))
        base.px(sx + sign * 4, 5, rc("kuro", 2 if sign < 0 else 1))
        # Lower decorative S-brace supporting globe cup (`y=12..15`)
        base.px(sx + sign * 1, 14, rc("kuro", 2))
        base.px(sx + sign * 2, 13, rc("steel", 3 if sign < 0 else 2))
        base.px(sx + sign * 3, 12, rc("yellow", 4 if sign < 0 else 3))
        base.px(sx + sign * 1, 11, rc("yellow", 3))

    # Twin Globe Brass Caps (`y=5..6`) & Cup Bases (`y=12`) at left (`x=1..5`) & right (`x=10..14`)
    for gx0 in (1, 10):
        base.hline(gx0 + 1, gx0 + 3, 5, rc("yellow", 4))
        base.px(gx0 + 2, 4, rc("yellow", 5))
        base.hline(gx0, gx0 + 4, 6, rc("kuro", 1))
        base.hline(gx0 + 1, gx0 + 3, 12, rc("kuro", 1))
        base.px(gx0 + 2, 13, rc("yellow", 3))

    # 4. Animate 12 Frames strictly inside `y=0..15` (Cell (0,0) ONLY!)
    frames: list[Canvas] = []
    # Smooth 12-frame breathing arc intensity: 0..3
    arc_levels = [1, 2, 2, 3, 3, 2, 2, 1, 0, 1, 1, 2]
    arc_filament = [0, 1, -1, 0, 1, 0, -1, 1, 0, -1, 0, 1]

    for f in range(12):
        cv = base.clone()
        lvl = arc_levels[f]
        fil = arc_filament[f]

        for g_i, gx0 in enumerate((1, 10)):
            gcx = gx0 + 2
            g_lvl = arc_levels[(f + g_i * 2) % 12]

            # Sculpt rounded 5x5 glass orb (`gx0..gx0+4, y=7..11`)
            for y in range(7, 12):
                for x in range(gx0, gx0 + 5):
                    # Cut outer corners at y=7 and y=11 for crisp round lantern globe silhouette
                    if y in (7, 11) and x in (gx0, gx0 + 4):
                        continue
                    dist = math.hypot(x - gcx, y - 9.0)
                    if dist >= 2.1:
                        # Glass orb rim contour (cyan-lit dark glass, never black box)
                        c = rc("glass", 3 if g_lvl >= 2 else 2) if x <= gcx else rc("glass", 1)
                    elif dist >= 1.25:
                        c = rc("glass", min(6, 4 + (1 if g_lvl >= 2 else 0)))
                    else:
                        c = rc("white", 6) if g_lvl >= 1 else rc("glass", 6)
                    cv.px(x, y, c)

            # Dancing internal cyan-white magic arc spark filament
            cv.px(gcx, 9, rc("white", 6))
            cv.px(gcx + fil, 8, rc("white", 6) if g_lvl >= 2 else rc("teal", 5))
            cv.px(gcx - fil, 10, rc("teal", 5) if g_lvl >= 2 else rc("glass", 5))
            # Specular top-left glass highlight
            cv.px(gx0 + 1, 7, rc("white", 6) if g_lvl >= 1 else rc("glass", 6))

            # Subtle external cyan-white magic corona pixels (strictly within `x=0..15, y=0..15`!)
            if g_lvl >= 3:
                cv.px_if_empty(gx0 - 1 if gx0 > 0 else 0, 9, rc("glass", 5))
                cv.px_if_empty(min(15, gx0 + 5), 9, rc("glass", 5))
                cv.px_if_empty(gcx, 3, rc("glass", 5))
            elif g_lvl == 2:
                cv.px_if_empty(gx0 - 1 if gx0 > 0 else 0, 9, rc("teal", 3))
                cv.px_if_empty(min(15, gx0 + 5), 9, rc("teal", 3))

            # Arc glint reflected on central iron shaft (`y=7..11`)
            if lvl >= 2:
                cv.px(6, 9, rc("glass", 4))
                cv.px(9, 9, rc("teal", 3))

        frames.append(cv)

    return frames


# ==============================================================================
# 3. `bd-v6-shadow-dagger-alley-cache` (2x2 = 32x32px, 8f, operative dead-drop)
# ==============================================================================


def build_shadow_dagger_alley_cache() -> list[Canvas]:
    """Clandestine Shadow-Operative Back-Alley Dead-Drop (`32x32`, 8f).

    - L-corner of dark weathered brick wall (`brick[0..4]`) with 3/4 stone coping & crates (`darkwood`).
    - Folded black hooded cloak, anti-magic blackened dagger (`kuro`/`steel`) pinning a coded
      silver-coin token & wax-sealed dispatch pouch on crate top.
    - Dimly lit by a hooded alley shutter-lantern flickering strictly inside cell `(0,0)`
      (`x=0..15, y=0..15`) across 8 frames (keeping 3/4 = 75% of cells 100% static!).
    """
    base = Canvas(32, 32)

    # 1. Grounded Back-Alley Shadow & Cobble Skirt (`y=25..31`)
    draw_ground_shadow(base, 16.5, 27.5, 13.5, 3.6)
    base.rect(3, 27, 28, 29, rc("pavement", 0))
    base.hline(4, 27, 30, rc("ink", 0))

    # 2. L-Corner Weathered Dark Brick Alley Wall (`x=2..29, y=2..23`)
    # Right receding brick wall wing (`x=13..29, y=3..21`)
    fill_stone_top(base, 13, 3, 29, 6, ramp="pavement", base=3, slab_w=6, slab_h=2, seed=211)
    fill_ashlar(base, 13, 7, 29, 21, ramp="brick", base=2, course_h=3, block_w=6, seed=223)
    # Damp shadow & weathered mortar patches along lower brick courses
    for y in range(14, 21):
        for x in range(14, 29):
            if hash2d(x, y, 227) % 5 == 0:
                base.px(x, y, rc("brick", 0))
    # Iron cellar vent grate set into right brick wall (`x=22..27, y=9..13`)
    base.rect(22, 9, 27, 13, rc("kuro", 0))
    base.frame(22, 9, 27, 13, rc("steel", 1))
    for vx in (24, 26):
        base.vline(vx, 10, 12, rc("steel", 2))

    # Left thick projecting brick corner pier (`x=2..14, y=2..25`)
    fill_stone_top(base, 2, 2, 14, 5, ramp="stone", base=4, slab_w=5, slab_h=2, seed=229)
    fill_ashlar(base, 2, 6, 14, 24, ramp="brick", base=3, course_h=3, block_w=5, seed=233)
    # Cornerstone quoins along `x=12..14`
    for qy in range(6, 22, 4):
        base.rect(12, qy, 14, qy + 1, rc("stone", 3))
        base.hline(12, 14, qy + 2, rc("stone", 1))
    # Cast shadow from projecting pier onto right wall (`x=15, y=7..16`)
    base.vline(15, 7, 16, rc("brick", 0))

    # 3. Smuggler Crates in Alley Corner (`x=3..29, y=15..29`)
    # Smaller dark-wood stowage box on left (`x=3..11, y=20..28`)
    fill_wood_planks(base, 3, 20, 11, 22, ramp="darkwood", base=4, plank_size=2, seed=239)
    fill_wood_planks(base, 3, 23, 11, 28, ramp="darkwood", base=2, plank_size=2, vertical=True, seed=241)

    # Main 3/4 dead-drop supply crate (`x=11..28, y=16..29`)
    # Visible 3/4 horizontal crate top (`x=11..28, y=16..21`)
    fill_wood_planks(base, 11, 16, 28, 21, ramp="wood", base=3, plank_size=2, seed=251)
    base.hline(12, 27, 16, rc("wood", 4))
    base.hline(12, 27, 21, rc("wood", 4))
    # Crate vertical front face (`x=11..28, y=22..29`) with iron corner brackets & diagonal brace
    fill_wood_planks(base, 11, 22, 28, 29, ramp="darkwood", base=3, plank_size=3, seed=257)
    base.frame(11, 22, 28, 29, rc("darkwood", 0))
    base.vline(12, 22, 29, rc("darkwood", 4))
    base.vline(27, 22, 29, rc("darkwood", 2))
    base.line(13, 28, 26, 23, rc("darkwood", 4))
    base.line(13, 27, 25, 23, rc("darkwood", 2))
    for cx, cy in ((11, 22), (27, 22), (11, 28), (27, 28)):
        base.rect(cx, cy, cx + 1, cy + 1, rc("steel", 2))

    # 4. Folded Black Hooded Operative Cloak (`x=5..14, y=16..24`, static in rows y>=16!)
    # Draped charcoal-midnight wool folds with peaked hood fold & dark bronze clasp
    cloak_pts = [(6, 17), (13, 16), (14, 21), (10, 24), (5, 22)]
    base.poly(cloak_pts, rc("kuro", 1))
    base.hline(7, 12, 17, rc("kuro", 3))
    base.hline(6, 11, 19, rc("navy", 1))
    base.line(6, 21, 10, 23, rc("kuro", 2))
    base.line(5, 22, 10, 24, rc("kuro", 0))
    base.line(13, 17, 14, 21, rc("kuro", 0))
    # Subtle bronze cloak pin (`x=11, y=18`)
    base.px(11, 18, rc("yellow", 4))
    base.px(12, 18, rc("yellow", 2))

    # 5. Sealed Dispatch Pouch, Coded Silver-Coin Tokens & Anti-Magic Blackened Dagger!
    # Leather dispatch pouch (`x=14..19, y=18..20`) with crimson wax seal (`x=16, y=19`)
    base.rect(14, 18, 19, 20, rc("cha", 3))
    base.hline(14, 19, 18, rc("cha", 5))
    base.hline(14, 19, 20, rc("cha", 1))
    base.px(16, 19, rc("red", 4))
    base.px(17, 19, rc("red", 2))

    # Coded parchment cipher note (`x=20..25, y=17..20`) & gleaming Silver-Coin Tokens (`x=24..27`)
    base.rect(20, 17, 24, 20, rc("cream", 5))
    base.hline(20, 24, 20, rc("cream", 3))
    base.px(20, 18, rc("ink", 2))
    base.px(23, 18, rc("ink", 2))
    # Two stamped silver-coin operative tokens (`white[5..6]` / `coolwhite[3..4]`) with dark rim contrast
    base.rect(25, 19, 26, 20, rc("coolwhite", 4))
    base.px(25, 19, rc("white", 6))
    base.px(26, 20, rc("steel", 2))
    base.px(27, 20, rc("darkwood", 0))
    base.px(18, 20, rc("white", 6))
    base.px(19, 20, rc("coolwhite", 4))

    # Anti-Magic Blackened Dagger (`x=19..25, y=8..19`, completely inside static cells (1,0) & (1,1)!)
    # Plunged straight down into the cipher note at `(21..22, 18)`!
    # Pommel (`y=8..9`) with dark-crimson anti-magic stone
    base.hline(21, 23, 8, rc("steel", 4))
    base.px(22, 9, rc("red", 4))
    base.px(21, 9, rc("kuro", 2))
    base.px(23, 9, rc("kuro", 0))
    # Wrapped black grip (`y=10..11`)
    base.vline(21, 10, 11, rc("kuro", 3))
    base.vline(22, 10, 11, rc("kuro", 1))
    base.vline(23, 10, 11, rc("kuro", 0))
    # Curved steel/black-iron crossguard (`x=19..25, y=12`)
    base.hline(19, 25, 12, rc("steel", 4))
    base.px(19, 11, rc("white", 6))
    base.px(25, 13, rc("kuro", 0))
    # Blackened anti-magic blade (`y=13..18`) with obsidian core & razor steel edge glint
    for by in range(13, 18):
        base.px(20, by, rc("kuro", 0))
        base.px(21, by, rc("steel", 6 if by < 15 else 4))
        base.px(22, by, rc("kuro", 1))
        base.px(23, by, rc("kuro", 0))
    # Tapered blade tip pinning parchment (`y=18..19`)
    base.px(21, 18, rc("steel", 5))
    base.px(22, 18, rc("kuro", 0))
    base.px(21, 19, rc("darkwood", 0))
    base.px(22, 19, rc("darkwood", 1))

    # 6. Hooded Alley Shutter-Lantern Bracket in Cell `(0,0)` (`x=4..12, y=5..15`)
    # Wrought-iron wall bracket (`x=4..9, y=6..8`)
    base.hline(4, 9, 6, rc("steel", 3))
    base.hline(4, 9, 7, rc("kuro", 0))
    base.px(5, 8, rc("kuro", 1))
    base.px(4, 5, rc("kuro", 1))
    # Conical dark-iron lantern hood (`x=6..11, y=8..9`) & base pan (`x=7..10, y=13..14`)
    base.hline(7, 10, 8, rc("steel", 3))
    base.hline(6, 11, 9, rc("kuro", 1))
    base.vline(6, 10, 12, rc("kuro", 0))   # Left shutter hood shielding the street
    base.vline(11, 10, 12, rc("kuro", 1))  # Right frame bar
    base.hline(7, 10, 13, rc("kuro", 1))
    base.hline(8, 9, 14, rc("kuro", 0))

    # 7. Animate 8 Frames strictly inside Cell `(0,0)` (`x=0..15, y=0..15`)!
    frames: list[Canvas] = []
    flicker = [2, 3, 2, 1, 2, 3, 1, 0]

    for f in range(8):
        cv = base.clone()
        fl = flicker[f]

        # Shuttered lantern slit (`x=7..10, y=10..12`) flickering warm amber-orange
        core_c = rc("white", 6) if fl >= 3 else (rc("yellow", 5) if fl >= 1 else rc("orange", 4))
        mid_c = rc("yellow", 4) if fl >= 2 else rc("orange", 4 if fl >= 1 else 3)
        dim_c = rc("orange", 3 if fl >= 2 else 2)

        cv.rect(7, 10, 10, 12, dim_c)
        cv.rect(8, 10, 9, 12, mid_c)
        cv.px(8 + (f % 2), 11, core_c)
        cv.px(8, 10, rc("yellow", 5) if fl >= 2 else mid_c)

        # Warm shuttered light cast onto nearby brick pier (`x=12..14, y=9..15` — strictly <= 15!)
        if fl >= 2:
            cv.px(12, 10, rc("orange", 4 if fl == 3 else 3))
            cv.px(12, 11, rc("orange", 4 if fl == 3 else 3))
            cv.px(12, 12, rc("brick", 5))
            cv.px(13, 11, rc("brick", 5 if fl == 3 else 4))
            cv.px(13, 13, rc("brick", 4))
            cv.px(5, 10, rc("brick", 4))
        elif fl == 1:
            cv.px(12, 11, rc("brick", 4))
            cv.px(12, 12, rc("brick", 4))

        # Tiny ember glint on hood lip (`y=9` & `y=13`)
        if fl == 3:
            cv.px(9, 9, rc("yellow", 3))
            cv.px(8, 13, rc("orange", 3))

        frames.append(cv)

    return frames


# ==============================================================================
# 4. `bd-v6-magic-detection-gate` (3x3 = 48x48px, 12f, walk-through (1,2) clear!)
# ==============================================================================


def build_magic_detection_gate() -> list[Canvas]:
    """Imperial Special-Forces Magic-Detection Security Arch (`48x48`, 12f).

    - Twin sleek black-iron & white-marble checkpoint pillars on left (`x=3..15, y=10..46`)
      and right (`x=32..44, y=10..46`, 100% static side columns).
    - Walk-through center cell `(1,2)` (`x=16..31, y=32..47`) is 100% CLEAR (`TRANSPARENT`)!
    - Joined by a 3/4 crystal-set overhead arch (`y=3..17`), projecting a vertical scanning
      sheet of turquoise-blue detection lines (`teal[3..5]` / `glass[5..6]`) sweeping up and
      down strictly inside cell `(1,1)` (`x=16..31, y=16..31`) across 12 frames (8/9 cells static!).
    """
    base = Canvas(48, 48)

    # 1. Twin Sleek Checkpoint Pillars: Left (`x=3..15`) & Right (`x=32..44`), strictly outside `x=16..31`!
    for side_i, (px0, px1) in enumerate(((3, 15), (32, 44))):
        is_left = side_i == 0
        # Grounded contact shadow strictly within side column (`x=1..15` and `x=32..46`)
        sh_x0, sh_x1 = (2, 15) if is_left else (32, 45)
        base.rect(sh_x0, 45, sh_x1, 46, rc("pavement", 0))
        base.hline(sh_x0 + 1, sh_x1 - 1, 47, rc("ink", 0))

        # Stepped white-marble & black-iron base plinth (`y=38..45`) with 3/4 top bevel (`y=38..39`)
        fill_stone_top(base, px0, 38, px1, 40, ramp="white", base=5, slab_w=5, slab_h=2, seed=307 + side_i)
        base.rect(px0, 41, px1, 45, rc("kuro", 2))
        base.hline(px0 + 1, px1 - 1, 42, rc("white", 4))
        base.hline(px0 + 1, px1 - 1, 43, rc("coolwhite", 3))
        base.frame(px0, 41, px1, 45, rc("kuro", 0))
        # Brass anchor bolts on base
        base.px(px0 + 2, 44, rc("yellow", 4))
        base.px(px1 - 2, 44, rc("yellow", 3))

        # Sleek vertical checkpoint column shaft (`px0+1 .. px1-1, y=14..37`)
        sx0, sx1 = px0 + 1, px1 - 1  # `x=4..14` (left) and `x=33..43` (right)
        for y in range(14, 38):
            is_band = (y - 14) % 6 in (0, 1)
            for x in range(sx0, sx1 + 1):
                if x == sx0:
                    c = rc("kuro", 1)
                elif x == sx1:
                    c = rc("kuro", 0)
                elif x in (sx0 + 1, sx1 - 1):
                    # Wrought black-iron structural side flanges
                    c = rc("steel", 4 if x == sx0 + 1 else 2) if not is_band else rc("yellow", 4 if x == sx0 + 1 else 2)
                elif x == (sx0 + sx1) // 2:
                    # Vertical turquoise mana-conduit channel inlaid down pillar center!
                    c = rc("glass", 5 if y % 3 == 0 else 4) if not is_band else rc("teal", 3)
                else:
                    # Banded white marble & dark obsidian core
                    if is_band:
                        c = rc("kuro", 3 if x < (sx0 + sx1) // 2 else 2)
                    else:
                        c = rc("white", 5 if x < (sx0 + sx1) // 2 else 4)
                base.px(x, y, c)

        # Gilded brass collars at top & bottom of column shaft (`y=15` and `y=37`)
        base.hline(sx0, sx1, 15, rc("yellow", 4))
        base.px(sx0 + 1, 15, rc("yellow", 5))
        base.hline(sx0, sx1, 37, rc("yellow", 3))

        # Inner emitter rail facing the archway (`x=15` on left, `x=32` on right, `y=16..31`)
        rail_x = 15 if is_left else 32
        base.vline(rail_x, 16, 31, rc("kuro", 1))
        for ry in (18, 22, 26, 30):
            base.px(rail_x, ry, rc("teal", 4))

        # Side pillar 3/4 capital (`y=10..13`)
        fill_stone_top(base, px0, 10, px1, 13, ramp="white", base=5, slab_w=5, slab_h=2, seed=313 + side_i)

    # 2. Crystal-Set Overhead Security Arch (`x=4..43, y=1..15`, static in top row y=0..15!)
    # Broad 3/4 white-marble & black-iron lintel top plane (`x=5..42, y=4..8`)
    fill_stone_top(base, 6, 4, 41, 8, ramp="white", base=5, slab_w=6, slab_h=2, seed=331)
    base.hline(6, 41, 4, rc("kuro", 2))
    base.hline(7, 40, 5, rc("white", 6))
    base.hline(5, 42, 8, rc("yellow", 4))

    # Twin side sensor crystal finials rising cleanly above the lintel corners (`x=7..9` & `x=38..40, y=1..5`)
    for fcx in (8, 39):
        base.rect(fcx - 1, 2, fcx + 1, 4, rc("teal", 4))
        base.px(fcx - 1, 2, rc("glass", 6))
        base.px(fcx, 1, rc("white", 6))
        base.hline(fcx - 2, fcx + 2, 5, rc("yellow", 4))

    # Sculpted black-iron & marble arch vault spanning `x=6..41, y=9..15`
    for y in range(9, 16):
        for x in range(6, 42):
            dx = abs(x - 23.5)
            # Graceful elliptical arch opening beneath `y=12..15` in the middle (`x=16..31`)
            arch_ceil = 12.2 + (dx * dx) / 16.0
            if y > arch_ceil and 15 < x < 32:
                continue
            if abs(y - arch_ceil) <= 1.0 and 14 <= x <= 33:
                base.px(x, y, rc("yellow", 4 if x < 24 else 3))
            elif y in (9, 11):
                base.px(x, y, rc("kuro", 2 if x < 24 else 1))
            else:
                base.px(x, y, rc("coolwhite", 4 if x < 24 else 3))

    # Central Octagonal Mana-Detection Master Crystal (`x=20..27, y=2..14`)
    for y in range(2, 15):
        half = 4 - abs(y - 8) // 2
        if half < 1:
            continue
        xa, xb = 23 - half + 1, 24 + half - 1
        for x in range(xa, xb + 1):
            if x in (xa, xb) or y in (2, 14):
                base.px(x, y, rc("yellow", 4 if x <= 23 else 2))
            elif x <= 22 and y <= 7:
                base.px(x, y, rc("white", 6))
            elif x <= 23:
                base.px(x, y, rc("glass", 6))
            elif y <= 8:
                base.px(x, y, rc("teal", 4))
            else:
                base.px(x, y, rc("teal", 2))
    # Crystal facet core glint
    base.rect(23, 6, 24, 9, rc("white", 6))

    # Guarantee walk-through center cell `(1,2)` (`x=16..31, y=32..47`) is 100% transparent!
    base.clear_rect(16, 32, 31, 47)

    # 3. Animate 12 Frames — Sweeping Turquoise-Blue Detection Curtain strictly in `(1,1)` (`x=16..31, y=16..31`)!
    frames: list[Canvas] = []
    # Smooth 12-frame vertical sweep down (`y=18..30`) and back up (`y=30..20`)
    scan_ys = [18, 20, 22, 24, 26, 28, 30, 28, 26, 24, 22, 20]
    scan_dirs = [1, 1, 1, 1, 1, 1, -1, -1, -1, -1, -1, -1]

    for f in range(12):
        cv = base.clone()
        sy = scan_ys[f]
        sdir = scan_dirs[f]

        # Overhead emitter nozzle beam strip at `y=16` (`x=18..29`)
        cv.hline(18, 29, 16, rc("teal", 4))
        cv.hline(21, 26, 16, rc("glass", 6))
        cv.hline(23, 24, 16, rc("white", 6))

        # Vertical turquoise detection laser threads (`x=18, 21, 24, 27, 29`, `y=17..30`)
        # Broken pixel lattice so ground behind remains visible and airy (binary alpha!)
        for lx_i, lx in enumerate((18, 21, 24, 27, 29)):
            for y in range(17, 31):
                if (y + f + lx_i) % 3 == 0:
                    cv.px(lx, y, rc("teal", 3 if y < 26 else 2))
                elif (y + f + lx_i) % 3 == 1 and y <= 24:
                    cv.px(lx, y, rc("glass", 5 if lx in (21, 24, 27) else 4))

        # Primary horizontal sweeping magic-scan bar (`x=16..31, y=sy`)
        cv.hline(16, 31, sy, rc("glass", 6))
        cv.hline(19, 28, sy, rc("white", 6))
        # Side emitter contact sparks at `x=16` and `x=31`
        cv.px(16, sy, rc("white", 6))
        cv.px(31, sy, rc("white", 6))
        if 16 <= sy - 1 <= 31:
            cv.px(16, sy - 1, rc("teal", 5))
            cv.px(31, sy - 1, rc("teal", 5))
        if 16 <= sy + 1 <= 31:
            cv.px(16, sy + 1, rc("teal", 5))
            cv.px(31, sy + 1, rc("teal", 5))

        # Trailing turquoise-blue wake lines behind scan bar (`1px` and `2px` behind `sy`)
        trail1 = sy - sdir
        trail2 = sy - 2 * sdir
        if 17 <= trail1 <= 30:
            for x in range(17, 31):
                if (x + f) % 2 == 0:
                    cv.px(x, trail1, rc("teal", 5))
                else:
                    cv.px(x, trail1, rc("glass", 5))
        if 17 <= trail2 <= 30:
            for x in range(18, 30, 2):
                cv.px(x, trail2, rc("teal", 3))

        # Secondary harmonic sensor wave faint horizontal bar
        sub_y = 17 + ((sy - 17 + 6) % 13)
        for x in range(17, 31, 3):
            cv.px(x, sub_y, rc("teal", 4))

        frames.append(cv)

    return frames


# ==============================================================================
# 5. `bd-v6-silver-coin-fountain-court` (3x2 = 48x32px, 8f, silver-coin basin)
# ==============================================================================


def build_silver_coin_fountain_court() -> list[Canvas]:
    """Rectangular White-Stone Courtyard Silver-Coin Basin (`48x32`, 8f).

    - Carved white-marble rectangular courtyard basin (`white`/`coolwhite`/`stone`) filled with
      clear azure water where ~24 glinting silver wish/signal coins (`white[5..6]`/`coolwhite[4]`)
      rest on the submerged stone bed.
    - Central carved spout pedestal ripples strictly inside `(1,0),(1,1)` (`x=16..31, y=0..31`)
      across 8 frames, keeping left `(0,0),(0,1)` and right `(2,0),(2,1)` 100% static!
    """
    base = Canvas(48, 32)

    # 1. Grounded Courtyard Contact Shadow (`x=2..46, y=27..31`)
    base.rect(3, 28, 45, 29, rc("pavement", 0))
    base.hline(4, 44, 30, rc("ink", 0))
    base.px(46, 28, rc("pavement", 1))

    # 2. Rectangular Carved White-Marble Basin Rim & Front Apron (`x=2..45, y=8..28`)
    # Rear 3/4 coping rim (`x=3..44, y=8..10`)
    fill_stone_top(base, 3, 8, 44, 10, ramp="white", base=5, slab_w=6, slab_h=2, seed=401)
    # Shaded inner north wall of basin visible above water (`x=6..41, y=11..12`)
    base.hline(6, 41, 11, rc("coolwhite", 2))
    base.hline(6, 41, 12, rc("coolwhite", 1))

    # Left & right 3/4 side coping walls (`x=2..6, y=9..23` and `x=41..45, y=9..23`)
    fill_stone_top(base, 2, 9, 6, 23, ramp="white", base=5, slab_w=4, slab_h=4, seed=409)
    fill_stone_top(base, 41, 9, 45, 23, ramp="coolwhite", base=4, slab_w=4, slab_h=4, seed=419)

    # Broad sunlit front coping ledge (`x=2..45, y=21..23`)
    fill_stone_top(base, 2, 21, 45, 23, ramp="white", base=5, slab_w=7, slab_h=2, seed=421)
    base.hline(3, 44, 21, rc("white", 6))

    # Sculpted vertical front marble apron (`x=2..45, y=24..28`) with recessed classical panels
    fill_ashlar(base, 2, 24, 45, 28, ramp="coolwhite", base=3, course_h=3, block_w=7, seed=431)
    base.hline(3, 44, 24, rc("white", 4))
    base.hline(2, 45, 28, rc("coolwhite", 0))
    # Corner fluted piers (`x=2..6` & `x=41..45`) + recessed bronze-rosette relief panels
    for px0, px1 in ((2, 6), (41, 45)):
        base.rect(px0, 24, px1, 28, rc("white", 4 if px0 < 10 else 3))
        base.frame(px0, 24, px1, 28, rc("coolwhite", 0))
        base.px((px0 + px1) // 2, 26, rc("yellow", 4))
    for rx0, rx1 in ((9, 18), (29, 38)):
        base.frame(rx0, 25, rx1, 27, rc("coolwhite", 1))
        base.hline(rx0 + 1, rx1 - 1, 26, rc("white", 4))
    # Central bronze crest medallion on front apron (`x=22..25, y=25..27`)
    base.rect(22, 25, 25, 27, rc("yellow", 3))
    base.hline(22, 25, 25, rc("yellow", 5))
    base.px(23, 26, rc("white", 6))

    # 3. Clear Azure Courtyard Water Volume (`x=7..40, y=13..20`)
    for y in range(13, 21):
        for x in range(7, 41):
            h = hash2d(x, y, 439)
            # Shaded deeper blue-teal along north/left wall -> bright crystal azure toward front-right
            if y == 13 or x == 7:
                c = rc("blue", 2) if (x + y) % 2 == 0 else rc("glass", 2)
            elif y <= 15:
                c = rc("glass", 3 if (h & 3) != 0 else 4)
            elif y <= 18:
                c = rc("glass", 4) if (h % 5) != 0 else rc("teal", 4)
            else:
                c = rc("glass", 5 if (x + y) % 3 == 0 else 4)
            base.px(x, y, c)

    # Subtle static diagonal surface caustic streaks on left (`x=8..15`) & right (`x=32..39`) wings
    base.line(9, 16, 12, 14, rc("glass", 5))
    base.line(34, 18, 38, 15, rc("glass", 5))

    # 4. Dozens of Submerged Glinting Silver Signal/Wish Coins on Bottom (`x=8..39, y=14..20`)
    # Left wing coins (`x=8..15`, static!), center bed coins (`x=17..30`), right wing coins (`x=32..39`, static!)
    static_coins = [
        # Left cell (0,0)/(0,1) (`x=8..15`)
        (8, 15, True), (11, 14, False), (13, 16, True), (9, 18, False),
        (12, 19, True), (14, 18, False), (8, 20, True), (14, 15, False),
        # Right cell (2,0)/(2,1) (`x=32..39`)
        (32, 15, True), (35, 14, False), (38, 15, True), (33, 17, False),
        (36, 17, True), (39, 18, False), (32, 19, True), (35, 20, False), (38, 20, True),
    ]
    center_coins = [
        (17, 15), (20, 14), (27, 14), (29, 16),
        (18, 18), (21, 19), (25, 19), (28, 18), (23, 20), (19, 20),
    ]
    for cx, cy, bright in static_coins:
        base.px(cx, cy, rc("white", 6 if bright else 5))
        base.px(cx + 1, cy, rc("coolwhite", 4))
        if cy + 1 <= 20:
            base.px(cx, cy + 1, rc("blue", 2))
    for cx, cy in center_coins:
        base.px(cx, cy, rc("white", 5))
        base.px(cx + 1, cy, rc("coolwhite", 4))

    # 5. Central Carved White-Stone Spout Pedestal (`x=19..28, y=2..13`, strictly inside `(1,0)`)
    # Stepped rear water stele rising behind center of basin
    fill_stone_top(base, 19, 4, 28, 6, ramp="white", base=5, slab_w=4, slab_h=2, seed=443)
    fill_ashlar(base, 19, 7, 28, 13, ramp="white", base=4, course_h=3, block_w=5, seed=449)
    base.vline(19, 5, 13, rc("coolwhite", 1))
    base.vline(28, 5, 13, rc("coolwhite", 0))
    # Crowned imperial finial at top (`x=22..25, y=2..4`)
    base.hline(21, 26, 4, rc("yellow", 4))
    base.rect(22, 2, 25, 3, rc("white", 6))
    base.px(25, 3, rc("coolwhite", 3))
    base.px(23, 1, rc("yellow", 5))
    # Carved stone gargoyle/lion spout nozzle (`x=22..25, y=9..11`)
    base.rect(22, 9, 25, 11, rc("coolwhite", 3))
    base.hline(22, 25, 9, rc("white", 6))
    base.rect(23, 10, 24, 11, rc("kuro", 1))  # Spout mouth

    # 6. Animate 8 Frames strictly inside `(1,0)` & `(1,1)` (`x=16..31, y=0..31`)!
    frames: list[Canvas] = []
    for f in range(8):
        cv = base.clone()

        # (A) Pouring azure-white water jet from carved spout (`x=23..24, y=11..16`)
        for wy in range(11, 17):
            is_crest = ((wy - f) % 3) == 0
            cv.px(23, wy, rc("white", 6) if is_crest else rc("glass", 6))
            cv.px(24, wy, rc("glass", 6) if is_crest else rc("glass", 5))
        # Plunge foam bead at `(22..25, 16)`
        cv.px(22, 16, rc("white", 6) if f % 2 == 0 else rc("glass", 6))
        cv.px(25, 16, rc("glass", 6) if f % 2 == 0 else rc("white", 6))
        # Tiny airborne splash droplet (`x=21` / `x=26`)
        if f % 4 in (0, 1):
            cv.px(21, 15 - (f % 2), rc("white", 6))
            cv.px(26, 15, rc("glass", 6))
        else:
            cv.px(26, 14, rc("white", 6))
            cv.px(21, 16, rc("glass", 6))

        # (B) Two expanding concentric elliptical ripples strictly inside `x=16..31, y=14..20`!
        for ring_i in range(2):
            prog = ((f / 8.0) + ring_i * 0.5) % 1.0
            rx = 1.8 + prog * 5.6  # max rx = 7.4 -> 23.5 +- 7.4 = 16.1 .. 30.9 (strictly inside 16..31!)
            ry = 0.8 + prog * 2.5  # max ry = 3.3 -> 16.8 +- 3.3 = 13.5 .. 20.1
            ring_c = rc("white", 6) if prog < 0.32 else (rc("glass", 6) if prog < 0.68 else rc("glass", 5))
            for deg in range(0, 360, 15):
                rad = math.radians(deg)
                px = int(round(23.5 + math.cos(rad) * rx))
                py = int(round(16.8 + math.sin(rad) * ry))
                if 16 <= px <= 31 and 14 <= py <= 20:
                    if (deg // 15 + f) % 3 != 0:
                        cv.px(px, py, ring_c)

        # (C) Shimmering refracted glints across central submerged silver coins (`x=17..30, y=14..20`)
        glint_coin = center_coins[f % len(center_coins)]
        glint_coin2 = center_coins[(f + 4) % len(center_coins)]
        cv.px(glint_coin[0], glint_coin[1], rc("white", 6))
        cv.px(glint_coin[0] + 1, glint_coin[1], rc("white", 6))
        draw_sparkle(cv, glint_coin2[0], glint_coin2[1], 1, core=rc("white", 6))

        frames.append(cv)

    return frames


# ==============================================================================
# 6. `bd-v6-northern-plateau-fort-wall` (3x2 = 48x32px, 1f seamless E-W frost wall)
# ==============================================================================


def build_northern_plateau_fort_wall() -> list[Canvas]:
    """Seamless E-W Heavy Northern-Plateau Frost-Covered Basalt Fortress Wall (`48x32`, 1f).

    - Spans full `x=0..47, y=3..30` with 48px-periodic stone courses, battlements, snowdrifts,
      and icicles so adjacent horizontal wall segments tile seamlessly with zero seam!
    - Massive dark granite/basalt crenellated battlements (`kuro`/`ibushi`/`stone`) with
      visible 3/4 recessed parapet walk (`y=4..12`) + wind-sculpted snow caps & blue icicles
      (`white[4..6]`, `coolwhite[3..5]`, `glass[5]`).
    """
    cv = Canvas(48, 32)

    # 1. Seamless E-W Contact Shadow & Wind-Packed Toe Snowbank (`x=0..47, y=26..31`)
    cv.rect(0, 29, 47, 30, rc("pavement", 0))
    cv.hline(0, 47, 31, rc("ink", 0))

    # 2. Heavy Battered Dark-Basalt Curtain Wall (`x=0..47, y=11..29`)
    # Sloped battered base plinth (`y=24..28`) in 12px-periodic cyclopean blocks (4 per 48px)
    cv.hline(0, 47, 24, rc("ibushi", 4))
    for y in range(25, 29):
        for x in range(48):
            bx = (x + 6) // 12
            rx = (x + 6) % 12
            h = hash2d(bx % 4, y, 503)
            if y == 28:
                c = rc("kuro", 0)
            elif rx == 0:
                c = rc("kuro", 1)
            else:
                c = rc("kuro", 2 if (h & 1) == 0 else 3)
            cv.px(x, y, c)

    # Main coursed basalt/granite ashlar wall (`y=12..23`, 3 courses x 4px = 12px, 12px block width)
    for y in range(12, 24):
        course = (y - 12) // 4
        ry = (y - 12) % 4
        stagger = 6 if (course % 2 == 1) else 0
        for x in range(48):
            bx = ((x + stagger) % 48) // 12
            rx = ((x + stagger) % 48) % 12
            bh = hash2d(bx, course, 509)
            ph = hash2d(x, y, 521)
            if ry == 3 or rx == 0:
                # Deep basalt mortar joint
                c = rc("kuro", 1 if (ph & 7) == 0 else 0)
            elif ry == 0:
                # Frost-dusted upper block bevel
                c = rc("ibushi", 4 if (bh & 1) == 0 else 3)
            else:
                base_idx = 2 + (bh % 2)
                if (ph & 7) == 0:
                    c = rc("stone", 2)
                elif (ph & 11) == 0:
                    c = rc("ibushi", base_idx + 1)
                else:
                    c = rc("kuro", base_idx + 1)
            cv.px(x, y, c)

    # Molded dark-granite cordon cornice under battlements (`y=11..12`)
    cv.hline(0, 47, 11, rc("ibushi", 5))
    cv.hline(0, 47, 12, rc("kuro", 1))

    # Narrow recessed defensive arrow-slit embrasures at `x=8..9` and `x=32..33` (`y=15..20`)
    for ax in (8, 32):
        cv.vline(ax - 1, 15, 20, rc("ibushi", 3))
        cv.rect(ax, 15, ax + 1, 20, rc("kuro", 0))
        cv.hline(ax - 1, ax + 2, 17, rc("kuro", 0))
        cv.vline(ax + 2, 15, 20, rc("kuro", 1))
        # Frosted stone sill under arrow slit
        cv.hline(ax - 1, ax + 2, 21, rc("white", 5))

    # 3. 3/4 Parapet Walkway & Crenellated Battlements (`x=0..47, y=3..11`)
    # Rear parapet wall & recessed 3/4 sentry walkway visible through crenel gaps (`y=4..10`)
    cv.hline(0, 47, 4, rc("white", 5))       # Snow-rimmed rear parapet crest
    cv.hline(0, 47, 5, rc("ibushi", 2))
    cv.rect(0, 6, 47, 9, rc("kuro", 2))      # Recessed 3/4 stone sentry walk!
    for x in range(0, 48, 6):
        cv.vline(x, 6, 9, rc("kuro", 1))
    cv.hline(0, 47, 7, rc("coolwhite", 3))   # Packed snow along sentry walk

    # 3 Massive Front Merlons per 48px (`16px` pitch: merlon `dx=2..12`, crenel `dx=13..15,0..1`)
    # Notice `dx = x % 16`: crenel spans `dx=13,14,15,0,1` (`5px` wide), merlon spans `dx=2..12` (`11px` wide)
    # -> 100% seamless across `x=47 -> x=0`!
    for x in range(48):
        dx = x % 16
        is_merlon = 2 <= dx <= 12
        if is_merlon:
            # Merlon vertical basalt face (`y=6..10`)
            for y in range(6, 11):
                if dx == 2:
                    cv.px(x, y, rc("ibushi", 4))
                elif dx == 12:
                    cv.px(x, y, rc("kuro", 0))
                elif dx == 7 and y == 8:
                    cv.px(x, y, rc("kuro", 1))
                else:
                    cv.px(x, y, rc("kuro", 3 if dx < 8 else 2))
        else:
            # Crenel sill (`y=9..10`) with thick snow cushion (`y=8..9`)
            cv.px(x, 8, rc("white", 6 if dx in (14, 15, 0) else 5))
            cv.px(x, 9, rc("coolwhite", 4))
            cv.px(x, 10, rc("kuro", 2))

    # 4. Wind-Sculpted Snowdrifts on Merlon Caps (`y=3..7`) & Wall Toe (`y=26..29`)
    for m_i in range(3):
        mx0 = m_i * 16 + 2  # `2..12`, `18..28`, `34..44`
        for dx in range(11):
            x = mx0 + dx
            # Wind-swept 3/4 snowdrift pillow (`y=3..6`) thicker on windward left
            top_y = 3 if 1 <= dx <= 8 else 4
            bot_y = 6 if dx in (2, 3, 6, 7) else 5
            for y in range(top_y, bot_y + 1):
                if y == top_y:
                    c = rc("white", 6 if dx <= 7 else 5)
                elif y == bot_y:
                    c = rc("coolwhite", 3 if dx > 6 else 4)
                else:
                    c = rc("white", 5 if dx <= 6 else 4)
                cv.px(x, y, c)
        # Soft dark-stone contour at merlon corners (`y=4..5`) so snow reads crisply
        cv.px(mx0 - 1, 5, rc("coolwhite", 2))
        cv.px(mx0 + 11, 5, rc("coolwhite", 1))

    # Seamless 48px-periodic wind-sculpted snowbank along base of wall (`x=0..47, y=26..29`)
    for x in range(48):
        wave = math.sin(2.0 * math.pi * x / 48.0 * 2.0 + 0.6) + 0.5 * math.cos(2.0 * math.pi * x / 48.0 * 3.0)
        top_sy = 26 if wave > 0.35 else (27 if wave > -0.45 else 28)
        for y in range(top_sy, 30):
            if y == top_sy:
                cv.px(x, y, rc("white", 6 if wave > 0.0 else 5))
            elif y == 29:
                cv.px(x, y, rc("coolwhite", 2))
            else:
                cv.px(x, y, rc("coolwhite", 4 if (x + y) % 2 == 0 else 3))

    # Frost rime clinging to horizontal basalt mortar ledges (`y=16`, `y=20`)
    for fx, fy, flen in ((3, 16, 3), (19, 20, 4), (26, 16, 3), (41, 20, 4)):
        for dx in range(flen):
            cv.px((fx + dx) % 48, fy, rc("coolwhite", 4 if dx == 0 else 3))

    # 5. Hanging Blue-White Icicles along Cordon Cornice & Merlon Overhangs (`glass[4..6]`, `coolwhite[4..5]`)
    icicles = [
        (0, 9, 4), (5, 6, 4), (10, 6, 3), (14, 9, 5),
        (16, 9, 3), (21, 6, 5), (25, 6, 3), (30, 9, 4),
        (37, 6, 4), (42, 6, 5), (46, 9, 3),
    ]
    for ix, iy0, ilen in icicles:
        for dy in range(ilen):
            y = iy0 + dy
            if dy == 0:
                c = rc("white", 6)
            elif dy == 1:
                c = rc("coolwhite", 5)
            elif dy == ilen - 1:
                c = rc("glass", 5)
            else:
                c = rc("glass", 6 if dy == 2 else 4)
            cv.px(ix % 48, y, c)

    return [cv]


# ==============================================================================
# Static-Cell Verification, Batch Entry Point & 4x Visual QA Sheet
# ==============================================================================


def _assert_static_cells(kit_id: str, frames: list[Canvas], expected_min_static: int) -> None:
    """Assert exact stationary 16x16 cell count across multi-frame animations."""
    if len(frames) <= 1:
        return
    gw, gh = frames[0].w // 16, frames[0].h // 16
    total = gw * gh
    static_count = 0
    animated_coords: list[tuple[int, int]] = []
    for cy in range(gh):
        for cx in range(gw):
            ref = [
                frames[0].buf[cy * 16 + dy][cx * 16 + dx]
                for dy in range(16)
                for dx in range(16)
            ]
            if all(
                [f.buf[cy * 16 + dy][cx * 16 + dx] for dy in range(16) for dx in range(16)] == ref
                for f in frames[1:]
            ):
                static_count += 1
            else:
                animated_coords.append((cx, cy))
    if static_count < expected_min_static:
        raise AssertionError(
            f"{kit_id}: static cells {static_count}/{total} < {expected_min_static}; animated={animated_coords}"
        )
    print(f"[ogv2-v6]    cells {kit_id:34s}: {static_count:2d}/{total:2d} static (anim={animated_coords})")


def build_all() -> dict[str, list[Canvas]]:
    """Generate, validate, and save all 6 Northern Imperial Capital sprites for W09."""
    kits: dict[str, tuple[list[Canvas], int, int]] = {
        "bd-v6-bld-imperial-palace-pavilion": (build_imperial_palace_pavilion(), 2, 28),
        "bd-v6-imperial-street-arc-lamp": (build_imperial_street_arc_lamp(), 2, 2),
        "bd-v6-shadow-dagger-alley-cache": (build_shadow_dagger_alley_cache(), 2, 3),
        "bd-v6-magic-detection-gate": (build_magic_detection_gate(), 2, 8),
        "bd-v6-silver-coin-fountain-court": (build_silver_coin_fountain_court(), 2, 4),
        "bd-v6-northern-plateau-fort-wall": (build_northern_plateau_fort_wall(), 0, 6),
    }

    # Verify walk-through center cell `(1,2)` (`x=16..31, y=32..47`) on magic-detection-gate is 100% clear
    for f_idx, g_cv in enumerate(kits["bd-v6-magic-detection-gate"][0]):
        for y in range(32, 48):
            for x in range(16, 32):
                if g_cv.get(x, y) != TRANSPARENT:
                    raise AssertionError(f"magic-detection-gate f{f_idx} non-empty walk-through pixel at ({x},{y})")

    out: dict[str, list[Canvas]] = {}
    for kit_id, (frames, rep_f, min_static) in kits.items():
        _assert_static_cells(kit_id, frames, min_static)
        save_png_kit(kit_id, frames, rep_frame=rep_f)
        out[kit_id] = frames
    return out


def _write_qa_sheet(all_kits: dict[str, list[Canvas]], out_path: Path) -> None:
    """Render a 4x NEAREST checkerboard QA contact sheet showing representative & animated frames."""
    scale = 4
    pad = 16
    rows_imgs: list[Image.Image] = []

    for kit_id, frames in all_kits.items():
        if len(frames) == 1:
            # Show 2 side-by-side seamless repeats of the 1f fortress wall to verify E-W tiling!
            sample_frames = [frames[0], frames[0]]
            gap = 0
        else:
            step = max(1, len(frames) // 4)
            sample_frames = [frames[0], frames[step], frames[step * 2], frames[step * 3]]
            gap = 8

        fw, fh = sample_frames[0].w * scale, sample_frames[0].h * scale
        row_w = len(sample_frames) * fw + (len(sample_frames) - 1) * gap
        row_im = Image.new("RGBA", (row_w, fh), (36, 34, 48, 255))
        # Subtle 8px checkerboard background to verify crisp binary alpha & zero halos
        for by in range(0, fh, 8):
            for bx in range(0, row_w, 8):
                if ((bx // 8) + (by // 8)) % 2 == 1:
                    row_im.paste((46, 44, 60, 255), (bx, by, min(row_w, bx + 8), min(fh, by + 8)))

        for i, cv in enumerate(sample_frames):
            up = cv.to_image().resize((fw, fh), Image.Resampling.NEAREST)
            x_off = i * (fw + gap)
            row_im.alpha_composite(up, (x_off, 0))
        rows_imgs.append(row_im)

    sheet_w = max(im.width for im in rows_imgs) + pad * 2
    sheet_h = sum(im.height for im in rows_imgs) + pad * (len(rows_imgs) + 1)
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (24, 22, 34, 255))
    cur_y = pad
    for im in rows_imgs:
        sheet.alpha_composite(im, (pad, cur_y))
        cur_y += im.height + pad

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path)


if __name__ == "__main__":
    built = build_all()
    if "--qa" in sys.argv:
        _write_qa_sheet(built, Path("/tmp/w09_v6_qa.png"))
