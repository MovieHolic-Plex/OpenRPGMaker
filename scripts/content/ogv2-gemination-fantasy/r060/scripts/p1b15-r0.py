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
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for ramp in PAL.values()
    for rgba in ramp
}


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        put_px(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        put_px(img, x, y, color)


def fill_rect(img, x0, y0, x1, y1, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def draw_parsnip_mash_crock():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    blue = PAL["blue"]
    cream = PAL["cream"]
    yellow = PAL["yellow"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # 1. Soft opaque contact shadow under the earthenware base
    hline(img, 9, 22, 30, pavement[0])
    hline(img, 11, 20, 30, ink[0])
    hline(img, 7, 24, 29, pavement[0])
    hline(img, 9, 22, 29, ink[0])
    hline(img, 6, 25, 28, pavement[0])

    # 2. Broad blue earthenware crock body (y = 13..28)
    body_bounds = {
        13: (5, 26),
        14: (5, 26),
        15: (5, 26),
        16: (4, 27),
        17: (4, 27),
        18: (4, 27),
        19: (4, 27),
        20: (4, 27),
        21: (4, 27),
        22: (4, 27),
        23: (5, 26),
        24: (5, 26),
        25: (6, 25),
        26: (7, 24),
        27: (8, 23),
        28: (10, 21),
    }

    for y, (xl, xr) in body_bounds.items():
        span = max(1, xr - xl)
        for x in range(xl, xr + 1):
            u = (x - xl) / span
            if u < 0.12:
                col = blue[2]
            elif u < 0.36:
                col = blue[4]
            elif u < 0.64:
                col = blue[3]
            elif u < 0.85:
                col = blue[2]
            else:
                col = blue[1]

            if y >= 26:
                if col == blue[4]:
                    col = blue[3]
                elif col == blue[3]:
                    col = blue[2]
                elif col == blue[2]:
                    col = blue[1]

            put_px(img, x, y, col)

    # Specular ceramic glaze highlight on top-left belly
    for x, y in [
        (8, 18), (9, 18), (10, 18),
        (7, 19), (8, 19), (9, 19), (10, 19),
        (7, 20), (8, 20), (9, 20),
        (8, 21), (9, 21),
        (8, 23), (9, 23),
    ]:
        put_px(img, x, y, blue[5])

    # Curved stoneware incised band around crock belly
    for x in range(5, 27):
        t = (x - 15.5) / 11.5
        y_groove = int(round(20.4 + 2.1 * math.sqrt(max(0.0, 1.0 - t * t))))
        xl, xr = body_bounds[y_groove]
        if xl < x < xr:
            put_px(img, x, y_groove, blue[1] if x < 20 else blue[0])
        if y_groove + 1 in body_bounds:
            xl2, xr2 = body_bounds[y_groove + 1]
            if xl2 < x < xr2:
                if x < 14:
                    put_px(img, x, y_groove + 1, blue[5])
                elif x < 21:
                    put_px(img, x, y_groove + 1, blue[4])
                else:
                    put_px(img, x, y_groove + 1, blue[2])

    # Crock outer outline (darkest blue shade)
    for y, (xl, xr) in body_bounds.items():
        put_px(img, xl, y, blue[0])
        put_px(img, xr, y, blue[0])
        if y == 28:
            hline(img, xl, xr, y, blue[0])
        elif y + 1 in body_bounds:
            nxl, nxr = body_bounds[y + 1]
            for bx in range(xl, nxl):
                put_px(img, bx, y, blue[0])
            for bx in range(nxr + 1, xr + 1):
                put_px(img, bx, y, blue[0])

    # 3. Thick cream handles projecting from the rim on both sides
    # Left handle (x = 1..5, y = 11..17)
    hline(img, 2, 5, 11, cream[0])
    put_px(img, 1, 12, cream[0])
    hline(img, 2, 4, 12, cream[6])
    put_px(img, 5, 12, cream[5])

    put_px(img, 1, 13, cream[0])
    hline(img, 2, 3, 13, cream[5])
    put_px(img, 4, 13, cream[4])
    put_px(img, 5, 13, cream[3])

    put_px(img, 1, 14, cream[0])
    put_px(img, 2, 14, cream[4])
    hline(img, 3, 4, 14, cream[1])
    put_px(img, 5, 14, cream[2])

    put_px(img, 1, 15, cream[0])
    put_px(img, 2, 15, cream[3])
    hline(img, 3, 4, 15, cream[0])
    put_px(img, 5, 15, cream[1])

    put_px(img, 1, 16, cream[0])
    hline(img, 2, 3, 16, cream[2])
    put_px(img, 4, 16, cream[1])
    hline(img, 2, 4, 17, cream[0])

    # Right handle (x = 26..30, y = 11..17)
    hline(img, 26, 29, 11, cream[0])
    put_px(img, 26, 12, cream[4])
    hline(img, 27, 29, 12, cream[5])
    put_px(img, 30, 12, cream[0])

    put_px(img, 26, 13, cream[3])
    hline(img, 27, 28, 13, cream[4])
    put_px(img, 29, 13, cream[3])
    put_px(img, 30, 13, cream[0])

    put_px(img, 26, 14, cream[2])
    hline(img, 27, 28, 14, cream[1])
    put_px(img, 29, 14, cream[2])
    put_px(img, 30, 14, cream[0])

    put_px(img, 26, 15, cream[1])
    hline(img, 27, 28, 15, cream[0])
    put_px(img, 29, 15, cream[1])
    put_px(img, 30, 15, cream[0])

    put_px(img, 27, 16, cream[1])
    hline(img, 28, 29, 16, cream[2])
    put_px(img, 30, 16, cream[0])
    hline(img, 27, 29, 17, cream[0])

    # 4. Back half of rolled blue rim (around y = 8..13)
    for x in range(5, 27):
        t = (x - 15.5) / 10.6
        arc = math.sqrt(max(0.0, 1.0 - t * t))
        y_back = int(round(12.2 - 4.0 * arc))
        put_px(img, x, y_back, blue[0])
        put_px(img, x, y_back + 1, blue[4] if x < 17 else blue[3])
        put_px(img, x, y_back + 2, blue[2] if x < 17 else blue[1])

    # 5. Mound of golden mash with three deep ridges across its top
    mash_cols = {}
    for x in range(7, 25):
        t = (x - 15.5) / 8.8
        y_top = int(round(3.2 + 4.8 * (t * t)))
        y_bot = int(round(15.0 - 2.6 * (t * t)))
        if y_top <= y_bot:
            mash_cols[x] = (y_top, y_bot)

    for x, (y_top, y_bot) in mash_cols.items():
        curve = 1 if 11 <= x <= 20 else 0
        right_bias = 1 if x >= 18 else 0
        far_right = 1 if x >= 21 else 0

        for y in range(y_top, y_bot + 1):
            # Default golden mash base shading
            if x < 13:
                col = yellow[4]
            elif x < 19:
                col = yellow[3]
            else:
                col = yellow[2]

            # Three deep ridges across the top: crests + deep shaded furrows
            r1_crest = 4 + curve
            r1_furrow = 6 + curve
            r2_crest = 7 + curve
            r2_furrow = 9 + curve
            r3_crest = 10 + curve
            r3_furrow = 12 + curve

            if y == r1_crest:
                col = cream[5] if 10 <= x <= 15 else (yellow[5] if not right_bias else yellow[4])
            elif y == r1_crest + 1:
                col = yellow[4] if not right_bias else yellow[3]
            elif y == r1_furrow:
                col = yellow[0] if (14 <= x <= 21) else yellow[1]
            elif y == r2_crest:
                col = cream[5] if 10 <= x <= 16 else (yellow[5] if not far_right else yellow[4])
            elif y == r2_crest + 1:
                col = yellow[4] if not right_bias else yellow[3]
            elif y == r2_furrow:
                col = yellow[0] if (14 <= x <= 21) else yellow[1]
            elif y == r3_crest:
                col = yellow[5] if not right_bias else yellow[4]
            elif y == r3_crest + 1:
                col = yellow[4] if x < 15 else (yellow[3] if x < 20 else yellow[2])
            elif y == r3_furrow:
                col = yellow[0] if (14 <= x <= 21) else yellow[1]
            elif y >= r3_furrow + 1:
                col = yellow[3] if x < 16 else yellow[2]

            put_px(img, x, y, col)

    # Extra buttery highlight flecks on ridge crests
    for x, y in [(12, 5), (13, 5), (11, 8), (12, 8), (13, 8), (11, 11), (12, 11), (13, 11)]:
        put_px(img, x, y, cream[6])

    # Mash top silhouette outline where it mounds above the crock rim
    for x, (y_top, y_bot) in mash_cols.items():
        t = (x - 15.5) / 10.6
        y_back_rim = int(round(12.2 - 4.0 * math.sqrt(max(0.0, 1.0 - t * t))))
        if y_top <= y_back_rim + 1:
            put_px(img, x, y_top, yellow[0])
        if x - 1 not in mash_cols:
            for yy in range(y_top, min(y_bot, y_back_rim + 1) + 1):
                put_px(img, x, yy, yellow[0])
        else:
            prev_top = mash_cols[x - 1][0]
            for yy in range(y_top, min(prev_top - 1, y_back_rim + 1) + 1):
                put_px(img, x, yy, yellow[0])
        if x + 1 not in mash_cols:
            for yy in range(y_top, min(y_bot, y_back_rim + 1) + 1):
                put_px(img, x, yy, yellow[0])
        else:
            next_top = mash_cols[x + 1][0]
            for yy in range(y_top, min(next_top - 1, y_back_rim + 1) + 1):
                put_px(img, x, yy, yellow[0])

    # 6. Front half of thick rolled blue rim wrapping around the mash
    for x in range(5, 27):
        t = (x - 15.5) / 10.5
        arc = math.sqrt(max(0.0, 1.0 - t * t))
        yf = int(round(12.2 + 4.1 * arc))
        if x in (5, 26):
            put_px(img, x, yf - 1, blue[0])
            put_px(img, x, yf, blue[0])
        else:
            # Top plane of front rolled lip
            if x < 15:
                top_c = blue[5]
            elif x < 22:
                top_c = blue[4]
            else:
                top_c = blue[3]
            # Front thickness of rolled lip
            if x < 14:
                mid_c = blue[3]
            elif x < 22:
                mid_c = blue[2]
            else:
                mid_c = blue[1]
            # Overhang shadow onto crock belly
            bot_c = blue[1] if x < 12 else blue[0]

            put_px(img, x, yf - 1, top_c)
            put_px(img, x, yf, mid_c)
            put_px(img, x, yf + 1, bot_c)

    return img


def draw_gingerbread_shutter_tin():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    red = PAL["red"]
    coolwhite = PAL["coolwhite"]
    white = PAL["white"]
    steel = PAL["steel"]
    gw = PAL["floorwood"]
    cream = PAL["cream"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # 1. Contact shadow beneath flat base
    hline(img, 3, 28, 15, pavement[0])
    hline(img, 5, 26, 15, ink[0])

    # 2. Open half-round arched upper lid & pale inner lid (y = 1..9)
    arch_bounds = {
        1: (7, 24),
        2: (5, 26),
        3: (3, 28),
        4: (2, 29),
        5: (2, 29),
        6: (1, 30),
        7: (1, 30),
        8: (1, 30),
        9: (1, 30),
    }

    for y, (xl, xr) in arch_bounds.items():
        for x in range(xl, xr + 1):
            if y == 1 or x == xl or x == xr:
                put_px(img, x, y, red[0])
            elif y == 2 and (x <= xl + 1 or x >= xr - 1):
                put_px(img, x, y, red[4] if x < 16 else red[3])
            elif x == xl + 1:
                # Curved half-round left shutter side wall
                put_px(img, x, y, red[4] if y % 2 == 0 else red[3])
            elif x == xr - 1:
                # Curved half-round right shutter side wall
                put_px(img, x, y, red[2] if y % 2 == 0 else red[1])
            elif y <= 6:
                # Pale inner lid surface with subtle shutter-lid rib texture
                if y == 2:
                    put_px(img, x, y, white[5] if x < 17 else coolwhite[5])
                elif y == 4:
                    put_px(img, x, y, coolwhite[3] if x >= 17 else coolwhite[4])
                elif y == 6:
                    put_px(img, x, y, coolwhite[2] if x >= 18 else coolwhite[3])
                else:
                    if x < 14:
                        put_px(img, x, y, white[5])
                    elif x < 22:
                        put_px(img, x, y, coolwhite[5])
                    else:
                        put_px(img, x, y, coolwhite[4])
            elif y == 7:
                # Inner lid fold seam
                put_px(img, x, y, coolwhite[0] if x < 20 else steel[1])
            else:
                # Deep shaded interior of open tin behind front rim
                put_px(img, x, y, steel[1] if x < 16 else steel[0])

    # Crisp top red lid catchlight on upper-left curve
    hline(img, 7, 15, 2, red[4])
    hline(img, 16, 23, 2, red[3])
    hline(img, 7, 24, 3, coolwhite[5])
    hline(img, 8, 16, 3, white[6])

    # Helper to draw a thick 9x7 5-pointed gingerbread star (left and right stars)
    def draw_side_star(cx, top_y):
        rows = [
            (0, [(0, gw[0])]),
            (1, [(-1, gw[1]), (0, gw[5]), (1, gw[0])]),
            (2, [(-4, gw[0]), (-3, gw[5]), (-2, gw[5]), (-1, gw[4]), (0, gw[4]), (1, gw[4]), (2, gw[3]), (3, gw[3]), (4, gw[0])]),
            (3, [(-4, gw[0]), (-3, gw[1]), (-2, gw[4]), (-1, gw[5]), (0, cream[5]), (1, gw[4]), (2, gw[3]), (3, gw[1]), (4, gw[0])]),
            (4, [(-3, gw[0]), (-2, gw[2]), (-1, gw[4]), (0, gw[3]), (1, gw[3]), (2, gw[2]), (3, gw[0])]),
            (5, [(-3, gw[1]), (-2, gw[3]), (-1, gw[2]), (0, gw[0]), (1, gw[2]), (2, gw[2]), (3, gw[0])]),
            (6, [(-3, gw[0]), (-2, gw[1]), (-1, gw[0]), (1, gw[0]), (2, gw[1]), (3, gw[0])]),
        ]
        for dy, pts in rows:
            for dx, col in pts:
                put_px(img, cx + dx, top_y + dy, col)

    # 3. Left and right thick gingerbread stars overlapping the pale inner lid
    draw_side_star(7, 3)
    draw_side_star(24, 3)

    # 4. Low flat-based red tin front wall & front rim (y = 10..14)
    # Front rim at y = 10
    put_px(img, 1, 10, red[0])
    hline(img, 2, 10, 10, red[5])
    hline(img, 11, 21, 10, red[4])
    hline(img, 22, 28, 10, red[3])
    put_px(img, 29, 10, red[2])
    put_px(img, 30, 10, red[0])

    # Low red front body (y = 11..13) sitting on flat base (y = 14)
    for y in (11, 12, 13):
        xl, xr = (1, 30) if y < 13 else (2, 29)
        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                col = red[0]
            elif x <= 7:
                col = red[4] if y < 13 else red[3]
            elif x <= 20:
                col = red[3] if y < 13 else red[2]
            elif x <= 26:
                col = red[2] if y < 13 else red[1]
            else:
                col = red[1]
            put_px(img, x, y, col)

    # Specular gleam on front-left lacquer curve
    hline(img, 4, 7, 11, red[5])
    # Flat horizontal bottom outline
    hline(img, 2, 29, 14, red[0])

    # 5. Center thick gingerbread star: upper points overlap pale inner lid,
    #    and one single front point juts over the front rim (y = 10..13)
    center_star = [
        # Two upper points overlapping pale inner lid (y = 3..5)
        (3, [(12, gw[0]), (13, gw[0]), (18, gw[0]), (19, gw[0])]),
        (4, [(12, gw[1]), (13, gw[5]), (14, gw[0]), (17, gw[1]), (18, gw[4]), (19, gw[0])]),
        (5, [(11, gw[0]), (12, gw[5]), (13, gw[5]), (14, gw[4]), (15, gw[1]), (16, gw[1]), (17, gw[4]), (18, gw[3]), (19, gw[3]), (20, gw[0])]),
        # Wide side arms (y = 6..8)
        (6, [(10, gw[0]), (11, gw[5]), (12, gw[5]), (13, gw[4]), (14, gw[4]), (15, gw[4]), (16, gw[4]), (17, gw[3]), (18, gw[3]), (19, gw[3]), (20, gw[2]), (21, gw[0])]),
        (7, [(10, gw[0]), (11, gw[2]), (12, gw[4]), (13, gw[4]), (14, gw[5]), (15, cream[6]), (16, cream[5]), (17, gw[4]), (18, gw[3]), (19, gw[2]), (20, gw[1]), (21, gw[0])]),
        (8, [(11, gw[0]), (12, gw[1]), (13, gw[3]), (14, gw[4]), (15, gw[4]), (16, gw[3]), (17, gw[3]), (18, gw[2]), (19, gw[1]), (20, gw[0])]),
        # Tapering into the single front point jutting over front rim y = 10
        (9, [(12, gw[0]), (13, gw[1]), (14, gw[4]), (15, gw[4]), (16, gw[3]), (17, gw[2]), (18, gw[1]), (19, gw[0])]),
        (10, [(13, gw[0]), (14, gw[2]), (15, gw[4]), (16, gw[3]), (17, gw[1]), (18, gw[0])]),
        (11, [(14, gw[0]), (15, gw[4]), (16, gw[3]), (17, gw[0])]),
        # Thick 3D baked cookie vertical edge + outline on front of red tin
        (12, [(14, gw[0]), (15, gw[2]), (16, gw[1]), (17, gw[0])]),
        (13, [(15, gw[0]), (16, gw[0]), (17, red[1])]),
    ]
    for y, pts in center_star:
        for x, col in pts:
            put_px(img, x, y, col)

    return img


def draw_tavern_pipe_organ_bottles():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    darkwood = PAL["darkwood"]
    green = PAL["green"]
    yellow = PAL["yellow"]
    steel = PAL["steel"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # 1. Opaque contact shadow beneath oak foot-pump base
    hline(img, 6, 41, 31, pavement[0])
    hline(img, 9, 38, 31, ink[0])
    hline(img, 5, 42, 30, pavement[0])

    # 2. Wedge-shaped oak foot pump housing, back windchest & flat baseboard
    # Back oak bottle-rack rail (y = 16..18, x = 6..41)
    hline(img, 7, 40, 16, wood[0])
    for x in range(6, 42):
        if x in (6, 41):
            put_px(img, x, 17, wood[0])
            put_px(img, x, 18, wood[0])
        else:
            put_px(img, x, 17, wood[5] if x < 24 else wood[4])
            put_px(img, x, 18, wood[3] if x < 26 else wood[2])

    # Oak windchest top deck where the 5 bottles mount (y = 18..22, x = 5..42)
    hline(img, 6, 41, 18, wood[0])
    for y in (19, 20, 21):
        for x in range(5, 43):
            if x in (5, 42):
                col = wood[0]
            elif x < 16:
                col = cedar[4] if y == 19 else wood[6]
            elif x < 29:
                col = wood[5]
            else:
                col = wood[4] if y < 21 else wood[3]
            put_px(img, x, y, col)

    # Sloped wedge side cheeks framing the pump from back (y=19) down to front toe (y=29)
    # Left wedge cheek (x = 4..9, y = 20..29)
    for y in range(20, 30):
        xl = 5 if y < 23 else 4
        for x in range(xl, 10):
            if x == xl:
                col = wood[0]
            elif x == xl + 1 and y == 20 + (x - 5):
                col = wood[0]
            elif x == 9:
                col = wood[0]
            elif y <= 22:
                col = cedar[5] if x <= 7 else wood[5]
            elif x == xl + 1:
                col = cedar[4] if y < 27 else wood[5]
            else:
                col = wood[4] if y < 27 else wood[3]
            put_px(img, x, y, col)

    # Diagonal wedge bevel highlight on left cheek
    for step, (wx, wy) in enumerate([(6, 20), (6, 21), (5, 22), (5, 23), (5, 24), (5, 25), (5, 26)]):
        put_px(img, wx, wy, cedar[5] if step < 4 else wood[6])

    # Right wedge cheek (x = 38..43, y = 20..29)
    for y in range(20, 30):
        xr = 42 if y < 23 else 43
        for x in range(38, xr + 1):
            if x == xr or x == 38:
                col = wood[0]
            elif y <= 22:
                col = wood[4] if x < 41 else wood[3]
            elif x == 39:
                col = wood[3]
            else:
                col = wood[2] if y < 27 else wood[1]
            put_px(img, x, y, col)

    # Dark pleated leather bellows accordion tucked under the raised front pedal (x = 9..38, y = 26..28)
    for y in (26, 27, 28):
        for x in range(10, 38):
            if y == 27:
                col = darkwood[0]
            else:
                if (x + y) % 3 == 0:
                    col = darkwood[1]
                elif x < 24:
                    col = darkwood[4]
                else:
                    col = darkwood[2]
            put_px(img, x, y, col)

    # Flat oak bottom baseboard across the entire foot pump (y = 29..30, x = 4..43)
    for x in range(4, 44):
        if x in (4, 43):
            put_px(img, x, 29, wood[0])
        elif x < 17:
            put_px(img, x, 29, wood[4])
        elif x < 31:
            put_px(img, x, 29, wood[3])
        else:
            put_px(img, x, 29, wood[2])
    hline(img, 5, 42, 30, wood[0])

    # Brass corner rivets on wedge cheeks
    put_px(img, 7, 27, yellow[4])
    put_px(img, 40, 27, yellow[3])

    # 3. Five green bottles rising by height with stepped open mouths
    # Bottle X positions: 5 bottles * 6px wide + 1px organ-rack spacer = x 7..40
    bottles = [
        (7, 13),   # Bottle 1 (shortest): top_y = 13
        (14, 10),  # Bottle 2: top_y = 10
        (21, 7),   # Bottle 3: top_y = 7
        (28, 4),   # Bottle 4: top_y = 4
        (35, 1),   # Bottle 5 (tallest): top_y = 1
    ]
    base_y = 20

    # Brass clamp pins in the 1px spacers along the organ rack rail
    for gx in (13, 20, 27, 34):
        put_px(img, gx, 17, yellow[4])
        put_px(img, gx, 18, wood[2])
        put_px(img, gx, 19, wood[1])

    for bx, top_y in bottles:
        # 3-row 3/4 open bottle mouth with flared glass lip and dark hollow bore
        # Row top_y: curved back rim (4px wide)
        put_px(img, bx + 1, top_y, green[0])
        put_px(img, bx + 2, top_y, green[4])
        put_px(img, bx + 3, top_y, green[3])
        put_px(img, bx + 4, top_y, green[0])

        # Row top_y + 1: flared 6px lip surrounding 2px dark open mouth interior
        put_px(img, bx + 0, top_y + 1, green[0])
        put_px(img, bx + 1, top_y + 1, green[5])
        put_px(img, bx + 2, top_y + 1, green[0])
        put_px(img, bx + 3, top_y + 1, green[0])
        put_px(img, bx + 4, top_y + 1, green[3])
        put_px(img, bx + 5, top_y + 1, green[0])

        # Row top_y + 2: lit front lip underside (4px wide)
        put_px(img, bx + 1, top_y + 2, green[0])
        put_px(img, bx + 2, top_y + 2, green[5])
        put_px(img, bx + 3, top_y + 2, green[4])
        put_px(img, bx + 4, top_y + 2, green[0])

        # Narrow 4px neck (1px on shortest bottle, scaling smoothly up to 3px on tallest)
        total_h = base_y - top_y + 1
        if total_h <= 9:
            neck_rows = 1
        elif total_h <= 15:
            neck_rows = 2
        else:
            neck_rows = 3

        neck_start = top_y + 3
        neck_end = neck_start + neck_rows - 1
        for ny in range(neck_start, neck_end + 1):
            put_px(img, bx + 1, ny, green[0])
            put_px(img, bx + 2, ny, green[4])
            put_px(img, bx + 3, ny, green[2])
            put_px(img, bx + 4, ny, green[0])

        # Sloping 6px bottle shoulder
        sy = neck_end + 1
        put_px(img, bx + 0, sy, green[0])
        put_px(img, bx + 1, sy, green[4])
        put_px(img, bx + 2, sy, green[5])
        put_px(img, bx + 3, sy, green[3])
        put_px(img, bx + 4, sy, green[2])
        put_px(img, bx + 5, sy, green[0])

        # Cylindrical green glass body down to base_y
        for cy in range(sy + 1, base_y + 1):
            put_px(img, bx + 0, cy, green[0])
            # Left specular highlight streak
            if cy < base_y - 1:
                put_px(img, bx + 1, cy, green[5] if (cy - sy) % 4 != 0 else green[4])
            else:
                put_px(img, bx + 1, cy, green[4])
            # Mid emerald glass with subtle bottom light refraction
            if cy == base_y - 1:
                put_px(img, bx + 2, cy, green[4])
                put_px(img, bx + 3, cy, green[3])
            elif cy == base_y:
                put_px(img, bx + 2, cy, green[2])
                put_px(img, bx + 3, cy, green[1])
            else:
                put_px(img, bx + 2, cy, green[3])
                put_px(img, bx + 3, cy, green[2])
            put_px(img, bx + 4, cy, green[1])
            put_px(img, bx + 5, cy, green[0])

        # Brass pipe-socket collar where bottle enters the oak windchest (y = 21)
        put_px(img, bx + 0, 21, wood[0])
        put_px(img, bx + 1, 21, yellow[4])
        put_px(img, bx + 2, 21, yellow[3])
        put_px(img, bx + 3, 21, yellow[2])
        put_px(img, bx + 4, 21, yellow[1])
        put_px(img, bx + 5, 21, wood[0])

    # 4. Single broad bellows pedal at the front (x = 9..38, y = 22..27)
    # Hinge channel & metal hinge plates at y = 22
    hline(img, 9, 38, 22, wood[0])
    for hx in (13, 32):
        put_px(img, hx, 22, steel[2])
        put_px(img, hx + 1, 22, steel[5])
        put_px(img, hx + 2, 22, steel[3])

    # Broad sloped oak pedal top tread plane (y = 23..25)
    for y in (23, 24, 25):
        put_px(img, 9, y, wood[0])
        put_px(img, 38, y, wood[0])
        for x in range(10, 38):
            if x < 18:
                col = cedar[4] if y == 23 else wood[6]
            elif x < 29:
                col = wood[5]
            else:
                col = wood[4]
            put_px(img, x, y, col)

    # Carved non-slip foot tread ridge across the broad pedal
    hline(img, 12, 35, 24, wood[3])
    hline(img, 12, 25, 25, cedar[5])
    hline(img, 26, 35, 25, wood[5])

    # Front bevel & thick front edge of the broad pedal overhanging the bellows (y = 26..27)
    put_px(img, 9, 26, wood[0])
    hline(img, 10, 24, 26, cedar[5])
    hline(img, 25, 37, 26, wood[5])
    put_px(img, 38, 26, wood[0])

    put_px(img, 9, 27, wood[0])
    hline(img, 10, 22, 27, wood[3])
    hline(img, 23, 32, 27, wood[2])
    hline(img, 33, 37, 27, wood[1])
    put_px(img, 38, 27, wood[0])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    random.seed(16034)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-parsnip-mash-crock", (32, 32), draw_parsnip_mash_crock()),
        ("fa-gingerbread-shutter-tin", (32, 16), draw_gingerbread_shutter_tin()),
        ("fa-tavern-pipe-organ-bottles", (48, 32), draw_tavern_pipe_organ_bottles()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()