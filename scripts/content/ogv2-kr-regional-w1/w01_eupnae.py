#!/usr/bin/env python3
"""Worker W01: Provincial Korean Town (읍내 · 중소도시) 12 Cool-Palette Sprites.

Generates 7 low/mid-rise provincial town buildings, 1 intercity bus, 3 market/agri props,
and 1 low-contrast cool cement sidewalk pattern:
  1. mc-bld-kr-nonghyup.png          (96x112, 6x7, door_dx=2, door_w=2) - 한솔농협
  2. mc-bld-kr-seedshop.png          (64x80,  4x5, door_dx=1, door_w=2) - 종묘농약
  3. mc-bld-kr-dabang.png            (64x96,  4x6, door_dx=1, door_w=2) - 청솔다방
  4. mc-bld-kr-gukbap.png            (64x80,  4x5, door_dx=1, door_w=2) - 장터국밥
  5. mc-bld-kr-yeogwan.png           (80x112, 5x7, door_dx=2, door_w=1) - 대성여관
  6. mc-bld-kr-guncheong.png         (112x128,7x8, door_dx=2, door_w=3) - 버들군청
  7. mc-bld-kr-barber.png            (64x80,  4x5, door_dx=1, door_w=2) - 현대이발
  8. mc-prop-kr-intercity-bus-r.png  (96x32,  6x2, bus-side)
  9. mc-prop-kr-oiljang-tent-a.png   (48x32,  3x2)
 10. mc-prop-kr-oiljang-tent-b.png   (48x32,  3x2)
 11. mc-prop-kr-fertilizer-pallet.png(32x32,  2x2)
 12. mc-prop-kr-pave-eupnae.png      (32x32,  2x2, terrain low-contrast)
"""
from __future__ import annotations

from PIL import Image

from common import (
    PB,
    Canvas,
    draw_ac_unit,
    draw_cool_window,
    draw_hangul_sign,
    draw_roof_slab,
    draw_water_tank_blue,
    h2,
    save_and_verify,
)


def draw_double_glass_door(cv: Canvas, x0: int, y0: int, x1: int, y1: int, trim_ramp: str = "steel") -> None:
    cv.frame(x0, y0, x1, y1, PB.c("kuro", 0))
    cv.frame(x0 + 1, y0 + 1, x1 - 1, y1, PB.c(trim_ramp, 4))
    cv.hline(x0 + 1, x1 - 1, y0 + 1, PB.c("white", 6))
    mid = (x0 + x1) // 2
    for y in range(y0 + 2, y1):
        for x in range(x0 + 2, x1 - 1):
            if x in (mid, mid + 1):
                col = PB.c(trim_ramp, 3)
            elif (x + y) % 7 in (0, 1) and y < y1 - 4:
                col = PB.c("glass", 6)
            elif y < y0 + 7:
                col = PB.c("coolwhite", 4)
            else:
                col = PB.c("glass", 3)
            cv.set(x, y, col)
    cv.vline(mid - 2, y0 + 9, y0 + 14, PB.c("white", 6))
    cv.vline(mid + 3, y0 + 9, y0 + 14, PB.c("white", 6))


def build_nonghyup() -> Image.Image:
    """96x112 (6x7, door_dx=2, door_w=2 -> x=32..63) 한솔농협 하나로마트."""
    cv = Canvas(96, 112)
    sh = draw_roof_slab(cv, PB, 2, 2, 91, 28, slab_ramp="midori", slab_idx=2, parapet_ramp="coolwhite")
    draw_ac_unit(cv, PB, 8, 7, sh)
    draw_ac_unit(cv, PB, 26, 7, sh)
    draw_water_tank_blue(cv, PB, 70, 5, sh)

    # Cool silver-granite facade y=29..109
    cv.rect(2, 29, 91, 109, PB.c("coolwhite", 3))
    for y in range(30, 108):
        for x in range(3, 90):
            if (y - 30) % 6 == 5:
                cv.set(x, y, PB.c("coolwhite", 2))
            elif (x - 3) % 12 == 0:
                cv.set(x, y, PB.c("coolwhite", 2))
            elif h2(x, y, 5) < 18:
                cv.set(x, y, PB.c("coolwhite", 4))
    cv.vline(2, 29, 110, PB.c("kuro", 0))
    cv.vline(91, 29, 110, PB.c("kuro", 0))
    cv.vline(3, 29, 109, PB.c("white", 6))
    cv.vline(90, 29, 109, PB.c("steel", 3))

    # 2F banking hall windows (y=34..54)
    for wx in (8, 30, 52, 72):
        draw_cool_window(cv, PB, wx, 34, wx + 15, 53, lit_teal=True)
    cv.hline(3, 90, 57, PB.c("steel", 4))

    # Bold deep-emerald & teal fascia sign (y=59..75) -> 한솔농협
    draw_hangul_sign(cv, PB, 5, 59, 88, 75, "한솔농협", "teal", bg_idx=1, trim_col=PB.c("green", 3))
    # Green emblem badge on left of sign
    cv.rect(8, 63, 14, 71, PB.c("green", 3))
    cv.rect(10, 65, 12, 69, PB.c("white", 6))

    # 1F Left fresh produce cooler window (x=6..28, y=79..105)
    cv.frame(6, 79, 28, 105, PB.c("kuro", 1))
    cv.rect(7, 80, 27, 104, PB.c("glass", 3))
    cv.rect(9, 92, 25, 103, PB.c("coolwhite", 4))
    cv.rect(10, 88, 16, 92, PB.c("green", 3))
    cv.rect(18, 88, 24, 92, PB.c("blue", 4))

    # 1F Center Automatic Sliding Doors strictly at dx=2..3 (x=32..63, y=79..109)
    draw_double_glass_door(cv, 32, 79, 63, 109, "teal")

    # 1F Right Blue 365 ATM Booth (x=67..88, y=79..105)
    cv.frame(67, 79, 88, 105, PB.c("navy", 0))
    cv.rect(68, 80, 87, 85, PB.c("blue", 2))
    cv.hline(70, 85, 82, PB.c("white", 6))
    cv.rect(68, 86, 87, 104, PB.c("coolwhite", 4))
    for ax in (70, 79):
        cv.frame(ax, 88, ax + 6, 103, PB.c("steel", 2))
        cv.rect(ax + 1, 90, ax + 5, 94, PB.c("blue", 4))
        cv.rect(ax + 1, 96, ax + 5, 101, PB.c("steel", 4))

    # Granite plinth & step
    cv.rect(2, 108, 91, 110, PB.c("steel", 2))
    cv.rect(32, 109, 63, 111, PB.c("coolwhite", 3))
    cv.hline(2, 91, 111, PB.c("kuro", 1))
    return cv.img


def build_seedshop() -> Image.Image:
    """64x80 (4x5, door_dx=1, door_w=2 -> x=16..47) 풍년 종묘농약."""
    cv = Canvas(64, 80)
    sh = draw_roof_slab(cv, PB, 2, 2, 59, 22, slab_ramp="kawara", slab_idx=3, parapet_ramp="steel")
    draw_ac_unit(cv, PB, 7, 5, sh)
    # Rooftop seedling tray rack
    cv.rect(32, 6, 52, 16, sh)
    cv.frame(30, 5, 51, 15, PB.c("steel", 2))
    cv.rect(32, 7, 49, 13, PB.c("teal", 3))
    for rx in range(34, 49, 4):
        cv.vline(rx, 7, 13, PB.c("green", 3))

    # Cool slate-cement facade y=23..77
    cv.rect(2, 23, 59, 77, PB.c("steel", 5))
    for y in range(24, 76, 5):
        cv.hline(3, 58, y, PB.c("steel", 4))
    cv.vline(2, 23, 78, PB.c("kuro", 0))
    cv.vline(59, 23, 78, PB.c("kuro", 0))
    cv.vline(3, 23, 77, PB.c("coolwhite", 5))

    # Sign (y=26..42) -> 종묘농약
    draw_hangul_sign(cv, PB, 4, 26, 57, 42, "종묘농약", "midori", bg_idx=1, trim_col=PB.c("teal", 4))

    # Striped teal/white awning (y=43..48)
    for x in range(3, 59):
        col = PB.c("teal", 2) if ((x - 3) // 4) % 2 == 0 else PB.c("coolwhite", 5)
        cv.vline(x, 43, 47, col)
    cv.hline(3, 58, 48, PB.c("kuro", 1))

    # Left & Right stacked blue fertilizer/seed bags outside + center door dx=1..2 (x=16..47)
    cv.rect(5, 54, 14, 75, PB.c("steel", 2))
    for sy, cr in ((56, "blue"), (62, "teal"), (68, "coolwhite")):
        cv.rect(6, sy, 13, sy + 4, PB.c(cr, 4))
        cv.hline(6, 13, sy + 4, PB.c(cr, 2))
    draw_double_glass_door(cv, 17, 50, 45, 77, "steel")
    # Right seedling trays
    cv.rect(47, 56, 56, 75, PB.c("steel", 2))
    cv.rect(48, 58, 55, 64, PB.c("teal", 3))
    cv.rect(48, 67, 55, 73, PB.c("blue", 3))

    cv.rect(2, 77, 59, 79, PB.c("kawara", 2))
    cv.rect(17, 77, 45, 79, PB.c("coolwhite", 3))
    return cv.img


def build_dabang() -> Image.Image:
    """64x96 (4x6, door_dx=1, door_w=2 -> x=16..47) 읍내 2층 청솔다방."""
    cv = Canvas(64, 96)
    sh = draw_roof_slab(cv, PB, 2, 2, 59, 23, slab_ramp="ibushi", slab_idx=2, parapet_ramp="coolwhite")
    draw_water_tank_blue(cv, PB, 8, 4, sh)
    draw_ac_unit(cv, PB, 36, 7, sh)

    # Cool burgundy-aged brick & silver trim facade (using dark cool brick[0..2] + coolwhite quoins so bias stays negative!)
    cv.rect(2, 24, 59, 93, PB.c("kawara", 4))
    for y in range(25, 92):
        for x in range(5, 57):
            if (y - 25) % 4 == 3:
                cv.set(x, y, PB.c("kawara", 2))
            elif ((x + (y // 4) * 3) % 7 == 0):
                cv.set(x, y, PB.c("kawara", 3))
            elif h2(x, y, 17) < 20:
                cv.set(x, y, PB.c("brick", 1))
    # Silver granite corner quoins
    cv.rect(3, 24, 5, 92, PB.c("coolwhite", 4))
    cv.rect(56, 24, 58, 92, PB.c("coolwhite", 3))
    cv.vline(2, 24, 94, PB.c("kuro", 0))
    cv.vline(59, 24, 94, PB.c("kuro", 0))

    # 2F Arched Tea-Room Windows (y=28..47)
    for wx in (9, 34):
        draw_cool_window(cv, PB, wx, 28, wx + 18, 46, lit_teal=False)
        # Cyan/blue retro curtain valance inside 2F dabang window
        cv.hline(wx + 2, wx + 16, 30, PB.c("teal", 4))
        cv.hline(wx + 2, wx + 16, 31, PB.c("blue", 4))

    # Fascia sign (y=50..66) -> 청솔다방
    draw_hangul_sign(cv, PB, 4, 50, 57, 66, "청솔다방", "navy", bg_idx=1, trim_col=PB.c("coolwhite", 4))

    # 1F Entrance dx=1..2 (x=18..45) + Left retro menu case + Right upstairs stairwell window
    cv.frame(7, 71, 15, 88, PB.c("steel", 2))
    cv.rect(8, 72, 14, 87, PB.c("coolwhite", 5))
    cv.hline(9, 13, 75, PB.c("navy", 2))
    cv.hline(9, 13, 79, PB.c("blue", 3))
    cv.hline(9, 13, 83, PB.c("teal", 2))

    draw_double_glass_door(cv, 18, 69, 44, 93, "steel")
    cv.frame(47, 71, 55, 88, PB.c("steel", 2))
    cv.rect(48, 72, 54, 87, PB.c("glass", 3))

    cv.rect(2, 93, 59, 95, PB.c("kawara", 1))
    cv.rect(18, 93, 44, 95, PB.c("coolwhite", 3))
    return cv.img


def build_gukbap() -> Image.Image:
    """64x80 (4x5, door_dx=1, door_w=2 -> x=16..47) 터미널 장터국밥."""
    cv = Canvas(64, 80)
    # Pitched blue-slate kawara roof (3/4 top slope y=2..23)
    cv.rect(60, 6, 62, 78, PB.c("kuro", 1))
    cv.frame(1, 2, 60, 23, PB.c("kuro", 0))
    for y in range(3, 22):
        for x in range(2, 59):
            if y == 3:
                col = PB.c("kawara", 6)
            elif (x - 2) % 5 == 0:
                col = PB.c("kawara", 2)
            elif (y - 3) % 5 == 4:
                col = PB.c("kawara", 1)
            else:
                col = PB.c("kawara", 3 if y < 14 else 4)
            cv.set(x, y, col)
    # Stainless exhaust hood duct on roof
    cv.rect(44, 4, 53, 15, PB.c("steel", 4))
    cv.vline(45, 4, 15, PB.c("white", 6))
    cv.hline(43, 54, 4, PB.c("steel", 5))

    # Clean white-tile lower wall y=24..77
    cv.rect(2, 24, 59, 77, PB.c("coolwhite", 4))
    for y in range(25, 76, 4):
        cv.hline(3, 58, y, PB.c("coolwhite", 3))
    cv.vline(2, 24, 78, PB.c("kuro", 0))
    cv.vline(59, 24, 78, PB.c("kuro", 0))

    # Sign (y=26..42) -> 장터국밥 (deep charcoal-navy sign with white letters)
    draw_hangul_sign(cv, PB, 4, 26, 57, 42, "장터국밥", "kuro", bg_idx=1, trim_col=PB.c("blue", 4))

    # Sliding door dx=1..2 (x=17..43) + Left stainless cauldron window (x=5..15) + Right drink fridge (x=45..56)
    cv.frame(5, 47, 15, 72, PB.c("kuro", 1))
    cv.rect(6, 48, 14, 71, PB.c("glass", 4))
    # Stainless soup cauldron & steam wisps
    cv.rect(7, 62, 13, 70, PB.c("steel", 4))
    cv.hline(7, 13, 62, PB.c("white", 6))
    cv.set(9, 57, PB.c("white", 6))
    cv.set(11, 55, PB.c("coolwhite", 5))

    draw_double_glass_door(cv, 17, 46, 43, 77, "steel")

    cv.frame(45, 47, 56, 72, PB.c("kuro", 1))
    cv.rect(46, 48, 55, 71, PB.c("glass", 3))
    cv.rect(47, 52, 54, 69, PB.c("coolwhite", 5))
    cv.hline(48, 53, 56, PB.c("teal", 3))
    cv.hline(48, 53, 61, PB.c("blue", 3))

    cv.rect(2, 77, 59, 79, PB.c("steel", 2))
    cv.rect(17, 77, 43, 79, PB.c("coolwhite", 3))
    return cv.img


def build_yeogwan() -> Image.Image:
    """80x112 (5x7, door_dx=2, door_w=1 -> x=32..47) 역전 3층 대성여관."""
    cv = Canvas(80, 112)
    sh = draw_roof_slab(cv, PB, 2, 2, 75, 27, slab_ramp="kawara", slab_idx=3, parapet_ramp="tile")
    draw_water_tank_blue(cv, PB, 9, 4, sh)
    draw_ac_unit(cv, PB, 50, 8, sh)

    # Cool sky-tile mosaic facade y=28..109
    cv.rect(2, 28, 75, 109, PB.c("tile", 5))
    for y in range(29, 108):
        for x in range(3, 74):
            if (y - 29) % 5 == 4 or (x - 3) % 6 == 5:
                cv.set(x, y, PB.c("tile", 4))
            elif h2(x, y, 31) < 22:
                cv.set(x, y, PB.c("coolwhite", 4))
    cv.vline(2, 28, 110, PB.c("kuro", 0))
    cv.vline(75, 28, 110, PB.c("kuro", 0))
    cv.vline(3, 28, 109, PB.c("coolwhite", 5))

    # 3F & 2F Guestroom windows
    for wy in (32, 50):
        for wx in (8, 30, 52):
            draw_cool_window(cv, PB, wx, wy, wx + 15, wy + 12)
        cv.hline(3, 74, wy + 15, PB.c("coolwhite", 4))

    # Vertical projecting side sign (x=72..78, y=32..62)
    cv.frame(72, 32, 78, 62, PB.c("navy", 0))
    cv.rect(73, 33, 77, 61, PB.c("blue", 3))
    cv.rect(74, 37, 76, 44, PB.c("white", 6))
    cv.rect(74, 49, 76, 56, PB.c("white", 6))

    # Fascia sign (y=67..83) -> 대성여관
    draw_hangul_sign(cv, PB, 5, 67, 72, 83, "대성여관", "blue", bg_idx=1, trim_col=PB.c("coolwhite", 5))

    # 1F Center Entrance at dx=2 (x=32..47, y=86..109) + Frosted side windows
    for wx in (8, 52):
        draw_cool_window(cv, PB, wx, 87, wx + 16, 103, lit_teal=True)
    draw_double_glass_door(cv, 32, 86, 47, 109, "blue")

    cv.rect(2, 109, 75, 111, PB.c("tile", 2))
    cv.rect(32, 109, 47, 111, PB.c("coolwhite", 4))
    return cv.img


def build_guncheong() -> Image.Image:
    """112x128 (7x8, door_dx=2, door_w=3 -> x=32..79) 버들군청 청사."""
    cv = Canvas(112, 128)
    sh = draw_roof_slab(cv, PB, 2, 2, 107, 30, slab_ramp="kawara", slab_idx=4, parapet_ramp="coolwhite")
    draw_ac_unit(cv, PB, 10, 7, sh)
    draw_ac_unit(cv, PB, 82, 7, sh)
    # Solar PV rack on county hall roof
    cv.rect(34, 6, 74, 18, PB.c("navy", 1))
    cv.frame(33, 5, 75, 19, PB.c("steel", 5))
    for sx in range(41, 74, 8):
        cv.vline(sx, 6, 18, PB.c("steel", 4))
    cv.hline(34, 74, 12, PB.c("blue", 3))

    # Rooftop Taegeukgi & county flags at front parapet (y=18..29)
    for fx, fcol in ((46, PB.c("white", 6)), (56, PB.c("blue", 4)), (64, PB.c("teal", 4))):
        cv.vline(fx, 16, 28, PB.c("steel", 6))
        cv.rect(fx + 1, 17, fx + 6, 21, fcol)
    cv.set(49, 19, PB.c("red", 3))
    cv.set(49, 20, PB.c("blue", 3))

    # Silver Pocheon-granite colonnade facade y=31..125
    cv.rect(2, 31, 107, 125, PB.c("coolwhite", 4))
    for px in (3, 25, 49, 60, 84, 104):
        cv.rect(px, 32, px + 2, 124, PB.c("coolwhite", 5))
        cv.vline(px + 3, 32, 124, PB.c("steel", 3))
    cv.vline(2, 31, 126, PB.c("kuro", 0))
    cv.vline(107, 31, 126, PB.c("kuro", 0))

    # 3F & 2F Office windows
    for wy in (35, 56):
        for wx in (8, 30, 65, 87):
            draw_cool_window(cv, PB, wx, wy, wx + 15, wy + 15)
        draw_cool_window(cv, PB, 50, wy, 59, wy + 15)
        cv.hline(3, 106, wy + 17, PB.c("steel", 4))

    # Civic Canopy & Bold Sign (y=77..94) -> 버들군청
    draw_hangul_sign(cv, PB, 16, 77, 93, 93, "버들군청", "navy", bg_idx=2, trim_col=PB.c("coolwhite", 5))

    # 1F Grand Civic Entrance at dx=2..4 (x=32..79, y=96..125) + Notice Windows
    draw_cool_window(cv, PB, 8, 98, 24, 118, lit_teal=True)
    draw_cool_window(cv, PB, 85, 98, 101, 118, lit_teal=True)
    draw_double_glass_door(cv, 34, 96, 75, 125, "steel")

    cv.rect(2, 125, 107, 127, PB.c("steel", 3))
    cv.rect(32, 125, 79, 127, PB.c("coolwhite", 5))
    return cv.img


def build_barber() -> Image.Image:
    """64x80 (4x5, door_dx=1, door_w=2 -> x=16..47) 읍내 현대이발."""
    cv = Canvas(64, 80)
    sh = draw_roof_slab(cv, PB, 2, 2, 59, 22, slab_ramp="tile", slab_idx=3, parapet_ramp="coolwhite")
    draw_ac_unit(cv, PB, 38, 6, sh)

    cv.rect(2, 23, 59, 77, PB.c("coolwhite", 5))
    for y in range(24, 76, 4):
        cv.hline(3, 58, y, PB.c("tile", 6))
    cv.vline(2, 23, 78, PB.c("kuro", 0))
    cv.vline(59, 23, 78, PB.c("kuro", 0))

    draw_hangul_sign(cv, PB, 4, 26, 57, 42, "현대이발", "blue", bg_idx=2, trim_col=PB.c("white", 6))

    # Iconic Korean Twin Spinning Barber Poles (red/white/blue stripes) on left & right!
    for bx in (7, 51):
        cv.frame(bx, 48, bx + 5, 73, PB.c("steel", 2))
        cv.hline(bx + 1, bx + 4, 47, PB.c("white", 6))
        for y in range(50, 72):
            m = (y + bx) % 6
            col = PB.c("red", 4) if m in (0, 1) else (PB.c("white", 6) if m in (2, 3) else PB.c("blue", 3))
            cv.hline(bx + 1, bx + 4, y, col)

    draw_double_glass_door(cv, 17, 46, 46, 77, "blue")
    cv.rect(2, 77, 59, 79, PB.c("tile", 2))
    cv.rect(17, 77, 46, 79, PB.c("coolwhite", 4))
    return cv.img


def build_intercity_bus() -> Image.Image:
    """96x32 (6x2, bus-side) Korean silver & royal-blue/crimson intercity coach bus facing right."""
    cv = Canvas(96, 32)
    # Opaque drop shadow
    cv.rect(5, 27, 92, 30, PB.c("kuro", 1))
    # Main coach body (x=3..91, y=3..26)
    cv.rect(4, 4, 90, 25, PB.c("coolwhite", 4))
    cv.frame(3, 3, 91, 26, PB.c("kuro", 0))
    # 3/4 Roof top (y=4..10 = 7px -> ~30% depth) with twin rooftop HVAC pods
    cv.rect(4, 4, 89, 10, PB.c("coolwhite", 5))
    cv.hline(5, 88, 4, PB.c("white", 6))
    for rx in (20, 52):
        cv.frame(rx, 5, rx + 18, 9, PB.c("steel", 3))
        cv.rect(rx + 1, 6, rx + 17, 8, PB.c("white", 6))
    # Panoramic dark tinted passenger windows (y=11..17)
    cv.rect(5, 11, 89, 17, PB.c("kuro", 1))
    for wx in range(7, 78, 12):
        cv.rect(wx, 12, wx + 9, 16, PB.c("glass", 2))
        cv.set(wx + 2, 12, PB.c("glass", 5))
        cv.set(wx + 1, 13, PB.c("glass", 5))
    # Front windshield & LED destination sign on right (x=81..90)
    cv.rect(81, 11, 90, 18, PB.c("glass", 3))
    cv.hline(82, 89, 11, PB.c("blue", 4))
    # Express coach royal-blue & burgundy stripe livery (y=18..22)
    cv.hline(4, 90, 18, PB.c("blue", 3))
    cv.hline(4, 90, 19, PB.c("navy", 2))
    cv.hline(4, 78, 20, PB.c("aka", 3))
    # Luggage bay doors & lower skirt
    for lx in (32, 46, 60):
        cv.frame(lx, 21, lx + 12, 25, PB.c("steel", 3))
    # headlights & taillights
    cv.rect(89, 21, 91, 23, PB.c("white", 6))
    cv.rect(3, 20, 4, 23, PB.c("red", 4))
    # Wheels (front x=74..81, rear x=18..25)
    for cx in (21, 77):
        for dy in range(-4, 5):
            for dx in range(-4, 5):
                if dx * dx + dy * dy <= 16:
                    cv.set(cx + dx, 25 + dy, PB.c("kuro", 0))
                if dx * dx + dy * dy <= 5:
                    cv.set(cx + dx, 25 + dy, PB.c("steel", 5))
    return cv.img


def build_oiljang_tent_a() -> Image.Image:
    """48x32 (3x2) Provincial 5-day market blue/white canopy vegetable stall."""
    cv = Canvas(48, 32)
    cv.rect(4, 27, 45, 30, PB.c("kuro", 1))
    # Steel legs
    for lx in (5, 42):
        cv.vline(lx, 12, 28, PB.c("steel", 3))
    # Pitched 3/4 blue-and-white striped tent canopy (y=2..14)
    cv.frame(2, 3, 45, 14, PB.c("navy", 0))
    for x in range(3, 45):
        stripe = ((x - 3) // 5) % 2 == 0
        for y in range(4, 14):
            cv.set(x, y, PB.c("blue", 4 if y < 9 else 3) if stripe else PB.c("coolwhite", 5 if y < 9 else 3))
    # Scalloped valance
    for x in range(3, 45):
        if x % 4 != 0:
            cv.set(x, 15, PB.c("blue", 2) if ((x - 3) // 5) % 2 == 0 else PB.c("coolwhite", 4))
    # Display table & fresh cabbages/radishes in blue tubs (y=18..28)
    cv.frame(6, 18, 41, 27, PB.c("steel", 2))
    cv.rect(7, 19, 40, 25, PB.c("blue", 2))
    for bx, col in ((9, "green"), (18, "coolwhite"), (27, "teal"), (35, "midori")):
        cv.rect(bx, 16, bx + 6, 22, PB.c(col, 4))
        cv.hline(bx + 1, bx + 5, 16, PB.c("white", 6) if col == "coolwhite" else PB.c(col, 5))
    return cv.img


def build_oiljang_tent_b() -> Image.Image:
    """48x32 (3x2) Provincial market teal umbrella & stainless sundries/seafood table."""
    cv = Canvas(48, 32)
    cv.rect(5, 27, 44, 30, PB.c("kuro", 1))
    # Octagonal parasol canopy on left-center (x=3..33, y=2..15)
    for y in range(2, 15):
        half = min(15, 5 + (y - 2) * 2)
        for dx in range(-half, half + 1):
            px = 18 + dx
            seg = ((dx + 16) // 6) % 2 == 0
            col = PB.c("teal", 4 if y < 9 else 2) if seg else PB.c("navy", 4 if y < 9 else 2)
            cv.set(px, y, col)
    cv.vline(18, 15, 26, PB.c("steel", 4))
    # Stainless table & blue iceboxes (x=8..43, y=18..28)
    cv.frame(8, 18, 43, 27, PB.c("steel", 1))
    cv.rect(9, 19, 42, 23, PB.c("steel", 5))
    cv.hline(9, 42, 19, PB.c("white", 6))
    cv.frame(33, 13, 43, 19, PB.c("blue", 1))
    cv.rect(34, 14, 42, 18, PB.c("coolwhite", 5))
    cv.hline(34, 42, 16, PB.c("blue", 4))
    return cv.img


def build_fertilizer_pallet() -> Image.Image:
    """32x32 (2x2) Stacked blue & white agricultural fertilizer sacks on plastic pallet."""
    cv = Canvas(32, 32)
    cv.rect(4, 26, 29, 29, PB.c("kuro", 1))
    # Heavy-duty blue HDPE pallet base (y=23..27)
    cv.frame(3, 23, 28, 27, PB.c("navy", 0))
    cv.rect(4, 24, 27, 26, PB.c("blue", 2))
    for hx in (7, 15, 23):
        cv.rect(hx, 25, hx + 2, 26, PB.c("kuro", 1))
    # 3 tiers of stacked 20kg fertilizer sacks (top face clearly visible in 3/4!)
    tiers = [
        (17, "blue", "coolwhite"),
        (12, "coolwhite", "teal"),
        (7, "teal", "blue"),
    ]
    for ty, left_r, right_r in tiers:
        # Left sack
        cv.frame(4, ty, 15, ty + 6, PB.c("kuro", 1))
        cv.rect(5, ty + 1, 14, ty + 3, PB.c(left_r, 5))
        cv.rect(5, ty + 4, 14, ty + 5, PB.c(left_r, 3))
        # Right sack
        cv.frame(15, ty, 27, ty + 6, PB.c("kuro", 1))
        cv.rect(16, ty + 1, 26, ty + 3, PB.c(right_r, 5))
        cv.rect(16, ty + 4, 26, ty + 5, PB.c(right_r, 3))
    return cv.img


def build_pave_eupnae() -> Image.Image:
    """32x32 (2x2, low-contrast terrain) Provincial town cool cement slab sidewalk."""
    im = Image.new("RGBA", (32, 32))
    px = im.load()
    # Low-contrast `lane` ramp (indices 1..4 -> total dL ~ 9, adj_dl ~ 1.2, bias = -12..-6)
    for y in range(32):
        ly = y % 16
        stag = 8 if (y // 16) % 2 == 1 else 0
        for x in range(32):
            lx = (x + stag) % 16
            if lx == 15 or ly == 15:
                col = PB.c("lane", 1)
            elif lx == 0 or ly == 0:
                col = PB.c("lane", 4)
            else:
                n = h2(x // 2, y // 2, 41)
                col = PB.c("lane", 3 if n < 68 else (4 if n < 86 else 2))
            px[x, y] = col
    return im


def main() -> None:
    specs = [
        ("mc-bld-kr-nonghyup.png", build_nonghyup(), None, False),
        ("mc-bld-kr-seedshop.png", build_seedshop(), None, False),
        ("mc-bld-kr-dabang.png", build_dabang(), None, False),
        ("mc-bld-kr-gukbap.png", build_gukbap(), None, False),
        ("mc-bld-kr-yeogwan.png", build_yeogwan(), None, False),
        ("mc-bld-kr-guncheong.png", build_guncheong(), None, False),
        ("mc-bld-kr-barber.png", build_barber(), None, False),
        ("mc-prop-kr-intercity-bus-r.png", build_intercity_bus(), "bus-side", False),
        ("mc-prop-kr-oiljang-tent-a.png", build_oiljang_tent_a(), None, False),
        ("mc-prop-kr-oiljang-tent-b.png", build_oiljang_tent_b(), None, False),
        ("mc-prop-kr-fertilizer-pallet.png", build_fertilizer_pallet(), None, False),
        ("mc-prop-kr-pave-eupnae.png", build_pave_eupnae(), None, True),
    ]
    for fn, im, ucls, low_c in specs:
        save_and_verify(im, fn, urban_class=ucls, terrain_low_contrast=low_c)
    print(f"Summary: {len(specs)}/{len(specs)} Eupnae cool-palette sprites PASSED!")


if __name__ == "__main__":
    main()
