#!/usr/bin/env python3
"""Worker C — Wave 1 Korean Regional Cities (`읍내` Provincial Town Buildings 1..4).

Generates 4 pure 1-pass pixel-art sprites locked to `fable-city.json`:
  1. `mc-bld-kr-nonghyup.png`  (96x112, 6x7, door x=32..63) — 한솔농협 하나로마트
  2. `mc-bld-kr-guncheong.png` (112x128, 7x8, door x=32..79) — 버들군청 본관 청사
  3. `mc-bld-kr-yeogwan.png`   (80x112, 5x7, door x=32..47) — 역전 3층 대성여관
  4. `mc-bld-kr-dabang.png`    (64x96, 4x6, door x=16..47) — 읍내 2층 청솔다방
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Sequence

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from common import (  # noqa: E402
    GLYPHS_10,
    PB,
    RGBA,
    Canvas,
    color_temp_stats,
    draw_water_tank_blue,
    h2,
    save_and_verify,
)


def C(ramp: str, idx: int) -> RGBA:
    return PB.c(ramp, idx)


# Crisp 4x6 pixel numerals for "365" ATM booth header (zero Latin letters)
DIGITS_6: dict[str, tuple[str, ...]] = {
    "3": (
        "1111",
        "0001",
        "0111",
        "0001",
        "0001",
        "1111",
    ),
    "6": (
        "0111",
        "1000",
        "1111",
        "1001",
        "1001",
        "0111",
    ),
    "5": (
        "1111",
        "1000",
        "1110",
        "0001",
        "0001",
        "1110",
    ),
}


def draw_bitmap(
    cv: Canvas,
    x0: int,
    y0: int,
    rows: Sequence[str],
    palette_map: dict[str, RGBA],
    shadow: RGBA | None = None,
) -> None:
    if shadow is not None:
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch in palette_map:
                    cv.set(x0 + dx + 1, y0 + dy + 1, shadow)
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            col = palette_map.get(ch)
            if col is not None:
                cv.set(x0 + dx, y0 + dy, col)


def draw_hangul_row(
    cv: Canvas,
    x0: int,
    y0: int,
    text: str,
    step: int,
    fg: RGBA,
    shadow: RGBA,
    clip_x1: int,
    clip_y1: int,
) -> None:
    for idx, ch in enumerate(text):
        rows = GLYPHS_10[ch]
        gx = x0 + idx * step
        for dy, row in enumerate(rows):
            for dx, bit in enumerate(row):
                if bit == "1" and gx + dx + 1 <= clip_x1 and y0 + dy + 1 <= clip_y1:
                    cv.set(gx + dx + 1, y0 + dy + 1, shadow)
        for dy, row in enumerate(rows):
            for dx, bit in enumerate(row):
                if bit == "1" and gx + dx <= clip_x1 and y0 + dy <= clip_y1:
                    cv.set(gx + dx, y0 + dy, fg)


def draw_beveled_fascia_16(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    outer_col: RGBA,
    bevel_hi: RGBA,
    bevel_lo: RGBA,
    bg_main: RGBA,
    bg_sheen: RGBA,
) -> tuple[int, int, int, int]:
    """Draw a 16px-tall (`y0..y0+15`) beveled fascia with 1px dark breathing room
    above and below the 10px Hangul glyph band (`y0+3 .. y0+12`)."""
    y1 = y0 + 15
    cv.frame(x0, y0, x1, y1, outer_col)
    cv.hline(x0 + 1, x1 - 1, y0 + 1, bevel_hi)
    cv.vline(x0 + 1, y0 + 1, y1 - 1, bevel_hi)
    cv.hline(x0 + 1, x1 - 1, y1 - 1, bevel_lo)
    cv.vline(x1 - 1, y0 + 1, y1 - 1, bevel_lo)
    cv.rect(x0 + 2, y0 + 2, x1 - 2, y1 - 2, bg_main)
    cv.hline(x0 + 2, x1 - 2, y0 + 2, bg_sheen)
    return (x0 + 2, y0 + 3, x1 - 2, y1 - 2)


def draw_shrub_cluster(
    cv: Canvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    use_midori: bool = True,
) -> None:
    for dy in range(-ry, ry + 1):
        for dx in range(-rx, rx + 1):
            dist = abs(dx) * 2 + abs(dy) * 3 + (h2(cx + dx, cy + dy, 17) % 3) - 1
            if dist <= rx * 2 + 1:
                ramp = "midori" if (use_midori and (dx + dy) % 3 != 0) else "foliage"
                if dy < 0 and dx <= 0:
                    sh = 5
                elif dy <= 0:
                    sh = 4 if (dx + dy) % 2 == 0 else 3
                else:
                    sh = 2 if dy == ry else 3
                cv.set(cx + dx, cy + dy, C(ramp, sh))


def draw_twin_hvac(cv: Canvas, x0: int, y0: int, shadow_col: RGBA) -> None:
    """26x11 3/4 commercial twin-fan rooftop HVAC unit on steel sleepers."""
    cv.rect(x0 + 2, y0 + 2, x0 + 26, y0 + 11, shadow_col)
    cv.hline(x0 + 1, x0 + 24, y0 + 10, C("steel", 2))
    cv.frame(x0, y0, x0 + 24, y0 + 9, C("steel", 1))
    cv.hline(x0 + 1, x0 + 23, y0 + 1, C("white", 6))
    cv.rect(x0 + 1, y0 + 2, x0 + 23, y0 + 8, C("coolwhite", 4))
    cv.vline(x0 + 23, y0 + 2, y0 + 8, C("coolwhite", 2))
    cv.vline(x0 + 18, y0 + 1, y0 + 8, C("steel", 3))
    for fcx in (x0 + 5, x0 + 13):
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if dx * dx + dy * dy <= 5:
                    cv.set(fcx + dx, y0 + 5 + dy, C("kuro", 0))
        cv.set(fcx - 1, y0 + 4, C("steel", 4))
        cv.set(fcx + 1, y0 + 6, C("steel", 3))
        cv.set(fcx, y0 + 5, C("coolwhite", 5))
    cv.set(x0 + 20, y0 + 3, C("green", 4))
    cv.set(x0 + 21, y0 + 3, C("teal", 5))
    for ly in (y0 + 5, y0 + 7):
        cv.hline(x0 + 19, x0 + 22, ly, C("steel", 2))


# ==============================================================================
# 1. mc-bld-kr-nonghyup.png — 96x112 (6x7), door dx=2, door_w=2 -> x=32..63
# ==============================================================================
def build_nonghyup() -> Canvas:
    cv = Canvas(96, 112)

    # 3/4 right-side building drop shadow
    cv.rect(92, 5, 94, 110, C("kuro", 1))
    cv.vline(92, 5, 110, C("kuro", 0))

    # --- 3/4 GREEN-URETHANE WATERPROOF ROOF (y=2..28) ---
    cv.frame(2, 2, 91, 25, C("kuro", 0))
    cv.hline(3, 90, 3, C("white", 6))
    cv.vline(3, 3, 24, C("coolwhite", 4))
    cv.vline(90, 3, 24, C("coolwhite", 2))

    # Green urethane waterproof deck (midori[1..4] / kawara)
    for y in range(4, 24):
        for x in range(4, 90):
            n = h2(x, y, 11)
            if (x - 4) % 15 == 0 or (y - 4) % 8 == 0:
                col = C("midori", 2)
            elif n < 56:
                col = C("midori", 3)
            elif n < 82:
                col = C("midori", 4)
            else:
                col = C("green", 2)
            cv.set(x, y, col)
    cv.hline(4, 89, 4, C("midori", 0))
    cv.hline(4, 89, 5, C("midori", 1))
    cv.vline(4, 4, 23, C("midori", 1))
    cv.vline(89, 5, 23, C("kawara", 2))

    # Concrete equipment pads on urethane deck
    cv.rect(7, 13, 23, 18, C("kawara", 3))
    cv.rect(55, 13, 83, 18, C("kawara", 3))

    # 1) Blue PE water tank on steel stand (x=8..21, y=4..16)
    draw_water_tank_blue(cv, PB, 8, 4, C("midori", 1))
    # Insulated rooftop water pipework (x=21..55)
    cv.hline(21, 55, 15, C("coolwhite", 5))
    cv.hline(21, 55, 16, C("steel", 3))
    for px in range(25, 53, 7):
        cv.vline(px, 15, 17, C("steel", 2))
    cv.set(24, 14, C("blue", 4))

    # 2) Galvanized rooftop access hatch with safety rail (x=28..42, y=7..20)
    cv.rect(29, 12, 43, 21, C("midori", 1))
    cv.frame(28, 11, 41, 20, C("kawara", 1))
    cv.rect(29, 12, 40, 19, C("kawara", 4))
    cv.frame(30, 12, 39, 18, C("steel", 2))
    cv.rect(31, 13, 38, 17, C("steel", 5))
    cv.hline(31, 38, 13, C("white", 6))
    cv.hline(31, 38, 15, C("steel", 4))
    cv.set(37, 16, C("teal", 4))
    cv.hline(28, 41, 7, C("steel", 6))
    cv.vline(28, 7, 11, C("steel", 4))
    cv.vline(41, 7, 11, C("steel", 3))

    # 3) Twin-fan commercial HVAC unit + refrigerant duct (x=56..81, y=6..16)
    draw_twin_hvac(cv, 56, 6, C("midori", 1))
    cv.rect(81, 10, 86, 12, C("steel", 4))
    cv.hline(81, 86, 10, C("coolwhite", 5))
    cv.vline(85, 11, 19, C("steel", 3))
    cv.set(82, 9, C("aka", 3))

    # Rooftop small mushroom vent caps
    for vx in (47, 51):
        cv.rect(vx, 8, vx + 2, 10, C("steel", 4))
        cv.hline(vx, vx + 2, 8, C("white", 6))
        cv.set(vx + 1, 11, C("midori", 1))

    # Sculpted Pocheon granite south parapet & cornice (y=24..28)
    cv.hline(3, 90, 24, C("white", 6))
    cv.rect(1, 25, 92, 28, C("kuro", 0))
    cv.hline(2, 91, 25, C("coolwhite", 5))
    cv.hline(2, 91, 26, C("coolwhite", 3))
    for dx in range(4, 90, 4):
        cv.set(dx, 26, C("steel", 2))
    cv.hline(2, 91, 27, C("green", 3))
    cv.hline(2, 91, 28, C("kuro", 1))

    # --- 2F BUSH-HAMMERED POCHEON SILVER-GRANITE FACADE (y=29..56) ---
    for y in range(29, 57):
        course = (y - 29) // 6
        for x in range(2, 92):
            if (y - 29) % 6 == 0:
                col = C("coolwhite", 2)
            elif (x + course * 7) % 14 == 0:
                col = C("steel", 4)
            else:
                n = h2(x, y, 31)
                if x >= 84:
                    col = C("coolwhite", 3) if n < 60 else C("tile", 5)
                elif n < 52:
                    col = C("coolwhite", 4)
                elif n < 78:
                    col = C("coolwhite", 5)
                elif n < 90:
                    col = C("steel", 5)
                else:
                    col = C("tile", 6)
            cv.set(x, y, col)
    cv.vline(2, 29, 110, C("kuro", 0))
    cv.vline(91, 29, 110, C("kuro", 0))

    # Vertical sculpted granite pilasters (x=3..6, 26..27, 47..48, 68..69, 87..90)
    for px0, px1 in ((3, 6), (26, 27), (47, 48), (68, 69), (87, 90)):
        cv.rect(px0, 29, px1, 54, C("coolwhite", 4))
        cv.vline(px0, 29, 54, C("white", 6))
        cv.vline(px1, 29, 54, C("steel", 3))
        if px1 - px0 >= 3:
            cv.vline(px0 + 2, 30, 53, C("tile", 5))
        cv.hline(px0, px1, 30, C("white", 6))
        cv.hline(px0, px1, 53, C("steel", 3))

    # 4 2F Banking Branch Windows with varied Venetian blinds & teller interiors
    bays = (
        (8, 24, 5, 0),
        (29, 45, 8, 1),
        (50, 66, 3, 2),
        (71, 85, 6, 3),
    )
    for wx0, wx1, blind_h, btype in bays:
        cv.hline(wx0 - 1, wx1 + 1, 31, C("white", 6))
        cv.frame(wx0, 32, wx1, 51, C("kuro", 1))
        cv.frame(wx0 + 1, 33, wx1 - 1, 50, C("steel", 3))
        ix0, ix1 = wx0 + 2, wx1 - 2
        mid_x = (ix0 + ix1) // 2

        for y in range(34, 50):
            for x in range(ix0, ix1 + 1):
                d = (x - ix0) + (y - 34)
                if y < 34 + blind_h:
                    slat = (y - 34) % 2 == 0
                    col = C("coolwhite", 5) if slat else C("tile", 5)
                    if x in (ix0 + 2, ix1 - 2):
                        col = C("white", 6)
                elif d in (6, 7, 14):
                    col = C("glass", 6)
                elif y < 43:
                    col = C("glass", 3) if (x + y) % 4 != 0 else C("glass", 4)
                else:
                    col = C("glass", 2)
                cv.set(x, y, col)

        if btype == 0:
            cv.rect(ix0 + 1, 44, ix0 + 5, 49, C("teal", 2))
            cv.hline(ix0 + 1, ix0 + 5, 44, C("teal", 4))
            cv.rect(ix0 + 2, 42, ix0 + 4, 43, C("glass", 5))
            draw_shrub_cluster(cv, ix1 - 2, 46, 2, 2, use_midori=False)
            cv.rect(ix1 - 3, 48, ix1 - 1, 49, C("coolwhite", 4))
        elif btype == 1:
            cv.hline(ix0 + 1, ix1 - 1, 46, C("coolwhite", 4))
            cv.rect(ix0 + 1, 47, ix1 - 1, 49, C("kawara", 3))
            for tx in (ix0 + 3, ix1 - 3):
                cv.rect(tx - 1, 43, tx + 1, 45, C("teal", 3))
                cv.hline(tx - 1, tx + 1, 43, C("white", 6))
                cv.set(tx, 45, C("blue", 4))
        elif btype == 2:
            cv.hline(ix0 + 2, ix1 - 2, 39, C("white", 6))
            cv.rect(ix0 + 1, 42, ix0 + 4, 49, C("steel", 4))
            cv.hline(ix0 + 1, ix0 + 4, 44, C("steel", 2))
            cv.hline(ix0 + 1, ix0 + 4, 47, C("steel", 2))
            cv.rect(ix1 - 4, 44, ix1 - 1, 49, C("green", 2))
            cv.hline(ix1 - 4, ix1 - 1, 44, C("green", 4))
        else:
            cv.rect(ix0 + 1, 45, ix0 + 6, 49, C("kawara", 2))
            cv.rect(ix0 + 2, 42, ix0 + 4, 44, C("blue", 4))
            cv.set(ix0 + 3, 43, C("glass", 6))
            cv.rect(ix1 - 2, 42, ix1 - 1, 49, C("coolwhite", 5))
            cv.rect(ix1 - 2, 40, ix1 - 1, 41, C("blue", 4))

        cv.hline(wx0 + 1, wx1 - 1, 39, C("steel", 2))
        cv.vline(mid_x, 33, 50, C("steel", 2))
        cv.vline(mid_x + 1, 33, 50, C("steel", 4))
        cv.hline(wx0 - 1, wx1 + 1, 52, C("coolwhite", 5))
        cv.hline(wx0 - 1, wx1 + 1, 53, C("steel", 2))

    # Molded belt course above fascia (y=54..56)
    cv.hline(3, 90, 54, C("white", 6))
    cv.hline(3, 90, 55, C("coolwhite", 3))
    cv.hline(3, 90, 56, C("steel", 2))

    # --- PROMINENT DEEP-EMERALD & TEAL FASCIA: "한솔농협" (y=57..72) ---
    ix0, iy0, ix1, iy1 = draw_beveled_fascia_16(
        cv,
        x0=2,
        y0=57,
        x1=91,
        outer_col=C("kuro", 0),
        bevel_hi=C("coolwhite", 5),
        bevel_lo=C("teal", 3),
        bg_main=C("green", 1),
        bg_sheen=C("teal", 2),
    )
    cv.hline(ix0, ix1, iy1, C("green", 0))

    # Left Rice/Leaf Nonghyup Emblem Badge (13w x 10h at x=7..19, y=60..69)
    nh_badge = (
        "0001111111000",
        "01111ggg11110",
        "111ggwwwgg111",
        "11gw11w11wg11",
        "11g1ttwtt1g11",
        "11gwttwttwg11",
        "111gwwwwwg111",
        "0111ggwgg1110",
        "00111ggg11100",
        "0000111110000",
    )
    draw_bitmap(
        cv,
        7,
        iy0,
        nh_badge,
        {
            "1": C("white", 6),
            "g": C("green", 4),
            "t": C("teal", 5),
            "w": C("foliage", 6),
        },
        shadow=C("kuro", 0),
    )

    # Crisp Hangul "한솔농협" in white[6] with clean 1px top/bottom margin (y=60..69)
    draw_hangul_row(
        cv,
        x0=25,
        y0=iy0,
        text="한솔농협",
        step=12,
        fg=C("white", 6),
        shadow=C("kuro", 0),
        clip_x1=ix1,
        clip_y1=iy1,
    )

    # Right Hanaro-Mart fresh basket / leaf pill badge (x=75..87, y=61..69)
    cv.frame(75, iy0 + 1, 87, iy0 + 9, C("teal", 4))
    cv.rect(76, iy0 + 2, 86, iy0 + 8, C("teal", 2))
    cv.hline(78, 84, iy0 + 3, C("foliage", 6))
    cv.hline(77, 85, iy0 + 5, C("white", 6))
    cv.rect(78, iy0 + 6, 84, iy0 + 7, C("green", 4))

    cv.hline(2, 91, 73, C("kuro", 1))

    # --- 1F PRODUCE DISPLAY, SLIDING DOORS (x=32..63), 365 ATM BOOTH (y=74..111) ---
    for px0, px1 in ((2, 4), (30, 31), (64, 65), (90, 91)):
        for y in range(74, 110):
            for x in range(px0, px1 + 1):
                cv.set(x, y, C("coolwhite", 4 if (y % 6) != 0 else 2))
    cv.vline(2, 74, 110, C("kuro", 0))
    cv.vline(91, 74, 110, C("kuro", 0))

    # 1) LEFT (x=5..29): Hanaro Mart Produce & Grocery Display Window
    for y in range(74, 78):
        for x in range(4, 30):
            stripe = ((x - 4) // 3) % 2 == 0
            if y == 77:
                cv.set(x, y, C("green", 3) if stripe else C("coolwhite", 5))
            else:
                cv.set(x, y, C("green", 3 if y == 74 else 2) if stripe else C("white", 6 if y == 74 else 4))
    cv.frame(5, 78, 29, 105, C("kuro", 0))
    cv.frame(6, 79, 28, 104, C("steel", 4))
    cv.rect(7, 80, 27, 103, C("glass", 1))

    cv.vline(11, 80, 81, C("steel", 3))
    cv.vline(23, 80, 81, C("steel", 3))
    cv.hline(8, 15, 81, C("white", 6))
    cv.hline(19, 26, 81, C("white", 6))
    cv.hline(8, 26, 82, C("glass", 5))

    cv.hline(7, 27, 89, C("steel", 4))
    for gx, gcol in ((8, C("blue", 4)), (11, C("teal", 4)), (14, C("white", 5)), (17, C("red", 3)), (20, C("green", 4)), (24, C("blue", 5))):
        cv.rect(gx, 86, gx + 1, 88, gcol)

    cv.rect(7, 91, 27, 98, C("green", 1))
    cv.hline(7, 27, 91, C("green", 3))
    cv.hline(7, 27, 95, C("steel", 3))
    for bx in range(8, 14):
        cv.set(bx, 92, C("foliage", 5 if bx % 2 == 0 else 4))
        cv.set(bx, 93, C("green", 4 if bx % 2 == 0 else 3))
        cv.set(bx, 94, C("foliage", 3))
    for bx in range(15, 21):
        cv.set(bx, 92, C("red", 4 if bx % 2 == 0 else 3))
        cv.set(bx, 93, C("maple", 4 if bx % 2 == 1 else 3))
        cv.set(bx, 94, C("red", 2))
    for bx in range(22, 27):
        cv.set(bx, 92, C("blue", 4 if bx % 2 == 0 else 5))
        cv.set(bx, 93, C("pink", 3 if bx % 2 == 0 else 4))
        cv.set(bx, 94, C("teal", 4))

    cv.rect(8, 99, 13, 103, C("blue", 3))
    cv.hline(8, 13, 99, C("blue", 5))
    cv.rect(15, 99, 20, 103, C("coolwhite", 4))
    cv.hline(15, 20, 101, C("green", 3))
    cv.rect(22, 100, 26, 103, C("teal", 3))
    cv.hline(22, 26, 100, C("white", 6))
    for d in range(5):
        cv.set(8 + d, 84 + d, C("glass", 6))
    cv.rect(5, 106, 29, 109, C("coolwhite", 3))
    cv.hline(5, 29, 106, C("coolwhite", 5))

    # 2) CENTER (x=32..63): Automatic Glass Sliding Doors (Strictly dx=2, door_w=2!)
    cv.frame(32, 74, 63, 109, C("kuro", 0))
    cv.frame(33, 75, 62, 108, C("steel", 5))
    cv.rect(34, 76, 61, 81, C("glass", 3))
    cv.hline(36, 59, 77, C("white", 6))
    cv.hline(35, 60, 78, C("glass", 5))
    cv.rect(42, 79, 53, 80, C("green", 3))
    cv.rect(33, 82, 62, 83, C("steel", 4))
    cv.rect(44, 82, 51, 83, C("kuro", 0))
    cv.set(47, 82, C("teal", 5))
    cv.set(48, 82, C("green", 5))

    cv.rect(34, 84, 61, 107, C("glass", 2))
    for ay in range(86, 105):
        cv.vline(43, ay, ay, C("teal", 3) if ay % 3 else C("white", 5))
        cv.vline(52, ay, ay, C("green", 3) if ay % 3 else C("blue", 4))
    cv.hline(41, 54, 85, C("white", 6))
    for px0, px1 in ((34, 39), (40, 47), (48, 55), (56, 61)):
        cv.frame(px0, 84, px1, 107, C("steel", 4))
        for y in range(85, 106):
            for x in range(px0 + 1, px1):
                if y in (95, 96):
                    cv.set(x, y, C("green", 4) if y == 95 else C("white", 6))
                elif (x - px0 + y - 85) in (3, 4, 12):
                    cv.set(x, y, C("glass", 6))
        cv.hline(px0 + 1, px1 - 1, 106, C("steel", 5))
    cv.vline(47, 84, 107, C("kuro", 0))
    cv.vline(48, 84, 107, C("steel", 5))

    cv.rect(32, 108, 63, 111, C("coolwhite", 4))
    cv.hline(33, 62, 108, C("white", 6))
    cv.rect(38, 108, 57, 109, C("green", 2))
    cv.hline(39, 56, 108, C("green", 4))
    cv.hline(32, 63, 111, C("pavement", 2))

    # 3) RIGHT (x=66..90): 365 Blue ATM Corner Booth
    cv.frame(66, 74, 89, 109, C("navy", 0))
    cv.rect(67, 75, 88, 82, C("blue", 2))
    cv.hline(67, 88, 75, C("blue", 4))
    cv.hline(67, 88, 82, C("steel", 5))
    for idx, dg in enumerate("365"):
        gx = 69 + idx * 5
        for dy, row in enumerate(DIGITS_6[dg]):
            for dx, bit in enumerate(row):
                if bit == "1":
                    cv.set(gx + dx + 1, 76 + dy + 1, C("navy", 0))
                    cv.set(gx + dx, 76 + dy, C("white", 6))
    cv.rect(84, 77, 87, 80, C("teal", 5))
    cv.hline(84, 87, 78, C("navy", 1))

    cv.rect(67, 83, 88, 107, C("coolwhite", 4))
    cv.hline(68, 87, 83, C("white", 6))
    cv.rect(67, 104, 88, 107, C("steel", 3))
    cv.vline(77, 85, 106, C("steel", 4))
    cv.vline(78, 85, 106, C("glass", 5))

    for ax0 in (69, 80):
        ax1 = ax0 + 6
        cv.frame(ax0, 86, ax1, 105, C("steel", 1))
        cv.rect(ax0 + 1, 87, ax1 - 1, 88, C("blue", 3))
        cv.hline(ax0 + 1, ax1 - 1, 87, C("blue", 5))
        cv.rect(ax0 + 1, 89, ax1 - 1, 93, C("glass", 5))
        cv.hline(ax0 + 2, ax1 - 2, 90, C("white", 6))
        cv.set(ax0 + 2, 92, C("blue", 4))
        cv.hline(ax0 + 1, ax1 - 1, 94, C("kuro", 1))
        cv.rect(ax0 + 1, 95, ax1 - 1, 97, C("steel", 5))
        cv.set(ax0 + 5, 95, C("green", 5))
        cv.hline(ax0 + 2, ax0 + 4, 97, C("kuro", 0))
        cv.rect(ax0 + 1, 98, ax1 - 1, 104, C("steel", 3))
        cv.hline(ax0 + 1, ax1 - 1, 100, C("blue", 3))

    cv.rect(66, 108, 89, 109, C("coolwhite", 4))
    cv.rect(2, 110, 31, 110, C("pavement", 3))
    cv.rect(64, 110, 91, 110, C("pavement", 3))
    cv.hline(2, 31, 111, C("pavement", 1))
    cv.hline(64, 92, 111, C("pavement", 1))

    return cv


# ==============================================================================
# 2. mc-bld-kr-guncheong.png — 112x128 (7x8), door dx=2, door_w=3 -> x=32..79
# ==============================================================================
def build_guncheong() -> Canvas:
    cv = Canvas(112, 128)

    # 3/4 right-side civic building shadow return
    cv.rect(108, 6, 110, 126, C("kuro", 1))
    cv.vline(108, 6, 126, C("kuro", 0))

    # --- 3/4 STONE/SLATE CIVIC ROOF (y=2..30) ---
    cv.frame(2, 2, 107, 26, C("kuro", 0))
    cv.hline(3, 106, 3, C("white", 6))
    cv.vline(3, 3, 25, C("coolwhite", 4))
    cv.vline(106, 3, 25, C("coolwhite", 2))

    for y in range(4, 25):
        for x in range(4, 106):
            n = h2(x, y, 47)
            if (x - 4) % 12 == 0 or (y - 4) % 7 == 0:
                col = C("kawara", 2)
            elif n < 52:
                col = C("kawara", 3)
            elif n < 80:
                col = C("ibushi", 3)
            else:
                col = C("kawara", 4)
            cv.set(x, y, col)
    cv.hline(4, 105, 4, C("kawara", 0))
    cv.hline(4, 105, 5, C("kawara", 1))
    cv.vline(4, 4, 24, C("kawara", 1))

    # 1) Elevator Penthouse Machine Room on left roof (x=7..28, y=1..15)
    cv.rect(9, 4, 30, 16, C("kawara", 1))
    cv.frame(6, 1, 29, 3, C("kuro", 0))
    cv.hline(7, 28, 2, C("white", 6))
    cv.frame(7, 3, 28, 15, C("kuro", 1))
    cv.rect(8, 4, 27, 14, C("coolwhite", 4))
    cv.vline(8, 4, 14, C("coolwhite", 5))
    cv.vline(27, 4, 14, C("coolwhite", 2))
    cv.frame(18, 6, 25, 14, C("steel", 2))
    cv.rect(19, 7, 24, 13, C("steel", 4))
    cv.vline(21, 7, 13, C("steel", 2))
    cv.set(20, 10, C("white", 6))
    cv.set(22, 10, C("white", 6))
    for ly in (6, 8, 10, 12):
        cv.hline(10, 15, ly, C("steel", 2))
    cv.vline(14, 0, 1, C("steel", 6))

    # 2) Unobstructed Angled Blue Solar PV Array along north roof (x=32..74, y=4..11)
    for mod_x in (32, 47, 62):
        mx1, my1 = mod_x + 12, 11
        cv.rect(mod_x + 1, 6, mx1 + 1, my1 + 1, C("kawara", 1))
        cv.frame(mod_x, 4, mx1, my1, C("steel", 5))
        cv.hline(mod_x, mx1, 4, C("white", 6))
        for py in range(5, my1):
            for px in range(mod_x + 1, mx1):
                if px in (mod_x + 4, mod_x + 8) or py == 8:
                    cv.set(px, py, C("steel", 4))
                elif (px - mod_x + py - 4) in (3, 4):
                    cv.set(px, py, C("glass", 5))
                elif py <= 7:
                    cv.set(px, py, C("blue", 3))
                else:
                    cv.set(px, py, C("navy", 2))

    # 3) Twin HVAC units on right roof (x=78..103, y=6..16)
    draw_twin_hvac(cv, 78, 6, C("kawara", 1))

    # 4) 3 Front Flagpoles along south civic parapet (poles at x=35, 51, 67, y=13..24)
    for fx in (35, 51, 67):
        cv.rect(fx - 1, 23, fx + 1, 24, C("coolwhite", 5))
        cv.vline(fx, 13, 23, C("white", 6))
        cv.set(fx, 12, C("steel", 5))

    # Left Flag (x=36..45, y=14..20): Blue County Flag (군기)
    cv.rect(36, 14, 45, 20, C("blue", 3))
    cv.hline(36, 45, 20, C("blue", 2))
    cv.rect(39, 15, 42, 18, C("white", 6))
    cv.rect(40, 16, 41, 17, C("teal", 4))

    # Center Flag (x=52..62, y=13..20): Taegeukgi (태극기)
    cv.rect(52, 13, 62, 20, C("white", 6))
    cv.vline(62, 14, 20, C("coolwhite", 4))
    cv.hline(52, 62, 20, C("coolwhite", 4))
    cv.hline(56, 58, 15, C("red", 4))
    cv.hline(55, 58, 16, C("red", 3))
    cv.set(59, 16, C("blue", 3))
    cv.set(55, 17, C("red", 3))
    cv.hline(56, 59, 17, C("blue", 3))
    cv.hline(56, 58, 18, C("blue", 4))
    for tx, ty in ((53, 14), (60, 14), (53, 18), (60, 18)):
        cv.set(tx, ty, C("kuro", 1))
        cv.set(tx + 1, ty + 1, C("kuro", 1))

    # Right Flag (x=68..76, y=14..20): Teal Civic Banner
    cv.rect(68, 14, 76, 20, C("teal", 3))
    cv.hline(68, 76, 14, C("teal", 4))
    cv.hline(70, 74, 16, C("white", 6))
    cv.hline(70, 73, 18, C("coolwhite", 5))

    # Monumental civic dentil cornice (y=25..30)
    cv.hline(3, 106, 25, C("white", 6))
    cv.rect(1, 26, 108, 30, C("kuro", 0))
    cv.hline(2, 107, 26, C("white", 6))
    cv.hline(2, 107, 27, C("coolwhite", 4))
    for dx in range(3, 106, 3):
        cv.set(dx, 28, C("white", 6))
        cv.set(dx + 1, 28, C("steel", 3))
        cv.set(dx + 2, 28, C("coolwhite", 3))
    cv.hline(2, 107, 29, C("navy", 2))
    cv.hline(2, 107, 30, C("kuro", 1))

    # --- 3F & 2F SILVER-GRANITE COLONNADE, SPANDREL RELIEFS & OFFICE WINDOWS (y=31..76) ---
    for y in range(31, 77):
        for x in range(2, 108):
            if (y - 31) % 6 == 0:
                col = C("coolwhite", 2)
            else:
                n = h2(x, y, 59)
                col = C("coolwhite", 4 if n < 58 else (5 if n < 85 else 3))
                if x >= 100:
                    col = C("coolwhite", 3)
            cv.set(x, y, col)
    cv.vline(2, 31, 126, C("kuro", 0))
    cv.vline(107, 31, 126, C("kuro", 0))

    pilasters = ((3, 7), (28, 32), (46, 48), (62, 64), (78, 82), (103, 106))
    for px0, px1 in pilasters:
        cv.rect(px0, 31, px1, 76, C("coolwhite", 4))
        cv.vline(px0, 31, 76, C("white", 6))
        cv.vline(px1, 31, 76, C("steel", 3))
        for fx in range(px0 + 1, px1):
            if (fx - px0) % 2 == 1:
                cv.vline(fx, 33, 74, C("tile", 5))
            else:
                cv.vline(fx, 33, 74, C("coolwhite", 5))
        cv.hline(px0, px1, 31, C("white", 6))
        cv.hline(px0, px1, 32, C("steel", 4))
        cv.hline(px0, px1, 75, C("white", 6))
        cv.hline(px0, px1, 76, C("steel", 3))

    win_bays = ((9, 26), (34, 44), (50, 60), (66, 76), (84, 101))
    for b_idx, (wx0, wx1) in enumerate(win_bays):
        cv.frame(wx0, 50, wx1, 55, C("steel", 3))
        cv.rect(wx0 + 1, 51, wx1 - 1, 54, C("coolwhite", 3))
        cv.hline(wx0 + 1, wx1 - 1, 51, C("white", 6))
        cv.frame(wx0 + 3, 52, wx1 - 3, 53, C("tile", 4))

        for floor_idx, (wy0, wy1) in enumerate(((34, 48), (57, 72))):
            cv.hline(wx0 - 1, wx1 + 1, wy0 - 1, C("white", 6))
            cv.frame(wx0, wy0, wx1, wy1, C("tile", 0))
            cv.frame(wx0 + 1, wy0 + 1, wx1 - 1, wy1 - 1, C("tile", 3))
            ix0, ix1 = wx0 + 2, wx1 - 2
            blind_h = ((b_idx * 3 + floor_idx * 2) % 5) + 2

            for y in range(wy0 + 2, wy1 - 1):
                for x in range(ix0, ix1 + 1):
                    d = (x - ix0) + (y - wy0)
                    if y < wy0 + 2 + blind_h:
                        cv.set(x, y, C("coolwhite", 5) if (y % 2 == 0) else C("tile", 5))
                    elif d in (5, 6, 12):
                        cv.set(x, y, C("glass", 6))
                    elif y < (wy0 + wy1) // 2 + 2:
                        cv.set(x, y, C("glass", 3 if (x + b_idx) % 3 else 4))
                    else:
                        cv.set(x, y, C("glass", 2))

            desk_y = wy1 - 3
            cv.hline(ix0 + 1, ix1 - 1, desk_y, C("coolwhite", 4))
            cv.hline(ix0 + 1, ix1 - 1, desk_y + 1, C("kawara", 2))
            if (b_idx + floor_idx) % 2 == 0:
                cv.rect(ix0 + 1, desk_y - 3, ix0 + 3, desk_y - 1, C("steel", 4))
                cv.rect(ix1 - 3, desk_y - 2, ix1 - 1, desk_y - 1, C("blue", 4))
                cv.set(ix1 - 2, desk_y - 2, C("white", 6))
            else:
                cv.rect(ix0 + 2, desk_y - 2, ix0 + 4, desk_y - 1, C("teal", 4))
                draw_shrub_cluster(cv, ix1 - 2, desk_y - 2, 1, 1, use_midori=True)

            cv.hline(wx0 + 1, wx1 - 1, wy0 + 5, C("tile", 1))
            if wx1 - wx0 >= 16:
                m1 = wx0 + (wx1 - wx0) // 3
                m2 = wx0 + 2 * (wx1 - wx0) // 3
                cv.vline(m1, wy0 + 1, wy1 - 1, C("tile", 1))
                cv.vline(m2, wy0 + 1, wy1 - 1, C("tile", 1))
            else:
                mid = (wx0 + wx1) // 2
                cv.vline(mid, wy0 + 1, wy1 - 1, C("tile", 1))
            cv.hline(wx0 - 1, wx1 + 1, wy1 + 1, C("coolwhite", 5))

    # --- CANTILEVERED CIVIC STONE CANOPY & DEEP-NAVY FASCIA: "버들군청" (y=77..94) ---
    ix0, iy0, ix1, iy1 = draw_beveled_fascia_16(
        cv,
        x0=2,
        y0=77,
        x1=107,
        outer_col=C("navy", 0),
        bevel_hi=C("coolwhite", 5),
        bevel_lo=C("coolwhite", 3),
        bg_main=C("navy", 1),
        bg_sheen=C("navy", 3),
    )

    for bx0, bx1 in ((7, 15), (90, 101)):
        cv.hline(bx0, bx1, iy0 + 3, C("teal", 4))
        cv.hline(bx0, bx1, iy0 + 5, C("coolwhite", 5))
        cv.hline(bx0, bx1, iy0 + 7, C("blue", 4))

    crest_rows = (
        "00011111000",
        "0111ggg1110",
        "11ggwwwgg11",
        "1gwggwggwg1",
        "1ggwwwwwgg1",
        "1gbbwwwbbg1",
        "11bbbbbbb11",
        "0111bbb1110",
        "00011111000",
    )
    draw_bitmap(
        cv,
        19,
        iy0,
        crest_rows,
        {
            "1": C("white", 6),
            "g": C("foliage", 5),
            "w": C("teal", 5),
            "b": C("blue", 4),
        },
        shadow=C("navy", 0),
    )

    draw_hangul_row(
        cv,
        x0=35,
        y0=iy0,
        text="버들군청",
        step=13,
        fg=C("white", 6),
        shadow=C("navy", 0),
        clip_x1=ix1,
        clip_y1=iy1,
    )

    # Cantilevered stone canopy soffit over center portal (x=28..83, y=93..94)
    cv.hline(2, 107, 93, C("coolwhite", 3))
    cv.hline(2, 107, 94, C("kuro", 1))
    cv.rect(28, 92, 83, 94, C("coolwhite", 5))
    cv.frame(28, 92, 83, 94, C("kuro", 0))
    cv.hline(29, 82, 92, C("white", 6))
    for lx in (35, 45, 55, 65, 75):
        cv.hline(lx, lx + 2, 94, C("white", 6))

    # --- 1F GRAND 3-TILE LOBBY (x=32..79) + CIVIL WINGS (y=95..127) ---
    for y in range(95, 126):
        for x in list(range(3, 32)) + list(range(80, 107)):
            cv.set(x, y, C("coolwhite", 4 if (y % 5) != 0 else 3))

    cv.rect(32, 95, 35, 121, C("coolwhite", 5))
    cv.vline(32, 95, 121, C("kuro", 0))
    cv.rect(76, 95, 79, 121, C("coolwhite", 4))
    cv.vline(79, 95, 121, C("kuro", 0))

    cv.frame(36, 95, 75, 120, C("steel", 2))
    cv.rect(37, 96, 74, 119, C("glass", 2))
    cv.rect(37, 96, 74, 99, C("glass", 4))
    cv.hline(39, 72, 97, C("white", 6))
    cv.hline(36, 75, 100, C("steel", 5))

    cv.rect(38, 112, 73, 118, C("navy", 2))
    cv.hline(38, 73, 112, C("coolwhite", 5))
    cv.rect(39, 107, 43, 111, C("teal", 4))
    cv.hline(39, 43, 107, C("white", 6))
    cv.rect(68, 108, 72, 111, C("blue", 4))

    for sx0, sx1 in ((36, 45), (46, 55), (56, 65), (66, 75)):
        cv.frame(sx0, 101, sx1, 120, C("steel", 5))
        for y in range(102, 119):
            for x in range(sx0 + 1, sx1):
                if (x - sx0 + y - 102) in (3, 4, 11):
                    cv.set(x, y, C("glass", 6))
                elif y == 110:
                    cv.set(x, y, C("blue", 4))
    cv.vline(55, 101, 120, C("kuro", 0))
    cv.vline(56, 101, 120, C("steel", 6))
    cv.vline(53, 107, 113, C("white", 6))
    cv.vline(58, 107, 113, C("white", 6))

    for step_i, sy in enumerate((121, 123, 125)):
        cv.hline(32, 79, sy, C("white", 6) if step_i == 0 else C("coolwhite", 5))
        cv.hline(32, 79, sy + 1, C("steel", 3))
    cv.hline(32, 79, 127, C("pavement", 2))
    for hx in (33, 55, 77):
        cv.vline(hx, 116, 126, C("white", 6))
        cv.vline(hx + 1, 117, 126, C("steel", 4))
        cv.hline(hx, hx + 1, 116, C("white", 6))

    # Left 1F Wing: Civil-Affairs Window, Glass Bulletin Board & Boxwood Planter
    cv.frame(5, 97, 17, 114, C("tile", 1))
    cv.rect(6, 98, 16, 113, C("glass", 3))
    cv.rect(6, 98, 16, 100, C("blue", 3))
    cv.hline(7, 15, 99, C("white", 6))
    cv.vline(11, 101, 113, C("steel", 4))
    cv.hline(6, 16, 110, C("coolwhite", 5))
    cv.set(8, 103, C("glass", 6))
    cv.set(9, 104, C("glass", 6))

    cv.frame(19, 98, 30, 113, C("steel", 2))
    cv.frame(20, 99, 29, 112, C("steel", 5))
    cv.rect(20, 99, 29, 101, C("navy", 2))
    cv.hline(22, 27, 100, C("white", 6))
    cv.rect(21, 102, 28, 111, C("tile", 2))
    for nx, ny, ncol in ((21, 103, C("white", 6)), (25, 103, C("coolwhite", 5)), (21, 107, C("coolwhite", 5)), (25, 107, C("white", 6))):
        cv.rect(nx, ny, nx + 2, ny + 3, ncol)
        cv.hline(nx, nx + 2, ny, C("blue", 4))

    cv.frame(4, 121, 29, 125, C("steel", 2))
    cv.rect(5, 122, 28, 124, C("coolwhite", 4))
    cv.hline(5, 28, 122, C("white", 6))
    for bx in range(6, 28, 3):
        draw_shrub_cluster(cv, bx, 119, 2, 2, use_midori=True)

    # Right 1F Wing: Unmanned Civil Kiosk, Blue Mailbox, Window & Planter
    cv.frame(81, 98, 88, 120, C("navy", 0))
    cv.rect(82, 99, 87, 102, C("blue", 3))
    cv.hline(82, 87, 99, C("blue", 5))
    cv.hline(83, 86, 100, C("white", 6))
    cv.rect(82, 103, 87, 119, C("coolwhite", 5))
    cv.rect(83, 104, 86, 108, C("glass", 5))
    cv.hline(83, 86, 105, C("white", 6))
    cv.set(86, 110, C("teal", 5))
    cv.hline(83, 86, 112, C("kuro", 0))
    cv.hline(84, 85, 113, C("white", 6))
    cv.rect(82, 115, 87, 119, C("blue", 2))

    cv.frame(90, 107, 93, 117, C("navy", 0))
    cv.rect(91, 108, 92, 116, C("blue", 3))
    cv.hline(91, 92, 108, C("blue", 5))
    cv.hline(91, 92, 110, C("white", 6))
    cv.vline(91, 118, 120, C("steel", 2))
    cv.vline(92, 118, 120, C("steel", 4))

    cv.frame(95, 97, 105, 114, C("tile", 1))
    cv.rect(96, 98, 104, 113, C("glass", 3))
    cv.rect(96, 98, 104, 101, C("coolwhite", 5))
    cv.vline(100, 101, 113, C("steel", 4))
    cv.set(97, 103, C("glass", 6))
    cv.set(98, 104, C("glass", 6))

    cv.frame(94, 121, 105, 125, C("steel", 2))
    cv.rect(95, 122, 104, 124, C("coolwhite", 4))
    cv.hline(95, 104, 122, C("white", 6))
    for bx in (96, 99, 103):
        draw_shrub_cluster(cv, bx, 119, 2, 2, use_midori=True)

    cv.hline(2, 31, 126, C("pavement", 3))
    cv.hline(80, 107, 126, C("pavement", 3))
    cv.hline(2, 31, 127, C("pavement", 1))
    cv.hline(80, 108, 127, C("pavement", 1))

    return cv


# ==============================================================================
# 3. mc-bld-kr-yeogwan.png — 80x112 (5x7), door dx=2, door_w=1 -> x=32..47
# ==============================================================================
def build_yeogwan() -> Canvas:
    cv = Canvas(80, 112)

    # Main 3-story inn body spans x=2..69; right 3/4 side wall & shadow at x=70..72
    cv.rect(70, 5, 72, 110, C("kawara", 1))
    cv.vline(70, 5, 110, C("kuro", 0))

    # --- 3/4 WEATHERED SLATE ROOF (y=2..27) ---
    cv.frame(2, 2, 69, 24, C("kuro", 0))
    cv.hline(3, 68, 3, C("coolwhite", 5))
    cv.vline(3, 3, 23, C("coolwhite", 4))
    cv.vline(68, 3, 23, C("tile", 3))

    for y in range(4, 23):
        for x in range(4, 68):
            n = h2(x, y, 73)
            if (x - 4) % 13 == 0 or (y - 4) % 7 == 0:
                col = C("kawara", 2)
            elif n < 50:
                col = C("kawara", 3)
            elif n < 78:
                col = C("ibushi", 2)
            else:
                col = C("kawara", 4)
            cv.set(x, y, col)
    cv.hline(4, 67, 4, C("kawara", 0))
    cv.vline(4, 4, 22, C("kawara", 1))

    draw_water_tank_blue(cv, PB, 6, 4, C("kawara", 1))
    cv.hline(19, 32, 15, C("steel", 4))

    for px in (24, 49):
        cv.vline(px, 6, 19, C("steel", 4))
        cv.hline(px - 2, px + 2, 6, C("steel", 5))
        cv.hline(px - 1, px + 1, 19, C("kawara", 1))
    cv.hline(23, 50, 7, C("steel", 5))
    cv.hline(23, 50, 12, C("steel", 3))

    towels = (
        (26, 29, 8, 15, True),
        (31, 35, 8, 16, False),
        (37, 41, 8, 15, True),
        (43, 46, 8, 14, False),
    )
    for tx0, tx1, ty0, ty1, aqua_trim in towels:
        cv.rect(tx0 + 1, ty1 + 2, tx1 + 1, 19, C("kawara", 1))
        cv.rect(tx0, ty0, tx1, ty1, C("white", 6))
        cv.vline(tx1, ty0, ty1, C("coolwhite", 4))
        cv.hline(tx0, tx1, ty1 - 1, C("glass", 6) if aqua_trim else C("coolwhite", 3))
        cv.set(tx0 + 1, 7, C("blue", 4) if aqua_trim else C("pink", 4))

    cv.vline(53, 5, 16, C("steel", 4))
    cv.hline(52, 54, 5, C("steel", 6))
    cv.rect(57, 11, 67, 18, C("kawara", 1))
    cv.frame(56, 9, 66, 17, C("steel", 1))
    cv.rect(57, 10, 65, 16, C("coolwhite", 4))
    cv.hline(57, 65, 10, C("white", 6))
    cv.rect(58, 12, 61, 15, C("kuro", 1))
    cv.set(59, 13, C("steel", 5))
    cv.set(64, 12, C("teal", 4))

    cv.rect(1, 24, 70, 27, C("kuro", 0))
    cv.hline(2, 69, 24, C("white", 6))
    cv.hline(2, 69, 25, C("tile", 5))
    cv.hline(2, 69, 26, C("tile", 3))
    cv.hline(2, 69, 27, C("kuro", 1))

    # --- 3F & 2F SKY-BLUE & COOL-GREY CERAMIC MOSAIC TILE FACADE (y=28..72) ---
    for y in range(28, 73):
        for x in range(2, 70):
            if (y - 28) % 3 == 0 or (x - 2) % 4 == 0:
                col = C("tile", 4) if x < 62 else C("tile", 3)
            else:
                n = h2(x, y, 91)
                if x >= 63:
                    col = C("tile", 4) if n < 60 else C("kawara", 4)
                elif n < 48:
                    col = C("tile", 6)
                elif n < 78:
                    col = C("coolwhite", 4)
                else:
                    col = C("tile", 5)
            cv.set(x, y, col)
    cv.vline(2, 28, 110, C("kuro", 0))
    cv.vline(69, 28, 110, C("kuro", 0))
    cv.hline(3, 68, 49, C("tile", 2))
    cv.hline(3, 68, 50, C("coolwhite", 5))

    # 3 Guestroom sliding windows per floor with non-repeating curtain layouts across 3F & 2F
    guest_bays = ((6, 19), (29, 42), (51, 64))
    for floor_i, (wy0, wy1) in enumerate(((30, 44), (53, 67))):
        for b_i, (wx0, wx1) in enumerate(guest_bays):
            cv.frame(wx0, wy0, wx1, wy1, C("kuro", 1))
            cv.frame(wx0 + 1, wy0 + 1, wx1 - 1, wy1 - 1, C("steel", 5))
            ix0, ix1 = wx0 + 2, wx1 - 2
            mid = (wx0 + wx1) // 2

            style = (floor_i * 2 + b_i) % 4
            for y in range(wy0 + 2, wy1 - 1):
                for x in range(ix0, ix1 + 1):
                    in_curtain = False
                    is_aqua = False
                    if style == 0:
                        w_c = 3 if y < wy0 + 8 else 2
                        in_curtain = (x < ix0 + w_c) or (x > ix1 - w_c)
                        is_aqua = (x == ix0 + w_c - 1) or (x == ix1 - w_c + 1)
                    elif style == 1:
                        in_curtain = x <= mid - 1 and y < wy1 - 2
                        is_aqua = (x + y) % 2 == 0
                    elif style == 2:
                        in_curtain = (y <= wy0 + 4) or (x >= mid + 1)
                        is_aqua = y == wy0 + 4
                    else:
                        in_curtain = y <= wy0 + 6
                        is_aqua = (x % 3) == 0

                    if in_curtain:
                        if is_aqua:
                            col = C("teal", 4) if y % 2 == 0 else C("glass", 5)
                        else:
                            col = C("white", 6) if (x + y) % 2 == 0 else C("coolwhite", 4)
                    else:
                        if (x - ix0 + y - wy0) == 5:
                            col = C("glass", 6)
                        elif y < wy0 + 8:
                            col = C("glass", 2)
                        else:
                            col = C("navy", 0)
                    cv.set(x, y, col)

            if style in (0, 3):
                cv.rect(ix0 + 3, wy1 - 4, ix0 + 5, wy1 - 2, C("glass", 4))
            cv.vline(mid, wy0 + 1, wy1 - 1, C("steel", 4))
            cv.hline(wx0 + 1, wx1 - 1, wy1 - 3, C("steel", 3))
            cv.hline(wx0 - 1, wx1 + 1, wy1 + 1, C("coolwhite", 4))
            for sy in range(wy1 + 2, min(72, wy1 + 5)):
                cv.set(wx0, sy, C("kawara", 3))
                cv.set(wx1, sy, C("tile", 3))

    # Wall-mounted split-AC outdoor units on brackets + copper/white refrigerant conduits
    for ac_x, ac_y in ((20, 35), (43, 57)):
        cv.vline(ac_x + 1, ac_y + 6, ac_y + 8, C("steel", 2))
        cv.vline(ac_x + 6, ac_y + 6, ac_y + 8, C("steel", 2))
        cv.frame(ac_x, ac_y, ac_x + 7, ac_y + 6, C("steel", 1))
        cv.rect(ac_x + 1, ac_y + 1, ac_x + 6, ac_y + 5, C("coolwhite", 4))
        cv.hline(ac_x + 1, ac_x + 6, ac_y + 1, C("white", 6))
        cv.rect(ac_x + 1, ac_y + 2, ac_x + 4, ac_y + 5, C("kuro", 1))
        cv.set(ac_x + 2, ac_y + 3, C("steel", 4))
        cv.hline(ac_x - 1, ac_x, ac_y + 2, C("white", 6))
        cv.set(ac_x, ac_y + 3, C("aka", 3))
        cv.vline(ac_x + 7, ac_y + 6, ac_y + 11, C("coolwhite", 3))

    # --- RIGHT-WALL VERTICAL PROJECTING SIGN BOX (x=71..78, y=30..75) ---
    for by in (34, 52, 70):
        cv.hline(69, 71, by, C("steel", 4))
        cv.hline(69, 71, by + 1, C("kuro", 0))
    cv.frame(71, 30, 78, 75, C("kuro", 0))
    cv.vline(78, 31, 74, C("blue", 1))
    cv.frame(72, 31, 77, 74, C("steel", 5))
    cv.rect(72, 32, 76, 42, C("white", 6))
    for sy in (34, 35, 36):
        cv.set(73 + (sy % 2), sy, C("red", 4))
        cv.set(75 + (sy % 2), sy, C("red", 3))
    cv.hline(73, 76, 39, C("blue", 4))
    cv.rect(73, 40, 76, 41, C("blue", 3))
    cv.rect(72, 43, 76, 73, C("blue", 2))
    vert_yeo = (
        "01101",
        "10111",
        "10101",
        "10111",
        "10101",
        "01101",
        "00001",
    )
    vert_gwan = (
        "11101",
        "00101",
        "01111",
        "11101",
        "01001",
        "01000",
        "01111",
    )
    draw_bitmap(cv, 72, 45, vert_yeo, {"1": C("white", 6)}, shadow=C("navy", 0))
    draw_bitmap(cv, 72, 56, vert_gwan, {"1": C("white", 6)}, shadow=C("navy", 0))
    cv.hline(73, 75, 68, C("teal", 4))
    cv.hline(73, 75, 70, C("white", 6))

    # --- COBALT-BLUE FASCIA: "대성여관" (y=73..88) ---
    ix0, iy0, ix1, iy1 = draw_beveled_fascia_16(
        cv,
        x0=2,
        y0=73,
        x1=69,
        outer_col=C("navy", 0),
        bevel_hi=C("coolwhite", 5),
        bevel_lo=C("blue", 4),
        bg_main=C("blue", 2),
        bg_sheen=C("blue", 3),
    )

    inn_badge = (
        "0010010010",
        "0100100100",
        "0010010010",
        "0100100100",
        "0000000000",
        "1111111111",
        "1wwwwwwww1",
        "01wwwwww10",
        "0011111100",
        "0000000000",
    )
    draw_bitmap(
        cv,
        6,
        iy0,
        inn_badge,
        {"1": C("white", 6), "w": C("red", 4)},
        shadow=C("navy", 0),
    )

    draw_hangul_row(
        cv,
        x0=20,
        y0=iy0,
        text="대성여관",
        step=11,
        fg=C("white", 6),
        shadow=C("navy", 0),
        clip_x1=ix1,
        clip_y1=iy1,
    )

    # --- 1F RECESSED TILED ENTRANCE ALCOVE AT x=32..47 + POTTED JUNIPERS (y=89..111) ---
    for y in range(89, 110):
        for x in list(range(3, 32)) + list(range(48, 69)):
            if (y - 89) % 4 == 0 or x % 5 == 0:
                cv.set(x, y, C("tile", 2))
            else:
                cv.set(x, y, C("tile", 3 if x < 60 else 2))

    cv.frame(32, 89, 47, 110, C("kuro", 0))
    cv.rect(33, 90, 46, 108, C("tile", 1))
    cv.hline(36, 43, 90, C("white", 6))
    cv.hline(35, 44, 91, C("glass", 5))
    cv.frame(34, 92, 45, 108, C("steel", 5))
    for y in range(93, 108):
        for x in range(35, 45):
            if x in (39, 40):
                col = C("steel", 4 if x == 39 else 3)
            elif y in (100, 101):
                col = C("blue", 3)
            elif (x + y) % 2 == 0:
                col = C("glass", 5) if y < 100 else C("coolwhite", 5)
            else:
                col = C("glass", 4) if y < 100 else C("glass", 6)
            cv.set(x, y, col)
    cv.vline(38, 99, 102, C("white", 6))
    cv.vline(41, 99, 102, C("white", 6))
    cv.rect(32, 109, 47, 111, C("coolwhite", 4))
    cv.hline(33, 46, 109, C("white", 6))
    cv.hline(32, 47, 111, C("pavement", 2))

    # Rate plaque on left pier next to alcove
    cv.frame(26, 92, 30, 99, C("steel", 2))
    cv.rect(27, 93, 29, 98, C("white", 6))
    cv.hline(27, 29, 93, C("blue", 3))
    cv.hline(27, 29, 95, C("tile", 3))
    cv.hline(27, 28, 97, C("red", 3))

    for wx0, wx1 in ((7, 22), (53, 65)):
        cv.frame(wx0, 91, wx1, 102, C("kuro", 1))
        cv.frame(wx0 + 1, 92, wx1 - 1, 101, C("steel", 4))
        for y in range(93, 101):
            for x in range(wx0 + 2, wx1 - 1):
                if (x - wx0) % 3 == 0:
                    cv.set(x, y, C("steel", 5))
                elif y >= 97:
                    cv.set(x, y, C("coolwhite", 4))
                else:
                    cv.set(x, y, C("glass", 3))

    cv.rect(49, 93, 51, 97, C("steel", 4))
    cv.set(50, 94, C("glass", 6))
    cv.vline(50, 98, 108, C("steel", 3))

    for jx in (11, 59):
        cv.frame(jx - 3, 106, jx + 3, 110, C("kawara", 1))
        cv.rect(jx - 2, 107, jx + 2, 109, C("kawara", 3))
        cv.hline(jx - 3, jx + 3, 106, C("kawara", 5))
        draw_shrub_cluster(cv, jx, 103, 3, 3, use_midori=True)
        draw_shrub_cluster(cv, jx, 99, 2, 1, use_midori=False)

    cv.hline(2, 31, 110, C("pavement", 3))
    cv.hline(48, 69, 110, C("pavement", 3))
    cv.hline(2, 31, 111, C("pavement", 1))
    cv.hline(48, 71, 111, C("pavement", 1))

    return cv


# ==============================================================================
# 4. mc-bld-kr-dabang.png — 64x96 (4x6), door dx=1, door_w=2 -> x=16..47
#    Strict cool guard: yellow_bias < -10.0 and warmY == 0.0%
# ==============================================================================
def build_dabang() -> Canvas:
    cv = Canvas(64, 96)

    # 3/4 right-side building shadow return
    cv.rect(60, 5, 62, 94, C("kuro", 1))
    cv.vline(60, 5, 94, C("kuro", 0))

    # --- 3/4 SLATE ROOF (y=2..23) ---
    cv.frame(2, 2, 59, 20, C("kuro", 0))
    cv.hline(3, 58, 3, C("white", 6))
    cv.vline(3, 3, 19, C("coolwhite", 4))
    cv.vline(58, 3, 19, C("coolwhite", 2))

    for y in range(4, 19):
        for x in range(4, 58):
            n = h2(x, y, 107)
            if (x - 4) % 11 == 0 or (y - 4) % 6 == 0:
                col = C("kawara", 2)
            elif n < 55:
                col = C("kawara", 3)
            elif n < 82:
                col = C("tile", 2)
            else:
                col = C("kawara", 4)
            cv.set(x, y, col)
    cv.hline(4, 57, 4, C("kawara", 0))
    cv.vline(4, 4, 18, C("kawara", 1))

    # 1) Blue PE water tank on left roof (x=6..19, y=3..15)
    draw_water_tank_blue(cv, PB, 6, 3, C("kawara", 1))
    cv.hline(19, 26, 14, C("steel", 4))

    # 2) Stainless kitchen / coffee-roaster exhaust hood & duct (x=26..38, y=5..17)
    cv.rect(27, 13, 39, 17, C("kawara", 1))
    cv.frame(26, 12, 37, 16, C("steel", 2))
    cv.rect(27, 13, 36, 15, C("steel", 4))
    cv.rect(28, 6, 34, 12, C("steel", 5))
    cv.hline(28, 35, 5, C("white", 6))
    cv.vline(28, 6, 12, C("white", 6))
    cv.rect(33, 7, 36, 10, C("kuro", 1))
    cv.hline(33, 36, 7, C("steel", 3))

    # 3) Retro VHF/UHF Yagi TV antenna cleanly framed inside right roof (x=42..55, y=4..17)
    cv.hline(46, 52, 16, C("kawara", 1))
    cv.set(47, 15, C("steel", 3))
    cv.set(51, 15, C("steel", 3))
    cv.vline(49, 4, 16, C("kuro", 1))
    cv.vline(48, 4, 15, C("steel", 6))
    # Horizontal Yagi boom & fishbone dipole elements
    cv.hline(43, 54, 7, C("steel", 5))
    for dx_el, half_h in ((44, 2), (47, 2), (50, 1), (53, 1)):
        cv.vline(dx_el, 7 - half_h, 7 + half_h, C("coolwhite", 5))
    cv.set(48, 7, C("white", 6))

    # Sculpted granite & slate cornice (y=20..23)
    cv.rect(1, 20, 60, 23, C("kuro", 0))
    cv.hline(2, 59, 20, C("white", 6))
    cv.hline(2, 59, 21, C("coolwhite", 4))
    cv.hline(2, 59, 22, C("kawara", 3))
    cv.hline(2, 59, 23, C("kuro", 1))

    # --- 2F DARK CLINKER-BRICK & SLATE MASONRY + GRANITE QUOINS (y=24..51) ---
    def draw_clinker_wall(x0: int, y0: int, x1: int, y1: int) -> None:
        for y in range(y0, y1 + 1):
            row_i = (y - y0) // 3
            is_h_mortar = (y - y0) % 3 == 0
            for x in range(x0, x1 + 1):
                is_v_mortar = ((x + (row_i % 2) * 3) % 6) == 0
                if is_h_mortar or is_v_mortar:
                    col = C("kawara", 4 if x < 50 else 3)
                else:
                    n = h2(x // 2, row_i, 131)
                    if n < 30:
                        col = C("kawara", 2)
                    elif n < 56:
                        col = C("brick", 0)
                    elif n < 76:
                        col = C("aka", 1)
                    elif n < 90:
                        col = C("brick", 1)
                    else:
                        col = C("aka", 2)
                cv.set(x, y, col)

    draw_clinker_wall(2, 24, 59, 51)
    cv.vline(2, 24, 94, C("kuro", 0))
    cv.vline(59, 24, 94, C("kuro", 0))

    for q_idx, qy in enumerate(range(24, 50, 4)):
        lw = 5 if q_idx % 2 == 0 else 3
        rw = 5 if q_idx % 2 == 1 else 3
        cv.rect(3, qy, 3 + lw - 1, min(49, qy + 2), C("coolwhite", 4))
        cv.hline(3, 3 + lw - 1, qy, C("white", 6))
        cv.rect(58 - rw + 1, qy, 58, min(49, qy + 2), C("coolwhite", 3))
        cv.hline(58 - rw + 1, 58, qy, C("coolwhite", 5))
    cv.hline(3, 58, 50, C("coolwhite", 5))
    cv.hline(3, 58, 51, C("coolwhite", 3))

    # 2 Arched Retro Dabang Windows (x=9..28 and x=33..52, y=25..47)
    for w_idx, (wx0, wx1) in enumerate(((9, 28), (33, 52))):
        cv.rect(wx0, 28, wx1, 47, C("coolwhite", 4))
        cv.rect(wx0 + 1, 26, wx1 - 1, 27, C("coolwhite", 4))
        cv.rect(wx0 + 3, 25, wx1 - 3, 25, C("coolwhite", 5))
        mid = (wx0 + wx1) // 2
        cv.rect(mid - 1, 24, mid + 1, 26, C("white", 6))

        ix0, ix1 = wx0 + 2, wx1 - 2
        cv.rect(ix0, 29, ix1, 47, C("kuro", 0))
        cv.rect(ix0 + 1, 27, ix1 - 1, 28, C("kuro", 0))
        for y in range(28, 47):
            for x in range(ix0 + 1, ix1):
                if y == 28 and (x <= ix0 + 1 or x >= ix1 - 1):
                    continue
                scallop = 32 + ((x - ix0) // 2) % 2
                if y <= scallop:
                    if y == scallop:
                        col = C("white", 6)
                    elif ((x - ix0) // 2) % 2 == 0:
                        col = C("teal", 4 if y < 31 else 3)
                    else:
                        col = C("blue", 4 if y < 31 else 3)
                else:
                    if (x - ix0 + y - 33) in (4, 5):
                        col = C("glass", 5)
                    elif y < 41:
                        col = C("glass", 2)
                    else:
                        col = C("navy", 1)
                cv.set(x, y, col)

        lx = mid - 3 if w_idx == 0 else mid + 3
        cv.vline(lx, 32, 34, C("kuro", 1))
        cv.rect(lx - 1, 35, lx + 1, 37, C("white", 6))
        cv.set(lx - 1, 37, C("glass", 6))
        cv.set(lx + 1, 37, C("glass", 6))

        cv.rect(ix0 + 1, 42, ix0 + 4, 46, C("blue", 3))
        cv.hline(ix0 + 1, ix0 + 4, 42, C("blue", 4))
        cv.rect(ix1 - 4, 42, ix1 - 1, 46, C("blue", 2))
        cv.hline(ix0 + 5, ix1 - 5, 44, C("coolwhite", 5))
        cv.set(mid, 43, C("white", 6))
        draw_shrub_cluster(cv, ix1 - 3 if w_idx == 0 else ix0 + 3, 43, 2, 1, use_midori=False)

        cv.vline(mid, 28, 46, C("kuro", 1))
        cv.hline(ix0 + 1, ix1 - 1, 38, C("kuro", 1))
        cv.hline(wx0 - 1, wx1 + 1, 48, C("white", 6))
        cv.hline(wx0 - 1, wx1 + 1, 49, C("coolwhite", 3))

    # --- DEEP-NAVY FASCIA: STEAMING TEACUP + "청솔다방" (y=52..67) ---
    ix0, iy0, ix1, iy1 = draw_beveled_fascia_16(
        cv,
        x0=2,
        y0=52,
        x1=59,
        outer_col=C("navy", 0),
        bevel_hi=C("coolwhite", 5),
        bevel_lo=C("coolwhite", 3),
        bg_main=C("navy", 1),
        bg_sheen=C("navy", 3),
    )

    teacup_rows = (
        "00s00s000",
        "0s00s0000",
        "00s00s000",
        "111111100",
        "1wwwww111",
        "1wwwww101",
        "01www1110",
        "001110000",
        "111111110",
    )
    draw_bitmap(
        cv,
        5,
        iy0,
        teacup_rows,
        {
            "1": C("white", 6),
            "w": C("coolwhite", 4),
            "s": C("teal", 5),
        },
        shadow=C("navy", 0),
    )

    draw_hangul_row(
        cv,
        x0=16,
        y0=iy0,
        text="청솔다방",
        step=10,
        fg=C("white", 6),
        shadow=C("navy", 0),
        clip_x1=ix1,
        clip_y1=iy1,
    )

    # --- STRIPED NAVY/WHITE AWNING (x=1..48, y=68..72) + STAIRWELL LINTEL (x=49..59) ---
    for y in range(68, 73):
        for x in range(1, 49):
            stripe = ((x - 1) // 4) % 2 == 0
            if y == 72:
                if x % 2 == 0:
                    cv.set(x, y, C("navy", 2) if stripe else C("white", 6))
                else:
                    cv.set(x, y, C("kuro", 0))
            else:
                if stripe:
                    cv.set(x, y, C("navy", 3 if y <= 69 else 2))
                else:
                    cv.set(x, y, C("white", 6 if y <= 69 else 5))
    cv.vline(1, 68, 72, C("navy", 0))
    cv.vline(48, 68, 72, C("navy", 0))

    draw_clinker_wall(49, 68, 58, 72)
    cv.hline(49, 58, 68, C("coolwhite", 5))
    cv.hline(49, 58, 72, C("white", 6))

    # --- 1F MENU SHOWCASE, ENTRANCE AT x=16..47, RIGHT STAIRWELL DOOR (y=73..95) ---
    draw_clinker_wall(3, 73, 15, 93)
    draw_clinker_wall(48, 73, 58, 93)
    cv.rect(3, 90, 15, 93, C("coolwhite", 3))
    cv.hline(3, 15, 90, C("coolwhite", 5))

    # 1) LEFT (x=4..14, y=75..88): Glass Menu Display Case
    cv.frame(4, 75, 14, 88, C("steel", 2))
    cv.frame(5, 76, 13, 87, C("steel", 5))
    cv.rect(6, 77, 12, 86, C("coolwhite", 5))
    cv.hline(6, 12, 77, C("navy", 2))
    cv.hline(6, 12, 82, C("steel", 4))
    cv.rect(7, 79, 8, 81, C("white", 6))
    cv.rect(10, 79, 11, 81, C("teal", 4))
    cv.rect(7, 84, 8, 85, C("blue", 4))
    cv.rect(10, 84, 11, 85, C("pink", 4))
    cv.set(10, 83, C("white", 6))

    # 2) CENTER (x=16..47): 1F Dabang Entrance (Strictly dx=1, door_w=2!)
    cv.frame(16, 73, 47, 93, C("kuro", 0))
    cv.rect(17, 74, 46, 92, C("coolwhite", 4))
    cv.frame(18, 74, 45, 77, C("steel", 2))
    for x in range(19, 45):
        cv.set(x, 75, C("teal", 4) if (x % 6) in (0, 1) else C("glass", 4))
        cv.set(x, 76, C("blue", 4) if (x % 6) in (3, 4) else C("glass", 3))
    cv.set(22, 75, C("white", 6))
    cv.set(38, 75, C("white", 6))

    for dx0, dx1 in ((18, 31), (32, 45)):
        cv.frame(dx0, 78, dx1, 92, C("kuro", 1))
        cv.frame(dx0 + 1, 79, dx1 - 1, 91, C("steel", 4))
        for y in range(80, 91):
            for x in range(dx0 + 2, dx1 - 1):
                if y >= 87:
                    cv.set(x, y, C("teal", 4) if x % 2 == 0 else C("coolwhite", 5))
                elif (x - dx0 + y - 80) in (3, 4):
                    cv.set(x, y, C("glass", 6))
                elif y < 84:
                    cv.set(x, y, C("glass", 3))
                else:
                    cv.set(x, y, C("navy", 2))
        cv.hline(dx0 + 1, dx1 - 1, 85, C("white", 6))
        cv.hline(dx0 + 1, dx1 - 1, 86, C("steel", 5))

    cv.rect(16, 92, 47, 95, C("coolwhite", 4))
    cv.hline(17, 46, 92, C("white", 6))
    cv.rect(21, 92, 42, 93, C("navy", 2))
    cv.hline(22, 41, 92, C("blue", 4))
    cv.hline(16, 47, 95, C("pavement", 2))

    # 3) RIGHT (x=48..58): Upstairs Stairwell Entry Door + Mailboxes & Utility Meter
    cv.frame(48, 74, 50, 78, C("steel", 2))
    cv.set(49, 75, C("glass", 6))
    cv.set(49, 76, C("white", 6))
    cv.set(49, 77, C("steel", 4))
    cv.rect(48, 80, 50, 82, C("teal", 3))
    cv.set(49, 81, C("white", 6))
    cv.rect(48, 84, 50, 86, C("blue", 3))
    cv.set(49, 85, C("white", 6))

    cv.frame(51, 74, 58, 93, C("kuro", 0))
    cv.rect(52, 75, 57, 92, C("tile", 3))
    cv.vline(52, 75, 92, C("tile", 4))
    cv.frame(53, 77, 56, 84, C("steel", 2))
    cv.rect(54, 78, 55, 83, C("glass", 4))
    cv.set(54, 82, C("kawara", 2))
    cv.set(55, 80, C("kawara", 2))
    cv.set(53, 87, C("white", 6))
    cv.rect(51, 93, 58, 94, C("coolwhite", 4))

    cv.hline(2, 15, 94, C("pavement", 3))
    cv.hline(2, 15, 95, C("pavement", 1))
    cv.hline(48, 60, 95, C("pavement", 1))

    return cv


def main() -> int:
    specs = (
        ("mc-bld-kr-nonghyup.png", (96, 112), 40, 0.0, 2.5, build_nonghyup),
        ("mc-bld-kr-guncheong.png", (112, 128), 40, 0.0, 2.5, build_guncheong),
        ("mc-bld-kr-yeogwan.png", (80, 112), 38, 0.0, 2.5, build_yeogwan),
        ("mc-bld-kr-dabang.png", (64, 96), 38, -10.0, 0.0, build_dabang),
    )

    for filename, expected_sz, min_colors, max_bias, max_wy, builder in specs:
        cv = builder()
        assert (cv.w, cv.h) == expected_sz, f"{filename}: got {(cv.w, cv.h)}, expected {expected_sz}"
        rep = save_and_verify(cv.img, filename, max_bias=max_bias)
        bias, wy = color_temp_stats(cv.img)
        assert rep.unique_colors >= min_colors, (
            f"{filename}: unique_colors={rep.unique_colors} < {min_colors}"
        )
        assert wy <= max_wy + 1e-9, f"{filename}: warmY={wy:.2f}% > {max_wy:.2f}%"

    print("ALL 4 EUPNAE BUILDINGS (1..4) VERIFIED OK.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
