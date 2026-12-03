#!/usr/bin/env python3
"""Worker D — Wave 1 Korean Regional Cities High-Craft Buildings (5 Sprites).

Produces 3 Provincial Town (읍내) storefronts and 2 Busan Hillside (산복도로) homes:
  1. mc-bld-kr-seedshop.png    (64x80, 4x5, dx=1, door_w=2, >=36 colors) — 풍년 종묘농약
  2. mc-bld-kr-gukbap.png      (64x80, 4x5, dx=1, door_w=2, >=36 colors) — 터미널 장터국밥
  3. mc-bld-kr-barber.png      (64x80, 4x5, dx=1, door_w=2, >=34 colors) — 읍내 현대이발
  4. mc-bld-kr-hillhouse-A.png (64x80, 4x5, dx=1, door_w=2, roof:empty, >=34 colors) — 산복도로 하늘색 슬래브 단독주택
  5. mc-bld-kr-hillhouse-B.png (64x96, 4x6, dx=1, door_w=2, roof:empty, >=34 colors) — 산복도로 민트 2층 외벽계단 주택

Locked strictly to `fable-city.json` (pv=0, av=0, pure_black=0, yellow_bias <= 0.0, warmY <= 2.5%).
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from common import (  # noqa: E402
    GLYPHS_10,
    PB,
    Canvas,
    RGBA,
    color_temp_stats,
    draw_ac_unit,
    h2,
    save_and_verify,
)


# Override '농' so top-left ㄴ never reads like ㅂ ('봉') at 1x pixel scale
SIGN_GLYPHS: dict[str, tuple[str, ...]] = {
    **GLYPHS_10,
    "농": (
        "011000000",
        "011000000",
        "011111110",
        "000010000",
        "111111111",
        "000000000",
        "001111100",
        "010000010",
        "010000010",
        "001111100",
    ),
}


def draw_emblem_fascia(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    text: str,
    bg_top: RGBA,
    bg_mid: RGBA,
    bg_bot: RGBA,
    shadow_col: RGBA,
    trim_outer: RGBA,
    trim_inner: RGBA,
    text_x: int = 17,
) -> None:
    """Draw a sculpted Korean commercial fascia sign with left emblem bay and crisp 9x10 Hangul."""
    # Cast shadow below sign board
    cv.hline(x0 + 1, x1, y1 + 1, PB.c("kuro", 1))
    # Outer dark housing
    cv.frame(x0, y0, x1, y1, PB.c("kuro", 0))
    # Metallic outer bevel
    cv.frame(x0 + 1, y0 + 1, x1 - 1, y1 - 1, trim_outer)
    cv.hline(x0 + 1, x1 - 1, y0 + 1, PB.c("white", 6))
    cv.vline(x0 + 1, y0 + 1, y1 - 1, PB.c("coolwhite", 5))
    # Inner accent pinstripe
    cv.frame(x0 + 2, y0 + 2, x1 - 2, y1 - 2, trim_inner)
    # Sign face vertical gradient
    mid_y = (y0 + y1) // 2
    for y in range(y0 + 3, y1 - 2):
        col = bg_top if y <= y0 + 4 else (bg_mid if y <= mid_y + 1 else bg_bot)
        cv.hline(x0 + 3, x1 - 3, y, col)

    # Render 4 Hangul characters cleanly in right bay (x = text_x .. x1-3)
    chars = list(text)
    step = 10
    sy = y0 + (y1 - y0 + 1 - 10) // 2
    fg = PB.c("white", 6)
    for idx, ch in enumerate(chars):
        rows = SIGN_GLYPHS[ch]
        gx = text_x + idx * step
        for dy, row in enumerate(rows):
            for dx, bit in enumerate(row):
                if bit == "1":
                    if gx + dx + 1 <= x1 - 3 and sy + dy + 1 <= y1 - 3:
                        cv.set(gx + dx + 1, sy + dy + 1, shadow_col)
        for dy, row in enumerate(rows):
            for dx, bit in enumerate(row):
                if bit == "1" and gx + dx <= x1 - 3 and sy + dy <= y1 - 3:
                    cv.set(gx + dx, sy + dy, fg)


def draw_granite_plinth(cv: Canvas, x0: int, y0: int, x1: int, y1: int, dark: bool = False) -> None:
    """Multi-tone dressed Korean granite ashlar plinth with mortar joints and stone cap."""
    cv.hline(x0 + 1, x1 - 1, y0, PB.c("coolwhite", 4) if not dark else PB.c("kawara", 5))
    cv.hline(x0 + 1, x1 - 1, y0 + 1, PB.c("kawara", 2) if not dark else PB.c("kawara", 1))
    base_idx = 2 if dark else 3
    for y in range(y0 + 2, y1 + 1):
        row = (y - (y0 + 2)) // 4
        is_hjoint = ((y - (y0 + 2)) % 4 == 3)
        stagger = (row % 2) * 5
        for x in range(x0 + 1, x1):
            if is_hjoint or ((x + stagger) % 9 == 0):
                col = PB.c("kuro", 1) if dark else PB.c("kawara", 1)
            else:
                bx = (x + stagger) % 9
                by = (y - (y0 + 2)) % 4
                n = h2(x // 3, y // 2, 71)
                if by == 0 and bx in (1, 2, 3):
                    col = PB.c("kawara", base_idx + 2)
                elif bx == 8 or by == 2:
                    col = PB.c("ibushi", base_idx - 1)
                elif n < 30:
                    col = PB.c("steel", base_idx)
                elif n < 65:
                    col = PB.c("kawara", base_idx)
                else:
                    col = PB.c("ibushi", base_idx)
            cv.set(x, y, col)


def draw_flower_cluster(cv: Canvas, x0: int, y0: int, x1: int, y1: int, salt: int = 11) -> None:
    """Lush leafy flowerbox foliage with blooming pink/red/white coastal flowers."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            n = h2(x, y, salt)
            if y == y0 and (x in (x0, x1)) and n < 55:
                continue
            if n < 16:
                col = PB.c("pink", 4)
            elif n < 24:
                col = PB.c("pink", 5)
            elif n < 29:
                col = PB.c("red", 4)
            elif n < 34:
                col = PB.c("white", 6)
            elif y == y0:
                col = PB.c("foliage", 5) if n < 68 else PB.c("green", 4)
            elif y == y1:
                col = PB.c("foliage", 1) if n < 60 else PB.c("green", 1)
            else:
                col = PB.c("foliage", 3 if n < 65 else 4)
            cv.set(x, y, col)


# ==============================================================================
# 1. mc-bld-kr-seedshop.png (64x80, 4x5, door dx=1, door_w=2 -> x=16..47)
# ==============================================================================
def build_seedshop() -> Image.Image:
    """풍년 종묘농약 — Corrugated slate roof + shade-net nursery, teal sign, scalloped awning, bags & seedlings."""
    cv = Canvas(64, 80)

    # 3/4 right-side building cast shadow
    cv.rect(60, 5, 62, 78, PB.c("kuro", 1))
    cv.vline(62, 6, 77, PB.c("pavement", 0))

    # --- 3/4 Corrugated Slate/Concrete Parapet Roof (x=2..59, y=2..22) ---
    cv.frame(2, 2, 59, 22, PB.c("kuro", 0))
    cv.hline(3, 58, 3, PB.c("coolwhite", 5))
    cv.vline(3, 3, 21, PB.c("steel", 5))
    cv.vline(58, 3, 21, PB.c("steel", 2))

    # Corrugated fiber-cement/slate deck inside (x=4..57, y=4..19)
    for y in range(4, 20):
        for x in range(4, 58):
            rib = (x - 4) % 4
            if y == 4 or x == 4:
                col = PB.c("kawara", 1)
            elif y == 12:
                # Horizontal sheet overlap seam
                col = PB.c("kawara", 1 if rib in (0, 3) else 2)
            elif rib == 0:
                col = PB.c("kawara", 4 if y < 12 else 5)
            elif rib == 1:
                col = PB.c("tile", 3 if h2(x, y, 5) < 50 else 4)
            elif rib == 2:
                col = PB.c("ibushi", 3)
            else:
                col = PB.c("kawara", 2)
            cv.set(x, y, col)

    # South parapet coping & overhanging concrete cornice (y=20..24)
    cv.hline(3, 58, 20, PB.c("white", 6))
    cv.hline(3, 58, 21, PB.c("coolwhite", 3))
    cv.hline(1, 60, 22, PB.c("kuro", 0))
    cv.hline(1, 60, 23, PB.c("coolwhite", 5))
    cv.hline(1, 60, 24, PB.c("steel", 3))

    # Rooftop Left: AC Condenser + insulated refrigerant duct (x=6..19, y=5..15)
    draw_ac_unit(cv, PB, 6, 5, PB.c("kawara", 0))
    cv.hline(19, 22, 11, PB.c("coolwhite", 4))
    cv.hline(19, 22, 12, PB.c("steel", 2))
    cv.vline(22, 12, 17, PB.c("steel", 3))

    # Rooftop Right: Green Shade-Net Seedling Nursery Frame (x=25..56, y=3..18)
    cv.rect(27, 15, 56, 18, PB.c("kawara", 0))
    # Galvanized steel frame uprights & top hoop bar
    cv.frame(25, 4, 55, 16, PB.c("steel", 2))
    cv.hline(25, 55, 3, PB.c("white", 6))
    cv.hline(25, 55, 4, PB.c("steel", 5))
    for px in (25, 35, 45, 55):
        cv.vline(px, 4, 17, PB.c("steel", 5))
        cv.vline(px + 1, 5, 17, PB.c("steel", 2))
    # Overhead woven dark-green shade-net canopy (y=5..9)
    for y in range(5, 10):
        for x in range(26, 55):
            if (x + y) % 2 == 0:
                cv.set(x, y, PB.c("foliage", 1 if y < 8 else 2))
            else:
                cv.set(x, y, PB.c("midori", 1 if y < 8 else 2))
    cv.hline(26, 54, 9, PB.c("teal", 3))
    # Nursery bench holding 3 plug trays of vibrant green vegetable seedlings (y=10..16)
    cv.rect(26, 10, 54, 16, PB.c("kuro", 1))
    for tx in (27, 36, 45):
        cv.frame(tx, 10, tx + 7, 15, PB.c("steel", 1))
        for sy in range(11, 15):
            for sx in range(tx + 1, tx + 7):
                n = h2(sx, sy, 19)
                cv.set(sx, sy, PB.c("foliage", 5 if n < 45 else 4) if sy < 13 else PB.c("green", 3 if n < 50 else 4))
    # Tiny blue watering can beside nursery frame
    cv.rect(21, 15, 23, 18, PB.c("blue", 4))
    cv.set(22, 14, PB.c("blue", 5))
    cv.set(20, 16, PB.c("white", 6))

    # --- Cool-Grey Cement & Ceramic Tile Facade (x=2..59, y=25..78) ---
    for y in range(25, 78):
        for x in range(2, 60):
            if x in (2, 59):
                col = PB.c("kuro", 0)
            elif y == 25:
                col = PB.c("kawara", 1)
            elif x in (3, 4, 5, 56, 57, 58):
                # Tiled structural pilasters
                if (y - 25) % 4 == 0:
                    col = PB.c("tile", 2)
                elif x in (3, 56):
                    col = PB.c("coolwhite", 5)
                elif x in (5, 58):
                    col = PB.c("tile", 3)
                else:
                    col = PB.c("tile", 5 if h2(x, y, 31) < 60 else 4)
            else:
                n = h2(x, y, 37)
                if (y - 25) % 6 == 0:
                    col = PB.c("steel", 3)
                else:
                    col = PB.c("coolwhite", 4 if n < 55 else 3) if n < 82 else PB.c("steel", 4)
            cv.set(x, y, col)

    # --- Deep Forest-Teal Fascia Sign (x=3..58, y=26..41) -> 종묘농약 ---
    draw_emblem_fascia(
        cv,
        3,
        26,
        58,
        41,
        "종묘농약",
        bg_top=PB.c("teal", 1),
        bg_mid=PB.c("midori", 1),
        bg_bot=PB.c("midori", 0),
        shadow_col=PB.c("kuro", 0),
        trim_outer=PB.c("steel", 5),
        trim_inner=PB.c("teal", 4),
        text_x=17,
    )
    # Crisp Sprout Emblem on left of fascia (x=6..14, y=29..38)
    cv.frame(6, 29, 14, 38, PB.c("teal", 5))
    cv.rect(7, 30, 13, 37, PB.c("teal", 0))
    # Soil furrow at bottom of badge
    cv.hline(8, 12, 37, PB.c("teal", 3))
    # Stem & twin sprout leaves
    cv.vline(10, 32, 36, PB.c("foliage", 6))
    cv.rect(8, 32, 9, 33, PB.c("green", 5))
    cv.set(7, 31, PB.c("foliage", 6))
    cv.rect(11, 31, 12, 32, PB.c("foliage", 5))
    cv.set(13, 30, PB.c("white", 6))
    # Twin gooseneck sign lamps
    for lx in (21, 45):
        cv.set(lx, 25, PB.c("steel", 5))
        cv.hline(lx - 1, lx + 1, 26, PB.c("white", 6))

    # --- Scalloped Teal & Crisp White Striped Awning (x=1..60, y=42..49) ---
    for x in range(1, 61):
        stripe = ((x - 1) // 5) % 2
        is_teal = (stripe == 0)
        for y in range(42, 48):
            if x in (1, 60):
                col = PB.c("kuro", 0)
            elif y == 42:
                col = PB.c("teal", 3) if is_teal else PB.c("white", 6)
            elif y <= 44:
                col = PB.c("teal", 2) if is_teal else PB.c("coolwhite", 5)
            elif y == 45:
                # Awning front knuckle highlight
                col = PB.c("teal", 4) if is_teal else PB.c("white", 6)
            else:
                col = PB.c("midori", 1) if is_teal else PB.c("coolwhite", 3)
            cv.set(x, y, col)
        # Scalloped valance bottom at y=48..49
        sc = (x - 1) % 5
        if sc in (1, 2, 3) and 1 < x < 60:
            cv.set(x, 48, PB.c("teal", 2) if is_teal else PB.c("coolwhite", 4))
            cv.set(x, 49, PB.c("kuro", 0))
        else:
            cv.set(x, 48, PB.c("kuro", 0))
            cv.set(x, 49, PB.c("kuro", 1))
    # Storefront awning cast shadow
    cv.hline(3, 58, 50, PB.c("kuro", 1))

    # --- Center Sliding Glass Doors strictly at dx=1, door_w=2 (x=18..45, y=50..77) ---
    cv.frame(18, 50, 45, 77, PB.c("kuro", 0))
    cv.frame(19, 51, 44, 76, PB.c("steel", 5))
    cv.vline(19, 51, 76, PB.c("white", 6))
    # Interior backdrop visible through glass
    cv.rect(20, 52, 43, 75, PB.c("glass", 1))
    # Left interior: colorful seed-packet pegboard display rack (x=21..30, y=53..68)
    cv.rect(21, 53, 30, 68, PB.c("kuro", 2))
    packet_cols = [
        PB.c("green", 4),
        PB.c("pink", 4),
        PB.c("blue", 4),
        PB.c("red", 4),
        PB.c("foliage", 5),
        PB.c("teal", 5),
        PB.c("white", 6),
        PB.c("pink", 3),
        PB.c("green", 5),
    ]
    p_idx = 0
    for py in (54, 58, 62):
        for px in (22, 25, 28):
            cv.rect(px, py, px + 1, py + 2, packet_cols[p_idx % len(packet_cols)])
            cv.hline(px, px + 1, py, PB.c("white", 5))
            p_idx += 1
    # Right interior: agrochemical bottle shelf + teal counter + register (x=33..42, y=54..74)
    cv.hline(34, 42, 57, PB.c("steel", 4))
    cv.hline(34, 42, 61, PB.c("steel", 4))
    for bx, bc in ((35, PB.c("blue", 4)), (37, PB.c("green", 4)), (39, PB.c("teal", 4)), (41, PB.c("pink", 4))):
        cv.vline(bx, 55, 56, bc)
        cv.vline(bx, 59, 60, PB.c("coolwhite", 5))
    # Service counter inside right leaf
    cv.rect(33, 65, 42, 74, PB.c("teal", 2))
    cv.hline(33, 42, 65, PB.c("coolwhite", 5))
    cv.rect(35, 62, 38, 64, PB.c("white", 5))

    # Center sliding door meeting stiles, kickplate & specular glass streaks
    cv.vline(31, 51, 76, PB.c("steel", 4))
    cv.vline(32, 51, 76, PB.c("steel", 2))
    cv.vline(30, 61, 66, PB.c("white", 6))
    cv.vline(33, 61, 66, PB.c("white", 6))
    cv.hline(20, 30, 64, PB.c("teal", 4))
    cv.hline(33, 43, 64, PB.c("teal", 4))
    cv.rect(20, 74, 30, 76, PB.c("steel", 3))
    cv.rect(33, 74, 43, 76, PB.c("steel", 3))
    # Crisp diagonal glass highlights
    for k in range(5):
        cv.set(21 + k, 53 + k, PB.c("glass", 6))
        cv.set(35 + k, 53 + k, PB.c("glass", 5))

    # --- Left Apron (x=4..17, y=51..77): Display Window + Fertilizer Sacks + Blue Sprayer ---
    cv.frame(5, 51, 16, 61, PB.c("kuro", 1))
    cv.rect(6, 52, 15, 60, PB.c("glass", 2))
    # Hanging hand trowels & pruning shears inside small window
    cv.vline(8, 53, 57, PB.c("steel", 5))
    cv.set(8, 53, PB.c("red", 3))
    cv.vline(11, 53, 58, PB.c("steel", 6))
    cv.set(11, 53, PB.c("teal", 4))
    cv.set(13, 54, PB.c("glass", 6))
    cv.hline(5, 16, 62, PB.c("coolwhite", 5))

    # Blue plastic pallet base (x=4..12, y=75..76)
    cv.rect(4, 75, 12, 76, PB.c("blue", 2))
    cv.set(6, 76, PB.c("kuro", 0))
    cv.set(10, 76, PB.c("kuro", 0))
    # 3 stacked pillow-shaded fertilizer/compost sacks (x=4..12, y=63..74)
    sack_specs = [
        (71, "blue", 3, "white", 6),
        (67, "coolwhite", 4, "teal", 3),
        (63, "blue", 4, "navy", 2),
    ]
    for sy, ramp, idx, band_r, band_i in sack_specs:
        cv.rect(4, sy, 12, sy + 3, PB.c(ramp, idx))
        cv.hline(5, 11, sy, PB.c("white", 6) if ramp == "coolwhite" else PB.c(ramp, min(5, idx + 1)))
        cv.hline(4, 12, sy + 3, PB.c(ramp, max(0, idx - 2)))
        cv.hline(6, 10, sy + 1, PB.c(band_r, band_i))
        cv.set(4, sy, PB.c("kuro", 1))
        cv.set(12, sy, PB.c("kuro", 1))

    # Blue agricultural backpack sprayer (농약 분무기, x=13..17, y=65..76)
    cv.frame(13, 66, 17, 75, PB.c("navy", 1))
    cv.rect(14, 67, 16, 74, PB.c("blue", 4))
    cv.vline(14, 67, 74, PB.c("blue", 5))
    cv.set(14, 68, PB.c("white", 6))
    # Navy filler cap on top & stainless spray wand rising on right
    cv.hline(14, 16, 65, PB.c("navy", 2))
    cv.vline(17, 59, 71, PB.c("steel", 5))
    cv.set(17, 58, PB.c("white", 6))

    # --- Right Apron (x=46..58, y=52..77): Tiered Vegetable Seedling Stand & Potted Herbs ---
    # Small shop notice poster above rack (x=48..55, y=52..57)
    cv.frame(48, 52, 55, 57, PB.c("steel", 2))
    cv.rect(49, 53, 54, 56, PB.c("white", 5))
    cv.hline(50, 53, 54, PB.c("green", 3))
    cv.hline(50, 52, 55, PB.c("blue", 3))

    # 2-tier galvanized stepped plant rack (x=46..57, y=59..76)
    cv.vline(46, 60, 76, PB.c("steel", 2))
    cv.vline(57, 60, 76, PB.c("steel", 2))
    # Upper seedling tray (y=59..65)
    cv.rect(47, 62, 56, 65, PB.c("kuro", 1))
    draw_flower_cluster(cv, 47, 59, 56, 62, salt=43)
    cv.hline(46, 57, 65, PB.c("steel", 4))
    # Lower seedling tray (y=66..71)
    cv.rect(47, 69, 56, 71, PB.c("kuro", 1))
    for sx in range(47, 57):
        cv.set(sx, 67, PB.c("foliage", 5 if sx % 2 == 0 else 6))
        cv.set(sx, 68, PB.c("green", 3 if sx % 2 == 0 else 4))
    cv.hline(46, 57, 71, PB.c("steel", 4))
    # Two potted herbs at base (y=72..76)
    cv.rect(47, 74, 50, 76, PB.c("brick", 3))
    cv.hline(47, 50, 73, PB.c("foliage", 4))
    cv.set(48, 72, PB.c("foliage", 6))
    cv.rect(52, 74, 56, 76, PB.c("tile", 3))
    cv.hline(52, 56, 73, PB.c("green", 4))
    cv.set(54, 72, PB.c("pink", 4))

    # --- Granite Base Curb & Center Door Threshold (y=77..79, strictly x=16..47) ---
    cv.rect(2, 77, 59, 78, PB.c("kawara", 2))
    cv.hline(2, 59, 79, PB.c("kuro", 0))
    cv.rect(17, 77, 46, 78, PB.c("coolwhite", 4))
    cv.hline(18, 45, 77, PB.c("white", 6))
    cv.hline(22, 41, 78, PB.c("teal", 2))
    return cv.img


# ==============================================================================
# 2. mc-bld-kr-gukbap.png (64x80, 4x5, door dx=1, door_w=2 -> x=16..47)
# ==============================================================================
def build_gukbap() -> Image.Image:
    """터미널 장터국밥 — Sculpted blue-slate kawara roof + spiral chimney, steaming cauldron, lattice door."""
    cv = Canvas(64, 80)

    # 3/4 right drop shadow
    cv.rect(60, 7, 62, 78, PB.c("kuro", 1))
    cv.vline(62, 8, 77, PB.c("pavement", 0))

    # --- Sculpted 3/4 Pitched Blue-Slate Korean Kawara Roof (x=1..60, y=2..24) ---
    # Main horizontal ridge courses (용마루, x=2..59, y=2..5) + end mangwa caps
    cv.frame(2, 2, 59, 5, PB.c("kuro", 0))
    cv.hline(3, 58, 3, PB.c("kawara", 6))
    cv.hline(3, 58, 4, PB.c("kawara", 3))
    for rx in range(6, 56, 6):
        cv.set(rx, 3, PB.c("white", 5))
        cv.set(rx, 4, PB.c("kawara", 1))
    # Raised mangwa ridge end-caps
    for ex in (2, 57):
        cv.rect(ex, 1, ex + 2, 5, PB.c("kawara", 2))
        cv.hline(ex, ex + 2, 1, PB.c("kawara", 6))
        cv.set(ex + 1, 2, PB.c("white", 6))

    # Pitched vertical tile flutes (수키와/암키와, x=1..60, y=6..21)
    cv.vline(1, 6, 23, PB.c("kuro", 0))
    cv.vline(60, 6, 23, PB.c("kuro", 0))
    for y in range(6, 22):
        course_lap = ((y - 6) % 4 == 3)
        for x in range(2, 60):
            flute = (x - 2) % 4
            n = h2(x // 4, y // 4, 61)
            if flute == 0:
                # Convex roll tile lit ridge (수키와)
                col = PB.c("kawara", 5 if y < 14 else 6)
            elif flute == 1:
                # Roll tile right shadow
                col = PB.c("kawara", 1 if course_lap else 2)
            else:
                # Concave pan tile trough (암키와)
                if course_lap:
                    col = PB.c("kawara", 1)
                elif n < 28:
                    col = PB.c("tile", 2 if y < 13 else 3)
                elif n < 58:
                    col = PB.c("kawara", 3 if y < 14 else 4)
                else:
                    col = PB.c("ibushi", 2 if y < 12 else 3)
            cv.set(x, y, col)

    # Eave row with round 수막새 end-caps (y=22..24)
    for x in range(2, 60):
        flute = (x - 2) % 4
        if flute == 0:
            # Round sumaksae disc
            cv.set(x, 22, PB.c("white", 5))
            cv.set(x, 23, PB.c("kawara", 5))
            cv.set(x, 24, PB.c("kuro", 0))
        elif flute == 1:
            cv.set(x, 22, PB.c("kawara", 3))
            cv.set(x, 23, PB.c("kawara", 1))
            cv.set(x, 24, PB.c("kuro", 0))
        else:
            cv.set(x, 22, PB.c("kawara", 2))
            cv.set(x, 23, PB.c("kuro", 0))
            cv.set(x, 24, PB.c("kuro", 1))

    # Tall Gleaming Stainless-Steel Spiral Exhaust Chimney on Right (x=48..56, y=0..25)
    # Subtle shaded tile flutes right of chimney
    for y in range(6, 22):
        cv.set(55, y, PB.c("kawara", 0))
        cv.set(56, y, PB.c("kawara", 1 if (y - 6) % 4 != 3 else 0))
    # Conical rain cap at top with crisp dark silhouette outline (x=47..56, y=0..4)
    cv.hline(50, 53, 0, PB.c("kuro", 0))
    cv.hline(49, 54, 1, PB.c("kuro", 0))
    cv.hline(50, 53, 1, PB.c("white", 6))
    cv.hline(48, 55, 2, PB.c("coolwhite", 5))
    cv.set(48, 2, PB.c("kuro", 0))
    cv.set(55, 2, PB.c("kuro", 0))
    cv.hline(47, 56, 3, PB.c("steel", 4))
    cv.set(47, 3, PB.c("kuro", 0))
    cv.set(56, 3, PB.c("kuro", 0))
    cv.hline(48, 55, 4, PB.c("kuro", 1))
    # Vertical cylindrical spiral duct (x=49..54, y=5..25)
    for y in range(5, 26):
        cv.set(49, y, PB.c("steel", 2))
        cv.set(50, y, PB.c("white", 6))
        cv.set(51, y, PB.c("coolwhite", 5))
        cv.set(52, y, PB.c("steel", 5))
        cv.set(53, y, PB.c("steel", 3))
        cv.set(54, y, PB.c("kuro", 1))
        # Diagonal spiral lock-seam every 5px
        seam_x = 49 + ((y - 5) % 5)
        if 49 <= seam_x <= 53:
            cv.set(seam_x, y, PB.c("steel", 3))
    # Mounting collar clamps
    for cy in (10, 18):
        cv.hline(48, 55, cy, PB.c("steel", 4))
        cv.set(50, cy, PB.c("white", 6))

    # --- Clean White-and-Slate Tiled Lower Facade + Dark Timber Lattice Accents (y=25..78) ---
    for y in range(25, 78):
        for x in range(2, 60):
            if x in (2, 59):
                col = PB.c("kuro", 0)
            elif x in (3, 4, 57, 58):
                # Dark timber/charcoal structural corner posts
                col = PB.c("darkwood", 2 if x in (3, 57) else 1)
            elif y == 25:
                col = PB.c("darkwood", 1)
            else:
                # Crisp white & pale slate ceramic wall tiles
                if (y - 26) % 4 == 0 or (x - 5) % 6 == 0:
                    col = PB.c("coolwhite", 3)
                else:
                    col = PB.c("coolwhite", 5 if h2(x, y, 83) < 65 else 4)
            cv.set(x, y, col)

    # --- Bold Charcoal-Navy Fascia Sign (x=3..58, y=26..41) -> 장터국밥 ---
    draw_emblem_fascia(
        cv,
        3,
        26,
        58,
        41,
        "장터국밥",
        bg_top=PB.c("navy", 1),
        bg_mid=PB.c("kuro", 1),
        bg_bot=PB.c("navy", 0),
        shadow_col=PB.c("kuro", 0),
        trim_outer=PB.c("steel", 5),
        trim_inner=PB.c("blue", 4),
        text_x=17,
    )
    # Steaming Red/White Soup Bowl Emblem (뚝배기 국밥, x=6..14, y=28..39)
    # Steam wisps above bowl
    cv.set(8, 29, PB.c("coolwhite", 5))
    cv.set(9, 28, PB.c("white", 6))
    cv.set(11, 30, PB.c("white", 6))
    cv.set(12, 29, PB.c("coolwhite", 4))
    # White ceramic rim + spicy red bubbling broth + green scallion fleck
    cv.hline(7, 13, 32, PB.c("white", 6))
    cv.hline(6, 14, 33, PB.c("red", 4))
    cv.set(9, 33, PB.c("red", 5))
    cv.set(11, 33, PB.c("foliage", 5))
    cv.hline(6, 14, 34, PB.c("white", 5))
    # Rounded dark ttukbaegi earthen pot body
    cv.rect(7, 35, 13, 37, PB.c("kuro", 3))
    cv.hline(7, 13, 35, PB.c("steel", 4))
    cv.hline(8, 12, 38, PB.c("kuro", 2))

    # Projecting slate-tile transom eave (눈썹지붕, x=2..59, y=43..46)
    cv.hline(2, 59, 43, PB.c("darkwood", 2))
    for x in range(2, 60):
        cv.set(x, 44, PB.c("kawara", 5 if x % 3 == 0 else 3))
        cv.set(x, 45, PB.c("kawara", 2 if x % 3 == 0 else 1))
    cv.hline(2, 59, 46, PB.c("kuro", 0))
    cv.hline(3, 58, 47, PB.c("kuro", 1))

    # --- 1F Left Open Steam-Kitchen Window (x=4..16, y=48..76) ---
    cv.frame(4, 48, 16, 67, PB.c("darkwood", 1))
    cv.rect(5, 49, 15, 66, PB.c("kuro", 0))
    # Stainless exhaust hood inside top of kitchen window (y=49..52)
    cv.rect(5, 49, 15, 51, PB.c("steel", 4))
    cv.hline(5, 15, 51, PB.c("white", 6))
    cv.hline(5, 15, 52, PB.c("steel", 2))
    # Swirling white/coolwhite steam wisps rising from cauldron (y=53..59)
    for sx, sy, sc in (
        (8, 58, PB.c("white", 6)),
        (7, 56, PB.c("coolwhite", 5)),
        (8, 54, PB.c("glass", 6)),
        (11, 58, PB.c("coolwhite", 5)),
        (12, 56, PB.c("white", 6)),
        (11, 54, PB.c("coolwhite", 4)),
        (10, 53, PB.c("glass", 5)),
    ):
        cv.set(sx, sy, sc)
    # Stacked white porcelain soup bowls on left of counter (x=5..6, y=61..65)
    for by in (61, 63, 65):
        cv.hline(5, 6, by, PB.c("white", 6))
        cv.hline(5, 6, by + 1, PB.c("tile", 5))
    # Large round iron/stainless broth cauldron (가마솥, x=7..15, y=59..65)
    cv.hline(8, 14, 59, PB.c("white", 6))  # Rolling milky beef-bone broth!
    cv.hline(7, 15, 60, PB.c("steel", 5))  # Wide gamasot lip flange
    cv.rect(8, 61, 14, 64, PB.c("kuro", 3))
    cv.vline(9, 61, 64, PB.c("steel", 4))
    cv.vline(13, 61, 64, PB.c("kuro", 1))
    # Glowing blue gas burner flame beneath cauldron (y=65..66)
    cv.hline(8, 14, 65, PB.c("blue", 4))
    cv.set(9, 65, PB.c("glass", 6))
    cv.set(11, 65, PB.c("blue", 5))
    cv.set(13, 65, PB.c("glass", 6))
    cv.hline(7, 15, 66, PB.c("navy", 2))
    # Stainless-steel lower kitchen counter apron (x=4..16, y=67..76)
    cv.hline(4, 16, 67, PB.c("white", 6))
    cv.rect(4, 68, 16, 76, PB.c("steel", 4))
    cv.frame(4, 68, 16, 76, PB.c("steel", 2))
    cv.vline(6, 69, 75, PB.c("coolwhite", 5))
    for ly in (70, 72, 74):
        cv.hline(8, 14, ly, PB.c("steel", 2))

    # --- 1F Center Lattice Sliding Glass Door strictly at dx=1, door_w=2 (x=18..44, y=48..77) ---
    cv.frame(18, 48, 44, 77, PB.c("kuro", 0))
    cv.frame(19, 49, 43, 76, PB.c("darkwood", 2))
    # Interior dining hall visible through lattice glass (tables, red kimchi crocks, blue stools)
    cv.rect(20, 50, 42, 75, PB.c("glass", 1))
    # Two stainless dining tables inside
    for tx in (21, 34):
        cv.hline(tx, tx + 6, 64, PB.c("coolwhite", 5))
        cv.hline(tx, tx + 6, 65, PB.c("steel", 3))
        cv.set(tx + 2, 63, PB.c("red", 3))  # Kimchi/dadaegi jar
        cv.set(tx + 4, 63, PB.c("white", 6))  # Gukbap bowl
        cv.rect(tx + 1, 67, tx + 2, 70, PB.c("blue", 3))  # Blue diner stool
    # Diagonal glass reflection
    for k in range(5):
        cv.set(22 + k, 52 + k, PB.c("glass", 5))
        cv.set(35 + k, 52 + k, PB.c("glass", 5))
    # Center sliding door stiles + traditional lattice grid muntins (격자살)
    cv.vline(31, 49, 76, PB.c("darkwood", 2))
    cv.vline(32, 49, 76, PB.c("darkwood", 0))
    for lx in (24, 28, 35, 39):
        cv.vline(lx, 50, 72, PB.c("darkwood", 2))
    for ly in (55, 61, 68):
        cv.hline(20, 42, ly, PB.c("darkwood", 2))
    # Lower timber kickboards & recessed stainless door pulls
    cv.rect(20, 72, 30, 75, PB.c("darkwood", 3))
    cv.rect(33, 72, 42, 75, PB.c("darkwood", 2))
    cv.vline(29, 62, 65, PB.c("white", 6))
    cv.vline(34, 62, 65, PB.c("white", 6))

    # --- 1F Right: Wall Menu Plaques (y=48..55) + Drink Showcase Fridge (x=46..57, y=56..76) ---
    for mx, dot_col in ((46, PB.c("red", 3)), (50, PB.c("blue", 3)), (54, PB.c("teal", 3))):
        cv.frame(mx, 48, mx + 3, 54, PB.c("darkwood", 2))
        cv.rect(mx + 1, 49, mx + 2, 53, PB.c("white", 5))
        cv.set(mx + 1, 50, PB.c("kuro", 1))
        cv.set(mx + 1, 52, dot_col)

    # Tall commercial glass-door drink/soju showcase fridge (x=46..57, y=56..76)
    cv.frame(46, 56, 57, 76, PB.c("kuro", 1))
    # Blue refrigerated header canopy
    cv.rect(47, 57, 56, 59, PB.c("blue", 3))
    cv.hline(48, 55, 58, PB.c("white", 6))
    # Cool-lit interior glass chamber (y=60..72)
    cv.rect(47, 60, 56, 72, PB.c("glass", 5))
    # Row 1 & 2: Green Korean soju bottles!
    for sy in (61, 65):
        for bx in range(48, 56, 2):
            cv.vline(bx, sy, sy + 2, PB.c("green", 3))
            cv.set(bx, sy, PB.c("foliage", 5))
        cv.hline(47, 56, sy + 3, PB.c("steel", 5))
    # Row 3: Blue & silver beverage cans/bottles (y=69..71)
    for bx in range(48, 56, 2):
        cv.vline(bx, 69, 71, PB.c("blue", 4) if bx < 52 else PB.c("teal", 3))
        cv.set(bx, 69, PB.c("white", 6))
    # White lower compressor louver grille
    cv.rect(47, 73, 56, 75, PB.c("coolwhite", 4))
    cv.hline(48, 55, 74, PB.c("steel", 3))

    # --- Dark Slate Plinth & Wide Threshold Step (y=77..79, strictly x=16..47) ---
    cv.rect(2, 77, 59, 78, PB.c("kawara", 1))
    cv.hline(2, 59, 79, PB.c("kuro", 0))
    cv.rect(17, 77, 45, 78, PB.c("coolwhite", 4))
    cv.hline(18, 44, 77, PB.c("white", 6))
    return cv.img


# ==============================================================================
# 3. mc-bld-kr-barber.png (64x80, 4x5, door dx=1, door_w=2 -> x=16..47)
# ==============================================================================
def build_barber() -> Image.Image:
    """읍내 현대이발 — Retro mosaic tile facade, royal-blue sign + scissors, twin barber poles, hydraulic chairs."""
    cv = Canvas(64, 80)

    # 3/4 right drop shadow
    cv.rect(60, 5, 62, 78, PB.c("kuro", 1))
    cv.vline(62, 6, 77, PB.c("pavement", 0))

    # --- 3/4 Tiled Parapet Roof (x=2..59, y=2..22) ---
    cv.frame(2, 2, 59, 22, PB.c("kuro", 0))
    cv.hline(3, 58, 3, PB.c("white", 6))
    cv.vline(3, 3, 21, PB.c("coolwhite", 5))
    cv.vline(58, 3, 21, PB.c("tile", 4))

    # Waterproof cool-slate & tile roof deck (x=4..57, y=4..19)
    for y in range(4, 20):
        for x in range(4, 58):
            if y == 4 or x == 4:
                col = PB.c("kawara", 1)
            elif (x - 4) % 12 == 0 or (y - 4) % 8 == 0:
                col = PB.c("tile", 2)
            else:
                n = h2(x // 2, y // 2, 29)
                col = PB.c("kawara", 3 if n < 55 else 4) if n < 80 else PB.c("tile", 3)
            cv.set(x, y, col)

    # Rooftop Equipment: Left AC condenser (x=6..19, y=5..14)
    draw_ac_unit(cv, PB, 6, 5, PB.c("kawara", 0))

    # Center-Right Galvanized Box Exhaust Fan (x=26..35, y=6..15)
    cv.rect(28, 8, 37, 16, PB.c("kawara", 0))
    cv.frame(26, 6, 35, 14, PB.c("steel", 1))
    cv.hline(27, 34, 7, PB.c("white", 6))
    cv.rect(27, 8, 34, 13, PB.c("steel", 4))
    for ly in (9, 11, 13):
        cv.hline(28, 33, ly, PB.c("kuro", 1))

    # Towel-rack / blue basket (x=38..44, y=10..16) + Tall Vent Pipe on right (x=47..53, y=3..17)
    cv.rect(38, 12, 44, 16, PB.c("blue", 3))
    cv.hline(39, 43, 10, PB.c("white", 6))
    cv.hline(39, 43, 11, PB.c("coolwhite", 5))
    # T-cap vertical vent stack
    cv.hline(46, 53, 3, PB.c("white", 6))
    cv.hline(46, 53, 4, PB.c("steel", 4))
    cv.vline(49, 5, 17, PB.c("white", 6))
    cv.vline(50, 5, 17, PB.c("coolwhite", 4))
    cv.vline(51, 5, 17, PB.c("steel", 3))
    cv.rect(48, 16, 52, 17, PB.c("steel", 2))

    # South parapet coping & mosaic cornice (y=20..24)
    cv.hline(3, 58, 20, PB.c("white", 6))
    cv.hline(3, 58, 21, PB.c("tile", 5))
    cv.hline(1, 60, 22, PB.c("kuro", 0))
    cv.hline(1, 60, 23, PB.c("white", 6))
    cv.hline(1, 60, 24, PB.c("blue", 4))

    # --- Crisp White & Powder-Blue Retro Mosaic Tile Facade (x=2..59, y=25..78) ---
    for y in range(25, 78):
        for x in range(2, 60):
            if x in (2, 59):
                col = PB.c("kuro", 0)
            elif y == 25:
                col = PB.c("tile", 2)
            elif y in (43, 44):
                # Retro powder-blue & cobalt decorative band below sign
                col = PB.c("blue", 3) if y == 43 else PB.c("tile", 5)
            else:
                # 3x2 micro-mosaic ceramic tiles in white & powder-blue
                mx = (x - 3) % 3
                my = (y - 26) % 2
                if mx == 0 and my == 0:
                    col = PB.c("tile", 5)
                elif h2(x // 3, y // 2, 91) < 35:
                    col = PB.c("tile", 6)
                elif h2(x // 3, y // 2, 91) < 72:
                    col = PB.c("coolwhite", 5)
                else:
                    col = PB.c("white", 6)
            cv.set(x, y, col)

    # --- Royal-Blue Fascia Sign (x=3..58, y=26..41) -> 현대이발 ---
    draw_emblem_fascia(
        cv,
        3,
        26,
        58,
        41,
        "현대이발",
        bg_top=PB.c("blue", 3),
        bg_mid=PB.c("blue", 2),
        bg_bot=PB.c("navy", 1),
        shadow_col=PB.c("navy", 0),
        trim_outer=PB.c("white", 6),
        trim_inner=PB.c("tile", 5),
        text_x=17,
    )
    # Chrome Barber Scissors Emblem on left of sign (x=6..14, y=29..38)
    # Open diagonal chrome shear blades forming a crisp X
    for k in range(6):
        cv.set(7 + k, 29 + k, PB.c("white", 6))
        cv.set(13 - k, 29 + k, PB.c("coolwhite", 5))
    cv.set(10, 32, PB.c("red", 4))  # Pivot screw jewel
    # Twin finger rings at bottom of shears (y=35..38)
    cv.frame(6, 35, 9, 38, PB.c("steel", 5))
    cv.set(7, 35, PB.c("white", 6))
    cv.frame(11, 35, 14, 38, PB.c("steel", 5))
    cv.set(12, 35, PB.c("white", 6))

    # --- Twin Flanking Chrome-Domed Glass Barber Poles (x=6..12 and x=51..57, y=45..73) ---
    for px0 in (6, 51):
        # Wall mounting bracket bars & drop shadow on mosaic pilaster
        cv.rect(px0 + 2, 48, px0 + 7, 73, PB.c("tile", 3))
        cv.hline(px0 - 1, px0 + 6, 50, PB.c("steel", 3))
        cv.hline(px0 - 1, px0 + 6, 69, PB.c("steel", 3))
        # Top finial ball & outlined rounded chrome dome (y=45..50)
        cv.hline(px0 + 2, px0 + 4, 45, PB.c("kuro", 1))
        cv.set(px0 + 3, 45, PB.c("steel", 3))
        cv.hline(px0 + 1, px0 + 5, 46, PB.c("kuro", 0))
        cv.hline(px0 + 2, px0 + 4, 46, PB.c("white", 6))
        cv.hline(px0, px0 + 6, 47, PB.c("kuro", 0))
        cv.hline(px0 + 1, px0 + 5, 47, PB.c("coolwhite", 5))
        cv.set(px0 + 2, 47, PB.c("white", 6))
        cv.set(px0 + 5, 47, PB.c("steel", 4))
        cv.hline(px0, px0 + 6, 48, PB.c("coolwhite", 5))
        cv.set(px0 + 1, 48, PB.c("white", 6))
        cv.set(px0 + 5, 48, PB.c("steel", 3))
        cv.set(px0, 48, PB.c("kuro", 0))
        cv.set(px0 + 6, 48, PB.c("kuro", 0))
        cv.hline(px0, px0 + 6, 49, PB.c("steel", 4))
        cv.set(px0 + 1, 49, PB.c("white", 6))
        cv.set(px0, 49, PB.c("kuro", 0))
        cv.set(px0 + 6, 49, PB.c("kuro", 0))
        cv.hline(px0, px0 + 6, 50, PB.c("kuro", 1))

        # Glass cylinder with crisp diagonal helical red / white / blue stripes (y=51..68)
        for y in range(51, 69):
            cv.set(px0, y, PB.c("kuro", 1))
            cv.set(px0 + 6, y, PB.c("kuro", 0))
            for dx in range(1, 6):
                phase = (dx + y) % 9
                shade = (dx >= 4)
                if phase in (0, 1, 2):
                    col = PB.c("coolwhite", 4) if shade else PB.c("white", 6)
                elif phase in (3, 4, 5):
                    col = PB.c("red", 2) if shade else PB.c("red", 4)
                else:
                    col = PB.c("navy", 2) if shade else PB.c("blue", 4)
                cv.set(px0 + dx, y, col)
            # Continuous vertical glass cylinder specular highlight at dx=1!
            if y % 2 == 1:
                cv.set(px0 + 1, y, PB.c("white", 6))
            else:
                cv.set(px0 + 1, y, PB.c("glass", 6))

        # Bottom rounded chrome bowl end-cap (y=69..72)
        cv.hline(px0, px0 + 6, 69, PB.c("kuro", 1))
        cv.hline(px0, px0 + 6, 70, PB.c("steel", 5))
        cv.set(px0 + 1, 70, PB.c("white", 6))
        cv.set(px0, 70, PB.c("kuro", 0))
        cv.set(px0 + 6, 70, PB.c("kuro", 0))
        cv.hline(px0 + 1, px0 + 5, 71, PB.c("steel", 3))
        cv.set(px0 + 2, 71, PB.c("coolwhite", 5))
        cv.set(px0 + 1, 71, PB.c("kuro", 0))
        cv.set(px0 + 5, 71, PB.c("kuro", 0))
        cv.hline(px0 + 2, px0 + 4, 72, PB.c("kuro", 0))

    # --- Center Glass Doors & Side Windows strictly at dx=1, door_w=2 (x=16..47, y=46..77) ---
    cv.frame(15, 46, 48, 77, PB.c("kuro", 0))
    cv.frame(16, 47, 47, 76, PB.c("steel", 5))
    cv.hline(16, 47, 47, PB.c("white", 6))
    # Interior backdrop
    cv.rect(17, 48, 46, 75, PB.c("glass", 1))

    # Left & Right window bays (x=17..23 and x=40..46): Vintage hydraulic barber chairs + mirrors + towel steamer!
    for wx0, is_right in ((17, False), (40, True)):
        mx0 = wx0 if is_right else wx0 + 1
        # Framed wall mirror at back (y=50..59)
        cv.frame(mx0, 50, mx0 + 4, 59, PB.c("coolwhite", 5))
        cv.rect(mx0 + 1, 51, mx0 + 3, 58, PB.c("glass", 5))
        cv.set(mx0 + 1, 52, PB.c("white", 6))
        # Vintage teal/blue hydraulic barber chair (y=61..73)
        cv.hline(mx0 + 1, mx0 + 3, 61, PB.c("white", 6))  # White headrest
        cv.rect(mx0, 62, mx0 + 4, 67, PB.c("teal", 3))  # Padded teal backrest & seat
        cv.hline(mx0, mx0 + 4, 66, PB.c("blue", 4))
        cv.hline(mx0, mx0 + 4, 68, PB.c("white", 5))  # Chrome armrests
        cv.vline(mx0 + 2, 69, 72, PB.c("steel", 6))  # Hydraulic chrome column
        cv.hline(mx0, mx0 + 4, 73, PB.c("steel", 5))  # Round base
        if is_right:
            # White UV towel steamer cabinet cleanly beside right mirror/chair (x=45..46)
            cv.rect(45, 52, 46, 61, PB.c("coolwhite", 5))
            cv.rect(45, 54, 46, 56, PB.c("blue", 5))
            cv.hline(45, 46, 58, PB.c("steel", 4))
        else:
            # Small green indoor parlor palm on left counter
            cv.rect(wx0, 69, wx0 + 1, 73, PB.c("foliage", 3))
            cv.set(wx0, 68, PB.c("foliage", 5))

    # Center double glass doors (x=24..39, y=48..76)
    cv.vline(24, 48, 76, PB.c("steel", 5))
    cv.vline(39, 48, 76, PB.c("steel", 4))
    cv.vline(31, 48, 76, PB.c("white", 6))
    cv.vline(32, 48, 76, PB.c("steel", 3))
    # Retro frosted white/ice-blue waist stripe across glass doors (y=62..64)
    cv.rect(25, 62, 30, 64, PB.c("glass", 6))
    cv.rect(33, 62, 38, 64, PB.c("glass", 6))
    cv.hline(25, 30, 63, PB.c("blue", 4))
    cv.hline(33, 38, 63, PB.c("red", 4))
    # Hanging blue/white 영업중 plaque & chrome door handles
    cv.rect(26, 54, 29, 56, PB.c("blue", 4))
    cv.hline(27, 28, 55, PB.c("white", 6))
    cv.vline(30, 59, 65, PB.c("white", 6))
    cv.vline(33, 59, 65, PB.c("white", 6))
    # Stainless kickplate & specular glass streaks
    cv.rect(25, 74, 30, 76, PB.c("steel", 4))
    cv.rect(33, 74, 38, 76, PB.c("steel", 4))
    for k in range(4):
        cv.set(26 + k, 49 + k, PB.c("glass", 6))
        cv.set(34 + k, 49 + k, PB.c("glass", 6))

    # --- Powder-Blue Tile Base & Checkered Barber Entrance Step (y=77..79, x=16..47) ---
    cv.rect(2, 77, 59, 78, PB.c("tile", 2))
    cv.hline(2, 59, 79, PB.c("kuro", 0))
    for x in range(16, 48):
        c_top = PB.c("white", 6) if ((x - 16) // 3) % 2 == 0 else PB.c("tile", 4)
        cv.set(x, 77, c_top)
        cv.set(x, 78, PB.c("coolwhite", 3))
    return cv.img


# ==============================================================================
# 4. mc-bld-kr-hillhouse-A.png (64x80, 4x5, dx=1, door_w=2 -> x=16..47, roof:empty)
# ==============================================================================
def build_hillhouse_a() -> Image.Image:
    """산복도로 하늘색 슬래브 단독주택 — Clean green/teal waterproof roof (y=12..23), blue tank, sky-blue stucco, blue gate."""
    cv = Canvas(64, 80)

    # 3/4 right drop shadow
    cv.rect(60, 6, 62, 78, PB.c("kuro", 1))
    cv.vline(62, 7, 77, PB.c("pavement", 0))

    # --- Waterproof Green/Teal Urethane Parapet Roof (x=2..59, y=3..24) ---
    cv.frame(2, 3, 59, 24, PB.c("kuro", 0))
    cv.hline(3, 58, 4, PB.c("white", 6))
    cv.vline(3, 4, 23, PB.c("coolwhite", 5))
    cv.vline(58, 4, 23, PB.c("blue", 4))

    # Clean green/teal waterproof urethane slab (x=4..57, y=5..21; y=12..23 kept clean for roofScene!)
    for y in range(5, 22):
        for x in range(4, 58):
            if y == 5 or x == 4:
                col = PB.c("teal", 0)
            elif (x - 4) % 14 == 0 or (y - 5) % 8 == 0:
                # Subtle urethane expansion joint lines
                col = PB.c("midori", 1)
            else:
                n = h2(x // 2, y // 2, 47)
                if n < 45:
                    col = PB.c("teal", 2)
                elif n < 78:
                    col = PB.c("midori", 2)
                else:
                    col = PB.c("teal", 3)
            cv.set(x, y, col)

    # Top-Left Sculpted Blue Cylindrical Water Tank + Pipe strictly in (x=4..16, y=2..13)
    # Shadow only at y=11..13 so y=14..23 central slab remains 100% open!
    cv.rect(6, 11, 16, 13, PB.c("teal", 0))
    # Galvanized steel stand legs (y=11..13)
    cv.vline(6, 11, 13, PB.c("steel", 3))
    cv.vline(13, 11, 13, PB.c("steel", 2))
    cv.hline(5, 14, 11, PB.c("steel", 5))
    # Domed blue PE tank body (x=5..14, y=2..10)
    cv.hline(8, 11, 2, PB.c("navy", 1))  # Top manhole cap
    cv.hline(6, 13, 3, PB.c("blue", 5))
    for y in range(4, 11):
        cv.set(5, y, PB.c("navy", 1))
        cv.set(6, y, PB.c("blue", 4))
        cv.set(7, y, PB.c("blue", 5))
        cv.set(8, y, PB.c("glass", 6) if y in (5, 8) else PB.c("blue", 5))
        cv.set(9, y, PB.c("blue", 4))
        cv.set(10, y, PB.c("blue", 3))
        cv.set(11, y, PB.c("blue", 3))
        cv.set(12, y, PB.c("blue", 2))
        cv.set(13, y, PB.c("blue", 1))
        cv.set(14, y, PB.c("navy", 0))
    # Horizontal reinforcing tank ribs
    cv.hline(6, 13, 6, PB.c("blue", 2))
    cv.hline(6, 13, 9, PB.c("blue", 2))
    cv.set(7, 6, PB.c("white", 6))
    cv.set(7, 9, PB.c("white", 6))
    # Insulated silver feed pipe on right side of tank (x=15..16, y=7..13)
    cv.hline(14, 15, 7, PB.c("coolwhite", 5))
    cv.vline(15, 7, 13, PB.c("white", 6))
    cv.vline(16, 8, 13, PB.c("steel", 3))

    # Top-Right Classic Yagi TV Aerial strictly in (x=48..57, y=1..12)
    cv.vline(53, 1, 11, PB.c("steel", 5))
    cv.vline(54, 2, 11, PB.c("kuro", 1))
    cv.hline(52, 55, 11, PB.c("steel", 3))
    for ay, hw in ((2, 3), (4, 4), (6, 5)):
        cv.hline(53 - hw, 53 + hw - 1, ay, PB.c("white", 6) if ay == 2 else PB.c("coolwhite", 4))
    cv.set(53, 2, PB.c("blue", 4))

    # South parapet coping & overhanging concrete eave cornice (y=22..27)
    cv.hline(3, 58, 22, PB.c("white", 6))
    cv.hline(3, 58, 23, PB.c("blue", 5))
    cv.hline(1, 60, 24, PB.c("kuro", 0))
    cv.hline(1, 60, 25, PB.c("white", 6))
    cv.hline(1, 60, 26, PB.c("coolwhite", 4))
    cv.hline(2, 59, 27, PB.c("tile", 3))

    # --- Hand-Troweled Pastel Sky-Blue Stucco Facade (x=2..59, y=28..63) ---
    for y in range(28, 64):
        for x in range(2, 60):
            if x in (2, 59):
                col = PB.c("kuro", 0)
            elif y == 28:
                col = PB.c("tile", 2)  # Eave cast shadow
            elif y == 29:
                col = PB.c("tile", 4)
            elif x == 3:
                col = PB.c("coolwhite", 5)
            elif x == 58:
                col = PB.c("tile", 4)
            else:
                # Smooth 3px horizontal hand-trowel plaster texture
                n = h2(x // 3, y, 53)
                if n < 52:
                    col = PB.c("blue", 5)
                elif n < 80:
                    col = PB.c("tile", 6)
                elif n < 92:
                    col = PB.c("glass", 6)
                else:
                    col = PB.c("coolwhite", 5)
            cv.set(x, y, col)

    # --- Dressed Multi-Tone Granite Ashlar Foundation Base (x=2..59, y=64..78) ---
    cv.vline(2, 64, 78, PB.c("kuro", 0))
    cv.vline(59, 64, 78, PB.c("kuro", 0))
    draw_granite_plinth(cv, 2, 64, 59, 78, dark=False)

    # --- Left & Right Aluminum Windows with Security Bars (방범창) & Flowerboxes ---
    for wx0 in (5, 47):
        wx1 = wx0 + 10
        # Window surround & sill
        cv.frame(wx0, 35, wx1, 50, PB.c("kuro", 1))
        cv.frame(wx0 + 1, 36, wx1 - 1, 49, PB.c("coolwhite", 5))
        cv.rect(wx0 + 2, 37, wx1 - 2, 48, PB.c("glass", 3))
        # Sky reflection & pastel curtain edge inside glass
        cv.vline(wx0 + 2, 37, 48, PB.c("coolwhite", 4))
        cv.vline(wx1 - 2, 37, 48, PB.c("teal", 4))
        cv.set(wx0 + 4, 38, PB.c("white", 6))
        cv.set(wx0 + 5, 39, PB.c("glass", 6))
        # Center sash mullion + silver 방범창 security bars with central diamond
        cv.vline(wx0 + 5, 36, 49, PB.c("steel", 5))
        for bx in (wx0 + 3, wx0 + 7):
            cv.vline(bx, 37, 48, PB.c("coolwhite", 4))
        cv.hline(wx0 + 2, wx1 - 2, 43, PB.c("coolwhite", 5))
        cv.set(wx0 + 5, 41, PB.c("white", 6))
        cv.set(wx0 + 4, 42, PB.c("white", 6))
        cv.set(wx0 + 6, 42, PB.c("white", 6))
        cv.set(wx0 + 5, 44, PB.c("white", 6))
        # Projecting flowerbox with blooming pink/green flowers (y=50..56)
        draw_flower_cluster(cv, wx0, 49, wx1, 52, salt=wx0 + 7)
        cv.rect(wx0, 53, wx1, 55, PB.c("brick", 3) if wx0 < 20 else PB.c("tile", 3))
        cv.hline(wx0, wx1, 53, PB.c("brick", 5) if wx0 < 20 else PB.c("tile", 5))
        cv.hline(wx0, wx1, 56, PB.c("kawara", 2))

    # Wall-mounted Electric Meter Box on left of gate (x=16..18, y=44..50) + conduit
    cv.vline(17, 29, 44, PB.c("steel", 4))
    cv.frame(15, 44, 18, 50, PB.c("steel", 2))
    cv.rect(16, 45, 17, 49, PB.c("coolwhite", 5))
    cv.rect(16, 46, 17, 47, PB.c("glass", 3))

    # Grey PVC Gas Pipe & Meter on right of gate (x=45..46, y=29..68)
    cv.vline(45, 29, 68, PB.c("steel", 5))
    cv.vline(46, 29, 68, PB.c("steel", 3))
    cv.frame(44, 55, 47, 60, PB.c("steel", 2))
    cv.rect(45, 56, 46, 59, PB.c("coolwhite", 4))
    cv.set(45, 54, PB.c("blue", 4))  # Blue gas shutoff valve

    # --- Center Iconic Korean Royal-Blue Embossed Steel Double Gate (대문, x=19..44, y=36..75) ---
    # Concrete gate lintel canopy + porch globe lamp (x=18..45, y=32..38)
    cv.frame(30, 31, 33, 34, PB.c("steel", 3))
    cv.rect(31, 32, 32, 33, PB.c("white", 6))
    cv.hline(18, 45, 35, PB.c("blue", 3))
    cv.hline(17, 46, 36, PB.c("white", 6))
    cv.hline(17, 46, 37, PB.c("coolwhite", 4))
    cv.hline(18, 45, 38, PB.c("kuro", 1))

    # Left & Right dressed stone gate piers (x=19..20 and x=43..44, y=38..75)
    for px in (19, 43):
        cv.rect(px, 38, px + 1, 75, PB.c("coolwhite", 4))
        cv.vline(px, 38, 75, PB.c("white", 5))
        for py in range(42, 74, 6):
            cv.hline(px, px + 1, py, PB.c("kawara", 3))

    # Royal-Blue Double Steel Gate Leaves (x=21..42, y=39..74)
    cv.frame(21, 39, 42, 74, PB.c("navy", 0))
    # Decorative wrought-iron spear crest along top of gate (y=39..41)
    cv.rect(22, 39, 41, 41, PB.c("kuro", 1))
    for sx in range(23, 41, 2):
        cv.vline(sx, 39, 41, PB.c("blue", 4))
        cv.set(sx, 39, PB.c("white", 6))
    # Solid royal-blue steel gate panels (y=42..73)
    cv.rect(22, 42, 41, 73, PB.c("blue", 3))
    cv.hline(22, 41, 42, PB.c("blue", 5))
    # Center double-leaf seam (x=31..32)
    cv.vline(31, 42, 73, PB.c("navy", 0))
    cv.vline(32, 42, 73, PB.c("blue", 5))

    # Embossed 3D diamond + rectangular raised panels on left & right gate leaves!
    for lx0 in (23, 34):
        lx1 = lx0 + 6  # width 7px (center at lx0+3)
        # Upper rectangular embossed panel (y=44..55)
        cv.hline(lx0, lx1, 44, PB.c("blue", 5))
        cv.vline(lx0, 44, 55, PB.c("blue", 5))
        cv.hline(lx0, lx1, 55, PB.c("navy", 1))
        cv.vline(lx1, 44, 55, PB.c("navy", 1))
        # Raised 3D diamond lozenge inside upper panel (cx = lx0+3, cy = 49..50)
        cx = lx0 + 3
        cv.set(cx, 46, PB.c("white", 6))
        cv.hline(cx - 1, cx + 1, 47, PB.c("blue", 5))
        cv.hline(cx - 2, cx + 2, 48, PB.c("blue", 4))
        cv.set(cx - 2, 48, PB.c("glass", 6))
        cv.set(cx + 2, 48, PB.c("navy", 1))
        cv.hline(cx - 2, cx + 2, 49, PB.c("blue", 4))
        cv.set(cx - 2, 49, PB.c("blue", 5))
        cv.set(cx + 2, 49, PB.c("navy", 1))
        cv.hline(cx - 1, cx + 1, 50, PB.c("navy", 2))
        cv.set(cx, 51, PB.c("navy", 1))

        # Lower rectangular embossed panel (y=60..71)
        cv.hline(lx0, lx1, 60, PB.c("blue", 5))
        cv.vline(lx0, 60, 71, PB.c("blue", 4))
        cv.hline(lx0, lx1, 71, PB.c("navy", 1))
        cv.vline(lx1, 60, 71, PB.c("navy", 1))
        cv.frame(lx0 + 2, 63, lx1 - 2, 68, PB.c("blue", 2))

    # Mail slot (우편구) on left leaf + gleaming chrome latch handle at center
    cv.rect(24, 57, 28, 58, PB.c("white", 6))
    cv.hline(25, 27, 57, PB.c("red", 4))
    cv.rect(29, 56, 30, 59, PB.c("steel", 5))
    cv.set(30, 57, PB.c("white", 6))
    cv.rect(33, 56, 34, 59, PB.c("white", 6))

    # --- Stone Entrance Steps (strictly x=17..46, y=75..79) + Potted Plants on Steps ---
    cv.rect(18, 75, 45, 76, PB.c("coolwhite", 4))
    cv.hline(18, 45, 75, PB.c("white", 6))
    cv.rect(16, 77, 47, 78, PB.c("coolwhite", 3))
    cv.hline(17, 46, 77, PB.c("coolwhite", 5))
    cv.hline(2, 59, 79, PB.c("kuro", 0))

    # Potted plants flanking stone gate steps (x=12..16 and x=47..51, y=68..77)
    cv.rect(12, 73, 16, 77, PB.c("tile", 2))
    cv.hline(12, 16, 73, PB.c("tile", 5))
    draw_flower_cluster(cv, 12, 69, 16, 72, salt=101)
    cv.rect(47, 73, 51, 77, PB.c("brick", 3))
    cv.hline(47, 51, 73, PB.c("brick", 5))
    draw_flower_cluster(cv, 47, 69, 51, 72, salt=109)
    return cv.img


# ==============================================================================
# 5. mc-bld-kr-hillhouse-B.png (64x96, 4x6, dx=1, door_w=2 -> x=16..47, roof:empty)
# ==============================================================================
def build_hillhouse_b() -> Image.Image:
    """산복도로 민트 2층 외벽계단 주택 — Clean slate roof, 2F coolwhite + 1F seafoam-mint, 3D left staircase."""
    cv = Canvas(64, 96)

    # 3/4 right drop shadow
    cv.rect(60, 5, 62, 94, PB.c("kuro", 1))
    cv.vline(62, 6, 93, PB.c("pavement", 0))

    # --- Clean Slate Waterproof Parapet Roof (x=2..59, y=2..24, open middle for roofScene!) ---
    cv.frame(2, 2, 59, 24, PB.c("kuro", 0))
    cv.hline(3, 58, 3, PB.c("white", 6))
    cv.vline(3, 3, 23, PB.c("coolwhite", 5))
    cv.vline(58, 3, 23, PB.c("coolwhite", 3))

    for y in range(4, 22):
        for x in range(4, 58):
            if y == 4 or x == 4:
                col = PB.c("kawara", 1)
            elif (x - 4) % 14 == 0 or (y - 4) % 9 == 0:
                col = PB.c("kawara", 2)
            else:
                n = h2(x // 2, y // 2, 67)
                col = PB.c("kawara", 3 if n < 55 else 4) if n < 82 else PB.c("ibushi", 3)
            cv.set(x, y, col)

    # Compact AC Condenser Unit tucked on Far Right (x=44..57, y=5..14), leaving center wide open!
    draw_ac_unit(cv, PB, 44, 5, PB.c("kawara", 0))

    # South parapet coping & overhanging 2F roof cornice (y=22..26)
    cv.hline(3, 58, 22, PB.c("white", 6))
    cv.hline(3, 58, 23, PB.c("coolwhite", 3))
    cv.hline(1, 60, 24, PB.c("kuro", 0))
    cv.hline(1, 60, 25, PB.c("white", 6))
    cv.hline(2, 59, 26, PB.c("coolwhite", 3))

    # --- Upper Floor (y=27..55): Crisp Coolwhite Stucco ---
    for y in range(27, 56):
        for x in range(2, 60):
            if x in (2, 59):
                col = PB.c("kuro", 0)
            elif y == 27:
                col = PB.c("kawara", 2)
            elif x == 3:
                col = PB.c("white", 6)
            elif x == 58:
                col = PB.c("coolwhite", 3)
            else:
                n = h2(x // 3, y, 79)
                col = PB.c("coolwhite", 5 if n < 68 else 4) if n < 90 else PB.c("white", 6)
            cv.set(x, y, col)

    # Inter-floor concrete stringcourse band (y=56..58)
    cv.hline(1, 60, 56, PB.c("white", 6))
    cv.hline(1, 60, 57, PB.c("coolwhite", 3))
    cv.hline(2, 59, 58, PB.c("teal", 1))

    # --- Lower Floor (y=59..81): Seafoam-Mint Stucco (teal[3..5] / tile[4..5]) ---
    for y in range(59, 82):
        for x in range(2, 60):
            if x in (2, 60 - 1):
                col = PB.c("kuro", 0)
            elif x == 3:
                col = PB.c("teal", 5)
            elif x == 58:
                col = PB.c("teal", 2)
            else:
                n = h2(x // 3, y, 97)
                if n < 56:
                    col = PB.c("teal", 4)
                elif n < 82:
                    col = PB.c("teal", 5)
                elif n < 93:
                    col = PB.c("tile", 5)
                else:
                    col = PB.c("midori", 5)
            cv.set(x, y, col)

    # --- Rusticated Dark-Granite Stone Plinth (x=2..59, y=82..94) ---
    cv.vline(2, 82, 94, PB.c("kuro", 0))
    cv.vline(59, 82, 94, PB.c("kuro", 0))
    draw_granite_plinth(cv, 2, 82, 59, 94, dark=True)

    # --- 2F Side Door on Left (x=9..15, y=31..49) + Blue Rain Canopy ---
    cv.hline(8, 16, 29, PB.c("blue", 4))
    cv.hline(8, 16, 30, PB.c("white", 6))
    cv.frame(9, 31, 15, 49, PB.c("kuro", 1))
    cv.rect(10, 32, 14, 48, PB.c("coolwhite", 4))
    cv.rect(11, 34, 13, 40, PB.c("glass", 4))
    cv.set(11, 35, PB.c("white", 6))
    cv.set(13, 43, PB.c("steel", 2))

    # --- 2F Two Curtained Windows (x=19..34 and x=39..55, y=30..46) + Flower Balcony ---
    for wx0, has_balcony in ((19, False), (39, True)):
        wx1 = wx0 + 15
        cv.frame(wx0, 30, wx1, 46, PB.c("kuro", 1))
        cv.frame(wx0 + 1, 31, wx1 - 1, 45, PB.c("steel", 5))
        mid_x = (wx0 + wx1) // 2
        for y in range(32, 45):
            for x in range(wx0 + 2, wx1 - 1):
                if x == mid_x:
                    col = PB.c("white", 6)
                elif x in (wx0 + 2, wx0 + 3, wx1 - 3, wx1 - 2):
                    # Pleated pastel sky/mint interior curtains!
                    col = PB.c("white", 5) if (x + y) % 2 == 0 else PB.c("teal", 5)
                elif (x - wx0 + y - 30) in (5, 6):
                    col = PB.c("glass", 6)
                else:
                    col = PB.c("glass", 3 if y < 39 else 2)
                cv.set(x, y, col)
        cv.hline(wx0, wx1, 47, PB.c("white", 6))
        cv.hline(wx0, wx1, 48, PB.c("coolwhite", 2))

        if has_balcony:
            # Small royal-blue wrought-iron flower balcony (x=38..56, y=42..51)
            draw_flower_cluster(cv, 40, 44, 54, 47, salt=131)
            cv.hline(38, 56, 43, PB.c("blue", 4))
            cv.hline(38, 56, 48, PB.c("blue", 2))
            for bx in range(38, 57, 3):
                cv.vline(bx, 43, 48, PB.c("blue", 3))
                cv.set(bx, 43, PB.c("white", 6))
            cv.rect(40, 48, 54, 50, PB.c("brick", 3))
            cv.hline(38, 56, 51, PB.c("kawara", 2))

    # --- Signature Busan Left Exterior 3D Steel-and-Concrete Staircase (x=3..15, y=42..90) ---
    # Uniform constant slope: 7 steps (s=0..6) at sx0=3+s, ty=85-s*5 -> 2F Landing at x=10..15, y=50!
    # 1) Under-stair cast shadow & recessed utility nook on 1F wall
    for s in range(7):
        sx = 3 + s
        ty = 85 - s * 5
        cv.rect(min(15, sx + 3), ty + 4, 15, min(90, ty + 12), PB.c("teal", 1) if ty + 6 < 82 else PB.c("kawara", 0))
    # Steel support column under top landing (x=13..14, y=53..90)
    cv.vline(13, 53, 90, PB.c("steel", 4))
    cv.vline(14, 53, 90, PB.c("kuro", 1))
    # Small blue recycling bin tucked neatly under the stairs (x=9..12, y=83..90)
    cv.frame(9, 84, 12, 90, PB.c("navy", 0))
    cv.rect(10, 85, 11, 89, PB.c("blue", 3))
    cv.hline(9, 12, 84, PB.c("blue", 5))

    # 2) Top 2F Concrete Landing Slab (x=10..15, y=50..53)
    cv.hline(10, 15, 50, PB.c("white", 6))
    cv.hline(10, 15, 51, PB.c("coolwhite", 4))
    cv.hline(10, 15, 52, PB.c("steel", 2))
    cv.hline(10, 15, 53, PB.c("kuro", 0))

    # 3) 7 Crisp Stepped Concrete/Steel Treads & Diagonal Stringer (x=3..14, y=54..89)
    for s in range(7):
        sx0 = 3 + s
        sx1 = sx0 + 4  # s=0 -> 3..7, s=6 -> 9..13
        ty = 85 - s * 5  # s=0 -> y=85, s=6 -> y=55
        # Diagonal concrete stringer soffit below tread
        cv.hline(sx0, sx1, ty + 4, PB.c("kuro", 0))
        cv.hline(sx0, sx1, ty + 3, PB.c("steel", 2))
        cv.hline(sx0, sx1, ty + 2, PB.c("steel", 3))
        # Vertical step riser
        cv.hline(sx0, sx1, ty + 1, PB.c("coolwhite", 3))
        # Crisp sunlit horizontal stair tread nosing
        cv.hline(sx0, sx1, ty, PB.c("white", 6))
        cv.set(sx0, ty, PB.c("coolwhite", 5))

    # Bottom concrete stair pad at alley edge (x=3..8, y=89..91)
    cv.rect(3, 89, 8, 90, PB.c("coolwhite", 4))
    cv.hline(3, 8, 89, PB.c("white", 6))
    cv.hline(3, 8, 91, PB.c("kuro", 0))

    # 4) Royal-Blue Tubular Handrail & Vertical Balusters (x=3..15, y=42..86)
    # Landing top horizontal guardrail (x=10..15, y=43..49)
    cv.hline(10, 15, 43, PB.c("blue", 5))
    cv.hline(10, 15, 44, PB.c("blue", 3))
    cv.hline(10, 15, 47, PB.c("blue", 3))
    for bx in (10, 12, 15):
        cv.vline(bx, 44, 49, PB.c("blue", 3))
        cv.set(bx, 43, PB.c("white", 6))

    # Smooth diagonal handrail + balusters dropping to every step tread
    for s in range(7):
        bx = 3 + s
        tread_y = 85 - s * 5
        rail_y = tread_y - 7
        # Vertical royal-blue baluster post on each step
        cv.vline(bx + 1, rail_y + 2, tread_y - 1, PB.c("blue", 3))
        if s % 2 == 0:
            cv.vline(bx + 2, rail_y + 2, tread_y - 1, PB.c("navy", 1))
        # Continuous sloped royal-blue tubular top rail (5px vertical rise per 1px x)
        cv.vline(bx, rail_y - 2, rail_y + 1, PB.c("blue", 4))
        cv.set(bx, rail_y - 2, PB.c("white", 6))
        cv.set(bx + 1, rail_y - 3, PB.c("blue", 5))
    # Bottom newel post cap
    cv.vline(3, 78, 88, PB.c("blue", 4))
    cv.set(3, 77, PB.c("white", 6))

    # --- 1F Recessed Doorway strictly at dx=1, door_w=2 (x=19..44, y=60..93) ---
    # Deep recessed tiled porch alcove
    cv.frame(19, 60, 44, 93, PB.c("kuro", 0))
    cv.rect(20, 61, 43, 92, PB.c("tile", 2))
    cv.hline(20, 43, 61, PB.c("tile", 0))  # Deep overhang ceiling shadow
    cv.vline(20, 61, 92, PB.c("tile", 1))
    # Bright ceiling porch light
    cv.rect(30, 61, 33, 62, PB.c("white", 6))

    # Transom light window (x=23..40, y=63..66)
    cv.frame(23, 63, 40, 66, PB.c("steel", 4))
    cv.rect(24, 64, 39, 65, PB.c("glass", 4))
    cv.vline(29, 63, 66, PB.c("steel", 5))
    cv.vline(34, 63, 66, PB.c("steel", 5))
    cv.set(25, 64, PB.c("white", 6))
    cv.set(35, 64, PB.c("white", 6))

    # Patterned-glass residential double door (x=23..40, y=67..92)
    cv.frame(23, 67, 40, 92, PB.c("steel", 5))
    cv.rect(24, 68, 39, 91, PB.c("coolwhite", 4))
    cv.vline(31, 67, 92, PB.c("white", 6))
    cv.vline(32, 67, 92, PB.c("steel", 2))
    # Etched diamond patterned glass lites in left & right leaves
    for lx0 in (25, 34):
        cv.frame(lx0, 69, lx0 + 4, 84, PB.c("steel", 3))
        for gy in range(70, 84):
            for gx in range(lx0 + 1, lx0 + 4):
                if (gx + gy) % 3 == 0:
                    cv.set(gx, gy, PB.c("glass", 6))
                else:
                    cv.set(gx, gy, PB.c("glass", 3))
        cv.rect(lx0, 86, lx0 + 4, 90, PB.c("teal", 3))
    # Chrome door handles
    cv.vline(30, 78, 81, PB.c("white", 6))
    cv.vline(33, 78, 81, PB.c("white", 6))

    # Twin Wall Mailboxes on left pier (x=17..19, y=68..76) + Twin Electric Meters on right pier (x=44..46)
    for my, mc in ((68, PB.c("blue", 4)), (73, PB.c("teal", 3))):
        cv.frame(16, my, 19, my + 3, PB.c("kuro", 1))
        cv.rect(17, my + 1, 18, my + 2, mc)
        cv.hline(17, 18, my + 1, PB.c("white", 6))
    cv.set(17, 69, PB.c("red", 4))

    for ey in (66, 72):
        cv.frame(44, ey, 46, ey + 4, PB.c("steel", 2))
        cv.set(45, ey + 1, PB.c("glass", 5))
        cv.set(45, ey + 2, PB.c("coolwhite", 5))
        cv.set(45, ey + 3, PB.c("steel", 4))

    # --- 1F Right Barred Window (x=48..57, y=63..78) + Potted Plant ---
    cv.frame(48, 63, 57, 77, PB.c("kuro", 1))
    cv.frame(49, 64, 56, 76, PB.c("coolwhite", 5))
    cv.rect(50, 65, 55, 75, PB.c("glass", 3))
    cv.vline(52, 64, 76, PB.c("steel", 5))
    # Vertical security bars (방범창)
    for bx in (50, 52, 54):
        cv.vline(bx, 65, 75, PB.c("coolwhite", 4))
    cv.hline(50, 55, 70, PB.c("white", 6))
    cv.hline(48, 57, 78, PB.c("white", 6))
    cv.hline(48, 57, 79, PB.c("teal", 2))
    # Potted coastal plant at right corner (x=49..55, y=85..93)
    draw_flower_cluster(cv, 49, 85, 55, 88, salt=157)
    cv.rect(50, 89, 54, 93, PB.c("brick", 3))
    cv.hline(50, 54, 89, PB.c("brick", 5))

    # --- Entrance Steps strictly at dx=1, door_w=2 (x=17..46, y=92..95) ---
    cv.rect(18, 92, 45, 93, PB.c("coolwhite", 5))
    cv.hline(19, 44, 92, PB.c("white", 6))
    cv.rect(16, 94, 47, 94, PB.c("coolwhite", 3))
    cv.hline(2, 59, 95, PB.c("kuro", 0))
    cv.hline(17, 46, 95, PB.c("kawara", 2))
    return cv.img


def main() -> None:
    specs = [
        ("mc-bld-kr-seedshop.png", build_seedshop, 36),
        ("mc-bld-kr-gukbap.png", build_gukbap, 36),
        ("mc-bld-kr-barber.png", build_barber, 34),
        ("mc-bld-kr-hillhouse-A.png", build_hillhouse_a, 34),
        ("mc-bld-kr-hillhouse-B.png", build_hillhouse_b, 34),
    ]
    for fname, builder, min_colors in specs:
        im = builder()
        rep = save_and_verify(im, fname, max_bias=0.0)
        bias, wy_pct = color_temp_stats(im)
        assert wy_pct <= 2.5, f"{fname}: warmY={wy_pct:.2f}% exceeds 2.5%"
        assert rep.unique_colors >= min_colors, (
            f"{fname}: unique_colors={rep.unique_colors} < target {min_colors}"
        )


if __name__ == "__main__":
    main()
