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
VALID_RGBS = {
    (c[0], c[1], c[2])
    for ramp in PAL.values()
    for c in ramp
}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, color)


def rect(img, x1, y1, x2, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        hline(img, x1, x2, y, color)


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected {(expected_w, expected_h)}, got {img.size}")
    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGBS:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely transparent")


def draw_iron_scoop_footbath():
    """
    32x32 px: A deep black footbath has the flared lip of a coal scoop,
    with blue water visible behind the low front edge and a short grip at the high back.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    kuro = PAL["kuro"]
    blue = PAL["blue"]
    pave = PAL["pavement"]
    asph = PAL["asphalt"]

    # 1. Ground contact shadow under deep tub base
    hline(img, 7, 24, 29, pave[1])
    hline(img, 8, 23, 29, asph[0])
    hline(img, 8, 23, 30, pave[1])
    hline(img, 10, 21, 30, pave[0])

    # 2. Deep lower black iron basin (tucked beneath the wide flared coal-scoop lip)
    belly_spans = {
        18: (5, 26),
        19: (5, 26),
        20: (5, 26),
        21: (5, 26),
        22: (6, 25),
        23: (6, 25),
        24: (6, 25),
        25: (6, 25),
        26: (7, 24),
        27: (7, 24),
        28: (8, 23),
        29: (10, 21),
    }
    belly_set = {
        (x, y)
        for y, (x1, x2) in belly_spans.items()
        for x in range(x1, x2 + 1)
    }

    for y, (x1, x2) in belly_spans.items():
        for x in range(x1, x2 + 1):
            is_edge = (
                (x - 1, y) not in belly_set
                or (x + 1, y) not in belly_set
                or (x, y + 1) not in belly_set
            )
            if is_edge:
                px(img, x, y, kuro[0])
            else:
                # Cylindrical top-left lighting on hammered dark iron belly
                if x <= 7:
                    c = kuro[2]
                elif x in (8, 9):
                    c = kuro[5] if 22 <= y <= 26 else kuro[4]
                elif x in (10, 11, 12):
                    c = kuro[4]
                elif x in (13, 14, 15, 16):
                    c = kuro[3]
                elif x in (17, 18, 19, 20):
                    c = kuro[2]
                else:
                    c = kuro[1]
                px(img, x, y, c)

    # Rolled base ring molding at y=27..28
    for x in range(9, 23):
        if x <= 13:
            px(img, x, 28, kuro[4])
        elif x <= 18:
            px(img, x, 28, kuro[3])
        else:
            px(img, x, 28, kuro[2])
    px(img, 8, 27, kuro[3])
    px(img, 23, 27, kuro[1])

    # Riveted reinforcing iron strap across the deep belly
    for x in range(7, 25):
        sy = 24 if (x <= 9 or x >= 22) else 25
        px(img, x, sy - 1, kuro[1])
        if x <= 12:
            px(img, x, sy, kuro[4])
        elif x <= 18:
            px(img, x, sy, kuro[3])
        else:
            px(img, x, sy, kuro[2])
    for rx in (9, 13, 18, 22):
        ry = 24 if (rx <= 9 or rx >= 22) else 25
        px(img, rx, ry, kuro[6] if rx <= 13 else kuro[4])

    # Cast overhang shadow directly beneath the flared scoop lip onto the belly
    overhang_shadow = [
        (5, 19), (6, 20), (7, 21), (8, 21),
        (9, 22), (10, 22), (11, 23), (12, 23), (13, 23), (14, 23),
        (15, 23), (16, 23), (17, 23), (18, 23), (19, 23), (20, 23),
        (21, 22), (22, 22), (23, 21), (24, 21), (25, 20), (26, 19),
    ]
    for sx, sy in overhang_shadow:
        if (sx, sy) in belly_set:
            px(img, sx, sy, kuro[1])

    # 3. Coal-scoop upper rim, winged flared lip, tall hooded back, and water cavity
    # Narrow high back (y=5..10) sloping and flaring outward into wide scoop cheeks (y=12..19)
    # and projecting forward at the low curved scoop lip (y=19..22)
    scoop_outer = {
        5: (11, 20),
        6: (9, 22),
        7: (8, 23),
        8: (7, 24),
        9: (6, 25),
        10: (6, 25),
        11: (5, 26),
        12: (4, 27),
        13: (3, 28),
        14: (3, 28),
        15: (2, 29),
        16: (2, 29),
        17: (2, 29),
        18: (3, 28),
        19: (4, 27),
        20: (6, 25),
        21: (8, 23),
        22: (11, 20),
    }
    scoop_set = {
        (x, y)
        for y, (x1, x2) in scoop_outer.items()
        for x in range(x1, x2 + 1)
    }

    # Paint outer rim outline and top-lit flared scoop lip bevel
    for y, (x1, x2) in scoop_outer.items():
        for x in range(x1, x2 + 1):
            is_border = (
                (x - 1, y) not in scoop_set
                or (x + 1, y) not in scoop_set
                or (x, y - 1) not in scoop_set
                or (x, y + 1) not in scoop_set
            )
            if is_border:
                px(img, x, y, kuro[0])
            else:
                # Top plane of rolled/flared scoop rim (lit from top-left)
                if x <= 11:
                    c = kuro[6] if (y >= 13 and x <= 7) else kuro[5]
                elif x <= 18:
                    c = kuro[5] if y <= 7 or y >= 19 else kuro[4]
                elif x <= 23:
                    c = kuro[4]
                else:
                    c = kuro[3]
                px(img, x, y, c)

    # Extra crisp specular gleam on the broad left flared scoop wing & low front lip
    for gx, gy in [
        (3, 15), (3, 16), (4, 14), (4, 15), (4, 17),
        (5, 18), (6, 19), (7, 19), (8, 20), (9, 20), (10, 20), (11, 21), (12, 21),
        (11, 6), (12, 6), (13, 6),
    ]:
        px(img, gx, gy, kuro[6])

    # 4. Deep interior scoop cavity (tall concave back/side iron wall + blue water pool)
    cavity_spans = {
        7: (10, 21),
        8: (9, 22),
        9: (8, 23),
        10: (8, 23),
        11: (7, 24),
        12: (7, 24),
        13: (6, 25),
        14: (6, 25),
        15: (5, 26),
        16: (5, 26),
        17: (6, 25),
        18: (7, 24),
        19: (10, 21),
    }
    cavity_set = {
        (x, y)
        for y, (x1, x2) in cavity_spans.items()
        for x in range(x1, x2 + 1)
    }

    # Paint dark concave inner iron wall (high at the back, sloping down along the sides)
    for y, (x1, x2) in cavity_spans.items():
        for x in range(x1, x2 + 1):
            is_inner_rim = (
                (x - 1, y) not in cavity_set
                or (x + 1, y) not in cavity_set
                or (x, y - 1) not in cavity_set
            )
            if is_inner_rim and y <= 15:
                px(img, x, y, kuro[0] if x <= 17 else kuro[1])
            else:
                # Concave bowl interior: shadowed on top-left overhang, lit on right-inner wall
                if x <= 11:
                    c = kuro[1]
                elif x <= 16:
                    c = kuro[2]
                elif x <= 21:
                    c = kuro[3]
                else:
                    c = kuro[4]
                px(img, x, y, c)

    # 5. Blue water pooled inside the basin, clearly visible behind the low front edge
    water_spans = {
        12: (9, 22),
        13: (8, 23),
        14: (7, 24),
        15: (6, 25),
        16: (6, 25),
        17: (6, 25),
        18: (7, 24),
        19: (10, 21),
    }
    water_set = {
        (x, y)
        for y, (x1, x2) in water_spans.items()
        for x in range(x1, x2 + 1)
    }

    for y, (x1, x2) in water_spans.items():
        for x in range(x1, x2 + 1):
            if y == 12:
                # Waterline meeting the tall black inner back wall
                c = blue[1] if x <= 14 else blue[2]
            elif y == 13:
                c = blue[1] if x <= 10 else (blue[2] if x <= 17 else blue[3])
            elif y == 14:
                c = blue[2] if x <= 10 else blue[3]
            elif y in (15, 16):
                if x == x1 or x == x2:
                    c = blue[2]
                elif x <= 18:
                    c = blue[4]
                else:
                    c = blue[3]
            elif y == 17:
                if x == x1 or x == x2:
                    c = blue[2]
                else:
                    c = blue[4]
            else:
                # Front water surface right behind the low front scoop lip
                c = blue[4]
            px(img, x, y, c)

    # Dark inner lip crease separating the low front iron edge from the water
    for x in range(7, 25):
        if (x, 19) not in water_set and (x, 18) in water_set:
            px(img, x, 19, kuro[1])
    for x in range(10, 22):
        px(img, x, 20, kuro[1] if x >= 15 else kuro[4])
    hline(img, 11, 20, 20, kuro[1])
    hline(img, 11, 17, 21, kuro[5])
    hline(img, 18, 20, 21, kuro[4])

    # Crisp water surface ripples and meniscus highlights
    hline(img, 13, 18, 12, blue[3])
    hline(img, 10, 14, 15, blue[5])
    hline(img, 16, 20, 16, blue[5])
    hline(img, 11, 17, 18, blue[5])
    hline(img, 12, 16, 19, blue[5])
    px(img, 8, 17, blue[5])

    # 6. Short grip mounted at the high back (x=12..19, y=1..5) with open loop hole
    hline(img, 13, 18, 1, kuro[0])
    px(img, 12, 2, kuro[0])
    hline(img, 13, 15, 2, kuro[6])
    hline(img, 16, 17, 2, kuro[5])
    px(img, 18, 2, kuro[4])
    px(img, 19, 2, kuro[0])

    # Posts on left (12..13) & right (18..19), underside outline on 14..17
    px(img, 12, 3, kuro[0])
    px(img, 13, 3, kuro[4])
    hline(img, 14, 17, 3, kuro[0])
    px(img, 18, 3, kuro[3])
    px(img, 19, 3, kuro[0])

    # Open loop gap at y=4 (x=14..17 transparent) between grip bar and high back crest
    px(img, 12, 4, kuro[0])
    px(img, 13, 4, kuro[4])
    for gx in range(14, 18):
        img.putpixel((gx, 4), (0, 0, 0, 0))
    px(img, 18, 4, kuro[2])
    px(img, 19, 4, kuro[0])

    # Anchor grip posts cleanly into the high back rim at y=5..6
    px(img, 12, 5, kuro[0])
    px(img, 13, 5, kuro[5])
    hline(img, 14, 17, 5, kuro[0])
    px(img, 18, 5, kuro[3])
    px(img, 19, 5, kuro[0])

    return img


def draw_copper_bucket_stove():
    """
    32x32 px: A squat copper bucket stove stands on three black feet, its thick
    carry handle raised over a flat hotplate and its lower front cut away around glowing coals.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    aka = PAL["aka"]
    kuro = PAL["kuro"]
    steel = PAL["steel"]
    red = PAL["red"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    pave = PAL["pavement"]

    # 1. Ground contact shadow pools under the three feet and stove hearth
    hline(img, 4, 9, 30, pave[1])
    hline(img, 5, 8, 30, pave[0])
    hline(img, 22, 27, 30, pave[1])
    hline(img, 23, 26, 30, pave[0])
    hline(img, 11, 20, 29, pave[1])
    hline(img, 13, 18, 29, pave[0])

    # 2. Third (rear-center) black iron foot visible in the clearance beneath the squat bucket
    for fy in range(25, 28):
        px(img, 14, fy, kuro[0])
        px(img, 15, fy, kuro[3])
        px(img, 16, fy, kuro[2])
        px(img, 17, fy, kuro[0])
    hline(img, 14, 17, 28, kuro[0])

    # 3. Squat tapered copper bucket body (y=12..25, tapering from x=5..26 to x=6..25)
    bucket_spans = {
        12: (5, 26),
        13: (5, 26),
        14: (5, 26),
        15: (5, 26),
        16: (5, 26),
        17: (5, 26),
        18: (5, 26),
        19: (6, 25),
        20: (6, 25),
        21: (6, 25),
        22: (6, 25),
        23: (6, 25),
        24: (7, 24),
        25: (9, 22),
    }
    bucket_set = {
        (x, y)
        for y, (x1, x2) in bucket_spans.items()
        for x in range(x1, x2 + 1)
    }

    for y, (x1, x2) in bucket_spans.items():
        for x in range(x1, x2 + 1):
            is_edge = (
                (x - 1, y) not in bucket_set
                or (x + 1, y) not in bucket_set
                or (x, y + 1) not in bucket_set
            )
            if is_edge:
                px(img, x, y, aka[0])
            else:
                # Cylindrical hammered copper shading (top-left lit)
                if x <= 6:
                    c = aka[3]
                elif x == 7:
                    c = aka[5]
                elif x in (8, 9):
                    c = aka[7] if (x == 8 and 16 <= y <= 21) else aka[6]
                elif x in (10, 11, 12):
                    c = aka[5]
                elif x in (13, 14, 15, 16):
                    c = aka[4]
                elif x in (17, 18, 19, 20):
                    c = aka[3]
                elif x in (21, 22, 23):
                    c = aka[2]
                else:
                    c = aka[1]
                px(img, x, y, c)

    # Subtle copper collar seam & rivets below the hotplate rim
    for x in range(6, 26):
        ry = int(round(12.2 + 4.0 * math.sqrt(max(0.0, 1.0 - ((x - 15.5) / 10.5) ** 2)))) + 1
        if (x, ry) in bucket_set and x not in (5, 26):
            px(img, x, ry, aka[2] if x >= 15 else aka[3])
    for rx, ry in [(8, 17), (23, 17)]:
        px(img, rx, ry, aka[7] if rx < 16 else aka[5])

    # 4. Lower front cut away around glowing coals (x=10..21, y=18..25)
    cutout_spans = {
        18: (12, 19),
        19: (11, 20),
        20: (10, 21),
        21: (10, 21),
        22: (10, 21),
        23: (10, 21),
        24: (10, 21),
        25: (10, 21),
    }
    cutout_set = {
        (x, y)
        for y, (x1, x2) in cutout_spans.items()
        for x in range(x1, x2 + 1)
    }

    # Fire-lit cut copper rim framing the cutout opening
    for y in range(17, 26):
        for x in range(9, 23):
            if (x, y) not in cutout_set and (x, y) in bucket_set:
                adj_cut = any(
                    (nx, ny) in cutout_set
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
                )
                if adj_cut and x not in (5, 26) and y < 25:
                    px(img, x, y, aka[6] if y >= 18 else aka[5])

    # Dark cutout outline & inner hearth base plate
    for y, (x1, x2) in cutout_spans.items():
        for x in range(x1, x2 + 1):
            if y == 25:
                px(img, x, y, kuro[0])
            elif x == x1 or x == x2 or (x, y - 1) not in cutout_set:
                # Warm firelight catching right inner cut copper thickness
                if x == x2 and 20 <= y <= 24:
                    px(img, x, y, aka[6])
                else:
                    px(img, x, y, aka[0])
            else:
                # Deep dark stove interior behind coals
                px(img, x, y, red[0] if y <= 20 else red[2])

    # Sculpted bed of glowing coals & dark charcoal lumps inside x=11..20, y=19..24
    coal_map = {
        19: [red[0], red[1], red[2], orange[2], red[2], red[1], red[2], red[0]],
        20: [red[1], orange[3], kuro[0], orange[4], yellow[4], kuro[0], red[3], red[1]],
        21: [red[2], kuro[0], kuro[0], orange[5], orange[3], kuro[0], orange[4], red[3]],
        22: [orange[2], orange[4], yellow[5], orange[4], kuro[0], orange[5], yellow[4], orange[3]],
        23: [red[3], kuro[0], orange[4], yellow[5], orange[4], orange[3], kuro[0], red[3]],
        24: [kuro[1], red[3], orange[3], kuro[0], kuro[0], orange[4], red[3], kuro[1]],
    }
    for cy, row_cols in coal_map.items():
        x_start = 12
        for i, col in enumerate(row_cols):
            px(img, x_start + i, cy, col)
    # Side ember fill at x=11 and x=20
    for cy in range(20, 25):
        px(img, 11, cy, orange[3] if cy in (22, 23) else red[2])
        px(img, 20, cy, aka[0])
        px(img, 19, cy, orange[3] if cy == 22 else red[3])
    # Re-assert crisp darkhearth bottom lip at y=25
    hline(img, 10, 21, 25, kuro[0])

    # 5. Front-left and front-right black iron feet (reaching y=29)
    # Front-left foot (x=4..8, y=22..29)
    rect(img, 5, 22, 7, 24, kuro[0])
    px(img, 6, 23, kuro[5])
    px(img, 6, 24, kuro[3])
    fl_foot = {
        25: (4, 8),
        26: (4, 8),
        27: (4, 8),
        28: (4, 8),
        29: (4, 7),
    }
    for fy, (fx1, fx2) in fl_foot.items():
        for fx in range(fx1, fx2 + 1):
            if fy == 29 or fx == fx1 or fx == fx2:
                px(img, fx, fy, kuro[0])
            elif fx == 5:
                px(img, fx, fy, kuro[4])
            elif fx == 6:
                px(img, fx, fy, kuro[3])
            else:
                px(img, fx, fy, kuro[1])

    # Front-right foot (x=23..27, y=22..29)
    rect(img, 24, 22, 26, 24, kuro[0])
    px(img, 25, 23, kuro[4])
    px(img, 25, 24, kuro[2])
    fr_foot = {
        25: (23, 27),
        26: (23, 27),
        27: (23, 27),
        28: (23, 27),
        29: (24, 27),
    }
    for fy, (fx1, fx2) in fr_foot.items():
        for fx in range(fx1, fx2 + 1):
            if fy == 29 or fx == fx1 or fx == fx2:
                px(img, fx, fy, kuro[0])
            elif fx == 24:
                px(img, fx, fy, kuro[3])
            elif fx == 25:
                px(img, fx, fy, kuro[2])
            else:
                px(img, fx, fy, kuro[1])

    # 6. Rolled copper top rim & flat steel/cast-iron hotplate (y=8..16, x=5..26)
    cx, cy = 15.5, 12.0
    rx_out, ry_out = 10.6, 4.1
    top_rim = set()
    for y in range(7, 18):
        for x in range(4, 28):
            d = ((x - cx) / rx_out) ** 2 + ((y - cy) / ry_out) ** 2
            if d <= 1.0:
                top_rim.add((x, y))

    for x, y in top_rim:
        is_outer = any(
            (nx, ny) not in top_rim
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_outer:
            # Top/side outer edge gets copper outline; front rim crease gets warm bevel
            if y <= 12 or x in (5, 26):
                px(img, x, y, aka[0])
            else:
                px(img, x, y, aka[1] if x >= 19 else aka[2])
        else:
            if x + y <= 24:
                px(img, x, y, aka[7])
            elif x + y <= 28:
                px(img, x, y, aka[6])
            elif x <= 18:
                px(img, x, y, aka[5])
            else:
                px(img, x, y, aka[4])

    # Flat cast-iron/steel hotplate recessed cleanly inside the copper rim
    rx_plate, ry_plate = 8.4, 2.8
    plate_set = set()
    for y in range(8, 17):
        for x in range(6, 26):
            d = ((x - cx) / rx_plate) ** 2 + ((y - 12.1) / ry_plate) ** 2
            if d <= 1.0:
                plate_set.add((x, y))

    for x, y in plate_set:
        is_rim = any(
            (nx, ny) not in plate_set
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_rim:
            px(img, x, y, steel[0] if y <= 12 else steel[1])
        else:
            # Flat top-left lit hotplate surface
            val = (x - 8) + (y - 9) * 1.6
            if val < 5.5:
                c = steel[4]
            elif val < 11.0:
                c = steel[3]
            else:
                c = steel[2]
            px(img, x, y, c)

    # Concentric central stove burner lid ring & lifter slot on the flat hotplate
    for y in range(10, 15):
        for x in range(11, 21):
            d = ((x - cx) / 4.2) ** 2 + ((y - 12.1) / 1.45) ** 2
            if 0.62 <= d <= 1.15:
                px(img, x, y, steel[1] if (x + y <= 27) else steel[4])
    hline(img, 15, 16, 12, steel[0])
    px(img, 14, 11, steel[5])
    px(img, 15, 11, steel[5])

    # 7. Side pivot lugs and thick black carry handle raised over the flat hotplate
    # Left lug (x=3..5, y=11..14) & Right lug (x=26..28, y=11..14)
    rect(img, 3, 11, 5, 14, kuro[0])
    px(img, 4, 12, kuro[5])
    px(img, 4, 13, kuro[3])

    rect(img, 26, 11, 28, 14, kuro[0])
    px(img, 27, 12, kuro[4])
    px(img, 27, 13, kuro[2])

    # Thick arched carry handle (leaves y=6..7 transparent daylight above hotplate)
    # Left rising arm
    for hy in range(6, 12):
        px(img, 4, hy, kuro[0])
        px(img, 5, hy, kuro[4] if hy <= 9 else kuro[3])
        px(img, 6, hy, kuro[0])
    # Right rising arm
    for hy in range(6, 12):
        px(img, 25, hy, kuro[0])
        px(img, 26, hy, kuro[3] if hy <= 8 else kuro[2])
        px(img, 27, hy, kuro[0])

    # Curved shoulders at y=4..6
    px(img, 5, 5, kuro[0])
    px(img, 6, 5, kuro[4])
    px(img, 7, 5, kuro[4])
    px(img, 8, 5, kuro[0])
    px(img, 7, 6, kuro[0])

    px(img, 23, 5, kuro[0])
    px(img, 24, 5, kuro[3])
    px(img, 25, 5, kuro[2])
    px(img, 26, 5, kuro[0])
    px(img, 24, 6, kuro[0])

    # Top thick carry arch & grip (y=2..5 across x=6..25)
    hline(img, 8, 23, 2, kuro[0])
    px(img, 6, 4, kuro[0])
    px(img, 7, 3, kuro[0])
    px(img, 7, 4, kuro[4])
    hline(img, 8, 10, 3, kuro[5])
    hline(img, 8, 10, 4, kuro[3])
    hline(img, 9, 10, 5, kuro[0])

    # Extra-thick central carry grip (x=11..20, y=2..5)
    hline(img, 11, 16, 3, kuro[6])
    hline(img, 17, 20, 3, kuro[5])
    hline(img, 11, 15, 4, kuro[4])
    hline(img, 16, 20, 4, kuro[3])
    hline(img, 11, 20, 5, kuro[0])

    hline(img, 21, 23, 3, kuro[4])
    hline(img, 21, 23, 4, kuro[2])
    hline(img, 21, 22, 5, kuro[0])
    px(img, 24, 3, kuro[0])
    px(img, 24, 4, kuro[3])
    px(img, 25, 4, kuro[0])

    return img


def draw_giants_belt_punch():
    """
    48x32 px: A giant pair of leather punches lies partly open, with two
    red-brown grips and a dark star-shaped wheel caught between the blunt silver jaws.
    """
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    steel = PAL["steel"]
    kuro = PAL["kuro"]
    brick = PAL["brick"]
    pave = PAL["pavement"]

    # 1. Ground contact shadows beneath lower blunt jaw, central pivot, and both grips
    hline(img, 3, 15, 28, pave[1])
    hline(img, 4, 13, 28, pave[0])
    hline(img, 14, 19, 26, pave[0])
    hline(img, 19, 25, 23, pave[0])
    px(img, 18, 23, pave[1])
    px(img, 26, 23, pave[1])

    # Contact shadow under upper (rear) grip tail
    for x in range(29, 44):
        sy = 12 if x < 40 else 13
        px(img, x, sy, pave[0] if 32 <= x <= 42 else pave[1])

    # Contact shadow under lower (front) grip
    for x in range(27, 45):
        if x <= 31:
            sy = 26
        elif x <= 37:
            sy = 27
        else:
            sy = 28
        px(img, x, sy, pave[0])
        if x in (27, 44):
            px(img, x, sy, pave[1])
    px(img, 45, 27, pave[1])

    # 2. Inner steel V-spring & grip tang necks emerging from the pivot (x=24..30)
    # Sleek tension V-spring in the throat between the partly open grips
    for sx, sy, sc in [
        (26, 12, steel[2]), (27, 12, steel[4]), (28, 13, steel[4]), (29, 13, steel[3]),
        (30, 14, steel[5]),
        (29, 15, steel[3]), (28, 15, steel[4]), (27, 16, steel[3]), (26, 16, steel[2]),
    ]:
        px(img, sx, sy, sc)
        if img.getpixel((sx, sy - 1))[3] == 0:
            px(img, sx, sy - 1, steel[0])
        if img.getpixel((sx, sy + 1))[3] == 0:
            px(img, sx, sy + 1, steel[0])
    px(img, 31, 14, steel[0])

    # Silver tang necks connecting pivot block to the two red-brown grips
    for x in range(24, 28):
        # Upper tang
        px(img, x, 7, steel[0])
        px(img, x, 8, steel[5])
        px(img, x, 9, steel[4])
        px(img, x, 10, steel[2])
        px(img, x, 11, steel[0])
        # Lower tang
        px(img, x, 16, steel[0])
        px(img, x, 17, steel[5])
        px(img, x, 18, steel[4])
        px(img, x, 19, steel[3])
        px(img, x, 20, steel[2])
        px(img, x, 21, steel[0])

    # 3. Upper (rear) red-brown grip (x=27..44, y=4..12) in 3/4 top-down view
    for x in range(27, 45):
        if x in (27, 28):
            y_top, top_h, face_h = 5, 3, 3  # Flared grip collar
        elif x <= 32:
            y_top, top_h, face_h = 5, 3, 2
        elif x <= 39:
            y_top, top_h, face_h = 4, 3, 3
        elif x <= 43:
            y_top, top_h, face_h = 5, 3, 3
        else:
            # Rounded end cap outline at x=44
            vline(img, 44, 6, 11, brick[0])
            continue

        y_bot = y_top + top_h + face_h + 1
        px(img, x, y_top, brick[0])
        px(img, x, y_bot, brick[0])

        is_rib = x in (31, 35, 39)
        is_collar = x == 27

        # Top plane (bright red-brown leather lit from top-left)
        for i in range(top_h):
            yy = y_top + 1 + i
            if is_collar and i == 0:
                c = brick[0] if x == 27 else brick[6]
            elif is_rib:
                c = brick[4] if i == 0 else brick[3]
            else:
                if i == 0:
                    c = brick[6]
                elif i == 1:
                    c = brick[5]
                else:
                    c = brick[4]
            px(img, x, yy, c)

        # Vertical front face (3/4 thickness & shadow)
        for j in range(face_h):
            yy = y_top + 1 + top_h + j
            if is_rib:
                c = brick[2] if j == 0 else brick[1]
            else:
                if j == 0:
                    c = brick[3]
                elif j == 1:
                    c = brick[2]
                else:
                    c = brick[1]
            px(img, x, yy, c)
    vline(img, 27, 5, 12, brick[0])
    vline(img, 28, 6, 8, brick[6])
    vline(img, 28, 9, 11, brick[3])

    # 4. Upper (rear) blunt silver jaw (x=2..19, y=2..11)
    # Squared-off blunt nose at x=2..6, arching cleanly over the star wheel across x=7..16
    upper_jaw_cols = {
        2: (5, 0, 0),   # Vertical blunt left outline (y=5..10)
        3: (4, 3, 3),   # y_top=4, top=5..7, face=8..10, bot=11
        4: (4, 3, 3),
        5: (4, 3, 3),
        6: (3, 4, 2),   # y_top=3, top=4..7, face=8..9, bot=10
        7: (2, 3, 2),   # y_top=2, top=3..5, face=6..7, bot=8 (clears star spike at y=9)
        8: (2, 3, 2),
        9: (2, 3, 2),
        10: (2, 3, 2),
        11: (2, 3, 2),
        12: (2, 3, 2),
        13: (2, 3, 2),
        14: (2, 3, 2),
        15: (2, 3, 2),
        16: (3, 3, 2),  # y_top=3, top=4..6, face=7..8, bot=9
        17: (4, 3, 2),  # y_top=4, top=5..7, face=8..9, bot=10
        18: (6, 3, 2),  # Enters central pivot block cleanly above star spike at x=17, y=13..14
        19: (8, 3, 2),
    }
    vline(img, 2, 5, 10, steel[0])
    for x in range(3, 20):
        y_top, top_h, face_h = upper_jaw_cols[x]
        y_bot = y_top + top_h + face_h + 1
        px(img, x, y_top, steel[0])
        px(img, x, y_bot, steel[0])
        for i in range(top_h):
            yy = y_top + 1 + i
            c = steel[6] if (i == 0 and x <= 14) else (steel[5] if i <= 1 else steel[4])
            px(img, x, yy, c)
        for j in range(face_h):
            yy = y_top + 1 + top_h + j
            c = steel[3] if j == 0 else steel[2]
            px(img, x, yy, c)
    # Close vertical step outlines cleanly
    px(img, 6, 11, steel[0])
    px(img, 7, 9, steel[0])
    px(img, 7, 10, steel[0])
    px(img, 16, 3, steel[0])
    px(img, 17, 4, steel[0])
    vline(img, 18, 5, 6, steel[0])
    vline(img, 19, 7, 8, steel[0])

    # 5. Lower (front) blunt silver jaw (x=2..19, y=17..27)
    # Wide flat blunt silver anvil head at x=2..10, curving back into pivot at x=16..19
    lower_jaw_cols = {
        3: (19, 3, 4),  # y_top=19, top=20..22, face=23..26, bot=27
        4: (19, 3, 4),
        5: (19, 3, 4),
        6: (19, 3, 4),
        7: (19, 3, 4),
        8: (19, 3, 4),
        9: (19, 3, 4),
        10: (19, 3, 4),
        11: (19, 3, 4),
        12: (19, 3, 4),
        13: (19, 3, 3),  # bot=26
        14: (19, 3, 3),
        15: (18, 3, 3),  # bot=25
        16: (18, 3, 3),
        17: (17, 3, 3),  # bot=24
        18: (16, 3, 3),  # bot=23
        19: (16, 3, 3),
    }
    vline(img, 2, 20, 26, steel[0])
    for x in range(3, 20):
        y_top, top_h, face_h = lower_jaw_cols[x]
        y_bot = y_top + top_h + face_h + 1
        px(img, x, y_top, steel[0])
        px(img, x, y_bot, steel[0])
        for i in range(top_h):
            yy = y_top + 1 + i
            if 7 <= x <= 10 and i >= 1:
                # Hardened anvil strike plate under the star punch point
                c = steel[4]
            elif i == 0 and x <= 12:
                c = steel[6]
            elif i <= 1:
                c = steel[5]
            else:
                c = steel[4]
            px(img, x, yy, c)
        for j in range(face_h):
            yy = y_top + 1 + top_h + j
            if j == 0:
                c = steel[3]
            elif j <= 2:
                c = steel[2]
            else:
                c = steel[1]
            px(img, x, yy, c)
    px(img, 12, 27, steel[0])
    px(img, 14, 26, steel[0])
    px(img, 16, 25, steel[0])
    px(img, 17, 24, steel[0])

    # 6. Dark star-shaped wheel caught squarely between the blunt silver jaws (x=5..17, y=9..19)
    # Exact 6-pointed rotary star punch wheel with deep V-valleys and 3/4 vertical thickness
    star_top_rows = {
        9: [(8, 9), (13, 14)],
        10: [(8, 10), (12, 14)],
        11: [(9, 13)],
        12: [(7, 15)],
        13: [(5, 17)],
        14: [(5, 17)],
        15: [(7, 15)],
        16: [(9, 13)],
        17: [(8, 10), (12, 14)],
        18: [(8, 9), (13, 14)],
    }
    star_top = set()
    for sy, segs in star_top_rows.items():
        for sx1, sx2 in segs:
            for sx in range(sx1, sx2 + 1):
                star_top.add((sx, sy))

    # 1px dark 3/4 vertical thickness underneath every spike and bottom edge of the star wheel
    for sx, sy in sorted(star_top, key=lambda p: p[1], reverse=True):
        if (sx, sy + 1) not in star_top:
            px(img, sx, sy + 1, kuro[0])

    # Shade top plane & crisp dark outlines of the 6-pointed dark star wheel
    for sx, sy in star_top:
        is_edge = any(
            (nx, ny) not in star_top
            for nx, ny in ((sx - 1, sy), (sx + 1, sy), (sx, sy - 1), (sx, sy + 1))
        )
        if is_edge:
            # Keep outer tips & bottom-right edges crisp kuro[0..1], top-left edges lit kuro[4]
            if (sx, sy + 1) not in star_top or (sx + 1, sy) not in star_top:
                px(img, sx, sy, kuro[0] if sy >= 15 else kuro[1])
            elif (sx, sy - 1) not in star_top and sx <= 13:
                px(img, sx, sy, kuro[4])
            else:
                px(img, sx, sy, kuro[0])
        else:
            if sx + sy <= 23:
                px(img, sx, sy, kuro[4])
            elif sx + sy <= 26:
                px(img, sx, sy, kuro[3])
            else:
                px(img, sx, sy, kuro[2])

    # Crisp dark star tip definitions + top-left metallic glints on each of the 6 star spikes
    for tx, ty in [(8, 9), (13, 9), (5, 13), (17, 13), (8, 18), (14, 18)]:
        px(img, tx, ty, kuro[0])
    for hx, hy in [(9, 9), (9, 10), (13, 10), (6, 13), (7, 12), (15, 13), (9, 17), (13, 17)]:
        px(img, hx, hy, kuro[5] if hx <= 10 and hy <= 13 else kuro[4])

    # Silver center axle pin at the hub of the dark star-shaped wheel (x=10..12, y=13..14)
    rect(img, 10, 12, 12, 15, kuro[1])
    px(img, 11, 13, steel[6])
    px(img, 12, 13, steel[5])
    px(img, 11, 14, steel[4])
    px(img, 12, 14, steel[2])

    # Subtle contact shade on the lower silver anvil right beneath the bottom star spikes
    px(img, 8, 20, steel[3])
    px(img, 9, 20, steel[3])
    px(img, 13, 20, steel[3])

    # 7. Heavy central silver box-joint pivot hub (x=19..25, y=9..22)
    # Top plane (y=10..16) + 5px front vertical face (y=17..21)
    hline(img, 20, 24, 9, steel[0])
    hline(img, 20, 24, 22, steel[0])
    vline(img, 19, 10, 21, steel[0])
    vline(img, 25, 10, 21, steel[0])

    for y in range(10, 17):
        for x in range(20, 25):
            if y == 10 or x == 20:
                c = steel[6]
            elif x + y <= 35:
                c = steel[5]
            else:
                c = steel[4]
            px(img, x, y, c)

    # Round central silver pivot bolt (x=21..23, y=12..14)
    px(img, 21, 12, steel[6])
    px(img, 22, 12, steel[5])
    px(img, 23, 12, steel[2])
    px(img, 21, 13, steel[5])
    px(img, 22, 13, steel[3])
    px(img, 23, 13, steel[1])
    px(img, 21, 14, steel[2])
    px(img, 22, 14, steel[1])
    px(img, 23, 14, steel[1])

    # Layered hinge front vertical face (y=17..21)
    hline(img, 20, 24, 16, steel[3])
    hline(img, 20, 24, 17, steel[3])
    hline(img, 20, 24, 18, steel[2])
    hline(img, 20, 24, 19, steel[1])  # Interlocking box-joint seam
    hline(img, 20, 24, 20, steel[2])
    hline(img, 20, 24, 21, steel[1])

    # 8. Lower (front) red-brown grip (x=27..45, y=16..27), splayed open from upper grip
    for x in range(27, 46):
        if x in (27, 28):
            y_top, top_h, face_h = 16, 4, 4  # Flared foreground grip guard collar
        elif x <= 31:
            y_top, top_h, face_h = 17, 3, 4
        elif x <= 37:
            y_top, top_h, face_h = 18, 4, 3
        elif x <= 43:
            y_top, top_h, face_h = 19, 4, 3
        elif x == 44:
            y_top, top_h, face_h = 20, 3, 3
        else:
            vline(img, 45, 21, 26, brick[0])
            continue

        y_bot = y_top + top_h + face_h + 1
        px(img, x, y_top, brick[0])
        px(img, x, y_bot, brick[0])

        is_rib = x in (31, 35, 39)

        # Broad top plane of lower red-brown grip
        for i in range(top_h):
            yy = y_top + 1 + i
            if is_rib:
                c = brick[4] if i == 0 else brick[3]
            else:
                if i == 0:
                    c = brick[6]
                elif i <= 2:
                    c = brick[5]
                else:
                    c = brick[4]
            px(img, x, yy, c)

        # Thick vertical front face of lower red-brown grip
        for j in range(face_h):
            yy = y_top + 1 + top_h + j
            if is_rib:
                c = brick[2] if j == 0 else brick[1]
            else:
                if j == 0:
                    c = brick[3]
                elif j == 1:
                    c = brick[2]
                else:
                    c = brick[1]
            px(img, x, yy, c)

    vline(img, 27, 16, 25, brick[0])
    vline(img, 28, 17, 20, brick[6])
    vline(img, 28, 21, 24, brick[3])
    px(img, 32, 18, brick[0])
    px(img, 38, 19, brick[0])
    px(img, 44, 20, brick[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-iron-scoop-footbath", (32, 32), draw_iron_scoop_footbath()),
        ("fa-copper-bucket-stove", (32, 32), draw_copper_bucket_stove()),
        ("fa-giants-belt-punch", (48, 32), draw_giants_belt_punch()),
    ]

    for sprite_id, (w, h), img in sprites:
        validate_sprite(img, w, h, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()