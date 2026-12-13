import math
import os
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


def build_palette():
    pal = {}
    allowed_rgb = set()
    for name, shades in PALETTE_HEX.items():
        ramp = []
        for hx in shades:
            r = int(hx[1:3], 16)
            g = int(hx[3:5], 16)
            b = int(hx[5:7], 16)
            ramp.append((r, g, b, 255))
            allowed_rgb.add((r, g, b))
        pal[name] = ramp
    return pal, allowed_rgb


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


def fill_rect(img, x1, y1, x2, y2, color):
    for y in range(y1, y2 + 1):
        hline(img, x1, x2, y, color)


def draw_midnight_envelope_lamp(pal):
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    blue = pal["blue"]
    navy = pal["navy"]
    tile = pal["tile"]
    yellow = pal["yellow"]
    orange = pal["orange"]
    cream = pal["cream"]
    ink = pal["ink"]
    asphalt = pal["asphalt"]

    # 1. Soft opaque contact shadow beneath brass foot
    hline(img, 8, 22, 28, ink[0])
    hline(img, 6, 24, 29, asphalt[0])
    hline(img, 8, 22, 29, ink[0])
    hline(img, 8, 22, 30, asphalt[0])
    hline(img, 11, 19, 30, ink[0])

    # 2. Brass foot in 3/4 top-down (visible top oval plane + front rim + stem cradle)
    hline(img, 10, 20, 25, yellow[0])
    hline(img, 8, 22, 26, yellow[0])
    hline(img, 10, 14, 26, yellow[4])
    hline(img, 15, 18, 26, yellow[3])
    hline(img, 19, 20, 26, yellow[2])

    px(img, 8, 27, yellow[0])
    hline(img, 9, 10, 27, yellow[4])
    hline(img, 11, 13, 27, yellow[5])
    hline(img, 14, 17, 27, yellow[4])
    hline(img, 18, 20, 27, yellow[3])
    px(img, 21, 27, yellow[2])
    px(img, 22, 27, yellow[0])

    # Front thickness edge of footplate
    px(img, 8, 28, yellow[0])
    px(img, 9, 28, yellow[2])
    hline(img, 10, 13, 28, yellow[3])
    hline(img, 14, 17, 28, yellow[2])
    hline(img, 18, 20, 28, yellow[1])
    px(img, 21, 28, orange[1])
    px(img, 22, 28, yellow[0])
    hline(img, 9, 21, 29, yellow[0])

    # Brass stem & envelope cradle bracket (y=24..26)
    for y_stem, hi, mid in [(26, yellow[4], yellow[3]), (25, yellow[5], yellow[4])]:
        px(img, 12, y_stem, yellow[0])
        px(img, 13, y_stem, hi)
        hline(img, 14, 15, y_stem, mid)
        hline(img, 16, 17, y_stem, yellow[2])
        px(img, 18, y_stem, yellow[0])

    px(img, 10, 24, yellow[0])
    hline(img, 11, 13, 24, yellow[4])
    hline(img, 14, 16, 24, yellow[3])
    hline(img, 17, 19, 24, yellow[1])
    px(img, 20, 24, yellow[0])

    # 3. Stiff blue envelope: raised triangular flap with thick 3/4 top-down bevel (y=1..11)
    flap_half = {
        1: 0,
        2: 1,
        3: 2,
        4: 3,
        5: 4,
        6: 6,
        7: 7,
        8: 8,
        9: 9,
        10: 10,
        11: 11,
    }
    for y in range(1, 12):
        h = flap_half[y]
        xl, xr = 15 - h, 15 + h
        if h == 0:
            px(img, 15, y, blue[0])
        elif h == 1:
            px(img, xl, y, blue[0])
            px(img, 15, y, blue[5])
            px(img, xr, y, navy[0])
        elif h == 2:
            px(img, xl, y, blue[0])
            px(img, xl + 1, y, blue[5])
            px(img, 15, y, blue[4])
            px(img, xr - 1, y, blue[3])
            px(img, xr, y, navy[0])
        else:
            px(img, xl, y, blue[0])
            px(img, xr, y, navy[0])
            px(img, xl + 1, y, blue[5])
            px(img, xl + 2, y, blue[4])
            px(img, xr - 1, y, blue[2])
            px(img, xr - 2, y, blue[3])
            if xl + 3 <= xr - 3:
                for x in range(xl + 3, xr - 2):
                    dist = math.hypot(x - 15, y - 9)
                    if dist < 4.2:
                        c = tile[4]
                    elif dist < 6.0:
                        c = blue[3]
                    elif dist < 7.8:
                        c = navy[3]
                    else:
                        c = navy[2]
                    px(img, x, y, c)

    # 4. Open top pocket mouth (3/4 top-down interior plane + thick side walls, y=11..14)
    for y in range(11, 15):
        px(img, 4, y, blue[0])
        px(img, 5, y, blue[5])
        px(img, 6, y, blue[4])
        px(img, 24, y, blue[2])
        px(img, 25, y, blue[3])
        px(img, 26, y, navy[0])
        for x in range(7, 24):
            dist = abs(x - 15)
            if y == 11:
                c = navy[1] if dist > 5 else navy[2]
            else:
                if dist <= 3:
                    c = blue[3]
                elif dist <= 6:
                    c = navy[2]
                else:
                    c = navy[1] if x < 15 else navy[0]
            px(img, x, y, c)

    hline(img, 7, 23, 11, navy[1])

    # 5. Gold star-shaped light framed inside the raised flap above the front pocket (y=6..13)
    star_pixels = {}
    star_pixels[(15, 6)] = yellow[5]
    star_pixels[(14, 7)] = yellow[4]
    star_pixels[(15, 7)] = cream[6]
    star_pixels[(16, 7)] = yellow[4]
    for x, c in [
        (11, yellow[4]),
        (12, yellow[5]),
        (13, yellow[5]),
        (14, cream[6]),
        (15, cream[6]),
        (16, cream[6]),
        (17, yellow[5]),
        (18, yellow[4]),
        (19, yellow[3]),
    ]:
        star_pixels[(x, 8)] = c
    for x, c in [
        (12, yellow[4]),
        (13, yellow[5]),
        (14, cream[6]),
        (15, cream[6]),
        (16, yellow[5]),
        (17, yellow[4]),
        (18, yellow[3]),
    ]:
        star_pixels[(x, 9)] = c
    for x, c in [
        (13, yellow[4]),
        (14, yellow[5]),
        (15, yellow[5]),
        (16, yellow[4]),
        (17, yellow[3]),
    ]:
        star_pixels[(x, 10)] = c
    for x, c in [
        (12, yellow[4]),
        (13, yellow[5]),
        (14, yellow[3]),
        (16, yellow[4]),
        (17, yellow[4]),
        (18, orange[3]),
    ]:
        star_pixels[(x, 11)] = c
    for x, c in [(12, yellow[4]), (13, yellow[3]), (17, yellow[3]), (18, orange[3])]:
        star_pixels[(x, 12)] = c
    star_pixels[(11, 13)] = yellow[4]
    star_pixels[(19, 13)] = orange[3]

    for (sx, sy) in list(star_pixels.keys()):
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nx, ny = sx + dx, sy + dy
            if (nx, ny) not in star_pixels:
                px(img, nx, ny, yellow[0])

    px(img, 15, 12, yellow[2])
    px(img, 15, 13, yellow[3])
    px(img, 15, 14, yellow[2])
    px(img, 14, 13, yellow[0])
    px(img, 16, 13, yellow[0])

    for (sx, sy), c in star_pixels.items():
        px(img, sx, sy, c)

    # 6. Folded front pocket of the stiff blue envelope (y=13..23)
    for y in range(15, 23):
        px(img, 4, y, blue[0])
        px(img, 5, y, blue[4])
        for x in range(6, 25):
            if x < 12:
                px(img, x, y, blue[3])
            elif x < 19:
                px(img, x, y, blue[2])
            else:
                px(img, x, y, blue[1])
        px(img, 25, y, navy[1])
        px(img, 26, y, navy[0])

    hline(img, 5, 10, 13, blue[0])
    hline(img, 20, 25, 13, navy[0])
    hline(img, 5, 10, 14, blue[5])
    px(img, 10, 14, tile[6])
    hline(img, 20, 24, 14, blue[3])
    px(img, 25, 14, blue[2])

    hline(img, 11, 19, 14, blue[0])
    hline(img, 11, 16, 15, tile[6])
    hline(img, 17, 19, 15, blue[4])

    for i in range(6):
        lx, ly = 6 + i, 15 + i
        px(img, lx, ly, blue[1])
        px(img, lx, ly + 1, blue[4])
        rx, ry = 24 - i, 15 + i
        px(img, rx, ry, navy[0])
        px(img, rx, ry + 1, blue[2])

    for y in range(19, 23):
        span = 3 + (y - 19) * 2
        xl, xr = 15 - span, 15 + span
        for x in range(xl, xr + 1):
            if y == 19:
                px(img, x, 18, blue[0])
                px(img, x, y, blue[5] if x <= 16 else blue[4])
            elif x == xl or x == xl + 1:
                px(img, x, y - 1, blue[1])
                px(img, x, y, blue[4])
            elif x == xr or x == xr - 1:
                px(img, x, y - 1, navy[0])
                px(img, x, y, blue[2])
            else:
                if x < 14:
                    px(img, x, y, blue[3])
                elif x < 19:
                    px(img, x, y, blue[2])
                else:
                    px(img, x, y, blue[1])

    hline(img, 5, 25, 23, navy[0])
    px(img, 5, 23, blue[0])
    px(img, 14, 23, yellow[0])
    px(img, 15, 23, yellow[4])
    px(img, 16, 23, yellow[0])

    return img


def draw_moon_slice_wardrobe(pal):
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    navy = pal["navy"]
    blue = pal["blue"]
    steel = pal["steel"]
    coolwhite = pal["coolwhite"]
    white = pal["white"]
    ink = pal["ink"]
    asphalt = pal["asphalt"]

    # 1. Opaque contact shadow on floor (y=45..47)
    hline(img, 7, 25, 45, ink[0])
    hline(img, 5, 26, 46, asphalt[0])
    hline(img, 8, 23, 46, ink[0])
    hline(img, 9, 21, 47, asphalt[0])

    # 2. Narrow midnight-blue wardrobe (x=11..25, y=10..42)
    fill_rect(img, 22, 40, 24, 42, navy[1])
    vline(img, 21, 40, 42, navy[0])
    vline(img, 25, 40, 42, navy[0])
    hline(img, 22, 24, 43, navy[0])

    # Visible 3/4 flat top plane of narrow wardrobe (y=10..18)
    hline(img, 11, 25, 10, navy[0])
    for y in range(11, 17):
        px(img, 11, y, navy[0])
        px(img, 25, y, navy[0])
        if y == 11:
            hline(img, 12, 19, y, blue[4])
            hline(img, 20, 24, y, blue[3])
        elif y == 16:
            hline(img, 12, 19, y, blue[5])
            hline(img, 20, 24, y, blue[4])
        else:
            px(img, 12, y, blue[4])
            px(img, 24, y, navy[3])
            for x in range(13, 24):
                if y == 12 or x == 13:
                    px(img, x, y, navy[3])
                elif x + y < 31:
                    px(img, x, y, blue[3])
                else:
                    px(img, x, y, navy[4])

    px(img, 10, 17, navy[0])
    hline(img, 11, 16, 17, blue[4])
    hline(img, 17, 21, 17, navy[4])
    hline(img, 22, 25, 17, navy[2])
    px(img, 26, 17, navy[0])
    hline(img, 10, 26, 18, navy[0])

    # Tall narrow double-door front face (y=19..33, x=11..25)
    for y in range(19, 34):
        px(img, 11, y, navy[0])
        px(img, 12, y, blue[3] if y > 19 else navy[1])
        px(img, 18, y, navy[0])
        px(img, 24, y, navy[1])
        px(img, 25, y, navy[0])

    hline(img, 12, 17, 19, navy[1])
    hline(img, 19, 24, 19, navy[1])

    for y in range(20, 33):
        for x in range(13, 18):
            if y == 20 or x == 13:
                c = navy[1]
            elif y == 32 or x == 17:
                c = navy[3]
            else:
                c = blue[2] if (x + y) < 39 else navy[2]
            px(img, x, y, c)
        for x in range(19, 24):
            if y == 20 or x == 19:
                c = navy[1]
            elif y == 32 or x == 23:
                c = navy[2]
            else:
                c = navy[2] if (x + y) < 44 else navy[1]
            px(img, x, y, c)

    vline(img, 14, 22, 30, blue[3])
    vline(img, 21, 22, 30, navy[3])
    px(img, 16, 26, coolwhite[5])
    px(img, 16, 27, steel[2])
    px(img, 20, 26, coolwhite[4])
    px(img, 20, 27, steel[2])

    hline(img, 12, 18, 33, blue[3])
    hline(img, 19, 24, 33, navy[3])
    hline(img, 11, 25, 34, navy[0])

    # Lower drawer (y=35..39, x=11..25)
    for y in range(35, 39):
        px(img, 11, y, navy[0])
        px(img, 25, y, navy[0])
        if y == 35:
            hline(img, 12, 19, y, blue[3])
            hline(img, 20, 24, y, navy[3])
        elif y == 38:
            hline(img, 12, 17, y, navy[2])
            hline(img, 18, 24, y, navy[1])
        else:
            px(img, 12, y, blue[3])
            hline(img, 13, 19, y, navy[2])
            hline(img, 20, 24, y, navy[1])

    hline(img, 16, 20, 36, coolwhite[4])
    px(img, 17, 36, white[6])
    px(img, 16, 37, steel[2])
    hline(img, 17, 19, 37, navy[0])
    px(img, 20, 37, steel[2])
    hline(img, 11, 25, 39, navy[0])

    fill_rect(img, 13, 7, 14, 9, steel[3])
    vline(img, 12, 7, 9, steel[0])
    vline(img, 15, 7, 9, steel[0])

    # 3. Standing silver crescent curving around wardrobe with projecting pointed tips
    c_top = set()
    for y in range(1, 45):
        for x in range(2, 30):
            do = ((x - 17.6) / 15.1) ** 2 + ((y - 22.5) / 21.3) ** 2
            di = ((x - 21.6) / 11.7) ** 2 + ((y - 22.5) / 16.6) ** 2
            if do <= 1.0 and di >= 1.0:
                if 9 <= y <= 36 and x > 11:
                    continue
                c_top.add((x, y))

    for pt in [(26, 5), (27, 5), (26, 6), (27, 6), (28, 6), (28, 7), (29, 7)]:
        c_top.add(pt)
    for rem in [(27, 8), (28, 8), (29, 8), (26, 8)]:
        c_top.discard(rem)

    for pt in [(25, 40), (26, 39), (27, 39), (26, 40), (27, 40), (28, 39), (28, 38), (29, 38)]:
        c_top.add(pt)

    c_ext = set()
    for (x, y) in c_top:
        c_ext.add((x, y + 1))
        c_ext.add((x, y + 2))
    c_all = c_top | c_ext

    for y in range(44, 47):
        for x in range(11, 21):
            c_all.add((x, y))

    wardrobe_keep = set()
    for y in range(10, 40):
        for x in range(11, 26):
            wardrobe_keep.add((x, y))

    c_final = c_all - wardrobe_keep

    for (x, y) in sorted(c_final):
        is_edge = False
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nx, ny = x + dx, y + dy
            if (nx, ny) not in c_final and (nx, ny) not in wardrobe_keep:
                is_edge = True
                break
        touches_wardrobe = any(
            (x + dx, y + dy) in wardrobe_keep for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]
        )

        if is_edge:
            px(img, x, y, steel[0])
        elif touches_wardrobe and x >= 10 and 10 <= y <= 39:
            px(img, x, y, steel[0])
        elif y >= 45 and 11 <= x <= 20:
            px(img, x, y, steel[3] if x < 16 else steel[2])
        elif (x, y) in c_top:
            if y <= 9:
                if y <= 3 and x <= 19:
                    px(img, x, y, white[6])
                elif x < 21:
                    px(img, x, y, coolwhite[5])
                elif x < 26:
                    px(img, x, y, coolwhite[4])
                else:
                    px(img, x, y, coolwhite[3])
            elif y >= 37:
                if x < 14:
                    px(img, x, y, coolwhite[4])
                elif x < 23 and y <= 41:
                    px(img, x, y, steel[4])
                elif x >= 25:
                    px(img, x, y, coolwhite[4])
                else:
                    px(img, x, y, coolwhite[3])
            else:
                if x <= 4:
                    px(img, x, y, coolwhite[5])
                elif x == 5:
                    px(img, x, y, white[6] if 13 <= y <= 28 else coolwhite[5])
                elif x <= 7:
                    px(img, x, y, coolwhite[3])
                elif x == 8:
                    px(img, x, y, steel[4])
                else:
                    px(img, x, y, steel[3])
        else:
            if x < 16:
                px(img, x, y, steel[3])
            elif x < 24:
                px(img, x, y, steel[2])
            else:
                px(img, x, y, steel[1])

    px(img, 28, 7, coolwhite[5])
    px(img, 27, 6, coolwhite[5])
    px(img, 29, 7, steel[0])
    px(img, 28, 39, coolwhite[4])
    px(img, 27, 40, coolwhite[3])
    px(img, 29, 38, steel[0])

    for cy in (21, 31):
        px(img, 10, cy, coolwhite[4])
        px(img, 11, cy, coolwhite[5])
        px(img, 12, cy, steel[3])
        px(img, 12, cy + 1, steel[0])
        px(img, 11, cy - 1, steel[0])
        px(img, 11, cy + 1, steel[0])

    return img


def draw_wizards_scarf_rocker(pal):
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    maple = pal["maple"]
    yellow = pal["yellow"]
    cream = pal["cream"]
    ink = pal["ink"]
    asphalt = pal["asphalt"]

    # 1. Opaque contact shadow beneath the two curved rocker runners (y=29..30)
    hline(img, 5, 14, 29, ink[0])
    hline(img, 17, 26, 29, ink[0])
    hline(img, 13, 18, 29, asphalt[0])
    hline(img, 6, 13, 30, asphalt[0])
    hline(img, 18, 25, 30, asphalt[0])

    # 2. Shadowed under-seat cavity behind the two curled fringed ends (y=24..26)
    fill_rect(img, 8, 24, 23, 25, ink[0])
    hline(img, 9, 13, 26, ink[1])
    hline(img, 18, 23, 26, ink[1])

    # 3. Two curled scarf rocker runners & bright cream-gold fringes curled under the seat (y=24..28)
    hline(img, 6, 13, 28, maple[0])
    px(img, 5, 27, maple[0])
    hline(img, 6, 8, 27, yellow[3])
    hline(img, 9, 12, 27, maple[2])
    px(img, 13, 27, maple[0])

    px(img, 5, 26, maple[0])
    px(img, 6, 26, yellow[4])
    hline(img, 7, 8, 26, maple[3])
    px(img, 12, 26, yellow[2])
    px(img, 13, 26, maple[0])

    px(img, 5, 25, maple[0])
    px(img, 6, 25, maple[4])
    px(img, 7, 25, yellow[4])
    px(img, 6, 24, maple[0])
    px(img, 7, 24, yellow[4])

    px(img, 8, 24, cream[6])
    px(img, 9, 24, cream[5])
    px(img, 10, 24, cream[0])
    px(img, 8, 25, cream[0])
    px(img, 9, 25, cream[6])
    px(img, 10, 25, cream[5])
    px(img, 11, 25, cream[4])
    px(img, 12, 25, cream[0])
    px(img, 9, 26, cream[5])
    px(img, 10, 26, cream[4])
    px(img, 11, 26, cream[0])

    hline(img, 18, 25, 28, maple[0])
    px(img, 17, 27, maple[0])
    hline(img, 18, 19, 27, yellow[3])
    hline(img, 20, 23, 27, maple[2])
    px(img, 24, 27, maple[1])
    px(img, 25, 27, maple[0])

    px(img, 17, 26, cream[0])
    px(img, 21, 26, maple[3])
    hline(img, 22, 24, 26, yellow[2])
    px(img, 25, 26, yellow[0])

    px(img, 20, 25, yellow[4])
    px(img, 21, 25, maple[3])
    hline(img, 23, 24, 25, maple[2])
    px(img, 25, 25, maple[0])
    hline(img, 23, 24, 24, maple[1])
    px(img, 25, 24, maple[0])

    px(img, 17, 24, cream[0])
    px(img, 18, 24, cream[5])
    px(img, 19, 24, cream[6])
    px(img, 20, 24, yellow[4])
    px(img, 16, 25, cream[0])
    px(img, 17, 25, cream[4])
    px(img, 18, 25, cream[5])
    px(img, 19, 25, cream[6])
    px(img, 18, 26, cream[4])
    px(img, 19, 26, cream[5])
    px(img, 20, 26, yellow[3])

    # 4. Rolled headrest bolster at top of S-shaped scarf (y=2..8)
    hline(img, 6, 22, 2, maple[0])

    px(img, 5, 3, maple[0])
    hline(img, 6, 7, 3, yellow[4])
    hline(img, 8, 16, 3, maple[5])
    hline(img, 17, 21, 3, maple[4])
    px(img, 22, 3, yellow[3])
    px(img, 23, 3, maple[0])

    px(img, 4, 4, maple[0])
    px(img, 5, 4, yellow[5])
    px(img, 6, 4, maple[0])
    px(img, 7, 4, yellow[5])
    hline(img, 8, 16, 4, maple[5])
    hline(img, 17, 21, 4, maple[4])
    px(img, 22, 4, yellow[3])
    px(img, 23, 4, maple[0])

    px(img, 4, 5, maple[0])
    px(img, 5, 5, maple[4])
    px(img, 6, 5, yellow[4])
    px(img, 7, 5, maple[0])
    hline(img, 8, 17, 5, yellow[5])
    hline(img, 18, 21, 5, yellow[4])
    px(img, 22, 5, yellow[3])
    px(img, 23, 5, yellow[0])

    px(img, 4, 6, maple[0])
    px(img, 5, 6, maple[3])
    hline(img, 6, 7, 6, maple[0])
    hline(img, 8, 16, 6, yellow[4])
    hline(img, 17, 21, 6, yellow[3])
    px(img, 22, 6, yellow[2])
    px(img, 23, 6, yellow[0])

    px(img, 5, 7, maple[0])
    hline(img, 6, 7, 7, yellow[3])
    hline(img, 8, 16, 7, maple[2])
    hline(img, 17, 21, 7, maple[1])
    px(img, 22, 7, yellow[2])
    px(img, 23, 7, maple[0])

    px(img, 6, 8, maple[0])
    px(img, 7, 8, yellow[3])
    hline(img, 8, 22, 8, maple[0])
    px(img, 23, 8, maple[0])

    # 5. Curved backrest of the S-shaped scarf (y=9..14)
    px(img, 6, 9, maple[0])
    hline(img, 7, 8, 9, yellow[3])
    hline(img, 9, 16, 9, maple[2])
    hline(img, 17, 21, 9, maple[1])
    px(img, 22, 9, yellow[2])
    px(img, 23, 9, maple[0])

    px(img, 6, 10, maple[0])
    hline(img, 7, 8, 10, yellow[4])
    hline(img, 9, 16, 10, maple[3])
    hline(img, 17, 21, 10, maple[2])
    px(img, 22, 10, yellow[2])
    px(img, 23, 10, maple[0])

    px(img, 6, 11, yellow[0])
    hline(img, 7, 8, 11, yellow[5])
    hline(img, 9, 17, 11, yellow[4])
    hline(img, 18, 22, 11, yellow[3])
    px(img, 23, 11, yellow[2])
    px(img, 24, 11, yellow[0])

    px(img, 7, 12, yellow[0])
    hline(img, 8, 9, 12, yellow[4])
    hline(img, 10, 17, 12, yellow[3])
    hline(img, 18, 23, 12, yellow[2])
    px(img, 24, 12, yellow[0])

    px(img, 7, 13, maple[0])
    hline(img, 8, 9, 13, yellow[4])
    hline(img, 10, 17, 13, maple[3])
    hline(img, 18, 22, 13, maple[2])
    px(img, 23, 13, yellow[2])
    px(img, 24, 13, maple[0])

    px(img, 7, 14, maple[0])
    hline(img, 8, 9, 14, yellow[4])
    hline(img, 10, 17, 14, maple[2])
    hline(img, 18, 23, 14, maple[1])
    px(img, 24, 14, yellow[2])
    px(img, 25, 14, maple[0])

    # 6. Broad 3/4 top-down seat plane (y=15..20) + knit rib highlights
    px(img, 8, 15, yellow[0])
    hline(img, 9, 10, 15, yellow[5])
    hline(img, 11, 18, 15, yellow[4])
    hline(img, 19, 24, 15, yellow[3])
    px(img, 25, 15, yellow[0])

    px(img, 8, 16, yellow[0])
    hline(img, 9, 18, 16, yellow[5])
    hline(img, 19, 23, 16, yellow[4])
    px(img, 24, 16, yellow[3])
    px(img, 25, 16, yellow[0])

    px(img, 8, 17, maple[0])
    hline(img, 9, 10, 17, yellow[5])
    for x in range(11, 25):
        if x < 19:
            c = maple[5] if x % 2 == 1 else maple[4]
        else:
            c = maple[4] if x % 2 == 1 else maple[3]
        px(img, x, 17, c)
    px(img, 25, 17, yellow[3])
    px(img, 26, 17, maple[0])

    px(img, 8, 18, maple[0])
    hline(img, 9, 10, 18, yellow[5])
    hline(img, 11, 18, 18, maple[5])
    hline(img, 19, 24, 18, maple[4])
    px(img, 25, 18, yellow[3])
    px(img, 26, 18, maple[0])

    px(img, 9, 19, yellow[0])
    hline(img, 10, 19, 19, yellow[5])
    hline(img, 20, 24, 19, yellow[4])
    px(img, 25, 19, yellow[3])
    px(img, 26, 19, yellow[0])

    px(img, 9, 20, yellow[0])
    hline(img, 10, 11, 20, yellow[5])
    hline(img, 12, 19, 20, yellow[4])
    hline(img, 20, 24, 20, yellow[3])
    px(img, 25, 20, yellow[2])
    px(img, 26, 20, yellow[0])

    # 7. Plump front knee-roll curving downward & back into the two curled rocker ends (y=21..23)
    px(img, 9, 21, maple[0])
    hline(img, 10, 11, 21, yellow[4])
    hline(img, 12, 19, 21, maple[4])
    hline(img, 20, 24, 21, maple[3])
    px(img, 25, 21, yellow[2])
    px(img, 26, 21, maple[0])

    px(img, 8, 22, maple[0])
    hline(img, 9, 10, 22, yellow[3])
    hline(img, 11, 18, 22, maple[2])
    hline(img, 19, 24, 22, maple[1])
    px(img, 25, 22, yellow[1])
    px(img, 26, 22, maple[0])

    px(img, 7, 23, yellow[0])
    hline(img, 8, 9, 23, yellow[3])
    hline(img, 10, 12, 23, maple[2])
    hline(img, 13, 19, 23, maple[0])
    hline(img, 20, 23, 23, maple[1])
    px(img, 24, 23, yellow[2])
    px(img, 25, 23, maple[0])

    return img


def validate_sprite(img, expected_size, allowed_rgb, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in allowed_rgb:
                    raise ValueError(
                        f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite contains no opaque pixels")


def main():
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")
    random.seed(42)
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    pal, allowed_rgb = build_palette()

    sprites = [
        ("fa-midnight-envelope-lamp", (32, 32), draw_midnight_envelope_lamp(pal)),
        ("fa-moon-slice-wardrobe", (32, 48), draw_moon_slice_wardrobe(pal)),
        ("fa-wizards-scarf-rocker", (32, 32), draw_wizards_scarf_rocker(pal)),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, allowed_rgb, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()