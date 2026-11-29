#!/usr/bin/env python3
"""Deterministic Beodeul-standard 3/4 Hogsmeade outdoor building generators (6 pieces)."""

from __future__ import annotations

from common import (
    Canvas,
    c,
    draw_chimney,
    draw_eaves_snow_garland,
    draw_lantern,
    draw_mullioned_window,
    draw_plaster_wall,
    draw_projecting_gable_34,
    draw_slate_roof,
    draw_snow_drift_patch,
    draw_stone_wall,
    h2d,
)


def _draw_timber_frame_panel(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    beam_ramp: str = "darkwood",
    brace: str = "both",
) -> None:
    """Draw heavy half-timber posts, rails, and diagonal braces inside [x0..x1, y0..y1]."""
    cv.rect(x0, y0, x0 + 1, y1, c(beam_ramp, 1))
    cv.rect(x1 - 1, y0, x1, y1, c(beam_ramp, 1))
    cv.hline(x0, x1, y0, c(beam_ramp, 2))
    cv.hline(x0, x1, y1, c(beam_ramp, 1))
    # Subtle wood highlight on left edge of post
    cv.vline(x0 + 1, y0 + 1, y1 - 1, c(beam_ramp, 3))
    cv.vline(x1 - 1, y0 + 1, y1 - 1, c(beam_ramp, 2))
    if brace in ("left", "both"):
        cv.line(x0 + 2, y0 + 1, x0 + (x1 - x0) // 2, y1 - 1, c(beam_ramp, 2))
        cv.line(x0 + 3, y0 + 1, x0 + (x1 - x0) // 2 + 1, y1 - 1, c(beam_ramp, 1))
    if brace in ("right", "both"):
        cv.line(x1 - 2, y0 + 1, x1 - (x1 - x0) // 2, y1 - 1, c(beam_ramp, 2))
        cv.line(x1 - 3, y0 + 1, x1 - (x1 - x0) // 2 - 1, y1 - 1, c(beam_ramp, 1))


def _draw_sweet_bay_window(cv: Canvas, x0: int, y0: int, w: int, h: int) -> None:
    """Warm amber-lit Honeydukes bay window stocked with muted apothecary sweet jars."""
    x1 = x0 + w - 1
    y1 = y0 + h - 1
    # Sage timber surround
    cv.rect(x0 - 1, y0 - 1, x1 + 1, y1 + 1, c("midori", 1))
    cv.rect(x0, y0, x1, y1, c("ink", 0))
    # Warm golden interior
    for y in range(y0 + 1, y1):
        for x in range(x0 + 1, x1):
            cv.set(x, y, c("yellow", 4 if y < (y0 + y1) // 2 else 3))
            if (x + y) % 5 == 0:
                cv.set(x, y, c("yellow", 5))
    # Horizontal shelf inside window
    mid_y = y0 + h // 2
    cv.hline(x0 + 1, x1 - 1, mid_y, c("wood", 2))

    # Apothecary jars on top and bottom shelves (calm ruby, amber, moss, cream)
    jar_ramps = ["brick", "orange", "moss", "pink", "cha"]
    for shelf_y in (mid_y - 1, y1 - 1):
        jx = x0 + 2
        idx_j = 0
        while jx + 2 <= x1 - 1:
            jr = jar_ramps[(idx_j + (1 if shelf_y == y1 - 1 else 0)) % len(jar_ramps)]
            # Glass jar body (3x4) + pale cork/glass lid
            cv.rect(jx, shelf_y - 3, jx + 2, shelf_y, c(jr, 4))
            cv.vline(jx + 2, shelf_y - 3, shelf_y, c(jr, 2))
            cv.set(jx, shelf_y - 3, c("white", 6))  # specular highlight on jar
            cv.hline(jx, jx + 2, shelf_y - 4, c("coolwhite", 4))
            jx += 4
            idx_j += 1

    # Vertical mullions (3-bay division)
    m1 = x0 + w // 3
    m2 = x0 + (2 * w) // 3
    cv.vline(m1, y0 + 1, y1 - 1, c("midori", 1))
    cv.vline(m2, y0 + 1, y1 - 1, c("midori", 1))

    # Dusty-terracotta & sage stallriser panel below bay window
    cv.hline(x0 - 1, x1 + 1, y1 + 1, c("stone", 5))  # sill
    cv.rect(x0 - 1, y1 + 2, x1 + 1, y1 + 7, c("midori", 1))
    cv.rect(x0 + 1, y1 + 3, x1 - 1, y1 + 6, c("brick", 4))
    cv.hline(x0 + 1, x1 - 1, y1 + 3, c("brick", 5))
    cv.hline(x0 + 1, x1 - 1, y1 + 6, c("brick", 2))


def build_honeydukes() -> None:
    """
    1. wz-v2-bld-honeydukes.png (96x96, 6x6 tiles, door dx=2, door_w=2 -> x=32..63, y=80..95)
    3/4 Scottish snow-draped gable sweetshop with sage-slate roof, central 3/4 dormer,
    cream plaster & muted sage/terracotta woodwork, amber-lit sweet jar windows, double door.
    """
    cv = Canvas(96, 96)

    # Deep 3/4 pitched weathered sage-slate roof (y=8..44, ~39% height)
    draw_slate_roof(
        cv,
        x_top_l=9,
        x_top_r=86,
        y_top=8,
        x_bot_l=2,
        x_bot_r=93,
        y_bot=44,
        ramp="midori",
        accent_ramp="kawara",
        seed=101,
        course_h=4,
        tile_w=4,
    )
    # Snow ridge crest + brick chimney rising out of upper-left roof slope (Beodeul 3/4 style!)
    draw_eaves_snow_garland(cv, 10, 85, 9, seed=15, top_outline=True)
    draw_chimney(cv, 16, 4, 9, 15, ramp="brick", snow_cap=True)

    # Organic snow patches on roof courses
    draw_snow_drift_patch(cv, cx=21, y_base=27, half_w=9, thickness=3, seed=11)
    draw_snow_drift_patch(cv, cx=24, y_base=36, half_w=8, thickness=3, seed=12)
    draw_snow_drift_patch(cv, cx=74, y_base=25, half_w=9, thickness=3, seed=13)
    draw_snow_drift_patch(cv, cx=72, y_base=36, half_w=10, thickness=3, seed=14)

    # Central 3/4 projecting gable dormer (vertical ridge x=48, y=11..19, front peak y=19..43)
    draw_projecting_gable_34(
        cv,
        cx=48,
        y_ridge_join=11,
        y_peak=19,
        y_eaves=43,
        half_w=16,
        roof_ramp="midori",
        wall_ramp="cream",
        trim_ramp="brick",
        snow=True,
        seed=105,
    )
    # Gable attic mullioned window
    draw_mullioned_window(cv, 42, 27, 13, 11, frame_ramp="midori", warm=True, sill_snow=True)
    # Dusty-rose/terracotta carved sill apron under dormer window
    cv.rect(40, 40, 56, 42, c("brick", 4))
    cv.hline(40, 56, 40, c("brick", 5))

    # Continuous snow garland along main eaves (left & right of gable)
    draw_eaves_snow_garland(cv, 3, 31, 43, seed=18)
    draw_eaves_snow_garland(cv, 65, 92, 43, seed=19)

    # Main 2-story wall body (x=4..91, y=45..94) + stone plinth (y=93..95)
    draw_plaster_wall(cv, 4, 45, 91, 93, ramp="cream", seed=110)
    # Eaves drop shadow on plaster
    cv.hline(5, 90, 45, c("ink", 1))
    cv.hline(5, 90, 46, c("cream", 1))

    # Upper floor muted-sage & oak half-timber framing (y=45..62)
    _draw_timber_frame_panel(cv, 4, 45, 29, 62, beam_ramp="midori", brace="both")
    _draw_timber_frame_panel(cv, 66, 45, 91, 62, beam_ramp="midori", brace="both")
    cv.rect(29, 45, 30, 62, c("darkwood", 1))
    cv.rect(65, 45, 66, 62, c("darkwood", 1))
    # Small cozy upper windows in side bays
    draw_mullioned_window(cv, 13, 49, 8, 9, frame_ramp="darkwood", warm=True, sill_snow=False)
    draw_mullioned_window(cv, 75, 49, 8, 9, frame_ramp="darkwood", warm=True, sill_snow=False)

    # Central carved wooden Honeydukes fascia sign (x=33..62, y=48..59)
    cv.rect(33, 48, 62, 59, c("darkwood", 0))
    cv.frame(34, 49, 61, 58, c("cha", 5))
    cv.rect(35, 50, 60, 57, c("aka", 2))
    # Honey jar / wrapped sweet emblem in muted warm tones (no neon!)
    cv.rect(45, 51, 50, 56, c("yellow", 4))
    cv.frame(45, 51, 50, 56, c("cha", 4))
    cv.hline(46, 49, 51, c("cream", 6))  # jar lid
    # Wrapped bonbon motifs left & right
    for sx in (38, 54):
        cv.rect(sx + 1, 53, sx + 3, 55, c("pink", 4))
        cv.set(sx, 52, c("cream", 5))
        cv.set(sx, 56, c("cream", 5))
        cv.set(sx + 4, 52, c("cream", 5))
        cv.set(sx + 4, 56, c("cream", 5))

    # Overhanging scalloped sage-and-terracotta shopfront cornice/awning (y=63..68)
    cv.hline(3, 92, 62, c("darkwood", 1))
    cv.hline(3, 92, 63, c("white", 5))  # light snow dusting on pentice top
    for x in range(3, 93):
        stripe = ((x - 3) // 4) % 2
        ramp_s = "midori" if stripe == 0 else "cream"
        idx_top = 4 if stripe == 0 else 5
        idx_mid = 3 if stripe == 0 else 4
        idx_bot = 2 if stripe == 0 else 2
        cv.set(x, 64, c(ramp_s, idx_top))
        cv.set(x, 65, c(ramp_s, idx_mid))
        cv.set(x, 66, c(ramp_s, idx_mid))
        cv.set(x, 67, c("brick" if stripe == 1 else "midori", idx_bot))
        if (x % 4) in (1, 2):
            cv.set(x, 68, c("ink", 0))
    cv.hline(5, 90, 69, c("ink", 1))

    # Ground floor timber pilasters & stone base plinth
    for px0 in (4, 30, 64, 90):
        cv.rect(px0, 68, px0 + 1, 93, c("midori", 1))
        cv.vline(px0, 69, 92, c("midori", 3))
    draw_stone_wall(cv, 4, 93, 91, 95, ramp="stone", mortar_idx=1, course_h=3, block_w=6, seed=120)

    # Left & Right Sweet-Jar Bay Windows
    _draw_sweet_bay_window(cv, 8, 70, 21, 16)
    _draw_sweet_bay_window(cv, 67, 70, 21, 16)

    # Double Shop Entrance Door at exact dx=2, door_w=2 -> x=32..63 (spanning y=70..95)
    cv.rect(32, 69, 63, 94, c("ink", 0))
    # Transom fanlight over double doors (y=70..73)
    cv.rect(33, 70, 62, 73, c("midori", 2))
    for tx in range(35, 61, 4):
        cv.rect(tx, 71, tx + 2, 72, c("yellow", 4))
    cv.hline(33, 62, 74, c("darkwood", 1))

    # Left leaf (x=33..47) and Right leaf (x=48..62)
    for lx0, lx1 in ((33, 47), (48, 62)):
        cv.rect(lx0, 75, lx1, 93, c("midori", 2))
        cv.frame(lx0, 75, lx1, 93, c("midori", 1))
        cv.vline(lx0 + 1, 76, 92, c("midori", 3))
        # Upper warm glazed pane
        cv.rect(lx0 + 3, 77, lx1 - 3, 84, c("ink", 0))
        cv.rect(lx0 + 4, 78, lx1 - 4, 83, c("yellow", 4))
        cv.set(lx0 + 4, 78, c("yellow", 5))
        cv.vline((lx0 + lx1) // 2, 78, 83, c("midori", 1))
        # Lower dusty-terracotta & sage carved kick panel
        cv.rect(lx0 + 3, 86, lx1 - 3, 91, c("brick", 3))
        cv.hline(lx0 + 3, lx1 - 3, 86, c("brick", 4))
        cv.hline(lx0 + 3, lx1 - 3, 91, c("ink", 1))
    # Center door seam & brass handles
    cv.vline(47, 75, 93, c("ink", 0))
    cv.vline(46, 85, 87, c("yellow", 4))
    cv.vline(49, 85, 87, c("yellow", 4))
    # Grounded stone threshold spanning exact x=32..63, y=94..95
    cv.rect(32, 94, 63, 95, c("stone", 5))
    cv.hline(32, 63, 95, c("stone", 2))

    # Warm brass lanterns flanking entrance
    draw_lantern(cv, 30, 75)
    draw_lantern(cv, 65, 75)

    cv.save("wz-v2-bld-honeydukes.png")


def build_joke_shop() -> None:
    """
    2. wz-v2-bld-joke-shop.png (80x96, 5x6 tiles, door dx=2, door_w=1 -> x=32..47, y=80..95)
    3/4 steep-gabled Hogsmeade joke emporium: snow-dusted dark slate roof, steep central 3/4 gable,
    rich dark timber & weathered burgundy/plum facade, golden bay windows, hanging star sign.
    """
    cv = Canvas(80, 96)

    # Deep 3/4 dark slate roof plane (y=8..44)
    draw_slate_roof(
        cv,
        x_top_l=8,
        x_top_r=71,
        y_top=8,
        x_bot_l=2,
        x_bot_r=77,
        y_bot=44,
        ramp="kawara",
        accent_ramp="ibushi",
        seed=202,
        course_h=4,
        tile_w=4,
    )
    draw_eaves_snow_garland(cv, 9, 70, 9, seed=24, top_outline=True)
    # Grounded burgundy-brick chimney seated in upper-left roof slope (zero stray sparkles!)
    draw_chimney(cv, 13, 4, 8, 14, ramp="aka", snow_cap=True)

    draw_snow_drift_patch(cv, cx=17, y_base=28, half_w=7, thickness=3, seed=21)
    draw_snow_drift_patch(cv, cx=63, y_base=26, half_w=8, thickness=3, seed=22)
    draw_snow_drift_patch(cv, cx=61, y_base=37, half_w=7, thickness=2, seed=23)

    # Steeply pitched central 3/4 gable projection (vertical ridge x=40, y=9..17, front y=17..43)
    draw_projecting_gable_34(
        cv,
        cx=40,
        y_ridge_join=9,
        y_peak=17,
        y_eaves=43,
        half_w=15,
        roof_ramp="kawara",
        wall_ramp="aka",
        trim_ramp="darkwood",
        snow=True,
        seed=205,
    )
    # Clockwork brass sunburst medallion inside gable tympanum
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            d2 = dx * dx + dy * dy
            if d2 <= 18:
                if d2 <= 4:
                    cv.set(40 + dx, 31 + dy, c("yellow", 5))
                elif d2 <= 10:
                    cv.set(40 + dx, 31 + dy, c("cha", 5))
                else:
                    cv.set(40 + dx, 31 + dy, c("darkwood", 1))
    # Brass clockwork points on medallion
    for ox, oy in ((0, -5), (0, 5), (-5, 0), (5, 0)):
        cv.set(40 + ox, 31 + oy, c("cha", 6))

    draw_eaves_snow_garland(cv, 3, 24, 43, seed=25)
    draw_eaves_snow_garland(cv, 56, 76, 43, seed=26)

    # Weathered burgundy/plum & dark-oak facade (x=4..75, y=45..94)
    for y in range(45, 94):
        for x in range(4, 76):
            if x in (4, 75):
                cv.set(x, y, c("ink", 0))
                continue
            hv = h2d(x // 2, y // 3, 210)
            idx = 3 if hv > 95 else 2
            if y <= 46:
                idx = 1
            cv.set(x, y, c("aka", idx))

    # Heavy dark-oak half-timber posts & rails on upper story (y=45..63)
    for px0 in (4, 24, 55, 74):
        cv.rect(px0, 45, px0 + 1, 63, c("darkwood", 1))
        cv.vline(px0, 46, 62, c("wood", 3))
    cv.hline(4, 75, 45, c("ink", 0))
    cv.hline(4, 75, 62, c("darkwood", 1))
    # Diagonal oak braces
    cv.line(6, 46, 13, 61, c("darkwood", 2))
    cv.line(73, 46, 66, 61, c("darkwood", 2))

    # Upper side mullioned windows (x=10..19, x=60..69)
    draw_mullioned_window(cv, 10, 49, 9, 10, frame_ramp="darkwood", warm=True)
    draw_mullioned_window(cv, 61, 49, 9, 10, frame_ramp="darkwood", warm=True)

    # Central carved clockwork wheel window on 2nd floor (x=31..48, y=47..60)
    for dy in range(-6, 7):
        for dx in range(-6, 7):
            d2 = dx * dx + dy * dy
            wx, wy = 40 + dx, 54 + dy
            if 26 <= d2 <= 40:
                cv.set(wx, wy, c("darkwood", 1))
            elif d2 < 26:
                if dx == 0 or dy == 0 or abs(dx) == abs(dy):
                    cv.set(wx, wy, c("cha", 5))
                elif d2 <= 5:
                    cv.set(wx, wy, c("yellow", 5))
                else:
                    cv.set(wx, wy, c("ink", 1))

    # Overhanging carved timber jetty cornice (y=63..67) in muted burgundy & aged brass/cedar
    cv.hline(3, 76, 63, c("darkwood", 0))
    cv.hline(3, 76, 64, c("wood", 4))
    for x in range(3, 77):
        col = c("cha", 5) if (x // 3) % 2 == 0 else c("aka", 2)
        cv.set(x, 65, col)
        cv.set(x, 66, c("darkwood", 2))
    cv.hline(3, 76, 67, c("ink", 0))

    # Hanging wrought-iron & brass star curiosity sign (x=48..59, y=56..66, overlapping jetty!)
    cv.hline(47, 60, 56, c("steel", 1))  # iron bracket arm
    cv.vline(51, 56, 58, c("steel", 2))
    cv.vline(56, 56, 58, c("steel", 2))
    cv.rect(49, 58, 58, 66, c("darkwood", 1))
    cv.frame(49, 58, 58, 66, c("cha", 5))
    # 5-pixel brass star inside sign
    cv.hline(51, 56, 62, c("yellow", 4))
    cv.vline(53, 60, 64, c("yellow", 4))
    cv.vline(54, 60, 64, c("yellow", 5))

    # Ground floor pilasters & stone base
    for px0 in (4, 30, 48, 74):
        cv.rect(px0, 68, px0 + 1, 93, c("darkwood", 1))
        cv.vline(px0, 69, 92, c("wood", 3))
    draw_stone_wall(cv, 4, 93, 75, 95, ramp="stone", mortar_idx=1, course_h=3, block_w=6, seed=220)

    # Left & Right Golden Mullioned Curiosity Bay Windows (x=8..28 and x=51..71, y=70..85)
    for wx0 in (8, 51):
        wx1 = wx0 + 20
        cv.rect(wx0 - 1, 69, wx1 + 1, 86, c("darkwood", 1))
        cv.rect(wx0, 70, wx1, 85, c("ink", 0))
        for y in range(71, 85):
            for x in range(wx0 + 1, wx1):
                cv.set(x, y, c("yellow", 4 if y < 78 else 3))
        cv.hline(wx0 + 1, wx1 - 1, 78, c("darkwood", 1))
        # Tiny clockwork/curiosity silhouettes on shelves (muted brick, teal, cha — no neon)
        for idx_c, cx_item in enumerate((wx0 + 3, wx0 + 9, wx0 + 15)):
            iramp = ("brick", "teal", "cha")[idx_c]
            cv.rect(cx_item, 74, cx_item + 2, 77, c(iramp, 3))
            cv.set(cx_item + 1, 73, c("yellow", 5))
            cv.rect(cx_item, 81, cx_item + 3, 84, c(("cha", "aka", "midori")[idx_c], 3))
        cv.vline(wx0 + 7, 71, 84, c("darkwood", 1))
        cv.vline(wx0 + 14, 71, 84, c("darkwood", 1))
        # Carved burgundy & cedar stallriser
        cv.hline(wx0 - 1, wx1 + 1, 86, c("stone", 4))
        cv.rect(wx0 - 1, 87, wx1 + 1, 92, c("darkwood", 1))
        cv.rect(wx0 + 1, 88, wx1 - 1, 91, c("aka", 4))
        cv.hline(wx0 + 2, wx1 - 2, 89, c("cha", 5))

    # Recessed Timber Shop Door at exact dx=2, door_w=1 -> x=32..47, y=80..95
    cv.rect(32, 69, 47, 94, c("ink", 0))
    # Deep recessed wooden jambs
    cv.vline(32, 69, 93, c("darkwood", 2))
    cv.vline(47, 69, 93, c("darkwood", 0))
    # Warm transom window (y=70..73)
    cv.rect(34, 70, 45, 73, c("yellow", 4))
    cv.hline(33, 46, 74, c("darkwood", 2))
    # Burgundy & oak paneled door leaf (x=34..45, y=75..93)
    cv.rect(34, 75, 45, 93, c("aka", 3))
    cv.frame(34, 75, 45, 93, c("darkwood", 2))
    # Diamond-mullion warm glass pane in upper door
    cv.rect(36, 77, 43, 84, c("ink", 0))
    cv.rect(37, 78, 42, 83, c("yellow", 4))
    cv.set(39, 80, c("aka", 3))
    cv.set(40, 81, c("aka", 3))
    # Lower carved wood panel + brass handle
    cv.rect(36, 86, 43, 91, c("wood", 3))
    cv.hline(36, 43, 86, c("wood", 5))
    cv.vline(43, 85, 87, c("cha", 6))
    # Stone threshold at exact x=32..47, y=94..95
    cv.rect(32, 94, 47, 95, c("stone", 5))
    cv.hline(32, 47, 95, c("stone", 2))

    draw_lantern(cv, 30, 74)
    draw_lantern(cv, 49, 74)

    cv.save("wz-v2-bld-joke-shop.png")


def build_tome_scroll_shop() -> None:
    """
    3. wz-v2-bld-tome-scroll-shop.png (80x96, 5x6 tiles, door dx=2, door_w=1 -> x=32..47, y=80..95)
    3/4 snow-dusted half-timber & dressed stone bookshop: deep slate roof, stone chimney,
    dark forest-green & aged oak framing, leaded bay windows with stacked leather tomes & scrolls,
    hanging quill-and-scroll sign, oak door at x=32..47.
    """
    cv = Canvas(80, 96)

    # Deep 3/4 slate roof plane (y=8..44)
    draw_slate_roof(
        cv,
        x_top_l=8,
        x_top_r=71,
        y_top=8,
        x_bot_l=2,
        x_bot_r=77,
        y_bot=44,
        ramp="kawara",
        accent_ramp="kuro",
        seed=303,
        course_h=4,
        tile_w=4,
    )
    draw_eaves_snow_garland(cv, 9, 70, 9, seed=34, top_outline=True)
    # Dressed stone chimney seated in upper-right roof slope
    draw_chimney(cv, 57, 4, 9, 15, ramp="stone", snow_cap=True)

    draw_snow_drift_patch(cv, cx=19, y_base=24, half_w=8, thickness=3, seed=31)
    draw_snow_drift_patch(cv, cx=18, y_base=35, half_w=7, thickness=3, seed=32)
    draw_snow_drift_patch(cv, cx=63, y_base=32, half_w=8, thickness=3, seed=33)

    # Central 3/4 gabled book-attic dormer (cx=40, y_ridge_join=10, y_peak=19, y_eaves=43)
    draw_projecting_gable_34(
        cv,
        cx=40,
        y_ridge_join=10,
        y_peak=19,
        y_eaves=43,
        half_w=14,
        roof_ramp="kawara",
        wall_ramp="midori",
        trim_ramp="darkwood",
        snow=True,
        seed=306,
    )
    draw_mullioned_window(cv, 35, 27, 11, 11, frame_ramp="darkwood", warm=True, sill_snow=True)

    draw_eaves_snow_garland(cv, 3, 25, 43, seed=35)
    draw_eaves_snow_garland(cv, 55, 76, 43, seed=36)

    # Dressed Scottish stone upper & lower walls (x=4..75, y=45..95)
    draw_stone_wall(cv, 4, 45, 75, 95, ramp="stone", mortar_idx=1, course_h=4, block_w=7, seed=310)

    # Aged oak & dark forest-green half-timber posts on upper story (y=45..63)
    for px0 in (4, 23, 56, 74):
        cv.rect(px0, 45, px0 + 1, 63, c("darkwood", 1))
        cv.vline(px0, 46, 62, c("wood", 3))
    # Arched/tall bookcase windows on 2nd floor showing tiny book spines
    for ux0 in (9, 61):
        cv.rect(ux0, 48, ux0 + 9, 60, c("ink", 0))
        cv.frame(ux0, 48, ux0 + 9, 60, c("midori", 1))
        for sy in (51, 55, 59):
            cv.hline(ux0 + 1, ux0 + 8, sy, c("wood", 3))
            for bx in range(ux0 + 1, ux0 + 9):
                br = ("brick", "navy", "midori", "cha", "cream")[(bx + sy) % 5]
                cv.vline(bx, sy - 2, sy - 1, c(br, 4))
        cv.hline(ux0 - 1, ux0 + 10, 61, c("stone", 5))

    # Carved forest-green & oak fascia tablet on 2nd floor (x=26..53, y=48..60)
    cv.rect(26, 48, 53, 60, c("darkwood", 1))
    cv.frame(27, 49, 52, 59, c("cha", 5))
    cv.rect(28, 50, 51, 58, c("midori", 1))
    # Unrolled parchment scroll + white feather quill emblem
    cv.rect(32, 52, 44, 56, c("cream", 5))
    cv.vline(32, 51, 57, c("cream", 3))
    cv.vline(44, 51, 57, c("cream", 3))
    cv.line(41, 55, 48, 50, c("white", 6))
    cv.line(42, 55, 48, 51, c("coolwhite", 4))
    cv.rect(46, 55, 48, 57, c("cha", 5))  # brass inkpot

    # Forest-green & aged oak shopfront entablature (y=63..68)
    cv.hline(3, 76, 63, c("darkwood", 0))
    cv.hline(3, 76, 64, c("white", 5))  # thin snow line on ledge
    cv.rect(3, 65, 76, 67, c("midori", 1))
    for x in range(5, 75, 4):
        cv.set(x, 66, c("cha", 5))  # brass dentil studs
    cv.hline(3, 76, 68, c("ink", 0))

    # Hanging wrought-iron quill-and-tome bracket sign on right (x=51..61, y=57..66)
    cv.hline(50, 62, 57, c("steel", 1))
    cv.rect(52, 59, 60, 66, c("darkwood", 2))
    cv.frame(52, 59, 60, 66, c("cha", 4))
    cv.rect(54, 61, 58, 64, c("cream", 5))
    cv.vline(56, 61, 64, c("brick", 3))

    # Ground-floor forest-green timber shopfront surround (y=69..93)
    for px0 in (4, 30, 48, 74):
        cv.rect(px0, 69, px0 + 1, 93, c("midori", 1))
        cv.vline(px0, 70, 92, c("midori", 2))

    # Left Bay Window (x=8..28, y=70..85): Open folio on lectern + stacked leather tomes
    cv.rect(7, 69, 29, 86, c("midori", 1))
    cv.rect(8, 70, 28, 85, c("ink", 0))
    cv.rect(9, 71, 27, 84, c("yellow", 4))
    cv.hline(9, 27, 78, c("darkwood", 2))
    # Open book on wooden stand (top shelf)
    cv.rect(14, 73, 22, 76, c("cream", 6))
    cv.vline(18, 73, 76, c("cream", 3))
    cv.hline(13, 23, 77, c("aka", 2))
    # Stacked leather tomes (bottom shelf)
    cv.rect(10, 82, 16, 84, c("brick", 3))
    cv.rect(11, 80, 16, 81, c("navy", 3))
    cv.rect(19, 81, 25, 84, c("midori", 2))
    cv.hline(20, 24, 82, c("cha", 5))
    cv.vline(15, 71, 84, c("midori", 1))
    cv.vline(21, 71, 84, c("midori", 1))

    # Right Bay Window (x=51..71, y=70..85): Brass astrolabe/globe + tied parchment scrolls
    cv.rect(50, 69, 72, 86, c("midori", 1))
    cv.rect(51, 70, 71, 85, c("ink", 0))
    cv.rect(52, 71, 70, 84, c("yellow", 4))
    cv.hline(52, 70, 78, c("darkwood", 2))
    # Brass reading globe on top shelf
    cv.rect(59, 73, 63, 76, c("cha", 5))
    cv.set(60, 74, c("teal", 3))
    cv.hline(59, 63, 77, c("darkwood", 2))
    # Rolled scrolls tied with red ribbon on bottom shelf
    for sx in (54, 59, 64):
        cv.rect(sx, 81, sx + 3, 84, c("cream", 5))
        cv.set(sx + 1, 82, c("brick", 4))
    cv.vline(58, 71, 84, c("midori", 1))
    cv.vline(64, 71, 84, c("midori", 1))

    # Forest-green & oak stallrisers under both bay windows
    for wx0 in (8, 51):
        wx1 = wx0 + 20
        cv.hline(wx0 - 1, wx1 + 1, 86, c("stone", 5))
        cv.rect(wx0 - 1, 87, wx1 + 1, 92, c("midori", 1))
        cv.frame(wx0 + 1, 88, wx1 - 1, 91, c("cha", 4))
        cv.rect(wx0 + 2, 89, wx1 - 2, 90, c("midori", 2))

    # Oak & Forest-Green Bookshop Door at exact dx=2, door_w=1 -> x=32..47, y=80..95
    cv.rect(32, 69, 47, 94, c("ink", 0))
    cv.rect(33, 70, 46, 73, c("yellow", 4))  # warm fanlight
    cv.line(34, 73, 39, 70, c("midori", 1))
    cv.line(45, 73, 40, 70, c("midori", 1))
    cv.hline(33, 46, 74, c("darkwood", 1))
    # Heavy oak door leaf (x=33..46, y=75..93)
    cv.rect(33, 75, 46, 93, c("wood", 3))
    cv.frame(33, 75, 46, 93, c("darkwood", 1))
    cv.vline(34, 76, 92, c("wood", 4))
    # Leaded window in upper door
    cv.rect(36, 77, 43, 84, c("ink", 0))
    cv.rect(37, 78, 42, 83, c("yellow", 4))
    cv.vline(39, 78, 83, c("darkwood", 1))
    cv.hline(37, 42, 80, c("darkwood", 1))
    # Lower carved oak panel + brass latch
    cv.rect(36, 86, 43, 91, c("darkwood", 2))
    cv.hline(36, 43, 86, c("wood", 4))
    cv.vline(44, 85, 87, c("cha", 5))
    # Stone threshold at exact x=32..47, y=94..95
    cv.rect(32, 94, 47, 95, c("stone", 5))
    cv.hline(32, 47, 95, c("stone", 2))

    draw_lantern(cv, 30, 74)
    draw_lantern(cv, 49, 74)

    cv.save("wz-v2-bld-tome-scroll-shop.png")


def build_greenhouse() -> None:
    """
    4. wz-v2-bld-greenhouse.png (96x96, 6x6 tiles, door dx=2, door_w=2 -> x=32..63, y=80..95)
    True 3/4 Victorian wrought-iron & brick conservatory:
    - NO checkerboard noise, NO floating y=0 dots!
    - Readable 3/4 pitched glass roof planes (y=5..48) with dark wrought-iron ribs & calm angled sheen
    - Central 3/4 glass entrance gable with receding iron ridge
    - Glazed iron walls (y=48..76) revealing lush dark-green potted botanicals
    - Weathered red-brick dwarf wall base (y=76..95) & double iron-and-glass doors at x=32..63.
    """
    cv = Canvas(96, 96)

    # 1) Raised Victorian Clerestory Lantern (x=16..79, y=5..17) — grounded, zero detached dots!
    # Connected iron cresting rail at y=5..6
    cv.hline(18, 77, 6, c("steel", 1))
    for x in range(18, 78, 6):
        cv.set(x, 5, c("steel", 2))  # attached iron finial teeth on rail (touching y=6!)
    # Sloped clerestory glass top (y=7..12) + vertical clerestory transom (y=13..17)
    for y in range(7, 18):
        xl = 18 - (y - 7) // 3 if y <= 12 else 16
        xr = 77 + (y - 7) // 3 if y <= 12 else 79
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y in (7, 12, 17):
                cv.set(x, y, c("tarmac", 0))
            elif (x - 16) % 8 == 0:
                cv.set(x, y, c("steel", 1))
            else:
                # Smooth calm glass gradient + clean diagonal reflection ribbon
                is_right = x > 52
                diag = (x + y * 2) % 19
                if diag in (0, 1) and not is_right:
                    cv.set(x, y, c("coolwhite", 5))
                elif diag == 2:
                    cv.set(x, y, c("glass", 5))
                elif y <= 12:
                    cv.set(x, y, c("glass", 4 if not is_right else 3))
                else:
                    cv.set(x, y, c("midori", 3 if not is_right else 2))

    # Small red-brick boiler flue tucked behind right clerestory (x=74..80, y=5..16)
    draw_chimney(cv, 75, 6, 6, 11, ramp="brick", snow_cap=False)

    # 2) Main 3/4 Pitched Glass Conservatory Roof Plane (y=18..47, x=12..83 -> x=3..92)
    span = 47 - 18
    for y in range(18, 48):
        t = (y - 18) / span
        xl = round(12 + (3 - 12) * t)
        xr = round(83 + (92 - 83) * t)
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y in (18, 47):
                cv.set(x, y, c("ink", 0))
                continue
            # Horizontal iron purlins at y=25, 33, 41
            if y in (25, 33, 41):
                cv.set(x, y, c("tarmac", 1))
                continue
            # Angled wrought-iron rafters radiating slightly with perspective
            # Map x back to normalized bay index 0..8
            rel = (x - xl) / max(1, xr - xl)
            bay_pos = rel * 8.0
            dist_rib = abs(bay_pos - round(bay_pos)) * (xr - xl) / 8.0
            if dist_rib < 0.65:
                cv.set(x, y, c("steel", 1))
                continue

            # Calm, smooth glass pane shading (NO checkerboard noise!)
            is_east_shade = x > 54
            sheen = (x + y * 2) % 22
            if sheen in (0, 1):
                cv.set(x, y, c("coolwhite", 4 if not is_east_shade else 3))
            elif sheen in (2, 3):
                cv.set(x, y, c("glass", 5 if not is_east_shade else 4))
            elif t < 0.45:
                cv.set(x, y, c("kawara", 5 if not is_east_shade else 3))
            elif t < 0.78:
                cv.set(x, y, c("glass", 3 if not is_east_shade else 2))
            else:
                # Subtle muted botanical canopy tint visible through lower glass eaves
                cv.set(x, y, c("midori", 3 if not is_east_shade else 2))

    # 3) Central 3/4 Projecting Glass Entrance Gable (cx=48, y_ridge_join=19, y_peak=26, y_eaves=47, half_w=17)
    for y in range(19, 48):
        t_full = (y - 19) / (47 - 19)
        outer_hw = max(1, round(1 + 18 * t_full))
        if y < 26:
            # Receding 3/4 glass ridge top!
            for dx in range(-outer_hw, outer_hw + 1):
                x = 48 + dx
                if abs(dx) == outer_hw:
                    cv.set(x, y, c("ink", 0))
                elif dx == 0:
                    cv.set(x, y, c("steel", 5))  # bright wrought-iron ridge spine
                elif dx < 0:
                    cv.set(x, y, c("glass", 5 if (dx + y) % 5 == 0 else 4))
                else:
                    cv.set(x, y, c("glass", 3 if (dx + y) % 5 == 0 else 2))
        else:
            t_tri = (y - 26) / (47 - 26)
            tri_hw = round(16 * t_tri)
            # Left & right 3/4 gable glass cheeks + iron verge rafters
            for dx in range(-outer_hw, -tri_hw + 1):
                x = 48 + dx
                if dx == -outer_hw:
                    cv.set(x, y, c("ink", 0))
                elif dx >= -tri_hw - 1:
                    cv.set(x, y, c("steel", 2))
                else:
                    cv.set(x, y, c("glass", 4))
            for dx in range(tri_hw, outer_hw + 1):
                x = 48 + dx
                if dx == outer_hw:
                    cv.set(x, y, c("ink", 0))
                elif dx <= tri_hw + 1:
                    cv.set(x, y, c("tarmac", 1))
                else:
                    cv.set(x, y, c("glass", 2))
            # Glazed triangular gable face with wrought-iron rose wheel
            for dx in range(-tri_hw + 1, tri_hw):
                x = 48 + dx
                d2 = dx * dx + (y - 39) * (y - 39)
                if 20 <= d2 <= 30 or (d2 < 20 and (dx == 0 or y == 39)):
                    cv.set(x, y, c("steel", 2))
                elif dx == 0:
                    cv.set(x, y, c("tarmac", 1))
                else:
                    sh = (x + y) % 14
                    cv.set(x, y, c("glass", 5 if sh == 0 else (3 if dx <= 0 else 2)))

    # Iron eaves gutter & cornice beam (y=48..49)
    cv.hline(3, 92, 48, c("steel", 3))
    cv.hline(3, 92, 49, c("ink", 0))

    # 4) Glazed Iron Conservatory Side Walls (y=50..75, x=4..91) with Lush Potted Botanicals
    cv.rect(4, 50, 91, 75, c("midori", 0))
    for wx0, wx1 in ((6, 30), (65, 89)):
        # Deep interior glass backdrop
        for y in range(51, 75):
            for x in range(wx0, wx1 + 1):
                cv.set(x, y, c("glass", 1 if y < 60 else 0))

        # Lush dark-green botanical foliage mounds & ferns inside glass (no noisy speckles)
        for fx, fy, rad, framp in (
            (wx0 + 5, 65, 6, "foliage"),
            (wx0 + 12, 62, 7, "moss"),
            (wx0 + 19, 66, 6, "foliage"),
            (wx0 + 8, 71, 6, "midori"),
            (wx0 + 17, 71, 6, "foliage"),
        ):
            for dy in range(-rad, rad + 1):
                for dx in range(-rad, rad + 1):
                    px_x, px_y = fx + dx, fy + dy
                    if wx0 <= px_x <= wx1 and 53 <= px_y <= 74 and dx * dx + dy * dy <= rad * rad:
                        shade = 4 if (dy < -1 and dx < 1) else (3 if dy < 2 else 2)
                        cv.set(px_x, px_y, c(framp, shade))
        # Terracotta plant pots resting on interior bench at y=71..74
        for pot_x in (wx0 + 3, wx0 + 11, wx0 + 18):
            cv.rect(pot_x, 71, pot_x + 4, 74, c("brick", 4))
            cv.vline(pot_x + 4, 71, 74, c("brick", 2))
            cv.hline(pot_x - 1, pot_x + 5, 71, c("brick", 5))
        # Subtle warm amber botanical specimen blooms (3 calm clusters, not random noise)
        for bx, by in ((wx0 + 6, 63), (wx0 + 14, 60), (wx0 + 20, 65)):
            cv.set(bx, by, c("orange", 4))
            cv.set(bx + 1, by, c("yellow", 4))

        # Clean diagonal glass reflection + wrought-iron mullions over the foliage
        for y in range(51, 75):
            for x in range(wx0, wx1 + 1):
                if (x + y) % 18 == 0 and y < 68:
                    cv.set(x, y, c("glass", 4))
        cv.vline(wx0 + 8, 50, 75, c("tarmac", 0))
        cv.vline(wx0 + 16, 50, 75, c("tarmac", 0))
        cv.hline(wx0, wx1, 62, c("tarmac", 1))

    # Structural wrought-iron corner & door piers (y=50..75)
    for px0 in (4, 30, 64, 90):
        cv.rect(px0, 50, px0 + 1, 75, c("steel", 1))
        cv.vline(px0, 50, 75, c("steel", 3))

    # 5) Grounded Weathered Red-Brick Dwarf Wall Base (y=76..95, left & right of entrance)
    for bx0, bx1 in ((4, 31), (64, 91)):
        # Limestone coping ledge
        cv.hline(bx0, bx1, 76, c("stone", 6))
        cv.hline(bx0, bx1, 77, c("stone", 3))
        # Red-brick courses (y=78..93)
        for y in range(78, 94):
            ry = (y - 78) % 4
            course = (y - 78) // 4
            stag = (course % 2) * 3
            for x in range(bx0, bx1 + 1):
                if x in (4, 91):
                    cv.set(x, y, c("ink", 0))
                elif ry == 3 or (x + stag) % 6 == 0:
                    cv.set(x, y, c("brick", 1))  # mortar / deep brick joint
                else:
                    hv = h2d(x // 6, course, 410)
                    b_idx = 3 + (hv % 3)  # 3, 4, 5
                    if x > 64:
                        b_idx = max(2, b_idx - 1)
                    cv.set(x, y, c("brick", b_idx))
        # Recessed brick pilaster accent
        mid_p = (bx0 + bx1) // 2
        cv.vline(mid_p, 78, 93, c("brick", 2))
        # Dark stone ground plinth (y=94..95)
        cv.hline(bx0, bx1, 94, c("flagstone", 2))
        cv.hline(bx0, bx1, 95, c("ink", 0))

    # 6) Double Wrought-Iron & Glazed Conservatory Doors at exact dx=2, door_w=2 -> x=32..63, y=80..95
    cv.rect(32, 50, 63, 94, c("ink", 0))
    # Glazed arch transom over doors (y=51..56)
    cv.rect(33, 51, 62, 56, c("glass", 3))
    for tx in (40, 48, 55):
        cv.vline(tx, 51, 56, c("steel", 1))
    cv.hline(33, 62, 57, c("steel", 2))

    # Left & Right iron-and-glass doors (x=33..47 and x=48..62, y=58..93)
    for lx0, lx1 in ((33, 47), (48, 62)):
        cv.rect(lx0, 58, lx1, 93, c("tarmac", 1))
        cv.frame(lx0, 58, lx1, 93, c("steel", 2))
        # Upper glazed botanical window in door (y=60..79)
        for y in range(60, 80):
            for x in range(lx0 + 2, lx1 - 1):
                if y < 69:
                    col = c("yellow", 4) if (lx0 + 4 <= x <= lx1 - 4 and 62 <= y <= 67) else c("glass", 3)
                else:
                    col = c("foliage", 3 if (x + y) % 3 else 2)
                if (x + y) % 11 == 0:
                    col = c("coolwhite", 4)
                cv.set(x, y, col)
        cv.hline(lx0 + 2, lx1 - 2, 69, c("steel", 1))
        cv.vline((lx0 + lx1) // 2, 60, 79, c("steel", 1))
        # Lower dark sage-iron kick plate (y=81..92)
        cv.rect(lx0 + 2, 81, lx1 - 2, 92, c("midori", 2))
        cv.frame(lx0 + 2, 81, lx1 - 2, 92, c("midori", 1))
        cv.hline(lx0 + 3, lx1 - 3, 82, c("midori", 3))

    cv.vline(47, 58, 93, c("ink", 0))
    cv.vline(46, 77, 80, c("cha", 5))
    cv.vline(49, 77, 80, c("cha", 5))

    # Stone threshold spanning exact x=32..63, y=93..95
    cv.rect(32, 93, 63, 95, c("stone", 5))
    cv.hline(32, 63, 95, c("stone", 2))

    # Warm brass conservatory lanterns on flanking piers
    draw_lantern(cv, 29, 64)
    draw_lantern(cv, 66, 64)

    cv.save("wz-v2-bld-greenhouse.png")


def build_hagrid_hut() -> None:
    """
    5. wz-v2-bld-hagrid-hut.png (80x80, 5x5 tiles, door dx=2, door_w=1 -> x=32..47, y=64..79)
    Volumetric 3/4 octagonal rough-stone gamekeeper's cottage:
    - Deep 3/4 conical/hipped weathered moss-and-slate shingle roof (y=4..44) with stone chimney on right
    - Curved/faceted heavy Scottish rubble stone walls (y=44..79) with warm small mullioned windows
    - Heavy planked oak door with iron hinges at x=32..47 bottom row
    - Stacked split logs on right & two small pumpkins on left.
    """
    cv = Canvas(80, 80)

    # Volumetric 3/4 Octagonal/Faceted Hipped Moss-and-Slate Roof (y=4..44)
    # Iron finial crown at (38..42, y=4..6), convex octagonal cone out to x=3..76 at y=43
    cv.vline(40, 4, 6, c("steel", 2))
    cv.hline(38, 42, 6, c("steel", 3))

    for y in range(7, 45):
        t = (y - 7) / (44 - 7)
        # Convex 3/4 octagonal cone profile (shows broader 3/4 top-down roof surface!)
        hw = round(3 + 33.5 * (t ** 0.76))
        xl, xr = 40 - hw, 40 + hw
        course = (y - 7) // 4
        ry = (y - 7) % 4
        stag = (course % 2) * 2

        # Hip-rafter facet seams at -0.46, +0.46 of half-width (separating left, front, right facets!)
        seam_l = round(40 - hw * 0.46)
        seam_r = round(40 + hw * 0.46)

        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 44:
                cv.set(x, y, c("ink", 0))
                continue
            # Octagonal hip-rafter ridge lines!
            if x == seam_l and y >= 9:
                cv.set(x, y, c("kawara", 5 if ry != 3 else 3))
                continue
            if x == seam_r and y >= 9:
                cv.set(x, y, c("tarmac", 1))
                continue

            # Determine facet illumination (left sunlit, center mid, right deep shadow)
            if x < seam_l:
                facet_bias = 1
            elif x <= seam_r:
                facet_bias = 0
            else:
                facet_bias = -1

            hv = h2d((x + stag) // 4, course, 505)
            is_moss = hv < 68  # ~26% weathered moss patches blended naturally into courses
            tx = (x + stag) % 4

            if is_moss:
                m_idx = max(0, min(4, 2 + facet_bias + (1 if ry == 0 else 0)))
                if ry == 3:
                    m_idx = max(0, m_idx - 1)
                cv.set(x, y, c("moss", m_idx))
            else:
                use_r = "kawara" if facet_bias >= 0 else "tarmac"
                if tx == 0 or ry == 3:
                    s_idx = max(0, 1 + max(0, facet_bias))
                elif ry == 0:
                    s_idx = min(5, 3 + max(0, facet_bias) + (1 if hv > 160 else 0))
                else:
                    s_idx = min(5, 2 + max(0, facet_bias) + (1 if hv > 140 else 0))
                cv.set(x, y, c(use_r, s_idx))

    # Heavy rubble-stone chimney seated in right roof slope (zero floating smoke!)
    draw_chimney(cv, 55, 6, 9, 20, ramp="stone", snow_cap=False)

    # Faceted Heavy Scottish Rubble Stone Walls (y=44..78, x=7..72)
    # Left facet: x=7..22, Center front facet: x=23..56, Right facet: x=57..72
    for y in range(44, 79):
        # Slight octagonal stepped bottom skirt at outer corners (y >= 75 tapers inward by 1-2px)
        inset = max(0, (y - 74)) if y >= 75 else 0
        wx0, wx1 = 7 + inset, 72 - inset
        course = (y - 44) // 5
        ry = (y - 44) % 5
        stag = (course % 2) * 4

        for x in range(wx0, wx1 + 1):
            if x in (wx0, wx1) or y == 78:
                cv.set(x, y, c("ink", 0))
                continue
            # Facet corner quoins at x=22 and x=57
            if x == 22:
                cv.set(x, y, c("stone", 5 if ry < 4 else 2))
                continue
            if x == 57:
                cv.set(x, y, c("stone", 2 if ry < 4 else 1))
                continue

            bx = (x + stag) // 7
            rx = (x + stag) % 7
            hv = h2d(bx, course, 520)
            use_r = "flagstone" if (hv % 3 == 0) else ("earth" if hv % 5 == 0 else "stone")

            if ry == 4 or rx == 0:
                cv.set(x, y, c("stone", 1))
            else:
                if x < 22:
                    base = 4  # lit west facet
                elif x <= 56:
                    base = 3  # front facet
                else:
                    base = 2  # shaded east facet
                if ry == 0 and rx < 6:
                    base += 1
                if y <= 46:
                    base = max(1, base - 1)  # eaves shadow
                cv.set(x, y, c(use_r, min(len(cv.get(0, 0)) + 2, base)))

    # Small warm mullioned windows on left facet (x=11..19, y=51..60) & right facet (x=60..68, y=51..60)
    draw_mullioned_window(cv, 11, 51, 9, 10, frame_ramp="darkwood", warm=True)
    draw_mullioned_window(cv, 60, 51, 9, 10, frame_ramp="darkwood", warm=True)

    # Heavy Dressed Stone Door Architrave + Planked Oak Door at exact dx=2, door_w=1 -> x=32..47, y=64..79
    cv.rect(30, 48, 49, 77, c("stone", 4))
    cv.vline(30, 48, 77, c("stone", 5))
    cv.vline(49, 48, 77, c("stone", 2))
    cv.hline(30, 49, 48, c("stone", 5))
    for qy in range(51, 76, 5):
        cv.hline(30, 31, qy, c("stone", 2))
        cv.hline(48, 49, qy, c("stone", 1))

    # Oak plank door (x=32..47, y=50..77)
    cv.rect(32, 50, 47, 77, c("ink", 0))
    for x in range(33, 47):
        plank_seam = ((x - 33) % 3 == 0)
        for y in range(51, 77):
            if plank_seam:
                cv.set(x, y, c("darkwood", 1))
            else:
                shade = 4 if x < 41 else 3
                if h2d(x, y // 3, 530) < 60:
                    shade -= 1
                cv.set(x, y, c("wood", shade))
    # Wrought-iron strap hinges & ring handle
    for hy in (56, 70):
        cv.hline(33, 42, hy, c("steel", 1))
        cv.set(34, hy, c("steel", 4))
        cv.set(38, hy, c("steel", 3))
        cv.set(42, hy, c("steel", 3))
    cv.frame(43, 62, 45, 65, c("steel", 4))  # iron ring knocker

    # Massive stone doorstep spanning exact x=32..47, y=77..79
    cv.rect(31, 77, 48, 79, c("stone", 5))
    cv.hline(31, 48, 79, c("stone", 2))

    # Iron wall lantern left of door
    draw_lantern(cv, 27, 54)

    # Two ribbed autumn pumpkins on left base (x=6..23, y=67..78)
    # Large pumpkin (x=6..16, y=67..77)
    for dy in range(-5, 6):
        for dx in range(-5, 6):
            if dx * dx * 0.9 + dy * dy * 1.1 <= 24:
                px_x, px_y = 11 + dx, 72 + dy
                if abs(dx) == 5 or abs(dy) == 5:
                    cv.set(px_x, px_y, c("brick", 1))
                elif dx in (-2, 2):
                    cv.set(px_x, px_y, c("orange", 2))  # pumpkin rib groove
                elif dx < 0 and dy < 1:
                    cv.set(px_x, px_y, c("orange", 5))
                else:
                    cv.set(px_x, px_y, c("orange", 3 if dx > 1 else 4))
    cv.vline(11, 65, 67, c("moss", 2))
    # Small pumpkin (x=15..23, y=70..78)
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            if dx * dx + dy * dy <= 14:
                px_x, px_y = 19 + dx, 74 + dy
                if dx * dx + dy * dy >= 11:
                    cv.set(px_x, px_y, c("brick", 1))
                elif dx == 0:
                    cv.set(px_x, px_y, c("orange", 2))
                else:
                    cv.set(px_x, px_y, c("orange", 4 if dx < 0 else 3))
    cv.vline(19, 69, 70, c("moss", 2))

    # Split firewood log rack on right base (x=54..74, y=65..78)
    cv.line(54, 65, 74, 67, c("darkwood", 2))  # slanted wooden rain hood over logs
    cv.line(54, 66, 74, 68, c("wood", 4))
    cv.vline(55, 66, 78, c("darkwood", 1))
    cv.vline(73, 68, 78, c("darkwood", 1))
    log_centers = [
        (58, 76), (62, 76), (66, 76), (70, 76),
        (60, 73), (64, 73), (68, 73),
        (62, 70), (66, 70),
    ]
    for lx, ly in log_centers:
        cv.rect(lx - 1, ly - 1, lx + 1, ly + 1, c("cream", 4))
        cv.set(lx - 1, ly - 1, c("cedar", 5))
        cv.frame(lx - 2, ly - 2, lx + 1, ly + 1, c("darkwood", 1))

    cv.save("wz-v2-bld-hagrid-hut.png")


def _draw_barrel(cv: Canvas, x0: int, y0: int, w: int, h: int, snow_top: bool = True) -> None:
    """3/4 weathered oak tavern barrel with iron hoops and snow-dusted lid."""
    x1, y1 = x0 + w - 1, y0 + h - 1
    for y in range(y0, y1 + 1):
        bulge = 0 if y in (y0, y0 + 1, y1) else 1
        bx0, bx1 = x0 - bulge, x1 + bulge
        for x in range(bx0, bx1 + 1):
            if x in (bx0, bx1) or y in (y0, y1):
                cv.set(x, y, c("ink", 0))
            elif y in (y0 + 3, y1 - 3):
                cv.set(x, y, c("steel", 2 if x <= (x0 + x1) // 2 else 1))  # iron hoops
            else:
                shade = 4 if x < (x0 + x1) // 2 else (3 if x < x1 - 1 else 2)
                if (x - x0) % 3 == 0:
                    shade = max(1, shade - 1)
                cv.set(x, y, c("wood", shade))
    if snow_top:
        cv.hline(x0, x1, y0 + 1, c("white", 6))
        cv.hline(x0 + 1, x1 - 1, y0 + 2, c("coolwhite", 4))


def build_three_broomsticks() -> None:
    """
    6. wz-v2-bld-three-broomsticks.png (112x112, 7x7 tiles, door dx=3, door_w=1 -> x=48..63, y=96..111)
    Classic Beodeul-grade 3/4 snow-laden half-timber Scottish village inn:
    - Expansive pitched slate roof plane draped in natural snowbanks with twin stone chimneys & twin 3/4 front gables
    - Overhanging timber jetty upper floor with Tudor bracing & leaded diamond casements
    - Glowing warm amber tavern windows on ground floor, hanging Three Broomsticks sign, oak barrels
    - Gabled stone/timber entrance porch at x=48..63 bottom row.
    """
    cv = Canvas(112, 112)

    # Expansive 3/4 pitched slate roof plane (y=9..48, ~36% height)
    draw_slate_roof(
        cv,
        x_top_l=9,
        x_top_r=102,
        y_top=9,
        x_bot_l=2,
        x_bot_r=109,
        y_bot=48,
        ramp="kawara",
        accent_ramp="ibushi",
        seed=601,
        course_h=4,
        tile_w=5,
    )
    draw_eaves_snow_garland(cv, 10, 101, 10, seed=64, top_outline=True)
    # Twin dressed-stone chimneys seated in upper roof slope (left x=13..22, right x=89..98)
    draw_chimney(cv, 13, 4, 10, 15, ramp="stone", snow_cap=True)
    draw_chimney(cv, 89, 5, 10, 15, ramp="stone", snow_cap=True)

    # Natural snowbanks across central roof valley & flanks
    draw_snow_drift_patch(cv, cx=55, y_base=24, half_w=11, thickness=3, seed=61)
    draw_snow_drift_patch(cv, cx=58, y_base=34, half_w=12, thickness=3, seed=62)
    draw_snow_drift_patch(cv, cx=53, y_base=42, half_w=9, thickness=3, seed=63)

    # Twin 3/4 Projecting Front Gables (Left cx=28, Right cx=83) with true receding vertical ridges!
    for g_cx, g_seed in ((28, 605), (83, 606)):
        draw_projecting_gable_34(
            cv,
            cx=g_cx,
            y_ridge_join=11,
            y_peak=20,
            y_eaves=47,
            half_w=18,
            roof_ramp="kawara",
            wall_ramp="cream",
            trim_ramp="darkwood",
            snow=True,
            seed=g_seed,
        )
        # Half-timber collar tie + vertical king post inside gable peak
        cv.hline(g_cx - 9, g_cx + 9, 33, c("darkwood", 2))
        cv.vline(g_cx, 22, 33, c("darkwood", 2))
        # Warm round/bull's-eye attic window in gable peak
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if dx * dx + dy * dy <= 5:
                    cv.set(g_cx + dx, 28 + dy, c("yellow", 4) if dx * dx + dy * dy < 4 else c("darkwood", 1))
        # Lower gable timber studs
        cv.vline(g_cx - 7, 34, 46, c("darkwood", 2))
        cv.vline(g_cx + 7, 34, 46, c("darkwood", 2))

    # Snow garland along central & outer eaves
    draw_eaves_snow_garland(cv, 46, 65, 47, seed=67)
    draw_eaves_snow_garland(cv, 3, 10, 47, seed=68)
    draw_eaves_snow_garland(cv, 101, 108, 47, seed=69)

    # Overhanging Half-Timber Jetty Upper Floor (x=4..107, y=48..74)
    draw_plaster_wall(cv, 4, 48, 107, 73, ramp="cream", seed=610)
    for px0 in (4, 45, 66, 106):
        cv.rect(px0, 48, px0 + 1, 73, c("darkwood", 1))
        cv.vline(px0, 49, 72, c("wood", 3))
    # Diagonal Tudor braces in left & right bays
    cv.line(6, 49, 14, 72, c("darkwood", 2))
    cv.line(44, 49, 37, 72, c("darkwood", 2))
    cv.line(68, 49, 75, 72, c("darkwood", 2))
    cv.line(105, 49, 97, 72, c("darkwood", 2))

    # Three warm leaded diamond-pane casement windows on 2nd floor
    for wx0, ww in ((15, 22), (50, 12), (75, 22)):
        wx1 = wx0 + ww - 1
        cv.rect(wx0, 52, wx1, 67, c("ink", 0))
        cv.frame(wx0 - 1, 51, wx1 + 1, 68, c("darkwood", 1))
        for y in range(53, 67):
            for x in range(wx0 + 1, wx1):
                if (x + y) % 4 == 0 or (x - y) % 4 == 0:
                    cv.set(x, y, c("darkwood", 2))
                else:
                    cv.set(x, y, c("yellow", 5 if y < 59 else 4))
        if ww > 16:
            cv.vline((wx0 + wx1) // 2, 52, 67, c("darkwood", 1))
        cv.hline(wx0 - 1, wx1 + 1, 68, c("wood", 3))
        cv.hline(wx0, wx1, 67, c("white", 5))  # light snow on window sill

    # Heavy overhanging jetty bressummer beam & deep corbel shadow onto ground floor (y=73..77)
    cv.rect(4, 73, 107, 75, c("darkwood", 1))
    cv.hline(4, 107, 73, c("wood", 3))
    for cx_corbel in (8, 28, 45, 66, 84, 103):
        cv.rect(cx_corbel - 1, 75, cx_corbel + 1, 77, c("darkwood", 0))

    # Ground Floor Stone & Timber Tavern Facade (x=7..104, y=76..111) — recessed 3px under jetty!
    draw_stone_wall(cv, 7, 76, 104, 111, ramp="stone", mortar_idx=1, course_h=4, block_w=7, seed=620)
    cv.hline(8, 103, 76, c("ink", 0))
    cv.hline(8, 103, 77, c("stone", 1))

    # Wide glowing warm-amber tavern bay windows (Left x=13..42, Right x=69..98, y=81..98)
    for wx0 in (13, 69):
        wx1 = wx0 + 29
        # Snow-topped pentice hood over tavern window
        cv.hline(wx0 - 1, wx1 + 1, 79, c("white", 6))
        cv.hline(wx0 - 1, wx1 + 1, 80, c("kawara", 2))
        cv.rect(wx0, 81, wx1, 98, c("ink", 0))
        for y in range(82, 98):
            for x in range(wx0 + 1, wx1):
                if (x + y) % 6 == 0:
                    cv.set(x, y, c("wood", 3))  # warm leaded muntin
                else:
                    cv.set(x, y, c("yellow", 5 if y < 89 else (4 if y < 94 else 3)))
        # Foaming butterbeer tankards silhouetted on inner windowsill (y=93..97)
        for tx in (wx0 + 6, wx0 + 15, wx0 + 23):
            cv.rect(tx, 94, tx + 2, 97, c("orange", 3))
            cv.hline(tx, tx + 2, 93, c("white", 6))  # butterbeer foam head!
        # Vertical mullions
        cv.vline(wx0 + 9, 81, 98, c("darkwood", 1))
        cv.vline(wx0 + 20, 81, 98, c("darkwood", 1))
        # Dark timber wainscot under window (y=99..109)
        cv.rect(wx0, 99, wx1, 109, c("darkwood", 1))
        cv.rect(wx0 + 2, 101, wx1 - 2, 107, c("darkwood", 2))

    # 3/4 Gabled Stone & Oak Entrance Porch centered over x=48..63 (outer porch x=44..67, y=67..111)
    # Mini 3/4 porch roof with receding vertical ridge (cx=55..56, y=66..71, peak=71, eaves=81)
    draw_projecting_gable_34(
        cv,
        cx=55,
        y_ridge_join=66,
        y_peak=71,
        y_eaves=81,
        half_w=12,
        roof_ramp="kawara",
        wall_ramp="darkwood",
        trim_ramp="wood",
        snow=True,
        seed=630,
    )
    # Stone & heavy oak porch piers flanking x=48..63
    cv.rect(44, 81, 47, 110, c("stone", 3))
    cv.vline(44, 81, 110, c("ink", 0))
    cv.rect(64, 81, 67, 110, c("stone", 2))
    cv.vline(67, 81, 110, c("ink", 0))

    # Heavy Oak Tavern Door at exact dx=3, door_w=1 -> x=48..63, y=96..111 (door height y=82..109)
    cv.rect(48, 81, 63, 109, c("ink", 0))
    for x in range(49, 63):
        seam = ((x - 49) % 3 == 0)
        for y in range(82, 109):
            if seam:
                cv.set(x, y, c("darkwood", 1))
            else:
                cv.set(x, y, c("wood", 4 if x < 56 else 3))
    # Warm tavern window in upper door
    cv.rect(52, 85, 59, 92, c("ink", 0))
    cv.rect(53, 86, 58, 91, c("yellow", 5))
    cv.vline(55, 86, 91, c("darkwood", 1))
    # Iron strap hinges + brass latch
    cv.hline(49, 57, 96, c("steel", 1))
    cv.hline(49, 57, 104, c("steel", 1))
    cv.rect(59, 98, 60, 100, c("cha", 6))
    # Stone porch threshold spanning exact x=48..63, y=109..111
    cv.rect(48, 109, 63, 111, c("stone", 5))
    cv.hline(48, 63, 111, c("stone", 2))

    # Warm lanterns on porch piers
    draw_lantern(cv, 45, 86)
    draw_lantern(cv, 66, 86)

    # Hanging "Three Broomsticks" Tavern Sign (x=66..81, y=68..80) on wrought-iron bracket
    cv.hline(65, 82, 68, c("steel", 1))
    cv.vline(69, 68, 70, c("steel", 2))
    cv.vline(78, 68, 70, c("steel", 2))
    cv.rect(67, 70, 80, 80, c("darkwood", 1))
    cv.frame(67, 70, 80, 80, c("cha", 5))
    # Three crossed golden-straw broomsticks!
    cv.line(70, 72, 77, 78, c("cedar", 5))
    cv.line(77, 72, 70, 78, c("cedar", 5))
    cv.vline(73, 71, 78, c("cedar", 6))
    # Bristle tufts at bottom of the 3 brooms
    cv.rect(69, 77, 71, 78, c("straw", 4))
    cv.rect(73, 77, 74, 78, c("straw", 5))
    cv.rect(76, 77, 78, 78, c("straw", 4))

    # Clustered snow-topped oak ale barrels beside left & right walls (clear of door x=48..63!)
    _draw_barrel(cv, 12, 92, 9, 11, snow_top=True)
    _draw_barrel(cv, 7, 99, 9, 12, snow_top=True)
    _draw_barrel(cv, 17, 100, 9, 11, snow_top=True)
    _draw_barrel(cv, 87, 99, 9, 12, snow_top=True)
    _draw_barrel(cv, 97, 100, 9, 11, snow_top=True)

    cv.save("wz-v2-bld-three-broomsticks.png")


def build_all_outdoor_buildings() -> None:
    build_honeydukes()
    build_joke_shop()
    build_tome_scroll_shop()
    build_greenhouse()
    build_hagrid_hut()
    build_three_broomsticks()


if __name__ == "__main__":
    build_all_outdoor_buildings()
    print("Built 6 outdoor buildings successfully.")
