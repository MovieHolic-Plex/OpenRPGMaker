import math
import os
import pathlib
import random
import sys
from PIL import Image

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
    for cols in PAL.values()
    for rgba in cols
}


def put(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, col)


def vline(img, x, y1, y2, col):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, col)


def fill_rect(img, x1, y1, x2, y2, col):
    for y in range(y1, y2 + 1):
        hline(img, x1, x2, y, col)


def draw_coin_leaf(img, cx, cy, rx, ry, veins):
    fol = PAL["foliage"]
    inside = set()
    x_min = int(math.floor(cx - rx - 1))
    x_max = int(math.ceil(cx + rx + 1))
    y_min = int(math.floor(cy - ry - 1))
    y_max = int(math.ceil(cy + ry + 1))

    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            d2 = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d2 <= 1.0:
                inside.add((x, y))

    outline = set()
    for (x, y) in inside:
        if (
            (x - 1, y) not in inside
            or (x + 1, y) not in inside
            or (x, y - 1) not in inside
            or (x, y + 1) not in inside
        ):
            outline.add((x, y))

    for (x, y) in inside:
        if (x, y) in outline:
            put(img, x, y, fol[0])
            continue

        # Thick leathery sea-grape bottom bevel
        if y > cy and (x, y + 1) in outline:
            put(img, x, y, fol[1] if x > cx else fol[2])
            continue

        d2 = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
        lit = ((cx - x) / rx) * 0.62 + ((cy - y) / ry) * 0.78
        if lit > 0.55 and 0.45 < d2 < 0.88:
            col = fol[6]
        elif lit > 0.35:
            col = fol[5]
        elif lit > -0.05:
            col = fol[4]
        elif lit > -0.45:
            col = fol[3]
        else:
            col = fol[2]
        put(img, x, y, col)

    for vx, vy, shade_idx in veins:
        if (vx, vy) in inside and (vx, vy) not in outline:
            put(img, vx, vy, fol[shade_idx])


def build_sea_grape_shipping_tub():
    random.seed(101)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    cream = PAL["cream"]
    cop = PAL["orange"]
    cha = PAL["cha"]
    asp = PAL["asphalt"]
    pav = PAL["pavement"]

    # 1. Soft opaque contact shadow under the squat tub
    for y in range(27, 31):
        for x in range(5, 28):
            d2 = ((x - 16.2) / 10.8) ** 2 + ((y - 28.6) / 2.2) ** 2
            if d2 <= 1.0:
                put(img, x, y, asp[0] if d2 < 0.68 else pav[0])

    # 2. Protruding side lug handles of shipping tub
    fill_rect(img, 2, 15, 4, 19, wood[0])
    put(img, 3, 15, wood[5])
    put(img, 3, 16, wood[6])
    put(img, 4, 16, wood[5])
    put(img, 3, 17, wood[4])
    put(img, 3, 18, wood[3])

    fill_rect(img, 27, 15, 29, 19, wood[0])
    put(img, 28, 15, wood[3])
    put(img, 28, 16, wood[4])
    put(img, 27, 16, wood[3])
    put(img, 28, 17, wood[2])
    put(img, 28, 18, wood[1])

    # 3. Squat slatted wooden tub front face
    stave_seams = {8, 12, 16, 20, 23}
    for x in range(4, 28):
        # Taper sides smoothly from x=4..27 at y=17 to x=6..25 at y=26
        dx = abs(x - 15.5)
        if dx > 11.5:
            continue
        y_top = 17
        # Lower elliptical contour
        if dx <= 10.0:
            y_bot = int(round(26.2 + 3.0 * math.sqrt(max(0.0, 1.0 - (dx / 10.2) ** 2))))
        elif dx <= 10.8:
            y_bot = 24
        else:
            y_bot = 21

        for y in range(y_top, y_bot + 1):
            # Side tapering check
            max_half_w = 11.5 - max(0.0, (y - 17) * 0.18)
            if dx > max_half_w:
                continue
            is_left_edge = abs((x - 1) - 15.5) > max_half_w
            is_right_edge = abs((x + 1) - 15.5) > max_half_w
            if is_left_edge or is_right_edge or y == y_bot:
                put(img, x, y, wood[0])
                continue

            if x in stave_seams:
                put(img, x, y, wood[1] if x < 18 and y < y_bot - 1 else wood[0])
                continue

            # Cylindrical top-left lighting across vertical wooden slats
            if x <= 7:
                c = wood[5] if y < 26 else wood[4]
            elif x <= 11:
                c = wood[5] if x == 9 and y < 25 else wood[4]
            elif x <= 15:
                c = wood[4] if y < 26 else wood[3]
                if x == 13 and y < 23:
                    c = wood[5]
            elif x <= 19:
                c = wood[3] if y < 27 else wood[2]
                if x == 17 and y < 23:
                    c = wood[4]
            elif x <= 22:
                c = wood[2] if y < 26 else wood[1]
            else:
                c = wood[1]
            put(img, x, y, c)

    # 4. Curved copper band around the front of the tub
    for x in range(5, 27):
        dx = abs(x - 15.5)
        max_half_w = 11.5 - (23 - 17) * 0.18
        if dx > max_half_w + 0.3:
            continue
        by = int(round(21.4 + 2.4 * math.sqrt(max(0.0, 1.0 - ((x - 15.5) / 11.0) ** 2))))
        if dx >= max_half_w - 0.5:
            vline(img, x, by - 1, by + 1, cop[0])
            continue

        put(img, x, by - 1, cop[0])
        put(img, x, by + 2, cop[0])
        if x <= 7:
            c_top, c_bot = cop[4], cop[3]
        elif x <= 11:
            c_top, c_bot = cop[5], cop[4]
        elif x <= 15:
            c_top, c_bot = cop[4], cop[3]
        elif x <= 19:
            c_top, c_bot = cop[3], cop[2]
        elif x <= 23:
            c_top, c_bot = cop[2], cop[1]
        else:
            c_top, c_bot = cop[1], cop[1]
        put(img, x, by, c_top)
        put(img, x, by + 1, c_bot)

    # Copper rivets along the front band
    for rx in (8, 14, 20):
        by = int(round(21.4 + 2.4 * math.sqrt(max(0.0, 1.0 - ((rx - 15.5) / 11.0) ** 2))))
        put(img, rx, by, cop[5] if rx < 18 else cop[4])
        put(img, rx + 1, by + 1, cop[1] if rx < 18 else cop[0])

    # 5. Tub top plane: wooden slatted rim + pale sand bed
    rim_in = set()
    sand_in = set()
    for y in range(12, 23):
        for x in range(4, 28):
            d_out = ((x - 15.5) / 11.5) ** 2 + ((y - 17.0) / 4.2) ** 2
            d_sand = ((x - 15.5) / 9.2) ** 2 + ((y - 17.2) / 2.8) ** 2
            if d_out <= 1.0:
                rim_in.add((x, y))
            if d_sand <= 1.0:
                sand_in.add((x, y))

    for (x, y) in rim_in:
        if (x, y) in sand_in:
            continue
        is_outer = (
            (x - 1, y) not in rim_in
            or (x + 1, y) not in rim_in
            or (x, y - 1) not in rim_in
            or (x, y + 1) not in rim_in
        )
        is_inner = (
            (x - 1, y) in sand_in
            or (x + 1, y) in sand_in
            or (x, y - 1) in sand_in
            or (x, y + 1) in sand_in
        )
        if is_outer:
            put(img, x, y, wood[0])
        elif is_inner and y < 17:
            put(img, x, y, wood[0])
        elif x in {9, 15, 21} and not is_outer:
            put(img, x, y, wood[2])
        else:
            lit = (15.5 - x) * 0.06 + (17.0 - y) * 0.14
            if lit > 0.35:
                put(img, x, y, wood[6])
            elif lit > 0.0:
                put(img, x, y, wood[5])
            elif lit > -0.35:
                put(img, x, y, wood[4])
            else:
                put(img, x, y, wood[3])

    # Pale sand filling inside the rim around the sapling stem
    for (x, y) in sand_in:
        if (x, y - 1) not in sand_in:
            put(img, x, y, cream[2] if x < 18 else cream[1])
        elif (x - 1, y) not in sand_in:
            put(img, x, y, cream[3])
        else:
            lit = (15.5 - x) * 0.07 + (17.5 - y) * 0.12
            if lit > 0.25:
                col = cream[6]
            elif lit > -0.15:
                col = cream[5]
            elif lit > -0.55:
                col = cream[4]
            else:
                col = cream[3]
            put(img, x, y, col)

    # Subtle sand mound & stem shadow on pale sand
    for sx, sy, sc in [
        (11, 17, 6), (12, 17, 6), (13, 18, 6), (14, 18, 5), (10, 18, 4),
        (17, 17, 3), (18, 17, 2), (19, 18, 3), (17, 18, 2), (21, 17, 4),
        (9, 17, 3), (13, 16, 6), (20, 18, 3), (15, 18, 2), (16, 18, 1),
    ]:
        if (sx, sy) in sand_in:
            put(img, sx, sy, cream[sc])

    # 6. Coastal sapling woody stem & petioles rising out of the pale sand
    for y in range(10, 18):
        put(img, 14, y, cha[0])
        put(img, 15, y, cha[5] if y < 15 else cha[4])
        put(img, 16, y, cha[3] if y < 16 else cha[2])
        put(img, 17, y, cha[0])
    put(img, 15, 18, cha[0])
    put(img, 16, 18, cha[0])

    # Left & right petiole branches
    for bx, by, bc in [
        (13, 11, 0), (12, 11, 0), (13, 12, 4), (12, 12, 4), (13, 13, 0), (12, 13, 0),
        (18, 11, 0), (19, 11, 0), (18, 12, 3), (19, 12, 2), (18, 13, 0), (19, 13, 0),
    ]:
        put(img, bx, by, cha[bc])

    # 7. Three broad coin-shaped green sea-grape leaves
    # Top-back coin leaf
    draw_coin_leaf(
        img,
        15.5,
        5.5,
        5.3,
        4.2,
        [
            (15, 8, 5), (15, 7, 6), (15, 6, 6), (15, 5, 6), (15, 4, 6), (15, 3, 6),
            (14, 6, 6), (13, 5, 6), (16, 6, 5), (17, 5, 5),
            (14, 4, 6), (16, 4, 5),
        ],
    )
    # Left-front coin leaf
    draw_coin_leaf(
        img,
        7.5,
        10.2,
        5.2,
        4.0,
        [
            (11, 11, 5), (10, 11, 6), (9, 10, 6), (8, 10, 6), (7, 10, 6), (6, 9, 6), (5, 9, 6),
            (8, 9, 6), (8, 8, 6), (6, 8, 6),
            (8, 11, 5), (7, 12, 5),
        ],
    )
    # Right-front coin leaf
    draw_coin_leaf(
        img,
        23.5,
        10.2,
        5.2,
        4.0,
        [
            (20, 11, 5), (21, 11, 5), (22, 10, 6), (23, 10, 6), (24, 10, 5), (25, 9, 5), (26, 9, 5),
            (23, 9, 6), (23, 8, 6), (25, 8, 5),
            (23, 11, 4), (24, 12, 4),
        ],
    )

    return img


def build_ferryman_ticket_wallet():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    navy = PAL["navy"]
    cream = PAL["cream"]
    wood = PAL["wood"]
    yel = PAL["yellow"]
    asp = PAL["asphalt"]
    pav = PAL["pavement"]

    # 1. Opaque contact shadow on the quay
    hline(img, 2, 29, 13, pav[0])
    hline(img, 2, 30, 14, asp[0])
    hline(img, 4, 28, 15, pav[0])

    # 2. Thick indigo flap folded back behind/over the ticket pocket (y=0..4, x=6..24)
    hline(img, 8, 22, 0, navy[0])
    put(img, 7, 1, navy[0])
    hline(img, 8, 15, 1, navy[5])
    hline(img, 16, 22, 1, navy[4])
    put(img, 23, 1, navy[0])

    put(img, 6, 2, navy[0])
    put(img, 7, 2, navy[5])
    put(img, 8, 2, navy[3])
    hline(img, 9, 21, 2, navy[2])
    put(img, 22, 2, navy[3])
    put(img, 23, 2, navy[2])
    put(img, 24, 2, navy[0])

    put(img, 6, 3, navy[0])
    put(img, 7, 3, navy[4])
    hline(img, 8, 20, 3, navy[2])
    hline(img, 21, 23, 3, navy[1])
    put(img, 24, 3, navy[0])

    # Brass snap catch on underside of folded-back flap
    put(img, 15, 2, yel[5])
    put(img, 16, 2, yel[3])
    put(img, 15, 3, yel[3])
    put(img, 16, 3, yel[0])

    # Hinge fold crease at y=4
    put(img, 5, 4, navy[0])
    hline(img, 6, 7, 4, navy[4])
    hline(img, 8, 22, 4, navy[1])
    hline(img, 23, 24, 4, navy[2])
    put(img, 25, 4, navy[0])

    # 3. Wide open indigo pouch body (x=4..26, y=5..12)
    fill_rect(img, 5, 5, 25, 11, navy[1])
    vline(img, 4, 6, 11, navy[0])
    vline(img, 26, 6, 11, navy[0])
    put(img, 4, 5, navy[0])
    put(img, 26, 5, navy[0])
    hline(img, 5, 25, 12, navy[0])

    # Left thick side bolster of pouch
    fill_rect(img, 5, 5, 7, 6, navy[5])
    hline(img, 5, 7, 7, navy[4])
    vline(img, 8, 5, 8, navy[0])
    hline(img, 5, 7, 8, navy[4])
    fill_rect(img, 5, 9, 7, 10, navy[3])
    hline(img, 5, 7, 11, navy[2])

    # Right thick side bolster of pouch
    fill_rect(img, 24, 5, 25, 6, navy[4])
    hline(img, 24, 25, 7, navy[3])
    vline(img, 23, 5, 8, navy[0])
    hline(img, 24, 25, 8, navy[3])
    fill_rect(img, 24, 9, 25, 10, navy[2])
    hline(img, 24, 25, 11, navy[1])

    # 4. Stack of blank cream tickets sitting inside open pouch (x=8..23, y=4..9)
    hline(img, 9, 21, 4, cream[0])
    vline(img, 8, 5, 8, cream[0])
    vline(img, 23, 5, 8, cream[0])

    # Clean blank top cream ticket surface with notched ticket corners
    put(img, 9, 5, cream[3])
    hline(img, 10, 17, 5, cream[6])
    hline(img, 18, 20, 5, cream[5])
    put(img, 21, 5, cream[3])

    hline(img, 9, 15, 6, cream[6])
    hline(img, 16, 20, 6, cream[5])
    put(img, 21, 6, cream[4])

    # Stepped right side of stacked tickets
    put(img, 22, 5, cream[2])
    put(img, 22, 6, cream[4])
    put(img, 22, 7, cream[2])
    put(img, 22, 8, cream[3])

    # Front stepped edge of ticket stack showing multiple paper layers
    put(img, 9, 7, cream[3])
    hline(img, 10, 16, 7, cream[4])
    hline(img, 17, 20, 7, cream[3])
    put(img, 21, 7, cream[2])

    stack_layers = [2, 5, 5, 3, 5, 5, 2, 5, 4, 2, 5, 3, 2]
    for idx, sc in enumerate(stack_layers):
        put(img, 9 + idx, 8, cream[sc])

    # 5. Front indigo pocket wall with thumb cutout revealing ticket stack
    hline(img, 6, 9, 8, navy[5])
    hline(img, 21, 24, 8, navy[4])
    put(img, 9, 9, navy[4])
    hline(img, 10, 15, 9, navy[5])
    hline(img, 16, 21, 9, navy[4])

    hline(img, 5, 14, 10, navy[3])
    hline(img, 17, 23, 10, navy[2])
    hline(img, 24, 25, 10, navy[1])
    # Stitch highlights on pouch front
    for sx in (7, 10, 13):
        put(img, sx, 10, navy[4])
    for sx in (18, 21):
        put(img, sx, 10, navy[3])

    hline(img, 5, 11, 11, navy[2])
    hline(img, 12, 25, 11, navy[1])

    # Front brass clasp stud on indigo pouch wall
    put(img, 15, 10, yel[5])
    put(img, 16, 10, yel[3])
    put(img, 15, 11, yel[2])
    put(img, 16, 11, yel[0])

    # 6. Leather belt curled around the front of the pouch
    # Left belt loop curling out from behind left bolster
    put(img, 3, 7, wood[0])
    put(img, 2, 8, wood[0])
    put(img, 3, 8, wood[4])

    put(img, 1, 9, wood[0])
    put(img, 2, 9, wood[6])
    put(img, 3, 9, wood[4])

    put(img, 1, 10, wood[0])
    put(img, 2, 10, wood[5])
    put(img, 3, 10, wood[3])

    put(img, 1, 11, wood[0])
    put(img, 2, 11, wood[4])
    put(img, 3, 11, wood[5])
    put(img, 4, 11, wood[0])

    put(img, 2, 12, wood[0])
    put(img, 3, 12, wood[3])
    put(img, 4, 12, wood[5])
    put(img, 5, 12, wood[5])

    put(img, 3, 13, wood[0])
    put(img, 4, 13, wood[3])
    put(img, 5, 13, wood[3])
    put(img, 4, 14, wood[0])
    put(img, 5, 14, wood[0])

    # Front sweeping belt strap (x=6..26, y=12..15)
    hline(img, 6, 26, 12, wood[0])
    hline(img, 6, 15, 13, wood[5])
    hline(img, 11, 13, 13, wood[6])
    hline(img, 16, 23, 13, wood[4])
    hline(img, 24, 26, 13, wood[3])

    hline(img, 6, 15, 14, wood[3])
    hline(img, 16, 23, 14, wood[2])
    hline(img, 24, 26, 14, wood[1])
    hline(img, 6, 26, 15, wood[0])

    # Punched belt holes along right half of front strap
    for hx in (18, 20, 22, 24):
        put(img, hx, 13, wood[0])

    # Brass buckle on left-front of curled belt
    put(img, 7, 12, yel[0])
    put(img, 8, 12, yel[5])
    put(img, 9, 12, yel[4])
    put(img, 10, 12, yel[0])

    put(img, 7, 13, yel[5])
    put(img, 8, 13, wood[3])
    put(img, 9, 13, yel[5])
    put(img, 10, 13, yel[3])

    put(img, 7, 14, yel[4])
    put(img, 8, 14, wood[1])
    put(img, 9, 14, yel[3])
    put(img, 10, 14, yel[2])

    put(img, 7, 15, yel[0])
    put(img, 8, 15, yel[3])
    put(img, 9, 15, yel[2])
    put(img, 10, 15, yel[0])

    # Right belt tip curling inward around the right side
    hline(img, 27, 29, 8, wood[0])
    put(img, 27, 9, wood[4])
    put(img, 28, 9, wood[4])
    put(img, 29, 9, wood[3])
    put(img, 30, 9, wood[0])

    put(img, 27, 10, wood[0])
    put(img, 28, 10, wood[2])
    put(img, 29, 10, wood[4])
    put(img, 30, 10, wood[0])

    put(img, 27, 11, wood[0])
    put(img, 28, 11, wood[4])
    put(img, 29, 11, wood[2])
    put(img, 30, 11, wood[0])

    put(img, 27, 12, wood[4])
    put(img, 28, 12, wood[3])
    put(img, 29, 12, wood[1])
    put(img, 30, 12, wood[0])

    put(img, 27, 13, wood[2])
    put(img, 28, 13, wood[1])
    put(img, 29, 13, wood[0])
    hline(img, 26, 28, 14, wood[0])

    return img


def build_stone_cormorant_statue():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    kuro = PAL["kuro"]
    asp = PAL["asphalt"]
    pav = PAL["pavement"]

    # 1. Soft opaque contact shadow around the square plinth
    fill_rect(img, 11, 28, 37, 30, pav[0])
    hline(img, 13, 36, 31, pav[0])
    fill_rect(img, 12, 28, 36, 30, asp[0])
    hline(img, 14, 35, 31, asp[0])

    # 2. Two-tier square basalt plinth in strict 3/4 top-down view
    # Lower wider base tier: top plane (x=12..35, y=19..26) + front face (x=12..35, y=27..30)
    fill_rect(img, 12, 19, 35, 30, kuro[0])
    for y in range(20, 26):
        hline(img, 13, 18, y, kuro[4])
        hline(img, 19, 28, y, kuro[3])
        hline(img, 29, 34, y, kuro[2])
    # Front-top lit bevel of lower base ledge at y=26
    hline(img, 13, 21, 26, kuro[5])
    hline(img, 22, 29, 26, kuro[4])
    hline(img, 30, 34, 26, kuro[3])

    # Lower base front stone face (y=27..29)
    for y in range(27, 30):
        hline(img, 13, 21, y, kuro[2])
        hline(img, 22, 34, y, kuro[1])
    vline(img, 13, 27, 29, kuro[3])

    # Distinct pale chisel cut across the front of the base
    hline(img, 15, 32, 27, kuro[0])
    put(img, 14, 27, kuro[5])
    put(img, 14, 28, kuro[6])
    hline(img, 15, 25, 28, kuro[7])
    hline(img, 26, 31, 28, kuro[6])
    put(img, 32, 28, kuro[5])
    # Chisel strike notches & lower chipped stone bevel flecks
    put(img, 25, 27, kuro[7])
    put(img, 26, 27, kuro[6])
    for cx, cs in [(16, 5), (19, 4), (22, 5), (27, 4), (30, 3)]:
        put(img, cx, 29, kuro[cs])

    # Upper square plinth block: top plane (x=14..33, y=18..22) + front face (x=14..33, y=23..25)
    fill_rect(img, 14, 18, 33, 25, kuro[0])
    for y in range(19, 22):
        hline(img, 15, 22, y, kuro[4])
        hline(img, 23, 32, y, kuro[3])
    # Cast shadow of cormorant onto upper plinth top plane (shifted bottom-right)
    fill_rect(img, 23, 19, 31, 21, kuro[1])
    hline(img, 19, 22, 21, kuro[2])

    # Front-top lit bevel of upper plinth at y=22
    hline(img, 15, 23, 22, kuro[5])
    hline(img, 24, 30, 22, kuro[4])
    hline(img, 31, 32, 22, kuro[3])

    # Front vertical face of upper plinth (y=23..24, y=25 dark base seam)
    for y in (23, 24):
        hline(img, 15, 19, y, kuro[3])
        hline(img, 20, 26, y, kuro[2])
        hline(img, 27, 32, y, kuro[1])
    put(img, 15, 23, kuro[4])
    hline(img, 15, 32, 25, kuro[0])

    # 3. Dark basalt cormorant statue: two spread stepped wings
    # Symmetric stepped wing column bounds (y_top, y_bot) indexed by distance from outer tip
    # Left wing x=2..19, Right wing x=28..45 (mirrored across 23.5 -> rx = 47 - lx)
    wing_cols = {
        2: (9, 12),
        3: (9, 12),
        4: (9, 12),
        5: (9, 12),
        6: (8, 14),
        7: (8, 14),
        8: (8, 14),
        9: (8, 14),
        10: (7, 14),
        11: (7, 16),
        12: (7, 16),
        13: (7, 16),
        14: (8, 16),
        15: (9, 16),
        16: (9, 18),
        17: (9, 18),
        18: (9, 18),
        19: (9, 18),
    }

    # Left wing (x=2..19), top-left lit
    for lx, (yt, yb) in wing_cols.items():
        for y in range(yt, yb + 1):
            is_border = (
                y == yt
                or y == yb
                or lx == 2
                or (lx - 1 in wing_cols and (y < wing_cols[lx - 1][0] or y > wing_cols[lx - 1][1]))
                or (lx + 1 in wing_cols and (y < wing_cols[lx + 1][0] or y > wing_cols[lx + 1][1]))
            )
            if is_border:
                put(img, lx, y, kuro[0])
            elif y == yt + 1:
                # 3/4 top stone shelf plane of left wing
                put(img, lx, y, kuro[6] if 10 <= lx <= 13 else kuro[5])
            elif y == yt + 2 and yb - yt >= 5:
                put(img, lx, y, kuro[4])
            elif y == 12 and lx >= 11:
                # Internal stepped covert ridge
                put(img, lx, y, kuro[4])
            elif y == 13 and lx >= 11:
                put(img, lx, y, kuro[1])
            elif lx in {8, 13, 17} and y > yt + 2:
                # Vertical chiseled feather grooves
                put(img, lx, y, kuro[1])
            else:
                put(img, lx, y, kuro[3] if y < yb - 1 else kuro[2])

    # Right wing (x=28..45), shaded slightly darker from top-left light
    for lx, (yt, yb) in wing_cols.items():
        rx = 47 - lx
        for y in range(yt, yb + 1):
            is_border = (
                y == yt
                or y == yb
                or lx == 2
                or (lx - 1 in wing_cols and (y < wing_cols[lx - 1][0] or y > wing_cols[lx - 1][1]))
                or (lx + 1 in wing_cols and (y < wing_cols[lx + 1][0] or y > wing_cols[lx + 1][1]))
            )
            if is_border:
                put(img, rx, y, kuro[0])
            elif y == yt + 1:
                # 3/4 top stone shelf plane of right wing
                put(img, rx, y, kuro[4] if 10 <= lx <= 13 else kuro[3])
            elif y == yt + 2 and yb - yt >= 5:
                put(img, rx, y, kuro[3])
            elif y == 12 and lx >= 11:
                put(img, rx, y, kuro[3])
            elif y == 13 and lx >= 11:
                put(img, rx, y, kuro[0])
            elif lx in {8, 13, 17} and y > yt + 2:
                put(img, rx, y, kuro[0])
            else:
                put(img, rx, y, kuro[2] if y < yb - 1 else kuro[1])

    # 4. Cormorant sculpted torso, breast keel, webbed feet, and tail on plinth
    for y in range(9, 20):
        x1 = 20 if y <= 14 else 21
        x2 = 27 if y <= 14 else 26
        put(img, x1, y, kuro[0])
        put(img, x2, y, kuro[0])
        for x in range(x1 + 1, x2):
            if x <= 22:
                c = kuro[4] if y <= 12 else kuro[3]
            elif x == 23:
                c = kuro[4] if y <= 11 else kuro[2]
            elif x == 24:
                c = kuro[2]
            else:
                c = kuro[1]
            put(img, x, y, c)

    # Webbed basalt feet & braced tail resting on plinth top plane
    hline(img, 20, 27, 20, kuro[0])
    for fx, fc in [(20, 0), (21, 4), (22, 2), (23, 4), (24, 1), (25, 3), (26, 1), (27, 0)]:
        put(img, fx, 19, kuro[fc])
        if 20 < fx < 27:
            put(img, fx, 20, kuro[3] if fx <= 23 else kuro[1])
    hline(img, 20, 27, 21, kuro[0])
    # Tail wedge behind feet
    put(img, 27, 18, kuro[2])
    put(img, 28, 18, kuro[1])
    put(img, 29, 18, kuro[0])
    put(img, 28, 19, kuro[0])

    # 5. Upright neck, sculpted head, and sharp hooked beak in left profile
    # Neck (y=6..9, x=21..26)
    for y in range(6, 10):
        put(img, 21, y, kuro[0])
        put(img, 22, y, kuro[4])
        put(img, 23, y, kuro[3])
        put(img, 24, y, kuro[2])
        put(img, 25, y, kuro[1])
        put(img, 26, y, kuro[0])

    # Head in left profile (y=1..5, x=20..27)
    hline(img, 21, 25, 1, kuro[0])

    put(img, 20, 2, kuro[0])
    hline(img, 21, 23, 2, kuro[5])
    hline(img, 24, 25, 2, kuro[4])
    put(img, 26, 2, kuro[0])

    hline(img, 20, 22, 3, kuro[4])
    hline(img, 23, 25, 3, kuro[3])
    put(img, 26, 3, kuro[2])
    put(img, 27, 3, kuro[0])

    put(img, 20, 4, kuro[3])
    put(img, 21, 4, kuro[0])  # Chiseled eye socket
    hline(img, 22, 24, 4, kuro[2])
    hline(img, 25, 26, 4, kuro[1])
    put(img, 27, 4, kuro[0])

    hline(img, 20, 21, 5, kuro[0])
    hline(img, 22, 23, 5, kuro[3])
    hline(img, 24, 25, 5, kuro[1])
    put(img, 26, 5, kuro[0])

    # Hooked cormorant beak extending cleanly left over transparent sky (x=14..20, y=2..6)
    hline(img, 15, 19, 2, kuro[0])

    put(img, 14, 3, kuro[0])
    hline(img, 15, 19, 3, kuro[5])
    put(img, 20, 3, kuro[4])

    put(img, 13, 4, kuro[0])
    put(img, 14, 4, kuro[4])
    put(img, 15, 4, kuro[3])
    hline(img, 16, 19, 4, kuro[2])
    put(img, 20, 4, kuro[3])

    put(img, 13, 5, kuro[0])
    put(img, 14, 5, kuro[3])
    put(img, 15, 5, kuro[1])
    hline(img, 16, 19, 5, kuro[0])

    # Sharp downward hook tip at (14, 6)
    put(img, 13, 6, kuro[0])
    put(img, 14, 6, kuro[0])

    return img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    opaque_count = 0
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python generate_sprites.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-sea-grape-shipping-tub", (32, 32), build_sea_grape_shipping_tub()),
        ("fa-ferryman-ticket-wallet", (32, 16), build_ferryman_ticket_wallet()),
        ("fa-stone-cormorant-statue", (48, 32), build_stone_cormorant_statue()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()