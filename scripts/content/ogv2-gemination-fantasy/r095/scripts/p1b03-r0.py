import math
import os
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
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(x1, x2 + 1):
        put(img, x, y, color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x, y = idx % expected_size[0], idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x, y = idx % expected_size[0], idx // expected_size[0]
            raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_syrup_ladle_cauldron():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    aka = PAL["aka"]
    org = PAL["orange"]
    yel = PAL["yellow"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    asph = PAL["asphalt"]
    dw = PAL["darkwood"]

    # 1. Soft opaque ground contact shadow under cauldron and three feet
    for y in range(25, 32):
        for x in range(3, 29):
            d = ((x - 15.5) / 12.0) ** 2 + ((y - 28.2) / 3.1) ** 2
            if d <= 0.65:
                put(img, x, y, asph[0])
            elif d <= 1.0:
                put(img, x, y, asph[1])

    # 2. Back-left and back-right blunt feet lower tips (drawn cleanly with cauldron belly)
    def draw_blunt_foot(x1, x2, y1, y2, shade_shift=0):
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                if y == y2 and (x == x1 or x == x2):
                    if y2 - y1 >= 3:
                        put(img, x, y, dw[0])
                    continue
                if x == x1 or x == x2 or y == y2:
                    put(img, x, y, dw[0])
                elif y == y1:
                    put(img, x, y, dw[1])
                else:
                    dx = x - x1
                    idx = max(1, min(4, 4 - dx - shade_shift))
                    put(img, x, y, dw[idx])

    draw_blunt_foot(4, 8, 24, 28, shade_shift=0)
    draw_blunt_foot(23, 27, 24, 28, shade_shift=1)

    # 3. Squat copper cauldron belly (y=12..26)
    belly_spans = {
        12: (4, 27),
        13: (4, 27),
        14: (3, 28),
        15: (2, 29),
        16: (2, 29),
        17: (2, 29),
        18: (2, 29),
        19: (2, 29),
        20: (3, 28),
        21: (3, 28),
        22: (4, 27),
        23: (5, 26),
        24: (7, 24),
        25: (9, 22),
        26: (12, 19),
    }

    for y, (xl, xr) in belly_spans.items():
        prev_span = belly_spans.get(y - 1, (xl, xr))
        next_span = belly_spans.get(y + 1, (16, 15))
        for x in range(xl, xr + 1):
            is_outline = (
                x == xl
                or x == xr
                or y == 26
                or x < next_span[0]
                or x > next_span[1]
                or x < prev_span[0]
                or x > prev_span[1]
            )
            if is_outline and y >= 14:
                put(img, x, y, aka[0])
                continue

            # Spherical copper shading with top-left light and subtle hammered facets
            nx = (x - 15.5) / 13.5
            ny = (y - 18.0) / 8.5
            light = -0.72 * nx - 0.55 * ny + 0.35
            facet = 0.06 if ((x // 2 + y // 2) % 2 == 0) else -0.04
            val = light + facet

            if val > 0.72:
                col = aka[6]
            elif val > 0.48:
                col = aka[5]
            elif val > 0.22:
                col = aka[4]
            elif val > -0.05:
                col = aka[3]
            elif val > -0.32:
                col = aka[2]
            else:
                col = aka[1]

            # Subtle lower-right metallic rim bounce inside outline
            if y >= 23 and x >= 18 and not is_outline and col == aka[1]:
                col = aka[2]
            put(img, x, y, col)

    # Crisp specular copper highlight on upper-left belly swell
    for x, y in [(5, 16), (6, 16), (5, 17), (6, 17), (7, 17), (5, 18), (6, 18), (6, 19), (7, 19)]:
        put(img, x, y, aka[7])
    for x, y in [(8, 20), (9, 20), (7, 21)]:
        put(img, x, y, aka[6])

    # Center-front blunt foot overlapping bottom belly edge
    draw_blunt_foot(13, 18, 25, 30, shade_shift=0)
    put(img, 14, 27, dw[4])
    put(img, 15, 27, dw[3])

    # 4. Top plane: Rolled copper rim (y=5..17)
    rim_outer = {
        5: (11, 20),
        6: (8, 23),
        7: (6, 25),
        8: (5, 26),
        9: (4, 27),
        10: (3, 28),
        11: (3, 28),
        12: (4, 27),
        13: (5, 26),
        14: (6, 25),
        15: (8, 23),
        16: (11, 20),
    }
    rim_inner = {
        7: (11, 20),
        8: (8, 23),
        9: (6, 25),
        10: (5, 26),
        11: (5, 26),
        12: (6, 25),
        13: (8, 23),
        14: (11, 20),
    }

    # Under-lip shadow separating rolled rim from cauldron belly across the front
    for y in range(11, 17):
        xl, xr = rim_outer[y]
        for x in range(xl, xr + 1):
            if y + 1 not in rim_outer or x < rim_outer[y + 1][0] or x > rim_outer[y + 1][1]:
                if 3 <= x <= 28:
                    put(img, x, y + 1, aka[1] if x < 22 else aka[0])

    # Rolled rim top & outer border
    for y, (xl, xr) in rim_outer.items():
        prev_s = rim_outer.get(y - 1, (16, 15))
        next_s = rim_outer.get(y + 1, (16, 15))
        for x in range(xl, xr + 1):
            in_hole = y in rim_inner and rim_inner[y][0] <= x <= rim_inner[y][1]
            if in_hole:
                continue
            outer_top_edge = y <= 11 and (y == 5 or x < prev_s[0] or x > prev_s[1] or x == xl or x == xr)
            outer_bot_edge = y >= 11 and (y == 16 or x < next_s[0] or x > next_s[1] or x == xl or x == xr)
            if outer_top_edge:
                put(img, x, y, aka[0])
            elif outer_bot_edge:
                put(img, x, y, aka[0] if x >= 18 else aka[1])
            else:
                # Lit rolled copper lip
                if x <= 14 and y <= 14:
                    put(img, x, y, aka[6] if (x + y) % 3 != 0 else aka[7])
                elif y >= 14 and x <= 19:
                    put(img, x, y, aka[5])
                elif x >= 22 and y >= 11:
                    put(img, x, y, aka[3])
                else:
                    put(img, x, y, aka[4])

    # Extra rim specular catchlights on top-left and front-left lip
    for x, y in [(7, 7), (8, 6), (9, 6), (10, 6), (5, 9), (4, 10), (9, 14), (10, 14), (11, 15), (12, 15)]:
        put(img, x, y, aka[7])

    # 5. Cauldron interior back wall & glossy amber syrup surface
    for y, (ixl, ixr) in rim_inner.items():
        for x in range(ixl, ixr + 1):
            if y == 7:
                # Inner upper copper wall above syrup level
                put(img, x, y, aka[1] if x < 16 else aka[3])
            elif y == 8 and (x < 10 or x > 21):
                put(img, x, y, aka[1] if x < 16 else aka[4])
            else:
                # Glossy amber syrup surface
                on_meniscus = (
                    y == 8
                    or (y == 9 and (x <= 8 or x >= 23))
                    or x == ixl
                    or x == ixr
                )
                if on_meniscus:
                    put(img, x, y, org[0] if x < 16 else org[1])
                else:
                    dist_c = math.hypot((x - 16.5) / 9.0, (y - 11.5) / 3.0)
                    if dist_c < 0.45:
                        put(img, x, y, org[4])
                    elif dist_c < 0.78:
                        put(img, x, y, org[3])
                    else:
                        put(img, x, y, org[2])

    # Glossy syrup ripple highlights (visible around the ladle bowl)
    for x, y in [(6, 10), (7, 11), (8, 12)]:
        put(img, x, y, org[4])
    for x, y in [(7, 10), (19, 10), (20, 10), (21, 11), (22, 11), (20, 12), (19, 13)]:
        put(img, x, y, org[5])
    for x, y in [(20, 11), (21, 10)]:
        put(img, x, y, yel[5])

    # 6. Deep U-shaped notch carved into the front-right rim (x=20..25, y=13..17)
    # Left notch corner & vertical drop wall at x=20
    put(img, 19, 15, aka[7])
    put(img, 20, 14, aka[2])
    put(img, 20, 15, aka[0])
    put(img, 20, 16, aka[0])
    put(img, 20, 17, aka[0])
    # Clear the cut notch gap (x=21..24, y=13..16) showing syrup meniscus behind & deep copper saddle floor
    for x in range(21, 25):
        put(img, x, 13, org[3] if x <= 22 else org[1])
        put(img, x, 14, org[1] if x <= 22 else org[0])
        put(img, x, 15, aka[1])
        put(img, x, 16, aka[2])
        put(img, x, 17, aka[0])
    # Right vertical wall of the notch rising back up at x=25 (lit by top-left light!)
    put(img, 25, 13, aka[7])
    put(img, 25, 14, aka[6])
    put(img, 25, 15, aka[5])
    put(img, 25, 16, aka[0])

    # 7. Broad wooden ladle hovering above the glossy syrup & seated in the deep rim notch
    # Cast shadow of the floating ladle bowl onto the amber syrup surface below it
    for x in range(10, 18):
        put(img, x, 13, org[0])
    for x in range(12, 17):
        put(img, x, 14, org[1])

    # Broad wooden ladle bowl (x=8..18, y=7..12) hovering above syrup
    bowl_outer = {
        7: (11, 16),
        8: (9, 17),
        9: (8, 18),
        10: (8, 18),
        11: (9, 17),
        12: (10, 16),
    }
    bowl_inner = {
        8: (11, 15),
        9: (10, 16),
        10: (10, 16),
    }
    for y, (bxl, bxr) in bowl_outer.items():
        for x in range(bxl, bxr + 1):
            if y == 7 or y == 12 or x == bxl or (x == bxr and y not in (10, 11)):
                put(img, x, y, wood[0])
            elif y in bowl_inner and bowl_inner[y][0] <= x <= bowl_inner[y][1]:
                # Concave ladle scoop interior with a warm gleam of golden syrup inside
                if y == 8:
                    put(img, x, y, wood[2] if x <= 13 else wood[3])
                elif y == 9:
                    if x == 10:
                        put(img, x, y, wood[2])
                    elif x in (13, 14):
                        put(img, x, y, org[4])
                    elif x == 15:
                        put(img, x, y, org[5])
                    else:
                        put(img, x, y, org[2])
                else:
                    put(img, x, y, org[3] if x >= 12 else org[2])
            else:
                # Rounded wooden rim & outer scoop belly
                if y <= 9 and x <= 14:
                    put(img, x, y, cedar[6] if y == 8 else cedar[5])
                elif y == 11:
                    put(img, x, y, wood[3] if x <= 12 else wood[4])
                else:
                    put(img, x, y, cedar[4])

    # Wooden ladle neck & sturdy handle seated snugly through the deep notch (x=17..30, y=10..21)
    # Drawn with wood[0] outline and cedar/wood 3D cylindrical highlight, leaving x=20 & x=25 notch walls visible
    handle_rows = [
        # (y, x_start, x_end)
        (10, 17, 19),
        (11, 17, 20),
        (12, 18, 21),
        (13, 19, 22),
        (14, 20, 23),
        (15, 21, 24),  # Seated right inside the x=21..24 deep rim notch!
        (16, 22, 26),
        (17, 23, 27),
        (18, 24, 29),
        (19, 25, 30),
        (20, 26, 30),
        (21, 27, 29),
    ]
    handle_set = set()
    for y, x1, x2 in handle_rows:
        for x in range(x1, x2 + 1):
            handle_set.add((x, y))

    # Re-preserve the left notch corner wall at (20, 14..16) so the notch cut stays crisp
    handle_set.discard((20, 14))

    for (x, y) in sorted(handle_set):
        # Seamless join into ladle bowl at x<=18, y<=11
        if x <= 18 and y <= 11:
            if (x, y) == (18, 10):
                put(img, x, y, wood[0])
            else:
                put(img, x, y, cedar[5] if y == 10 else cedar[4])
            continue

        neighbors_missing = any(
            (x + dx, y + dy) not in handle_set and not (x + dx <= 18 and 9 <= y + dy <= 11)
            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]
        )
        if neighbors_missing:
            put(img, x, y, wood[0])
        else:
            # Cylindrical wood shading across diagonal shaft
            cross = (x - 18) - (y - 11)
            if cross >= 2:
                put(img, x, y, cedar[6])
            elif cross == 1:
                put(img, x, y, cedar[5])
            else:
                put(img, x, y, wood[4])

    # Crisp notch wall accents flanking the seated ladle shaft so the U-notch reads unmistakably
    put(img, 20, 14, aka[6])
    put(img, 20, 15, aka[0])
    put(img, 25, 13, aka[7])
    put(img, 25, 14, aka[6])
    put(img, 25, 15, aka[0])
    # Cast shadow of protruding ladle handle onto outer copper belly
    put(img, 24, 19, aka[1])
    put(img, 25, 20, aka[1])
    put(img, 26, 21, aka[0])

    return img


def draw_cork_bark_stool():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    rng = random.Random(2026)

    cedar = PAL["cedar"]
    cha = PAL["cha"]
    soil = PAL["soil"]
    dw = PAL["darkwood"]
    asph = PAL["asphalt"]

    # 1. Ground contact shadow under feet and low stool body
    for x in range(4, 28):
        put(img, x, 29, asph[0] if 6 <= x <= 25 else asph[1])
    for x in range(5, 27):
        put(img, x, 28, asph[0])
    for x in range(5, 11):
        put(img, x, 30, asph[0] if 6 <= x <= 9 else asph[1])
    for x in range(21, 27):
        put(img, x, 30, asph[0] if 22 <= x <= 25 else asph[1])

    # 2. Two sturdy dark wooden feet (left x=5..10, right x=21..26, y=25..29)
    def draw_wood_foot(x1, x2, is_right=False):
        for y in range(25, 30):
            for x in range(x1, x2 + 1):
                if x == x1 or x == x2 or y == 29:
                    put(img, x, y, dw[0])
                elif y == 25:
                    put(img, x, y, dw[1])
                else:
                    dx = x - x1
                    if not is_right:
                        shades = [0, 5, 4, 3, 2, 0]
                    else:
                        shades = [0, 4, 3, 2, 1, 0]
                    col = dw[shades[dx]]
                    if y == 27 and dx == 2:
                        col = dw[min(5, shades[dx] + 1)]
                    put(img, x, y, col)

    draw_wood_foot(5, 10, is_right=False)
    draw_wood_foot(21, 26, is_right=True)

    # 3. Top plane of the low square cork stool (y=4..13, ~38% of stool height 26px)
    top_spans = {
        4: (6, 25),
        5: (5, 26),
        6: (5, 26),
        7: (4, 27),
        8: (4, 27),
        9: (4, 27),
        10: (3, 28),
        11: (3, 28),
        12: (3, 28),
    }
    # Ragged front bark edge of the top slab (x=3..28)
    front_top_y = {
        3: 12, 4: 13, 5: 13, 6: 12, 7: 13, 8: 14, 9: 13, 10: 12, 11: 13,
        12: 13, 13: 14, 14: 13, 15: 12, 16: 13, 17: 13, 18: 14, 19: 13,
        20: 12, 21: 13, 22: 13, 23: 14, 24: 13, 25: 12, 26: 13, 27: 13, 28: 12,
    }

    for y in range(4, 15):
        if y in top_spans:
            xl, xr = top_spans[y]
        else:
            xl, xr = 3, 28
        for x in range(xl, xr + 1):
            if y > front_top_y[x]:
                continue
            if y == 4 or x == xl or x == xr:
                put(img, x, y, cha[0])
            elif y == 5:
                put(img, x, y, cedar[6] if x <= 21 else cedar[5])
            elif y == front_top_y[x]:
                # Craggy raw bark crust bordering the front edge of the cork top
                put(img, x, y, soil[2] if (x % 3 == 0) else soil[4])
            else:
                # Porous sanded cork top plane with subtle top-left lighting
                grad = (x - 4) * 0.04 + (y - 5) * 0.08
                r = rng.random()
                if r < 0.14:
                    col = cedar[3]
                elif r < 0.24:
                    col = cedar[6]
                else:
                    col = cedar[5] if grad < 0.75 else cedar[4]
                if x == xl + 1 and y <= 10:
                    col = cedar[6]
                put(img, x, y, col)

    # 4. Shallow circular bottle recess centered on the cork top plane (cx=15.5, cy=8.3)
    for y in range(6, 12):
        for x in range(10, 22):
            nx = (x - 15.5) / 5.4
            ny = (y - 8.3) / 2.6
            d2 = nx * nx + ny * ny
            if d2 <= 1.08:
                directional = nx * 0.65 + ny * 0.75
                if d2 >= 0.72:
                    # Inner wall / lip of the shallow recess: dark shadow top-left, bright catchlight bottom-right
                    if directional < -0.15:
                        put(img, x, y, cha[1])
                    elif directional < 0.25:
                        put(img, x, y, cedar[2])
                    else:
                        put(img, x, y, cedar[6])
                else:
                    # Flat recessed floor with subtle cast shadow near top-left wall
                    if directional < -0.22:
                        put(img, x, y, cha[2])
                    elif (x + y * 3) % 7 == 0:
                        put(img, x, y, cha[3])
                    elif directional > 0.20:
                        put(img, x, y, cedar[4])
                    else:
                        put(img, x, y, cedar[3])

    # 5. Three thick stacked cork slabs with ragged bark along the front (y=13..25)
    seam1_y = {
        3: 16, 4: 16, 5: 17, 6: 16, 7: 17, 8: 17, 9: 16, 10: 16, 11: 17,
        12: 17, 13: 17, 14: 16, 15: 16, 16: 17, 17: 17, 18: 17, 19: 16,
        20: 16, 21: 17, 22: 17, 23: 17, 24: 16, 25: 16, 26: 17, 27: 16, 28: 16,
    }
    seam2_y = {
        3: 20, 4: 21, 5: 21, 6: 20, 7: 21, 8: 21, 9: 21, 10: 20, 11: 21,
        12: 21, 13: 20, 14: 21, 15: 21, 16: 20, 17: 21, 18: 21, 19: 21,
        20: 20, 21: 21, 22: 21, 23: 20, 24: 21, 25: 21, 26: 21, 27: 20, 28: 20,
    }
    bot_y = {
        3: 24, 4: 25, 5: 25, 6: 24, 7: 25, 8: 25, 9: 24, 10: 25, 11: 25,
        12: 24, 13: 25, 14: 25, 15: 25, 16: 24, 17: 25, 18: 25, 19: 24,
        20: 25, 21: 25, 22: 24, 23: 25, 24: 25, 25: 24, 26: 25, 27: 25, 28: 24,
    }

    # Staggered vertical bark fissures per slab so each slab reads as an individual piece of cork bark
    fissures_slab1 = {7, 11, 16, 21, 25}
    fissures_slab2 = {6, 10, 14, 19, 24}
    fissures_slab3 = {8, 13, 17, 22, 25}

    def paint_bark_slab(y_top_map, y_bot_map, fissures, side_indent_row):
        for x in range(3, 29):
            yt = y_top_map[x] + 1
            yb = y_bot_map[x]
            for y in range(yt, yb + 1):
                # 1px organic step-in at slab seam corners so stacked 3-slab silhouette is unmistakable
                if y == side_indent_row and (x == 3 or x == 28):
                    continue
                if x == 3 or x == 28:
                    put(img, x, y, cha[0])
                    continue
                if y == side_indent_row and (x == 4 or x == 27):
                    put(img, x, y, cha[0])
                    continue
                if y == yb:
                    # Deep irregular horizontal seam / bottom bark edge
                    put(img, x, y, cha[0] if (x % 2 == 0 or y >= 24) else soil[0])
                    continue

                # Global left-to-right shading bias combined with rugged bark ridge relief
                bias = 0 if x <= 12 else (1 if x <= 21 else 2)
                if x in fissures:
                    # Deep vertical bark crack
                    put(img, x, y, soil[0] if y == yb - 1 else soil[1])
                elif (x - 1) in fissures or x == 4:
                    # Left edge of a craggy bark plate catching top-left light
                    if y == yt:
                        put(img, x, y, soil[5] if bias == 0 else soil[4])
                    else:
                        put(img, x, y, soil[4] if bias <= 1 else soil[3])
                elif (x + 1) in fissures or x == 27:
                    # Right shaded edge of a bark plate
                    put(img, x, y, soil[2] if bias == 0 else soil[1])
                else:
                    # Rugged cork-bark plate center
                    if y == yt:
                        put(img, x, y, cedar[4] if bias == 0 else soil[4 - min(2, bias)])
                    else:
                        base_idx = max(1, 3 - bias)
                        if (x + y) % 3 == 0:
                            put(img, x, y, cha[base_idx + 1])
                        else:
                            put(img, x, y, soil[base_idx])

    paint_bark_slab(front_top_y, seam1_y, fissures_slab1, side_indent_row=-1)
    paint_bark_slab(seam1_y, seam2_y, fissures_slab2, side_indent_row=17)
    paint_bark_slab(seam2_y, bot_y, fissures_slab3, side_indent_row=21)

    return img


def draw_red_petal_pigment_packets():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    cr = PAL["cream"]
    rd = PAL["red"]
    asph = PAL["asphalt"]

    # 1. Ground contact shadow along bottom (y=14..15)
    for x in range(2, 10):
        put(img, x, 14, asph[0] if 3 <= x <= 8 else asph[1])
    for x in range(22, 30):
        put(img, x, 14, asph[0] if 23 <= x <= 28 else asph[1])
    for x in range(10, 22):
        put(img, x, 15, asph[0] if 11 <= x <= 20 else asph[1])
    put(img, 9, 14, asph[0])
    put(img, 22, 14, asph[0])

    # 2. Left and Right squat closed cream paper packets with pointed folded tops
    def draw_closed_packet(x0, shade_bias=0):
        # Local coordinates lx = 0..9 (width 10px), y = 2..13 (height 12px)
        row_spans = {
            2: (4, 5),
            3: (3, 6),
            4: (2, 7),
            5: (1, 8),
            6: (0, 9),
            7: (0, 9),
            8: (0, 9),
            9: (0, 9),
            10: (0, 9),
            11: (0, 9),
            12: (0, 9),
            13: (1, 8),
        }
        for y, (l1, l2) in row_spans.items():
            for lx in range(l1, l2 + 1):
                x = x0 + lx
                is_border = (
                    y == 2
                    or y == 13
                    or lx == l1
                    or lx == l2
                    or (y == 12 and (lx == 0 or lx == 9))
                )
                if is_border:
                    put(img, x, y, cr[0])
                    continue

                # 3/4 top folded triangular plane (y=3..8) folding down to pointed crease at (4..5, 9)
                flap_edge_y = 5 + min(lx, 9 - lx)  # V-shaped folded flap reaching y=9 at center
                if y < flap_edge_y:
                    # Upper 3/4 sloped folded top plane
                    idx = 6 if lx <= 4 else 5
                    if y == 3:
                        idx = 6
                    idx = max(3, idx - shade_bias)
                    put(img, x, y, cr[idx])
                elif y == flap_edge_y:
                    # Crisp diagonal fold shadow line of the pointed top flap
                    put(img, x, y, cr[max(1, 2 - shade_bias // 2)])
                else:
                    # Squat plump lower paper packet body
                    if lx <= 2:
                        idx = 5
                    elif lx <= 5:
                        idx = 4
                    else:
                        idx = 3
                    if y == 12:
                        idx -= 1
                    idx = max(2, idx - shade_bias)
                    put(img, x, y, cr[idx])

        # Bright paper crease highlight just above the V-flap edge
        put(img, x0 + 2, 6, cr[6 - shade_bias])
        put(img, x0 + 3, 7, cr[6 - shade_bias])
        put(img, x0 + 4, 8, cr[6 - shade_bias])

    draw_closed_packet(1, shade_bias=0)
    draw_closed_packet(21, shade_bias=1)

    # Subtle shoulder shadow on the side packets next to the slightly-forward center packet
    for y in range(7, 13):
        put(img, 8, y, cr[2])
        put(img, 23, y, cr[2])

    # 3. Open front cream paper packet (x=9..22, y=1..14) revealing a dense wedge of vermilion powder
    # Row-by-row explicit pixel map for razor-sharp 32x16 clarity
    # Legend: .=skip, 0..6=cream[0..6], a..f=red[0..5]
    c_map = {
        "0": cr[0], "1": cr[1], "2": cr[2], "3": cr[3], "4": cr[4], "5": cr[5], "6": cr[6],
        "a": rd[0], "b": rd[1], "c": rd[2], "d": rd[3], "e": rd[4], "f": rd[5],
    }
    open_packet_rows = [
        # x = 9..22 (14 columns), y = 1..14
        "......00......",  # y=1: pointed unfolded top apex
        ".....0640.....",  # y=2: inner pointed top paper flap with center crease
        "....066350....",  # y=3: inner pointed paper flap opening
        "..0065ed4400..",  # y=4: flared paper shoulders + top apex of vermilion powder wedge
        ".065efeddc430.",  # y=5: open paper wings + bright top-left-lit vermilion ridge
        "065efedddcb430",  # y=6: wide dense vermilion wedge inside open paper folds
        "05cefddcdcdb30",  # y=7: full-width granular vermilion powder wedge
        "056ededcdcb430",  # y=8: lower wedge facets nested into front folded paper rim
        "05566ddcb54320",  # y=9: bright cream V-pocket lip holding dense vermilion wedge
        ".0556dc644320.",  # y=10: V-tuck point with a tiny grain of vermilion on the lip
        ".055553444320.",  # y=11: squat front paper packet body with diagonal envelope crease
        ".055534443320.",  # y=12: squat front paper body
        ".044433332210.",  # y=13: shaded lower paper curve
        "..0000000000..",  # y=14: bottom outline sitting 1px forward
    ]

    for dy, row_str in enumerate(open_packet_rows):
        y = 1 + dy
        for dx, ch in enumerate(row_str):
            if ch != ".":
                put(img, 9 + dx, y, c_map[ch])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-syrup-ladle-cauldron", (32, 32), draw_syrup_ladle_cauldron()),
        ("fa-cork-bark-stool", (32, 32), draw_cork_bark_stool()),
        ("fa-red-petal-pigment-packets", (32, 16), draw_red_petal_pigment_packets()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()