import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMP = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE.items()}
VALID_RGB = {hex_to_rgba(c)[:3] for v in PALETTE.values() for c in v}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put(img, x, y, color)


def vline(img, x, y1, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        put(img, x, y, color)


def draw_quilt_horse():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 5 shades per material + opaque contact shadow shades
    S0, S1 = RAMP["ink"][0], RAMP["ink"][1]
    W0, W2, W4, W5, W6 = (
        RAMP["wood"][0],
        RAMP["wood"][2],
        RAMP["wood"][4],
        RAMP["wood"][5],
        RAMP["wood"][6],
    )
    G0, G1, G2, G3, G4 = (
        RAMP["green"][0],
        RAMP["green"][1],
        RAMP["green"][2],
        RAMP["green"][3],
        RAMP["green"][4],
    )
    C0, C2, C4, C5, C6 = (
        RAMP["cream"][0],
        RAMP["cream"][2],
        RAMP["cream"][4],
        RAMP["cream"][5],
        RAMP["cream"][6],
    )

    # 1. Soft opaque contact shadow on floor under feet & suspended quilt
    hline(img, 2, 5, 23, S1)
    put(img, 3, 23, S0)
    hline(img, 27, 30, 23, S1)
    put(img, 29, 23, S0)

    hline(img, 8, 24, 27, S1)
    hline(img, 10, 22, 27, S0)
    hline(img, 7, 25, 28, S1)
    hline(img, 11, 21, 28, S0)

    hline(img, 3, 6, 29, S1)
    hline(img, 3, 6, 30, S1)
    hline(img, 4, 5, 30, S0)

    hline(img, 26, 29, 29, S1)
    hline(img, 26, 29, 30, S1)
    hline(img, 27, 28, 30, S0)

    # 2. Freestanding wooden rail, upright end posts, and projecting forked feet
    # Left post finial & horizontal rail end (x=2..7)
    hline(img, 5, 6, 4, W0)
    put(img, 4, 5, W0)
    put(img, 5, 5, W6)
    put(img, 6, 5, W5)
    put(img, 7, 5, W0)

    hline(img, 3, 7, 6, W0)
    put(img, 2, 7, W0)
    put(img, 3, 7, W6)
    put(img, 4, 7, W6)
    put(img, 5, 7, W5)
    put(img, 6, 7, W5)
    put(img, 7, 7, W4)
    put(img, 2, 8, W0)
    put(img, 3, 8, W5)
    put(img, 4, 8, W4)
    put(img, 5, 8, W4)
    put(img, 6, 8, W2)
    put(img, 7, 8, W2)
    hline(img, 3, 7, 9, W0)

    # Right post finial & horizontal rail end (x=25..30)
    hline(img, 26, 27, 4, W0)
    put(img, 25, 5, W0)
    put(img, 26, 5, W5)
    put(img, 27, 5, W4)
    put(img, 28, 5, W0)

    hline(img, 25, 29, 6, W0)
    put(img, 25, 7, W5)
    put(img, 26, 7, W5)
    put(img, 27, 7, W4)
    put(img, 28, 7, W4)
    put(img, 29, 7, W4)
    put(img, 30, 7, W0)
    put(img, 25, 8, W2)
    put(img, 26, 8, W4)
    put(img, 27, 8, W2)
    put(img, 28, 8, W2)
    put(img, 29, 8, W2)
    put(img, 30, 8, W0)
    hline(img, 25, 29, 9, W0)

    # Vertical end posts flanking quilt (left x=5..7, right x=25..27)
    for y in range(10, 22):
        put(img, 5, y, W0)
        put(img, 6, y, W5 if y < 16 else W4)
        put(img, 7, y, W2)

        put(img, 25, y, W4 if y < 15 else W2)
        put(img, 26, y, W2)
        put(img, 27, y, W0)

    # Left projecting forked wooden foot (rear prong y=19..22, front prong y=23..29)
    hline(img, 3, 5, 19, W0)
    put(img, 2, 20, W0)
    put(img, 3, 20, W6)
    put(img, 4, 20, W6)
    put(img, 5, 20, W5)
    put(img, 6, 20, W5)
    put(img, 7, 20, W2)

    put(img, 2, 21, W0)
    put(img, 3, 21, W4)
    put(img, 4, 21, W4)
    put(img, 5, 21, W5)
    put(img, 6, 21, W4)
    put(img, 7, 21, W2)

    hline(img, 2, 4, 22, W0)
    put(img, 5, 22, W0)
    put(img, 6, 22, W5)
    put(img, 7, 22, W2)

    # Front-left prong angling forward and outward
    put(img, 5, 23, W0)
    put(img, 6, 23, W5)
    put(img, 7, 23, W2)
    put(img, 8, 23, W0)

    put(img, 4, 24, W0)
    put(img, 5, 24, W6)
    put(img, 6, 24, W5)
    put(img, 7, 24, W2)
    put(img, 8, 24, W0)

    put(img, 3, 25, W0)
    put(img, 4, 25, W6)
    put(img, 5, 25, W5)
    put(img, 6, 25, W4)
    put(img, 7, 25, W0)

    put(img, 3, 26, W0)
    put(img, 4, 26, W6)
    put(img, 5, 26, W4)
    put(img, 6, 26, W2)
    put(img, 7, 26, W0)

    put(img, 3, 27, W0)
    put(img, 4, 27, W5)
    put(img, 5, 27, W4)
    put(img, 6, 27, W2)
    put(img, 7, 27, W0)

    put(img, 3, 28, W0)
    put(img, 4, 28, W4)
    put(img, 5, 28, W2)
    put(img, 6, 28, W0)

    hline(img, 4, 5, 29, W0)

    # Right projecting forked wooden foot (mirrored around x=16, shaded darker on right)
    hline(img, 27, 29, 19, W0)
    put(img, 25, 20, W4)
    put(img, 26, 20, W4)
    put(img, 27, 20, W5)
    put(img, 28, 20, W5)
    put(img, 29, 20, W4)
    put(img, 30, 20, W0)

    put(img, 25, 21, W2)
    put(img, 26, 21, W4)
    put(img, 27, 21, W4)
    put(img, 28, 21, W2)
    put(img, 29, 21, W2)
    put(img, 30, 21, W0)

    put(img, 25, 22, W2)
    put(img, 26, 22, W4)
    put(img, 27, 22, W0)
    hline(img, 28, 30, 22, W0)

    # Front-right prong angling forward and outward
    put(img, 24, 23, W0)
    put(img, 25, 23, W4)
    put(img, 26, 23, W2)
    put(img, 27, 23, W0)

    put(img, 24, 24, W0)
    put(img, 25, 24, W5)
    put(img, 26, 24, W4)
    put(img, 27, 24, W2)
    put(img, 28, 24, W0)

    put(img, 25, 25, W0)
    put(img, 26, 25, W5)
    put(img, 27, 25, W4)
    put(img, 28, 25, W2)
    put(img, 29, 25, W0)

    put(img, 25, 26, W0)
    put(img, 26, 26, W4)
    put(img, 27, 26, W4)
    put(img, 28, 26, W2)
    put(img, 29, 26, W0)

    put(img, 25, 27, W0)
    put(img, 26, 27, W4)
    put(img, 27, 27, W2)
    put(img, 28, 27, W2)
    put(img, 29, 27, W0)

    put(img, 26, 28, W0)
    put(img, 27, 28, W2)
    put(img, 28, 28, W2)
    put(img, 29, 28, W0)

    hline(img, 27, 28, 29, W0)

    # 3. Thick pine-green quilt folded over the rail (x=8..24, center x=16)
    # Shadowed rear flap peeking out beneath the near flap (y=24..25)
    hline(img, 9, 24, 24, G1)
    hline(img, 10, 24, 25, G0)
    put(img, 9, 24, G0)
    put(img, 25, 24, G0)
    vline(img, 25, 11, 23, G0)

    # Quilt outer silhouette (x=8..24, y=3..23)
    draw.rectangle([8, 4, 24, 23], fill=G2)
    hline(img, 9, 23, 3, G0)
    vline(img, 8, 4, 22, G0)
    vline(img, 24, 4, 22, G0)
    hline(img, 9, 23, 23, G0)

    # Top plane of folded quilt (y=4..9: ~30% of quilt height, plump rounded roll)
    for y in range(4, 10):
        for x in range(9, 24):
            if y == 4:
                c = G3 if x < 19 else G2
            elif y in (5, 6, 7):
                c = G3 if x < 20 else G2
                # Quilted stitch dimples on top fold
                if (x + y) % 4 == 0:
                    c = G2 if x < 20 else G1
                elif y == 5 and x in (10, 11, 14, 15):
                    c = G4
            elif y == 8:
                # Sunlit rounded front-top crest of thick quilt fold
                c = G4 if x < 20 else G3
            else:  # y == 9: roll transition into near flap
                c = G4 if x < 15 else (G3 if x < 21 else G2)
            put(img, x, y, c)

    # Side fold wrap detail where thick quilt bends over the rail
    put(img, 8, 9, G0)
    put(img, 9, 9, G2)
    put(img, 9, 10, G1)
    put(img, 23, 9, G1)
    put(img, 23, 10, G1)

    # Near flap quilted pine-green texture (y=10..22, x=9..23)
    for y in range(10, 23):
        for x in range(9, 24):
            bias = (x - 16) + (y - 16)
            if bias < -4:
                c = G3
            elif bias <= 3:
                c = G2
            else:
                c = G1
            # Diagonal quilted stitch lines
            if (x - y) % 4 == 0 or (x + y) % 4 == 0:
                c = G2 if bias < -3 else G1
            # Soft bottom hem stitch row at y=22
            if y == 22:
                c = G1 if x > 14 else G2
            put(img, x, y, c)

    # 4. Bold cream diamond across the near flap (centered at x=16, y=16, radius 6)
    cx, cy = 16, 16
    for y in range(10, 23):
        for x in range(9, 24):
            d = abs(x - cx) + abs(y - cy)
            if d > 6:
                continue
            bias = (x - cx) + (y - cy)
            if d == 6:
                c = C0
            elif d in (4, 5):
                if bias <= -3:
                    c = C6
                elif bias <= 1:
                    c = C5
                elif bias <= 3:
                    c = C4
                else:
                    c = C2
            elif d == 3:
                # Inner quilted diamond stitch groove
                c = C4 if bias <= 0 else C2
            else:
                # Plump center cushion of cream diamond
                if bias <= -1:
                    c = C6
                elif bias <= 1:
                    c = C5
                else:
                    c = C4
            put(img, x, y, c)

    return img


def draw_crooked_bench():
    img = Image.new("RGBA", (48, 16), (0, 0, 0, 0))

    # 5 shades per material + opaque contact shadow shades
    S0, S1 = RAMP["ink"][0], RAMP["ink"][1]
    H0, H2, H3, H4, H5 = (
        RAMP["floorwood"][0],
        RAMP["floorwood"][2],
        RAMP["floorwood"][3],
        RAMP["floorwood"][4],
        RAMP["floorwood"][5],
    )
    B0, B1, B2, B3, B4 = (
        RAMP["darkwood"][0],
        RAMP["darkwood"][1],
        RAMP["darkwood"][2],
        RAMP["darkwood"][3],
        RAMP["darkwood"][4],
    )
    W0, W2, W4, W5, W6 = (
        RAMP["wood"][0],
        RAMP["wood"][2],
        RAMP["wood"][4],
        RAMP["wood"][5],
        RAMP["wood"][6],
    )

    # 1. Soft opaque contact shadow under the two branch forks and bench belly
    hline(img, 6, 9, 15, S1)
    hline(img, 7, 8, 15, S0)
    put(img, 6, 14, S1)
    hline(img, 12, 15, 14, S1)
    hline(img, 13, 14, 14, S0)

    hline(img, 17, 27, 14, S1)
    hline(img, 20, 25, 14, S0)

    hline(img, 29, 32, 15, S1)
    hline(img, 30, 31, 15, S0)
    put(img, 29, 14, S1)
    hline(img, 35, 38, 14, S1)
    hline(img, 36, 37, 14, S0)

    # 2. Two short branch forks supporting the split log (inverted-Y splayed legs)
    # Left branch fork (x=6..15, y=10..14)
    put(img, 7, 11, W0)
    put(img, 8, 11, W6)
    put(img, 9, 11, W5)
    put(img, 10, 11, W0)
    put(img, 11, 11, W0)
    put(img, 12, 11, W4)
    put(img, 13, 11, W2)
    put(img, 14, 11, W0)

    put(img, 6, 12, W0)
    put(img, 7, 12, W6)
    put(img, 8, 12, W4)
    put(img, 9, 12, W0)
    # Open arch gap at x=10..11, y=12..13
    put(img, 12, 12, W0)
    put(img, 13, 12, W4)
    put(img, 14, 12, W2)
    put(img, 15, 12, W0)

    put(img, 6, 13, W0)
    put(img, 7, 13, W5)
    put(img, 8, 13, W2)
    put(img, 9, 13, W0)
    hline(img, 13, 14, 13, W0)

    hline(img, 7, 8, 14, W0)

    # Right branch fork (x=29..38, y=10..14)
    put(img, 30, 11, W0)
    put(img, 31, 11, W5)
    put(img, 32, 11, W4)
    put(img, 33, 11, W0)
    put(img, 34, 11, W0)
    put(img, 35, 11, W4)
    put(img, 36, 11, W2)
    put(img, 37, 11, W0)

    put(img, 29, 12, W0)
    put(img, 30, 12, W5)
    put(img, 31, 12, W4)
    put(img, 32, 12, W0)
    # Open arch gap at x=33..34, y=12..13
    put(img, 35, 12, W0)
    put(img, 36, 12, W4)
    put(img, 37, 12, W2)
    put(img, 38, 12, W0)

    put(img, 29, 13, W0)
    put(img, 30, 13, W4)
    put(img, 31, 13, W2)
    put(img, 32, 13, W0)
    hline(img, 36, 37, 13, W0)

    hline(img, 30, 31, 14, W0)

    # 3. Crooked split-log body: flat honey-colored seat + dark bark apron
    # Left rounded/beveled sawn log end (x=2..4)
    put(img, 2, 4, H0)
    put(img, 2, 5, H4)
    put(img, 2, 6, B2)
    put(img, 2, 7, B0)

    put(img, 3, 3, H0)
    put(img, 3, 4, H5)
    put(img, 3, 5, H4)
    put(img, 3, 6, H5)
    put(img, 3, 7, B3)
    put(img, 3, 8, B1)
    put(img, 3, 9, B0)

    put(img, 4, 2, H0)
    put(img, 4, 3, H5)
    put(img, 4, 4, H4)
    put(img, 4, 5, H3)
    put(img, 4, 6, H5)
    put(img, 4, 7, B4)
    put(img, 4, 8, B2)
    put(img, 4, 9, B1)
    put(img, 4, 10, B0)

    # Main crooked split-log trunk (x=5..35)
    for x in range(5, 36):
        if x <= 15:
            y_top, y_seat_bot, y_bark_bot = 2, 6, 10
        elif x == 16:
            y_top, y_seat_bot, y_bark_bot = 2, 6, 10
        elif x == 17:
            y_top, y_seat_bot, y_bark_bot = 2, 7, 11
        elif x <= 27:
            # Organic crooked bend dipping forward by +1px in mid-span
            y_top, y_seat_bot, y_bark_bot = 3, 7, 11
        elif x == 28:
            y_top, y_seat_bot, y_bark_bot = 2, 7, 11
        elif x <= 34:
            y_top, y_seat_bot, y_bark_bot = 2, 6, 10
        else:  # x == 35: begins swelling into the forked knot
            y_top, y_seat_bot, y_bark_bot = 2, 7, 10

        # Back outline of honey seat
        put(img, x, y_top, H0)

        # Flat honey-colored seat top plane (~36% of bench height)
        for y in range(y_top + 1, y_seat_bot + 1):
            rel = y - (y_top + 1)
            if y == y_seat_bot:
                # Sunlit front-top split bevel edge
                c = H5 if (x < 31 and x % 7 != 0) else H4
            elif rel == 0:
                c = H5 if x < 14 else (H4 if x < 28 else H3)
            elif rel == 1:
                # Long wavy wood-grain streak
                c = H2 if (x in (8, 9, 14, 15, 21, 22, 23, 30, 31)) else H4
            else:
                c = H3 if (x % 5 != 0) else H2
            put(img, x, y, c)

        # Small secondary tight wood-pin grain on left side for natural plank character
        if x in (11, 12) and y_top + 2 <= y_seat_bot - 1:
            put(img, x, y_top + 2, H2 if x == 11 else H3)

        # Dark bark apron (rough half-log front face below flat split seat)
        for y in range(y_seat_bot + 1, y_bark_bot):
            by = y - (y_seat_bot + 1)
            if by == 0:
                # Ragged upper bark rim catching top-left light with dark fissures
                if x % 4 == 0:
                    c = B1
                elif x < 25:
                    c = B4 if x % 3 != 0 else B3
                else:
                    c = B3 if x % 3 != 0 else B2
            elif by == 1:
                if (x + 1) % 4 == 0:
                    c = B0 if x > 26 else B1
                else:
                    c = B3 if x < 18 else B2
            else:
                c = B1 if x % 3 != 0 else B2
            put(img, x, y, c)

        # Bark bottom outline
        put(img, x, y_bark_bot, B0)

    # 4. Prominent forked knot at the right end (x=36..46)
    # Trunk flares and forks into an upper-rear branch stub and lower-front branch stub
    # Upper-rear fork prong (x=36..45, y=1..4)
    hline(img, 37, 44, 1, H0)
    put(img, 36, 1, H0)

    for x in range(36, 45):
        put(img, x, 2, H4 if x < 42 else H3)
        put(img, x, 3, H3 if x < 43 else H2)
    put(img, 45, 2, H0)
    put(img, 45, 3, B1)
    put(img, 45, 4, B0)

    # Upper prong bark underside & open V-crotch indentation (x=42..46, y=4..6)
    put(img, 42, 4, B2)
    put(img, 43, 4, B1)
    put(img, 44, 4, B0)
    put(img, 41, 5, B2)
    put(img, 42, 5, B0)
    # Pixels at x=43..46, y=5 and x=45..46, y=6 stay transparent for crisp forked silhouette

    # Lower-front fork prong & broad knot junction (x=36..46, y=4..11)
    for x in range(36, 42):
        for y in range(4, 8):
            put(img, x, y, H3 if y < 7 else H4)

    # Lower prong back outline & honey flat top (x=42..46, y=6..8)
    hline(img, 42, 44, 6, H0)
    for x in range(40, 45):
        put(img, x, 7, H4 if x < 43 else H3)
        put(img, x, 8, H4 if x < 42 else H2)
    put(img, 45, 7, H0)
    put(img, 45, 8, H2)
    put(img, 46, 8, H0)

    # Dark bark apron wrapping around the swelled knot & lower fork prong (x=36..46, y=8..11)
    for x in range(36, 46):
        y_start = 8 if x < 40 else 9
        y_end = 10 if x == 36 else 11
        for y in range(y_start, y_end):
            if y == y_start:
                c = B3 if (x < 42 and x % 2 == 1) else B2
            else:
                c = B1 if x % 3 != 0 else B2
            put(img, x, y, c)
        put(img, x, y_end, B0)
    put(img, 46, 9, B1)
    put(img, 46, 10, B0)

    # Swirling dark figure-8 forked wood-knot rings on the honey seat (x=35..41, y=2..7)
    # Upper knot eye feeding into rear fork stub
    put(img, 39, 2, H2)
    put(img, 40, 2, H0)
    put(img, 41, 2, H2)
    put(img, 40, 3, H2)
    put(img, 38, 2, H5)
    put(img, 39, 3, H4)

    # Main prominent swirling burl knot eye at the fork crotch
    put(img, 37, 5, H0)
    put(img, 38, 5, H0)
    put(img, 37, 6, H2)
    put(img, 38, 6, H0)

    # Concentric dark grain ring around main knot
    for kx, ky in [(36, 5), (39, 5), (36, 6), (39, 6), (37, 4), (38, 4), (37, 7), (38, 7)]:
        put(img, kx, ky, H2)

    # Bright golden compressed honey-grain halo curving into both fork branches
    for kx, ky in [(35, 4), (36, 4), (35, 5), (35, 6), (36, 7), (39, 7), (40, 7)]:
        put(img, kx, ky, H5 if kx <= 36 else H4)

    return img


def validate_sprite(sprite_id, img, expected_size):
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
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-lodge-quilt-horse", (32, 32), draw_quilt_horse()),
        ("fa-lodge-crooked-bench", (48, 16), draw_crooked_bench()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()