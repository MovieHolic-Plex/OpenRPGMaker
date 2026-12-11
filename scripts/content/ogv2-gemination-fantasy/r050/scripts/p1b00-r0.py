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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PAL = {k: [hex_to_rgb(c) for c in v] for k, v in PALETTE_HEX.items()}
VALID_RGB = {rgb for ramp in PAL.values() for rgb in ramp}


def px(img, x, y, rgb):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), (rgb[0], rgb[1], rgb[2], 255))


def hspan(img, x0, x1, y, rgb):
    for x in range(x0, x1 + 1):
        px(img, x, y, rgb)


def draw_contact_ellipse(img, cx, cy, rx, ry):
    c_in = PAL["asphalt"][0]
    c_out = PAL["asphalt"][1]
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d = dx * dx + dy * dy
            if d <= 0.62:
                px(img, x, y, c_in)
            elif d <= 1.0:
                px(img, x, y, c_out)


def draw_saddle_flask():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    G = PAL["green"]
    M = PAL["midori"]
    O = PAL["orange"]
    Y = PAL["yellow"]

    # Grounded contact shadow beneath both saddle lobes and bridge
    draw_contact_ellipse(img, 8.5, 28.5, 5.2, 1.8)
    draw_contact_ellipse(img, 22.5, 28.5, 5.2, 1.8)
    draw_contact_ellipse(img, 15.5, 28.0, 6.0, 1.5)

    # Broad saddle-shaped flask body bounds per column x (symmetric about 15.5)
    half_bounds = {
        2: (17, 23),
        3: (14, 26),
        4: (11, 27),
        5: (8, 28),
        6: (8, 28),
        7: (8, 28),
        8: (8, 28),
        9: (8, 28),
        10: (8, 28),
        11: (11, 28),
        12: (12, 28),
        13: (13, 27),
        14: (13, 27),
        15: (13, 27),
    }
    bounds = {}
    for x, b in half_bounds.items():
        bounds[x] = b
        bounds[31 - x] = b

    mask = [[False] * 32 for _ in range(32)]
    for x, (yt, yb) in bounds.items():
        for y in range(yt, yb + 1):
            mask[y][x] = True

    # Add flanged open rim silhouettes on left neck (cx=7.5) and right neck (cx=23.5)
    for ox in (0, 16):
        for x in range(5 + ox, 11 + ox):
            mask[2][x] = True
            mask[7][x] = True
        for y in range(3, 7):
            for x in range(4 + ox, 12 + ox):
                mask[y][x] = True

    # Base fill and 3/4 green glass shading before inner liquid and rim details
    for y in range(32):
        for x in range(32):
            if not mask[y][x]:
                continue
            # Check 4-neighbor boundary for material-darkest outline
            is_edge = (
                x == 0
                or x == 31
                or y == 0
                or y == 31
                or not mask[y - 1][x]
                or not mask[y + 1][x]
                or not mask[y][x - 1]
                or not mask[y][x + 1]
            )
            if is_edge:
                px(img, x, y, G[0])
                continue

            # Neck cylinders (y = 8..11)
            if y <= 11:
                local_u = (x - 5) / 5.0 if x < 16 else (x - 21) / 5.0
                if local_u < 0.35:
                    c = G[5] if x < 16 else G[4]
                elif local_u < 0.7:
                    c = G[3]
                else:
                    c = G[2] if x < 16 else G[1]
                px(img, x, y, c)
                continue

            # 3/4 Top plane of the saddle shoulders & dipped bridge (y = 12..16)
            saddle_front_ridge = 15 if (12 <= x <= 19) else 16
            if y <= saddle_front_ridge:
                if x <= 11:
                    c = G[5] if (y in (14, 15, 16) and 5 <= x <= 9) else G[4]
                elif x <= 19:
                    c = G[5] if y == 15 and 12 <= x <= 17 else G[4]
                else:
                    c = G[4] if (y in (14, 15) and 21 <= x <= 24) else G[3]
                px(img, x, y, c)
                continue

            # Lower glass wall and thick glass base (around & below the amber band)
            u = (x - 2) / 27.0
            yb = bounds[x][1]
            if y >= yb - 2:
                # Thick refracting green glass base at bottom of belly
                if u < 0.35:
                    c = G[3] if y == yb - 2 else G[2]
                elif u < 0.72:
                    c = G[2] if y == yb - 2 else G[1]
                else:
                    c = G[1]
            else:
                if u < 0.25:
                    c = G[4]
                elif u < 0.55:
                    c = G[3]
                elif u < 0.80:
                    c = G[2]
                else:
                    c = G[1]
            px(img, x, y, c)

    # Continuous band of amber liquid across the entire broad belly (x = 4..27)
    for x in range(4, 28):
        # Gentle 3/4 cylindrical/saddle curve across the broad belly
        in_middle = 11 <= x <= 20
        y_meniscus_back = 18 if in_middle else 17
        y_meniscus_front = 19 if (9 <= x <= 22) else 18
        y_amber_bot = 24 if (x in (4, 27) or (13 <= x <= 18)) else 25
        if x in (4, 27):
            y_amber_bot = 23

        u = (x - 4) / 23.0
        for y in range(y_meniscus_back, y_amber_bot + 1):
            if not mask[y][x]:
                continue
            # Keep at least 1px outer outline + 1px glass wall
            if not mask[y][x - 1] or not mask[y][x + 1] or not mask[y + 1][x]:
                continue

            if y <= y_meniscus_front:
                # 3/4 visible top surface (meniscus) of the amber liquid inside glass
                if y == y_meniscus_front and (6 <= x <= 10 or 13 <= x <= 17):
                    c = Y[5]
                elif u < 0.45:
                    c = Y[4]
                elif u < 0.78:
                    c = O[4]
                else:
                    c = Y[3]
            else:
                # Deep glowing front band of amber liquid
                v = (y - y_meniscus_front) / max(1.0, (y_amber_bot - y_meniscus_front))
                if u < 0.24:
                    c = O[4] if v < 0.55 else O[3]
                elif u < 0.52:
                    c = O[3] if v < 0.65 else O[2]
                elif u < 0.78:
                    c = O[2] if v < 0.65 else O[1]
                else:
                    c = O[1] if v < 0.6 else O[0]
            px(img, x, y, c)

    # Detailed 3/4 open mouths on both flanged glass necks
    for ox, is_right in ((0, False), (16, True)):
        # Top outline
        hspan(img, 5 + ox, 10 + ox, 2, G[0])
        # Back rim top surface
        px(img, 4 + ox, 3, G[0])
        px(img, 5 + ox, 3, G[4] if is_right else G[5])
        px(img, 6 + ox, 3, G[5])
        px(img, 7 + ox, 3, G[5] if not is_right else G[4])
        px(img, 8 + ox, 3, G[4])
        px(img, 9 + ox, 3, G[4] if not is_right else G[3])
        px(img, 10 + ox, 3, G[3] if not is_right else G[2])
        px(img, 11 + ox, 3, G[0])

        # Open hollow neck interior (2px tall x 4px wide dark opening)
        px(img, 4 + ox, 4, G[0])
        px(img, 5 + ox, 4, G[5] if not is_right else G[4])
        px(img, 6 + ox, 4, G[0])
        px(img, 7 + ox, 4, G[0])
        px(img, 8 + ox, 4, G[1])
        px(img, 9 + ox, 4, G[1])
        px(img, 10 + ox, 4, G[3] if not is_right else G[2])
        px(img, 11 + ox, 4, G[0])

        px(img, 4 + ox, 5, G[0])
        px(img, 5 + ox, 5, G[4])
        px(img, 6 + ox, 5, G[1])
        px(img, 7 + ox, 5, G[1])
        px(img, 8 + ox, 5, G[2])
        px(img, 9 + ox, 5, G[2])
        px(img, 10 + ox, 5, G[3] if not is_right else G[2])
        px(img, 11 + ox, 5, G[0])

        # Front rim lip catching top-left light
        px(img, 4 + ox, 6, G[0])
        px(img, 5 + ox, 6, G[4])
        px(img, 6 + ox, 6, G[5])
        px(img, 7 + ox, 6, G[5])
        px(img, 8 + ox, 6, G[5] if not is_right else G[4])
        px(img, 9 + ox, 6, G[4] if not is_right else G[3])
        px(img, 10 + ox, 6, G[2] if not is_right else G[1])
        px(img, 11 + ox, 6, G[0])

        # Underside collar shadow beneath flanged rim
        px(img, 5 + ox, 7, G[0])
        px(img, 6 + ox, 7, G[3] if not is_right else G[2])
        px(img, 7 + ox, 7, G[2])
        px(img, 8 + ox, 7, G[2] if not is_right else G[1])
        px(img, 9 + ox, 7, G[1])
        px(img, 10 + ox, 7, G[0])

        # Neck base contour cue where cylinder meets 3/4 saddle shoulder
        px(img, 6 + ox, 12, G[3])
        px(img, 7 + ox, 12, G[3])
        px(img, 8 + ox, 12, G[2])
        px(img, 9 + ox, 12, G[2] if not is_right else G[1])

    # Crisp glass specular highlights passing down left shoulder & glinting over amber belly
    draw.point([(6, 8), (6, 9), (6, 10), (5, 13), (5, 14), (4, 16), (4, 17)], fill=(*M[7], 255))
    draw.point([(5, 19), (5, 20), (13, 15), (14, 15)], fill=(*M[7], 255))
    draw.point([(22, 8), (22, 9), (22, 14)], fill=(*G[5], 255))
    # Subtle glass refraction highlight along lower left base below amber
    draw.point([(6, 26), (7, 26), (8, 26), (14, 25), (15, 25)], fill=(*G[4], 255))

    return img


def draw_cauldron_ladle_rest():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    W = PAL["wood"]
    CD = PAL["cedar"]
    AK = PAL["aka"]
    OR = PAL["orange"]
    INK = PAL["ink"]
    RT = PAL["rooftile"]
    PK = PAL["pink"]
    NV = PAL["navy"]

    # 0. Contact shadows under the oak stand feet and under the overhanging cauldron-sized bowl
    draw_contact_ellipse(img, 25.5, 16.5, 4.2, 1.6)
    draw_contact_ellipse(img, 20.5, 23.0, 4.5, 1.7)
    draw_contact_ellipse(img, 9.8, 28.8, 6.2, 1.9)

    def paint_box_block(x0, y0, x1, y1, top_rows=2):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if x in (x0, x1) or y in (y0, y1):
                    px(img, x, y, W[0])
                elif y <= y0 + top_rows:
                    c = CD[5] if (y == y0 + 1 and x < (x0 + x1) // 2 + 1) else (W[6] if x < x1 - 1 else W[5])
                    px(img, x, y, c)
                else:
                    if x <= (x0 + x1) // 2:
                        c = W[4] if y < y1 - 1 else W[3]
                    else:
                        c = W[2] if x < x1 - 1 else W[1]
                    px(img, x, y, c)

    # 1. Low Oak Stand: Back foot block, low stretcher rail, and left end of front foot cross-piece
    paint_box_block(22, 11, 29, 17, top_rows=2)

    # Stretcher rail connecting back foot (23..26, 14..16) forward-left to front foot (17..22, 18..21)
    for step in range(8):
        bx = 23 - int(step * 0.75)
        by = 14 + int(step * 0.65)
        px(img, bx - 1, by - 1, W[0])
        px(img, bx, by - 1, W[6])
        px(img, bx + 1, by - 1, W[5])
        px(img, bx + 2, by - 1, W[0])
        px(img, bx - 1, by, W[0])
        px(img, bx, by, W[4])
        px(img, bx + 1, by, W[2])
        px(img, bx + 2, by, W[0])

    # Left end of the wide oak front-foot cross-bar peeking behind the bowl neck
    paint_box_block(10, 11, 15, 16, top_rows=2)

    # Back/Upper-left prong of the oak fork (behind the ladle shaft)
    paint_box_block(14, 7, 17, 14, top_rows=1)
    # Fork U-saddle block bridging between back prong and front prong
    paint_box_block(16, 13, 21, 18, top_rows=2)

    # Prominent Front Foot of the oak stand (clearly visible behind/beside the projecting bowl)
    paint_box_block(17, 18, 24, 23, top_rows=2)
    # Wood grain detail on front foot
    px(img, 19, 21, W[3])
    px(img, 20, 22, W[2])
    px(img, 25, 15, W[2])

    # 2. Copper Ladle Shaft & Hooked Handle (passes cleanly through the oak fork notch)
    for i in range(28):
        t = i / 27.0
        sx = 14.5 + t * 12.5
        sy = 16.5 - t * 12.5
        ix, iy = int(round(sx)), int(round(sy))
        px(img, ix - 1, iy - 1, AK[0])
        px(img, ix, iy - 1, AK[0])
        px(img, ix - 1, iy, AK[7] if t > 0.25 else AK[6])
        px(img, ix, iy, OR[4])
        px(img, ix + 1, iy, OR[3])
        px(img, ix, iy + 1, AK[3])
        px(img, ix + 1, iy + 1, AK[1])
        px(img, ix + 1, iy + 2, AK[0])
        px(img, ix + 2, iy + 1, AK[0])

    # Forged hooked copper hanger loop at the top-right end of the handle
    hook_pts = [
        (27, 2, AK[0]), (28, 2, AK[0]), (29, 2, AK[0]),
        (26, 3, AK[0]), (27, 3, AK[7]), (28, 3, AK[6]), (29, 3, OR[3]), (30, 3, AK[0]),
        (28, 4, AK[0]), (29, 4, OR[4]), (30, 4, AK[2]), (31, 4, AK[0]),
        (28, 5, AK[0]), (29, 5, OR[3]), (30, 5, AK[1]), (31, 5, AK[0]),
        (28, 6, AK[0]), (29, 6, AK[3]), (30, 6, AK[0]),
        (28, 7, AK[0]), (29, 7, AK[0]),
    ]
    for hx, hy, hc in hook_pts:
        px(img, hx, hy, hc)

    # 3. Front-right prong of the oak fork (drawn over the copper shaft so the ladle nests inside!)
    for y in range(10, 19):
        for x in range(19, 24):
            if y == 10:
                if 20 <= x <= 22:
                    px(img, x, y, W[0])
            elif x in (19, 23):
                px(img, x, y, W[0])
            elif y == 11:
                px(img, x, y, CD[5] if x == 20 else W[6])
            else:
                if x == 20:
                    px(img, x, y, W[5] if y < 16 else W[4])
                elif x == 21:
                    px(img, x, y, W[4] if y < 15 else W[3])
                else:
                    px(img, x, y, W[2] if y < 16 else W[1])
    # Seamlessly blend front prong base into the front foot top plane
    px(img, 20, 19, W[6])
    px(img, 21, 19, W[5])
    px(img, 22, 19, W[5])

    # 4. Cauldron-sized Bowl-Up Copper Bowl projecting well past the front foot (x=2..18, y=15..29)
    cx, cy_rim = 10.0, 19.0
    rx_out, ry_out = 8.2, 4.2
    rx_in, ry_in = 6.3, 2.8

    bowl_mask = [[False] * 32 for _ in range(32)]
    for y in range(14, 30):
        for x in range(1, 20):
            dx = x - cx
            # Top 3/4 rim ellipse
            in_rim = (dx / rx_out) ** 2 + ((y - cy_rim) / ry_out) ** 2 <= 1.0
            # Deep cauldron-sized hemispherical belly hanging below cy_rim
            in_belly = y >= cy_rim and (dx / 8.1) ** 2 + ((y - 19.2) / 9.9) ** 2 <= 1.0
            if in_rim or in_belly:
                bowl_mask[y][x] = True

    for y in range(14, 30):
        for x in range(1, 20):
            if not bowl_mask[y][x]:
                continue
            is_edge = (
                not bowl_mask[y - 1][x]
                or not bowl_mask[y + 1][x]
                or not bowl_mask[y][x - 1]
                or not bowl_mask[y][x + 1]
            )
            if is_edge:
                px(img, x, y, AK[0])
                continue

            dx = x - cx
            dy_rim = y - cy_rim
            d_in = (dx / rx_in) ** 2 + (dy_rim / ry_in) ** 2
            d_out = (dx / rx_out) ** 2 + (dy_rim / ry_out) ** 2

            if d_in <= 1.0:
                # Concave bowl-up interior heavily stained violet from cauldron brewing
                # Upper-left inner wall sits in shadow under the rim; lower-right catches top-left light
                if dy_rim < -1.1 or (dx < -2.2 and dy_rim < 0.3):
                    c = INK[0] if dy_rim < -1.7 else INK[1]
                elif d_in > 0.74 and dx > 2.2 and dy_rim < 0.0:
                    # Small peek of inner copper near upper-right rim transition
                    c = AK[3]
                else:
                    # Layered violet tide-rings and deep pooled potion residue
                    ring = (dx + 1.5) / 6.5 + (dy_rim + 1.0) / 3.2
                    if 0.65 <= ring <= 1.05 and dy_rim >= 0.2:
                        c = NV[5] if (x in (11, 12) and y == 20) else NV[4]
                    elif ring > 0.45:
                        c = PK[2] if (x + y) % 2 == 0 else NV[3]
                    elif ring > 0.12:
                        c = PK[1] if y >= 19 else RT[1]
                    else:
                        c = INK[2]
                px(img, x, y, c)
            elif d_out <= 1.05 and y <= 23:
                # Thick rolled copper rim of the bowl
                if dx < 1.5 and dy_rim < 0:
                    c = AK[7] if dx < -2.0 else AK[6]
                elif dy_rim >= 0 and dx < 2.0:
                    c = AK[7] if -3.5 <= dx <= 0.5 else AK[6]
                else:
                    c = OR[4] if dy_rim < 1.0 else OR[3]
                px(img, x, y, c)
            else:
                # Deep hammered copper outer belly projecting forward
                u = (dx + 8.0) / 16.0
                v = (y - 20.0) / 9.0
                light = (1.0 - u) * 0.72 + (1.0 - v) * 0.28
                if light > 0.74:
                    c = AK[7] if (22 <= y <= 24 and 4 <= x <= 6) else AK[6]
                elif light > 0.58:
                    c = OR[4]
                elif light > 0.43:
                    c = OR[3]
                elif light > 0.28:
                    c = AK[4] if y < 27 else AK[3]
                else:
                    c = AK[2] if u < 0.84 else AK[1]
                px(img, x, y, c)

    # Violet stain creeping over the front-left copper lip & dripping slightly
    stain_lip = [
        (5, 21, RT[1]), (6, 21, PK[1]), (7, 22, PK[2]),
        (6, 22, RT[1]), (6, 23, INK[1]), (7, 23, RT[1]),
        (13, 21, PK[1]), (14, 20, RT[1]),
    ]
    for sx, sy, sc in stain_lip:
        px(img, sx, sy, sc)

    # Forged copper collar & rivet where the massive bowl joins the shaft right before the fork
    px(img, 15, 16, AK[6])
    px(img, 16, 16, OR[4])
    px(img, 16, 17, AK[7])
    px(img, 17, 17, AK[2])

    return img


def draw_split_pigment_pail():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ST = PAL["steel"]
    YL = PAL["yellow"]
    RD = PAL["red"]

    # 0. Contact shadow beneath stout tin pail
    draw_contact_ellipse(img, 15.5, 28.2, 10.2, 2.2)

    # 1. Stout Tin Pail front cylindrical body (tapers slightly from x=4..27 at y=13 to x=6..25 at y=26)
    cx = 15.5
    body_mask = [[False] * 32 for _ in range(32)]
    for y in range(13, 30):
        t = max(0.0, min(1.0, (y - 13.0) / 13.0))
        half_w = 11.5 - t * 2.0
        for x in range(3, 29):
            dx = abs(x - cx)
            if y <= 25:
                if dx <= half_w:
                    body_mask[y][x] = True
            else:
                # Curved elliptical bottom chime of cylinder
                if (dx / 9.5) ** 2 + ((y - 25.2) / 3.6) ** 2 <= 1.0:
                    body_mask[y][x] = True

    for y in range(13, 30):
        row_xs = [x for x in range(32) if body_mask[y][x]]
        if not row_xs:
            continue
        x_min, x_max = min(row_xs), max(row_xs)
        span = max(1.0, float(x_max - x_min))
        for x in row_xs:
            is_edge = (
                not body_mask[y + 1][x]
                or not body_mask[y][x - 1]
                or not body_mask[y][x + 1]
            )
            if is_edge:
                px(img, x, y, ST[0])
                continue

            u = (x - x_min) / span
            if u < 0.11:
                idx = 3
            elif u < 0.22:
                idx = 5
            elif u < 0.35:
                idx = 6
            elif u < 0.52:
                idx = 4
            elif u < 0.69:
                idx = 3
            elif u < 0.85:
                idx = 2
            else:
                idx = 1 if u < 0.94 else 2

            # Stamped horizontal tin rib across the stout middle & bottom chime highlight
            rib_y = int(round(20.6 + 2.5 * math.sqrt(max(0.0, 1.0 - ((x - cx) / 10.8) ** 2))))
            bot_y = int(round(25.0 + 3.4 * math.sqrt(max(0.0, 1.0 - ((x - cx) / 9.5) ** 2))))
            if y == rib_y:
                idx = min(6, idx + 1)
            elif y == rib_y + 1:
                idx = max(1, idx - 1)
            elif y == bot_y - 1:
                idx = min(6, idx + 1)

            px(img, x, y, ST[idx])

    # 2. Rolled Open Top Rim & Divided Open Basin (cy=13.0, rx=12.0, ry=4.6)
    cy_top = 13.0
    rx_rim, ry_rim = 12.0, 4.6
    rx_in, ry_in = 10.1, 3.4

    # Under-rim shadow crease on front tin wall so the rolled lip stands out
    for x in range(4, 28):
        inside_val = 1.0 - ((x - cx) / rx_rim) ** 2
        if inside_val > 0:
            y_front_rim = int(round(cy_top + ry_rim * math.sqrt(inside_val)))
            if body_mask[y_front_rim + 1][x] and 5 <= x <= 26:
                px(img, x, y_front_rim + 1, ST[1] if x > 14 else ST[2])

    for y in range(8, 19):
        for x in range(3, 29):
            d_rim = ((x - cx) / rx_rim) ** 2 + ((y - cy_top) / ry_rim) ** 2
            if d_rim > 1.0:
                continue

            d_in = ((x - cx) / rx_in) ** 2 + ((y - cy_top) / ry_in) ** 2
            # Divider line running diagonally across open top from (17.2, 9.0) to (13.6, 17.0)
            div_x = 17.2 - (y - 9.0) * 0.45

            if d_in <= 1.0:
                if abs(x - div_x) <= 0.82:
                    # Rigid tin divider wall bisecting the open top
                    px(img, x, y, ST[6] if y >= 11 else ST[5])
                elif abs(x - div_x) <= 1.45:
                    # Crisp dark divider border against both pigments
                    px(img, x, y, YL[0] if x < div_x else ST[0])
                elif x < div_x:
                    # LEFT SIDE: Rich Yellow Ochre pigment
                    d_sh = ((x - cx) / rx_in) ** 2 + ((y - (cy_top + 0.9)) / ry_in) ** 2
                    if y <= 10 and d_sh > 0.82:
                        c = ST[2]  # 1px inner tin wall under back-left lip
                    else:
                        # Mounded powdery yellow ochre lit from top-left
                        dist_crest = math.hypot((x - 9.5) / 3.5, (y - 12.6) / 1.8)
                        if dist_crest < 0.58:
                            c = YL[5]
                        elif dist_crest < 1.15:
                            c = YL[4]
                        elif y <= 10 or x >= div_x - 2.3:
                            c = YL[2] if y > 10 else YL[1]
                        else:
                            c = YL[3]
                    px(img, x, y, c)
                else:
                    # RIGHT / OPPOSITE SIDE: Thick Red pigment brimming toward the front-right lip
                    if y <= 10 and (((x - cx) / rx_in) ** 2 + ((y - (cy_top + 0.8)) / ry_in) ** 2 > 0.85):
                        c = ST[1]  # 1px inner tin wall under back-right lip
                    elif y <= 10:
                        c = RD[1]
                    else:
                        # Glossy viscous red pigment swelling up toward front-right lip
                        dist_pool = math.hypot((x - 20.5) / 3.8, (y - 14.0) / 1.8)
                        if dist_pool < 0.55:
                            c = RD[5] if (x in (20, 21) and y == 14) else RD[4]
                        elif dist_pool < 1.15:
                            c = RD[3]
                        else:
                            c = RD[2] if x < 24 else RD[1]
                    px(img, x, y, c)
            else:
                # Rolled tin top rim surrounding the open top
                # Outer perimeter outline along top/sides
                d_outer_edge = ((x - cx) / (rx_rim - 0.85)) ** 2 + ((y - cy_top) / (ry_rim - 0.85)) ** 2
                if d_outer_edge > 1.0 and (y <= 13 or x <= 4 or x >= 27):
                    px(img, x, y, ST[0])
                elif y >= 17 and d_outer_edge > 1.05:
                    px(img, x, y, ST[1])
                elif abs(x - div_x) <= 0.75 and 9 <= y <= 17:
                    # Divider slot gripping across the back and front tin rims
                    px(img, x, y, ST[6] if y >= 13 else ST[4])
                else:
                    if x < 15:
                        c = ST[6] if y >= 11 else ST[5]
                    elif x < 22:
                        c = ST[5] if y >= 14 else ST[4]
                    else:
                        c = ST[4] if y >= 14 else ST[3]
                    px(img, x, y, c)

    # Tiny yellow ochre smudge on left inner lip for lived-in detail
    px(img, 6, 15, YL[3])
    px(img, 7, 15, YL[4])

    # 3. Thick Red Drip surging over the opposite (front-right) lip and running down the tin wall
    drip_pixels = [
        # Surge cresting thickly over the front-right tin lip (x=18..24, y=15..17)
        (18, 15, RD[2]), (19, 15, RD[3]), (20, 15, RD[4]), (21, 15, RD[4]), (22, 15, RD[3]), (23, 15, RD[2]),
        (18, 16, RD[0]), (19, 16, RD[4]), (20, 16, RD[5]), (21, 16, RD[4]), (22, 16, RD[3]), (23, 16, RD[3]), (24, 16, RD[0]),
        (18, 17, RD[0]), (19, 17, RD[4]), (20, 17, RD[4]), (21, 17, RD[3]), (22, 17, RD[2]), (23, 17, RD[2]), (24, 17, RD[0]),
        # Upper thick stream + smaller secondary side drip on right (y=18..20)
        (19, 18, RD[0]), (20, 18, RD[4]), (21, 18, RD[3]), (22, 18, RD[0]), (23, 18, RD[2]), (24, 18, RD[0]),
        (19, 19, RD[0]), (20, 19, RD[4]), (21, 19, RD[2]), (22, 19, RD[0]), (23, 19, RD[1]), (24, 19, RD[0]),
        (19, 20, RD[0]), (20, 20, RD[3]), (21, 20, RD[2]), (22, 20, RD[0]), (23, 20, RD[0]),
        # Heavy bulbous hanging droplet head (x=18..22, y=21..25)
        (18, 21, RD[0]), (19, 21, RD[4]), (20, 21, RD[3]), (21, 21, RD[2]), (22, 21, RD[0]),
        (18, 22, RD[0]), (19, 22, RD[5]), (20, 22, RD[4]), (21, 22, RD[2]), (22, 22, RD[0]),
        (18, 23, RD[0]), (19, 23, RD[4]), (20, 23, RD[3]), (21, 23, RD[1]), (22, 23, RD[0]),
        (19, 24, RD[0]), (20, 24, RD[2]), (21, 24, RD[1]), (22, 24, RD[0]),
        (20, 25, RD[0]), (21, 25, RD[0]),
        # Crisp cast shadow on the tin wall right beside the thick drip
        (23, 21, ST[0]), (23, 22, ST[0]), (23, 23, ST[0]), (23, 24, ST[0]),
    ]
    for dx, dy, dc in drip_pixels:
        px(img, dx, dy, dc)

    # 4. Riveted side ear-lugs and Raised Hoop Handle arcing cleanly above the open top
    # Left ear-lug (x=2..4, y=11..15)
    for ly in range(11, 16):
        for lx in range(2, 5):
            if lx == 2 or ly in (11, 15):
                px(img, lx, ly, ST[0])
            else:
                px(img, lx, ly, ST[1] if (lx == 3 and ly == 13) else ST[5])
    # Right ear-lug (x=27..29, y=11..15)
    for ly in range(11, 16):
        for lx in range(27, 30):
            if lx == 29 or ly in (11, 15):
                px(img, lx, ly, ST[0])
            else:
                px(img, lx, ly, ST[1] if (lx == 28 and ly == 13) else ST[3])

    # Raised hoop handle arch (symmetric pixel-clean curve from lugs up to grip sleeve at y=1..4)
    arch_offsets = {
        3: (9, 11),
        4: (7, 9),
        5: (6, 8),
        6: (5, 7),
        7: (4, 6),
        8: (3, 5),
        9: (3, 5),
        10: (2, 4),
        11: (2, 4),
    }
    for x_left, (ya, yb) in arch_offsets.items():
        # Left rising arm (lit from top-left)
        px(img, x_left, ya, ST[0])
        px(img, x_left, ya + 1, ST[6] if x_left >= 5 else ST[5])
        px(img, x_left, yb, ST[0])
        # Right descending arm (shaded slightly darker on right)
        x_right = 31 - x_left
        px(img, x_right, ya, ST[0])
        px(img, x_right, ya + 1, ST[5] if x_right <= 22 else (ST[4] if x_right <= 25 else ST[3]))
        px(img, x_right, yb, ST[0])

    # Rolled tin grip sleeve at the top apex of the raised hoop (x=12..19, y=1..4)
    hspan(img, 12, 19, 1, ST[0])
    px(img, 12, 2, ST[5])
    hspan(img, 13, 16, 2, ST[6])
    hspan(img, 17, 18, 2, ST[5])
    px(img, 19, 2, ST[4])
    px(img, 12, 3, ST[4])
    hspan(img, 13, 16, 3, ST[4])
    hspan(img, 17, 18, 3, ST[3])
    px(img, 19, 3, ST[2])
    hspan(img, 12, 19, 4, ST[0])

    return img


def validate_sprite(name, img):
    if img.mode != "RGBA" or img.size != (32, 32):
        raise ValueError(f"{name}: expected 32x32 RGBA, got {img.size} {img.mode}")
    for y in range(32):
        for x in range(32):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{name}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-saddle-flask": draw_saddle_flask(),
        "fa-cauldron-ladle-rest": draw_cauldron_ladle_rest(),
        "fa-split-pigment-pail": draw_split_pigment_pail(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(sprite_id, img)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()