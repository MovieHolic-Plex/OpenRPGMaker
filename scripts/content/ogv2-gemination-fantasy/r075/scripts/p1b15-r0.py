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


P = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGBS = {c[:3] for ramp in P.values() for c in ramp}


def put(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put(img, x, y, col)


def vline(img, x, y1, y2, col):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        put(img, x, y, col)


def rect(img, x1, y1, x2, y2, col):
    draw = ImageDraw.Draw(img)
    draw.rectangle([min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2)], fill=col)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in locked palette"
                )


def draw_rhubarb_crumble_pan():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    kuro = P["kuro"]
    yel = P["yellow"]
    pnk = P["pink"]
    asp = P["asphalt"]

    # 1. Soft opaque contact shadow under pan belly and short feet
    hline(img, 7, 24, 13, asp[1])
    hline(img, 6, 25, 14, asp[1])
    hline(img, 8, 23, 14, asp[0])
    hline(img, 7, 24, 15, asp[1])
    hline(img, 8, 11, 15, asp[0])
    hline(img, 20, 23, 15, asp[0])

    # 2. Two short iron feet (left lit, right shaded)
    # Left foot: x=8..11, y=12..14
    rect(img, 8, 12, 11, 14, kuro[0])
    put(img, 9, 13, kuro[4])
    put(img, 10, 13, kuro[2])
    # Right foot: x=20..23, y=12..14
    rect(img, 20, 12, 23, 14, kuro[0])
    put(img, 21, 13, kuro[2])
    put(img, 22, 13, kuro[1])

    # 3. Broad oval iron pan front face / bowl belly (y=5..13)
    bowl_spans = {
        5: (5, 26),
        6: (5, 26),
        7: (5, 26),
        8: (5, 26),
        9: (6, 25),
        10: (6, 25),
        11: (7, 24),
        12: (9, 22),
        13: (11, 20),
    }
    for y, (xl, xr) in bowl_spans.items():
        for x in range(xl, xr + 1):
            if x == xl or x == xr or y == 13:
                put(img, x, y, kuro[0])
            elif y == 12 and (x <= 10 or x >= 21):
                put(img, x, y, kuro[0])
            else:
                if x <= 8:
                    c = kuro[3]
                elif x <= 12:
                    c = kuro[4]
                elif x <= 16:
                    c = kuro[3]
                elif x <= 20:
                    c = kuro[2]
                else:
                    c = kuro[1]
                if y == 12 and c in (kuro[4], kuro[3]):
                    c = kuro[2]
                put(img, x, y, c)

    # Subtle specular band on left front iron wall
    put(img, 10, 10, kuro[5])
    put(img, 11, 10, kuro[5])
    put(img, 10, 11, kuro[4])

    # 4. Two blocky side grips (3/4 top plane + front thickness)
    # Left blocky grip: x=1..5, y=4..8
    hline(img, 2, 5, 4, kuro[0])
    put(img, 1, 5, kuro[0])
    put(img, 2, 5, kuro[6])
    put(img, 3, 5, kuro[5])
    put(img, 4, 5, kuro[5])
    put(img, 1, 6, kuro[0])
    hline(img, 2, 4, 6, kuro[4])
    put(img, 1, 7, kuro[0])
    hline(img, 2, 4, 7, kuro[2])
    hline(img, 2, 5, 8, kuro[0])

    # Right blocky grip: x=26..30, y=4..8
    hline(img, 26, 29, 4, kuro[0])
    put(img, 27, 5, kuro[4])
    put(img, 28, 5, kuro[3])
    put(img, 29, 5, kuro[3])
    put(img, 30, 5, kuro[0])
    hline(img, 27, 29, 6, kuro[2])
    put(img, 30, 6, kuro[0])
    hline(img, 27, 29, 7, kuro[1])
    put(img, 30, 7, kuro[0])
    hline(img, 26, 29, 8, kuro[0])

    # 5. Oval top pan rim (y=1..9)
    rim_spans = {
        1: (10, 21),
        2: (7, 24),
        3: (6, 25),
        4: (5, 26),
        5: (5, 26),
        6: (5, 26),
        7: (6, 25),
        8: (7, 24),
        9: (10, 21),
    }
    for y, (xl, xr) in rim_spans.items():
        for x in range(xl, xr + 1):
            if y == 1:
                put(img, x, y, kuro[0])
            elif y == 2 and (x <= 9 or x >= 22):
                put(img, x, y, kuro[0])
            elif y == 3 and (x == 6 or x == 25):
                put(img, x, y, kuro[0])
            elif y in (4, 5, 6) and (x == 5 or x == 26):
                put(img, x, y, kuro[0])
            else:
                # Rim metal catchlight on front/left lip, darker on back/right inner wall
                if y <= 3:
                    c = kuro[2] if x < 16 else kuro[1]
                else:
                    if x <= 11:
                        c = kuro[5]
                    elif x <= 15:
                        c = kuro[5] if y >= 8 else kuro[4]
                    elif x <= 19:
                        c = kuro[4]
                    else:
                        c = kuro[3] if y >= 8 else kuro[2]
                put(img, x, y, c)

    # Extra bright rim gleam on front-left lip
    put(img, 8, 8, kuro[6])
    put(img, 9, 8, kuro[6])
    put(img, 10, 9, kuro[6])
    put(img, 11, 9, kuro[6])

    # 6. Golden crumble crust filling the top oval plane (y=2..8)
    food_spans = {
        2: (10, 21),
        3: (8, 23),
        4: (7, 24),
        5: (6, 25),
        6: (7, 24),
        7: (8, 23),
        8: (11, 20),
    }
    rng = random.Random(2026)
    for y, (xl, xr) in food_spans.items():
        for x in range(xl, xr + 1):
            # Base crumble shading: sunlit top-left to toasted golden-brown bottom-right
            bias = (x - 6) * 0.08 + (y - 2) * 0.18
            n = rng.random()
            if x == xr or (y == 8 and x >= 17):
                shade = yel[1]
            elif bias < 0.9:
                shade = yel[4] if n > 0.35 else yel[3]
            elif bias < 1.6:
                shade = yel[3] if n > 0.3 else yel[2]
            else:
                shade = yel[2] if n > 0.35 else yel[1]
            put(img, x, y, shade)

    # Toasted crevices and crusty lumps in golden crumble
    crumb_details = [
        (10, 2, yel[2]), (11, 2, yel[4]), (12, 2, yel[5]), (15, 2, yel[3]), (19, 2, yel[2]), (21, 2, yel[0]),
        (8, 3, yel[4]), (9, 3, yel[5]), (10, 3, yel[3]), (11, 3, yel[1]), (20, 3, yel[4]), (22, 3, yel[2]), (23, 3, yel[0]),
        (7, 4, yel[4]), (8, 4, yel[5]), (9, 4, yel[4]), (21, 4, yel[4]), (22, 4, yel[3]), (24, 4, yel[0]),
        (6, 5, yel[3]), (7, 5, yel[5]), (8, 5, yel[3]), (9, 5, yel[1]), (21, 5, yel[3]), (23, 5, yel[2]), (25, 5, yel[0]),
        (7, 6, yel[3]), (8, 6, yel[4]), (10, 6, yel[2]), (21, 6, yel[2]), (22, 6, yel[3]), (24, 6, yel[0]),
        (8, 7, yel[2]), (9, 7, yel[4]), (10, 7, yel[3]), (11, 7, yel[1]), (20, 7, yel[2]), (22, 7, yel[1]), (23, 7, yel[0]),
        (12, 8, yel[3]), (13, 8, yel[4]), (15, 8, yel[2]), (18, 8, yel[1]), (20, 8, yel[0]),
    ]
    for x, y, c in crumb_details:
        put(img, x, y, c)

    # 7. Broken-open crust fissure revealing stewed pink rhubarb fruit & glossy bubbles
    pink_opening = {
        3: (13, 18),
        4: (11, 19),
        5: (10, 20),
        6: (11, 19),
        7: (13, 17),
    }
    for y, (xl, xr) in pink_opening.items():
        for x in range(xl, xr + 1):
            # Recessed shadow directly under overhanging upper/left crust rim
            if y == 3 or x == xl:
                c = pnk[1]
            elif x == xr or y == 7:
                c = pnk[2]
            else:
                c = pnk[3] if (x + y) % 2 == 0 else pnk[2]
            put(img, x, y, c)

    # Deep dark berry-rhubarb crevice under overhanging crust lip + plump pink stalks + glints
    fruit_accents = [
        (13, 3, pnk[0]), (14, 3, pnk[1]), (17, 3, pnk[2]),
        (11, 4, pnk[0]), (12, 4, pnk[4]), (13, 4, pnk[5]), (14, 4, pnk[3]), (17, 4, pnk[4]), (18, 4, pnk[3]),
        (10, 5, pnk[1]), (11, 5, pnk[3]), (12, 5, pnk[4]), (13, 5, pnk[2]), (16, 5, pnk[4]), (17, 5, pnk[5]), (19, 5, pnk[2]),
        (11, 6, pnk[1]), (12, 6, pnk[3]), (13, 6, pnk[4]), (14, 6, pnk[5]), (16, 6, pnk[3]), (18, 6, pnk[1]),
        (14, 7, pnk[3]), (15, 7, pnk[4]), (16, 7, pnk[2]),
        # Floating broken golden crumb chunk sitting atop the pink fruit
        (15, 4, yel[5]), (16, 4, yel[3]), (15, 5, yel[2]),
        # Crisp crumble rim highlights right around the break
        (12, 3, yel[5]), (10, 4, yel[5]), (19, 3, yel[4]), (20, 4, yel[4]), (12, 7, yel[4]),
    ]
    for x, y, c in fruit_accents:
        put(img, x, y, c)

    return img


def draw_barrel_stave_bass():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    cha = P["cha"]
    ced = P["cedar"]
    dwd = P["darkwood"]
    stl = P["steel"]
    crm = P["cream"]
    asp = P["asphalt"]

    # 1. Soft opaque contact shadow under the wooden stand
    hline(img, 5, 26, 43, asp[1])
    hline(img, 3, 28, 44, asp[1])
    hline(img, 5, 26, 44, asp[0])
    hline(img, 2, 29, 45, asp[1])
    hline(img, 4, 27, 45, asp[0])
    hline(img, 3, 28, 46, asp[1])
    hline(img, 4, 9, 46, asp[0])
    hline(img, 22, 27, 46, asp[0])

    # 2. Wooden stand - back/side 3/4 cradle blocks (x=3..7 and x=24..28, y=37..41)
    # Left cradle post with visible 3/4 top plane (y=38..39)
    hline(img, 4, 6, 37, dwd[0])
    for y in (38, 39):
        put(img, 3, y, dwd[0])
        put(img, 4, y, dwd[5])
        put(img, 5, y, dwd[5] if y == 38 else dwd[4])
        put(img, 6, y, dwd[4])
        put(img, 7, y, dwd[0])
    put(img, 3, 40, dwd[0])
    put(img, 4, 40, dwd[4])
    put(img, 5, 40, dwd[3])

    # Right cradle post with visible 3/4 top plane (y=38..39)
    hline(img, 25, 27, 37, dwd[0])
    for y in (38, 39):
        put(img, 24, y, dwd[0])
        put(img, 25, y, dwd[4])
        put(img, 26, y, dwd[3])
        put(img, 27, y, dwd[2])
        put(img, 28, y, dwd[0])
    put(img, 26, 40, dwd[2])
    put(img, 27, 40, dwd[1])
    put(img, 28, 40, dwd[0])

    # 3. Shallow upright barrel body - front stave wall (y=24..40)
    for y in range(24, 40):
        bulge = 1 if 29 <= y <= 35 else 0
        xl, xr = 6 - bulge, 25 + bulge
        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                put(img, x, y, cha[0])
                continue
            # Curved stave seams
            s1 = 8 - bulge
            s2 = 11
            s3 = 15
            s4 = 20
            s5 = 22 + bulge
            if x in (s1, s2):
                c = cha[2] if y < 35 else cha[1]
            elif x == s3:
                c = cha[1]
            elif x in (s4, s5):
                c = cha[0] if x == s5 else cha[1]
            else:
                if x < s1:
                    c = cha[4]
                elif x < s2:
                    c = cha[6] if y <= 32 else cha[5]
                elif x < s3:
                    c = cha[5] if x <= 13 else cha[4]
                elif x < s4:
                    c = cha[4] if x <= 17 else cha[3]
                elif x < s5:
                    c = cha[2]
                else:
                    c = cha[1]
            put(img, x, y, c)

    # Sunlit woodgrain highlights on upper-left stave
    vline(img, 9, 28, 31, cha[7])
    put(img, 10, 29, cha[6])

    # Acoustic bass f-holes cut into front staves flanking the strings
    for y, lx, rx in [(30, 10, 20), (31, 9, 21), (32, 9, 21), (33, 9, 21), (34, 8, 22)]:
        put(img, lx, y, cha[0])
        put(img, rx, y, cha[0])
    put(img, 10, 32, cha[6])
    put(img, 19, 32, cha[3])

    # 4. Shallow upright barrel - clearly visible 3/4 oval top plane (y=17..25)
    top_spans = {
        17: (11, 20),
        18: (8, 23),
        19: (7, 24),
        20: (6, 25),
        21: (6, 25),
        22: (6, 25),
        23: (7, 24),
        24: (8, 23),
        25: (11, 20),
    }
    for y, (xl, xr) in top_spans.items():
        for x in range(xl, xr + 1):
            if y == 17:
                put(img, x, y, cha[0])
            elif y == 18 and (x <= 10 or x >= 21):
                put(img, x, y, cha[0])
            elif y in (19, 20, 21, 22) and (x == xl or x == xr):
                put(img, x, y, cha[0])
            else:
                # Raised outer wooden chime ring vs recessed planked barrel head
                is_chime = (
                    (y == 18)
                    or (y == 19 and (x <= 8 or x >= 23))
                    or (y in (23, 24) and (x == xl or x == xr))
                    or (y == 25)
                )
                if is_chime:
                    c = cha[6] if x <= 14 else (cha[5] if x <= 19 else cha[3])
                else:
                    # Inner sunken barrel head planks with 1px inner rim shadow at y=19
                    if y == 19:
                        c = cha[3] if x <= 15 else cha[2]
                    elif x in (9, 21):
                        c = cha[2]  # vertical head plank seams
                    elif x <= 12:
                        c = cha[6] if y >= 21 else cha[5]
                    elif x <= 18:
                        c = cha[5]
                    else:
                        c = cha[4] if x <= 22 else cha[3]
                put(img, x, y, c)

    # 5. Upper curved iron hoop (y=22..27) & flat lower iron rim hoop (y=38..40)
    for x in range(6, 26):
        if x in (6, 25):
            hy = 23
        elif x in (7, 8, 23, 24):
            hy = 24
        elif x in (9, 10, 21, 22):
            hy = 25
        else:
            hy = 26

        if x in (6, 25):
            hc = stl[0]
        elif x <= 10:
            hc = stl[5]
        elif x <= 15:
            hc = stl[4]
        elif x <= 20:
            hc = stl[3]
        else:
            hc = stl[2] if x <= 23 else stl[1]

        put(img, x, hy, hc)
        put(img, x, hy + 1, stl[0] if x in (6, 25) else (stl[3] if x <= 13 else stl[1]))
        # 1px shadow cast onto barrel staves below upper hoop
        if 7 <= x <= 24:
            put(img, x, hy + 2, cha[1] if x >= 16 else cha[2])

    # Rivets on upper hoop
    put(img, 9, 25, stl[6])
    put(img, 22, 25, stl[4])

    # Flat lower barrel rim (y=38..40) resting horizontally in the wooden stand
    for x in range(6, 26):
        if x in (6, 25):
            hc_top, hc_bot = stl[0], stl[0]
        elif x <= 10:
            hc_top, hc_bot = stl[5], stl[3]
        elif x <= 15:
            hc_top, hc_bot = stl[4], stl[2]
        elif x <= 20:
            hc_top, hc_bot = stl[3], stl[1]
        else:
            hc_top, hc_bot = stl[2], stl[1]
        put(img, x, 38, hc_top)
        put(img, x, 39, hc_bot)
    put(img, 9, 38, stl[6])
    put(img, 22, 38, stl[4])
    # Flat lower rim bottom outline at y=40 sitting dead-flat in the stand slot
    hline(img, 6, 25, 40, stl[0])

    # 6. Wooden stand front cradle rail & short feet (y=40..45) gripping the flat lower rim
    # Side cradle cheeks overlapping barrel corners at x=6, 25
    put(img, 6, 39, dwd[3])
    put(img, 6, 40, dwd[3])
    put(img, 25, 39, dwd[2])
    put(img, 25, 40, dwd[1])

    # Front horizontal stand shelf lip (y=41) directly beneath barrel's flat lower rim
    put(img, 3, 41, dwd[0])
    hline(img, 4, 7, 41, dwd[5])
    hline(img, 8, 15, 41, dwd[4])
    hline(img, 16, 22, 41, dwd[3])
    hline(img, 23, 27, 41, dwd[2])
    put(img, 28, 41, dwd[0])

    # Front face of stand crossbar (y=42..43)
    for y in (42, 43):
        put(img, 3, y, dwd[0])
        hline(img, 4, 10, y, dwd[3] if y == 42 else dwd[2])
        hline(img, 11, 19, y, dwd[2])
        hline(img, 20, 27, y, dwd[1])
        put(img, 28, y, dwd[0])

    # Bottom cutout arch (y=44) and left/right stand feet (y=44..45)
    hline(img, 9, 22, 44, dwd[0])
    put(img, 3, 44, dwd[0])
    hline(img, 4, 8, 44, dwd[2])
    put(img, 9, 44, dwd[0])
    put(img, 22, 44, dwd[0])
    hline(img, 23, 27, 44, dwd[1])
    put(img, 28, 44, dwd[0])
    hline(img, 4, 8, 45, dwd[0])
    hline(img, 23, 27, 45, dwd[0])

    # 7. Long oak neck, heel block, headstock & three steel tuning pegs
    # Oak neck heel block bolting onto upper barrel rim (y=25..27, x=11..19)
    hline(img, 11, 19, 27, ced[0])
    for y in (25, 26):
        put(img, 11, y, ced[0])
        put(img, 12, y, ced[5])
        hline(img, 13, 16, y, ced[4])
        put(img, 17, y, ced[3])
        put(img, 18, y, ced[2])
        put(img, 19, y, ced[0])

    # Long oak neck shaft (y=9..24, x=11..19) with sunlit left bevel & shaded right 3D side
    for y in range(9, 25):
        put(img, 11, y, ced[0])
        put(img, 12, y, ced[6] if y <= 14 else ced[5])  # sunlit left oak edge
        put(img, 13, y, ced[3])
        put(img, 14, y, ced[3] if y % 4 != 0 else ced[4])  # oak fingerboard between strings 1 & 2
        put(img, 15, y, ced[3])
        put(img, 16, y, ced[2] if y % 5 != 0 else ced[3])  # oak fingerboard between strings 2 & 3
        put(img, 17, y, ced[2])
        put(img, 18, y, ced[1])  # right 3D depth face of neck
        put(img, 19, y, ced[0])

    # Bone nut at y=8
    put(img, 11, 8, ced[0])
    put(img, 12, 8, ced[5])
    hline(img, 13, 17, 8, crm[3])
    put(img, 18, 8, ced[2])
    put(img, 19, 8, ced[0])

    # Headstock / pegbox with 3/4 top plane (y=1..3) and recessed slot (y=4..7)
    hline(img, 12, 19, 1, ced[0])
    for y in (2, 3):
        put(img, 11, y, ced[0])
        hline(img, 12, 16, y, ced[6] if y == 2 else ced[5])
        hline(img, 17, 18, y, ced[5] if y == 2 else ced[4])
        put(img, 19, y, ced[3])
        put(img, 20, y, ced[0])

    for y in range(4, 8):
        put(img, 11, y, ced[0])
        put(img, 12, y, ced[5])
        hline(img, 13, 17, y, ced[1])  # dark recessed pegbox chamber
        put(img, 18, y, ced[4])
        put(img, 19, y, ced[2])
        put(img, 20, y, ced[0])

    # Three steel tuning pegs (two on left: y=4, y=6; one on right: y=5)
    for py in (4, 6):
        put(img, 8, py, stl[0])
        put(img, 9, py - 1, stl[0])
        put(img, 9, py, stl[6] if py == 4 else stl[5])
        put(img, 10, py, stl[4])
        put(img, 9, py + 1, stl[0])
    put(img, 21, 5, stl[3])
    put(img, 22, 4, stl[0])
    put(img, 22, 5, stl[4])
    put(img, 22, 6, stl[0])
    put(img, 23, 5, stl[0])

    # 8. Darkwood bridge (y=33..34) & tailpiece (y=36..38) on front of barrel
    # Bridge
    hline(img, 12, 18, 33, dwd[4])
    put(img, 12, 33, dwd[0])
    put(img, 18, 33, dwd[0])
    put(img, 12, 34, dwd[0])
    put(img, 13, 34, dwd[3])
    hline(img, 14, 16, 34, cha[2])  # arch gap under bridge center
    put(img, 17, 34, dwd[2])
    put(img, 18, 34, dwd[0])

    # Tailpiece anchored to lower hoop
    put(img, 12, 36, dwd[0])
    hline(img, 13, 17, 36, dwd[3])
    put(img, 18, 36, dwd[0])
    put(img, 13, 37, dwd[0])
    hline(img, 14, 16, 37, dwd[2])
    put(img, 17, 37, dwd[0])
    put(img, 14, 38, dwd[0])
    put(img, 15, 38, dwd[1])
    put(img, 16, 38, dwd[0])

    # 9. Three crisp cream strings (x=13, 15, 17) separated by 1px oak/stave columns
    # Subtle string shadows cast 1px right onto barrel soundboard (y=28..32)
    for y in range(28, 33):
        put(img, 14, y, cha[2])
        put(img, 16, y, cha[2])
        put(img, 18, y, cha[1])

    # Pegbox string windings
    vline(img, 13, 4, 7, crm[5])
    vline(img, 15, 6, 7, crm[5])
    vline(img, 17, 5, 7, crm[4])

    # Main playable string span down neck and barrel to tailpiece (y=8..36)
    for y in range(8, 37):
        if y == 36:
            put(img, 13, y, crm[4])
            put(img, 15, y, crm[3])
            put(img, 17, y, crm[3])
        else:
            put(img, 13, y, crm[6] if y <= 26 else crm[5])
            put(img, 15, y, crm[5] if y <= 30 else crm[4])
            put(img, 17, y, crm[5] if y <= 20 else crm[4])

    return img


def draw_squat_steamer_leg(img, cx):
    stw = P["straw"]
    wd = P["wood"]

    # Cylindrical squat 2-tier bamboo steamer: width 15 (cx-7..cx+7), y=14..27
    for dx in range(-7, 8):
        x = cx + dx
        cy_drop = 1 if abs(dx) <= 4 else 0
        y_bot = 26 + cy_drop

        if abs(dx) == 7:
            vline(img, x, 14, y_bot, stw[0])
            continue

        # Cylindrical left-to-right shading index for rim bands vs recessed basket walls
        if dx <= -5:
            rim_c, wall_c = stw[4], stw[3]
        elif dx <= -2:
            rim_c, wall_c = stw[5], stw[4]
        elif dx <= 1:
            rim_c, wall_c = stw[4], stw[3]
        elif dx <= 3:
            rim_c, wall_c = stw[3], stw[2]
        elif dx <= 5:
            rim_c, wall_c = stw[2], stw[1]
        else:
            rim_c, wall_c = stw[1], stw[1]

        for y in range(14, y_bot + 1):
            if y == y_bot:
                c = stw[0]
            elif y == 14:
                c = stw[1] if dx < 2 else stw[0]  # deep cast shadow directly under seat
            elif y == 15:
                c = stw[2] if dx <= -1 else stw[1]
            elif y in (16, 17):
                c = wall_c
            elif y in (18 + cy_drop, 19 + cy_drop):
                c = rim_c
            elif y == 20 + cy_drop:
                c = stw[1] if -4 <= dx <= -1 else stw[0]  # tier seam groove
            elif y in (21 + cy_drop, 22 + cy_drop, 23 + cy_drop):
                c = wall_c if (y + dx) % 3 != 0 else (stw[3] if dx <= -2 else stw[2])
            else:
                c = rim_c
            put(img, x, y, c)

    # Vertical dark bamboo/rattan binding stitches on upper and lower rim hoops
    for stitch_dx in (-4, 0, 4):
        drop = 1 if abs(stitch_dx) <= 4 else 0
        sc = wd[2] if stitch_dx < 0 else stw[0]
        put(img, cx + stitch_dx, 18 + drop, sc)
        put(img, cx + stitch_dx, 19 + drop, stw[0])
    for stitch_dx in (-3, 2):
        sc = wd[2] if stitch_dx < 0 else stw[0]
        put(img, cx + stitch_dx, 25, sc)
        put(img, cx + stitch_dx, 26, stw[0])


def draw_dumpling_steam_bench():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    flw = P["floorwood"]
    stw = P["straw"]
    ced = P["cedar"]
    wd = P["wood"]
    yel = P["yellow"]
    asp = P["asphalt"]

    # 1. Soft opaque contact shadows under left steamer, right steamer, and leaning lid
    # Left steamer shadow (cx=11)
    hline(img, 3, 19, 27, asp[1])
    hline(img, 5, 17, 27, asp[0])
    hline(img, 4, 18, 28, asp[1])
    hline(img, 6, 16, 28, asp[0])

    # Right steamer shadow (cx=36)
    hline(img, 28, 44, 27, asp[1])
    hline(img, 30, 42, 27, asp[0])
    hline(img, 29, 43, 28, asp[1])
    hline(img, 31, 41, 28, asp[0])

    # Forward contact shadow under the leaning steamer lid (cx=15)
    hline(img, 8, 23, 29, asp[1])
    hline(img, 10, 21, 29, asp[0])
    hline(img, 11, 20, 30, asp[1])
    hline(img, 13, 18, 30, asp[0])

    # 2. Two squat bamboo steamers supporting the bench seat
    draw_squat_steamer_leg(img, cx=11)
    draw_squat_steamer_leg(img, cx=36)

    # Cast shadow on front-left steamer behind the leaning lid
    for y in range(16, 27):
        for x in range(7, 19):
            r, g, b, a = img.getpixel((x, y))
            if a == 255 and (r, g, b, a) != stw[0]:
                put(img, x, y, stw[1] if x <= 9 else stw[0])

    # 3. Long slatted bench seat (x=2..45, y=3..14)
    # Outer dark ramp frame outline (chamfered 1px corners)
    hline(img, 3, 44, 3, flw[0])
    hline(img, 3, 44, 14, flw[0])
    vline(img, 2, 4, 13, flw[0])
    vline(img, 45, 4, 13, flw[0])
    put(img, 3, 13, flw[0])
    put(img, 44, 13, flw[0])

    # Left transverse end-batten (x=3..6, y=4..12)
    for y in range(4, 13):
        put(img, 3, y, flw[5] if y <= 9 else flw[4])
        put(img, 4, y, flw[4] if y <= 10 else flw[3])
        put(img, 5, y, flw[4] if y <= 8 else flw[3])
        put(img, 6, y, flw[1])  # join groove
    for py in (5, 8, 11):
        put(img, 4, py, flw[2])

    # Right transverse end-batten (x=41..44, y=4..12)
    for y in range(4, 13):
        put(img, 41, y, flw[1])  # join groove
        put(img, 42, y, flw[3] if y <= 9 else flw[2])
        put(img, 43, y, flw[3] if y <= 7 else flw[2])
        put(img, 44, y, flw[2] if y <= 8 else flw[1])
    for py in (5, 8, 11):
        put(img, 43, py, flw[1])

    # Three long horizontal slats across top plane (x=7..40, y=4..12)
    slat_rows = [
        (4, 5),   # Back slat
        (7, 8),   # Middle slat
        (10, 11), # Front slat
    ]
    for y_top, y_bot in slat_rows:
        for x in range(7, 41):
            if x <= 23:
                ct = flw[5]
                cb = flw[4]
            elif x <= 35:
                ct = flw[4]
                cb = flw[3]
            else:
                ct = flw[3]
                cb = flw[2]
            # Subtle wood grain streaks
            if (x * 7 + y_top * 3) % 13 == 0:
                cb = flw[3] if cb == flw[4] else flw[2]
            put(img, x, y_top, ct)
            put(img, x, y_bot, cb)

    # Slat gaps (y=6 and y=9): dark recess, with bamboo steamer top subtly glimpsed above legs
    for gy in (6, 9):
        for x in range(7, 41):
            if 9 <= x <= 16 or 31 <= x <= 38:
                put(img, x, gy, stw[1])
            else:
                put(img, x, gy, flw[0])

    # Front chamfer bevel of bench top (y=12, x=7..40)
    for x in range(7, 41):
        c = flw[5] if x <= 16 else (flw[4] if x <= 32 else flw[3])
        put(img, x, 12, c)

    # Front vertical apron thickness of bench seat (y=13, x=4..43)
    for x in range(4, 44):
        if x in (6, 41):
            c = flw[0]
        elif x <= 12:
            c = flw[3]
        elif x <= 30:
            c = flw[2]
        else:
            c = flw[1]
        put(img, x, 13, c)

    # 4. Steamer lid leaning against the front-left steamer leg (x=8..22, y=16..29)
    lcx, lcy = 15.0, 22.5
    rx_out, ry_out = 7.35, 6.85
    rx_in, ry_in = 5.15, 4.65

    lid_inside = set()
    for y in range(15, 31):
        for x in range(7, 24):
            if ((x - lcx) / rx_out) ** 2 + ((y - lcy) / ry_out) ** 2 <= 1.0:
                lid_inside.add((x, y))

    for x, y in sorted(lid_inside):
        # 4-connected topological boundary guarantees crisp 1px material outline
        is_outline = any(
            (nx, ny) not in lid_inside
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_outline:
            put(img, x, y, stw[0])
            continue

        dx, dy = x - lcx, y - lcy
        light_val = (-dx * 0.7 - dy * 0.7)  # positive toward top-left light
        in_woven_center = (dx / rx_in) ** 2 + (dy / ry_in) ** 2 <= 1.0

        if not in_woven_center:
            # Thick circular outer bamboo rim hoop of the lid
            if light_val > 3.2:
                c = stw[5]
            elif light_val > 0.5:
                c = stw[4]
            elif light_val > -2.5:
                c = stw[3]
            else:
                c = stw[2] if light_val > -4.8 else stw[1]
            put(img, x, y, c)
        else:
            # Sunken woven bamboo lattice dome interior
            inner_edge = (dx / (rx_in - 1.05)) ** 2 + (dy / (ry_in - 1.05)) ** 2 > 1.0
            if inner_edge and light_val > 0.5:
                # Recessed shadow lip inside top-left rim
                c = stw[1]
            elif inner_edge and light_val < -1.5:
                # Inner catchlight lip along lower-right rim
                c = stw[4]
            else:
                # Herringbone / woven bamboo strip pattern
                weave = (x + y) % 2
                cross = (x - y) % 3 == 0
                if light_val > 0.0:
                    c = stw[4] if weave == 0 else (yel[3] if cross else stw[3])
                else:
                    c = stw[3] if weave == 0 else (stw[2] if not cross else stw[1])
            put(img, x, y, c)

    # Rattan lashing stitches on the leaning lid's outer bamboo rim
    for rx, ry, rc in [
        (11, 17, wd[2]), (12, 17, stw[0]),
        (9, 23, wd[2]), (9, 24, stw[0]),
        (20, 19, wd[1]), (20, 20, stw[0]),
        (18, 27, stw[0]), (19, 27, stw[0]),
    ]:
        if (rx, ry) in lid_inside:
            put(img, rx, ry, rc)

    # Central woven bamboo / cedar bridge handle loop on the lid face (x=13..17, y=21..24)
    handle_pixels = [
        (14, 20, ced[0]), (15, 20, ced[0]),
        (13, 21, ced[0]), (14, 21, ced[6]), (15, 21, ced[5]), (16, 21, ced[0]),
        (13, 22, ced[0]), (14, 22, ced[5]), (15, 22, ced[1]), (16, 22, ced[4]), (17, 22, stw[0]),
        (14, 23, ced[0]), (15, 23, ced[3]), (16, 23, ced[2]), (17, 23, stw[0]),
        (15, 24, stw[0]), (16, 24, stw[0]),
    ]
    for hx, hy, hc in handle_pixels:
        put(img, hx, hy, hc)

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    random.seed(2026)
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-rhubarb-crumble-pan", (32, 16), draw_rhubarb_crumble_pan()),
        ("fa-barrel-stave-bass", (32, 48), draw_barrel_stave_bass()),
        ("fa-dumpling-steam-bench", (48, 32), draw_dumpling_steam_bench()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()