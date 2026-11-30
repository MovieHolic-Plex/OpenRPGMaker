#!/usr/bin/env python3
"""Worker W02: Busan Coastal Harbor & Hillside Neighbourhood (부산 항구·산복도로) 18 Cool-Palette Sprites.

Generates 7 coastal/hillside buildings, 8 harbor/hillside props & boats, and 3 low-contrast
coastal ground/water/retaining-wall tiles:
  1. mc-bld-kr-fishmarket.png       (112x112, 7x7, door_dx=2, door_w=3) - 수산시장
  2. mc-bld-kr-hoehouse.png         (80x112,  5x7, door_dx=2, door_w=1) - 활어횟집
  3. mc-bld-kr-driedfish.png        (64x80,   4x5, door_dx=1, door_w=2) - 건어물점
  4. mc-bld-kr-oceancafe.png        (80x96,   5x6, door_dx=2, door_w=1) - 바다카페
  5. mc-bld-kr-ferryterm.png        (112x128, 7x8, door_dx=2, door_w=3) - 연안부두
  6. mc-bld-kr-hillhouse-A.png      (64x80,   4x5, door_dx=1, door_w=2) - 산복도로 하늘색 슬래브집
  7. mc-bld-kr-hillhouse-B.png      (64x96,   4x6, door_dx=1, door_w=2) - 산복도로 민트 2층 계단집
  8. mc-prop-kr-fishing-boat-r.png  (80x32,   5x2) - 정박 연안 소형 어선
  9. mc-prop-kr-trawler-l.png       (96x32,   6x2) - 정박 중형 채낚기 어선
 10. mc-prop-kr-tetrapod-pair.png   (48x32,   3x2) - 해안 방파제 테트라포드
 11. mc-prop-kr-mooring-bitt.png    (32x16,   2x1) - 부두 주철 계선주
 12. mc-prop-kr-fish-tank-blue.png  (32x32,   2x2) - 수산시장 파란 활어수조
 13. mc-prop-kr-icebox-stack.png    (32x32,   2x2) - 스티로폼 어상자 더미
 14. mc-prop-kr-lighthouse-red.png  (32x64,   2x4) - 방파제 빨간 등대
 15. mc-prop-kr-hill-railing.png    (32x16,   2x1) - 산복도로 안전난간
 16. mc-prop-kr-quay-stone.png      (32x32,   2x2, terrain low-contrast) - 부두 화강석 안벽 바닥
 17. mc-prop-kr-sea-water.png       (32x32,   2x2, terrain low-contrast) - 남항 코발트 바닷물
 18. mc-prop-kr-hill-wall.png       (32x32,   2x2, terrain low-contrast) - 산복도로 화강석 옹벽
"""
from __future__ import annotations

import math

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


def draw_glass_door(cv: Canvas, x0: int, y0: int, x1: int, y1: int, trim_ramp: str = "steel") -> None:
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
            elif y < y0 + 6:
                col = PB.c("coolwhite", 4)
            else:
                col = PB.c("glass", 3)
            cv.set(x, y, col)
    cv.vline(mid - 2, y0 + 8, y0 + 13, PB.c("white", 6))
    cv.vline(mid + 3, y0 + 8, y0 + 13, PB.c("white", 6))


def build_fishmarket() -> Image.Image:
    """112x112 (7x7, door_dx=2, door_w=3 -> x=32..79) 부산 자갈치풍 남항 수산시장."""
    cv = Canvas(112, 112)
    cv.rect(108, 8, 110, 109, PB.c("kuro", 1))
    # Iconic Busan seagull-wave vaulted blue-metal 3/4 roof (y=2..34)
    for x in range(2, 108):
        wave = int(3.0 * math.sin((x - 2) * math.pi * 3.0 / 105.0))
        top_y = 5 - wave
        cv.vline(x, top_y, 33, PB.c("blue", 4 if wave >= 0 else 3))
        cv.set(x, top_y, PB.c("kuro", 0))
        cv.set(x, top_y + 1, PB.c("white", 6))
        cv.set(x, top_y + 2, PB.c("blue", 5))
        if (x - 2) % 6 == 0:
            cv.vline(x, top_y + 3, 32, PB.c("blue", 2))
        cv.set(x, 33, PB.c("coolwhite", 5))
        cv.set(x, 34, PB.c("kuro", 0))
    cv.vline(2, 5, 110, PB.c("kuro", 0))
    cv.vline(107, 5, 110, PB.c("kuro", 0))

    # Silver-granite & marine-tile upper facade (y=35..109)
    cv.rect(3, 35, 106, 109, PB.c("coolwhite", 4))
    for wx in (8, 32, 56, 80):
        draw_cool_window(cv, PB, wx, 38, wx + 18, 54, lit_teal=True)

    # Grand Cobalt Sign (y=58..75) -> 수산시장
    draw_hangul_sign(cv, PB, 12, 58, 97, 75, "수산시장", "blue", bg_idx=2, trim_col=PB.c("white", 6))

    # Blue/white market awning (y=76..81)
    for x in range(3, 107):
        cv.vline(x, 76, 80, PB.c("blue", 3) if ((x - 3) // 5) % 2 == 0 else PB.c("coolwhite", 5))
    cv.hline(3, 106, 81, PB.c("navy", 0))

    # Left & Right live-fish tank bays + Wide central arcade opening dx=2..4 (x=32..79)
    for sx in (6, 82):
        cv.frame(sx, 83, sx + 22, 107, PB.c("navy", 0))
        cv.rect(sx + 1, 84, sx + 21, 95, PB.c("glass", 4))
        cv.rect(sx + 1, 96, sx + 21, 106, PB.c("blue", 3))
        cv.hline(sx + 2, sx + 20, 96, PB.c("white", 6))
        # Silver fish silhouettes in tank
        cv.hline(sx + 5, sx + 9, 90, PB.c("white", 6))
        cv.hline(sx + 13, sx + 18, 92, PB.c("coolwhite", 5))

    draw_glass_door(cv, 32, 82, 79, 109, "blue")
    cv.rect(2, 109, 107, 111, PB.c("kawara", 2))
    cv.rect(32, 109, 79, 111, PB.c("coolwhite", 4))
    return cv.img


def build_hoehouse() -> Image.Image:
    """80x112 (5x7, door_dx=2, door_w=1 -> x=32..47) 3층 활어횟집."""
    cv = Canvas(80, 112)
    sh = draw_roof_slab(cv, PB, 2, 2, 75, 27, slab_ramp="tile", slab_idx=3, parapet_ramp="coolwhite")
    draw_water_tank_blue(cv, PB, 8, 4, sh)
    draw_ac_unit(cv, PB, 26, 8, sh)
    draw_ac_unit(cv, PB, 50, 8, sh)

    # Porcelain coolwhite tile facade y=28..109
    cv.rect(2, 28, 75, 109, PB.c("coolwhite", 4))
    for y in range(29, 108, 5):
        cv.hline(3, 74, y, PB.c("coolwhite", 3))
    cv.vline(2, 28, 110, PB.c("kuro", 0))
    cv.vline(75, 28, 110, PB.c("kuro", 0))

    # 3F & 2F Ocean-view dining hall panoramic windows
    for wy in (32, 50):
        draw_cool_window(cv, PB, 7, wy, 36, wy + 13, lit_teal=True)
        draw_cool_window(cv, PB, 41, wy, 70, wy + 13, lit_teal=True)
        cv.hline(3, 74, wy + 15, PB.c("tile", 4))

    # Sign (y=67..83) -> 활어횟집
    draw_hangul_sign(cv, PB, 5, 67, 72, 83, "활어횟집", "navy", bg_idx=2, trim_col=PB.c("blue", 5))

    # 1F Illuminated Blue Aquariums on both sides of entrance dx=2 (x=32..47)
    for ax in (6, 50):
        cv.frame(ax, 86, ax + 22, 107, PB.c("navy", 0))
        cv.rect(ax + 1, 87, ax + 21, 98, PB.c("glass", 5))
        cv.hline(ax + 2, ax + 20, 89, PB.c("white", 6))
        cv.rect(ax + 1, 99, ax + 21, 106, PB.c("blue", 3))
        cv.set(ax + 6, 94, PB.c("white", 6))
        cv.set(ax + 14, 92, PB.c("white", 6))

    draw_glass_door(cv, 32, 85, 47, 109, "blue")
    cv.rect(2, 109, 75, 111, PB.c("kawara", 2))
    cv.rect(32, 109, 47, 111, PB.c("coolwhite", 4))
    return cv.img


def build_driedfish() -> Image.Image:
    """64x80 (4x5, door_dx=1, door_w=2 -> x=16..47) 남포 건어물점."""
    cv = Canvas(64, 80)
    sh = draw_roof_slab(cv, PB, 2, 2, 59, 22, slab_ramp="kawara", slab_idx=3, parapet_ramp="steel")
    draw_ac_unit(cv, PB, 8, 6, sh)
    # Rooftop squid/anchovy drying mesh rack
    cv.frame(30, 5, 53, 16, PB.c("steel", 4))
    cv.rect(31, 6, 52, 15, PB.c("tile", 5))
    for rx in range(33, 51, 3):
        cv.vline(rx, 7, 14, PB.c("white", 6))

    cv.rect(2, 23, 59, 77, PB.c("steel", 5))
    cv.vline(2, 23, 78, PB.c("kuro", 0))
    cv.vline(59, 23, 78, PB.c("kuro", 0))

    draw_hangul_sign(cv, PB, 4, 25, 57, 41, "건어물점", "navy", bg_idx=1, trim_col=PB.c("coolwhite", 5))
    for x in range(3, 59):
        cv.vline(x, 42, 46, PB.c("navy", 2) if ((x - 3) // 4) % 2 == 0 else PB.c("coolwhite", 5))

    # Hanging dried squid & silver anchovy boxes flanking door dx=1..2 (x=17..45)
    for sx in (5, 47):
        cv.frame(sx, 50, sx + 9, 75, PB.c("steel", 2))
        cv.rect(sx + 1, 51, sx + 8, 61, PB.c("kuro", 2))
        for dx in (2, 5, 7):
            cv.vline(sx + dx, 52, 59, PB.c("coolwhite", 5))
        cv.rect(sx + 1, 63, sx + 8, 74, PB.c("blue", 3))
        cv.hline(sx + 1, sx + 8, 68, PB.c("white", 6))

    draw_glass_door(cv, 17, 48, 45, 77, "steel")
    cv.rect(2, 77, 59, 79, PB.c("kawara", 2))
    cv.rect(17, 77, 45, 79, PB.c("coolwhite", 4))
    return cv.img


def build_oceancafe() -> Image.Image:
    """80x96 (5x6, door_dx=2, door_w=1 -> x=32..47) 광안 루프탑 바다카페."""
    cv = Canvas(80, 96)
    sh = draw_roof_slab(cv, PB, 2, 2, 75, 26, slab_ramp="tile", slab_idx=4, parapet_ramp="coolwhite")
    # Rooftop ocean terrace blue parasols & white tables
    for px in (16, 52):
        cv.rect(px - 5, 6, px + 7, 13, PB.c("blue", 4))
        cv.hline(px - 4, px + 6, 6, PB.c("white", 6))
        cv.vline(px + 1, 14, 19, PB.c("steel", 3))
        cv.rect(px - 2, 17, px + 4, 20, PB.c("white", 6))
    # Glass rooftop balustrade
    cv.hline(4, 73, 21, PB.c("glass", 5))

    # Crisp Marine White & Cobalt Facade y=27..93
    cv.rect(2, 27, 75, 93, PB.c("coolwhite", 5))
    cv.vline(2, 27, 94, PB.c("kuro", 0))
    cv.vline(75, 27, 94, PB.c("kuro", 0))
    cv.rect(3, 27, 6, 92, PB.c("blue", 4))
    cv.rect(71, 27, 74, 92, PB.c("blue", 4))

    # 2F Floor-to-ceiling ocean glass windows (y=31..49)
    draw_cool_window(cv, PB, 9, 31, 36, 48)
    draw_cool_window(cv, PB, 41, 31, 68, 48)

    # Sign (y=52..68) -> 바다카페
    draw_hangul_sign(cv, PB, 7, 52, 70, 68, "바다카페", "blue", bg_idx=3, trim_col=PB.c("white", 6))

    # 1F Cafe windows & center door dx=2 (x=32..47)
    draw_cool_window(cv, PB, 9, 72, 28, 89, lit_teal=True)
    draw_cool_window(cv, PB, 49, 72, 68, 89, lit_teal=True)
    draw_glass_door(cv, 32, 71, 47, 93, "blue")

    cv.rect(2, 93, 75, 95, PB.c("tile", 2))
    cv.rect(32, 93, 47, 95, PB.c("coolwhite", 5))
    return cv.img


def build_ferryterm() -> Image.Image:
    """112x128 (7x8, door_dx=2, door_w=3 -> x=32..79) 부산항 연안부두 여객터미널."""
    cv = Canvas(112, 128)
    sh = draw_roof_slab(cv, PB, 2, 8, 107, 34, slab_ramp="tile", slab_idx=3, parapet_ramp="coolwhite")
    # Control radar tower on roof center (x=44..66, y=1..18)
    cv.frame(44, 4, 66, 18, PB.c("kuro", 0))
    cv.rect(45, 5, 65, 17, PB.c("coolwhite", 5))
    cv.rect(47, 8, 63, 13, PB.c("glass", 3))
    cv.vline(55, 0, 4, PB.c("steel", 5))
    cv.hline(51, 59, 1, PB.c("white", 6))
    draw_ac_unit(cv, PB, 12, 13, sh)
    draw_ac_unit(cv, PB, 80, 13, sh)

    # Curtain-wall marine terminal facade y=35..125
    cv.rect(2, 35, 107, 125, PB.c("coolwhite", 4))
    cv.vline(2, 35, 126, PB.c("kuro", 0))
    cv.vline(107, 35, 126, PB.c("kuro", 0))
    for wy in (39, 59):
        for wx in (7, 31, 55, 79):
            draw_cool_window(cv, PB, wx, wy, wx + 20, wy + 15)
        cv.hline(3, 106, wy + 17, PB.c("blue", 3))

    # Sign (y=78..95) -> 연안부두
    draw_hangul_sign(cv, PB, 14, 78, 95, 95, "연안부두", "navy", bg_idx=2, trim_col=PB.c("white", 6))

    draw_cool_window(cv, PB, 7, 99, 28, 120, lit_teal=True)
    draw_cool_window(cv, PB, 81, 99, 102, 120, lit_teal=True)
    draw_glass_door(cv, 32, 97, 79, 125, "blue")

    cv.rect(2, 125, 107, 127, PB.c("navy", 1))
    cv.rect(32, 125, 79, 127, PB.c("coolwhite", 5))
    return cv.img


def build_hillhouse_a() -> Image.Image:
    """64x80 (4x5, door_dx=1, door_w=2 -> x=16..47, roof:empty) 감천·산복도로 하늘색 슬래브 단독주택."""
    cv = Canvas(64, 80)
    # Flat green-teal waterproof slab roof (clean center for roofScene + blue water tank on corner!)
    sh = draw_roof_slab(cv, PB, 2, 2, 59, 24, slab_ramp="teal", slab_idx=2, parapet_ramp="coolwhite")
    draw_water_tank_blue(cv, PB, 6, 4, sh)

    # Pastel sky-blue painted stucco wall (Gamcheon/Yeongdo signature!) y=25..77
    cv.rect(2, 25, 59, 77, PB.c("blue", 5))
    for y in range(26, 68):
        for x in range(3, 58):
            if h2(x, y, 53) < 20:
                cv.set(x, y, PB.c("coolwhite", 4))
    # Granite stone base plinth y=66..77
    for y in range(66, 77):
        for x in range(3, 58):
            cv.set(x, y, PB.c("kawara", 3 if (x // 6 + y // 4) % 2 == 0 else 4))
    cv.vline(2, 25, 78, PB.c("kuro", 0))
    cv.vline(59, 25, 78, PB.c("kuro", 0))
    cv.hline(3, 58, 25, PB.c("white", 6))

    # Left & Rightbarred Korean aluminum windows + Center Classic Korean Blue Steel Gate (dx=1..2, x=20..43)
    draw_cool_window(cv, PB, 6, 36, 17, 54)
    draw_cool_window(cv, PB, 45, 36, 56, 54)

    # Iconic Korean royal-blue embossed steel gate (x=20..43, y=42..77)
    cv.frame(20, 42, 43, 77, PB.c("navy", 0))
    cv.rect(21, 43, 42, 76, PB.c("blue", 3))
    cv.vline(31, 43, 76, PB.c("navy", 1))
    cv.vline(32, 43, 76, PB.c("blue", 5))
    cv.frame(23, 46, 29, 56, PB.c("blue", 5))
    cv.frame(34, 46, 40, 56, PB.c("blue", 5))
    cv.frame(23, 60, 29, 72, PB.c("blue", 2))
    cv.frame(34, 60, 40, 72, PB.c("blue", 2))
    # Gas meter & flower pots beside gate
    cv.rect(46, 68, 53, 75, PB.c("teal", 3))
    cv.rect(47, 65, 52, 68, PB.c("green", 3))

    cv.rect(2, 77, 59, 79, PB.c("kawara", 2))
    cv.rect(20, 77, 43, 79, PB.c("coolwhite", 4))
    return cv.img


def build_hillhouse_b() -> Image.Image:
    """64x96 (4x6, door_dx=1, door_w=2 -> x=16..47, roof:empty) 산복도로 민트·화이트 2층 계단집."""
    cv = Canvas(64, 96)
    sh = draw_roof_slab(cv, PB, 2, 2, 59, 24, slab_ramp="kawara", slab_idx=3, parapet_ramp="coolwhite")
    draw_ac_unit(cv, PB, 40, 6, sh)

    # 2F Coolwhite & 1F Mint-Teal two-tone hillside house y=25..93
    cv.rect(2, 25, 59, 56, PB.c("coolwhite", 4))
    cv.rect(2, 57, 59, 93, PB.c("teal", 4))
    cv.hline(3, 58, 56, PB.c("white", 6))
    cv.vline(2, 25, 94, PB.c("kuro", 0))
    cv.vline(59, 25, 94, PB.c("kuro", 0))

    # Exterior steel staircase on left side (x=4..14, y=38..88) — classic Busan hillside detail!
    for step in range(9):
        sx = 4 + step
        sy = 54 + step * 3
        cv.hline(sx, min(14, sx + 4), sy, PB.c("steel", 5))
        cv.hline(sx, min(14, sx + 4), sy + 1, PB.c("steel", 2))
        cv.vline(sx, sy - 5, sy, PB.c("blue", 3))

    # 2F windows
    draw_cool_window(cv, PB, 16, 31, 33, 47)
    draw_cool_window(cv, PB, 38, 31, 55, 47)

    # 1F Center Entrance dx=1..2 (x=20..43, y=62..93) + Right window
    draw_cool_window(cv, PB, 46, 64, 56, 80)
    draw_glass_door(cv, 20, 62, 43, 93, "teal")

    cv.rect(2, 93, 59, 95, PB.c("kawara", 2))
    cv.rect(20, 93, 43, 95, PB.c("coolwhite", 4))
    return cv.img


def build_fishing_boat_r() -> Image.Image:
    """80x32 (5x2) Moored Korean white/cobalt coastal fishing boat facing right."""
    cv = Canvas(80, 32)
    # Dark water shadow / waterline wake
    cv.rect(6, 26, 74, 29, PB.c("navy", 0))
    cv.hline(10, 72, 29, PB.c("blue", 5))
    # White fiberglass hull tapering to bow at right (x=5..75, y=14..26)
    for y in range(15, 26):
        bow_x = 76 - (y - 15) // 2
        stern_x = 5 + (y - 15) // 3
        col = PB.c("blue", 3) if y >= 22 else (PB.c("coolwhite", 5) if y <= 17 else PB.c("coolwhite", 4))
        cv.hline(stern_x, bow_x, y, col)
        cv.set(stern_x, y, PB.c("navy", 0))
        cv.set(bow_x, y, PB.c("navy", 0))
    cv.hline(6, 75, 14, PB.c("blue", 4))
    # Deck & wheelhouse cabin (x=28..52, y=4..15)
    cv.rect(10, 12, 66, 15, PB.c("teal", 3))
    cv.frame(28, 4, 52, 14, PB.c("navy", 0))
    cv.rect(29, 5, 51, 8, PB.c("white", 6))
    cv.rect(29, 9, 51, 13, PB.c("coolwhite", 4))
    cv.rect(42, 8, 50, 12, PB.c("glass", 3))
    cv.rect(31, 8, 39, 12, PB.c("glass", 2))
    # Mast & squid-fishing lamp rail + red lifebuoy
    cv.vline(38, 0, 4, PB.c("steel", 5))
    cv.hline(16, 62, 2, PB.c("steel", 4))
    for lx in range(18, 62, 8):
        cv.set(lx, 3, PB.c("white", 6))
    cv.frame(33, 16, 37, 20, PB.c("red", 4))
    return cv.img


def build_trawler_l() -> Image.Image:
    """96x32 (6x2) Moored medium navy-steel fishing trawler facing left."""
    cv = Canvas(96, 32)
    cv.rect(6, 26, 90, 29, PB.c("navy", 0))
    cv.hline(8, 88, 29, PB.c("blue", 5))
    for y in range(14, 26):
        bow_x = 4 + (y - 14) // 2
        stern_x = 91 - (y - 14) // 4
        col = PB.c("aka", 2) if y >= 23 else (PB.c("navy", 3) if y >= 18 else PB.c("coolwhite", 4))
        cv.hline(bow_x, stern_x, y, col)
        cv.set(bow_x, y, PB.c("navy", 0))
        cv.set(stern_x, y, PB.c("navy", 0))
    # Deck fish holds & bridge cabin (x=34..62, y=3..14)
    cv.rect(14, 12, 86, 14, PB.c("steel", 4))
    cv.frame(34, 3, 62, 14, PB.c("kuro", 0))
    cv.rect(35, 4, 61, 7, PB.c("coolwhite", 5))
    cv.rect(35, 8, 61, 13, PB.c("coolwhite", 3))
    cv.rect(36, 8, 46, 11, PB.c("glass", 3))
    cv.vline(52, 0, 4, PB.c("steel", 5))
    cv.hline(48, 56, 1, PB.c("white", 6))
    # Aft crane & stacked blue fish crates on rear deck (x=66..84)
    cv.vline(70, 5, 13, PB.c("blue", 4))
    cv.rect(74, 9, 84, 13, PB.c("blue", 3))
    return cv.img


def build_tetrapod_pair() -> Image.Image:
    """48x32 (3x2) Concrete coastal breakwater tetrapods (two interlocking 4-legged blocks)."""
    cv = Canvas(48, 32)
    cv.rect(4, 25, 44, 29, PB.c("navy", 0))
    for cx, cy in ((15, 16), (33, 15)):
        # Top vertical pod
        cv.rect(cx - 3, cy - 11, cx + 3, cy, PB.c("coolwhite", 4))
        cv.hline(cx - 2, cx + 2, cy - 11, PB.c("white", 6))
        # Left leg
        for k in range(10):
            cv.rect(cx - 3 - k, cy - 1 + k // 2, cx + 1 - k, cy + 4 + k // 2, PB.c("coolwhite", 3))
        # Right leg
        for k in range(10):
            cv.rect(cx - 1 + k, cy - 1 + k // 2, cx + 3 + k, cy + 4 + k // 2, PB.c("steel", 4))
        # Front center leg
        cv.rect(cx - 4, cy + 1, cx + 4, cy + 10, PB.c("steel", 5))
        cv.frame(cx - 4, cy + 1, cx + 4, cy + 10, PB.c("kuro", 1))
    return cv.img


def build_mooring_bitt() -> Image.Image:
    """32x16 (2x1) Cast-iron twin quay mooring bitt with blue hawser rope."""
    cv = Canvas(32, 16)
    cv.rect(4, 12, 28, 14, PB.c("kuro", 1))
    cv.frame(4, 9, 27, 13, PB.c("kuro", 0))
    cv.rect(5, 10, 26, 12, PB.c("steel", 3))
    for px in (8, 20):
        cv.frame(px, 3, px + 5, 10, PB.c("kuro", 0))
        cv.rect(px + 1, 4, px + 4, 9, PB.c("steel", 2))
        cv.hline(px + 1, px + 4, 3, PB.c("steel", 5))
    # Figure-8 coiled blue mooring rope
    cv.hline(7, 25, 7, PB.c("blue", 4))
    cv.hline(7, 25, 8, PB.c("blue", 3))
    return cv.img


def build_fish_tank_blue() -> Image.Image:
    """32x32 (2x2) Korean blue FRP outdoor seafood live-fish tank."""
    cv = Canvas(32, 32)
    cv.rect(4, 26, 29, 29, PB.c("kuro", 1))
    # 2-tier stepped blue FRP basin (3/4 top water surface clearly visible!)
    cv.frame(3, 6, 28, 27, PB.c("navy", 0))
    cv.rect(4, 7, 27, 16, PB.c("blue", 4))
    cv.rect(5, 8, 26, 15, PB.c("teal", 4))
    # Air-pump bubbles & fish inside top water plane
    cv.set(9, 10, PB.c("white", 6))
    cv.set(11, 12, PB.c("white", 6))
    cv.hline(16, 21, 11, PB.c("kuro", 2))
    cv.hline(14, 18, 14, PB.c("white", 6))
    # Front blue tank wall
    cv.hline(4, 27, 16, PB.c("white", 6))
    cv.rect(4, 17, 27, 26, PB.c("blue", 3))
    cv.hline(4, 27, 22, PB.c("blue", 2))
    return cv.img


def build_icebox_stack() -> Image.Image:
    """32x32 (2x2) Stacked white styrofoam seafood iceboxes taped in blue."""
    cv = Canvas(32, 32)
    cv.rect(4, 26, 29, 29, PB.c("kuro", 1))
    boxes = [
        (3, 17, 16, 27),
        (16, 17, 28, 27),
        (6, 8, 22, 17),
    ]
    for x0, y0, x1, y1 in boxes:
        cv.frame(x0, y0, x1, y1, PB.c("steel", 2))
        cv.rect(x0 + 1, y0 + 1, x1 - 1, y0 + 3, PB.c("white", 6))
        cv.rect(x0 + 1, y0 + 4, x1 - 1, y1 - 1, PB.c("coolwhite", 4))
        cv.hline(x0 + 1, x1 - 1, y0 + 5, PB.c("blue", 4))
    return cv.img


def build_lighthouse_red() -> Image.Image:
    """32x64 (2x4) Iconic Korean harbor red breakwater lighthouse."""
    cv = Canvas(32, 64)
    cv.rect(6, 58, 28, 62, PB.c("kuro", 1))
    # Octagonal concrete pedestal (y=50..60)
    cv.frame(5, 50, 26, 60, PB.c("kuro", 0))
    cv.rect(6, 51, 25, 54, PB.c("coolwhite", 4))
    cv.rect(6, 55, 25, 59, PB.c("steel", 4))
    # Tapered crimson-red cylindrical tower (y=16..50)
    for y in range(16, 50):
        tap = (49 - y) // 12
        x0, x1 = 7 + tap, 24 - tap
        for x in range(x0, x1 + 1):
            if x in (x0, x1):
                col = PB.c("aka", 0)
            elif x <= x0 + 2:
                col = PB.c("red", 4)
            elif x >= x1 - 2:
                col = PB.c("aka", 2)
            else:
                col = PB.c("red", 3)
            cv.set(x, y, col)
    # Gallery railing & white lantern room (y=4..16)
    cv.frame(6, 13, 25, 16, PB.c("kuro", 0))
    cv.rect(7, 14, 24, 15, PB.c("white", 6))
    cv.frame(9, 6, 22, 13, PB.c("steel", 2))
    cv.rect(10, 7, 21, 12, PB.c("glass", 5))
    cv.rect(14, 8, 17, 11, PB.c("white", 6))
    cv.rect(10, 3, 21, 6, PB.c("red", 3))
    cv.vline(15, 0, 3, PB.c("steel", 5))
    return cv.img


def build_hill_railing() -> Image.Image:
    """32x16 (2x1) Busan hillside road blue-and-silver tubular safety railing."""
    cv = Canvas(32, 16)
    cv.hline(0, 31, 14, PB.c("kuro", 1))
    # Top & mid horizontal rails
    cv.hline(0, 31, 4, PB.c("white", 6))
    cv.hline(0, 31, 5, PB.c("blue", 4))
    cv.hline(0, 31, 9, PB.c("coolwhite", 4))
    cv.hline(0, 31, 10, PB.c("blue", 3))
    # Vertical stanchion posts every 8px
    for px in (2, 10, 18, 26):
        cv.rect(px, 3, px + 2, 14, PB.c("steel", 3))
        cv.vline(px, 3, 14, PB.c("coolwhite", 5))
    return cv.img


def build_quay_stone() -> Image.Image:
    """32x32 (2x2, low-contrast terrain) Waterfront granite & concrete quay deck."""
    im = Image.new("RGBA", (32, 32))
    px = im.load()
    for y in range(32):
        ly = y % 8
        stag = 8 if (y // 8) % 2 == 1 else 0
        for x in range(32):
            lx = (x + stag) % 16
            if lx == 15 or ly == 7:
                col = PB.c("lane", 0)
            elif lx == 0 or ly == 0:
                col = PB.c("lane", 4)
            else:
                n = h2(x // 2, y // 2, 61)
                col = PB.c("lane", 2 if n < 60 else (3 if n < 88 else 1))
            px[x, y] = col
    return im


def build_sea_water() -> Image.Image:
    """32x32 (2x2, low-contrast terrain, blocked) Deep cobalt Korean harbor sea water."""
    im = Image.new("RGBA", (32, 32))
    px = im.load()
    # Low-contrast deep sea: blue[1..2] + navy[1..2] (L span ~ 13, adj_dl ~ 1.4, bias ~ -66!)
    for y in range(32):
        for x in range(32):
            wave = (x + (y // 4) * 5) % 16
            n = h2(x // 2, y // 2, 73)
            if y % 8 == 2 and 3 <= wave <= 8:
                col = PB.c("blue", 2)
            elif y % 8 == 6 and 9 <= wave <= 13:
                col = PB.c("blue", 2)
            elif n < 55:
                col = PB.c("blue", 1)
            else:
                col = PB.c("navy", 2)
            px[x, y] = col
    return im


def build_hill_wall() -> Image.Image:
    """32x32 (2x2, low-contrast terrain, blocked) Busan hillside granite ashlar retaining wall."""
    im = Image.new("RGBA", (32, 32))
    px = im.load()
    # Low-contrast `tarmac` ramp (indices 1..4 -> L=34.9..45.5, span=10.6 <= 20, adj_dl <= 2.2, bias=-15)
    for y in range(32):
        course = y // 8
        ly = y % 8
        stag = 6 if (course % 2 == 1) else 0
        for x in range(32):
            lx = (x + stag) % 12
            if ly == 7 or lx == 11:
                col = PB.c("tarmac", 1)
            elif ly == 0:
                col = PB.c("tarmac", 4)
            else:
                n = h2((x + stag) // 3, y // 2, 89)
                col = PB.c("tarmac", 3 if n < 60 else (4 if n < 82 else 2))
            px[x, y] = col
    return im


def main() -> None:
    specs = [
        ("mc-bld-kr-fishmarket.png", build_fishmarket(), None, False),
        ("mc-bld-kr-hoehouse.png", build_hoehouse(), None, False),
        ("mc-bld-kr-driedfish.png", build_driedfish(), None, False),
        ("mc-bld-kr-oceancafe.png", build_oceancafe(), None, False),
        ("mc-bld-kr-ferryterm.png", build_ferryterm(), None, False),
        ("mc-bld-kr-hillhouse-A.png", build_hillhouse_a(), None, False),
        ("mc-bld-kr-hillhouse-B.png", build_hillhouse_b(), None, False),
        ("mc-prop-kr-fishing-boat-r.png", build_fishing_boat_r(), None, False),
        ("mc-prop-kr-trawler-l.png", build_trawler_l(), None, False),
        ("mc-prop-kr-tetrapod-pair.png", build_tetrapod_pair(), None, False),
        ("mc-prop-kr-mooring-bitt.png", build_mooring_bitt(), None, False),
        ("mc-prop-kr-fish-tank-blue.png", build_fish_tank_blue(), None, False),
        ("mc-prop-kr-icebox-stack.png", build_icebox_stack(), None, False),
        ("mc-prop-kr-lighthouse-red.png", build_lighthouse_red(), None, False),
        ("mc-prop-kr-hill-railing.png", build_hill_railing(), None, False),
        ("mc-prop-kr-quay-stone.png", build_quay_stone(), None, True),
        ("mc-prop-kr-sea-water.png", build_sea_water(), None, True),
        ("mc-prop-kr-hill-wall.png", build_hill_wall(), None, True),
    ]
    for fn, im, ucls, low_c in specs:
        save_and_verify(
            im,
            fn,
            urban_class=ucls,
            terrain_low_contrast=low_c,
            max_bias=32.0 if "lighthouse-red" in fn else 0.0,
        )
    print(f"Summary: {len(specs)}/{len(specs)} Harbor & Hillside cool-palette sprites PASSED!")


if __name__ == "__main__":
    main()
