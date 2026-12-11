import math
import os
import sys
from PIL import Image

PALETTE = {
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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


RAMPS = {name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {rgb for cols in RAMPS.values() for rgb in cols}


def px(img, x, y, rgb):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), (rgb[0], rgb[1], rgb[2], 255))


def hspan(img, x1, x2, y, rgb):
    for x in range(x1, x2 + 1):
        px(img, x, y, rgb)


def validate_image(img, expected_size=(32, 32)):
    if img.mode != "RGBA" or img.size != expected_size:
        raise ValueError(f"Expected RGBA {expected_size}, got {img.mode} {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"Non-binary alpha {a} at pixel {idx}")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            raise ValueError(f"Palette violation RGB {(r, g, b)} at pixel {idx}")


def draw_cavern_drum_stool():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    concrete = RAMPS["concrete"]
    cedar = RAMPS["cedar"]
    yellow = RAMPS["yellow"]
    asphalt = RAMPS["asphalt"]

    def y_front(x):
        nx = (x - 15.5) / 12.2
        val = max(0.0, 1.0 - nx * nx)
        return int(round(9.5 + 4.6 * math.sqrt(val)))

    def y_back(x):
        nx = (x - 15.5) / 12.0
        val = max(0.0, 1.0 - nx * nx)
        return int(round(9.5 - 4.6 * math.sqrt(val)))

    def base_stone_shade(x):
        if x <= 4:
            return 2
        if x <= 6:
            return 3
        if x <= 11:
            return 4
        if x <= 16:
            return 3
        if x <= 21:
            return 2
        return 1

    # 1. Soft opaque contact shadow under drum base
    for x in range(5, 28):
        yb = y_front(min(27, max(4, x))) + 14
        px(img, x, yb + 1, asphalt[1] if (x <= 6 or x >= 26) else asphalt[0])
        if 11 <= x <= 25 and yb + 2 <= 29:
            px(img, x, yb + 2, asphalt[1])
    px(img, 28, 25, asphalt[1])
    px(img, 28, 26, asphalt[1])

    # 2. Grey stone drum body with carved horizontal & geometric relief bands (no holes/openings)
    for x in range(4, 28):
        yf = y_front(x)
        bs = base_stone_shade(x)
        for dy in range(3, 15):
            y = yf + dy
            if dy == 14:
                c = concrete[0]
            elif dy == 3:
                if 6 <= x <= 11:
                    c = concrete[2]
                elif x <= 20:
                    c = concrete[1]
                else:
                    c = concrete[0]
            elif dy == 4:
                # Upper raised carved stone cordon ring
                if 8 <= x <= 9:
                    c = concrete[6]
                else:
                    c = concrete[min(5, bs + 1)]
            elif dy == 5:
                # Upper carved horizontal groove
                if 7 <= x <= 10:
                    c = concrete[2]
                elif x <= 21:
                    c = concrete[1]
                else:
                    c = concrete[0]
            elif dy == 6:
                # Central frieze top rail
                c = concrete[min(5, bs + 1)]
            elif dy in (7, 8):
                # Carved geometric fret relief band around circumference
                m = (x - 4) % 4
                if m == 0:
                    c = concrete[min(5, bs + 1)]
                elif m == 1:
                    c = concrete[bs]
                elif m == 2:
                    c = concrete[max(1, bs - 1)]
                else:
                    c = concrete[max(1, bs - 1)] if dy == 7 else concrete[bs]
            elif dy == 9:
                # Central frieze lower rail
                c = concrete[min(5, bs + (1 if x < 16 else 0))]
            elif dy == 10:
                # Lower carved horizontal groove
                if 7 <= x <= 10:
                    c = concrete[2]
                elif x <= 21:
                    c = concrete[1]
                else:
                    c = concrete[0]
            elif dy == 11:
                # Lower carved base ring catchlight
                c = concrete[min(5, bs + 1)]
            elif dy == 12:
                c = concrete[bs]
            else:
                # dy == 13: bottom rounding
                c = concrete[max(1, bs - 1)]
            px(img, x, y, c)

    # Subtle rounded barrel profile on stone sides (x=3 and x=28 in middle, x=4 and x=27 near top/bottom)
    for y in range(14, 26):
        if 15 <= y <= 22:
            px(img, 3, y, concrete[0])
            px(img, 28, y, concrete[0])
        else:
            if y <= y_front(4) + 14:
                px(img, 4, y, concrete[0])
            if y <= y_front(27) + 14:
                px(img, 27, y, concrete[0])

    # 3. Taut ochre leather hide top & laced rim collar
    for x in range(4, 28):
        yb = y_back(x)
        yf = y_front(x)
        for y in range(yb, yf + 1):
            if x in (4, 27) or y == yb:
                px(img, x, y, cedar[0])
            elif y == yf:
                # Crisp lit rim edge separating top plane from front collar
                if 7 <= x <= 12:
                    px(img, x, y, cedar[6])
                elif x <= 18:
                    px(img, x, y, cedar[5])
                elif x <= 23:
                    px(img, x, y, cedar[4])
                else:
                    px(img, x, y, cedar[3])
            else:
                d = math.hypot((x - 10.0) / 1.4, (y - 7.5) * 1.3)
                if d < 3.4:
                    c = cedar[6]
                elif d < 6.4:
                    c = cedar[5]
                elif d < 9.8:
                    c = cedar[4]
                else:
                    c = cedar[3]
                px(img, x, y, c)

        # Subtle natural hide texture flecks on exposed left/right hide
        if (x, yf - 2) in ((7, 10), (8, 9), (24, 10)):
            px(img, x, yf - 2, cedar[4] if x < 15 else cedar[2])

        # Vertical stretched hide collar & evenly spaced tension stitches around upper rim
        y1 = yf + 1
        y2 = yf + 2
        if x in (4, 27):
            px(img, x, y1, cedar[0])
            px(img, x, y2, cedar[0])
        else:
            if 6 <= x <= 11:
                sc = cedar[4]
            elif x <= 17:
                sc = cedar[3]
            elif x <= 22:
                sc = cedar[2]
            else:
                sc = cedar[1]

            if (x - 5) % 3 == 0:
                sc = cedar[1] if x < 19 else cedar[0]
            elif (x - 5) % 3 == 1 and x < 21:
                sc = cedar[5] if x < 13 else cedar[4]

            px(img, x, y1, sc)
            px(img, x, y2, cedar[0])

    # 4. Woven yellow cloth laid across hide seat and draping slightly over front-right rim
    # Subtle drop shadow cast by overhanging cloth flap onto stone drum
    for y in range(15, 19):
        px(img, 22 if y < 17 else 21, y, concrete[0])
    for x in range(16, 21):
        px(img, x, 19, concrete[1] if x < 18 else concrete[0])

    cloth_rows = {
        6: (13, 18),
        7: (11, 20),
        8: (10, 21),
        9: (10, 22),
        10: (11, 22),
        11: (12, 22),
        12: (13, 22),
        13: (14, 21),
        14: (14, 21),
        15: (14, 21),
        16: (15, 21),
        17: (15, 20),
        18: (16, 19),
    }

    for y, (x1, x2) in cloth_rows.items():
        for x in range(x1, x2 + 1):
            is_border = (
                y in (6, 18)
                or x in (x1, x2)
                or (y == 7 and x in (11, 12, 19, 20))
                or (y == 17 and x in (15, 20))
            )
            if is_border:
                c = yellow[0]
            elif y in (13, 14):
                # Rim fold highlight
                c = yellow[5] if x <= 19 else yellow[4]
            elif y < 13:
                # Top plane cloth surface with woven trim stripe
                if x == x1 + 2 or x == x2 - 2:
                    c = yellow[2]
                elif x + y <= 24:
                    c = yellow[5]
                elif y == 12 and x >= 16:
                    c = yellow[3]
                else:
                    c = yellow[4]
            elif y == 15:
                c = yellow[4] if x <= 17 else (yellow[3] if x <= 19 else yellow[2])
            elif y == 16:
                # Decorative horizontal stripe near flap hem
                c = yellow[2] if x <= 18 else yellow[1]
            else:
                # y == 17
                c = yellow[3] if x <= 17 else yellow[2]
            px(img, x, y, c)

    return img


def draw_carved_salamander_statue():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    concrete = RAMPS["concrete"]
    kuro = RAMPS["kuro"]
    asphalt = RAMPS["asphalt"]

    # 1. Soft opaque contact shadow under stepped stone plinth
    for x in range(3, 30):
        px(img, x, 29, asphalt[1] if x in (3, 29) else asphalt[0])
    px(img, 30, 27, asphalt[1])
    px(img, 30, 28, asphalt[0])
    px(img, 30, 29, asphalt[1])

    # 2. Architectural grey stone plinth in strict 3/4 top-down view
    # Top plane (y=11..21, x=3..28 with chiseled back corners)
    hspan(img, 4, 27, 11, concrete[0])
    for y in range(12, 22):
        px(img, 3, y, concrete[0])
        px(img, 28, y, concrete[0])
        for x in range(4, 28):
            if y == 21:
                # Crisp front bevel catchlight of plinth top plane
                if x <= 13:
                    c = concrete[6]
                elif x <= 22:
                    c = concrete[5]
                else:
                    c = concrete[4]
            elif y == 12 and x <= 23:
                c = concrete[6] if 5 <= x <= 8 else concrete[5]
            elif x == 4 and y <= 20:
                c = concrete[5]
            else:
                if x + y < 28:
                    c = concrete[5]
                elif x + y < 40:
                    c = concrete[4]
                else:
                    c = concrete[3]
            px(img, x, y, c)

    # Subtle weathered stone texture dots on plinth top
    px(img, 7, 15, concrete[4])
    px(img, 15, 12, concrete[4])
    px(img, 24, 14, concrete[4])

    # Grounding cast shadows from salamander onto plinth top
    hspan(img, 13, 17, 14, concrete[2])
    hspan(img, 13, 16, 15, concrete[3])
    px(img, 13, 15, concrete[2])
    px(img, 23, 15, concrete[2])

    # Front vertical face of plinth (y=22..28)
    for x in range(3, 29):
        if x in (3, 28):
            for y in range(22, 27):
                px(img, x, y, concrete[0])
        else:
            # y=22: upper cornice face
            px(img, x, 22, concrete[4] if x <= 12 else (concrete[3] if x <= 21 else concrete[2]))
            # y=23: cornice shadow groove
            px(img, x, 23, concrete[1] if x <= 18 else concrete[0])
            # y=24..26: chiseled ashlar stone blocks
            for y in range(24, 27):
                if x == 10:
                    c = concrete[1]
                elif x == 20:
                    c = concrete[0]
                elif x == 11 and y in (24, 25):
                    c = concrete[4]
                elif x == 21 and y == 24:
                    c = concrete[3]
                elif x <= 11:
                    c = concrete[4] if y == 24 else concrete[3]
                elif x <= 20:
                    c = concrete[3] if y == 24 else concrete[2]
                else:
                    c = concrete[2] if y == 24 else concrete[1]
                px(img, x, y, c)

    # Stepped wider base foot (y=27..28, x=2..29)
    for x in range(2, 30):
        if x in (2, 29):
            px(img, x, 27, concrete[0])
        elif x <= 13:
            px(img, x, 27, concrete[4])
        elif x <= 22:
            px(img, x, 27, concrete[3])
        else:
            px(img, x, 27, concrete[2])
        px(img, x, 28, concrete[0])

    # 3. Dark basalt salamander statue seen from the side on the plinth
    # 3a. Far legs (shaded darker behind body, clearly separated from near legs)
    # Far foreleg (x=6..9, y=10..14)
    far_foreleg = [
        (8, 10, 0), (9, 10, 1),
        (7, 11, 0), (8, 11, 2), (9, 11, 0),
        (7, 12, 0), (8, 12, 2), (9, 12, 0),
        (6, 13, 0), (7, 13, 3), (8, 13, 2), (9, 13, 0),
        (6, 14, 0), (7, 14, 0), (8, 14, 0),
    ]
    # Far hindleg (x=16..19, y=10..14)
    far_hindleg = [
        (18, 10, 0), (19, 10, 1),
        (17, 11, 0), (18, 11, 2), (19, 11, 0),
        (17, 12, 0), (18, 12, 2), (19, 12, 0),
        (16, 13, 0), (17, 13, 3), (18, 13, 2), (19, 13, 0),
        (16, 14, 0), (17, 14, 0), (18, 14, 0),
    ]
    for x, y, s in far_foreleg + far_hindleg:
        px(img, x, y, kuro[s])

    # 3b. Amphibian head (facing left, x=3..8, y=5..9)
    head_pixels = [
        (6, 5, 0), (7, 5, 0), (8, 5, 0),
        (4, 6, 0), (5, 6, 0), (6, 6, 6), (7, 6, 5), (8, 6, 4),
        (3, 7, 0), (4, 7, 6), (5, 7, 5), (6, 7, 0), (7, 7, 4), (8, 7, 3),
        (3, 8, 0), (4, 8, 3), (5, 8, 2), (6, 8, 2), (7, 8, 1), (8, 8, 2),
        (4, 9, 0), (5, 9, 0), (6, 9, 0), (7, 9, 0), (8, 9, 0),
    ]
    for x, y, s in head_pixels:
        px(img, x, y, kuro[s])

    # 3c. Neck and long slim arched torso (x=9..22, y=5..9)
    torso_cols = {
        9: [(6, 0), (7, 4), (8, 2), (9, 0)],
        10: [(6, 0), (7, 5), (8, 3), (9, 0)],
        11: [(6, 0), (7, 5), (8, 4), (9, 2)],
        12: [(6, 0), (7, 6), (8, 4), (9, 3)],
        13: [(5, 0), (6, 5), (7, 4), (8, 2), (9, 0)],
        14: [(5, 0), (6, 6), (7, 3), (8, 0)],
        15: [(5, 0), (6, 5), (7, 3), (8, 0)],
        16: [(5, 0), (6, 6), (7, 3), (8, 0)],
        17: [(5, 0), (6, 5), (7, 3), (8, 0)],
        18: [(5, 0), (6, 5), (7, 3), (8, 2), (9, 0)],
        19: [(6, 0), (7, 5), (8, 3), (9, 0)],
        20: [(6, 0), (7, 5), (8, 3), (9, 0)],
        21: [(6, 0), (7, 5), (8, 4), (9, 2)],
        22: [(6, 0), (7, 4), (8, 3), (9, 2)],
    }
    for x, col_data in torso_cols.items():
        for y, s in col_data:
            px(img, x, y, kuro[s])

    # 3d. Near legs planted on plinth (leaving clean 2px plinth stone channel before tail)
    near_foreleg = [
        (11, 10, 0), (12, 10, 5), (13, 10, 0),
        (11, 11, 0), (12, 11, 4), (13, 11, 2), (14, 11, 0),
        (11, 12, 0), (12, 12, 4), (13, 12, 2), (14, 12, 0),
        (11, 13, 0), (12, 13, 4), (13, 13, 0),
        (10, 14, 0), (11, 14, 5), (12, 14, 3), (13, 14, 0),
        (10, 15, 0), (11, 15, 0), (12, 15, 0),
    ]
    near_hindleg = [
        (21, 10, 0), (22, 10, 5), (23, 10, 0),
        (21, 11, 0), (22, 11, 5), (23, 11, 2), (24, 11, 0),
        (21, 12, 0), (22, 12, 4), (23, 12, 2), (24, 12, 0),
        (21, 13, 0), (22, 13, 4), (23, 13, 0),
        (20, 14, 0), (21, 14, 5), (22, 14, 3), (23, 14, 0),
        (20, 15, 0), (21, 15, 0), (22, 15, 0),
    ]
    for x, y, s in near_foreleg + near_hindleg:
        px(img, x, y, kuro[s])

    # 3e. Long tapering tail looping down right side of plinth and curling forward around feet
    tail_pixels = [
        # Tail root sweeping right from pelvis
        (23, 7, 0), (23, 8, 4), (23, 9, 2), (23, 10, 0),
        (24, 7, 0), (24, 8, 4), (24, 9, 3), (24, 10, 0),
        (25, 8, 0), (25, 9, 4), (25, 10, 3), (25, 11, 0),
        (26, 9, 0), (26, 10, 4), (26, 11, 3), (26, 12, 0),
        # Rightward curve down plinth top (framing open plinth stone inside loop)
        (26, 13, 0), (26, 14, 0), (26, 15, 0), (26, 16, 0),
        (27, 10, 0), (27, 11, 4), (27, 12, 4), (27, 13, 4), (27, 14, 3),
        (27, 15, 3), (27, 16, 3), (27, 17, 3), (27, 18, 2), (27, 19, 0),
        (28, 11, 0), (28, 12, 0), (28, 13, 0), (28, 14, 0),
        (28, 15, 0), (28, 16, 0), (28, 17, 0), (28, 18, 0),
        # Bottom-right bend into front sweep
        (26, 17, 4), (26, 18, 3), (26, 19, 2), (26, 20, 0),
        (25, 17, 0), (25, 18, 4), (25, 19, 2), (25, 20, 0),
        (24, 17, 0), (24, 18, 4), (24, 19, 3), (24, 20, 0),
        (23, 17, 0), (23, 18, 5), (23, 19, 3), (23, 20, 0),
        (22, 17, 0), (22, 18, 5), (22, 19, 3), (22, 20, 0),
        (21, 17, 0), (21, 18, 5), (21, 19, 3), (21, 20, 0),
        (20, 17, 0), (20, 18, 4), (20, 19, 5), (20, 20, 0),
    ]
    for x, y, s in tail_pixels:
        px(img, x, y, kuro[s])

    # Slender forward sweep in front of hind & front feet (x=9..19, y=18..20)
    for x in range(9, 20):
        px(img, x, 18, kuro[0])
        px(img, x, 19, kuro[5] if x <= 16 else kuro[4])
        px(img, x, 20, kuro[0])

    # Upward curl around front of forefeet (x=5..8)
    tail_tip = [
        (8, 17, 0), (8, 18, 5), (8, 19, 4), (8, 20, 0),
        (7, 16, 0), (7, 17, 5), (7, 18, 4), (7, 19, 0),
        (6, 16, 0), (6, 17, 4), (6, 18, 0),
        (5, 16, 0), (5, 17, 0),
    ]
    for x, y, s in tail_tip:
        px(img, x, y, kuro[s])

    return img


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python generate_sprites.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-cavern-drum-stool": draw_cavern_drum_stool(),
        "fa-carved-salamander-statue": draw_carved_salamander_statue(),
    }

    for sprite_id, img in sprites.items():
        validate_image(img, (32, 32))
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()