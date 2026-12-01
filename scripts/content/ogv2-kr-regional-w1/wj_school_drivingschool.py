#!/usr/bin/env python3
"""Worker J — Wave 1 Korean Regional Cities School Campus & Driving Academy (7 sprites).

Generates 7 pure 1-pass pixel-art sprites locked to `fable-city.json`:
  1. `mc-bld-kr-drivingschool.png`     (96x96, 6x6, >= 34 colors, door x=32..63)
  2. `mc-prop-kr-school-gate.png`      (64x32, 4x2, >= 22 colors, x=16..47 100% transparent)
  3. `mc-prop-kr-school-wall.png`      (32x32, 2x2, >= 20 colors)
  4. `mc-prop-kr-soccer-goal-l.png`    (32x48, 2x3, >= 18 colors, opens +x)
  5. `mc-prop-kr-soccer-goal-r.png`    (32x48, 2x3, >= 18 colors, opens -x)
  6. `mc-prop-kr-assembly-podium.png`  (48x32, 3x2, >= 24 colors)
  7. `mc-prop-kr-horizontal-bars.png`  (48x32, 3x2, >= 18 colors)
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Callable

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from common import (  # noqa: E402
    OUT_DIR,
    PB,
    RGBA,
    TRANSPARENT,
    Canvas,
    draw_ac_unit,
    draw_cool_window,
    draw_roof_slab,
    h2,
    save_and_verify,
)


def C(ramp: str, idx: int) -> RGBA:
    return PB.c(ramp, idx)


# 9x10 Bold Korean Hangul Sign Glyphs for "운전학원"
# Rows 0..8 active foreground, Row 9 = "000000000" for full 1px drop-shadow clearance.
WJ_GLYPHS_10: dict[str, tuple[str, ...]] = {
    "운": (
        "001111100",
        "011000110",
        "001111100",
        "000000000",
        "111111111",
        "000010000",
        "010010000",
        "010000000",
        "011111110",
        "000000000",
    ),
    "전": (
        "111110010",
        "001000010",
        "010101110",
        "100010010",
        "100010010",
        "000000010",
        "010000000",
        "010000000",
        "011111110",
        "000000000",
    ),
    "학": (
        "001000100",
        "111110100",
        "011100111",
        "100010100",
        "011100100",
        "000000000",
        "011111110",
        "000000010",
        "000000010",
        "000000000",
    ),
    "원": (
        "011110010",
        "100001010",
        "011110010",
        "000000010",
        "111111110",
        "000100010",
        "010000000",
        "010000000",
        "011111110",
        "000000000",
    ),
}

for _k, _rows in WJ_GLYPHS_10.items():
    assert len(_rows) == 10 and all(len(r) == 9 and set(r) <= {"0", "1"} for r in _rows), _k


def _draw_line(cv: Canvas, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
    """Crisp integer Bresenham line."""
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


def _draw_shrub(cv: Canvas, cx: int, cy: int, rx: int, ry: int, salt: int = 11) -> None:
    """Sculpted 3/4 evergreen shrub cluster with top-left sunlit crown."""
    for dy in range(-ry, ry + 1):
        for dx in range(-rx, rx + 1):
            d = (dx * dx) / max(1.0, (rx + 0.4) ** 2) + (dy * dy) / max(1.0, (ry + 0.4) ** 2)
            n = h2(cx + dx, cy + dy, salt)
            if d > 1.05 or (d > 0.80 and n > 68):
                continue
            use_mid = (dx + dy + salt) % 3 != 0
            ramp = "midori" if use_mid else "foliage"
            if dy < 0 and dx <= 0:
                idx = 5 if n < 55 else 4
            elif dy <= 0:
                idx = 4 if n < 50 else 3
            elif dy == ry or dx == rx:
                idx = 1
            else:
                idx = 2 if n < 55 else 3
            cv.set(cx + dx, cy + dy, C(ramp, idx))
    cv.set(cx - max(1, rx // 2), cy - max(1, ry // 2), C("green", 4))


# ===========================================================================
# 1. mc-bld-kr-drivingschool.png (96x96, 6x6, >= 34 unique colors)
# ===========================================================================
def build_drivingschool() -> Image.Image:
    cv = Canvas(96, 96)

    # Ground contact shadow along base & right side return
    cv.rect(2, 94, 94, 95, C("asphalt", 1))
    cv.hline(3, 92, 94, C("asphalt", 0))
    cv.hline(32, 63, 95, C("asphalt", 2))

    # --- 3/4 Rooftop Slab (y=2..30, x=2..91) ---
    roof_sh = draw_roof_slab(cv, PB, 2, 2, 91, 30, slab_ramp="kawara", slab_idx=3, parapet_ramp="coolwhite")

    # Subtle waterproof cement expansion seams & drain grates
    for rx in (22, 42, 62, 80):
        cv.vline(rx, 5, 26, C("kawara", 2))
    cv.hline(5, 89, 15, C("kawara", 2))
    for dx in (6, 86):
        cv.rect(dx, 25, dx + 2, 26, C("kuro", 1))
        cv.set(dx + 1, 25, C("steel", 3))

    # Rooftop Course-Observation Booth ("기능검정 관제실", x=9..39, y=4..22)
    cv.rect(11, 8, 42, 24, roof_sh)
    cv.rect(10, 22, 40, 23, C("kuro", 1))
    # Booth metal pent-roof (y=4..10)
    cv.frame(9, 4, 39, 10, C("kuro", 0))
    cv.hline(10, 38, 5, C("coolwhite", 5))
    for ry in range(6, 9):
        for rx in range(10, 39):
            col = C("tile", 4 if (rx - 10) % 4 != 0 else 3)
            if ry == 8:
                col = C("tile", 5 if (rx - 10) % 4 != 0 else 4)
            cv.set(rx, ry, col)
    cv.hline(10, 38, 9, C("white", 6))
    # Booth body & panoramic tinted observation windows (y=11..22)
    cv.rect(10, 11, 38, 22, C("coolwhite", 3))
    cv.vline(10, 11, 22, C("coolwhite", 4))
    cv.vline(38, 11, 22, C("coolwhite", 1))
    cv.vline(39, 11, 22, C("kuro", 0))
    cv.hline(10, 39, 22, C("kuro", 0))
    # Panoramic front glass overlooking driving course (x=12..31, y=12..19)
    cv.frame(12, 12, 31, 19, C("kuro", 1))
    for wy in range(13, 19):
        for wx in range(13, 31):
            if wx in (18, 25):
                cv.set(wx, wy, C("steel", 4))
            elif (wx + wy) in (28, 29, 36):
                cv.set(wx, wy, C("glass", 6))
            elif wy >= 17 and wx in (15, 16, 21, 22, 27, 28):
                cv.set(wx, wy, C("teal", 4) if wy == 17 else C("blue", 4))
            else:
                cv.set(wx, wy, C("glass", 3 if wy < 16 else 2))
    cv.hline(12, 31, 20, C("coolwhite", 5))
    # Booth side access steel door (x=33..36, y=13..21)
    cv.frame(33, 13, 36, 21, C("steel", 1))
    cv.rect(34, 14, 35, 20, C("steel", 4))
    cv.rect(34, 15, 35, 16, C("glass", 4))
    cv.set(35, 18, C("kuro", 1))

    # Rooftop safety observation railing (x=42..62, y=21..26)
    cv.hline(42, 62, 21, C("blue", 4))
    cv.hline(42, 62, 22, C("steel", 5))
    cv.hline(42, 62, 24, C("steel", 3))
    for px in range(42, 63, 5):
        cv.vline(px, 21, 26, C("steel", 2))
        cv.set(px + 1, 26, roof_sh)

    # Wireless Course-Scoring Signal Antenna Mast (x=46..52, y=2..18)
    _draw_line(cv, 47, 18, 49, 14, C("steel", 2))
    _draw_line(cv, 51, 18, 49, 14, C("steel", 2))
    cv.hline(46, 52, 18, roof_sh)
    cv.vline(49, 3, 17, C("steel", 5))
    cv.vline(50, 4, 17, C("steel", 2))
    cv.hline(46, 52, 6, C("steel", 4))
    cv.hline(47, 51, 9, C("steel", 4))
    cv.hline(45, 53, 12, C("steel", 3))
    cv.set(49, 2, C("red", 5))
    cv.set(49, 3, C("red", 3))

    # Twin Commercial Rooftop AC Outdoor Units + Conduit (x=56..86, y=8..20)
    draw_ac_unit(cv, PB, 56, 8, roof_sh)
    draw_ac_unit(cv, PB, 73, 8, roof_sh)
    cv.hline(53, 55, 14, C("steel", 3))
    cv.hline(70, 72, 14, C("steel", 3))
    cv.vline(53, 14, 19, C("steel", 2))
    cv.rect(52, 19, 54, 20, C("kuro", 1))

    # --- 2F Architectural Panel Façade (y=31..57, x=2..91) ---
    cv.vline(2, 31, 93, C("kuro", 0))
    cv.vline(91, 31, 93, C("kuro", 0))
    for y in range(31, 58):
        for x in range(3, 91):
            if y == 31:
                col = C("kuro", 1)
            elif y == 32:
                col = C("coolwhite", 1)
            elif x >= 88:
                col = C("coolwhite", 0 if x == 90 else 1)
            elif x == 3:
                col = C("white", 5)
            elif x in (32, 33, 60, 61):
                col = C("tile", 5 if x in (32, 60) else 4)
            elif (x - 3) % 14 == 0:
                col = C("coolwhite", 2)
            elif y in (35, 54):
                col = C("coolwhite", 2)
            else:
                n = h2(x, y, 31)
                col = C("coolwhite", 4 if n < 68 else (5 if n < 85 else 3))
            cv.set(x, y, col)

    # Bay 1 (Left, 2F Driving Simulator Room Window, x=6..29, y=36..52)
    draw_cool_window(cv, PB, 6, 36, 29, 52, lit_teal=False)
    cv.vline(14, 37, 51, C("steel", 4))
    cv.vline(21, 37, 51, C("steel", 4))
    for sx in (8, 16, 23):
        cv.rect(sx, 42, sx + 4, 46, C("blue", 4))
        cv.hline(sx, sx + 4, 42, C("teal", 5))
        cv.hline(sx + 1, sx + 3, 45, C("navy", 2))
        cv.set(sx + 2, 43, C("white", 6))
        cv.set(sx + 1, 44, C("glass", 6))
        cv.set(sx + 3, 44, C("glass", 6))
        cv.hline(sx, sx + 4, 48, C("navy", 0))
        cv.rect(sx + 1, 49, sx + 3, 51, C("kuro", 1))
    cv.hline(6, 29, 53, C("white", 5))
    cv.hline(6, 29, 54, C("coolwhite", 1))

    # Bay 2 (Center, 2F Lecture Classroom Window, x=36..57, y=36..52)
    draw_cool_window(cv, PB, 36, 36, 57, 52, lit_teal=True)
    cv.vline(43, 37, 51, C("steel", 4))
    cv.vline(50, 37, 51, C("steel", 4))
    cv.rect(38, 41, 41, 46, C("coolwhite", 5))
    cv.set(39, 43, C("blue", 4))
    cv.set(40, 44, C("red", 3))
    cv.rect(52, 42, 55, 46, C("blue", 3))
    cv.hline(36, 57, 53, C("white", 5))
    cv.hline(36, 57, 54, C("coolwhite", 1))

    # Bay 3 (Right, 2F CBT / Simulator Room Window, x=64..85, y=36..52)
    draw_cool_window(cv, PB, 64, 36, 85, 52, lit_teal=False)
    cv.vline(71, 37, 51, C("steel", 4))
    cv.vline(78, 37, 51, C("steel", 4))
    for sx in (66, 73, 80):
        cv.rect(sx, 43, sx + 3, 46, C("blue", 4))
        cv.hline(sx, sx + 3, 43, C("teal", 4))
        cv.hline(sx, sx + 3, 48, C("navy", 1))
    cv.hline(64, 85, 53, C("white", 5))
    cv.hline(64, 85, 54, C("coolwhite", 1))

    # --- Prominent Fascia Signband ("운전학원", y=58..71, x=2..91) ---
    cv.frame(2, 58, 91, 71, C("kuro", 0))
    cv.hline(3, 90, 59, C("white", 6))
    cv.vline(3, 59, 70, C("coolwhite", 4))
    cv.hline(3, 90, 70, C("blue", 2))
    cv.vline(90, 59, 70, C("navy", 0))
    for sy in range(60, 70):
        bg = C("blue", 2) if sy == 60 else (C("blue", 1) if sy < 66 else C("navy", 1))
        cv.hline(4, 89, sy, bg)
    cv.rect(88, 60, 89, 69, C("navy", 0))

    # Sky-blue 3-Spoke Steering-Wheel Emblem Badge on Left (x=8..18, y=60..69)
    for dy in range(10):
        for dx in range(11):
            ex, ey = 8 + dx, 60 + dy
            dist2 = (dx - 5.0) ** 2 / 25.0 + (dy - 4.5) ** 2 / 21.0
            if dist2 <= 1.0:
                if dist2 >= 0.66:
                    # Outer steering wheel rim
                    cv.set(ex, ey, C("white", 6) if dx + dy < 10 else C("coolwhite", 4))
                elif dy < 4:
                    # Open upper steering-wheel window showing sky-blue badge interior
                    cv.set(ex, ey, C("blue", 4) if dy <= 2 else C("teal", 4))
                else:
                    cv.set(ex, ey, C("blue", 3))
    # 3-spoke Y-steering-wheel bars + center horn hub (unmistakably automotive!)
    cv.hline(10, 16, 65, C("white", 6))
    cv.vline(13, 65, 68, C("white", 6))
    cv.rect(12, 64, 14, 65, C("coolwhite", 5))
    cv.set(13, 65, C("yellow", 4))

    # Sculpted 9x10 Hangul "운전학원" (x=24..75, y=60..69)
    text = "운전학원"
    step = 13
    sx0 = 24
    sy0 = 60
    for idx, ch in enumerate(text):
        rows = WJ_GLYPHS_10[ch]
        gx = sx0 + idx * step
        for dy, row in enumerate(rows):
            for dx, bit in enumerate(row):
                if bit == "1":
                    cv.set(gx + dx + 1, sy0 + dy + 1, C("kuro", 0))
        for dy, row in enumerate(rows):
            for dx, bit in enumerate(row):
                if bit == "1":
                    col = C("white", 6) if dy < 7 else C("coolwhite", 5)
                    cv.set(gx + dx, sy0 + dy, col)

    # Right directional road-arrow accent badge on sign (x=78..85, y=62..67)
    cv.rect(78, 62, 85, 67, C("blue", 3))
    cv.frame(78, 62, 85, 67, C("teal", 4))
    for i in range(3):
        cv.set(80 + i, 63 + i, C("white", 6))
        cv.set(80 + i, 66 - i, C("white", 6))
    cv.set(83, 64, C("yellow", 4))
    cv.set(83, 65, C("yellow", 4))

    # --- 1F Ground Floor (y=72..93) ---
    for y in range(72, 94):
        for x in range(3, 91):
            if y == 72:
                col = C("kuro", 1)
            elif x >= 88:
                col = C("pavement", 1 if y >= 88 else 2)
            elif y >= 88:
                mortar = (y == 88) or (y == 91) or ((x + (y // 3) * 5) % 10 == 0)
                if y == 88:
                    col = C("coolwhite", 4)
                elif mortar:
                    col = C("pavement", 2)
                else:
                    col = C("pavement", 4 if h2(x, y, 43) < 60 else 3)
            else:
                col = C("coolwhite", 3 if h2(x, y, 53) < 70 else 4)
            cv.set(x, y, col)
    cv.hline(2, 91, 93, C("kuro", 0))

    # Centered 2-tile Automatic Glass Sliding Entrance at dx=2, w=2 (x=32..63, y=73..93)
    cv.frame(31, 73, 64, 75, C("kuro", 0))
    cv.hline(32, 63, 74, C("white", 6))
    cv.hline(32, 63, 75, C("blue", 4))
    cv.rect(46, 73, 49, 74, C("kuro", 0))
    cv.set(47, 74, C("teal", 5))
    cv.set(48, 74, C("blue", 5))

    cv.frame(32, 76, 63, 92, C("steel", 1))
    cv.vline(33, 77, 91, C("steel", 5))
    cv.vline(62, 77, 91, C("steel", 3))
    for dy in range(77, 92):
        for dx in range(34, 62):
            if dx in (39, 56):
                col = C("steel", 4)
            elif dx in (47, 48):
                col = C("kuro", 0) if dx == 47 else C("steel", 5)
            elif dy == 84 and 35 <= dx <= 60:
                col = C("blue", 4) if (dx % 4 != 0) else C("white", 6)
            elif 41 <= dx <= 54:
                if (dx + dy) in (122, 123, 130):
                    col = C("glass", 5)
                elif dy < 83:
                    col = C("glass", 1)
                else:
                    col = C("navy", 1 if dy < 89 else 0)
            else:
                col = C("glass", 3 if dy < 84 else 2)
                if (dx + dy) in (115, 116, 135):
                    col = C("glass", 6)
            cv.set(dx, dy, col)
    cv.hline(32, 63, 92, C("steel", 4))
    cv.hline(32, 63, 93, C("pavement", 5))
    cv.rect(40, 93, 55, 94, C("navy", 1))
    cv.hline(41, 54, 93, C("blue", 3))

    # Left 1F Reception / Registration Window (x=6..28, y=76..87)
    draw_cool_window(cv, PB, 6, 76, 28, 86, lit_teal=False)
    cv.vline(17, 77, 85, C("steel", 4))
    cv.hline(7, 27, 83, C("coolwhite", 5))
    cv.hline(7, 27, 84, C("tile", 3))
    cv.rect(10, 80, 13, 82, C("teal", 4))
    cv.rect(21, 79, 25, 82, C("blue", 4))
    cv.set(23, 80, C("white", 6))
    cv.hline(6, 28, 87, C("white", 5))

    # Right 1F Course Schedule Notice Board (x=66..79, y=76..86)
    cv.frame(66, 76, 79, 86, C("kuro", 1))
    cv.frame(67, 77, 78, 85, C("steel", 5))
    cv.rect(68, 78, 77, 84, C("navy", 1))
    cv.hline(68, 77, 78, C("blue", 4))
    cv.rect(69, 80, 71, 83, C("white", 5))
    cv.rect(72, 80, 74, 83, C("teal", 4))
    cv.rect(75, 80, 76, 83, C("yellow", 4))
    cv.set(70, 81, C("blue", 3))

    # Right 1F Potted Evergreen Planter (x=81..88, y=81..93)
    _draw_shrub(cv, 84, 84, 3, 3, salt=29)
    cv.frame(81, 88, 88, 92, C("kuro", 0))
    cv.hline(82, 87, 89, C("coolwhite", 4))
    cv.rect(82, 90, 87, 91, C("tile", 3))

    return cv.img


# ===========================================================================
# 2. mc-prop-kr-school-gate.png (64x32, 4x2, >= 22 unique colors)
#    CRITICAL: Left pillar x=1..14, y=3..30; Right pillar x=49..62, y=3..30;
#    Middle 2 tiles x=16..47 (ALL y=0..31) MUST BE 100% TRANSPARENT!
# ===========================================================================
def _draw_gate_pillar(cv: Canvas, x0: int, x1: int, is_left: bool) -> None:
    """Sculpt one 3/4 Korean granite school gatepost within x0..x1, y=3..30."""
    sh_x0 = 0 if is_left else x0
    sh_x1 = x1 if is_left else 63
    cv.hline(sh_x0, sh_x1, 30, C("asphalt", 1))
    cv.hline(x0, x1, 30, C("asphalt", 0))

    if is_left:
        stub_x0, stub_x1 = 0, x0 + 2         # x=0..3 connects seamlessly to school-wall!
        pil_x0, pil_x1 = x0 + 3, x1          # x=4..14 (11px wide granite gatepost)
    else:
        pil_x0, pil_x1 = x0, x1 - 3          # x=49..59 (11px wide granite gatepost)
        stub_x0, stub_x1 = x1 - 2, 63        # x=60..63 connects seamlessly to school-wall!

    # --- Outer Wrought-Iron & Granite Wing Stub (aligned with school-wall y-heights!) ---
    # Rails at y=8..9 and y=16..17, spear picket at y=5..18, granite plinth at y=18..29
    cv.hline(stub_x0, stub_x1, 8, C("steel", 4))
    cv.hline(stub_x0, stub_x1, 9, C("kuro", 0))
    cv.hline(stub_x0, stub_x1, 16, C("steel", 3))
    cv.hline(stub_x0, stub_x1, 17, C("kuro", 0))
    px = 1 if is_left else 62
    cv.set(px, 5, C("white", 6))
    cv.set(px, 6, C("steel", 5))
    cv.set(px, 7, C("navy", 2))
    cv.vline(px, 8, 18, C("navy", 1))
    cv.set(px, 8, C("white", 5))
    cv.set(px, 16, C("white", 5))
    cv.set(px, 10, C("blue", 3))
    # Wing plinth coping (y=18..20) & slate-granite base (y=21..29)
    cv.hline(stub_x0, stub_x1, 18, C("kuro", 0))
    cv.hline(stub_x0, stub_x1, 19, C("white", 5))
    cv.hline(stub_x0, stub_x1, 20, C("coolwhite", 3))
    cv.hline(stub_x0, stub_x1, 21, C("pavement", 1))
    cv.rect(stub_x0, 22, stub_x1, 28, C("coolwhite", 3))
    cv.rect(stub_x0 + (1 if is_left else 0), 23, stub_x1 - (0 if is_left else 1), 27, C("tile", 3))
    cv.hline(stub_x0, stub_x1, 25, C("kawara", 2))
    cv.hline(stub_x0, stub_x1, 29, C("kuro", 0))

    # --- Ornamental Globe / Lantern Lamp on Top (y=3..7) ---
    cx = (pil_x0 + pil_x1) // 2
    cv.hline(cx - 1, cx + 1, 3, C("kuro", 0))
    cv.hline(cx - 2, cx + 2, 4, C("glass", 6))
    cv.set(cx - 1, 4, C("white", 6))
    cv.hline(cx - 2, cx + 2, 5, C("teal", 4))
    cv.set(cx - 1, 5, C("glass", 5))
    cv.set(cx + 2, 5, C("glass", 3))
    cv.set(cx - 3, 4, C("kuro", 1))
    cv.set(cx + 3, 4, C("kuro", 1))
    cv.set(cx - 3, 5, C("kuro", 1))
    cv.set(cx + 3, 5, C("kuro", 1))
    cv.hline(cx - 2, cx + 2, 6, C("steel", 2))

    # --- 3/4 Top Granite Cap Stone (y=7..9) ---
    cap_x0 = max(1, pil_x0 - 1) if is_left else pil_x0
    cap_x1 = pil_x1 if is_left else min(62, pil_x1 + 1)
    cv.frame(cap_x0, 7, cap_x1, 9, C("kuro", 0))
    cv.hline(cap_x0 + 1, cap_x1 - 1, 8, C("white", 6))
    cv.set(cap_x1 - 1, 8, C("coolwhite", 2))
    cv.hline(pil_x0 + 1, pil_x1 - 1, 9, C("pavement", 2))

    # --- Sculpted Pale-Granite Ashlar Shaft (y=10..26) ---
    cv.vline(pil_x0, 10, 26, C("kuro", 0))
    cv.vline(pil_x1, 10, 26, C("kuro", 0))
    for y in range(10, 27):
        course = (y - 10) // 4
        is_hjoint = ((y - 10) % 4 == 3)
        for x in range(pil_x0 + 1, pil_x1):
            if y == 10:
                col = C("pavement", 2 if x < pil_x1 - 2 else 1)
            elif x >= pil_x1 - 2:
                col = C("pavement", 2 if is_hjoint else 3) if x == pil_x1 - 2 else C("coolwhite", 0)
            elif x == pil_x0 + 1:
                col = C("coolwhite", 3) if is_hjoint else C("white", 5)
            elif is_hjoint:
                col = C("coolwhite", 1)
            elif (x - pil_x0 + course * 3) % 5 == 0:
                col = C("coolwhite", 2)
            else:
                n = h2(x, y, 71 if is_left else 89)
                col = C("coolwhite", 4 if n < 62 else (5 if n < 82 else 3))
            cv.set(x, y, col)

    # --- Vertical Brass/Navy School Nameplate Plaque on Front Face (y=11..24) ---
    px0 = pil_x0 + 2
    px1 = pil_x0 + 6
    cv.frame(px0, 11, px1, 24, C("kuro", 0))
    if is_left:
        # Deep navy/granite plaque with brass corner studs & vertical white Hangul ticks
        cv.rect(px0 + 1, 12, px1 - 1, 23, C("navy", 0))
        cv.vline(px0 + 1, 12, 23, C("navy", 2))
        cv.set(px0 + 1, 12, C("yellow", 4))
        cv.set(px1 - 1, 12, C("yellow", 3))
        cv.set(px0 + 1, 23, C("yellow", 4))
        cv.set(px1 - 1, 23, C("yellow", 3))
        for gy in (14, 16, 18, 20, 22):
            cv.set(px0 + 2, gy, C("white", 6))
            if gy in (14, 18, 20):
                cv.set(px0 + 1, gy, C("coolwhite", 4))
    else:
        # Brushed steel & cobalt school-motto plaque on right gatepost
        cv.rect(px0 + 1, 12, px1 - 1, 23, C("steel", 5))
        cv.vline(px1 - 1, 12, 23, C("steel", 3))
        cv.rect(px0 + 1, 13, px1 - 1, 15, C("blue", 3))
        cv.set(px0 + 2, 14, C("white", 6))
        for gy in (17, 19, 21):
            cv.set(px0 + 1, gy, C("navy", 2))
            cv.set(px0 + 2, gy, C("navy", 1))
        cv.set(px0 + 1, 12, C("yellow", 4))
        cv.set(px0 + 1, 23, C("yellow", 4))

    # --- Stepped Granite Plinth Base (y=27..29) ---
    cv.frame(cap_x0, 27, cap_x1, 29, C("kuro", 0))
    cv.hline(cap_x0 + 1, cap_x1 - 1, 27, C("white", 5))
    for x in range(cap_x0 + 1, cap_x1):
        cv.set(x, 28, C("pavement", 2 if x >= cap_x1 - 2 else 4))
    cv.hline(cap_x0, cap_x1, 29, C("kuro", 0))


def build_school_gate() -> Image.Image:
    cv = Canvas(64, 32)
    _draw_gate_pillar(cv, 1, 14, is_left=True)
    _draw_gate_pillar(cv, 49, 62, is_left=False)

    # Hard verification of the 2-tile open walkthrough channel (x=16..47, y=0..31)
    for y in range(32):
        for x in range(16, 48):
            assert cv.px[x, y] == TRANSPARENT, f"Non-transparent pixel at ({x},{y}) in school gate gap!"
    return cv.img


# ===========================================================================
# 3. mc-prop-kr-school-wall.png (32x32, 2x2, >= 20 unique colors)
# ===========================================================================
def build_school_wall() -> Image.Image:
    cv = Canvas(32, 32)

    # Crisp 1px ground contact shadow along y=30 (seamless horizontally!)
    cv.hline(0, 31, 30, C("asphalt", 0))
    cv.hline(12, 19, 30, C("kuro", 0))

    # --- Upper See-Through Wrought-Iron Fence (y=5..18, transparent gaps!) ---
    cv.hline(0, 31, 8, C("steel", 4))
    cv.hline(0, 31, 9, C("kuro", 0))
    cv.hline(0, 31, 16, C("steel", 3))
    cv.hline(0, 31, 17, C("kuro", 0))

    picket_xs = (1, 4, 7, 10, 21, 24, 27, 30)
    for px in picket_xs:
        cv.set(px, 5, C("white", 6))
        cv.set(px, 6, C("steel", 5))
        cv.set(px + 1, 6, C("navy", 2))
        cv.set(px, 7, C("navy", 2))
        for py in range(8, 19):
            if py in (8, 16):
                cv.set(px, py, C("white", 5))
            elif py in (9, 17):
                cv.set(px, py, C("kuro", 0))
            else:
                cv.set(px, py, C("navy", 1 if py < 14 else 0))
        cv.set(px, 10, C("blue", 3))

    # --- Bottom Solid Sculpted Granite / Cool-Brick Plinth Wall (y=19..29) ---
    cv.hline(0, 31, 18, C("kuro", 0))
    for x in range(32):
        cv.set(x, 19, C("coolwhite", 3) if x % 8 == 0 else C("white", 5))
        cv.set(x, 20, C("pavement", 3) if x % 8 == 0 else C("coolwhite", 3))
    cv.hline(0, 31, 21, C("pavement", 1))

    for y in range(22, 29):
        for x in range(32):
            in_recess = (2 <= x <= 11 or 20 <= x <= 29) and (23 <= y <= 27)
            if in_recess:
                row_idx = y - 23
                mortar = (y % 2 == 0) or ((x + (row_idx % 2) * 3) % 5 == 0)
                if mortar:
                    col = C("kawara", 2)
                else:
                    n = h2(x, y, 61)
                    col = C("tile", 4 if n < 50 else (3 if n < 80 else 5))
            else:
                mortar = (y == 25) or (x % 8 == 0)
                if mortar:
                    col = C("pavement", 2)
                else:
                    col = C("coolwhite", 3 if h2(x, y, 67) < 55 else 2)
            cv.set(x, y, col)
    cv.hline(0, 31, 29, C("kuro", 0))

    # --- Central Stone Pier Post (x=13..18, y=4..29) ---
    cv.hline(14, 17, 4, C("kuro", 0))
    cv.hline(13, 18, 5, C("white", 6))
    cv.set(13, 5, C("kuro", 0))
    cv.set(18, 5, C("kuro", 0))
    cv.frame(12, 6, 19, 7, C("kuro", 0))
    cv.hline(13, 18, 6, C("coolwhite", 5))
    cv.set(18, 6, C("coolwhite", 2))

    cv.vline(13, 8, 29, C("kuro", 0))
    cv.vline(18, 8, 29, C("kuro", 0))
    for y in range(8, 29):
        joint = y in (11, 15, 19, 24)
        for x in range(14, 18):
            if y == 8:
                col = C("pavement", 2)
            elif x == 17:
                col = C("pavement", 2 if joint else 3)
            elif x == 14:
                col = C("coolwhite", 3 if joint else 5)
            elif joint:
                col = C("coolwhite", 2)
            else:
                col = C("coolwhite", 4)
            cv.set(x, y, col)
    cv.rect(15, 12, 16, 14, C("blue", 3))
    cv.set(15, 12, C("teal", 5))
    cv.set(16, 13, C("yellow", 4))
    cv.hline(13, 18, 29, C("kuro", 0))

    return cv.img


# ===========================================================================
# 4 & 5. mc-prop-kr-soccer-goal-l.png & mc-prop-kr-soccer-goal-r.png (32x48)
# ===========================================================================
def _point_in_quad(
    px: float,
    py: float,
    poly: tuple[tuple[float, float], ...],
) -> bool:
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi + 1e-9) + xi):
            inside = not inside
        j = i
    return inside


def _draw_goal_tube(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    hi: RGBA,
    mid: RGBA,
    sh: RGBA,
    outline: RGBA | None = None,
) -> None:
    """Crisp 3/4 cylindrical goalpost/crossbar with top-left NW highlight."""
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    is_vert = abs(y1 - y0) >= abs(x1 - x0)
    if outline is not None:
        for s in range(steps + 1):
            t = s / steps
            x = int(round(x0 + (x1 - x0) * t))
            y = int(round(y0 + (y1 - y0) * t))
            if is_vert:
                cv.set(x - 2, y, outline)
                cv.set(x + 1, y, outline)
            else:
                cv.set(x, y - 2, outline)
                cv.set(x, y + 1, outline)
    for s in range(steps + 1):
        t = s / steps
        x = int(round(x0 + (x1 - x0) * t))
        y = int(round(y0 + (y1 - y0) * t))
        if is_vert:
            cv.set(x - 1, y, hi)
            cv.set(x, y, mid)
            if outline is None:
                cv.set(x + 1, y, sh)
        else:
            cv.set(x, y - 1, hi)
            cv.set(x, y, mid)
            if outline is None:
                cv.set(x, y + 1, sh)


def _build_soccer_goal(opens_right: bool) -> Image.Image:
    cv = Canvas(32, 48)

    # 3/4 side-facing goal geometry with distinct vertical separation between
    # far_bot (y=19) and near_top (y=26) so the open goal mouth & interior cavity read unmistakably!
    if opens_right:
        # West side of field, opening RIGHT (+x):
        # Far post upper-right, near post lower-center, rear stanchions going LEFT (-x)
        f_top, f_bot = (26, 4), (26, 19)
        n_top, n_bot = (21, 26), (21, 43)
        fr_top, fr_bot = (16, 4), (10, 19)
        nr_top, nr_bot = (11, 26), (4, 43)
    else:
        # East side of field, opening LEFT (-x), re-shaded under top-left NW sunlight!
        f_top, f_bot = (6, 4), (6, 19)
        n_top, n_bot = (11, 26), (11, 43)
        fr_top, fr_bot = (16, 4), (22, 19)
        nr_top, nr_bot = (21, 26), (28, 43)

    # 1) Subtle ground contact shadow cast +x, +y from NW sunlight
    for p, q in ((fr_bot, f_bot), (fr_bot, nr_bot), (nr_bot, n_bot)):
        _draw_line(cv, p[0] + 1, p[1] + 2, q[0] + 1, q[1] + 2, C("asphalt", 2))
        _draw_line(cv, p[0] + 1, p[1] + 1, q[0] + 1, q[1] + 1, C("asphalt", 1))
    # Faint white chalk goal-line hint between far post & near post on ground
    for s in range(0, 24, 2):
        gx = int(round(f_bot[0] + (n_bot[0] - f_bot[0]) * (s / 24.0)))
        gy = int(round(f_bot[1] + (n_bot[1] - f_bot[1]) * (s / 24.0)))
        cv.set(gx, gy, C("pavement", 4))

    far_quad = (fr_top, f_top, f_bot, fr_bot)
    back_quad = (fr_top, nr_top, nr_bot, fr_bot)
    roof_quad = (fr_top, f_top, n_top, nr_top)
    near_quad = (nr_top, n_top, n_bot, nr_bot)

    # 2) Recessed Cool-Slate Back & Far-Side Net Mesh (airy 4px diamond grid, >75% transparent!)
    for y in range(4, 44):
        for x in range(2, 30):
            in_far = _point_in_quad(x, y, far_quad)
            in_back = _point_in_quad(x, y, back_quad)
            if not (in_far or in_back):
                continue
            d1 = (x + y) % 4 == 0
            d2 = (x - y) % 4 == 0
            if d1 and d2:
                cv.set(x, y, C("steel", 4 if in_back else 3))
            elif d1 or d2:
                cv.set(x, y, C("kawara", 4 if in_back else 3))

    # 3) Far Ground Bar, Rear Ground Anchor Bar & Far Diagonal Stanchion
    _draw_line(cv, fr_bot[0], fr_bot[1], f_bot[0], f_bot[1], C("steel", 4))
    _draw_line(cv, fr_bot[0], fr_bot[1] + 1, f_bot[0], f_bot[1] + 1, C("kuro", 1))
    _draw_line(cv, fr_bot[0], fr_bot[1], nr_bot[0], nr_bot[1], C("steel", 4))
    _draw_line(cv, fr_bot[0] + 1, fr_bot[1], nr_bot[0] + 1, nr_bot[1], C("kuro", 1))
    _draw_line(cv, fr_top[0], fr_top[1], f_top[0], f_top[1], C("coolwhite", 3))
    _draw_line(cv, fr_top[0], fr_top[1] + 1, f_top[0], f_top[1] + 1, C("steel", 2))
    _draw_line(cv, fr_top[0], fr_top[1], fr_bot[0], fr_bot[1], C("steel", 4))
    _draw_line(cv, fr_top[0] + 1, fr_top[1], fr_bot[0] + 1, fr_bot[1], C("steel", 1))
    _draw_line(cv, fr_top[0], fr_top[1], nr_top[0], nr_top[1], C("steel", 4))

    # 4) Far Front White Goalpost (standing cleanly at back of open mouth!)
    _draw_goal_tube(cv, f_top[0], f_top[1], f_bot[0], f_bot[1], C("white", 6), C("coolwhite", 4), C("steel", 2), C("kuro", 0))
    cv.rect(f_bot[0] - 1, f_bot[1] - 2, f_bot[0], f_bot[1], C("blue", 3))
    cv.set(f_bot[0] - 1, f_bot[1] - 2, C("blue", 4))
    cv.hline(f_bot[0] - 2, f_bot[0] + 1, f_bot[1] + 1, C("pavement", 3))

    # 5) Sunlit Top Roof Net Plane & Near Side Net Plane (crisp silver mesh, clearly lighter than interior!)
    for y in range(4, 44):
        for x in range(2, 30):
            in_roof = _point_in_quad(x, y, roof_quad)
            in_near = _point_in_quad(x, y, near_quad)
            if in_roof:
                d1 = (x + y) % 4 == 0
                d2 = (x - y) % 4 == 0
                if d1 and d2:
                    cv.set(x, y, C("coolwhite", 5))
                elif d1 or d2:
                    cv.set(x, y, C("tile", 5))
            elif in_near:
                d1 = (x + y) % 4 == 0
                d2 = (x - y) % 4 == 0
                if d1 and d2:
                    cv.set(x, y, C("coolwhite", 4))
                elif d1 or d2:
                    cv.set(x, y, C("steel", 4))

    # 6) Near Ground Bar, Near Roof Support & Near Diagonal Rear Stanchion
    _draw_line(cv, nr_bot[0], nr_bot[1], n_bot[0], n_bot[1], C("coolwhite", 4))
    _draw_line(cv, nr_bot[0], nr_bot[1] + 1, n_bot[0], n_bot[1] + 1, C("kuro", 0))
    _draw_line(cv, nr_top[0], nr_top[1], n_top[0], n_top[1], C("coolwhite", 4))
    _draw_line(cv, nr_top[0], nr_top[1] + 1, n_top[0], n_top[1] + 1, C("steel", 2))
    _draw_line(cv, nr_top[0], nr_top[1], nr_bot[0], nr_bot[1], C("coolwhite", 4))
    _draw_line(cv, nr_top[0] + 1, nr_top[1], nr_bot[0] + 1, nr_bot[1], C("kuro", 1))

    # 7) Foreground Gleaming White Tubular Crossbar & Near Goalpost (popping in high contrast!)
    _draw_goal_tube(cv, f_top[0], f_top[1], n_top[0], n_top[1], C("white", 6), C("coolwhite", 5), C("coolwhite", 2), C("kuro", 0))
    for k in (1, 2, 3):
        cx = int(round(f_top[0] + (n_top[0] - f_top[0]) * (k / 4.0)))
        cy = int(round(f_top[1] + (n_top[1] - f_top[1]) * (k / 4.0)))
        cv.set(cx - 1, cy, C("blue", 4 if k % 2 == 1 else 2))

    _draw_goal_tube(cv, n_top[0], n_top[1], n_bot[0], n_bot[1], C("white", 6), C("coolwhite", 5), C("steel", 2), C("kuro", 0))
    # Welded corner elbow & cobalt safety base sleeve
    cv.rect(n_top[0] - 1, n_top[1] - 1, n_top[0], n_top[1] + 1, C("white", 6))
    cv.rect(n_bot[0] - 1, n_bot[1] - 3, n_bot[0], n_bot[1], C("blue", 3))
    cv.vline(n_bot[0] - 1, n_bot[1] - 3, n_bot[1], C("blue", 5))
    cv.vline(n_bot[0] + 1, n_bot[1] - 3, n_bot[1], C("navy", 0))
    cv.hline(n_bot[0] - 2, n_bot[0] + 1, n_bot[1] + 1, C("pavement", 4))
    cv.hline(n_bot[0] - 2, n_bot[0] + 2, n_bot[1] + 2, C("asphalt", 0))

    return cv.img


def build_soccer_goal_l() -> Image.Image:
    return _build_soccer_goal(opens_right=True)


def build_soccer_goal_r() -> Image.Image:
    return _build_soccer_goal(opens_right=False)


# ===========================================================================
# 6. mc-prop-kr-assembly-podium.png (48x32, 3x2, >= 24 unique colors)
# ===========================================================================
def build_assembly_podium() -> Image.Image:
    cv = Canvas(48, 32)

    # Ground contact shadow under podium & flagpole pedestal
    cv.rect(2, 29, 46, 30, C("asphalt", 1))
    cv.hline(3, 44, 30, C("asphalt", 0))

    # --- Left Potted Shrub (x=1..5, y=20..29) ---
    _draw_shrub(cv, 3, 23, 2, 3, salt=19)
    cv.frame(1, 26, 5, 29, C("kuro", 0))
    cv.hline(2, 4, 27, C("coolwhite", 4))
    cv.hline(2, 4, 28, C("pavement", 3))

    # --- Elevated 3-Step Granite Platform ("구령대/조회대", x=5..34, y=9..29) ---
    cv.hline(7, 31, 9, C("blue", 5))
    cv.hline(7, 31, 10, C("navy", 1))
    for rx in (7, 13, 25, 31):
        cv.vline(rx, 9, 12, C("blue", 3))

    # Top granite deck (x=6..33, y=12..20)
    cv.frame(6, 12, 33, 20, C("kuro", 0))
    for y in range(13, 20):
        for x in range(7, 33):
            if y == 13:
                col = C("white", 6)
            elif x >= 31:
                col = C("coolwhite", 1)
            elif (x - 7) % 6 == 0 or y == 16:
                col = C("coolwhite", 2)
            else:
                col = C("coolwhite", 4 if h2(x, y, 73) < 65 else 5)
            cv.set(x, y, col)

    # Right 3/4 side wall of podium deck (x=32..34, y=13..28)
    cv.rect(32, 14, 34, 28, C("pavement", 2))
    cv.vline(34, 13, 29, C("kuro", 0))
    cv.hline(32, 33, 20, C("pavement", 1))
    cv.hline(32, 33, 24, C("pavement", 1))

    # Cheek blocks (x=5..8 and x=30..33, y=18..29)
    for cx0, cx1 in ((5, 8), (30, 33)):
        cv.frame(cx0, 18, cx1, 29, C("kuro", 0))
        cv.hline(cx0 + 1, cx1 - 1, 19, C("white", 5))
        cv.rect(cx0 + 1, 20, cx1 - 1, 28, C("coolwhite", 3 if cx0 == 5 else 2))

    # 3 Sculpted Granite Steps in Front
    cv.hline(9, 29, 20, C("white", 6))
    cv.hline(9, 29, 21, C("coolwhite", 4))
    cv.hline(9, 29, 22, C("pavement", 2))

    cv.hline(9, 29, 23, C("white", 5))
    cv.hline(9, 29, 24, C("coolwhite", 3))
    cv.hline(9, 29, 25, C("pavement", 1))

    cv.hline(7, 31, 26, C("white", 5))
    cv.hline(7, 31, 27, C("coolwhite", 3))
    cv.hline(7, 31, 28, C("pavement", 2))
    cv.hline(5, 34, 29, C("kuro", 0))
    for sx in (14, 19, 24):
        cv.set(sx, 21, C("coolwhite", 2))
        cv.set(sx, 24, C("coolwhite", 2))
        cv.set(sx, 27, C("coolwhite", 2))

    # Cobalt-blue safety handrails on left & right sides
    for hx in (6, 31):
        cv.vline(hx, 10, 22, C("blue", 5))
        cv.vline(hx + 1, 12, 23, C("navy", 1))
        cv.set(hx, 23, C("steel", 4))

    # --- Central Lectern / Microphone Podium on Top Deck (x=16..22, y=5..17) ---
    cv.rect(17, 16, 24, 17, C("coolwhite", 1))
    cv.frame(16, 8, 22, 16, C("kuro", 0))
    cv.hline(17, 21, 7, C("white", 6))
    cv.hline(16, 22, 8, C("coolwhite", 5))
    cv.rect(17, 9, 21, 15, C("navy", 2))
    cv.vline(17, 9, 15, C("steel", 5))
    cv.vline(21, 9, 15, C("navy", 0))
    # Walnut inlay & ceremonial school star crest on lectern front
    cv.rect(18, 10, 20, 14, C("cedar", 2))
    cv.set(19, 11, C("yellow", 4))
    cv.set(19, 12, C("teal", 4))
    # Twin gooseneck microphones silhouetted clearly above rear handrail
    cv.set(17, 6, C("steel", 5))
    cv.set(18, 5, C("kuro", 0))
    cv.set(21, 6, C("steel", 5))
    cv.set(20, 5, C("kuro", 0))

    # --- Right Shrub & Tall Silver Flagpole Flying Taegeukgi (x=34..47, y=1..29) ---
    _draw_shrub(cv, 36, 23, 2, 3, salt=41)
    cv.frame(34, 26, 37, 29, C("kuro", 0))
    cv.hline(35, 36, 27, C("coolwhite", 3))
    cv.hline(35, 36, 28, C("pavement", 2))

    # Stepped granite flagpole pedestal (x=38..43, y=23..29)
    cv.frame(38, 25, 43, 29, C("kuro", 0))
    cv.hline(39, 42, 26, C("white", 5))
    cv.rect(39, 27, 42, 28, C("coolwhite", 3))
    cv.frame(39, 23, 42, 25, C("kuro", 1))
    cv.hline(40, 41, 24, C("coolwhite", 4))

    # Tall silver stainless flagpole mast (x=40..41, y=1..23)
    cv.vline(40, 2, 23, C("white", 6))
    cv.vline(41, 2, 23, C("steel", 3))
    cv.set(42, 18, C("steel", 4))
    cv.set(42, 19, C("kuro", 1))
    cv.set(40, 1, C("yellow", 4))
    cv.set(41, 1, C("steel", 5))

    # Crisp Miniature Taegeukgi Flag fluttering right (x=42..47, y=2..7)
    cv.rect(42, 2, 46, 6, C("white", 6))
    cv.rect(45, 3, 47, 7, C("coolwhite", 5))
    cv.vline(47, 3, 7, C("coolwhite", 2))
    cv.set(44, 4, C("red", 4))
    cv.set(45, 4, C("red", 3))
    cv.set(44, 5, C("blue", 3))
    cv.set(45, 5, C("blue", 2))
    cv.set(42, 3, C("kuro", 1))
    cv.set(46, 3, C("kuro", 1))
    cv.set(42, 6, C("kuro", 1))
    cv.set(46, 6, C("kuro", 1))

    return cv.img


# ===========================================================================
# 7. mc-prop-kr-horizontal-bars.png (48x32, 3x2, >= 18 unique colors)
# ===========================================================================
def build_horizontal_bars() -> Image.Image:
    cv = Canvas(48, 32)

    # 2px Ground Contact Shadows underneath the 3 bars & 4 footings (y=28..29)
    cv.rect(4, 28, 44, 29, C("asphalt", 2))
    cv.hline(6, 42, 28, C("asphalt", 1))
    for fx in (6, 18, 30, 42):
        cv.rect(fx - 3, 28, fx + 4, 29, C("asphalt", 0))
        cv.hline(fx - 2, fx + 3, 30, C("asphalt", 2))

    post_specs = (
        (6, 4),    # Post 1: supports High bar (y=5)
        (18, 4),   # Post 2: supports High (y=5) & Medium (y=9)
        (30, 8),   # Post 3: supports Medium (y=9) & Low (y=13)
        (42, 12),  # Post 4: supports Low bar (y=13)
    )
    for px, _top_y in post_specs:
        cv.frame(px - 2, 26, px + 3, 29, C("kuro", 0))
        cv.hline(px - 1, px + 2, 26, C("white", 5))
        cv.hline(px - 1, px + 2, 27, C("coolwhite", 3))
        cv.set(px + 2, 27, C("pavement", 3))
        cv.hline(px - 1, px + 2, 28, C("pavement", 2))
        cv.hline(px - 1, px + 2, 25, C("steel", 4))
        cv.set(px - 1, 25, C("steel", 5))
        cv.set(px + 2, 25, C("steel", 2))

    # 4 Cobalt-Blue Steel Upright Posts
    for idx, (px, top_y) in enumerate(post_specs):
        cv.hline(px, px + 1, top_y - 1, C("kuro", 0))
        cv.set(px, top_y, C("white", 6))
        cv.set(px + 1, top_y, C("blue", 4))
        for y in range(top_y + 1, 25):
            cv.set(px - 1, y, C("kuro", 1))
            cv.set(px, y, C("blue", 4 if y % 5 != 0 else 5))
            cv.set(px + 1, y, C("blue", 2))
            cv.set(px + 2, y, C("navy", 0))
        # Sleek 1px safety certification band at y=19
        cv.set(px, 19, C("yellow", 4))
        cv.set(px + 1, 19, C("teal", 4) if idx % 2 == 0 else C("red", 3))

    # 3 Silver Stainless Horizontal Bars at Stepped Heights (high y=5, medium y=9, low y=13)
    bars = (
        (7, 17, 5),
        (19, 29, 9),
        (31, 41, 13),
    )
    for bx0, bx1, by in bars:
        for bx in range(bx0, bx1 + 1):
            is_sheen = (bx - bx0) in (3, 4, 5)
            cv.set(bx, by, C("white", 6) if is_sheen else C("coolwhite", 5))
            cv.set(bx, by + 1, C("steel", 3) if bx not in (bx0, bx1) else C("kuro", 1))

    # Sleek stainless collar rings on upright posts
    for cx, cy in ((6, 5), (18, 5), (18, 9), (30, 9), (30, 13), (42, 13)):
        cv.set(cx, cy, C("white", 6))
        cv.set(cx + 1, cy, C("steel", 4))
        cv.set(cx, cy + 1, C("steel", 3))
        cv.set(cx + 1, cy + 1, C("kuro", 0))

    return cv.img


# ===========================================================================
# Main Runner & Optional 4x Nearest-Neighbor QA Contact Sheet
# ===========================================================================
SPECS: tuple[tuple[str, int, Callable[[], Image.Image]], ...] = (
    ("mc-bld-kr-drivingschool.png", 34, build_drivingschool),
    ("mc-prop-kr-school-gate.png", 22, build_school_gate),
    ("mc-prop-kr-school-wall.png", 20, build_school_wall),
    ("mc-prop-kr-soccer-goal-l.png", 18, build_soccer_goal_l),
    ("mc-prop-kr-soccer-goal-r.png", 18, build_soccer_goal_r),
    ("mc-prop-kr-assembly-podium.png", 24, build_assembly_podium),
    ("mc-prop-kr-horizontal-bars.png", 18, build_horizontal_bars),
)


def render_qa_sheet(out_path: Path) -> None:
    """Render a crisp 4x nearest-neighbor QA contact sheet over a 16px-grid backdrop."""
    scale = 4
    sheet_w = 1040
    sheet_h = 772
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (24, 28, 40, 255))
    draw = ImageDraw.Draw(sheet)

    positions = [
        ("mc-bld-kr-drivingschool.png", 24, 36),
        ("mc-prop-kr-school-gate.png", 448, 36),
        ("mc-prop-kr-school-wall.png", 744, 36),
        ("mc-prop-kr-assembly-podium.png", 448, 220),
        ("mc-prop-kr-horizontal-bars.png", 680, 220),
        ("mc-prop-kr-soccer-goal-l.png", 448, 404),
        ("mc-prop-kr-soccer-goal-r.png", 680, 404),
    ]

    for fname, x0, y0 in positions:
        im = Image.open(OUT_DIR / fname).convert("RGBA")
        sw, sh = im.width * scale, im.height * scale
        draw.text((x0, y0 - 18), f"{fname} ({im.width}x{im.height})", fill=(220, 230, 245, 255))

        bg = Image.new("RGBA", (sw, sh), (56, 64, 78, 255))
        bpx = bg.load()
        for py in range(sh):
            for px in range(sw):
                c_even = ((px // 16) + (py // 16)) % 2 == 0
                base = (68, 76, 92, 255) if c_even else (52, 60, 74, 255)
                if px % (16 * scale) == 0 or py % (16 * scale) == 0:
                    base = (88, 98, 118, 255)
                bpx[px, py] = base
        scaled = im.resize((sw, sh), Image.Resampling.NEAREST)
        bg.alpha_composite(scaled)
        sheet.paste(bg, (x0, y0))
        draw.rectangle([x0 - 1, y0 - 1, x0 + sw, y0 + sh], outline=(130, 150, 180, 255), width=1)

    # Preview seamless school perimeter (wall + gate + wall) + soccer pitch test at 3x!
    gate_im = Image.open(OUT_DIR / "mc-prop-kr-school-gate.png").convert("RGBA")
    wall_im = Image.open(OUT_DIR / "mc-prop-kr-school-wall.png").convert("RGBA")
    combo_w = wall_im.width * 2 + gate_im.width
    combo = Image.new("RGBA", (combo_w, 32), (176, 166, 146, 255))
    combo.alpha_composite(wall_im, (0, 0))
    combo.alpha_composite(gate_im, (32, 0))
    combo.alpha_composite(wall_im, (96, 0))
    combo_3x = combo.resize((combo_w * 3, 32 * 3), Image.Resampling.NEAREST)
    draw.text((24, 462), "Seamless Campus Perimeter (wall + gate + wall over sandy yard, 3x):", fill=(220, 230, 245, 255))
    sheet.paste(combo_3x, (24, 482))
    draw.rectangle([23, 481, 24 + combo_w * 3, 482 + 96], outline=(130, 150, 180, 255), width=1)

    # Soccer pitch L vs R facing preview over sandy schoolyard
    goal_l = Image.open(OUT_DIR / "mc-prop-kr-soccer-goal-l.png").convert("RGBA")
    goal_r = Image.open(OUT_DIR / "mc-prop-kr-soccer-goal-r.png").convert("RGBA")
    pitch = Image.new("RGBA", (128, 48), (176, 166, 146, 255))
    pdraw = ImageDraw.Draw(pitch)
    pdraw.rectangle([24, 4, 103, 43], outline=(230, 232, 235, 255), width=1)
    pdraw.line([64, 4, 64, 43], fill=(230, 232, 235, 255), width=1)
    pitch.alpha_composite(goal_l, (0, 0))
    pitch.alpha_composite(goal_r, (96, 0))
    pitch_3x = pitch.resize((128 * 3, 48 * 3), Image.Resampling.NEAREST)
    draw.text((24, 586), "Schoolyard Pitch Test (goal-l facing +x, goal-r facing -x, 3x):", fill=(220, 230, 245, 255))
    sheet.paste(pitch_3x, (24, 604))
    draw.rectangle([23, 603, 24 + 384, 604 + 144], outline=(130, 150, 180, 255), width=1)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, format="PNG")
    print(f"[QA] Wrote 4x contact sheet -> {out_path} ({sheet_w}x{sheet_h})")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--qa", type=Path, default=None, help="Optional path for 4x QA PNG sheet")
    args = parser.parse_args()

    for filename, min_colors, builder in SPECS:
        im = builder()
        rep = save_and_verify(im, filename)
        assert rep.unique_colors >= min_colors, (
            f"{filename} has {rep.unique_colors} unique colors, expected >= {min_colors}"
        )

    if args.qa is not None:
        render_qa_sheet(args.qa)


if __name__ == "__main__":
    main()
