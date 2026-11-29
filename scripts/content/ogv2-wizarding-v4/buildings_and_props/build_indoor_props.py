#!/usr/bin/env python3
"""Deterministic Beodeul-standard 3/4 indoor furniture outlier generators (6 pieces)."""

from __future__ import annotations

from common import Canvas, c, h2d


def _draw_jar(cv: Canvas, x0: int, y0: int, fill_ramp: str) -> None:
    """4x6 apothecary glass jar with cork/glass stopper and calm sweet fill (zero neon)."""
    # Glass stopper + neck
    cv.hline(x0 + 1, x0 + 2, y0, c("wood", 5))
    cv.hline(x0 + 1, x0 + 2, y0 + 1, c("coolwhite", 4))
    # Jar body (4x4: y0+2..y0+5)
    for dy in range(2, 6):
        for dx in range(4):
            px_x, px_y = x0 + dx, y0 + dy
            if dx == 0 and dy < 5:
                cv.set(px_x, px_y, c("coolwhite", 5))  # glass left highlight
            elif dx == 3:
                cv.set(px_x, px_y, c(fill_ramp, 2))
            elif dy == 2:
                cv.set(px_x, px_y, c("glass", 5))  # headspace glass sheen
            else:
                cv.set(px_x, px_y, c(fill_ramp, 4 if dx == 1 else 3))


def build_candy_shelves() -> None:
    """
    7. wz-v2-in-candy-shelves.png (48x48, 3x3 tiles)
    Warm carved oak/walnut apothecary sweetshop shelving unit (wood/darkwood 3/4 top cornice + side depth)
    stocked with rows of glass jars holding warm amber, ruby, moss, and cream sweets,
    with brass counter scales & drawers below (NO neon cyan!).
    """
    cv = Canvas(48, 48)

    # 1) 3/4 Carved Walnut/Oak Hutch Top Cornice (x=3..43, y=2..7) + 2px East Side Depth (x=43..44)
    # Carved crest pediment in center (x=15..31, y=1..3)
    cv.rect(16, 1, 30, 3, c("darkwood", 1))
    cv.hline(17, 29, 2, c("wood", 5))
    cv.set(23, 1, c("cha", 5))  # small brass medallion

    # Visible 3/4 horizontal top plane of hutch (y=3..5)
    cv.frame(3, 3, 43, 6, c("ink", 0))
    cv.rect(4, 4, 42, 5, c("cedar", 4))
    cv.hline(4, 42, 5, c("cedar", 5))  # front bevel catch-light
    cv.hline(4, 42, 6, c("darkwood", 2))  # cornice frieze

    # 3/4 East side depth return of upper hutch (x=43..44, y=4..27)
    cv.rect(43, 4, 44, 27, c("darkwood", 1))
    cv.vline(44, 4, 27, c("ink", 0))

    # 2) Upper Hutch Body & Two Deep Recessed Apothecary Shelves (x=3..42, y=7..27)
    cv.rect(3, 7, 42, 27, c("darkwood", 0))
    # Left & right carved oak stiles + center divider
    for sx in (3, 4, 22, 41, 42):
        cv.vline(sx, 7, 27, c("wood", 3 if sx in (4, 22, 41) else 1))
    cv.vline(3, 7, 27, c("ink", 0))

    # Backboards with subtle vertical beadboard tongue-and-groove (darkwood 1..2)
    for y in range(8, 27):
        for x in range(5, 41):
            if x == 22:
                continue
            cv.set(x, y, c("darkwood", 1 if x % 3 == 0 else 2))

    # Middle shelf (y=16..17) + lower shelf base (y=26..27)
    for sy in (16, 26):
        cv.hline(4, 41, sy, c("wood", 5))
        cv.hline(4, 41, sy + 1, c("darkwood", 1))

    # Stocked Apothecary Glass Jars & Wooden Sweet Boxes (calm ruby, amber, moss, cream, cha)
    # Top shelf (resting on y=15 -> y0=10)
    _draw_jar(cv, 6, 10, "brick")
    _draw_jar(cv, 11, 10, "orange")
    _draw_jar(cv, 16, 10, "moss")
    _draw_jar(cv, 24, 10, "cream")
    _draw_jar(cv, 29, 10, "pink")
    _draw_jar(cv, 35, 10, "cha")

    # Second shelf (resting on y=25 -> y0=20)
    # Stacked honeyed biscuit tins on left (x=6..14, y=21..25)
    cv.rect(6, 23, 10, 25, c("cha", 4))
    cv.hline(6, 10, 23, c("cha", 6))
    cv.rect(11, 23, 15, 25, c("brick", 3))
    cv.hline(11, 15, 23, c("brick", 5))
    cv.rect(8, 20, 13, 22, c("midori", 3))
    cv.hline(8, 13, 20, c("cream", 5))
    _draw_jar(cv, 16, 20, "orange")
    # Ribboned cream sweet box + jars on right
    cv.rect(24, 21, 29, 25, c("cream", 4))
    cv.vline(26, 21, 25, c("brick", 3))
    cv.hline(24, 29, 21, c("cream", 6))
    _draw_jar(cv, 31, 20, "moss")
    _draw_jar(cv, 36, 20, "brick")

    # 3) Projecting 3/4 Oak Countertop Plane (x=2..45, y=28..33)
    cv.frame(2, 28, 45, 33, c("ink", 0))
    cv.rect(3, 29, 43, 31, c("cedar", 4))
    cv.hline(3, 43, 31, c("cedar", 5))  # bright 3/4 front counter lip
    cv.hline(3, 43, 32, c("wood", 3))   # counter bullnose edge
    # East side depth of counter
    cv.vline(44, 29, 32, c("wood", 2))

    # Antique Brass Counter Balance Scale in center (x=19..27, y=24..30)
    cv.hline(21, 25, 30, c("cha", 3))   # scale base on counter
    cv.vline(23, 25, 29, c("cha", 5))   # central brass pillar
    cv.hline(19, 27, 25, c("yellow", 4))  # balance beam
    cv.hline(18, 20, 28, c("cha", 6))   # left brass weighing pan
    cv.set(19, 27, c("pink", 4))        # bonbons on pan
    cv.hline(26, 28, 28, c("cha", 6))   # right brass pan
    cv.set(27, 27, c("cha", 4))         # brass weight

    # Bell jar on left counter (x=7..12, y=25..30)
    cv.rect(8, 26, 11, 29, c("coolwhite", 4))
    cv.set(8, 26, c("white", 6))
    cv.rect(9, 28, 10, 29, c("brick", 4))
    cv.hline(7, 12, 30, c("wood", 2))

    # 4) Carved Apothecary Drawer Base (x=3..44, y=34..46) + Bracket Feet
    cv.rect(3, 34, 43, 45, c("wood", 2))
    cv.vline(3, 34, 46, c("ink", 0))
    cv.rect(43, 34, 44, 45, c("darkwood", 1))  # 3/4 east side return
    cv.vline(45, 34, 45, c("ink", 0))

    # 3 columns x 2 rows of warm walnut/cedar apothecary drawers
    for row_y in (35, 40):
        for col_x in (5, 18, 31):
            dw_x1 = col_x + 10
            cv.rect(col_x, row_y, dw_x1, row_y + 3, c("wood", 4))
            cv.hline(col_x, dw_x1, row_y, c("cedar", 5))
            cv.hline(col_x, dw_x1, row_y + 3, c("darkwood", 1))
            cv.vline(col_x + 10, row_y, row_y + 3, c("darkwood", 2))
            # Brass cup pull + tiny cream label card
            cv.hline(col_x + 4, col_x + 6, row_y + 2, c("cha", 5))
            cv.hline(col_x + 4, col_x + 6, row_y + 1, c("cream", 5))

    # Grounded plinth molding & bracket feet (y=45..47)
    cv.hline(3, 44, 45, c("darkwood", 1))
    cv.rect(3, 46, 9, 47, c("ink", 0))
    cv.rect(4, 46, 8, 46, c("darkwood", 2))
    cv.rect(38, 46, 44, 47, c("ink", 0))
    cv.rect(39, 46, 43, 46, c("darkwood", 1))
    cv.hline(10, 37, 46, c("ink", 1))  # grounded shadow under apron

    cv.save("wz-v2-in-candy-shelves.png")


def build_candy_table() -> None:
    """
    8. wz-v2-in-candy-table.png (48x32, 3x2 tiles)
    3/4 warm oak shop display table (wood/darkwood visible tabletop plane + turned legs)
    draped in a calm cream & muted-rose runner, topped with wooden sweet trays,
    glass bell-jars & ribboned gift boxes.
    """
    cv = Canvas(48, 32)

    # Under-table floor shadow & lower wooden stretcher shelf (y=24..30)
    cv.hline(7, 41, 30, c("ink", 1))
    cv.rect(8, 25, 39, 27, c("darkwood", 2))
    cv.hline(8, 39, 25, c("wood", 3))
    # Two woven storage baskets on lower shelf (x=13..21 and x=26..34, y=22..25)
    for bx0 in (13, 26):
        for y in range(22, 26):
            for x in range(bx0, bx0 + 9):
                cv.set(x, y, c("straw", 3 if (x + y) % 2 == 0 else 2))

    # Turned Oak Table Legs (front-left x=5..7, front-right x=40..42, rear legs x=9..10, 37..38)
    for lx in (5, 40):
        cv.rect(lx, 21, lx + 2, 30, c("darkwood", 1))
        cv.vline(lx + 1, 21, 29, c("wood", 4 if lx == 5 else 3))
        cv.hline(lx, lx + 2, 24, c("cedar", 4))  # turned ring detail
        cv.hline(lx, lx + 2, 30, c("ink", 0))

    # Visible 3/4 Warm Oak Tabletop Plane (x=3..44, y=7..20)
    cv.frame(3, 7, 44, 18, c("ink", 0))
    for y in range(8, 18):
        for x in range(4, 43):
            plank = (y - 8) % 4 == 0
            if plank:
                cv.set(x, y, c("wood", 3))
            else:
                cv.set(x, y, c("cedar", 4 if x < 36 else 3))
    # Bright 3/4 front tabletop bevel + carved oak apron (y=18..21)
    cv.hline(4, 43, 17, c("cedar", 5))
    cv.rect(4, 18, 43, 20, c("wood", 3))
    cv.hline(4, 43, 20, c("darkwood", 1))
    cv.vline(43, 8, 20, c("darkwood", 2))  # 3/4 east side return
    cv.vline(44, 8, 20, c("ink", 0))

    # Calm Cream & Muted-Rose Linen Table Runner across center (x=16..31, y=7..23)
    for y in range(7, 23):
        for x in range(16, 32):
            is_border = x in (16, 31)
            is_inner_stripe = x in (18, 29)
            is_drop = y >= 18
            if y == 22:
                # Subtle scalloped fringe edge of runner overhang
                cv.set(x, y, c("cream", 4) if x % 2 == 0 else c("brick", 3))
            elif is_border:
                cv.set(x, y, c("brick", 2 if is_drop else 3))
            elif is_inner_stripe:
                cv.set(x, y, c("pink", 2 if is_drop else 3))
            else:
                cv.set(x, y, c("cream", 3 if is_drop else 5))

    # Item 1 (Left, x=6..14, y=8..15): Compartmented oak sweet tray with truffles & fudge
    cv.frame(6, 9, 14, 15, c("darkwood", 1))
    cv.rect(7, 10, 13, 14, c("wood", 2))
    cv.vline(10, 10, 14, c("wood", 4))
    cv.hline(7, 13, 12, c("wood", 4))
    # Truffles inside compartments
    cv.rect(8, 10, 9, 11, c("orange", 4))
    cv.rect(11, 10, 12, 11, c("brick", 4))
    cv.rect(8, 13, 9, 14, c("cream", 5))
    cv.rect(11, 13, 12, 14, c("moss", 4))

    # Item 2 (Center, x=19..28, y=3..15): Tall Glass Bell-Jar on Wooden Pedestal Stand
    cv.hline(20, 27, 15, c("darkwood", 1))
    cv.hline(22, 25, 14, c("wood", 4))
    cv.hline(19, 28, 13, c("cedar", 5))  # cake stand platter
    # Glass dome (x=20..27, y=4..12) + brass/glass knob at (23..24, y=3)
    cv.hline(23, 24, 3, c("kawara", 4))
    for y in range(4, 13):
        inset = 1 if y <= 5 else 0
        gx0, gx1 = 20 + inset, 27 - inset
        for x in range(gx0, gx1 + 1):
            if y == 4:
                cv.set(x, y, c("kawara", 4))
            elif x == gx0:
                cv.set(x, y, c("kawara", 4) if y == 5 else c("white", 6))
            elif x == gx1:
                cv.set(x, y, c("glass", 2))
            elif y >= 9:
                # Mound of pastel sugared almonds & tarts inside bell-jar
                col_s = ("pink", "cream", "orange", "moss")[(x + y) % 4]
                cv.set(x, y, c(col_s, 4))
            else:
                cv.set(x, y, c("glass", 5 if (x + y) % 4 == 0 else 4))

    # Item 3 (Right, x=33..41, y=7..15): Stacked Cream & Dusty-Rose Ribboned Gift Boxes
    # Bottom box (x=33..41, y=11..15)
    cv.frame(33, 11, 41, 15, c("darkwood", 1))
    cv.rect(34, 12, 40, 14, c("cream", 5))
    cv.hline(34, 40, 12, c("cream", 6))
    cv.vline(37, 11, 15, c("brick", 4))  # vertical ribbon
    # Top smaller box (x=34..40, y=8..11) + bow at y=7
    cv.frame(34, 8, 40, 11, c("brick", 2))
    cv.rect(35, 9, 39, 10, c("pink", 4))
    cv.vline(37, 8, 11, c("cha", 5))
    cv.set(36, 7, c("cha", 5))
    cv.set(38, 7, c("cha", 5))

    cv.save("wz-v2-in-candy-table.png")


def build_infirmary_bed() -> None:
    """
    9. wz-v2-in-infirmary-bed.png (32x48, 2x3 tiles)
    Grounded 3/4 wrought-iron & brass hospital bed:
    - Arched iron headboard/footboard (steel/tarmac with bronze finials)
    - Plumped pillow & neatly folded warm cream/linen sheet
    - Soft grey-blue wool blanket (kawara/coolwhite/stone subtle 3/4 shading — NOT blinding flat white!).
    """
    cv = Canvas(32, 48)

    # Under-bed ground shadow (x=5..27, y=43..46)
    cv.rect(6, 43, 26, 45, c("ink", 1))
    cv.hline(5, 27, 46, c("ink", 0))

    # 1) Arched Wrought-Iron & Aged-Brass Headboard (x=4..27, y=2..14)
    # Corner iron posts (x=4..5 and x=26..27) + aged-bronze ball finials (y=2..3)
    for px0 in (4, 26):
        cv.rect(px0, 4, px0 + 1, 15, c("steel", 2))
        cv.vline(px0 + 1, 4, 15, c("tarmac", 0))
        # Bronze finial
        cv.rect(px0, 2, px0 + 1, 3, c("cha", 5))
        cv.set(px0, 2, c("yellow", 4))

    # Arched top rail of headboard
    for x in range(6, 26):
        arch_y = 3 if 10 <= x <= 21 else 4
        cv.set(x, arch_y, c("steel", 3))
        cv.set(x, arch_y + 1, c("tarmac", 0))
    cv.hline(6, 25, 8, c("steel", 2))
    # Vertical iron spindles with tiny bronze collars
    for sx in range(8, 25, 3):
        top_y = 4 if 10 <= sx <= 21 else 5
        cv.vline(sx, top_y, 11, c("steel", 2))
        cv.set(sx, 8, c("cha", 5))

    # 2) 3/4 Mattress Side Frame & Plumped Linen Pillow (x=5..26, y=10..17)
    cv.rect(5, 11, 26, 41, c("ink", 0))
    # Plumped warm cream/kinari pillow (x=7..24, y=10..16)
    cv.frame(7, 10, 24, 16, c("kinari", 1))
    for y in range(11, 16):
        for x in range(8, 24):
            if y == 11 and x < 21:
                cv.set(x, y, c("cream", 6))
            elif y == 15 or x >= 22:
                cv.set(x, y, c("kinari", 2))  # soft 3/4 pillow shadow
            elif y == 13 and 12 <= x <= 19:
                cv.set(x, y, c("kinari", 3))  # gentle pillow dimple crease
            else:
                cv.set(x, y, c("cream", 5))

    # 3) Folded Warm Cream Linen Top-Sheet Turnover (x=6..25, y=17..22)
    for y in range(17, 22):
        for x in range(6, 26):
            is_right_drop = x >= 24
            if y == 17:
                cv.set(x, y, c("cream", 6 if not is_right_drop else 4))
            elif y == 20:
                # Subtle St. Mungo / Hospital Wing woven terracotta-red stripe on linen cuff
                cv.set(x, y, c("brick", 3 if not is_right_drop else 2))
            elif y == 21:
                cv.set(x, y, c("kinari", 2))  # fold shadow onto wool blanket
            else:
                cv.set(x, y, c("cream", 5 if not is_right_drop else 3))

    # 4) Soft Grey-Blue Quilted Wool Blanket (x=6..25, y=22..39) — calm Beodeul 3/4 volume!
    for y in range(22, 39):
        for x in range(6, 26):
            # 3/4 mattress curvature: left-center crown lit, right side (x=23..25) drops down into shade
            if x >= 24:
                shade = 2
            elif x == 23 or y >= 37:
                shade = 3
            elif 8 <= x <= 18 and y <= 33:
                shade = 5
            else:
                shade = 4
            # Subtle woven wool blanket check/rib without noise
            if (y - 22) % 5 == 0 and shade > 2:
                shade -= 1
            cv.set(x, y, c("kawara", shade))

    # East side iron bed rail shadow (x=27, y=14..42)
    cv.vline(27, 14, 42, c("ink", 0))

    # 5) Arched Wrought-Iron & Bronze Footboard Overlapping Foot of Bed (x=4..27, y=34..47)
    for px0 in (4, 26):
        cv.rect(px0, 36, px0 + 1, 46, c("steel", 2))
        cv.vline(px0 + 1, 36, 46, c("tarmac", 0))
        # Bronze finial on footboard post
        cv.rect(px0, 34, px0 + 1, 35, c("cha", 5))
        cv.set(px0, 34, c("yellow", 4))
        # Brass caster wheel at bottom (y=47)
        cv.set(px0, 47, c("cha", 4))
        cv.set(px0 + 1, 47, c("ink", 0))

    # Footboard top & bottom rails + vertical iron spindles (showing blanket behind!)
    cv.hline(6, 25, 36, c("steel", 3))
    cv.hline(6, 25, 37, c("tarmac", 0))
    cv.hline(6, 25, 42, c("steel", 2))
    cv.hline(6, 25, 43, c("ink", 0))
    for sx in range(7, 25):
        if (sx - 7) % 3 == 0:
            cv.vline(sx, 38, 41, c("steel", 2))
            cv.set(sx, 39, c("cha", 5))
        else:
            # Cream mattress ticking / dark iron frame glimpsed between footboard spindles
            cv.vline(sx, 39, 41, c("cream", 3 if sx < 22 else 2))

    cv.save("wz-ogv2-in-infirmary-temp.png" if False else "wz-v2-in-infirmary-bed.png")


def build_house_hourglass_pedestal() -> None:
    """
    10. wz-ogv2-house-hourglass-pedestal.png (48x48, 3x3 tiles)
    Gothic carved limestone & aged bronze 4-house point hourglass monument:
    - Stepped 3/4 stone base & gothic canopy (stone/concrete/tarmac)
    - Aged-bronze pillars (cha/wood — NO bright yellow/black hazard stripes!)
    - 4 crystal glass bulbs with ruby/emerald/cobalt/amber gem sand.
    """
    cv = Canvas(48, 48)

    # 1) 3/4 Carved Gothic Limestone Canopy (x=5..42, y=2..13)
    # Central gothic stone finial & carved cresting (NO hazard stripes!)
    cv.rect(19, 2, 28, 4, c("stone", 4))
    cv.hline(20, 27, 2, c("stone", 6))
    cv.set(23, 1, c("cha", 5))
    cv.set(24, 1, c("cha", 4))
    for fx in (9, 16, 31, 38):
        cv.vline(fx, 3, 4, c("stone", 5))

    # Visible 3/4 flat limestone canopy roof plane (x=5..42, y=5..8)
    cv.frame(5, 5, 42, 12, c("ink", 0))
    cv.rect(6, 6, 40, 8, c("stone", 5))
    cv.hline(6, 40, 8, c("stone", 6))  # front top edge catch-light
    cv.vline(41, 6, 12, c("stone", 2))  # 3/4 east side return

    # Molded limestone cornice + aged-bronze fillet (y=9..12, solid calm stone & bronze, zero stripes!)
    cv.hline(6, 40, 9, c("stone", 3))
    cv.hline(6, 40, 10, c("cha", 4))
    cv.hline(6, 40, 11, c("stone", 2))
    cv.hline(6, 41, 12, c("ink", 0))

    # 2) Recessed Dark Slate Niche + 5 Aged-Bronze Gothic Colonnettes (x=6..41, y=13..34)
    cv.rect(6, 13, 41, 34, c("kuro", 0))
    cv.vline(41, 13, 34, c("ink", 0))

    # 5 fluted aged-bronze pillars at x=6..7, 15..16, 23..24, 31..32, 39..40
    pillar_xs = (6, 15, 23, 31, 39)
    for px0 in pillar_xs:
        for y in range(13, 35):
            if y in (13, 14, 23, 33, 34):
                # Bronze capital, central annulet ring, and base collar
                cv.set(px0, y, c("cha", 6))
                cv.set(px0 + 1, y, c("cha", 4))
            else:
                cv.set(px0, y, c("cha", 4))
                cv.set(px0 + 1, y, c("cha", 2))
    cv.vline(5, 13, 34, c("ink", 0))

    # 3) Four Tall Crystal Hourglass Bulbs (Ruby, Emerald, Cobalt, Amber) in bays y=14..33
    houses = [
        (8, "red", "brick"),       # Gryffindor Ruby
        (17, "green", "teal"),     # Slytherin Emerald
        (25, "blue", "glass"),     # Ravenclaw Sapphire
        (33, "orange", "yellow"),  # Hufflepuff Topaz
    ]
    for bx0, gem_r, spark_r in houses:
        # Bronze top & bottom bulb caps (width 6: bx0..bx0+5)
        cv.hline(bx0, bx0 + 5, 14, c("cha", 5))
        cv.hline(bx0, bx0 + 5, 33, c("cha", 5))
        # Gothic stone arch spandrel at y=15
        cv.set(bx0, 15, c("stone", 2))
        cv.set(bx0 + 5, 15, c("stone", 2))

        # Upper bulb (y=15..22, narrowing at y=21..22) + Waist (y=23..24) + Lower bulb (y=25..32)
        for y in range(15, 33):
            if y in (22, 25):
                gx0, gx1 = bx0 + 1, bx0 + 4
            elif y in (23, 24):
                gx0, gx1 = bx0 + 2, bx0 + 3
            else:
                gx0, gx1 = bx0, bx0 + 5

            for x in range(gx0, gx1 + 1):
                is_left_wall = (x == gx0)
                is_right_wall = (x == gx1)
                if is_left_wall:
                    cv.set(x, y, c("coolwhite", 5 if y not in (23, 24) else 4))
                elif is_right_wall:
                    cv.set(x, y, c("glass", 3))
                else:
                    # Interior of crystal bulb
                    if 19 <= y <= 22:
                        # Remaining upper gem sand funnel
                        cv.set(x, y, c(gem_r, 4 if x == gx0 + 1 else 3))
                    elif y in (23, 24):
                        # Falling gem stream at waist
                        cv.set(x, y, c(spark_r, 4))
                    elif y >= 28 or (y == 27 and x in (bx0 + 2, bx0 + 3)):
                        # Lower heaped house-point gem mound!
                        if y == 29 and x == bx0 + 2:
                            cv.set(x, y, c(spark_r, 5))  # facet glint
                        else:
                            cv.set(x, y, c(gem_r, 4 if x <= bx0 + 2 else 2))
                    else:
                        # Calm dark crystal void behind glass
                        cv.set(x, y, c("glass", 1))

    # 4) Carved Limestone Frieze + 4 Miniature House Shields (x=5..42, y=35..38)
    cv.rect(5, 35, 42, 38, c("stone", 2))
    cv.hline(5, 41, 35, c("stone", 5))
    cv.vline(5, 35, 38, c("ink", 0))
    cv.vline(42, 35, 38, c("ink", 0))
    for bx0, gem_r, _ in houses:
        cv.rect(bx0 + 1, 36, bx0 + 4, 37, c(gem_r, 3))
        cv.set(bx0 + 1, 36, c(gem_r, 4))

    # 5) Two Stepped 3/4 Carved Limestone Plinth Tiers (y=39..42 and y=43..46)
    # Upper step (x=4..43, y=39..42)
    cv.frame(4, 39, 43, 42, c("ink", 0))
    cv.hline(5, 41, 39, c("stone", 6))  # 3/4 horizontal top plane of step 1
    cv.hline(5, 41, 40, c("stone", 5))
    cv.hline(5, 41, 41, c("stone", 3))  # front vertical riser of step 1
    cv.vline(42, 39, 41, c("stone", 2))  # east return
    for jx in (14, 24, 34):
        cv.vline(jx, 40, 41, c("stone", 2))

    # Lower broad step (x=2..45, y=43..46) + grounded shadow line y=47
    cv.frame(2, 43, 45, 46, c("ink", 0))
    cv.hline(3, 43, 43, c("stone", 6))  # 3/4 horizontal top plane of step 2
    cv.hline(3, 43, 44, c("stone", 4))
    cv.hline(3, 43, 45, c("stone", 2))  # front vertical riser of step 2
    cv.vline(44, 43, 45, c("stone", 1))
    for jx in (11, 21, 31, 39):
        cv.vline(jx, 44, 45, c("stone", 1))
    cv.hline(3, 45, 47, c("ink", 1))

    cv.save("wz-ogv2-house-hourglass-pedestal.png")


def _draw_standing_candelabrum(cv: Canvas, cx: int, y_base: int) -> None:
    """Grounded 3-branch brass floor candelabrum resting physically on the hearth/floor (zero floating dots!)."""
    # Tripod brass base on floor (y_base-1 .. y_base)
    cv.hline(cx - 2, cx + 2, y_base, c("ink", 0))
    cv.hline(cx - 2, cx + 2, y_base - 1, c("cha", 4))
    cv.set(cx, y_base - 2, c("cha", 5))
    # Brass stem rising from base up to branches
    cv.vline(cx, y_base - 13, y_base - 2, c("cha", 5))
    cv.set(cx, y_base - 8, c("yellow", 4))  # turned brass knop
    # Curved 3-candle brass arms (cx-3..cx+3)
    cv.hline(cx - 3, cx + 3, y_base - 12, c("cha", 5))
    cv.set(cx - 3, y_base - 13, c("cha", 6))
    cv.set(cx, y_base - 14, c("cha", 6))
    cv.set(cx + 3, y_base - 13, c("cha", 4))
    # 3 cream wax tapers + attached warm candle flames (zero detached pixels!)
    for tx, ty_top in ((cx - 3, y_base - 16), (cx, y_base - 17), (cx + 3, y_base - 16)):
        cv.vline(tx, ty_top, y_base - 14, c("cream", 4))
        cv.set(tx, y_base - 14, c("cream", 2))
        cv.set(tx, ty_top - 1, c("yellow", 5))
        cv.set(tx, ty_top - 2, c("orange", 4))


def build_floating_candelabra_hearth() -> None:
    """
    11. wz-ogv2-floating-candelabra-hearth.png (48x48, 3x3 tiles)
    Deep 3/4 carved Scottish stone castle fireplace:
    - Dressed stone chimney breast + carved house crest above
    - Visible 3/4 mantelpiece top plane (stone/wood)
    - Recessed dark firebox with warm emerald-amber magical hearth fire (zero floating dots!)
    - Wrought-iron grate & grounded standing brass candelabra.
    """
    cv = Canvas(48, 48)

    # 1) Upper Carved Castle Stone Chimney Breast (x=10..37, y=2..16) + 2px East Return (x=38..39)
    cv.frame(10, 2, 38, 16, c("ink", 0))
    for y in range(3, 16):
        ry = (y - 3) % 4
        stag = ((y - 3) // 4 % 2) * 3
        for x in range(11, 37):
            if ry == 3 or (x + stag) % 7 == 0:
                cv.set(x, y, c("stone", 1))
            else:
                cv.set(x, y, c("stone", 4 if x < 30 else 3))
    cv.hline(11, 36, 3, c("stone", 5))
    cv.vline(37, 3, 16, c("stone", 2))
    cv.vline(38, 3, 16, c("ink", 0))

    # Carved 4-House Heraldic Crest Shield inset into overmantel (x=19..28, y=5..14)
    cv.frame(19, 5, 28, 13, c("cha", 4))
    cv.hline(20, 27, 14, c("cha", 3))
    cv.rect(20, 6, 23, 9, c("brick", 3))    # Gryffindor quarter
    cv.rect(24, 6, 27, 9, c("midori", 3))   # Slytherin quarter
    cv.rect(20, 10, 23, 12, c("yellow", 3)) # Hufflepuff quarter
    cv.rect(24, 10, 27, 12, c("navy", 3))   # Ravenclaw quarter
    cv.vline(23, 6, 12, c("cha", 5))
    cv.hline(20, 27, 9, c("cha", 5))

    # 2) Deep Projecting 3/4 Oak & Limestone Mantelpiece (x=5..42, y=17..22)
    cv.frame(5, 17, 42, 22, c("ink", 0))
    # Visible 3/4 horizontal mantel top plane (y=18..19)
    cv.hline(6, 40, 18, c("wood", 4))
    cv.hline(6, 40, 19, c("cedar", 5))  # bright front lip of mantel plane!
    # Molded mantel fascia & corbel shadow (y=20..21)
    cv.hline(6, 40, 20, c("wood", 3))
    cv.hline(6, 40, 21, c("darkwood", 1))
    cv.vline(41, 18, 21, c("darkwood", 2))  # 3/4 east side depth

    # Mantelpiece curiosities sitting ON the 3/4 top plane (y=14..18)
    # Stacked leather books on left (x=8..13, y=15..18)
    cv.rect(8, 17, 13, 18, c("brick", 3))
    cv.rect(9, 15, 13, 16, c("navy", 3))
    cv.set(12, 17, c("cream", 5))
    # Emerald Floo-powder jar (x=15..17, y=15..18)
    cv.rect(15, 16, 17, 18, c("teal", 3))
    cv.set(15, 16, c("coolwhite", 5))
    cv.set(16, 15, c("wood", 4))
    # Aged-brass goblet / hourglass on right (x=32..35, y=14..18)
    cv.rect(32, 14, 35, 16, c("cha", 5))
    cv.vline(33, 17, 18, c("cha", 4))
    cv.hline(32, 35, 18, c("cha", 5))

    # 3) Heavy Carved Stone Jambs + Arched Recessed Firebox (x=6..41, y=23..41)
    cv.frame(6, 23, 41, 41, c("ink", 0))
    for y in range(23, 42):
        for x in range(7, 40):
            #Stone blocks with mortar
            if (y - 23) % 4 == 3:
                cv.set(x, y, c("stone", 1))
            else:
                cv.set(x, y, c("stone", 4 if x < 14 else (3 if x < 34 else 2)))
    # Fluted gothic pilasters on left (x=8..11) and right (x=35..38) jambs
    for px in (9, 11, 35, 37):
        cv.vline(px, 25, 40, c("stone", 2))
    cv.vline(40, 23, 41, c("stone", 1))  # 3/4 east return

    # Deep Dark Arched Firebox Opening (x=14..33, y=25..41)
    for y in range(25, 42):
        arch_inset = 3 if y == 25 else (2 if y == 26 else (1 if y == 27 else 0))
        fx0, fx1 = 14 + arch_inset, 33 - arch_inset
        for x in range(fx0, fx1 + 1):
            if x == fx0 or y == 25:
                # 3/4 inner firebox stone thickness visible on left/arch!
                cv.set(x, y, c("stone", 2))
            else:
                cv.set(x, y, c("ink", 0))
                if (x + y) % 5 == 0 and y < 36:
                    cv.set(x, y, c("kuro", 1))  # subtle soot brick texture

    # 4) Cohesive Emerald-Amber Magical Hearth Fire + Logs + Wrought-Iron Grate (NO floating dots!)
    # Charred oak logs at y=38..40
    cv.rect(17, 38, 30, 40, c("darkwood", 1))
    cv.hline(18, 29, 38, c("wood", 3))
    # Glowing amber-emerald embers under grate (y=40..41)
    for x in range(18, 30):
        cv.set(x, 41, c("orange" if x % 2 == 0 else "teal", 4))

    # Connected multi-tongue flame silhouette (x=17..30, y=28..38)
    flame_heights = {
        17: 35, 18: 33, 19: 31, 20: 32, 21: 29, 22: 28, 23: 27,
        24: 29, 25: 28, 26: 30, 27: 32, 28: 31, 29: 34, 30: 36,
    }
    for x, y_top in flame_heights.items():
        for y in range(y_top, 39):
            depth = y - y_top
            dist_c = abs(x - 23.5)
            # Warm golden-amber heart at bottom-center, magical emerald-teal outer tongues!
            if y >= 35 and dist_c <= 3.5:
                col = c("yellow", 5) if y >= 36 else c("orange", 4)
            elif depth >= 4 and dist_c <= 4.5:
                col = c("green", 5) if y >= 35 else c("teal", 4)
            elif depth >= 2:
                col = c("green", 3)
            else:
                col = c("teal", 2)
            cv.set(x, y, col)

    # Wrought-iron fire basket grate in front of lower flames (x=16..31, y=35..41)
    cv.vline(16, 34, 41, c("steel", 3))
    cv.vline(31, 34, 41, c("steel", 2))
    cv.hline(16, 31, 37, c("steel", 2))
    cv.hline(16, 31, 39, c("tarmac", 1))
    for gx in (19, 22, 25, 28):
        cv.vline(gx, 36, 40, c("tarmac", 0))

    # 5) Projecting 3/4 Stone Hearth Slab (x=2..45, y=42..46) + Standing Brass Candelabra
    cv.frame(2, 42, 45, 46, c("ink", 0))
    cv.hline(3, 43, 42, c("stone", 6))  # 3/4 horizontal hearth top plane
    cv.hline(3, 43, 43, c("stone", 5))
    cv.hline(3, 43, 44, c("stone", 3))  # front stone edge
    cv.hline(3, 43, 45, c("stone", 2))
    cv.vline(44, 42, 45, c("stone", 1))
    for jx in (12, 24, 35):
        cv.vline(jx, 44, 45, c("stone", 1))
    cv.hline(3, 45, 47, c("ink", 1))

    # Flanking grounded standing 3-branch brass candelabra on hearth corners (x=6 and x=41, base y=43)
    _draw_standing_candelabrum(cv, cx=6, y_base=43)
    _draw_standing_candelabrum(cv, cx=41, y_base=43)

    cv.save("wz-ogv2-floating-candelabra-hearth.png")


def build_sorting_lectern_owl() -> None:
    """
    12. wz-ogv2-sorting-lectern-owl.png (48x48, 3x3 tiles)
    Grounded 3/4 stepped stone dais (stone/concrete with burgundy carpet runner up the center)
    crowned by a sculpted aged-bronze eagle/owl wings lectern (cha/wood, warm metallic highlights
    — NOT flat bright yellow!) holding an open illuminated tome.
    """
    cv = Canvas(48, 48)

    # 1) Grounded 3/4 Stepped Limestone Dais (Upper deck y=28..37, Lower step y=38..46)
    # Upper stone dais platform (x=6..41, y=28..37)
    cv.frame(6, 28, 41, 37, c("ink", 0))
    for y in range(29, 35):
        for x in range(7, 40):
            # 3/4 horizontal stone dais floor plane!
            cv.set(x, y, c("stone", 5 if (x + y) % 7 != 0 else 4))
    cv.hline(7, 40, 34, c("stone", 6))  # front top edge highlight of upper dais
    # Front vertical riser of upper dais (y=35..37)
    cv.hline(7, 40, 35, c("stone", 3))
    cv.hline(7, 40, 36, c("stone", 2))
    cv.vline(40, 29, 36, c("stone", 2))  # east return

    # Lower broad stone step (x=3..44, y=38..46)
    cv.frame(3, 38, 44, 46, c("ink", 0))
    for y in range(39, 42):
        for x in range(4, 43):
            # 3/4 horizontal top plane of lower step!
            cv.set(x, y, c("stone", 5 if y < 41 else 6))
    # Front vertical riser of lower step (y=42..45)
    cv.hline(4, 43, 42, c("stone", 3))
    cv.hline(4, 43, 43, c("stone", 3))
    cv.hline(4, 43, 44, c("stone", 2))
    cv.hline(4, 43, 45, c("stone", 1))
    cv.vline(43, 39, 45, c("stone", 1))
    for jx in (11, 36):
        cv.vline(jx, 35, 36, c("stone", 1))
        cv.vline(jx, 42, 45, c("stone", 1))
    cv.hline(4, 44, 47, c("ink", 1))

    # 2) Burgundy & Aged-Gold Ceremonial Carpet Runner Up Center of Dais (x=16..31, y=28..46)
    for y in range(28, 46):
        is_riser = y in (35, 36, 37, 42, 43, 44, 45)
        is_edge_fold = y in (34, 41)
        for x in range(16, 32):
            if x in (16, 31):
                cv.set(x, y, c("cha", 3 if is_riser else 5))  # woven aged-gold border
            elif x in (17, 30):
                cv.set(x, y, c("maple", 1 if is_riser else 2))
            else:
                if is_edge_fold:
                    cv.set(x, y, c("aka", 4))  # step nose catch-light on burgundy pile
                elif is_riser:
                    cv.set(x, y, c("maple", 1 if y in (37, 45) else 2))
                else:
                    cv.set(x, y, c("maple", 3 if (x + y) % 3 else 4))
    # Subtle gold fringe at bottom of carpet runner (y=45)
    for x in range(17, 31, 2):
        cv.set(x, 45, c("cha", 4))

    # 3) Grounded Brass & Stone Dais Torcheres on Rear Corners (x=9..11 and x=36..38, y=18..32)
    # 100% physically anchored to the upper stone dais (ZERO floating candles!)
    for tx in (10, 37):
        cv.hline(tx - 1, tx + 1, 32, c("ink", 0))
        cv.hline(tx - 1, tx + 1, 31, c("cha", 3))
        cv.vline(tx, 24, 30, c("cha", 4))
        cv.hline(tx - 1, tx + 1, 24, c("cha", 5))  # drip pan
        cv.vline(tx - 1, 20, 23, c("cream", 5))    # lit left wax pillar
        cv.vline(tx, 20, 23, c("cream", 2))        # shaded right wax edge
        cv.set(tx, 19, c("yellow", 5))
        cv.set(tx, 18, c("orange", 4))

    # 4) Molded Dark-Walnut & Aged-Bronze Lectern Pedestal (x=18..29, y=22..33)
    cv.frame(18, 29, 29, 33, c("ink", 0))
    cv.hline(19, 28, 30, c("cha", 5))
    cv.rect(19, 31, 28, 32, c("darkwood", 2))
    cv.rect(20, 23, 27, 29, c("darkwood", 2))
    cv.vline(20, 23, 29, c("ink", 0))
    cv.vline(27, 23, 29, c("ink", 0))
    cv.vline(21, 23, 29, c("wood", 4))
    cv.hline(20, 27, 26, c("cha", 4))  # bronze shaft band

    # 5) Sculpted Aged-Bronze Eagle/Owl Lectern Body & Sweeping Feathered Wings (x=11..36, y=10..24)
    # Sculpted bronze breast & talons gripping pedestal (x=20..27, y=17..23)
    for y in range(17, 24):
        for x in range(20, 28):
            if x in (20, 27):
                cv.set(x, y, c("wood", 1))
            else:
                feather = ((x + y) % 2 == 0)
                shade = 5 if (x <= 23 and feather) else (4 if x <= 24 else 3)
                cv.set(x, y, c("cha", shade))
    # Bronze talons on shaft collar (y=23)
    cv.set(21, 23, c("cha", 6))
    cv.set(26, 23, c("cha", 5))

    # Sweeping 3D Sculpted Aged-Bronze Wings (Left x=11..20, Right x=27..36, y=11..21)
    for dx in range(1, 10):
        # Wing top edge rises from y=15 near body to y=11 at outer wingtips; bottom tapers gracefully
        wy_top = 15 - (dx * 4) // 9
        wy_bot = 21 - (dx * 7) // 9
        # Left wing (sunlit warm bronze highlights)
        lx = 20 - dx
        for y in range(wy_top, wy_bot + 1):
            if y == wy_top:
                cv.set(lx, y, c("cha", 6 if dx < 8 else 5))  # metallic leading-edge catch-light
            elif y == wy_bot or dx == 9:
                cv.set(lx, y, c("darkwood", 1))
            else:
                # Diagonal primary feather layering in rich bronze (cha 3..5, never flat yellow!)
                f_band = (dx + y) % 3
                cv.set(lx, y, c("cha", 5 if f_band == 0 else (4 if f_band == 1 else 3)))
        # Right wing (cooler 3/4 shaded bronze)
        rx = 27 + dx
        for y in range(wy_top, wy_bot + 1):
            if y == wy_top:
                cv.set(rx, y, c("cha", 5 if dx < 7 else 4))
            elif y == wy_bot or dx == 9:
                cv.set(rx, y, c("darkwood", 0))
            else:
                f_band = (dx + y) % 3
                cv.set(rx, y, c("cha", 4 if f_band == 0 else (3 if f_band == 1 else 2)))

    # Sculpted Bronze Owl/Eagle Head in center (x=21..26, y=13..17)
    cv.rect(21, 13, 26, 17, c("cha", 4))
    cv.hline(21, 26, 13, c("cha", 6))  # sculpted brow ridge
    cv.set(22, 15, c("yellow", 5))     # left amber eye
    cv.set(25, 15, c("yellow", 4))     # right amber eye
    cv.vline(23, 15, 17, c("cha", 6))  # hooked bronze beak
    cv.vline(24, 15, 17, c("cha", 3))

    # 6) Slanted Dark-Walnut Book Rest + Open Illuminated Tome (x=14..33, y=5..13)
    # Book rest lip & leather cover edges
    cv.hline(13, 34, 12, c("darkwood", 1))
    cv.hline(14, 33, 11, c("aka", 2))
    cv.frame(15, 5, 32, 11, c("aka", 1))
    # Left & Right curved parchment pages (x=16..23 and x=24..31, y=6..10)
    for y in range(6, 11):
        for x in range(16, 32):
            if x in (23, 24):
                cv.set(x, y, c("cream", 2 if x == 24 else 3))  # central book gutter crease
            elif x < 23:
                cv.set(x, y, c("cream", 6 if y == 6 else 5))
            else:
                cv.set(x, y, c("cream", 5 if y == 6 else 4))
    # Illuminated rubricated initials & ink lines on open pages
    cv.rect(17, 7, 18, 8, c("brick", 4))
    cv.hline(19, 21, 7, c("stone", 2))
    cv.hline(17, 21, 9, c("stone", 2))
    cv.rect(26, 7, 27, 8, c("navy", 3))
    cv.hline(28, 30, 7, c("stone", 2))
    cv.hline(26, 30, 9, c("stone", 2))
    # Hanging burgundy & gold silk bookmark ribbon over owl's brow (x=23, y=11..14)
    cv.vline(23, 11, 13, c("brick", 4))
    cv.set(23, 14, c("cha", 5))

    cv.save("wz-ogv2-sorting-lectern-owl.png")


def build_all_indoor_props() -> None:
    build_candy_shelves()
    build_candy_table()
    build_infirmary_bed()
    build_house_hourglass_pedestal()
    build_floating_candelabra_hearth()
    build_sorting_lectern_owl()


if __name__ == "__main__":
    build_all_indoor_props()
    print("Built 6 indoor props successfully.")
