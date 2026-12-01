#!/usr/bin/env python3
"""Worker A13 — Snow-North (`snow-north`) Frost Mage Sanctum, Dwarven Forge & Cabin Interiors.

Authors 18 authentic 3/4 top-down 16px-grid RPG interior sprites strictly locked to `fable-city.json`:
  1. sn-f18-in-rune-enchant-altar      (tall_furniture, 4x3)
  2. sn-f18-in-ice-crystal-pedestal    (tall_furniture, 2x3)
  3. sn-f18-in-dwarven-bellows-forge   (tall_furniture, 4x3)
  4. sn-f18-in-quench-oil-trough       (low_furniture,  3x2)
  5. sn-f18-in-mithril-anvil-block     (low_furniture,  2x2)
  6. sn-f18-in-pedal-grindstone        (low_furniture,  2x2)
  7. sn-f18-in-frost-apothecary-shelf  (tall_furniture, 3x3)
  8. sn-f18-in-expedition-map-table    (low_furniture,  4x3)
  9. sn-f18-in-ski-snowshoe-rack       (tall_furniture, 3x3)
 10. sn-f18-in-castiron-potbelly-stove (tall_furniture, 2x3)
 11. sn-f18-in-cedar-sauna-tub         (low_furniture,  3x2)
 12. sn-f18-in-sauna-stepped-bench     (low_furniture,  4x2)
 13. sn-f18-in-frozen-specimen-vat     (tall_furniture, 2x3)
 14. sn-f18-in-celestial-frost-globe   (tall_furniture, 2x3)
 15. sn-f18-in-rune-tablet-bookcase    (tall_furniture, 4x3)
 16. sn-f18-in-ironbound-strongbox     (container,      2x2)
 17. sn-f18-in-wall-dried-herbs        (wall_mounted,   2x2, hang=True)
 18. sn-f18-in-wall-storm-lantern      (wall_mounted,   1x2, hang=True)
"""
from __future__ import annotations

import math
from _pal import Canvas, TRANSPARENT, c, verify_and_publish


# ---------------------------------------------------------------------------
# Helpers for crisp 3/4 masonry, wood planks & ellipses
# ---------------------------------------------------------------------------
def ellipse_ring(
    cv: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    inner_rx: float,
    inner_ry: float,
    col: tuple[int, int, int, int],
) -> None:
    for y in range(max(0, int(cy - ry - 1)), min(cv.h, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(cv.w, int(cx + rx + 2))):
            d_out = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            d_in = (
                ((x - cx) / inner_rx) ** 2 + ((y - cy) / inner_ry) ** 2
                if inner_rx > 0 and inner_ry > 0
                else 99.0
            )
            if d_out <= 1.0 and d_in >= 1.0:
                cv.px(x, y, col)


def line_px(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    col: tuple[int, int, int, int],
) -> None:
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        cv.px(x, y, col)
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy


# ---------------------------------------------------------------------------
# 1. sn-f18-in-rune-enchant-altar (tall_furniture, 4x3 = 64x48)
# ---------------------------------------------------------------------------
def build_rune_enchant_altar() -> Canvas:
    cv = Canvas(4, 3)  # 64x48

    # Stepped floor contact shadow (bottom & right)
    cv.rect(4, 44, 62, 47, c("asphalt", 0))
    cv.rect(60, 40, 62, 45, c("asphalt", 0))

    # --- Stepped Dark Granite Plinth (x=3..61, y=38..45) ---
    cv.outline_box(3, 40, 61, 45, c("stone", 2), c("stone", 0), hi=c("stone", 4), sh=c("navy", 0))
    cv.outline_box(5, 37, 59, 41, c("navy", 1), c("navy", 0), hi=c("stone", 3))
    for sx in range(11, 55, 10):
        cv.vline(sx, 41, 44, c("stone", 1))

    # --- Carved Dark Granite & Navy Altar Front Body (x=6..58, y=23..38) ---
    cv.outline_box(6, 23, 58, 38, c("stone", 2), c("stone", 0), sh=c("stone", 1))
    # Horizontal stone block joints
    cv.hline(7, 57, 29, c("stone", 1))
    cv.hline(7, 57, 34, c("stone", 1))

    # Three recessed Gothic/Nordic rune panels across front (left, center, right)
    for px0, pw in ((10, 11), (26, 12), (43, 11)):
        cv.outline_box(px0, 25, px0 + pw, 36, c("navy", 1), c("navy", 0), hi=c("navy", 2))
        cx = px0 + pw // 2
        # Glowing cyan/glass carved Nordic frost rune inside niche
        cv.vline(cx, 27, 35, c("teal", 4))
        cv.px(cx, 28, c("glass", 6))
        cv.px(cx - 2, 29, c("teal", 5))
        cv.px(cx - 1, 30, c("glass", 6))
        cv.px(cx + 1, 30, c("glass", 6))
        cv.px(cx + 2, 29, c("teal", 5))
        cv.px(cx - 2, 33, c("teal", 3))
        cv.px(cx + 2, 33, c("teal", 3))

    # Fluted granite pilasters separating the niches
    for pil_x in (6, 22, 39, 55):
        cv.rect(pil_x, 23, pil_x + 3, 38, c("stone", 3))
        cv.vline(pil_x, 23, 38, c("stone", 4))
        cv.vline(pil_x + 2, 23, 38, c("stone", 1))

    # --- Wide 3/4 Top Granite & Slate Altar Mensa (x=4..60, y=10..24) ---
    cv.outline_box(4, 10, 60, 22, c("navy", 1), c("stone", 0), hi=c("stone", 5))
    # Front stone cornice lip (y=21..24)
    cv.outline_box(4, 21, 60, 24, c("stone", 3), c("stone", 0), hi=c("stone", 5))
    cv.vline(5, 11, 21, c("stone", 4))
    cv.vline(58, 11, 21, c("stone", 1))
    # Inner dark slate sanctuary field
    cv.outline_box(7, 12, 57, 20, c("navy", 0), c("stone", 1))

    # Inlaid glowing cyan frost rune ring on the 3/4 top slab
    ellipse_ring(cv, 31.5, 15.8, 17.5, 3.6, 14.5, 2.5, c("teal", 3))
    ellipse_ring(cv, 31.5, 15.8, 15.5, 2.9, 13.2, 2.0, c("teal", 5))
    for rx_pt, ry_pt in ((16, 16), (47, 16), (23, 13), (40, 13), (23, 18), (40, 18), (31, 19), (32, 19)):
        cv.px(rx_pt, ry_pt, c("glass", 6))
    # Soft cyan underglow beneath hovering tome
    cv.ellipse_fill(31.5, 15.5, 7.5, 2.2, c("teal", 2))
    cv.ellipse_fill(31.5, 15.5, 4.5, 1.4, c("glass", 5))

    # Corner crystal frost braziers on left & right of altar slab
    for bx in (8, 51):
        cv.outline_box(bx, 12, bx + 5, 18, c("stone", 3), c("stone", 0), hi=c("stone", 5))
        # Ice flame crystal spire
        cv.rect(bx + 1, 8, bx + 4, 13, c("blue", 4))
        cv.vline(bx + 2, 6, 12, c("glass", 6))
        cv.px(bx + 2, 6, c("white", 6))
        cv.px(bx + 1, 10, c("teal", 5))

    # --- Floating Open Frost Tome Hovering Above Center (x=22..42, y=2..12) ---
    # Navy & gold-bound book covers spread open in 3/4 perspective
    cv.outline_box(22, 4, 42, 12, c("navy", 2), c("navy", 0))
    cv.hline(22, 42, 11, c("yellow", 4))  # gilt cover trim
    cv.px(22, 4, c("yellow", 5))
    cv.px(41, 4, c("yellow", 5))
    # Left & right arched open cream/white parchment pages
    cv.rect(24, 3, 31, 10, c("cream", 6))
    cv.rect(33, 3, 40, 10, c("white", 6))
    cv.vline(31, 4, 11, c("cream", 3))  # center spine crease
    cv.vline(32, 4, 11, c("navy", 1))
    # Glowing blue/teal arcane frost glyphs written on pages
    cv.rect(25, 5, 29, 6, c("blue", 4))
    cv.rect(26, 7, 30, 8, c("teal", 4))
    cv.px(27, 6, c("glass", 6))
    cv.rect(34, 5, 38, 6, c("teal", 4))
    cv.rect(35, 7, 39, 8, c("blue", 3))
    cv.px(36, 8, c("red", 3))  # rubric seal
    # Floating cyan mana motes around the hovering tome
    for mx, my, mc in ((19, 5, 5), (21, 2, 6), (43, 3, 6), (45, 7, 5), (31, 1, 6)):
        cv.px(mx, my, c("glass", mc) if mc == 6 else c("teal", 5))

    return cv


# ---------------------------------------------------------------------------
# 2. sn-f18-in-ice-crystal-pedestal (tall_furniture, 2x3 = 32x48)
# ---------------------------------------------------------------------------
def build_ice_crystal_pedestal() -> Canvas:
    cv = Canvas(2, 3)  # 32x48

    # Contact shadow
    cv.rect(5, 44, 29, 47, c("asphalt", 0))
    cv.rect(27, 40, 29, 45, c("asphalt", 0))

    # --- Stepped Stone Base Plinth (x=4..28, y=36..45) ---
    cv.outline_box(4, 40, 28, 45, c("stone", 2), c("stone", 0), hi=c("stone", 5), sh=c("stone", 1))
    cv.outline_box(6, 36, 26, 41, c("stone", 3), c("stone", 0), hi=c("stone", 5))
    cv.vline(11, 41, 44, c("stone", 1))
    cv.vline(20, 41, 44, c("stone", 1))

    # --- Fluted Stone Column Shaft (x=8..24, y=23..37) ---
    cv.outline_box(8, 23, 24, 37, c("stone", 3), c("stone", 0))
    flute_cols = [5, 4, 2, 4, 3, 1, 3, 2, 4, 2, 1, 2, 1, 1]
    for dx, fi in enumerate(flute_cols):
        cv.vline(9 + dx, 24, 36, c("stone", fi))
    # Carved glowing frost-rune collar band around mid-shaft
    cv.hline(8, 24, 29, c("navy", 1))
    cv.hline(8, 24, 30, c("navy", 0))
    for rx in (10, 13, 16, 19, 22):
        cv.px(rx, 29, c("teal", 5 if rx == 16 else 4))

    # --- 3/4 Stone Capital Basin & Glowing Mana Cradle (x=5..27, y=16..24) ---
    cv.outline_box(5, 16, 27, 22, c("stone", 4), c("stone", 0), hi=c("stone", 6))
    cv.outline_box(6, 21, 26, 24, c("stone", 2), c("stone", 0), hi=c("stone", 4))
    # Recessed crystal socket glowing cyan
    cv.ellipse_fill(15.5, 18.5, 8.2, 2.2, c("navy", 1))
    cv.ellipse_fill(15.5, 18.5, 6.8, 1.6, c("teal", 4))
    cv.ellipse_fill(15.5, 18.5, 4.5, 1.0, c("glass", 6))

    # --- Multi-Faceted Blue-White Mana Crystal Cluster (x=7..25, y=2..19) ---
    # Left secondary angled crystal shard (x=7..13, y=9..19)
    for y in range(9, 19):
        half = min(3, (y - 8) // 2 + 1)
        cx_l = 10 + (y - 9) // 4
        for x in range(cx_l - half, cx_l + half + 1):
            col = c("glass", 6) if x < cx_l else (c("blue", 4) if x == cx_l else c("blue", 2))
            cv.px(x, y, col)
    cv.px(10, 8, c("white", 6))

    # Right secondary angled crystal shard (x=19..25, y=8..19)
    for y in range(8, 19):
        half = min(3, (y - 7) // 2 + 1)
        cx_r = 21 - (y - 8) // 4
        for x in range(cx_r - half, cx_r + half + 1):
            col = c("glass", 5) if x < cx_r else (c("blue", 3) if x == cx_r else c("blue", 1))
            cv.px(x, y, col)
    cv.px(21, 7, c("coolwhite", 5))

    # Central tall hexagonal mana crystal spire (x=11..20, y=2..19)
    for y in range(2, 19):
        if y < 7:
            w_half = (y - 1)
        elif y < 16:
            w_half = 4
        else:
            w_half = 3
        x0 = 15 - w_half
        x1 = 16 + w_half
        for x in range(x0, x1):
            if x == x0 or x == x1 - 1:
                col = c("blue", 1) if x >= 16 else c("blue", 3)
            elif x < 14:
                col = c("glass", 6) if y < 12 else c("glass", 5)
            elif x <= 16:
                col = c("white", 6) if y < 8 else c("coolwhite", 5)
            elif x == 17:
                col = c("blue", 4)
            else:
                col = c("blue", 2)
            cv.px(x, y, col)

    # Crisp diagonal razor facet lines & inner starlight core
    line_px(cv, 15, 2, 13, 8, c("white", 6))
    line_px(cv, 15, 2, 18, 8, c("glass", 5))
    cv.vline(15, 4, 15, c("white", 6))
    cv.vline(14, 14, 19, c("teal", 5))
    # Floating frost sparkles
    for sx, sy in ((6, 6), (9, 3), (22, 4), (25, 11)):
        cv.px(sx, sy, c("white", 6) if sy < 6 else c("glass", 6))

    return cv


# ---------------------------------------------------------------------------
# 3. sn-f18-in-dwarven-bellows-forge (tall_furniture, 4x3 = 64x48)
# ---------------------------------------------------------------------------
def build_dwarven_bellows_forge() -> Canvas:
    cv = Canvas(4, 3)  # 64x48

    # Floor contact shadows under stone furnace & bellows frame
    cv.rect(3, 43, 62, 47, c("asphalt", 0))

    # --- Upper Dwarven Iron-Banded Stone Chimney Hood (x=9..35, y=0..13) ---
    # 3/4 Chimney top rim & dark flue opening (y=0..4)
    cv.outline_box(11, 0, 33, 4, c("steel", 4), c("kuro", 0), hi=c("steel", 5))
    cv.rect(14, 1, 30, 3, c("ink", 0))
    # Glowing heat reflection inside chimney throat
    cv.px(20, 2, c("orange", 3))
    cv.px(23, 2, c("red", 3))
    # Tapered riveted steel & stone hood body (y=4..13)
    for y in range(4, 13):
        spread = (y - 4) // 3
        x0, x1 = 10 - spread, 34 + spread
        for x in range(x0, x1):
            if x in (x0, x1 - 1):
                col = c("kuro", 0)
            elif y in (4, 11, 12):
                col = c("steel", 3 if x < 22 else 2)
            elif (x - x0) < 4:
                col = c("stone", 4)
            elif (x1 - x) <= 4:
                col = c("stone", 1)
            else:
                col = c("stone", 3 if (x + y) % 5 != 0 else 2)
            cv.px(x, y, col)
    # Brass/steel rivets along hood collar
    for rx in range(10, 35, 4):
        cv.px(rx, 11, c("yellow", 4))

    # --- Heavy Stone & Steel Forge Hearth Deck (3/4 Top Surface: x=3..42, y=12..26) ---
    cv.outline_box(3, 12, 42, 24, c("stone", 4), c("stone", 0), hi=c("stone", 6))
    # Steel corner reinforcement plates on top deck
    cv.outline_box(3, 12, 9, 16, c("steel", 4), c("kuro", 0), hi=c("steel", 5))
    cv.outline_box(36, 12, 42, 16, c("steel", 3), c("kuro", 0), hi=c("steel", 4))
    cv.outline_box(3, 20, 9, 25, c("steel", 4), c("kuro", 0), hi=c("steel", 5))
    cv.outline_box(36, 20, 42, 25, c("steel", 3), c("kuro", 0), hi=c("steel", 4))

    # Sunken coal firepit basin (x=9..36, y=14..22) brimming with roaring orange/yellow coals
    cv.outline_box(9, 14, 36, 22, c("kuro", 1), c("kuro", 0))
    for y in range(15, 21):
        for x in range(10, 35):
            d = ((x - 22.0) / 11.5) ** 2 + ((y - 18.0) / 3.2) ** 2
            if d < 0.22:
                col = c("white", 6) if (x + y) % 2 == 0 else c("yellow", 5)
            elif d < 0.50:
                col = c("yellow", 4 if (x * 3 + y) % 3 == 0 else 5)
            elif d < 0.82:
                col = c("orange", 4 if (x + y) % 2 == 0 else 3)
            else:
                col = c("red", 2 if (x + y) % 3 == 0 else 3)
            cv.px(x, y, col)
    # Roaring flame licks rising above coal bed (y=9..15)
    for fx, fy, fh, ci in ((16, 15, 3, 4), (19, 15, 5, 5), (22, 15, 6, 5), (25, 15, 4, 4), (28, 15, 3, 3)):
        cv.vline(fx, fy - fh, fy, c("orange", 4))
        cv.vline(fx + 1, fy - fh + 1, fy, c("red", 3))
        cv.vline(fx, fy - fh + 2, fy, c("yellow", ci))
    cv.px(22, 12, c("white", 6))
    # White-hot iron billet + poker resting across coal bed
    line_px(cv, 26, 17, 38, 22, c("kuro", 1))
    line_px(cv, 21, 17, 26, 17, c("yellow", 5))
    cv.px(20, 17, c("white", 6))

    # --- Front Stone & Riveted Steel Furnace Body (x=3..42, y=24..44) ---
    cv.brick_course(3, 24, 42, 44, ramp="stone", base_i=3, mortar_i=1, hi_i=4, row_h=5, brick_w=9)
    cv.vline(3, 24, 44, c("stone", 0))
    cv.vline(41, 24, 44, c("stone", 0))
    cv.hline(3, 42, 24, c("steel", 4))
    cv.hline(3, 42, 25, c("kuro", 1))
    cv.hline(3, 42, 43, c("stone", 0))
    # Heavy vertical steel straps with rivets on furnace front
    for sx in (7, 36):
        cv.rect(sx, 25, sx + 3, 43, c("steel", 2))
        cv.vline(sx, 25, 43, c("steel", 4))
        for ry in (27, 32, 37, 41):
            cv.px(sx + 1, ry, c("steel", 5))

    # Arched glowing ash-pit & draft chamber (x=14..31, y=29..43)
    for x in range(14, 31):
        arch_top = 29 + int(((x - 22.0) ** 2) / 18.0)
        cv.px(x, arch_top - 1, c("steel", 4))
        for y in range(arch_top, 43):
            cv.px(x, y, c("ink", 0) if y < 38 else c("red", 2))
    # Glowing ember bed + iron grate bars inside ash mouth
    cv.rect(16, 37, 29, 41, c("orange", 3))
    cv.hline(17, 28, 38, c("yellow", 4))
    for gx in range(16, 30, 3):
        cv.vline(gx, 32, 42, c("kuro", 1))

    # --- Right Twin Dwarven Leather Bellows & Timber Rig (x=40..61, y=13..44) ---
    # Iron tuyere blast pipes feeding into furnace wall (x=39..45, y=19..24 & y=29..34)
    for py in (19, 29):
        cv.outline_box(39, py, 46, py + 4, c("yellow", 3), c("kuro", 0), hi=c("yellow", 5))

    # Timber support posts for twin bellows
    cv.outline_box(57, 15, 61, 44, c("wood", 3), c("wood", 0), hi=c("wood", 5))
    cv.outline_box(43, 36, 58, 44, c("wood", 2), c("wood", 0), hi=c("wood", 4))

    # Upper & Lower Teardrop Accordion Leather Bellows (`cha` leather + `cedar` paddles)
    for by0 in (14, 25):
        # Accordion pleated `cha` leather chamber (y=by0+2 .. by0+9)
        for y in range(by0 + 2, by0 + 10):
            pleat = 2 if (y - by0) % 2 == 0 else 4
            cv.hline(45, 58, y, c("cha", pleat))
            cv.px(45, y, c("cha", 1))
            cv.px(57, y, c("cha", 1))
        # Sloped 3/4 top oak/cedar paddle board with brass studs
        for x in range(44, 59):
            top_y = by0 + (48 - x) // 5 if x < 48 else by0
            cv.rect(x, top_y, x + 1, by0 + 4, c("cedar", 4 if x < 54 else 3))
            cv.px(x, top_y, c("cedar", 6 if x < 53 else 5))
            cv.px(x, by0 + 4, c("wood", 1))
        for sx in (47, 51, 55):
            cv.px(sx, by0 + 2, c("yellow", 5))
        # Handle grip & iron pull lever
        cv.rect(58, by0 + 1, 61, by0 + 4, c("wood", 4))
        cv.px(60, by0 + 2, c("yellow", 4))

    # Overhead iron pump lever bar & chain on upper bellows
    line_px(cv, 46, 10, 60, 14, c("steel", 4))
    line_px(cv, 46, 11, 60, 15, c("kuro", 1))
    cv.vline(52, 12, 16, c("steel", 5))

    return cv


# ---------------------------------------------------------------------------
# 4. sn-f18-in-quench-oil-trough (low_furniture, 3x2 = 48x32)
# ---------------------------------------------------------------------------
def build_quench_oil_trough() -> Canvas:
    cv = Canvas(3, 2)  # 48x32

    # Contact shadow
    cv.rect(5, 28, 45, 31, c("asphalt", 0))
    cv.rect(43, 24, 45, 29, c("asphalt", 0))

    # Heavy Iron Bracket Legs (left x=6..12, right x=36..42, y=25..30)
    for lx in (6, 36):
        cv.outline_box(lx, 25, lx + 6, 30, c("steel", 2), c("kuro", 0), hi=c("steel", 4))
        cv.px(lx + 2, 27, c("steel", 5))

    # --- Riveted Iron Trough Front Vertical Wall (x=4..44, y=16..27) ---
    cv.outline_box(4, 16, 44, 27, c("steel", 2), c("kuro", 0), hi=c("steel", 4), sh=c("kuro", 1))
    # Vertical steel rib seams & bright rivets
    for rx in (5, 17, 30, 42):
        cv.vline(rx, 17, 26, c("steel", 3 if rx < 30 else 1))
        cv.px(rx, 18, c("steel", 5))
        cv.px(rx, 24, c("steel", 5))
    # Wrought-iron carry rings on front & sides
    cv.outline_box(22, 20, 26, 25, c("steel", 1), c("kuro", 0))
    cv.hline(22, 26, 20, c("steel", 5))
    cv.rect(2, 16, 4, 21, c("kuro", 2))
    cv.rect(44, 16, 46, 21, c("kuro", 1))

    # --- 3/4 Top Steel Rim & Steaming Turquoise Quench Water (x=4..44, y=6..17) ---
    cv.outline_box(4, 6, 44, 17, c("steel", 4), c("kuro", 0), hi=c("steel", 6))
    cv.outline_box(6, 8, 42, 15, c("kuro", 1), c("kuro", 0))
    # Corner bolts on top flange
    for bx, by in ((5, 7), (42, 7), (5, 15), (42, 15)):
        cv.px(bx, by, c("steel", 6))

    # Steaming dark teal quench water/oil fill (x=7..41, y=9..14)
    for y in range(9, 15):
        for x in range(7, 41):
            col = c("teal", 1 if y == 9 else (2 if y < 12 else 3))
            if (x + y * 2) % 7 == 0 and y >= 11:
                col = c("teal", 4)
            cv.px(x, y, col)

    # Concentric water ripple around plunging hot blade at x=24, y=12
    ellipse_ring(cv, 24.0, 11.8, 7.5, 2.2, 5.5, 1.4, c("teal", 5))
    ellipse_ring(cv, 24.0, 11.8, 4.0, 1.3, 2.2, 0.6, c("glass", 6))

    # --- Blacksmith Tongs Gripping Half-Submerged Glowing Broadsword ---
    # Submerged lower blade tip dimly visible in teal water (x=24..31, y=12..14)
    line_px(cv, 24, 12, 30, 13, c("glass", 4))
    # Above-water forged blade glowing cherry-red -> orange -> yellow near quench hiss!
    line_px(cv, 16, 6, 24, 11, c("orange", 4))
    line_px(cv, 17, 6, 25, 11, c("yellow", 5))
    line_px(cv, 15, 7, 22, 11, c("red", 3))
    cv.px(23, 11, c("white", 6))  # white-hot hiss point
    cv.px(25, 11, c("white", 6))
    # Iron crossguard & tang at x=14..18, y=4..8
    line_px(cv, 14, 8, 18, 4, c("steel", 4))

    # Long crossed iron blacksmith tongs resting over left rim (x=6..17, y=2..10)
    line_px(cv, 6, 3, 16, 7, c("kuro", 1))
    line_px(cv, 6, 5, 16, 6, c("steel", 3))
    cv.px(12, 5, c("yellow", 4))  # brass rivet pivot

    # Crisp rising steam curls (opaque white / coolwhite pixels)
    for sx, sy, col in (
        (22, 8, c("white", 6)),
        (21, 6, c("coolwhite", 5)),
        (22, 4, c("white", 6)),
        (27, 8, c("glass", 6)),
        (28, 6, c("white", 5)),
        (27, 3, c("coolwhite", 4)),
        (33, 9, c("glass", 6)),
        (34, 7, c("coolwhite", 5)),
    ):
        cv.px(sx, sy, col)

    return cv


# ---------------------------------------------------------------------------
# 5. sn-f18-in-mithril-anvil-block (low_furniture, 2x2 = 32x32)
# ---------------------------------------------------------------------------
def build_mithril_anvil_block() -> Canvas:
    cv = Canvas(2, 2)  # 32x32

    # Contact shadow around oak stump base
    cv.ellipse_fill(16.5, 28.5, 11.5, 2.5, c("asphalt", 0))

    # --- Iron-Hooped Dark Oak Anvil Block (x=6..26, y=14..29) ---
    # Vertical cylindrical darkwood staves
    for y in range(16, 29):
        for x in range(6, 26):
            curve = int(1.6 * math.sin(((x - 6) / 19.0) * math.pi))
            if y <= 27 + curve:
                if x in (6, 25):
                    col = c("darkwood", 0)
                elif x < 11:
                    col = c("darkwood", 5 if x % 2 == 0 else 4)
                elif x < 18:
                    col = c("darkwood", 4 if (x + y) % 4 != 0 else 3)
                elif x < 22:
                    col = c("darkwood", 2)
                else:
                    col = c("darkwood", 1)
                cv.px(x, y, col)

    # Two riveted steel binding hoops around oak stump (y=19..21 and y=25..27)
    for hy in (19, 25):
        for x in range(6, 26):
            dy = 1 if 9 <= x <= 22 else 0
            col = c("kuro", 0) if x in (6, 25) else (c("steel", 4) if x < 14 else (c("steel", 3) if x < 20 else c("steel", 1)))
            cv.px(x, hy + dy, col)
            cv.px(x, hy + dy + 1, c("kuro", 1) if x not in (6, 25) else c("kuro", 0))
        for rx in (9, 15, 21):
            cv.px(rx, hy + 1, c("steel", 6))

    # 3/4 Top wood end-grain surface of oak block (x=6..26, y=14..18)
    cv.ellipse_fill(15.5, 16.0, 9.8, 2.5, c("darkwood", 0))
    cv.ellipse_fill(15.5, 16.0, 8.8, 1.9, c("cedar", 4))
    cv.ellipse_fill(15.5, 16.0, 5.5, 1.1, c("cedar", 5))

    # --- Silver-Blue Mithril Rune Anvil (x=2..30, y=4..18) ---
    # Splayed bolted anvil base feet (x=9..23, y=15..18)
    cv.outline_box(9, 15, 23, 18, c("coolwhite", 2), c("steel", 0), hi=c("coolwhite", 4))
    cv.px(10, 16, c("yellow", 4))  # hold-down bolt
    cv.px(21, 16, c("yellow", 4))

    # Sculpted anvil waist (x=11..21, y=10..16) with glowing cyan mithril rune
    cv.outline_box(11, 10, 21, 16, c("coolwhite", 2), c("steel", 0))
    cv.vline(12, 10, 15, c("coolwhite", 4))
    cv.vline(19, 10, 15, c("steel", 2))
    # Glowing cyan/blue dwarven rune on waist
    cv.px(15, 11, c("glass", 6))
    cv.px(16, 11, c("teal", 5))
    cv.px(14, 12, c("teal", 4))
    cv.px(15, 12, c("white", 6))
    cv.px(16, 12, c("glass", 6))
    cv.px(17, 12, c("blue", 4))
    cv.px(15, 13, c("teal", 5))
    cv.px(16, 13, c("teal", 4))

    # Tapered conical anvil horn on left (x=2..10, y=6..11)
    for x in range(2, 10):
        y_top = 8 - (x - 2) // 3
        y_bot = 9 + (x - 2) // 3
        for y in range(y_top, y_bot + 1):
            if y == y_top:
                col = c("white", 6) if x > 4 else c("coolwhite", 5)
            elif y == y_bot:
                col = c("steel", 1)
            else:
                col = c("coolwhite", 3)
            cv.px(x, y, col)
    cv.px(1, 8, c("steel", 2))

    # Flat 3/4 Polished Mithril Face & Right Heel (x=9..29, y=4..11)
    cv.outline_box(9, 4, 25, 10, c("coolwhite", 4), c("steel", 1), hi=c("white", 6), sh=c("coolwhite", 2))
    cv.rect(10, 5, 24, 8, c("coolwhite", 5))
    # Step & heel on right (x=24..29, y=5..10)
    cv.outline_box(24, 5, 29, 10, c("coolwhite", 3), c("steel", 0), hi=c("coolwhite", 5))
    # Square hardy hole & pritchel hole on heel/face
    cv.rect(22, 6, 24, 7, c("steel", 0))
    cv.px(26, 7, c("steel", 0))

    # Blacksmith forging hammer leaning against front-right of stump (x=22..29, y=19..29)
    line_px(cv, 24, 21, 28, 29, c("cedar", 5))
    line_px(cv, 25, 21, 29, 29, c("wood", 2))
    cv.outline_box(21, 19, 27, 23, c("steel", 4), c("kuro", 0), hi=c("coolwhite", 5))

    return cv


# ---------------------------------------------------------------------------
# 6. sn-f18-in-pedal-grindstone (low_furniture, 2x2 = 32x32)
# ---------------------------------------------------------------------------
def build_pedal_grindstone() -> Canvas:
    cv = Canvas(2, 2)  # 32x32

    # Contact shadow
    cv.rect(3, 28, 29, 31, c("asphalt", 0))

    # Rear timber A-frame legs (drawn behind wheel: x=5..8 and x=24..27, y=13..28)
    cv.outline_box(5, 13, 8, 28, c("wood", 2), c("wood", 0))
    cv.outline_box(24, 13, 27, 28, c("wood", 2), c("wood", 0))

    # Sheet-iron water drip trough slung under wheel (x=8..24, y=18..24)
    cv.outline_box(8, 18, 24, 24, c("steel", 2), c("kuro", 0), hi=c("steel", 4), sh=c("kuro", 1))
    cv.hline(10, 22, 19, c("teal", 3))  # cooling water inside trough
    cv.px(12, 19, c("glass", 6))

    # --- Round Sandstone Grinding Wheel (3/4 Thick Cylinder: x=8..23, y=2..20) ---
    # 3px thick stone edge rim shifted left-up to show 3/4 wheel breadth!
    cv.ellipse_fill(14.5, 11.0, 6.8, 8.5, c("stone", 0))
    cv.ellipse_fill(14.5, 11.0, 5.9, 7.6, c("stone", 5))
    # Front circular sandstone face shifted right-down (cx=17.0, cy=11.5)
    cv.ellipse_fill(17.0, 11.5, 6.5, 8.2, c("stone", 1))
    for y in range(4, 20):
        for x in range(11, 24):
            d = ((x - 17.0) / 5.7) ** 2 + ((y - 11.5) / 7.3) ** 2
            if d <= 1.0:
                if 0.42 < d < 0.58:
                    col = c("stone", 2)  # grit ring groove
                elif x + y < 27:
                    col = c("stone", 4)
                else:
                    col = c("stone", 3 if (x + y) % 3 != 0 else 2)
                cv.px(x, y, col)
    # Bright top-left bevel across stone grinding tread
    for y in range(4, 12):
        for x in range(9, 15):
            if cv.get(x, y) == c("stone", 5):
                cv.px(x, y, c("stone", 6) if y < 8 else c("stone", 5))
    # Wet darkened lower rim of wheel dipping into water pan
    for x in range(13, 21):
        if cv.get(x, 18)[3] > 0:
            cv.px(x, 18, c("stone", 1))

    # Iron axle hub & crank arm
    cv.outline_box(15, 10, 19, 14, c("steel", 4), c("kuro", 0), hi=c("steel", 6))

    # --- Front Timber Frame Rails & Legs (x=3..29, y=11..29) ---
    # Horizontal side beam across front of axle (x=3..29, y=11..15)
    cv.outline_box(3, 11, 14, 15, c("wood", 4), c("wood", 0), hi=c("cedar", 5))
    cv.outline_box(19, 11, 29, 15, c("wood", 4), c("wood", 0), hi=c("cedar", 5))
    # Front splayed timber legs (x=3..7 and x=25..29, y=14..29)
    cv.outline_box(3, 14, 7, 29, c("wood", 4), c("wood", 0), hi=c("cedar", 5))
    cv.outline_box(25, 14, 29, 29, c("wood", 3), c("wood", 0), hi=c("wood", 5))
    # Lower stretcher bar
    cv.hline(7, 25, 25, c("wood", 2))
    cv.hline(7, 25, 26, c("wood", 0))

    # Iron crank arm & connecting pitman rod down to wooden foot treadle pedal
    line_px(cv, 17, 13, 19, 16, c("steel", 5))
    cv.vline(19, 16, 27, c("kuro", 1))
    cv.vline(20, 16, 27, c("steel", 4))
    # Wooden foot pedal board at bottom (x=10..22, y=26..29)
    cv.outline_box(10, 26, 22, 29, c("cedar", 4), c("wood", 0), hi=c("cedar", 6))

    return cv


# ---------------------------------------------------------------------------
# 7. sn-f18-in-frost-apothecary-shelf (tall_furniture, 3x3 = 48x48)
# ---------------------------------------------------------------------------
def build_frost_apothecary_shelf() -> Canvas:
    cv = Canvas(3, 3)  # 48x48

    # Contact shadow
    cv.rect(4, 44, 45, 47, c("asphalt", 0))

    # --- Pine Cabinet Frame & 3/4 Top Cornice (x=3..45, y=3..45) ---
    # 3/4 Top pine shelf surface (y=4..11)
    cv.outline_box(3, 4, 45, 11, c("cedar", 4), c("wood", 0), hi=c("cedar", 6))
    cv.outline_box(3, 9, 45, 12, c("wood", 4), c("wood", 0), hi=c("cedar", 5))

    # Props atop cabinet cornice (y=0..9):
    # 1) Stone mortar & pestle on left (x=7..15, y=2..9)
    line_px(cv, 12, 1, 14, 5, c("stone", 6))
    cv.outline_box(7, 4, 15, 9, c("stone", 4), c("stone", 0), hi=c("stone", 6))
    cv.hline(8, 14, 5, c("teal", 4))  # crushed frost-herb powder
    # 2) Raw glowing ice-mana crystal cluster in center (x=20..27, y=1..9)
    cv.rect(22, 2, 25, 9, c("blue", 4))
    cv.vline(23, 1, 8, c("glass", 6))
    cv.px(23, 1, c("white", 6))
    cv.rect(20, 5, 22, 9, c("teal", 4))
    cv.rect(25, 4, 27, 9, c("glass", 5))
    # 3) Tall stoppered frost-elixir decanter on right (x=33..40, y=1..9)
    cv.outline_box(34, 4, 40, 9, c("teal", 4), c("teal", 0), hi=c("glass", 6))
    cv.rect(36, 2, 38, 4, c("glass", 5))
    cv.hline(36, 38, 1, c("cedar", 5))

    # --- Main Pine Cabinet Uprights & Two Open Display Shelves (y=12..34) ---
    cv.outline_box(4, 12, 44, 44, c("wood", 4), c("wood", 0))
    # Left & right pine side stiles
    cv.rect(5, 12, 8, 34, c("wood", 4))
    cv.vline(5, 12, 34, c("cedar", 5))
    cv.rect(40, 12, 43, 34, c("wood", 3))

    # Recessed darkwood cabinet back inside Shelf 1 (y=12..21) & Shelf 2 (y=23..32)
    cv.rect(8, 12, 40, 21, c("darkwood", 1))
    cv.rect(8, 23, 40, 32, c("darkwood", 1))
    for vx in range(12, 40, 6):
        cv.vline(vx, 12, 21, c("darkwood", 0))
        cv.vline(vx, 23, 32, c("darkwood", 0))

    # Middle shelf plank (y=21..23) & counter divider plank (y=32..34)
    cv.outline_box(5, 21, 43, 23, c("cedar", 4), c("wood", 0), hi=c("cedar", 5))
    cv.outline_box(4, 32, 44, 35, c("cedar", 4), c("wood", 0), hi=c("cedar", 6))

    # --- Shelf 1 Contents: Glowing Blue/Teal Potions & Snow-Lotus Jars (y=13..21) ---
    # Glowing cobalt round flask (x=9..15)
    cv.ellipse_fill(12.0, 18.0, 2.8, 2.6, c("blue", 4))
    cv.rect(11, 14, 13, 16, c("glass", 5))
    cv.hline(11, 13, 13, c("cedar", 5))
    cv.px(11, 17, c("white", 6))
    cv.px(12, 18, c("glass", 6))
    # Glowing cyan potion phial (x=16..20)
    cv.outline_box(16, 15, 20, 21, c("teal", 4), c("teal", 1), hi=c("glass", 6))
    cv.px(17, 17, c("white", 6))
    cv.hline(17, 19, 14, c("cedar", 5))
    # Two clear glass specimen jars holding pale pink/white snow-lotus blooms (x=22..30, x=31..39)
    for jx, lotus_ramp in ((22, "white"), (31, "pink")):
        cv.outline_box(jx, 14, jx + 7, 21, c("glass", 2), c("glass", 0), hi=c("glass", 5))
        cv.hline(jx + 1, jx + 6, 13, c("cedar", 4))  # wooden lid
        # Snow-lotus blossom inside jar
        cv.px(jx + 3, 16, c("white", 6))
        cv.px(jx + 2, 17, c(lotus_ramp, 5))
        cv.px(jx + 3, 17, c("yellow", 5))
        cv.px(jx + 4, 17, c(lotus_ramp, 5))
        cv.px(jx + 3, 18, c("foliage", 4))
        cv.px(jx + 3, 19, c("foliage", 3))
        cv.px(jx + 1, 15, c("white", 6))  # glass reflection

    # --- Shelf 2 Contents: Herb Canisters, Frost-Mint Bundle & Brass Scale (y=24..32) ---
    # Two ceramic herb canisters with cream labels (x=9..15, x=16..22)
    for cx0, lid_c in ((9, "blue"), (16, "teal")):
        cv.outline_box(cx0, 25, cx0 + 6, 32, c("cream", 5), c("stone", 1), hi=c("white", 6))
        cv.hline(cx0 + 1, cx0 + 5, 24, c(lid_c, 4))
        cv.rect(cx0 + 1, 28, cx0 + 5, 30, c(lid_c, 3))
    # Brass apothecary scale (x=24..32, y=24..32)
    cv.vline(28, 24, 32, c("yellow", 4))
    cv.hline(25, 32, 25, c("yellow", 5))
    cv.hline(24, 27, 29, c("yellow", 4))
    cv.hline(30, 33, 29, c("yellow", 4))
    cv.hline(26, 31, 31, c("yellow", 5))
    # Glowing frost-berry & mint jar on right (x=34..39)
    cv.outline_box(34, 25, 39, 32, c("teal", 3), c("teal", 0), hi=c("glass", 6))
    cv.px(36, 27, c("white", 6))
    cv.px(35, 29, c("foliage", 5))

    # --- Lower 6-Drawer Apothecary Chest Base (x=5..43, y=35..45) ---
    for row_y in (35, 39):
        for col_x in (6, 19, 31):
            dw = 11 if col_x < 31 else 11
            cv.outline_box(col_x, row_y, col_x + dw, row_y + 4, c("wood", 4), c("wood", 1), hi=c("cedar", 5))
            cv.rect(col_x + 4, row_y + 1, col_x + 7, row_y + 2, c("white", 5))  # label plate
            cv.px(col_x + 5, row_y + 2, c("yellow", 5))  # brass knob
    # Bracket feet at bottom corners
    cv.outline_box(4, 43, 10, 46, c("wood", 3), c("wood", 0))
    cv.outline_box(38, 43, 44, 46, c("wood", 2), c("wood", 0))

    return cv


# ---------------------------------------------------------------------------
# 8. sn-f18-in-expedition-map-table (low_furniture, 4x3 = 64x48)
# ---------------------------------------------------------------------------
def build_expedition_map_table() -> Canvas:
    cv = Canvas(4, 3)  # 64x48

    # Floor contact shadows under legs & stretcher
    cv.rect(5, 43, 60, 47, c("asphalt", 0))

    # --- Rear Table Legs & H-Stretcher (visible in open gap under table: y=33..44) ---
    cv.outline_box(11, 33, 15, 42, c("floorwood", 1), c("wood", 0))
    cv.outline_box(49, 33, 53, 42, c("floorwood", 1), c("wood", 0))
    cv.outline_box(8, 38, 56, 41, c("floorwood", 2), c("wood", 0), hi=c("floorwood", 3))

    # --- Front Turned Oak Table Legs (x=5..10 and x=54..59, y=32..45) ---
    for lx in (5, 54):
        cv.outline_box(lx, 32, lx + 5, 45, c("floorwood", 3), c("wood", 0), hi=c("floorwood", 5))
        cv.vline(lx + 1, 33, 44, c("floorwood", 4))
        cv.hline(lx, lx + 5, 36, c("wood", 1))
        cv.hline(lx, lx + 5, 42, c("yellow", 4))  # brass foot ferrule

    # --- Carved Oak Apron with Rolled Map Scroll Cubbies (x=5..59, y=27..34) ---
    cv.outline_box(5, 27, 59, 34, c("floorwood", 2), c("wood", 0), hi=c("floorwood", 4))
    # Left drawer with brass pull (x=12..29, y=28..33)
    cv.outline_box(12, 28, 29, 33, c("floorwood", 3), c("wood", 0), hi=c("floorwood", 4))
    cv.rect(19, 30, 22, 31, c("yellow", 5))
    # Right chart cubbyhole stuffed with rolled parchment scrolls (x=34..51, y=28..33)
    cv.outline_box(34, 28, 51, 33, c("darkwood", 0), c("wood", 0))
    for sx in (36, 40, 44, 48):
        cv.ellipse_fill(sx + 0.5, 30.5, 1.5, 1.5, c("cream", 5))
        cv.px(sx, 30, c("cream", 2))
        cv.px(sx + 1, 30, c("white", 6))

    # --- Expansive 3/4 Oak Tabletop (x=3..61, y=6..28) ---
    cv.outline_box(3, 6, 61, 28, c("floorwood", 3), c("wood", 0), hi=c("floorwood", 5), sh=c("floorwood", 1))
    # Wood plank seams & warm oak grain across tabletop
    for py in (11, 16, 21):
        cv.hline(5, 59, py, c("floorwood", 2))
        cv.hline(5, 59, py + 1, c("floorwood", 4))
    # Brass corner reinforcements on tabletop
    for bx, by in ((4, 7), (58, 7), (4, 25), (58, 25)):
        cv.rect(bx, by, bx + 2, by + 2, c("yellow", 4))

    # --- Unrolled Arctic Sea & Glacier Parchment Chart (x=14..49, y=8..25) ---
    # Curled parchment scroll edges on left (`x=14..16`) & right (`x=47..49`)
    cv.rect(15, 9, 48, 25, c("cream", 5))
    cv.hline(15, 48, 9, c("cream", 6))
    cv.hline(15, 48, 24, c("cream", 3))
    cv.outline_box(13, 8, 16, 25, c("cream", 4), c("cream", 1), hi=c("white", 6))
    cv.outline_box(47, 8, 50, 25, c("cream", 4), c("cream", 1), hi=c("cream", 6))

    # Painted Arctic Sea channels (`blue`/`teal`) & White Glacier Shelf on map
    cv.ellipse_fill(31.0, 16.5, 11.5, 5.2, c("blue", 3))
    cv.ellipse_fill(32.5, 17.0, 8.5, 3.8, c("blue", 2))
    # Jagged white northern ice pack & glacier islands
    cv.rect(20, 11, 31, 15, c("coolwhite", 5))
    cv.rect(22, 12, 28, 14, c("white", 6))
    cv.rect(35, 12, 43, 16, c("coolwhite", 4))
    cv.rect(37, 13, 41, 15, c("white", 6))
    cv.rect(25, 18, 30, 21, c("teal", 4))
    # Dotted crimson expedition sea route + X destination marker
    for rx, ry in ((20, 20), (23, 19), (26, 17), (30, 16), (34, 17), (38, 15)):
        cv.px(rx, ry, c("red", 3))
    cv.px(40, 14, c("red", 4))
    cv.px(42, 14, c("red", 4))
    cv.px(41, 15, c("red", 4))
    cv.px(40, 16, c("red", 4))
    cv.px(42, 16, c("red", 4))

    # --- Upright Hunting Dagger Pinning Top-Right Map Corner (x=42..47, y=2..13) ---
    cv.vline(44, 6, 13, c("steel", 5))
    cv.vline(45, 6, 13, c("steel", 2))
    cv.hline(42, 47, 6, c("yellow", 4))  # brass crossguard
    cv.rect(44, 2, 46, 6, c("wood", 2))  # grip
    cv.px(44, 2, c("yellow", 5))         # pommel

    # --- Warm Glowing Brass Storm Lantern on Left of Table (x=6..13, y=4..18) ---
    cv.ellipse_fill(9.5, 17.0, 3.5, 1.5, c("floorwood", 1))
    # Warm light pool on oak tabletop
    cv.ellipse_fill(10.0, 16.5, 4.2, 2.0, c("floorwood", 5))
    cv.outline_box(7, 14, 12, 18, c("yellow", 3), c("wood", 0), hi=c("yellow", 5))
    cv.outline_box(7, 8, 12, 14, c("orange", 4), c("yellow", 2))
    cv.rect(8, 9, 11, 13, c("yellow", 5))
    cv.px(9, 10, c("white", 6))
    cv.outline_box(6, 6, 13, 9, c("yellow", 4), c("wood", 0), hi=c("yellow", 5))
    cv.hline(8, 11, 4, c("steel", 4))

    # --- Open Brass Navigator Compass & Magnifier on Right (x=51..58, y=17..24) ---
    cv.ellipse_fill(54.5, 20.5, 3.4, 2.8, c("yellow", 3))
    cv.ellipse_fill(54.5, 20.5, 2.3, 1.8, c("white", 6))
    cv.px(54, 20, c("red", 4))   # north needle
    cv.px(55, 21, c("navy", 2))  # south needle
    cv.px(53, 18, c("yellow", 5))

    return cv


# ---------------------------------------------------------------------------
# 9. sn-f18-in-ski-snowshoe-rack (tall_furniture, 3x3 = 48x48)
# ---------------------------------------------------------------------------
def build_ski_snowshoe_rack() -> Canvas:
    cv = Canvas(3, 3)  # 48x48

    # Floor contact shadow
    cv.rect(4, 44, 45, 47, c("asphalt", 0))

    # --- Wooden Rack Frame & Slatted Drip Base (x=3..45, y=8..45) ---
    # 3/4 Slatted wooden drip tray at floor (x=3..45, y=36..45)
    cv.outline_box(3, 36, 45, 45, c("wood", 3), c("wood", 0), hi=c("cedar", 5), sh=c("wood", 1))
    for sy in (38, 40, 42):
        cv.hline(5, 43, sy, c("cedar", 4))
        cv.hline(5, 43, sy + 1, c("darkwood", 1))
    # Melted snow puddles glinting in tray
    cv.rect(9, 39, 15, 41, c("coolwhite", 4))
    cv.px(11, 39, c("white", 6))
    cv.rect(18, 41, 23, 42, c("glass", 5))

    # Rear & side vertical timber posts (x=4..8 and x=40..44, y=8..44)
    cv.outline_box(4, 8, 8, 44, c("wood", 4), c("wood", 0), hi=c("cedar", 5))
    cv.outline_box(40, 8, 44, 44, c("wood", 3), c("wood", 0), hi=c("wood", 5))
    # Upper 3/4 horizontal peg beam (y=9..14) & middle retention rail (y=24..28)
    cv.outline_box(4, 9, 44, 14, c("wood", 4), c("wood", 0), hi=c("cedar", 6))
    cv.outline_box(6, 24, 42, 28, c("wood", 3), c("wood", 0), hi=c("cedar", 5))

    # --- Pair 1 & Pair 2 Carved Ash-Wood Skis Standing Upright (x=9..23, y=2..41) ---
    for sx0, ramp_hi, tip_c in ((9, 6, "red"), (17, 5, "blue")):
        # Left & right ski of the pair (each 3px wide)
        for ski_dx in (0, 3):
            x = sx0 + ski_dx
            # Curved pointed ski tip at top (y=2..6)
            cv.px(x + 1, 2, c("cedar", ramp_hi))
            cv.rect(x, 3, x + 3, 6, c("cedar", ramp_hi - 1))
            cv.hline(x, x + 3, 5, c(tip_c, 4))  # painted Nordic tip stripe
            # Ski body down to drip tray (y=6..41)
            cv.rect(x, 6, x + 3, 41, c("cedar", 4 if ski_dx == 0 else 3))
            cv.vline(x, 6, 41, c("cedar", ramp_hi))
            cv.vline(x + 2, 6, 41, c("wood", 1))
            # Leather boot binding strap at mid-ski (y=20..24)
            cv.rect(x, 20, x + 3, 24, c("cha", 2))
            cv.px(x + 1, 21, c("yellow", 5))  # brass buckle

    # Pair of bamboo/steel ski poles with round snow baskets (x=23..26, y=6..42)
    cv.vline(24, 7, 41, c("straw", 4))
    cv.vline(25, 8, 41, c("straw", 2))
    cv.rect(23, 6, 26, 9, c("cha", 3))  # leather grip
    # Round snow basket ring near bottom (y=36..38)
    cv.hline(22, 27, 37, c("steel", 4))
    cv.px(24, 36, c("kuro", 1))
    cv.px(24, 38, c("kuro", 1))

    # --- Pair of Woven Rawhide Snowshoes Hanging on Pegs (x=27..41, y=11..39) ---
    # Back snowshoe peeking slightly offset (x=33..41, y=13..37)
    cv.ellipse_fill(37.0, 22.0, 3.8, 7.5, c("wood", 2))
    cv.vline(37, 29, 37, c("wood", 2))

    # Foreground detailed teardrop bent-cedar & rawhide snowshoe (x=27..38, y=12..38)
    cx_s, cy_s = 32.5, 21.5
    for y in range(12, 32):
        for x in range(27, 39):
            d = ((x - cx_s) / 5.2) ** 2 + ((y - cy_s) / 8.8) ** 2
            if 0.68 <= d <= 1.0:
                cv.px(x, y, c("cedar", 5 if x < 33 else 3))
            elif d < 0.68:
                # Criss-cross woven rawhide webbing
                col = c("cream", 5) if (x + y) % 2 == 0 else c("cha", 4)
                if y in (17, 25):
                    col = c("cedar", 4)  # wooden crossbars
                cv.px(x, y, col)
    # Teardrop wooden tail of snowshoe (x=31..34, y=30..38)
    cv.vline(32, 30, 38, c("cedar", 5))
    cv.vline(33, 30, 38, c("wood", 2))
    # Leather toe harness in center of snowshoe
    cv.outline_box(30, 19, 35, 23, c("cha", 3), c("cha", 1), hi=c("cha", 5))
    cv.px(32, 20, c("yellow", 5))
    # Wooden peg at top
    cv.rect(32, 10, 34, 13, c("wood", 5))

    return cv


# ---------------------------------------------------------------------------
# 10. sn-f18-in-castiron-potbelly-stove (tall_furniture, 2x3 = 32x48)
# ---------------------------------------------------------------------------
def build_castiron_potbelly_stove() -> Canvas:
    cv = Canvas(2, 3)  # 32x48

    # Contact shadow around stone hearth pad
    cv.rect(4, 44, 29, 47, c("asphalt", 0))

    # --- Fireproof Stone Hearth Pad (3/4 Slab: x=3..29, y=37..45) ---
    cv.outline_box(3, 37, 29, 43, c("stone", 3), c("stone", 0), hi=c("stone", 5))
    cv.outline_box(3, 42, 29, 45, c("stone", 2), c("stone", 0), hi=c("stone", 4))
    cv.vline(11, 38, 44, c("stone", 1))
    cv.vline(20, 38, 44, c("stone", 1))
    # Warm orange firelight cast onto center of stone hearth pad!
    cv.ellipse_fill(15.5, 40.5, 5.5, 1.6, c("orange", 2))
    cv.ellipse_fill(15.5, 40.5, 3.0, 0.9, c("orange", 4))

    # --- Vertical Sheet-Iron Flue Pipe at Rear-Center (x=12..18, y=0..16) ---
    for y in range(0, 16):
        for x in range(12, 18):
            col = c("kuro", 0) if x in (12, 17) else (c("kuro", 4) if x == 13 else (c("kuro", 3) if x == 14 else c("kuro", 1)))
            cv.px(x, y, col)
    # Crimped pipe collar ring & brass damper handle (y=6..8)
    cv.hline(11, 19, 7, c("steel", 4))
    cv.hline(11, 19, 8, c("kuro", 0))
    cv.hline(18, 21, 7, c("yellow", 5))

    # --- Cast-Iron Cabriole Legs (y=34..41) ---
    for lx in (7, 22):
        cv.rect(lx, 34, lx + 3, 41, c("kuro", 2))
        cv.vline(lx, 35, 41, c("steel", 3))
        cv.hline(lx - 1, lx + 3, 40, c("kuro", 1))

    # --- Bulging Potbelly Cast-Iron Stove Body (x=6..26, y=15..36) ---
    for y in range(18, 36):
        bulge = 2 if 23 <= y <= 31 else (1 if 20 <= y <= 33 else 0)
        x0, x1 = 8 - bulge, 24 + bulge
        for x in range(x0, x1):
            if x in (x0, x1 - 1):
                col = c("kuro", 0)
            elif y in (22, 32):
                col = c("steel", 3 if x < 16 else 1)  # cast-iron belly bands
            elif x < x0 + 3:
                col = c("kuro", 4)
            elif x < 17:
                col = c("kuro", 2)
            else:
                col = c("kuro", 1)
            cv.px(x, y, col)

    # Projecting ash-catcher lip at y=33..35
    cv.outline_box(9, 33, 23, 36, c("kuro", 3), c("kuro", 0), hi=c("steel", 4))

    # --- Glowing Cast-Iron Firebox Grate Door (x=10..22, y=23..32) ---
    cv.outline_box(10, 23, 22, 32, c("kuro", 2), c("kuro", 0), hi=c("steel", 4))
    # Roaring orange-yellow fire glowing behind vertical iron grate slots
    cv.rect(12, 25, 20, 30, c("orange", 4))
    cv.rect(13, 26, 19, 29, c("yellow", 5))
    cv.px(15, 27, c("white", 6))
    for gx in (13, 15, 17, 19):
        cv.vline(gx, 25, 30, c("kuro", 0))
    cv.px(21, 27, c("yellow", 5))  # brass door latch

    # --- 3/4 Circular Cast-Iron Cooking Top & Steaming Copper Kettle ---
    cv.ellipse_fill(15.5, 17.5, 9.2, 2.8, c("kuro", 0))
    cv.ellipse_fill(15.5, 17.5, 8.2, 2.1, c("kuro", 3))
    cv.ellipse_fill(15.5, 17.2, 6.5, 1.4, c("steel", 3))

    # Warm Copper/Brass Tea Kettle sitting on stove top (x=14..24, y=9..18)
    cv.ellipse_fill(19.0, 15.0, 4.2, 2.6, c("orange", 3))
    cv.ellipse_fill(18.8, 14.6, 3.2, 1.9, c("orange", 5))
    cv.px(17, 14, c("yellow", 5))  # specular shine
    cv.hline(17, 21, 12, c("yellow", 4))  # brass lid
    cv.px(19, 11, c("kuro", 1))           # lid knob
    # Arched iron handle (y=9..13) & spout on right (`x=23..25, y=12..15`)
    cv.hline(17, 22, 9, c("kuro", 2))
    cv.vline(16, 10, 13, c("kuro", 2))
    cv.vline(22, 10, 13, c("kuro", 1))
    line_px(cv, 22, 15, 25, 12, c("orange", 4))
    # White steam puffs rising from kettle spout
    cv.px(26, 10, c("white", 6))
    cv.px(27, 8, c("coolwhite", 5))
    cv.px(26, 6, c("white", 6))
    cv.px(28, 5, c("coolwhite", 4))

    return cv


# ---------------------------------------------------------------------------
# 11. sn-f18-in-cedar-sauna-tub (low_furniture, 3x2 = 48x32)
# ---------------------------------------------------------------------------
def build_cedar_sauna_tub() -> Canvas:
    cv = Canvas(3, 2)  # 48x32

    # Contact shadow under oval tub & front step stool
    cv.ellipse_fill(22.5, 27.5, 18.5, 3.5, c("asphalt", 0))
    cv.rect(34, 29, 46, 31, c("asphalt", 0))

    cx, top_cy, rx, ry = 22.0, 11.5, 17.5, 6.5

    # --- Exterior Vertical Cedar Stave Wall (x=4..40, y=11..28) ---
    for x in range(int(cx - rx), int(cx + rx) + 1):
        norm_x = (x - cx) / rx
        if abs(norm_x) <= 1.0:
            arc_dy = ry * math.sqrt(max(0.0, 1.0 - norm_x * norm_x))
            y_start = int(top_cy + arc_dy * 0.2)
            y_end = int(21.5 + arc_dy)
            is_border = abs(norm_x) > 0.93
            is_seam = (x % 4 == 0)
            for y in range(y_start, y_end + 1):
                if is_border or y == y_end:
                    col = c("wood", 0)
                elif is_seam:
                    col = c("wood", 2 if norm_x < 0.2 else 1)
                elif norm_x < -0.35:
                    col = c("cedar", 5)
                elif norm_x < 0.25:
                    col = c("cedar", 4)
                elif norm_x < 0.68:
                    col = c("cedar", 3)
                else:
                    col = c("cedar", 2)
                cv.px(x, y, col)

    # Two curved Copper/Orange Hoops hugging the oval cedar tub!
    for base_y in (15.5, 20.5):
        for x in range(int(cx - rx) + 1, int(cx + rx)):
            norm_x = (x - cx) / rx
            if abs(norm_x) <= 0.96:
                hy = int(base_y + ry * 0.92 * math.sqrt(max(0.0, 1.0 - norm_x * norm_x)))
                col = c("orange", 5 if norm_x < -0.2 else (4 if norm_x < 0.4 else 2))
                cv.px(x, hy, col)
                cv.px(x, hy + 1, c("orange", 2 if norm_x < 0.3 else 1))
                if x in (11, 22, 32):
                    cv.px(x, hy, c("yellow", 5))  # copper rivets

    # --- 3/4 Oval Cedar Rim & Steaming Turquoise Hot Spring Water ---
    cv.ellipse_fill(cx, top_cy, rx, ry, c("wood", 0))
    cv.ellipse_fill(cx, top_cy, rx - 1.0, ry - 0.6, c("cedar", 6))
    cv.ellipse_fill(cx, top_cy + 0.3, rx - 2.6, ry - 1.5, c("wood", 2))  # inner stave shadow

    # Steaming turquoise bathwater fill
    for y in range(int(top_cy - ry), int(top_cy + ry) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            d = ((x - cx) / (rx - 2.8)) ** 2 + ((y - (top_cy + 0.7)) / (ry - 1.8)) ** 2
            if d <= 1.0:
                if y < top_cy - 1:
                    col = c("teal", 3)
                elif d < 0.35:
                    col = c("glass", 6) if (x + y) % 5 == 0 else c("teal", 5)
                else:
                    col = c("teal", 4)
                cv.px(x, y, col)
    # Ripple highlights on water surface
    cv.hline(14, 21, 11, c("white", 6))
    cv.hline(24, 30, 13, c("glass", 6))

    # Folded white cotton bath towel draped neatly on upper-left rim (x=8..15, y=5..9)
    cv.outline_box(8, 5, 15, 9, c("white", 6), c("coolwhite", 2), sh=c("coolwhite", 4))
    # Floating cedar hinoki scoop cup on water (`x=27..31, y=9..12`)
    cv.ellipse_fill(29.0, 10.5, 2.2, 1.3, c("cedar", 5))
    cv.px(29, 10, c("teal", 5))

    # Delicate rising steam wisps above warm water
    for sx, sy, ci in ((17, 7, 6), (18, 5, 5), (17, 3, 6), (24, 8, 6), (25, 6, 5), (24, 4, 4), (31, 6, 6)):
        cv.px(sx, sy, c("white", ci) if ci >= 5 else c("coolwhite", 4))

    # --- Small Cedar Bath Step-Stool in Front-Right (x=33..45, y=21..30) ---
    cv.outline_box(33, 21, 45, 26, c("cedar", 5), c("wood", 0), hi=c("cedar", 6))
    cv.hline(34, 44, 23, c("wood", 2))  # slat seam
    cv.outline_box(34, 26, 37, 30, c("cedar", 3), c("wood", 0))
    cv.outline_box(41, 26, 44, 30, c("cedar", 2), c("wood", 0))

    return cv


# ---------------------------------------------------------------------------
# 12. sn-f18-in-sauna-stepped-bench (low_furniture, 4x2 = 64x32)
# ---------------------------------------------------------------------------
def build_sauna_stepped_bench() -> Canvas:
    cv = Canvas(4, 2)  # 64x32

    # Contact shadows under bench & hot stone stove
    cv.rect(4, 28, 62, 31, c("asphalt", 0))

    # --- 2-Tier Slatted Cedar Sauna Bench (x=3..46, y=3..29) ---
    # Dark shadowed recess underneath benches so slatted structure reads clearly
    cv.rect(5, 13, 45, 28, c("darkwood", 0))

    # Upper Tier Cedar Bench (x=3..46, y=3..14: 3 horizontal cedar slats)
    cv.outline_box(3, 3, 46, 14, c("wood", 1), c("wood", 0))
    for sy in (4, 7, 10):
        cv.rect(4, sy, 45, sy + 2, c("cedar", 5 if sy == 4 else 4))
        cv.hline(4, 45, sy, c("cedar", 6 if sy == 4 else 5))
    # Front vertical fascia skirt of upper tier (y=12..15)
    cv.outline_box(3, 12, 46, 15, c("cedar", 3), c("wood", 0), hi=c("cedar", 4))

    # Two neatly rolled white sauna towels + wooden headrest on upper bench (x=6..18, y=2..9)
    cv.outline_box(6, 3, 12, 8, c("white", 6), c("coolwhite", 2), sh=c("coolwhite", 4))
    cv.px(8, 5, c("coolwhite", 3))  # spiral towel end
    cv.outline_box(12, 4, 18, 9, c("white", 5), c("coolwhite", 1), hi=c("white", 6))
    cv.px(14, 6, c("coolwhite", 3))

    # Lower Step Cedar Bench projecting forward (x=5..46, y=15..24: 3 slats)
    cv.outline_box(5, 15, 46, 24, c("wood", 1), c("wood", 0))
    for sy in (16, 19, 21):
        cv.rect(6, sy, 45, sy + 2, c("cedar", 5 if sy == 16 else 4))
        cv.hline(6, 45, sy, c("cedar", 6 if sy == 16 else 5))
    # Front fascia rail + three stout cedar leg posts with open gaps between them
    cv.outline_box(5, 23, 46, 25, c("cedar", 3), c("wood", 0))
    for lx in (5, 24, 42):
        cv.outline_box(lx, 24, lx + 4, 29, c("cedar", 3), c("wood", 0), hi=c("cedar", 5))
    # Bright floor gap cutouts under lower bench
    for gx0, gx1 in ((9, 24), (28, 42)):
        cv.rect(gx0, 26, gx1, 29, c("asphalt", 0))

    # --- Iron-Caged Sauna Stove Basket of Glowing Hot Stones (x=48..61, y=7..29) ---
    # Cylindrical ribbed steel stove body (x=48..61, y=13..29)
    cv.outline_box(48, 13, 61, 29, c("steel", 2), c("kuro", 0), hi=c("steel", 4), sh=c("kuro", 1))
    for vx in (50, 54, 58):
        cv.vline(vx, 15, 28, c("kuro", 1))
        # Glowing orange heat slots visible through steel cage!
        cv.px(vx + 1, 20, c("orange", 4))
        cv.px(vx + 1, 24, c("red", 3))

    # Mound of dark volcanic McBan / peridotite stones on 3/4 top with glowing fissures (y=8..16)
    stones = [
        (51, 12, 2.5, 1.8, 3),
        (55, 11, 2.8, 2.0, 2),
        (58, 13, 2.2, 1.6, 1),
        (53, 14, 2.6, 1.6, 3),
        (57, 14, 2.4, 1.5, 2),
        (54, 10, 2.2, 1.5, 4),
    ]
    for scx, scy, srx, sry, si in stones:
        cv.ellipse_fill(scx, scy, srx, sry, c("stone", si))
    # Glowing orange-yellow ember crevices between hot stones
    for gx, gy, gc in ((52, 13, 5), (55, 13, 4), (54, 12, 5), (57, 12, 4), (50, 14, 3)):
        cv.px(gx, gy, c("yellow", 5) if gc == 5 else c("orange", 4))
    # Rising sauna steam wisps above hot stones
    for sx, sy in ((52, 7), (53, 5), (56, 6), (57, 4)):
        cv.px(sx, sy, c("white", 6) if sy > 5 else c("coolwhite", 5))

    return cv


# ---------------------------------------------------------------------------
# 13. sn-f18-in-frozen-specimen-vat (tall_furniture, 2x3 = 32x48)
# ---------------------------------------------------------------------------
def build_frozen_specimen_vat() -> Canvas:
    cv = Canvas(2, 3)  # 32x48

    # Contact shadow
    cv.rect(5, 44, 29, 47, c("asphalt", 0))

    # --- Heavy Brass & Gunmetal Cryo Base Pedestal (x=5..27, y=34..45) ---
    cv.outline_box(5, 40, 27, 45, c("steel", 2), c("kuro", 0), hi=c("steel", 4))
    cv.outline_box(6, 34, 26, 41, c("yellow", 3), c("kuro", 0), hi=c("yellow", 5), sh=c("orange", 2))
    # Round pressure gauge dial & cyan cryo status runes on front
    cv.ellipse_fill(15.5, 37.5, 2.4, 2.2, c("white", 6))
    cv.px(15, 37, c("red", 4))
    cv.px(9, 37, c("teal", 5))
    cv.px(22, 37, c("teal", 5))

    # --- Cylindrical Glass Cryo Tank (x=7..25, y=9..35) ---
    for y in range(9, 35):
        for x in range(7, 25):
            if x in (7, 24):
                col = c("teal", 0)
            elif x in (8, 9):
                col = c("glass", 5 if x == 9 else 3)
            elif x < 19:
                col = c("teal", 3 if (x + y) % 9 != 0 else 4)
            elif x < 22:
                col = c("teal", 2)
            else:
                col = c("teal", 1)
            cv.px(x, y, col)

    # Subtle frost crystals at bottom inside tank (y=31..34)
    cv.ellipse_fill(15.5, 33.0, 7.2, 1.5, c("glass", 5))
    cv.hline(10, 21, 33, c("coolwhite", 5))

    # --- Suspended Glowing Ancient Frost-Flora Specimen Inside (x=11..21, y=14..32) ---
    # Delicate roots & central stem
    cv.vline(15, 18, 31, c("foliage", 4))
    cv.vline(16, 19, 31, c("teal", 5))
    line_px(cv, 15, 25, 12, 22, c("foliage", 5))
    line_px(cv, 16, 26, 20, 23, c("foliage", 4))
    line_px(cv, 15, 29, 13, 32, c("teal", 4))
    line_px(cv, 16, 29, 19, 32, c("teal", 4))
    # Bioluminescent crystal frost-lotus crown (y=14..21)
    cv.ellipse_fill(15.5, 17.5, 3.8, 2.8, c("glass", 6))
    cv.ellipse_fill(15.5, 17.5, 2.2, 1.8, c("white", 6))
    cv.px(12, 17, c("pink", 5))
    cv.px(19, 17, c("pink", 5))
    cv.px(15, 14, c("white", 6))
    # Floating tiny cryo-bubbles
    for bx, by in ((11, 13), (20, 15), (12, 27), (21, 20)):
        cv.px(bx, by, c("white", 6))

    # Crisp vertical specular highlight strip down front-left glass curve!
    cv.vline(9, 11, 33, c("white", 6))
    cv.vline(10, 12, 26, c("glass", 6))

    # --- Domed 3/4 Brass Top Cap & Copper Cryo Pipe (x=6..26, y=2..11) ---
    cv.outline_box(6, 7, 26, 11, c("yellow", 3), c("kuro", 0), hi=c("yellow", 5), sh=c("orange", 2))
    # 3/4 Top elliptical brass dome
    cv.ellipse_fill(15.5, 6.5, 9.2, 2.8, c("kuro", 0))
    cv.ellipse_fill(15.5, 6.5, 8.2, 2.1, c("yellow", 4))
    cv.ellipse_fill(14.5, 6.0, 5.0, 1.2, c("yellow", 5))
    for rx in (8, 12, 16, 20, 23):
        cv.px(rx, 9, c("yellow", 5))
    # Brass finial valve + side copper coolant tube running down right side
    cv.outline_box(14, 2, 18, 5, c("orange", 4), c("kuro", 0), hi=c("yellow", 5))
    cv.vline(25, 9, 35, c("orange", 3))
    cv.vline(26, 9, 35, c("kuro", 0))

    return cv


# ---------------------------------------------------------------------------
# 14. sn-f18-in-celestial-frost-globe (tall_furniture, 2x3 = 32x48)
# ---------------------------------------------------------------------------
def build_celestial_frost_globe() -> Canvas:
    cv = Canvas(2, 3)  # 32x48

    # Contact shadow
    cv.ellipse_fill(16.0, 44.5, 10.5, 2.2, c("asphalt", 0))

    # --- Turned Darkwood & Brass Pedestal Tripod Base (x=6..26, y=31..45) ---
    # Splayed tripod feet with brass claw tips
    line_px(cv, 15, 38, 7, 44, c("darkwood", 4))
    line_px(cv, 15, 39, 7, 45, c("darkwood", 1))
    line_px(cv, 16, 38, 24, 44, c("darkwood", 3))
    line_px(cv, 16, 39, 24, 45, c("darkwood", 0))
    cv.rect(6, 43, 9, 45, c("yellow", 4))
    cv.rect(23, 43, 26, 45, c("yellow", 3))
    cv.rect(14, 43, 18, 46, c("yellow", 4))
    # Turned central column & brass collar
    cv.outline_box(13, 30, 19, 41, c("darkwood", 4), c("darkwood", 0), hi=c("cedar", 5))
    cv.hline(12, 20, 32, c("yellow", 5))
    cv.hline(12, 20, 38, c("yellow", 4))

    # --- Back Half of Brass Horizon Ring & Meridian Cradle ---
    ellipse_ring(cv, 15.5, 18.5, 12.5, 4.2, 10.8, 3.0, c("orange", 3))

    # --- Deep Navy Star Sphere (`navy` + `coolwhite`/`white` constellations) ---
    cx, cy, r = 15.5, 18.5, 9.2
    for y in range(int(cy - r - 1), int(cy + r + 2)):
        for x in range(int(cx - r - 1), int(cx + r + 2)):
            d = ((x - cx) / r) ** 2 + ((y - cy) / r) ** 2
            if d <= 1.0:
                if d > 0.84:
                    col = c("navy", 0)
                else:
                    lit = ((cx - 2.8 - x) ** 2 + (cy - 3.2 - y) ** 2) / (r * r)
                    if lit < 0.25:
                        col = c("blue", 3)
                    elif lit < 0.65:
                        col = c("navy", 3)
                    elif lit < 1.25:
                        col = c("navy", 2)
                    else:
                        col = c("navy", 1)
                cv.px(x, y, col)

    # Crisp northern frost constellations & Polaris star on globe
    line_px(cv, 11, 15, 15, 14, c("navy", 4))
    line_px(cv, 15, 14, 18, 17, c("navy", 4))
    line_px(cv, 18, 17, 16, 21, c("navy", 4))
    for sx, sy, sc in (
        (13, 13, c("white", 6)),     # Polaris bright star
        (11, 15, c("coolwhite", 5)),
        (15, 14, c("white", 6)),
        (18, 17, c("coolwhite", 5)),
        (16, 21, c("teal", 5)),
        (20, 14, c("coolwhite", 4)),
        (12, 20, c("coolwhite", 5)),
        (19, 22, c("teal", 4)),
    ):
        cv.px(sx, sy, sc)

    # --- Intersecting Brass Armillary Rings & Front Horizon Band ---
    # Tilted vertical meridian brass ring wrapping from pole to pole (`y=6..31`)
    ellipse_ring(cv, 15.5, 18.5, 10.8, 11.2, 9.4, 9.8, c("yellow", 4))
    # Bright specular highlights on upper-left brass arc
    for ax, ay in ((9, 10), (10, 9), (11, 8), (13, 7), (15, 7)):
        cv.px(ax, ay, c("yellow", 5))
    # Diagonal ecliptic brass band across front of sphere
    line_px(cv, 7, 21, 24, 15, c("yellow", 4))
    line_px(cv, 7, 22, 24, 16, c("orange", 3))
    # Foreground lower half of 3/4 horizontal brass horizon ring (`y=19..23`)
    for y in range(19, 24):
        for x in range(3, 29):
            d_out = ((x - 15.5) / 12.6) ** 2 + ((y - 18.5) / 4.2) ** 2
            d_in = ((x - 15.5) / 10.6) ** 2 + ((y - 18.5) / 2.9) ** 2
            if d_out <= 1.0 and d_in >= 1.0:
                cv.px(x, y, c("yellow", 5 if x < 17 else 3))

    # North-pole brass finial spire at top (`x=14..17, y=3..7`)
    cv.vline(15, 3, 7, c("yellow", 5))
    cv.vline(16, 4, 7, c("orange", 3))
    cv.px(15, 3, c("white", 6))

    return cv


# ---------------------------------------------------------------------------
# 15. sn-f18-in-rune-tablet-bookcase (tall_furniture, 4x3 = 64x48)
# ---------------------------------------------------------------------------
def build_rune_tablet_bookcase() -> Canvas:
    cv = Canvas(4, 3)  # 64x48

    # Contact shadow
    cv.rect(4, 44, 62, 47, c("asphalt", 0))

    # --- Heavy Darkwood Sanctum Bookcase Carcass & 3/4 Top Cornice (x=3..61, y=3..45) ---
    # 3/4 Top darkwood ledge (y=3..10)
    cv.outline_box(3, 3, 61, 10, c("darkwood", 4), c("darkwood", 0), hi=c("darkwood", 5))
    cv.outline_box(3, 8, 61, 11, c("darkwood", 3), c("darkwood", 0), hi=c("cedar", 4))
    # Gold/brass Nordic rune studs along cornice fascia
    for gx in range(8, 58, 8):
        cv.px(gx, 9, c("yellow", 4))

    # Props resting on 3/4 top ledge (y=0..8):
    # Left: carved ancient rune tablet fragment (x=10..17, y=1..8)
    cv.outline_box(10, 1, 17, 8, c("stone", 4), c("stone", 0), hi=c("stone", 5))
    cv.vline(13, 3, 7, c("teal", 5))
    cv.px(12, 4, c("glass", 6))
    # Right: stacked leather tome + glowing frost orb on brass stand (x=42..55, y=1..8)
    cv.outline_box(41, 5, 50, 8, c("red", 3), c("darkwood", 0), hi=c("cream", 5))
    cv.ellipse_fill(53.0, 4.0, 2.4, 2.4, c("teal", 4))
    cv.px(52, 3, c("white", 6))
    cv.hline(51, 56, 7, c("yellow", 4))

    # Outer frame & central vertical pilaster (`x=3..61, y=11..45`)
    cv.outline_box(4, 11, 60, 45, c("darkwood", 3), c("darkwood", 0))
    for px0 in (4, 30, 56):
        cv.rect(px0, 11, px0 + 4, 44, c("darkwood", 4))
        cv.vline(px0, 11, 44, c("darkwood", 5))
        cv.vline(px0 + 3, 11, 44, c("darkwood", 1))

    # Three deep shelf bays on Left (`x=8..30`) and Right (`x=34..56`)
    shelf_tiers = ((11, 21), (23, 33), (35, 43))
    for y0, y1 in shelf_tiers:
        cv.rect(8, y0, 30, y1, c("darkwood", 0))
        cv.rect(34, y0, 56, y1, c("darkwood", 0))
        # Shelf plank immediately below tier
        cv.outline_box(5, y1, 59, y1 + 2, c("darkwood", 4), c("darkwood", 0), hi=c("cedar", 4))

    # --- Tier 1 (`y=12..21`): Carved Stone Rune Tablets & Thick Leather Grimoires ---
    # Left Bay: Two upright carved granite rune tablets + crimson tomes
    for tx in (9, 16):
        cv.outline_box(tx, 12, tx + 6, 21, c("stone", 3), c("stone", 0), hi=c("stone", 5))
        cv.vline(tx + 2, 14, 19, c("teal", 4))
        cv.px(tx + 3, 15, c("glass", 6))
        cv.px(tx + 2, 17, c("glass", 6))
    for bx, col_r in ((23, "red"), (26, "cha")):
        cv.outline_box(bx, 13, bx + 3, 21, c(col_r, 3), c("darkwood", 0), hi=c(col_r, 4))
        cv.hline(bx, bx + 3, 15, c("yellow", 4))

    # Right Bay Tier 1: Leather grimoires (`red`, `cha`, `navy`) + wide rune tablet
    books_r1 = ((35, 3, "cha", 4), (38, 3, "red", 3), (41, 4, "navy", 3), (45, 3, "cha", 5))
    for bx, bw, br, bi in books_r1:
        cv.outline_box(bx, 12 + (bx % 2), bx + bw, 21, c(br, bi), c("darkwood", 0))
        cv.hline(bx + 1, bx + bw - 1, 15, c("yellow", 4))
    cv.outline_box(49, 12, 55, 21, c("stone", 4), c("stone", 0), hi=c("stone", 5))
    cv.vline(52, 14, 19, c("teal", 5))
    cv.px(51, 15, c("white", 6))

    # --- Tier 2 (`y=24..33`): Heavy Stone Slabs & Aged Tomes ---
    # Left Bay Tier 2: Leather tomes + leaning stone tablet
    for bx, bw, br, bi in ((9, 3, "red", 4), (12, 4, "cha", 3), (16, 3, "maple", 4), (19, 3, "cha", 5)):
        cv.outline_box(bx, 24, bx + bw, 33, c(br, bi), c("darkwood", 0))
        cv.px(bx + 1, 27, c("yellow", 5))
    cv.outline_box(23, 24, 29, 33, c("stone", 3), c("stone", 0), hi=c("stone", 5))
    cv.px(25, 26, c("teal", 5))
    cv.px(26, 28, c("glass", 6))
    cv.px(25, 30, c("teal", 4))

    # Right Bay Tier 2: Twin rune stone slabs + crimson folio
    for tx in (35, 42):
        cv.outline_box(tx, 24, tx + 6, 33, c("stone", 3), c("stone", 0), hi=c("stone", 4))
        cv.vline(tx + 3, 26, 31, c("teal", 4))
        cv.px(tx + 2, 27, c("glass", 6))
    for bx, br in ((49, "red"), (52, "cha")):
        cv.outline_box(bx, 25, bx + 3, 33, c(br, 3), c("darkwood", 0))
        cv.hline(bx, bx + 3, 28, c("yellow", 4))

    # --- Tier 3 (`y=36..43`): Stacked Horizontal Tablets, Parchment Scrolls & Lockbox ---
    # Left Bay: Stacked horizontal stone slabs + scroll ends
    cv.outline_box(9, 39, 20, 43, c("stone", 3), c("stone", 0), hi=c("stone", 5))
    cv.outline_box(10, 36, 19, 39, c("stone", 4), c("stone", 0), hi=c("stone", 5))
    for sx in (22, 25, 28):
        cv.ellipse_fill(sx, 40.5, 1.3, 1.3, c("cream", 5))
        cv.ellipse_fill(sx, 37.5, 1.3, 1.3, c("cream", 6))
    # Right Bay: Horizontal bound folio stack + small brass-locked reliquary
    cv.outline_box(35, 39, 45, 43, c("cha", 3), c("darkwood", 0), hi=c("cream", 5))
    cv.outline_box(36, 36, 44, 39, c("red", 3), c("darkwood", 0), hi=c("cream", 6))
    cv.outline_box(47, 37, 55, 43, c("steel", 3), c("kuro", 0), hi=c("steel", 5))
    cv.px(51, 40, c("yellow", 5))

    return cv


# ---------------------------------------------------------------------------
# 16. sn-f18-in-ironbound-strongbox (container, 2x2 = 32x32)
# ---------------------------------------------------------------------------
def build_ironbound_strongbox() -> Canvas:
    cv = Canvas(2, 2)  # 32x32

    # Contact shadow
    cv.rect(4, 27, 30, 30, c("asphalt", 0))
    cv.rect(28, 24, 30, 28, c("asphalt", 0))

    # --- Heavy Steel-Ribbed Vault Box Body (Front Face: x=3..29, y=15..28) ---
    cv.outline_box(3, 15, 29, 28, c("steel", 2), c("kuro", 0), sh=c("kuro", 1))
    # Dark gunmetal recessed panels & thick vertical steel ribs
    cv.rect(5, 16, 27, 26, c("kuro", 2))
    for rx in (4, 10, 20, 26):
        cv.rect(rx, 15, rx + 2, 28, c("steel", 3 if rx < 20 else 2))
        cv.vline(rx, 15, 28, c("steel", 4 if rx < 20 else 3))
        cv.px(rx, 17, c("steel", 6))
        cv.px(rx, 25, c("steel", 5))

    # Iron side carry handles (`x=1..3` and `x=29..31`, `y=17..22`)
    cv.outline_box(1, 17, 3, 22, c("steel", 3), c("kuro", 0))
    cv.outline_box(29, 17, 31, 22, c("steel", 2), c("kuro", 0))

    # --- 3/4 Beveled Heavy Steel Vault Lid (x=3..29, y=5..16) ---
    cv.outline_box(3, 5, 29, 16, c("steel", 3), c("kuro", 0), hi=c("steel", 5), sh=c("kuro", 1))
    # Recessed top lid panels between raised riveted ribs
    cv.rect(6, 7, 10, 14, c("steel", 2))
    cv.rect(12, 7, 20, 14, c("steel", 3))
    cv.rect(22, 7, 26, 14, c("steel", 2))
    # Raised steel vault ribs running front-to-back across 3/4 lid (`x=4, 10, 20, 26`)
    for rx in (4, 10, 20, 26):
        cv.rect(rx, 5, rx + 2, 16, c("steel", 4))
        cv.vline(rx, 6, 15, c("steel", 6 if rx < 20 else 5))
        cv.px(rx + 1, 7, c("yellow", 4))
        cv.px(rx + 1, 13, c("yellow", 4))
    # Brass corner bumper plates on lid
    cv.rect(3, 5, 6, 8, c("yellow", 4))
    cv.px(4, 6, c("yellow", 5))
    cv.rect(26, 5, 29, 8, c("yellow", 3))
    cv.rect(3, 13, 6, 16, c("yellow", 4))
    cv.rect(26, 13, 29, 16, c("yellow", 3))

    # --- Ornate Dwarven Golden Rune-Lock Escutcheon on Front Center (x=12..20, y=13..24) ---
    cv.outline_box(12, 13, 20, 24, c("yellow", 4), c("kuro", 0), hi=c("yellow", 5), sh=c("orange", 3))
    # Glowing cyan rune keyhole in center of golden lockplate
    cv.rect(15, 16, 17, 21, c("kuro", 0))
    cv.px(15, 17, c("teal", 5))
    cv.px(16, 17, c("glass", 6))
    cv.px(15, 19, c("teal", 4))
    # Corner gold rivets on lockplate
    cv.px(13, 14, c("white", 6))
    cv.px(18, 14, c("yellow", 5))

    return cv


# ---------------------------------------------------------------------------
# 17. sn-f18-in-wall-dried-herbs (wall_mounted, 2x2 = 32x32, hang=True)
# ---------------------------------------------------------------------------
def build_wall_dried_herbs() -> Canvas:
    cv = Canvas(2, 2)  # 32x32

    # --- Hewn Timber Wall Beam Across Top with 3/4 Top Plane (x=1..31, y=2..9) ---
    # Wall cast shadow directly beneath beam
    cv.hline(2, 31, 9, c("kuro", 0))
    # 3/4 Top plane of wooden wall beam (y=2..5) + front face (y=5..9)
    cv.outline_box(1, 2, 31, 6, c("cedar", 5), c("wood", 0), hi=c("cedar", 6))
    cv.outline_box(1, 5, 31, 9, c("wood", 3), c("wood", 0), hi=c("wood", 4))
    # Iron wall-mounting straps & four wrought-iron hooks (`x=5, 12, 19, 26`)
    for bx in (3, 28):
        cv.rect(bx, 2, bx + 2, 9, c("steel", 3))
        cv.px(bx, 6, c("steel", 5))
    for hx in (5, 12, 19, 26):
        cv.vline(hx, 7, 11, c("kuro", 1))
        cv.px(hx + 1, 9, c("steel", 4))

    # 1) Left Bundle: Inverted Dried Mountain Sage & Frost-Herb (`foliage`, x=2..9, y=10..27)
    cv.vline(8, 12, 26, c("kuro", 0))  # wall shadow on right
    cv.rect(4, 10, 7, 13, c("foliage", 3))
    cv.hline(4, 7, 12, c("straw", 5))  # twine tie
    for y in range(13, 26):
        w = 3 if y < 22 else 2
        for x in range(5 - w + 1, 5 + w):
            col = c("foliage", 5 if (x + y) % 3 == 0 and x <= 5 else (4 if x <= 5 else 2))
            cv.px(x, y, col)
    cv.px(4, 26, c("foliage", 4))
    cv.px(6, 26, c("foliage", 2))

    # 2) Center-Left Bundle: Dried Alpine Lavender (`pink` + `foliage` stems, x=10..16, y=10..28)
    cv.vline(15, 13, 27, c("kuro", 0))  # wall shadow
    cv.rect(11, 10, 14, 14, c("foliage", 3))
    cv.hline(11, 14, 12, c("straw", 5))
    for y in range(14, 27):
        for x in range(10, 15):
            if y > 24 and x in (10, 14):
                continue
            if (x + y) % 2 == 0:
                col = c("pink", 5 if x < 13 else 3)
            else:
                col = c("pink", 4 if x < 13 else 2)
            cv.px(x, y, col)
    cv.px(12, 27, c("pink", 4))

    # 3) Center-Right: Braided String of Plump White Garlic Bulbs (`white`/`cream`, x=17..22, y=10..28)
    cv.vline(22, 13, 28, c("kuro", 0))  # wall shadow
    cv.vline(19, 10, 26, c("straw", 4))
    for gy, gx in ((14, 18), (17, 20), (20, 18), (23, 20), (26, 19)):
        cv.ellipse_fill(gx + 0.3, gy + 0.3, 1.7, 1.5, c("cream", 4))
        cv.px(gx, gy, c("white", 6))
        cv.px(gx + 1, gy, c("white", 5))
        cv.px(gx, gy + 1, c("cream", 3))

    # 4) Right: Linked Cured Hunter's Smoked Sausages (`red`/`brick`, x=24..30, y=10..29)
    cv.vline(29, 13, 28, c("kuro", 0))  # wall shadow
    cv.px(26, 10, c("straw", 5))
    # Two plump curved sausage links hanging vertically
    for sy0, sy1 in ((11, 19), (20, 28)):
        cv.outline_box(25, sy0, 29, sy1, c("red", 3), c("red", 0), hi=c("red", 4))
        cv.vline(26, sy0 + 1, sy1 - 1, c("red", 4))
        cv.px(26, sy0 + 3, c("kinari", 4))  # cured fat fleck
        cv.px(27, sy0 + 5, c("kinari", 3))
    cv.hline(26, 28, 19, c("straw", 5))  # butcher twine link knot

    return cv


# ---------------------------------------------------------------------------
# 18. sn-f18-in-wall-storm-lantern (wall_mounted, 1x2 = 16x32, hang=True)
# ---------------------------------------------------------------------------
def build_wall_storm_lantern() -> Canvas:
    cv = Canvas(1, 2)  # 16x32

    # Crisp wall cast shadow behind bracket & lower-right of lantern (no floor shadow)
    cv.vline(11, 4, 11, c("kuro", 0))
    cv.rect(11, 14, 14, 28, c("kuro", 0))

    # --- Wrought-Iron Wall Backplate & Swan-Neck Bracket (x=4..11, y=2..11) ---
    cv.outline_box(5, 2, 11, 10, c("kuro", 2), c("kuro", 0), hi=c("steel", 4))
    cv.px(6, 3, c("steel", 5))
    cv.px(9, 3, c("steel", 5))
    # Curved iron arm & brass suspension ring
    cv.hline(6, 10, 5, c("steel", 4))
    cv.px(7, 6, c("kuro", 2))
    cv.px(7, 7, c("yellow", 5))
    cv.px(8, 7, c("yellow", 4))

    # --- 3/4 Domed Brass Chimney Hood (x=4..12, y=8..14) ---
    cv.outline_box(6, 8, 10, 11, c("yellow", 4), c("kuro", 0), hi=c("yellow", 5))
    cv.outline_box(4, 10, 12, 14, c("yellow", 4), c("kuro", 0), hi=c("yellow", 5), sh=c("orange", 3))
    # Tiny vent dots along chimney collar
    cv.px(6, 12, c("kuro", 1))
    cv.px(9, 12, c("kuro", 1))

    # --- Glowing Storm Glass Globe & Protective Brass Guard Wires (x=3..13, y=14..24) ---
    # Side curved brass frame struts (`x=3..4` and `x=11..12`)
    cv.vline(3, 14, 24, c("yellow", 4))
    cv.vline(4, 14, 24, c("orange", 3))
    cv.vline(11, 14, 24, c("orange", 3))
    cv.vline(12, 14, 24, c("kuro", 0))

    # Warm amber/yellow glowing glass chamber (`x=5..11, y=14..24`)
    for y in range(14, 24):
        for x in range(5, 11):
            d = abs(x - 7.5) + abs(y - 19.0) * 0.65
            if d < 1.5:
                col = c("white", 6)
            elif d < 2.8:
                col = c("yellow", 5)
            elif d < 4.2:
                col = c("orange", 5)
            else:
                col = c("orange", 4)
            cv.px(x, y, col)
    # Protective horizontal brass guard wire across mid-globe + crisp glass glint
    cv.hline(4, 12, 19, c("yellow", 4))
    cv.px(5, 15, c("white", 6))

    # --- 3/4 Round Brass Oil Fount Reservoir at Bottom (x=4..12, y=23..29) ---
    cv.outline_box(4, 23, 12, 28, c("yellow", 3), c("kuro", 0), hi=c("yellow", 5), sh=c("orange", 2))
    cv.hline(5, 11, 28, c("kuro", 0))
    cv.px(12, 24, c("yellow", 5))  # brass wick-adjuster thumbwheel

    return cv


def main() -> None:
    items = [
        {
            "id": "sn-f18-in-rune-enchant-altar",
            "name": "빙결 룬 마법부여 제단",
            "type": "tall_furniture",
            "w": 4,
            "h": 3,
            "tags": ["snow-north", "indoor", "sanctum", "altar", "rune", "frost"],
            "description": "청록빛 빙결 마법진 룬이 상감되고 공중에 마도서가 떠오른 검은 화강암 마법부여 제단",
            "canvas": build_rune_enchant_altar(),
        },
        {
            "id": "sn-f18-in-ice-crystal-pedestal",
            "name": "만년빙 마력 수정 좌대",
            "type": "tall_furniture",
            "w": 2,
            "h": 3,
            "tags": ["snow-north", "indoor", "sanctum", "pedestal", "crystal", "ice"],
            "description": "세로 홈을 판 석재 기둥 좌대 위에 다면체 청백색 만년빙 마력 수정이 솟아오른 성소 기물",
            "canvas": build_ice_crystal_pedestal(),
        },
        {
            "id": "sn-f18-in-dwarven-bellows-forge",
            "name": "드워프 쌍풀무 용광로",
            "type": "tall_furniture",
            "w": 4,
            "h": 3,
            "tags": ["snow-north", "indoor", "forge", "dwarven", "furnace", "bellows"],
            "description": "이글거리는 석탄 화덕과 2단 가죽 쌍풀무가 연결된 중후한 석재·강철 드워프 용광로",
            "canvas": build_dwarven_bellows_forge(),
        },
        {
            "id": "sn-f18-in-quench-oil-trough",
            "name": "담금질 냉각 수조와 집게",
            "type": "low_furniture",
            "w": 3,
            "h": 2,
            "tags": ["snow-north", "indoor", "forge", "trough", "quench", "smithing"],
            "description": "김이 피어오르는 청록 냉각수 속에 달궈진 검신과 대장간 집게가 걸친 리벳 강철 수조",
            "canvas": build_quench_oil_trough(),
        },
        {
            "id": "sn-f18-in-mithril-anvil-block",
            "name": "미스릴 룬 대모루",
            "type": "low_furniture",
            "w": 2,
            "h": 2,
            "tags": ["snow-north", "indoor", "forge", "anvil", "mithril", "dwarven"],
            "description": "쇠테를 두른 참나무 통나무 받침에 고정된 은청색 미스릴 룬 대모루와 단조 망치",
            "canvas": build_mithril_anvil_block(),
        },
        {
            "id": "sn-f18-in-pedal-grindstone",
            "name": "발판 회전 숫돌 연마기",
            "type": "low_furniture",
            "w": 2,
            "h": 2,
            "tags": ["snow-north", "indoor", "forge", "grindstone", "workshop", "tool"],
            "description": "원목 프레임과 물받이 철판, 발판 페달이 달린 원형 사암 회전 숫돌 연마기",
            "canvas": build_pedal_grindstone(),
        },
        {
            "id": "sn-f18-in-frost-apothecary-shelf",
            "name": "설원 약초·빙결정 진열장",
            "type": "tall_furniture",
            "w": 3,
            "h": 3,
            "tags": ["snow-north", "indoor", "apothecary", "shelf", "potions", "herbs"],
            "description": "푸른 마나 포션·말린 설연화 유리병·약절구·약재 서랍이 알차게 들어찬 소나무 진열장",
            "canvas": build_frost_apothecary_shelf(),
        },
        {
            "id": "sn-f18-in-expedition-map-table",
            "name": "북극해 탐사 해도 작전탁",
            "type": "low_furniture",
            "w": 4,
            "h": 3,
            "tags": ["snow-north", "indoor", "cabin", "table", "map", "expedition"],
            "description": "빙하 해도가 펼쳐지고 단검·황동 나침반·오일 램프가 놓인 참나무 북극 탐사 작전탁",
            "canvas": build_expedition_map_table(),
        },
        {
            "id": "sn-f18-in-ski-snowshoe-rack",
            "name": "설피·나무스키 장비 거치대",
            "type": "tall_furniture",
            "w": 3,
            "h": 3,
            "tags": ["snow-north", "indoor", "cabin", "ski", "snowshoe", "rack"],
            "description": "물푸레나무 스키와 폴대, 생가죽으로 엮은 설피 한 쌍이 정돈된 산장 목재 거치대",
            "canvas": build_ski_snowshoe_rack(),
        },
        {
            "id": "sn-f18-in-castiron-potbelly-stove",
            "name": "주철 연통 난로와 주전자",
            "type": "tall_furniture",
            "w": 2,
            "h": 3,
            "tags": ["snow-north", "indoor", "cabin", "stove", "heater", "kettle"],
            "description": "불꽃이 비치는 주철 화구와 수직 연통, 김을 뿜는 구리 주전자가 놓인 배불뚝이 난로",
            "canvas": build_castiron_potbelly_stove(),
        },
        {
            "id": "sn-f18-in-cedar-sauna-tub",
            "name": "편백나무 온수 목욕통",
            "type": "low_furniture",
            "w": 3,
            "h": 2,
            "tags": ["snow-north", "indoor", "sauna", "tub", "cedar", "bath"],
            "description": "구리 테를 두른 타원형 편백나무 통에 김이 피어오르는 청록색 온천수가 담긴 목욕통",
            "canvas": build_cedar_sauna_tub(),
        },
        {
            "id": "sn-f18-in-sauna-stepped-bench",
            "name": "사우나 2단 편백 벤치와 맥반석",
            "type": "low_furniture",
            "w": 4,
            "h": 2,
            "tags": ["snow-north", "indoor", "sauna", "bench", "cedar", "stones"],
            "description": "따뜻한 2단 편백나무 슬랫 벤치와 달궈진 맥반석 화덕 바구니가 나란히 놓인 사우나 설비",
            "canvas": build_sauna_stepped_bench(),
        },
        {
            "id": "sn-f18-in-frozen-specimen-vat",
            "name": "고대 빙결 표본 유리 수조",
            "type": "tall_furniture",
            "w": 2,
            "h": 3,
            "tags": ["snow-north", "indoor", "sanctum", "specimen", "vat", "glass"],
            "description": "황동 캡과 계기판이 달린 원통 유리 수조 속에 발광하는 고대 빙결 식물이 보존된 장치",
            "canvas": build_frozen_specimen_vat(),
        },
        {
            "id": "sn-f18-in-celestial-frost-globe",
            "name": "북방 성좌 천구의",
            "type": "tall_furniture",
            "w": 2,
            "h": 3,
            "tags": ["snow-north", "indoor", "sanctum", "globe", "celestial", "brass"],
            "description": "짙은 남색 북방 별자리 구체를 교차하는 황동 혼천의 고리가 감싼 천문 성좌 천구의",
            "canvas": build_celestial_frost_globe(),
        },
        {
            "id": "sn-f18-in-rune-tablet-bookcase",
            "name": "고대 룬 석판 서가",
            "type": "tall_furniture",
            "w": 4,
            "h": 3,
            "tags": ["snow-north", "indoor", "sanctum", "bookcase", "tablet", "tomes"],
            "description": "조각된 고대 룬 석판들과 가죽 장정 마도서·두루마리가 빼곡한 짙은 원목 성소 서가",
            "canvas": build_rune_tablet_bookcase(),
        },
        {
            "id": "sn-f18-in-ironbound-strongbox",
            "name": "드워프 자물쇠 금고 궤짝",
            "type": "container",
            "w": 2,
            "h": 2,
            "tags": ["snow-north", "indoor", "forge", "strongbox", "chest", "dwarven"],
            "description": "두꺼운 강철 리브와 황금 룬 자물쇠로 단단히 봉인된 드워프 금고 궤짝",
            "canvas": build_ironbound_strongbox(),
        },
        {
            "id": "sn-f18-in-wall-dried-herbs",
            "name": "벽걸이 말린 약초·마늘 다발",
            "type": "wall_mounted",
            "w": 2,
            "h": 2,
            "hang": True,
            "tags": ["snow-north", "indoor", "cabin", "wall", "herbs", "sausage"],
            "description": "원목 들보에 말린 설원 약초·라벤더·통마늘 타래·훈제 소시지가 나란히 걸린 벽걸이",
            "canvas": build_wall_dried_herbs(),
        },
        {
            "id": "sn-f18-in-wall-storm-lantern",
            "name": "벽걸이 황동 방풍 램프",
            "type": "wall_mounted",
            "w": 1,
            "h": 2,
            "hang": True,
            "tags": ["snow-north", "indoor", "cabin", "wall", "lantern", "light"],
            "description": "단철 벽걸이 브래킷에 매달려 따뜻한 호박빛 불꽃을 밝히는 황동 방풍 오일 램프",
            "canvas": build_wall_storm_lantern(),
        },
    ]

    verify_and_publish("a13", "snow-north", items)


if __name__ == "__main__":
    main()
