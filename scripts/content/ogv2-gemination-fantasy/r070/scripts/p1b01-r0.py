import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE_HEX = {
    "ink": ["#1a1226", "#2b203f", "#3d2f52"],
    "concrete": ["#3a3452", "#544c68", "#706a80", "#908a94", "#b0aaa6", "#cdc8ba", "#e6e2d0"],
    "pavement": ["#2a2640", "#403a56", "#5a546c", "#767084", "#948e98", "#b2aca8", "#cec8bc"],
    "asphalt": ["#1c1a2c", "#2a2838", "#3a3848", "#4c4a5a", "#615f6e", "#787684"],
    "steel": ["#1c1c2c", "#30303f", "#484a58", "#646874", "#848a92", "#a8aeb0", "#cdd2d0"],
    "tile": ["#1e2440", "#2c3858", "#3e5070", "#546a88", "#7088a0", "#92a8b8", "#b8c8d0"],
    "glass": ["#0e1630", "#162a4a", "#224868", "#346a86", "#5490a8", "#86b8c8", "#c4e0e4"],
    "white": ["#6e6a84", "#9490a4", "#b4b0be", "#d0ccd4", "#e4e0e2", "#f2eeea", "#fcfaf4"],
    "coolwhite": ["#5c6480", "#8088a0", "#a4acbe", "#c4cad6", "#dde2e8", "#eef2f2"],
    "cream": ["#5e4f5c", "#857466", "#ab9a78", "#cdbd92", "#e4d6a8", "#f2e8c4", "#faf3dc"],
    "kinari": ["#6e5a6a", "#94808a", "#b8a49e", "#d6c4b4", "#ecd6c6", "#f6ead8"],
    "stone": ["#2b203f", "#4a3a52", "#6d6363", "#928484", "#aa9a94", "#c4b8ac", "#dcd4c4"],
    "flagstone": ["#2a2a30", "#44443e", "#605f52", "#7e7c68", "#9c9a82", "#bab8a0"],
    "wood": ["#1e1420", "#33202a", "#4a2e2c", "#633f2e", "#7e5536", "#9b6f44", "#b88c5c"],
    "cedar": ["#3b2634", "#5a3b38", "#7a543e", "#9a7048", "#b88e5c", "#d2ac78", "#e6c898"],
    "darkwood": ["#140c14", "#22141c", "#331e22", "#462a28", "#5c3a30", "#744e3c"],
    "floorwood": ["#3c1e24", "#5c3020", "#804818", "#a4662c", "#c48a48", "#dcb070"],
    "rooftile": ["#2b203f", "#562945", "#7a3440", "#a04a38", "#c67832", "#e0a04c", "#ecdb95"],
    "brick": ["#2e1830", "#4a2236", "#6b2c2b", "#893437", "#a8503e", "#c47452", "#dc9c74"],
    "soil": ["#2a1a24", "#44282a", "#604034", "#7e5c44", "#9c7a5a", "#b89a78"],
    "straw": ["#3c3020", "#5f5230", "#857644", "#aa9c5c", "#cabe7c", "#e4dca4"],
    "foliage": ["#0e2024", "#163428", "#204c2c", "#2f6a36", "#4b8c3c", "#73b83e", "#a4d468"],
    "moss": ["#232a1c", "#3a4526", "#566432", "#768644", "#98a85e", "#bcc884"],
    "red": ["#3a1030", "#641a30", "#8e2a30", "#b84434", "#d86a44", "#ee9a6a"],
    "orange": ["#4a2028", "#783420", "#a85420", "#d07a2c", "#e8a448", "#f6cc7c"],
    "yellow": ["#4a3020", "#7a5420", "#aa8024", "#d4ac38", "#ecd060", "#f8eca0"],
    "green": ["#0e2a2c", "#164838", "#247048", "#3c9858", "#68bc74", "#a0dca0"],
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e0"],
    "navy": ["#0e1030", "#181c4c", "#262e6c", "#3a468c", "#5a68a8", "#8690c4"],
    "teal": ["#0c2a34", "#144a50", "#20706c", "#3c9888", "#6cbca0", "#a4dcc0"],
    "pink": ["#3c1c38", "#6a3050", "#984c6a", "#c47088", "#e09aa8", "#f4c8cc"],
    "maple": ["#2c1024", "#4c1428", "#701c2c", "#942c30", "#b44c3c", "#d07850"],
    "lawn": ["#163428", "#2f6a36", "#3d7b39", "#4b8c3c", "#5c9c3d", "#73b83e"],
    "earth": ["#604034", "#7e5c44", "#8d6b4f", "#9c7a5a", "#a98866", "#b89a78"],
    "tarmac": ["#2a2838", "#3a3848", "#434151", "#4c4a5a", "#565464", "#615f6e"],
    "lane": ["#6f6a7c", "#7c7786", "#85808d", "#8d8894", "#969199", "#a09ba1"],
    "kawara": ["#1b1a33", "#2a2c4a", "#3b4263", "#51597c", "#6a7592", "#8a94a8", "#adb3ba", "#d2d2cc"],
    "ibushi": ["#1f1c2e", "#302e42", "#464558", "#5f5f70", "#7c7d88", "#9c9ca0", "#bdbcb6", "#dcd9cc"],
    "kuro": ["#14121f", "#201e30", "#2f2e42", "#414257", "#575a6c", "#727685", "#949aa2", "#b9bdbc"],
    "cha": ["#24142a", "#3d1f30", "#5a2e33", "#77423a", "#95593f", "#b47a4c", "#d0a068", "#e8c890"],
    "midori": ["#12222c", "#1c3638", "#2a4e48", "#3d6a5a", "#588868", "#7ea67e", "#a8c49a", "#d0dcb8"],
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"],
}


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(r, g, b) for ramp in PAL.values() for (r, g, b, _) in ramp}


def put(px, x, y, color):
    if 0 <= x < 32 and 0 <= y < 32:
        px[x, y] = color


def hline(px, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        put(px, x, y, color)


def vline(px, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        put(px, x, y, color)


def rect_fill(px, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        hline(px, x0, x1, y, color)


def draw_hinged_pigment_chest():
    """32x32: Two scalloped halves of an oak chest open flat like a shell,
    exposing a cake of yellow pigment on one side and a red cake behind the brass front clasp."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    dwood = PAL["darkwood"]
    yel = PAL["yellow"]
    red = PAL["red"]
    straw = PAL["straw"]
    kuro = PAL["kuro"]
    asph = PAL["asphalt"]

    # Contact shadow under both scalloped halves
    hline(px, 3, 14, 27, asph[0])
    hline(px, 17, 28, 27, asph[0])
    hline(px, 4, 13, 28, kuro[0])
    hline(px, 18, 27, 28, kuro[0])
    put(px, 3, 28, asph[0])
    put(px, 14, 28, asph[0])
    put(px, 17, 28, asph[0])
    put(px, 28, 28, asph[0])
    hline(px, 6, 11, 29, asph[0])
    hline(px, 20, 25, 29, asph[0])

    # Column profile for left scalloped shell half (x = 1..15): (top_y, front_rim_y, base_y)
    # 3 distinct radial scallop lobes fanning out from the center spine
    left_prof = {
        1: (9, 14, 21),
        2: (7, 15, 24),
        3: (6, 16, 25),
        4: (5, 17, 26),
        5: (6, 17, 26),
        6: (6, 16, 25),   # scallop flute valley 1
        7: (5, 17, 26),
        8: (4, 17, 27),
        9: (4, 17, 27),
        10: (5, 17, 26),
        11: (6, 16, 25),  # scallop flute valley 2
        12: (5, 17, 26),
        13: (5, 17, 26),
        14: (6, 16, 25),
        15: (7, 15, 24),  # hinge spine
    }

    full_prof = {}
    for lx, vals in left_prof.items():
        full_prof[lx] = vals
        full_prof[31 - lx] = vals

    # Draw oak body (top plane + front fluted shell face) for both halves
    flute_valleys = {6, 11, 20, 25}
    lobe_left_highlights = {3, 4, 7, 8, 12, 17, 21, 22, 26}

    for x in range(1, 31):
        ty, ry, by = full_prof[x]
        is_right_half = x >= 16

        # Top plane oak rim fill
        for y in range(ty, ry + 1):
            if y == ty:
                put(px, x, y, wood[0])
            elif y == ty + 1:
                put(px, x, y, cedar[5] if not is_right_half else cedar[4])
            elif y == ry:
                put(px, x, y, wood[2] if not is_right_half else wood[1])
            elif y == ry - 1:
                put(px, x, y, cedar[4] if not is_right_half else wood[6])
            else:
                put(px, x, y, wood[6] if not is_right_half else wood[5])

        # Front vertical face (fluted scalloped oak chest walls)
        for y in range(ry + 1, by + 1):
            if y == by:
                put(px, x, y, wood[0])
            elif x in (1, 30) or (x == 2 and y >= by - 1) or (x == 29 and y >= by - 1):
                put(px, x, y, wood[0])
            elif x in (15, 16):
                # Central hinge seam between the two halves
                put(px, x, y, wood[1] if x == 15 else wood[0])
            elif x in flute_valleys:
                # Vertical scallop flute shadow groove
                put(px, x, y, wood[2] if not is_right_half else wood[1])
            else:
                # Lobe volume shading (top-left light -> brighter left of each lobe, darker bottom/right)
                if y == ry + 1:
                    c = wood[3] if not is_right_half else wood[2]
                elif y == by - 1:
                    c = wood[2] if not is_right_half else wood[1]
                elif x in lobe_left_highlights:
                    c = cedar[4] if not is_right_half else wood[6]
                elif x in (5, 10, 14, 19, 24, 28):
                    c = wood[4] if not is_right_half else wood[3]
                else:
                    c = wood[5] if not is_right_half else wood[4]
                put(px, x, y, c)

    # Outer side outlines & subtle horizontal oak grain accents
    vline(px, 1, 9, 21, wood[0])
    vline(px, 30, 9, 21, wood[0])
    put(px, 2, 8, wood[0])
    put(px, 29, 8, wood[0])
    for gx, gy in [(4, 21), (8, 23), (9, 20), (13, 22), (18, 21), (22, 24), (27, 20)]:
        put(px, gx, gy, wood[3])

    # Radial shell rib highlights on top oak rim
    for rx in (4, 8, 9, 13):
        ty = full_prof[rx][0]
        put(px, rx, ty + 2, cedar[5])
    for rx in (18, 22, 23, 27):
        ty = full_prof[rx][0]
        put(px, rx, ty + 2, cedar[4])

    # Central spine top seam
    vline(px, 15, 7, 15, wood[1])
    vline(px, 16, 7, 15, wood[0])

    # Two small brass butterfly hinges along the center spine
    for hy in (8, 13):
        hline(px, 14, 17, hy, yel[3])
        hline(px, 14, 17, hy + 1, yel[1])
        put(px, 14, hy, yel[5])
        put(px, 15, hy, yel[4])
        put(px, 16, hy, yel[2])

    # Recessed hollowed oak interior wells on both sides
    # Left well: x = 3..13, y = 7..14
    for x in range(3, 14):
        for y in range(7, 15):
            if (x == 3 and y in (7, 14)) or (x == 13 and y in (7, 14)):
                continue
            if y == 7 or x == 3:
                put(px, x, y, dwood[0])
            elif y == 8:
                put(px, x, y, dwood[1])
            else:
                put(px, x, y, dwood[2])

    # Right well: x = 18..28, y = 7..14
    for x in range(18, 29):
        for y in range(7, 15):
            if (x == 18 and y in (7, 14)) or (x == 28 and y in (7, 14)):
                continue
            if y == 7 or x == 18:
                put(px, x, y, dwood[0])
            elif y == 8:
                put(px, x, y, dwood[1])
            else:
                put(px, x, y, dwood[2])

    # LEFT CAKE: Molded cake of yellow pigment (x = 4..12, y = 8..14)
    for x in range(4, 13):
        for y in range(8, 15):
            if (x in (4, 12) and y in (8, 14)):
                continue
            # Outline / dark pan seating
            if y == 14 or x == 12 or (y == 8 and x in (4, 12)) or (y == 13 and x in (4, 12)):
                put(px, x, y, yel[0])
            elif y == 13 or x == 11:
                put(px, x, y, yel[2])
            elif y == 8 or x == 4:
                put(px, x, y, yel[5] if (x <= 9 and y <= 11) else yel[4])
            else:
                put(px, x, y, yel[4] if (x + y <= 18) else yel[3])
    # Pressed apothecary pigment cake stamp ridge inside yellow cake
    hline(px, 6, 9, 10, yel[5])
    put(px, 6, 11, yel[5])
    hline(px, 7, 10, 12, yel[2])
    put(px, 10, 11, yel[2])
    put(px, 8, 11, yel[3])

    # RIGHT CAKE: Molded cake of red pigment behind the brass front clasp (x = 19..27, y = 8..14)
    for x in range(19, 28):
        for y in range(8, 15):
            if (x in (19, 27) and y in (8, 14)):
                continue
            if y == 14 or x == 27 or (y == 8 and x in (19, 27)) or (y == 13 and x in (19, 27)):
                put(px, x, y, red[0])
            elif y == 13 or x == 26:
                put(px, x, y, red[1])
            elif y == 12 or x == 25:
                put(px, x, y, red[2])
            elif y == 8 or x == 19:
                put(px, x, y, red[5] if (x <= 24 and y <= 11) else red[4])
            else:
                put(px, x, y, red[4] if (x + y <= 33) else red[3])
    # Pressed pigment stamp detail inside red cake
    hline(px, 21, 24, 10, red[5])
    put(px, 21, 11, red[5])
    hline(px, 22, 25, 12, red[2])
    put(px, 23, 11, red[3])

    # BRASS FRONT CLASP mounted on the front oak wall directly in front of the red cake (x = 20..25, y = 16..23)
    # Top lip overlapping front rim
    hline(px, 21, 24, 16, yel[0])
    hline(px, 21, 24, 17, yel[5])
    put(px, 20, 17, yel[0])
    put(px, 25, 17, yel[0])
    # Main escutcheon shield plate (x = 20..25, y = 18..22)
    for y in range(18, 23):
        put(px, 20, y, yel[0])
        put(px, 25, y, yel[0])
        for x in range(21, 25):
            if x == 21 and y <= 20:
                put(px, x, y, yel[5])
            elif x <= 22 and y <= 21:
                put(px, x, y, yel[4])
            elif y == 22 or x == 24:
                put(px, x, y, yel[2])
            else:
                put(px, x, y, yel[3])
    # Bottom rounded tip of brass clasp
    put(px, 21, 23, yel[0])
    put(px, 22, 23, yel[2])
    put(px, 23, 23, yel[1])
    put(px, 24, 23, yel[0])
    hline(px, 22, 23, 24, straw[0])
    # Clasp keyhole / rotating latch catch in center
    put(px, 22, 19, yel[1])
    put(px, 23, 19, yel[0])
    put(px, 23, 20, yel[0])
    put(px, 22, 20, yel[5])

    return img


def draw_elderflower_cordial_bottle():
    """32x32: A broad clear bottle has a flat foot, shoulders shaped like overlapping petals
    and a white flower-cluster stopper above a belly full of honey-colored syrup."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    glass = PAL["glass"]
    white = PAL["white"]
    cream = PAL["cream"]
    yel = PAL["yellow"]
    org = PAL["orange"]
    moss = PAL["moss"]
    cedar = PAL["cedar"]
    kuro = PAL["kuro"]
    asph = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the broad flat foot
    hline(px, 5, 26, 29, asph[0])
    hline(px, 6, 25, 30, asph[0])
    hline(px, 9, 22, 30, kuro[0])

    # 2. Broad belly & neck base glass + honey-colored syrup interior
    # Belly outer profile (y = 12..26)
    belly_bounds = {
        11: (12, 19),
        12: (9, 22),
        13: (7, 24),
        14: (5, 26),
        15: (4, 27),
        16: (4, 27),
        17: (4, 27),
        18: (3, 28),
        19: (3, 28),
        20: (3, 28),
        21: (3, 28),
        22: (3, 28),
        23: (3, 28),
        24: (4, 27),
        25: (4, 27),
        26: (6, 25),  # tucked waist right above the flat foot
    }

    for y, (x0, x1) in belly_bounds.items():
        for x in range(x0, x1 + 1):
            # Dark glass outline
            if x == x0 or x == x1:
                put(px, x, y, glass[0])
            # Clear glass wall thickness (1px inner refractive rim)
            elif x == x0 + 1:
                put(px, x, y, glass[6] if y <= 21 else glass[5])
            elif x == x1 - 1:
                put(px, x, y, glass[2] if y >= 18 else glass[3])
            else:
                # Inside bottle: honey-colored syrup fills the belly from y = 16..25
                if y < 16:
                    put(px, x, y, glass[4] if x < 16 else glass[3])
                elif y == 16:
                    # 3/4 elliptical top meniscus rim of honey syrup visible through glass
                    put(px, x, y, yel[5] if x <= 18 else yel[4])
                elif y == 17:
                    put(px, x, y, yel[5] if x <= 14 else (yel[4] if x <= 21 else org[4]))
                elif y == 26:
                    # Thick glass base transition above flat foot
                    put(px, x, y, glass[3] if x < 16 else glass[2])
                else:
                    # Rich volumetric honey-colored syrup shading (top-left bright golden to bottom-right deep amber)
                    d = (x - 8) + (y - 18) * 1.4
                    if y == 25:
                        c = org[2] if x < 18 else org[1]
                    elif d < 5:
                        c = yel[5] if d < 2.2 else yel[4]
                    elif d < 9.5:
                        c = org[5] if y <= 19 else org[4]
                    elif d < 14:
                        c = yel[3] if x < 15 else org[3]
                    elif d < 18.5:
                        c = org[2]
                    else:
                        c = org[1]
                    put(px, x, y, c)

    # Internal golden caustic bounce glow near lower-center of honey belly
    hline(px, 11, 17, 24, yel[4])
    hline(px, 13, 16, 23, org[4])

    # 3. Flat Glass Foot (y = 27..29, x = 5..26) - broad, horizontal, stepped disk base
    hline(px, 5, 26, 27, glass[0])
    hline(px, 6, 14, 27, glass[6])
    hline(px, 15, 21, 27, glass[5])
    hline(px, 22, 25, 27, glass[3])

    put(px, 5, 28, glass[0])
    put(px, 26, 28, glass[0])
    hline(px, 6, 10, 28, glass[5])
    hline(px, 11, 13, 28, glass[4])
    # Warm honey refraction transmitted into center of flat glass foot
    hline(px, 14, 18, 28, yel[3])
    hline(px, 19, 22, 28, glass[3])
    hline(px, 23, 25, 28, glass[2])

    hline(px, 6, 25, 29, glass[0])

    # 4. Shoulders shaped like overlapping petals (y = 11..19)
    # 5 overlapping molded clear-glass petals draping from the neck over the top of the syrup belly:
    # Back-outer petals (left x=4..8, right x=23..27, tips at y=17)
    # Mid overlapping petals (left x=7..13, right x=18..24, tips at y=18)
    # Front-center overlapping petal (x=12..19, rounded tip at y=19)

    # Outer-left petal lobe
    for x, y in [(4, 16), (5, 17), (6, 17), (7, 17)]:
        put(px, x, y, glass[2])
        put(px, x, y - 1, glass[6])
        put(px, x, y - 2, glass[5])
    put(px, 3, 16, glass[0])
    put(px, 4, 17, glass[1])

    # Outer-right petal lobe
    for x, y in [(24, 17), (25, 17), (26, 17), (27, 16)]:
        put(px, x, y, glass[1])
        put(px, x, y - 1, glass[5])
        put(px, x, y - 2, glass[3])
    put(px, 28, 16, glass[0])
    put(px, 27, 17, glass[1])

    # Mid-left overlapping petal (x = 7..13, curves from neck (12,11) down to rounded tip at y = 18)
    mid_left_fill = {
        7: (13, 16),
        8: (12, 17),
        9: (12, 17),
        10: (12, 17),
        11: (11, 17),
        12: (11, 16),
    }
    for x, (ya, yb) in mid_left_fill.items():
        for y in range(ya, yb + 1):
            if y == ya:
                put(px, x, y, glass[6])
            elif y == yb:
                put(px, x, y, glass[6] if x <= 10 else glass[5])
            else:
                put(px, x, y, glass[5] if x <= 9 else glass[4])
        # Crisp dark overlap shadow line under petal tip
        put(px, x, yb + 1, glass[2] if x >= 9 else glass[1])
    # Left crease separating mid-left petal from outer-left petal
    for x, y in [(7, 16), (8, 15), (9, 13), (10, 12)]:
        put(px, x, y, glass[2])

    # Mid-right overlapping petal (x = 19..24, curves from neck (19,11) down to rounded tip at y = 18)
    mid_right_fill = {
        19: (11, 16),
        20: (11, 17),
        21: (12, 17),
        22: (12, 17),
        23: (12, 17),
        24: (13, 16),
    }
    for x, (ya, yb) in mid_right_fill.items():
        for y in range(ya, yb + 1):
            if y == yb:
                put(px, x, y, glass[5])
            elif y == ya:
                put(px, x, y, glass[5] if x <= 21 else glass[4])
            else:
                put(px, x, y, glass[4] if x <= 21 else glass[3])
        put(px, x, yb + 1, glass[1])
    # Right crease separating mid-right petal from outer-right petal
    for x, y in [(24, 16), (23, 15), (22, 13), (21, 12)]:
        put(px, x, y, glass[1])

    # Front-center hero overlapping petal (x = 12..19, overlapping both mid petals down to y = 19)
    center_petal = {
        12: (13, 17),
        13: (11, 18),
        14: (11, 18),
        15: (11, 18),
        16: (11, 18),
        17: (11, 18),
        18: (11, 18),
        19: (13, 17),
    }
    for x, (ya, yb) in center_petal.items():
        for y in range(ya, yb + 1):
            if x in (12, 19):
                put(px, x, y, glass[2] if x == 12 else glass[1])
            elif y == yb:
                put(px, x, y, glass[6] if x <= 16 else glass[5])
            elif x in (13, 14) and y <= 16:
                put(px, x, y, glass[6])
            elif x <= 16:
                put(px, x, y, glass[5])
            else:
                put(px, x, y, glass[4])
    # Overlapping curved U-rim shadow of center petal over the honey belly
    put(px, 12, 18, glass[2])
    hline(px, 13, 18, 19, glass[2])
    put(px, 19, 18, glass[1])
    # Shoulder outer dark glass contour
    for x, y in [(11, 11), (9, 12), (7, 13), (5, 14), (4, 15), (20, 11), (22, 12), (24, 13), (26, 14), (27, 15)]:
        put(px, x, y, glass[0])

    # Sharp glass specular highlight streak on left belly over the honey syrup
    vline(px, 6, 19, 23, white[6])
    vline(px, 7, 19, 21, glass[6])
    put(px, 7, 24, white[6])

    # 5. Short glass neck collar & cork plug (y = 9..11, x = 11..20)
    hline(px, 11, 20, 9, glass[0])
    put(px, 11, 10, glass[0])
    put(px, 20, 10, glass[0])
    hline(px, 12, 14, 10, glass[6])
    hline(px, 15, 17, 10, cedar[4])  # cork/stem base inside glass neck
    hline(px, 18, 19, 10, glass[3])
    put(px, 12, 11, glass[5])
    hline(px, 13, 18, 11, cream[3])
    put(px, 19, 11, glass[2])

    # 6. White flower-cluster stopper (y = 2..9, x = 9..22)
    # Lush rounded cluster of tiny white elderflower florets with golden stamen pips
    cluster_mask = {
        2: (12, 19),
        3: (10, 21),
        4: (9, 22),
        5: (9, 22),
        6: (9, 22),
        7: (10, 21),
        8: (11, 20),
    }
    for y, (x0, x1) in cluster_mask.items():
        for x in range(x0, x1 + 1):
            is_edge = (
                x == x0
                or x == x1
                or y == 2
                or (y == 3 and x in (10, 11, 20, 21))
                or (y == 7 and x in (10, 21))
                or (y == 8 and x in (11, 12, 19, 20))
            )
            if is_edge:
                put(px, x, y, white[0])
            else:
                if x + y <= 17:
                    put(px, x, y, white[6])
                elif x + y <= 22:
                    put(px, x, y, white[5])
                elif x + y <= 25:
                    put(px, x, y, white[4])
                else:
                    put(px, x, y, white[2])

    # Sculpt individual 4-petal elderflower blossoms inside the cluster
    # Floret 1: upper-left (center 13, 4)
    for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        put(px, 13 + dx, 4 + dy, white[6])
    put(px, 13, 4, yel[4])

    # Floret 2: upper-right (center 18, 4)
    put(px, 17, 4, white[6])
    put(px, 18, 3, white[6])
    put(px, 19, 4, white[4])
    put(px, 18, 5, white[4])
    put(px, 18, 4, yel[3])

    # Floret 3: lower-left (center 11, 6)
    put(px, 10, 6, white[5])
    put(px, 11, 5, white[6])
    put(px, 12, 6, white[4])
    put(px, 11, 7, white[3])
    put(px, 11, 6, yel[3])

    # Floret 4: lower-right (center 20, 6)
    put(px, 19, 6, white[4])
    put(px, 20, 5, white[5])
    put(px, 21, 6, white[2])
    put(px, 20, 7, white[2])
    put(px, 20, 6, yel[2])

    # Floret 5: hero front-center blossom overlapping at (15..16, 6..7)
    # Subtle petal separation crevices around hero blossom
    for sx, sy in [(15, 4), (16, 4), (13, 6), (18, 6), (13, 8), (18, 8)]:
        put(px, sx, sy, white[2])
    for sx, sy in [(14, 8), (17, 8), (19, 7)]:
        put(px, sx, sy, white[1])
    # Tiny elder-calyx green pips tucked between blossoms
    put(px, 15, 5, moss[2])
    put(px, 13, 7, moss[2])
    put(px, 18, 7, moss[1])

    # Hero front floret petals (center at 16, 6)
    put(px, 15, 6, white[6])
    put(px, 16, 5, white[6])
    put(px, 17, 6, white[5])
    put(px, 16, 7, white[4])
    put(px, 15, 7, white[5])
    put(px, 17, 7, white[3])
    put(px, 16, 6, yel[4])
    put(px, 15, 9, white[0])
    put(px, 16, 9, white[0])

    return img


def draw_apothecary_recipe_stool():
    """32x32: A square green leather seat rests on two thick oak cheeks,
    with a single red recipe book wedged diagonally into a deep V cut in the front."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    grn = PAL["green"]
    mid = PAL["midori"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    dwood = PAL["darkwood"]
    red = PAL["red"]
    cream = PAL["cream"]
    yel = PAL["yellow"]
    kuro = PAL["kuro"]
    asph = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the two thick oak cheeks & recessed floor span
    hline(px, 5, 26, 29, asph[0])
    hline(px, 6, 10, 29, kuro[0])
    hline(px, 21, 25, 29, kuro[0])
    hline(px, 6, 10, 30, asph[0])
    hline(px, 21, 25, 30, asph[0])
    hline(px, 11, 20, 27, asph[0])
    hline(px, 11, 20, 28, kuro[0])

    # 2. Recessed dark cavity under the seat (visible inside the deep V cut)
    rect_fill(px, 10, 16, 21, 25, dwood[0])
    rect_fill(px, 11, 20, 20, 25, dwood[1])

    # 3. Two thick oak cheeks (left cheek x = 5..10, right cheek x = 21..26, y = 16..28)
    # Left thick oak cheek
    for y in range(16, 29):
        for x in range(5, 11):
            if x == 5 or y == 28 or (x == 10 and y >= 26):
                put(px, x, y, wood[0])
            elif x == 10:
                put(px, x, y, wood[1])
            elif y == 16:
                put(px, x, y, wood[1])  # overhang shadow under seat
            elif y == 27:
                put(px, x, y, wood[2])
            elif x == 6:
                put(px, x, y, cedar[4])  # sunlit left vertical bevel
            elif x == 7:
                put(px, x, y, wood[4] if 20 <= y <= 24 else wood[6])
            elif x == 8:
                put(px, x, y, wood[4] if y in (17, 18, 25, 26) else wood[5])
            else:  # x == 9
                put(px, x, y, wood[3] if y >= 22 else wood[4])

    # Right thick oak cheek
    for y in range(16, 29):
        for x in range(21, 27):
            if x == 26 or y == 28 or (x == 21 and y >= 26):
                put(px, x, y, wood[0])
            elif x == 21:
                put(px, x, y, wood[2])
            elif y == 16:
                put(px, x, y, wood[1])
            elif y == 27:
                put(px, x, y, wood[1])
            elif x == 22:
                put(px, x, y, wood[6] if y <= 23 else wood[5])  # inner edge catching top-left light
            elif x == 23:
                put(px, x, y, wood[3] if 19 <= y <= 23 else wood[5])
            elif x == 24:
                put(px, x, y, wood[3] if y >= 24 else wood[4])
            else:  # x == 25
                put(px, x, y, wood[2])

    # 4. Front oak cross-panel between cheeks (x = 11..20, y = 17..26) with a DEEP V CUT
    # V cut plunges from (x=11, y=17) and (x=20, y=17) down to V vertex at (x=15..16, y=24)
    v_cut_top = {
        11: 18,
        12: 20,
        13: 21,
        14: 23,
        15: 25,
        16: 25,
        17: 23,
        18: 21,
        19: 20,
        20: 18,
    }
    for x, y_start in v_cut_top.items():
        for y in range(y_start, 27):
            if y == 26:
                put(px, x, y, wood[0])
            elif y == y_start:
                # Left V-slope is shaded away from top-left light; right V-slope catches top-left light!
                if x <= 15:
                    put(px, x, y, wood[1])
                else:
                    put(px, x, y, cedar[4])
            elif y == y_start + 1 and x >= 16:
                put(px, x, y, wood[6])
            elif y == 25:
                put(px, x, y, wood[2])
            else:
                put(px, x, y, wood[4] if x <= 15 else wood[3])

    # Crisp dark outline ticks along V-cut inner rim
    for x, y in [(11, 17), (12, 19), (13, 20), (14, 22), (15, 24), (16, 24), (17, 22), (18, 20), (19, 19), (20, 17)]:
        put(px, x, y, wood[0])

    # 5. Single RED RECIPE BOOK wedged diagonally (~40 deg) into the deep V cut!
    # Tilted book rests its spine along the left V-slope and tilts up-right toward (18, 17),
    # showing its cream page block on top/fore-edge and rich red cover with gold emblem in front.

    # Back red cover top rim
    for x, y in [(12, 18), (13, 17), (14, 17), (15, 16), (16, 16), (17, 16)]:
        put(px, x, y, red[0])

    # Cream page block (top thickness + right fore-edge of pages)
    for x, y in [(13, 18), (14, 18), (15, 17), (16, 17)]:
        put(px, x, y, cream[5])
    for x, y in [(17, 17), (18, 17)]:
        put(px, x, y, cream[4])
    for x, y in [(18, 18), (19, 18), (19, 19)]:
        put(px, x, y, cream[3])
    put(px, 19, 17, red[0])
    put(px, 20, 18, wood[0])

    # Diagonal red front cover & rounded spine wedged into the V
    # Spine along left V-slope
    for x, y in [(12, 19), (13, 20), (14, 21), (14, 22), (15, 23)]:
        put(px, x, y, red[1])
    # Gold spine ribs on the recipe book
    put(px, 12, 20, yel[4])
    put(px, 14, 22, yel[3])

    # Front angled red leather cover face
    for x, y in [(13, 19), (14, 19), (15, 18), (16, 18), (17, 18)]:
        put(px, x, y, red[4])
    for x, y in [(14, 20), (15, 19), (17, 19), (15, 21), (16, 20)]:
        put(px, x, y, red[3])
    for x, y in [(17, 20), (18, 19), (16, 21), (17, 21), (15, 22), (16, 22)]:
        put(px, x, y, red[2])
    # Lower-right book edge outline inside V
    for x, y in [(18, 20), (17, 22), (16, 23)]:
        put(px, x, y, red[0])

    # Tiny gold apothecary label/clasp emblem on red cover + bookmark tip in V vertex
    put(px, 16, 19, yel[5])
    put(px, 15, 20, yel[3])
    put(px, 15, 24, yel[4])

    # 6. Square Green Leather Seat resting on top (x = 3..28, y = 3..15)
    # Strict 3/4 top-down perspective: top plane y = 3..11 (9px), front vertical bolster y = 12..15 (4px)
    hline(px, 5, 26, 3, grn[0])
    put(px, 4, 4, grn[0])
    put(px, 27, 4, grn[0])
    hline(px, 5, 15, 4, grn[5])
    hline(px, 16, 24, 4, grn[4])
    hline(px, 25, 26, 4, grn[3])

    for y in range(5, 12):
        put(px, 3, y, grn[0])
        put(px, 28, y, grn[0])
        # Left sunlit leather rim
        put(px, 4, y, grn[5] if y <= 8 else grn[4])
        # Right shaded leather rim
        put(px, 27, y, grn[1])

        for x in range(5, 27):
            if y == 11:
                put(px, x, y, grn[4] if x <= 15 else grn[2])
            elif x <= 13 and y <= 7:
                put(px, x, y, grn[4])
            elif x >= 23 or y >= 10:
                put(px, x, y, grn[2])
            else:
                put(px, x, y, grn[3])

    # 4 classic tufted upholstery dimples on the square leather top plane
    for tx, ty in [(10, 6), (21, 6), (10, 9), (21, 9)]:
        put(px, tx, ty, grn[1])
        put(px, tx - 1, ty, grn[2])
        put(px, tx, ty - 1, grn[2])
        put(px, tx + 1, ty, grn[4])
        put(px, tx, ty + 1, grn[4])

    # Front roll crease (y = 12)
    put(px, 3, 12, grn[0])
    put(px, 28, 12, grn[0])
    hline(px, 4, 17, 12, grn[2])
    hline(px, 18, 27, 12, grn[1])

    # Front vertical green leather apron/skirt (y = 13..14) with brass upholstery tacks
    for y in (13, 14):
        put(px, 3, y, grn[0])
        put(px, 28, y, grn[0])
        hline(px, 4, 20, y, grn[1])
        hline(px, 21, 27, y, mid[1])

    for tack_x in (6, 10, 14, 17, 21, 25):
        put(px, tack_x, 14, yel[4] if tack_x <= 17 else yel[3])

    # Bottom leather welt outline (y = 15)
    hline(px, 4, 27, 15, grn[0])

    return img


def validate_sprite(img, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: expected (32, 32), got {img.size}")
    px = img.load()
    for y in range(32):
        for x in range(32):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-hinged-pigment-chest": draw_hinged_pigment_chest(),
        "fa-elderflower-cordial-bottle": draw_elderflower_cordial_bottle(),
        "fa-apothecary-recipe-stool": draw_apothecary_recipe_stool(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()