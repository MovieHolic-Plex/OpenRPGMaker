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


def build_palette():
    pal = {}
    valid_rgbs = set()
    for name, shades in PALETTE_HEX.items():
        rgba_list = []
        for hx in shades:
            h = hx.lstrip("#")
            r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
            rgba_list.append((r, g, b, 255))
            valid_rgbs.add((r, g, b))
        pal[name] = rgba_list
    return pal, valid_rgbs


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        px(img, x, y, color)


def fill_mask_with_outline(img, mask, shade_fn, outline_color):
    for (x, y) in mask:
        if (
            (x - 1, y) not in mask
            or (x + 1, y) not in mask
            or (x, y - 1) not in mask
            or (x, y + 1) not in mask
        ):
            px(img, x, y, outline_color)
        else:
            px(img, x, y, shade_fn(x, y))


def spans_to_mask(spans):
    mask = set()
    for y, (x1, x2) in spans.items():
        for x in range(x1, x2 + 1):
            mask.add((x, y))
    return mask


def draw_lunch_pannier(P):
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    straw = P["straw"]
    steel = P["steel"]
    loaf = P["floorwood"]
    cream = P["cream"]
    strap = P["wood"]
    ink = P["ink"]

    # Soft opaque ground contact shadow under the iron shoe
    hline(img, 5, 26, 29, ink[0])
    px(img, 4, 29, ink[1])
    px(img, 27, 29, ink[1])
    hline(img, 10, 21, 28, ink[0])
    hline(img, 11, 20, 29, ink[1])

    # Upright hinged square wicker lid at the back (y=2..10, x=6..25)
    hline(img, 7, 24, 2, straw[0])
    vline(img, 6, 3, 10, straw[0])
    vline(img, 25, 3, 10, straw[0])

    # Top thickness plane of upright lid catching top-left light
    hline(img, 7, 15, 3, straw[5])
    hline(img, 16, 21, 3, straw[4])
    hline(img, 22, 24, 3, straw[3])

    # Lid inner braided rim frame
    vline(img, 7, 4, 7, straw[4])
    vline(img, 7, 8, 9, straw[3])
    vline(img, 24, 4, 7, straw[2])
    vline(img, 24, 8, 9, straw[1])
    hline(img, 8, 15, 4, straw[2])
    hline(img, 16, 23, 4, straw[1])

    # Woven wicker underside of upright lid + wedge shadow behind round loaf
    for y in range(5, 10):
        for x in range(8, 24):
            even = ((x + y) % 2 == 0)
            if x < 16:
                c = straw[3] if even else straw[2]
            else:
                c = straw[2] if even else straw[1]
            # Contact/cast shadow from big round loaf wedging the lid upright
            if 9 <= x <= 22 and y >= 6:
                c = straw[1] if even else straw[0]
            px(img, x, y, c)

    # Iron corner clasps on upper corners of wicker lid ("iron-bound")
    for cx, cy in [(6, 3), (6, 4), (7, 2), (8, 2), (8, 4)]:
        px(img, cx, cy, steel[0])
    px(img, 7, 3, steel[5])
    px(img, 8, 3, steel[3])
    px(img, 7, 4, steel[3])

    for cx, cy in [(23, 2), (24, 2), (25, 3), (25, 4), (23, 4)]:
        px(img, cx, cy, steel[0])
    px(img, 24, 3, steel[4])
    px(img, 23, 3, steel[2])
    px(img, 24, 4, steel[2])

    # Iron hinges joining lid to back rim of pannier
    draw.rectangle([8, 9, 9, 10], fill=steel[3], outline=steel[0])
    px(img, 8, 9, steel[4])
    px(img, 9, 10, steel[1])
    draw.rectangle([22, 9, 23, 10], fill=steel[2], outline=steel[0])
    px(img, 22, 9, steel[3])
    px(img, 23, 10, steel[1])

    # Open 3/4 top plane of the square wicker pannier (y=10..15, x=4..27)
    hline(img, 6, 25, 10, straw[0])
    draw.rectangle([6, 11, 25, 14], fill=strap[0])

    # Receding left and right braided side rims
    for y in (10, 11):
        px(img, 5, y, straw[0])
        px(img, 6, y, straw[5])
        px(img, 7, y, straw[3])
        px(img, 24, y, straw[2])
        px(img, 25, y, straw[3])
        px(img, 26, y, straw[0])
    for y in (12, 13, 14):
        px(img, 4, y, straw[0])
        px(img, 5, y, straw[5])
        px(img, 6, y, straw[4])
        px(img, 7, y, straw[1])
        px(img, 24, y, straw[1])
        px(img, 25, y, straw[3])
        px(img, 26, y, straw[2])
        px(img, 27, y, straw[0])

    # Folded cream lunch cloth tucked beside the loaf on the left inside top plane
    px(img, 7, 11, cream[0])
    px(img, 8, 11, cream[1])
    px(img, 7, 12, cream[5])
    px(img, 8, 12, cream[5])
    px(img, 9, 12, cream[3])
    px(img, 7, 13, cream[4])
    px(img, 8, 13, cream[4])
    px(img, 9, 13, cream[2])
    px(img, 7, 14, cream[2])
    px(img, 8, 14, cream[3])

    # Visible shaded interior wicker wall on right side of open top
    px(img, 23, 12, straw[1])
    px(img, 23, 13, straw[0])
    px(img, 22, 13, straw[1])

    # Big round loaf wedging the hinged lid upright (x=9..22, y=6..14)
    loaf_spans = {
        6: (13, 18),
        7: (11, 20),
        8: (10, 21),
        9: (9, 22),
        10: (9, 22),
        11: (9, 22),
        12: (9, 22),
        13: (9, 22),
        14: (10, 21),
    }
    loaf_mask = spans_to_mask(loaf_spans)

    def loaf_shade(x, y):
        d = math.hypot((x - 13.2), (y - 8.3) * 1.25)
        if d < 2.2:
            return loaf[5]
        if d < 4.3:
            return loaf[4]
        if d < 6.4:
            return loaf[3]
        if d < 8.4:
            return loaf[2]
        return loaf[1]

    fill_mask_with_outline(img, loaf_mask, loaf_shade, loaf[0])

    # Artisanal baker score slashes across the crusty golden dome
    for sx, sy, col in [
        (12, 9, cream[5]),
        (13, 9, cream[5]),
        (14, 10, cream[4]),
        (15, 10, cream[4]),
        (15, 7, cream[4]),
        (16, 8, cream[4]),
        (17, 8, cream[3]),
        (18, 9, cream[3]),
    ]:
        px(img, sx, sy, col)
    for sx, sy in [(12, 10), (13, 10), (14, 11), (15, 8), (16, 9), (17, 9)]:
        px(img, sx, sy, loaf[2])

    # Front braided wicker rim overlapping in front of loaf (y=14..16, x=4..27)
    hline(img, 5, 26, 14, straw[0])
    px(img, 4, 15, straw[0])
    px(img, 27, 15, straw[0])
    px(img, 4, 16, straw[0])
    px(img, 27, 16, straw[0])
    for x in range(5, 27):
        twist = ((x // 2) % 2 == 0)
        if x < 19:
            px(img, x, 15, straw[5] if twist else straw[4])
            px(img, x, 16, straw[3] if twist else straw[2])
        else:
            px(img, x, 15, straw[4] if twist else straw[3])
            px(img, x, 16, straw[2] if twist else straw[1])

    # Iron corner bands clasping front rim corners
    for bx in (4, 7):
        vline(img, bx, 14, 16, steel[0])
    hline(img, 5, 6, 14, steel[0])
    px(img, 5, 15, steel[5])
    px(img, 6, 15, steel[4])
    px(img, 5, 16, steel[3])
    px(img, 6, 16, steel[2])

    for bx in (24, 27):
        vline(img, bx, 14, 16, steel[0])
    hline(img, 25, 26, 14, steel[0])
    px(img, 25, 15, steel[4])
    px(img, 26, 15, steel[3])
    px(img, 25, 16, steel[2])
    px(img, 26, 16, steel[1])

    # Square wicker pannier front face (y=17..23, x=5..26)
    vline(img, 5, 17, 23, straw[0])
    vline(img, 26, 17, 23, straw[0])
    hline(img, 6, 18, 17, straw[2])
    hline(img, 19, 25, 17, straw[1])

    for y in range(18, 24):
        for x in range(6, 26):
            is_splint = (((x + (y % 2) * 2) % 3) != 0)
            if x <= 8:
                c = straw[5] if (is_splint and y % 2 == 0) else (straw[4] if is_splint else straw[2])
            elif x <= 13:
                c = straw[4] if is_splint else straw[2]
            elif x <= 19:
                c = straw[3] if is_splint else straw[2]
            elif x <= 23:
                c = straw[2] if is_splint else straw[1]
            else:
                c = straw[1] if is_splint else straw[0]
            px(img, x, y, c)

    # Forged iron shoe cradling the base of the square pannier (y=21..28, x=4..27)
    # Left raised corner gusset
    vline(img, 4, 21, 23, steel[0])
    hline(img, 5, 8, 21, steel[0])
    vline(img, 8, 22, 23, steel[0])
    px(img, 5, 22, steel[4])
    px(img, 6, 22, steel[5])
    px(img, 7, 22, steel[3])
    px(img, 5, 23, steel[4])
    px(img, 6, 23, steel[3])
    px(img, 7, 23, steel[3])

    # Right raised corner gusset
    vline(img, 27, 21, 23, steel[0])
    hline(img, 23, 26, 21, steel[0])
    vline(img, 23, 22, 23, steel[0])
    px(img, 24, 22, steel[2])
    px(img, 25, 22, steel[4])
    px(img, 26, 22, steel[1])
    px(img, 24, 23, steel[2])
    px(img, 25, 23, steel[2])
    px(img, 26, 23, steel[1])

    # Main iron shoe cradle & arched iron feet
    hline(img, 8, 23, 23, steel[0])
    vline(img, 4, 24, 27, steel[0])
    vline(img, 27, 24, 27, steel[0])
    hline(img, 5, 12, 24, steel[4])
    hline(img, 13, 20, 24, steel[3])
    hline(img, 21, 26, 24, steel[2])
    hline(img, 5, 11, 25, steel[3])
    hline(img, 12, 20, 25, steel[2])
    hline(img, 21, 26, 25, steel[1])
    px(img, 9, 25, steel[5])
    px(img, 22, 25, steel[4])
    hline(img, 5, 11, 26, steel[2])
    hline(img, 12, 26, 26, steel[1])

    # Arched bottom span & sturdy corner shoe feet
    hline(img, 10, 21, 27, steel[0])
    hline(img, 5, 8, 27, steel[2])
    px(img, 9, 27, steel[0])
    px(img, 22, 27, steel[0])
    hline(img, 23, 26, 27, steel[1])
    hline(img, 4, 9, 28, steel[0])
    hline(img, 22, 27, 28, steel[0])

    # Broad leather carrying strap down the front (x=13..18, y=14..26) + steel buckle
    vline(img, 19, 17, 22, straw[1])
    vline(img, 13, 14, 26, strap[0])
    vline(img, 18, 14, 26, strap[0])
    hline(img, 13, 18, 14, strap[0])
    hline(img, 14, 17, 26, strap[0])

    # Top bend over the front rim
    px(img, 14, 15, strap[6])
    px(img, 15, 15, strap[6])
    px(img, 16, 15, strap[5])
    px(img, 17, 15, strap[4])
    px(img, 14, 16, strap[5])
    px(img, 15, 16, strap[4])
    px(img, 16, 16, strap[4])
    px(img, 17, 16, strap[3])

    for y in range(17, 26):
        px(img, 14, y, strap[4])
        px(img, 15, y, strap[3])
        px(img, 16, y, strap[3])
        px(img, 17, y, strap[2])
    px(img, 14, 17, strap[5])
    px(img, 14, 23, strap[5])
    hline(img, 14, 17, 22, strap[1])
    px(img, 15, 25, steel[5])
    px(img, 16, 25, steel[3])

    # Broad steel buckle on front strap (x=12..19, y=19..21)
    vline(img, 12, 19, 21, steel[0])
    vline(img, 19, 19, 21, steel[0])
    hline(img, 13, 16, 19, steel[5])
    hline(img, 17, 18, 19, steel[4])
    px(img, 13, 20, steel[4])
    px(img, 14, 20, strap[2])
    px(img, 15, 20, steel[6])
    px(img, 16, 20, steel[4])
    px(img, 17, 20, strap[1])
    px(img, 18, 20, steel[2])
    hline(img, 13, 15, 21, steel[3])
    hline(img, 16, 18, 21, steel[2])

    return img


def draw_cavern_drum_stool(P):
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    rock = P["ibushi"]
    ochre = P["yellow"]
    warm = P["orange"]
    ink = P["ink"]
    pave = P["pavement"]

    # Soft opaque ground contact shadow
    hline(img, 6, 25, 28, ink[0])
    px(img, 5, 28, pave[0])
    px(img, 26, 28, pave[0])
    hline(img, 8, 24, 29, ink[0])
    hline(img, 6, 7, 29, pave[0])
    hline(img, 25, 26, 29, pave[0])

    # Faceted hollow grey boulder body (y=11..28, x=3..28)
    boulder_spans = {
        11: (4, 27),
        12: (4, 27),
        13: (3, 28),
        14: (3, 28),
        15: (3, 28),
        16: (3, 28),
        17: (3, 28),
        18: (3, 28),
        19: (3, 28),
        20: (3, 28),
        21: (3, 28),
        22: (4, 27),
        23: (4, 27),
        24: (4, 27),
        25: (5, 26),
        26: (6, 25),
        27: (7, 24),
        28: (9, 22),
    }
    boulder_mask = spans_to_mask(boulder_spans)

    def rock_shade(x, y):
        if x <= 6:
            return rock[5] if y <= 20 else rock[4]
        if x <= 11:
            return rock[4] if y <= 22 else rock[3]
        if x <= 17:
            return rock[3] if y <= 23 else rock[2]
        if x <= 22:
            return rock[2]
        if x == 25 and 17 <= y <= 21:
            return rock[2]
        return rock[1]

    fill_mask_with_outline(img, boulder_mask, rock_shade, rock[0])

    # Chiselled craggy boulder facets & natural cavern fissures
    for fx, fy, col in [
        (5, 16, rock[6]),
        (5, 17, rock[6]),
        (6, 18, rock[6]),
        (6, 19, rock[5]),
        (7, 20, rock[5]),
        (6, 22, rock[5]),
        (7, 23, rock[5]),
        (8, 24, rock[4]),
        (7, 17, rock[2]),
        (8, 18, rock[2]),
        (23, 16, rock[1]),
        (24, 17, rock[1]),
        (24, 18, rock[1]),
        (23, 17, rock[3]),
        (13, 26, rock[3]),
        (14, 26, rock[3]),
    ]:
        px(img, fx, fy, col)

    # Single wide sound hole cut through the near side (x=8..23, y=17..24)
    # Upper stone overhang & sharp aperture rim
    hline(img, 11, 20, 16, rock[2])
    hline(img, 10, 21, 17, rock[0])
    px(img, 9, 18, rock[0])
    px(img, 22, 18, rock[0])
    vline(img, 8, 19, 22, rock[0])
    vline(img, 23, 19, 22, rock[0])
    px(img, 9, 23, rock[0])
    px(img, 22, 23, rock[0])
    vline(img, 7, 19, 21, rock[5])

    # Deep hollow acoustic chamber interior
    hline(img, 10, 21, 18, ink[0])
    for y in range(19, 23):
        hline(img, 9, 19, y, ink[0])
    hline(img, 13, 18, 21, ink[1])
    hline(img, 11, 18, 22, ink[1])

    # Visible stone shell thickness on right inner cheek (catching top-left light)
    vline(img, 20, 19, 22, rock[0])
    vline(img, 21, 19, 21, rock[3])
    px(img, 21, 22, rock[4])
    vline(img, 22, 19, 22, rock[2])

    # Visible stone shell thickness on lower sill of the wide sound hole
    hline(img, 10, 19, 22, rock[0])
    hline(img, 10, 15, 23, rock[5])
    hline(img, 11, 14, 23, rock[6])
    hline(img, 16, 19, 23, rock[4])
    hline(img, 20, 21, 23, rock[3])
    hline(img, 10, 15, 24, rock[2])
    hline(img, 16, 21, 24, rock[1])

    # Taut ochre leather seat stretched over the flat top (y=4..15, x=3..28)
    leather_spans = {
        4: (10, 21),
        5: (7, 24),
        6: (5, 26),
        7: (4, 27),
        8: (4, 27),
        9: (3, 28),
        10: (3, 28),
        11: (3, 28),
        12: (4, 27),
        13: (5, 26),
    }
    leather_mask = spans_to_mask(leather_spans)

    # Scalloped rawhide tension tabs stretched down over the boulder rim
    tab_centers = [6, 10, 15, 20, 24]
    for tc in tab_centers:
        for dx in (-1, 0, 1):
            leather_mask.add((tc + dx, 14))
        leather_mask.add((tc, 15))

    # Cast shadow on boulder directly under the overhanging leather skirt
    for (lx, ly) in leather_mask:
        if (lx, ly + 1) not in leather_mask and (lx, ly + 1) in boulder_mask:
            px(img, lx, ly + 1, rock[1] if lx < 16 else rock[0])

    def leather_shade(x, y):
        # Vertical stretched leather skirt (y >= 12)
        if y >= 12:
            if x in tab_centers and y == 13:
                return warm[3] if x < 16 else ochre[1]
            if x <= 11:
                return ochre[2]
            if x <= 19:
                return warm[2]
            return ochre[1]
        # Sharp rim crest along front edge of flat top (y == 11)
        if y == 11:
            if x <= 15:
                return ochre[4]
            if x <= 21:
                return ochre[3]
            return warm[3]
        # Flat stretched top drumhead plane (y = 5..10)
        if 8 <= x <= 13 and 6 <= y <= 7 and (x + y) <= 18:
            return ochre[5]
        dist_hl = ((x - 11.5) / 6.0) ** 2 + ((y - 7.2) / 2.8) ** 2
        if dist_hl <= 1.0:
            return ochre[4]
        if 13 <= x <= 20 and 8 <= y <= 10:
            return warm[4]
        if x >= 22 or (y == 5 and x >= 18):
            return warm[3]
        return ochre[3]

    fill_mask_with_outline(img, leather_mask, leather_shade, ochre[0])

    # Carved stone tension pegs anchoring each stretched rawhide tab
    for tc in tab_centers:
        px(img, tc, 16, rock[5] if tc < 16 else rock[3])

    return img


def draw_salamander_statue(P):
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    basalt = P["kuro"]
    plinth = P["ibushi"]
    ink = P["ink"]

    # Soft opaque ground contact shadow under square plinth
    hline(img, 4, 27, 29, ink[0])
    px(img, 3, 29, ink[1])
    px(img, 28, 29, ink[1])

    # Square plinth in strict 3/4 top-down view (y=15..28, x=3..28)
    plinth_top_spans = {
        15: (6, 25),
        16: (5, 26),
        17: (5, 26),
        18: (5, 26),
        19: (4, 27),
        20: (4, 27),
        21: (4, 27),
    }
    plinth_top_mask = spans_to_mask(plinth_top_spans)

    def plinth_top_shade(x, y):
        if y == 21:
            return plinth[5] if x <= 16 else plinth[4]
        if (x == 6 and y <= 18) or (x == 5 and y >= 19):
            return plinth[5]
        return plinth[4] if x <= 15 else plinth[3]

    fill_mask_with_outline(img, plinth_top_mask, plinth_top_shade, plinth[0])
    # Re-fill front top chamfer interior across y=21 (connected seamlessly to front face)
    hline(img, 5, 16, 21, plinth[5])
    hline(img, 17, 26, 21, plinth[4])

    # Plinth architectural front face (y=22..28)
    px(img, 4, 22, plinth[0])
    px(img, 27, 22, plinth[0])
    hline(img, 5, 15, 22, plinth[3])
    hline(img, 16, 26, 22, plinth[2])

    px(img, 4, 23, plinth[0])
    px(img, 27, 23, plinth[0])
    hline(img, 5, 26, 23, plinth[1])

    for y in range(24, 27):
        px(img, 4, y, plinth[0])
        px(img, 27, y, plinth[0])
        hline(img, 5, 14, y, plinth[3])
        hline(img, 15, 23, y, plinth[2])
        hline(img, 24, 26, y, plinth[1])

    # Recessed chiselled plinth panel detail
    hline(img, 8, 23, 25, plinth[1])
    hline(img, 8, 15, 26, plinth[4])

    # Flared plinth base molding (y=27..28, x=3..28)
    px(img, 3, 27, plinth[0])
    px(img, 28, 27, plinth[0])
    hline(img, 4, 15, 27, plinth[4])
    hline(img, 16, 23, 27, plinth[3])
    hline(img, 24, 27, 27, plinth[2])
    hline(img, 3, 28, 28, plinth[0])

    # Ambient occlusion shadow on plinth top deck around crouching statue
    for y in range(17, 21):
        hline(img, 6, 25, y, plinth[1])

    # Squat basalt salamander body, tucked hind leg & bowed shoulders (y=4..18, x=5..20)
    torso_spans = {
        4: (10, 16),
        5: (8, 18),
        6: (7, 19),
        7: (6, 19),
        8: (5, 20),
        9: (5, 20),
        10: (5, 20),
        11: (5, 20),
        12: (5, 20),
        13: (5, 20),
        14: (5, 20),
        15: (5, 20),
        16: (5, 20),
        17: (5, 20),
        18: (5, 20),
    }
    torso_mask = spans_to_mask(torso_spans)

    def torso_shade(x, y):
        if 10 <= x <= 15 and y >= 16:
            return basalt[1]
        if x <= 8 and y <= 11:
            return basalt[5]
        if x <= 13 and y <= 10:
            return basalt[4]
        if x <= 8 and y >= 14:
            return basalt[5] if x == 6 else basalt[4]
        if x >= 17:
            return basalt[2]
        return basalt[3]

    fill_mask_with_outline(img, torso_mask, torso_shade, basalt[0])

    # Carved dorsal spine scutes along the squat arched back
    for sy, c_hi, c_mid in [(5, basalt[6], basalt[5]), (7, basalt[6], basalt[5]), (9, basalt[5], basalt[4])]:
        px(img, 12, sy, c_hi)
        px(img, 13, sy, c_mid)
        px(img, 12, sy + 1, basalt[3])

    # Tucked left hind leg crease behind left shoulder
    px(img, 6, 9, basalt[6])
    px(img, 6, 10, basalt[5])
    px(img, 7, 12, basalt[1])
    px(img, 6, 13, basalt[0])
    px(img, 7, 13, basalt[1])

    # Tail base sweeping from rear haunch down onto right side of plinth
    for ty in range(9, 19):
        px(img, 19, ty, basalt[2])
        px(img, 20, ty, basalt[1])

    # Two blocky 3-toed forefeet carved into the front edge (x=5..11 and x=14..20, y=19..25)
    # Left blocky forefoot
    vline(img, 5, 19, 25, basalt[0])
    vline(img, 11, 19, 25, basalt[0])
    hline(img, 5, 11, 25, basalt[0])
    hline(img, 6, 9, 19, basalt[4])
    px(img, 10, 19, basalt[3])
    hline(img, 6, 9, 20, basalt[5])
    px(img, 10, 20, basalt[4])
    px(img, 6, 21, basalt[6])
    px(img, 7, 21, basalt[4])
    px(img, 8, 21, basalt[6])
    px(img, 9, 21, basalt[4])
    px(img, 10, 21, basalt[5])
    for tx, c_top, c_mid, c_bot in [
        (6, basalt[5], basalt[4], basalt[3]),
        (8, basalt[5], basalt[4], basalt[3]),
        (10, basalt[4], basalt[3], basalt[2]),
    ]:
        px(img, tx, 22, c_top)
        px(img, tx, 23, c_mid)
        px(img, tx, 24, c_bot)
    for gx in (7, 9):
        px(img, gx, 22, basalt[1])
        px(img, gx, 23, basalt[0])
        px(img, gx, 24, basalt[0])
    hline(img, 6, 11, 26, plinth[1])

    # Right blocky forefoot
    vline(img, 14, 19, 25, basalt[0])
    vline(img, 20, 19, 25, basalt[0])
    hline(img, 14, 20, 25, basalt[0])
    hline(img, 15, 17, 19, basalt[4])
    hline(img, 18, 19, 19, basalt[3])
    hline(img, 15, 17, 20, basalt[4])
    hline(img, 18, 19, 20, basalt[3])
    px(img, 15, 21, basalt[5])
    px(img, 16, 21, basalt[3])
    px(img, 17, 21, basalt[5])
    px(img, 18, 21, basalt[3])
    px(img, 19, 21, basalt[4])
    for tx, c_top, c_mid, c_bot in [
        (15, basalt[4], basalt[3], basalt[2]),
        (17, basalt[4], basalt[3], basalt[2]),
        (19, basalt[3], basalt[2], basalt[1]),
    ]:
        px(img, tx, 22, c_top)
        px(img, tx, 23, c_mid)
        px(img, tx, 24, c_bot)
    for gx in (16, 18):
        px(img, gx, 22, basalt[1])
        px(img, gx, 23, basalt[0])
        px(img, gx, 24, basalt[0])
    hline(img, 15, 20, 26, plinth[1])

    # Broad squat salamander head crouching forward (x=7..18, y=9..18)
    # Left bulging carved basalt eye ridge
    vline(img, 7, 10, 12, basalt[0])
    hline(img, 8, 9, 9, basalt[0])
    px(img, 8, 10, basalt[6])
    px(img, 9, 10, basalt[5])
    px(img, 8, 11, basalt[1])
    px(img, 9, 11, basalt[7])
    px(img, 10, 11, basalt[4])
    px(img, 8, 12, basalt[3])
    px(img, 9, 12, basalt[3])

    # Right bulging carved basalt eye ridge
    vline(img, 18, 10, 12, basalt[0])
    hline(img, 16, 17, 9, basalt[0])
    px(img, 16, 10, basalt[5])
    px(img, 17, 10, basalt[4])
    px(img, 15, 11, basalt[3])
    px(img, 16, 11, basalt[6])
    px(img, 17, 11, basalt[1])
    px(img, 16, 12, basalt[2])
    px(img, 17, 12, basalt[2])

    # Broad flat snout, nostrils, carved mouth seam & lower jaw
    vline(img, 8, 13, 16, basalt[0])
    vline(img, 17, 13, 16, basalt[0])
    for y in range(11, 15):
        hline(img, 9, 12, y, basalt[5] if y <= 13 else basalt[4])
        hline(img, 13, 14, y, basalt[4])
        hline(img, 15, 16, y, basalt[3])
    px(img, 9, 11, basalt[7])
    px(img, 16, 11, basalt[6])
    px(img, 10, 14, basalt[1])
    px(img, 15, 14, basalt[0])
    hline(img, 9, 13, 15, basalt[6])
    hline(img, 14, 16, 15, basalt[4])
    hline(img, 9, 16, 16, basalt[0])
    px(img, 9, 17, basalt[0])
    hline(img, 10, 13, 17, basalt[3])
    hline(img, 14, 15, 17, basalt[2])
    px(img, 16, 17, basalt[0])
    hline(img, 10, 15, 18, basalt[0])

    # Broad paddle tail curled prominently UP the right side (x=20..27, y=5..20)
    tail_spans = {
        5: (22, 25),
        6: (21, 26),
        7: (21, 26),
        8: (21, 27),
        9: (21, 27),
        10: (22, 27),
        11: (22, 27),
        12: (22, 27),
        13: (22, 27),
        14: (21, 27),
        15: (21, 27),
        16: (21, 27),
        17: (20, 27),
        18: (20, 26),
        19: (21, 26),
        20: (22, 25),
    }
    tail_mask = spans_to_mask(tail_spans)

    def tail_shade(x, y):
        if y <= 8 and x <= 23:
            return basalt[6]
        if y <= 9 and x <= 25:
            return basalt[5]
        if x == 23 and 10 <= y <= 13:
            return basalt[5]
        if x == 22 and 14 <= y <= 17:
            return basalt[4]
        if x == 21 and 17 <= y <= 18:
            return basalt[4]
        if x >= 26 or y >= 18:
            return basalt[1] if y >= 16 else basalt[2]
        if y in (10, 13):
            return basalt[2]
        if y == 16:
            return basalt[1]
        if y <= 12:
            return basalt[4]
        if y <= 15:
            return basalt[3]
        return basalt[2]

    fill_mask_with_outline(img, tail_mask, tail_shade, basalt[0])
    # Sculpted catch-lights along broad curled tail segments
    px(img, 24, 11, basalt[5])
    px(img, 24, 14, basalt[4])

    return img


def validate_sprite(img, valid_rgbs, sprite_id, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    pix = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = pix[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in valid_rgbs:
                raise ValueError(
                    f"{sprite_id}: pixel {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y}) not in locked palette"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    random.seed(0)
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    palette, valid_rgbs = build_palette()

    sprites = [
        ("fa-iron-bound-lunch-pannier", draw_lunch_pannier(palette)),
        ("fa-cavern-drum-stool", draw_cavern_drum_stool(palette)),
        ("fa-carved-salamander-statue", draw_salamander_statue(palette)),
    ]

    for sprite_id, img in sprites:
        validate_sprite(img, valid_rgbs, sprite_id, (32, 32))
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()