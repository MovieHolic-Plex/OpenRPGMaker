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


def hex_to_rgba(hx):
    return (int(hx[1:3], 16), int(hx[3:5], 16), int(hx[5:7], 16), 255)


PAL = {
    name: [hex_to_rgba(c) for c in shades]
    for name, shades in PALETTE_HEX.items()
}

ALLOWED_RGB = {
    (c[0], c[1], c[2])
    for shades in PAL.values()
    for c in shades
}


def pset(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        pset(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        pset(img, x, y, color)


def paint_row(img, y, x_start, colors):
    for offset, col in enumerate(colors):
        pset(img, x_start + offset, y, col)


def draw_measuring_tube():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    G = PAL["glass"]
    R = PAL["red"]
    C = PAL["cedar"]
    Y = PAL["yellow"]
    S = PAL["asphalt"]

    # Contact shadow under flared cork foot
    draw.ellipse([5, 42, 28, 46], fill=S[1])
    draw.ellipse([7, 43, 26, 46], fill=S[0])

    # Flared cork foot (y = 39..45, widening from x = 6..25 out to x = 3..28)
    hline(img, 5, 26, 39, C[0])
    hline(img, 6, 10, 39, C[6])
    hline(img, 11, 16, 39, C[5])
    hline(img, 17, 21, 39, C[3])
    hline(img, 22, 25, 39, C[2])

    hline(img, 4, 27, 40, C[0])
    hline(img, 5, 10, 40, C[6])
    hline(img, 11, 16, 40, C[5])
    hline(img, 17, 21, 40, C[4])
    hline(img, 22, 24, 40, C[3])
    hline(img, 25, 26, 40, C[2])

    hline(img, 3, 28, 41, C[0])
    hline(img, 4, 9, 41, C[6])
    hline(img, 10, 16, 41, C[5])
    hline(img, 17, 21, 41, C[4])
    hline(img, 22, 25, 41, C[3])
    hline(img, 26, 27, 41, C[2])

    # Front bevel and thick lower cork rim
    hline(img, 3, 28, 42, C[0])
    hline(img, 4, 6, 42, C[4])
    hline(img, 7, 12, 42, C[6])
    hline(img, 13, 18, 42, C[5])
    hline(img, 19, 23, 42, C[3])
    hline(img, 24, 27, 42, C[2])

    hline(img, 3, 28, 43, C[0])
    hline(img, 5, 9, 43, C[4])
    hline(img, 10, 15, 43, C[3])
    hline(img, 16, 21, 43, C[2])
    hline(img, 22, 26, 43, C[1])

    hline(img, 5, 26, 44, C[0])
    hline(img, 7, 11, 44, C[3])
    hline(img, 12, 17, 44, C[2])
    hline(img, 18, 23, 44, C[1])

    hline(img, 7, 24, 45, C[0])

    # Cork pore texture flecks on flared foot
    for px, py, col in [
        (8, 40, C[4]), (11, 41, C[3]), (15, 40, C[3]), (7, 41, C[5]),
        (19, 41, C[2]), (23, 40, C[1]), (13, 43, C[2]), (19, 43, C[1]),
    ]:
        pset(img, px, py, col)

    # Lower cork sleeve cylinder (x = 7..24, y = 24..39)
    for y in range(24, 40):
        pset(img, 7, y, C[0])
        hline(img, 8, 9, y, C[4])
        hline(img, 10, 12, y, C[5])
        hline(img, 13, 16, y, C[4])
        hline(img, 17, 19, y, C[3])
        hline(img, 20, 22, y, C[2])
        pset(img, 23, y, C[1])
        pset(img, 24, y, C[0])

    # 3/4 cork collar bevel seating the glass cylinder (y = 22..25)
    pset(img, 8, 22, C[0])
    pset(img, 23, 22, C[0])
    pset(img, 7, 23, C[0])
    pset(img, 8, 23, C[6])
    pset(img, 23, 23, C[3])
    pset(img, 24, 23, C[0])
    pset(img, 8, 24, C[6])
    pset(img, 23, 24, C[3])
    hline(img, 9, 13, 25, C[6])
    hline(img, 14, 17, 25, C[5])
    hline(img, 18, 20, 25, C[4])
    hline(img, 21, 22, 25, C[3])

    # Subtle cork grain in gaps between brass bands
    pset(img, 12, 30, C[3])
    pset(img, 18, 30, C[2])
    pset(img, 11, 35, C[4])
    pset(img, 19, 35, C[2])

    # Tall glass tube shaft rising out of cork collar (x = 9..22, y = 9..24)
    for y in range(9, 24):
        pset(img, 9, y, G[0])
        pset(img, 10, y, G[4])
        pset(img, 11, y, G[6])
        pset(img, 12, y, G[5])
        hline(img, 13, 15, y, G[4])
        hline(img, 16, 18, y, G[3])
        pset(img, 19, y, G[2])
        pset(img, 20, y, G[3] if (y + int(math.cos(0))) % 3 != 0 else G[4])
        pset(img, 21, y, G[1])
        pset(img, 22, y, G[0])

    # Curved glass base seated in cork socket
    pset(img, 10, 24, C[0])
    pset(img, 21, 24, C[0])
    hline(img, 11, 20, 24, G[0])
    pset(img, 11, 23, G[5])
    hline(img, 12, 15, 23, G[3])
    hline(img, 16, 19, 23, G[2])

    # Graduation tick marks on front glass face
    for ty, tx2 in [(11, 16), (13, 17), (15, 16), (22, 16)]:
        hline(img, 14, tx2, ty, G[6])

    # Unstoppered flared glass mouth at top in 3/4 perspective (x = 8..23, y = 2..8)
    hline(img, 11, 20, 2, G[0])
    paint_row(img, 3, 9, [
        G[0], G[5], G[1], G[1], G[1], G[2], G[2], G[2], G[3], G[3], G[3], G[4], G[3], G[0]
    ])
    paint_row(img, 4, 8, [
        G[0], G[6], G[1], G[1], G[1], G[2], G[2], G[2], G[2], G[3], G[3], G[4], G[4], G[4], G[3], G[0]
    ])
    paint_row(img, 5, 8, [
        G[0], G[6], G[5], G[1], G[1], G[2], G[2], G[2], G[3], G[3], G[4], G[4], G[3], G[4], G[2], G[0]
    ])
    paint_row(img, 6, 8, [
        G[0], G[5], G[6], G[6], G[5], G[2], G[2], G[2], G[3], G[3], G[3], G[5], G[5], G[4], G[2], G[0]
    ])
    paint_row(img, 7, 9, [
        G[0], G[6], G[6], G[6], G[6], G[5], G[5], G[5], G[5], G[4], G[4], G[3], G[2], G[0]
    ])
    paint_row(img, 8, 9, [
        G[0], G[3], G[5], G[4], G[3], G[3], G[2], G[2], G[2], G[2], G[1], G[1], G[1], G[0]
    ])

    # Broad red liquid line halfway up (y = 16..22, with 3/4 elliptical meniscus)
    paint_row(img, 16, 12, [R[0], R[3], R[3], R[3], R[2], R[2], R[2], R[0]])
    paint_row(img, 17, 10, [
        R[0], R[5], R[5], R[4], R[4], R[4], R[3], R[3], R[3], R[2], R[2], R[0]
    ])
    paint_row(img, 18, 10, [
        R[2], G[6], R[5], R[5], R[5], R[4], R[4], R[3], R[3], R[2], R[1], R[0]
    ])
    for ry in (19, 20):
        paint_row(img, ry, 10, [
            R[2], G[6], R[4], R[4], R[3], R[3], R[3], R[2], R[2], R[1], R[1], R[0]
        ])
    paint_row(img, 21, 10, [
        R[0], G[6], R[4], R[3], R[3], R[3], R[2], R[2], R[2], R[1], R[0], R[0]
    ])
    paint_row(img, 22, 12, [R[0], R[2], R[2], R[2], R[1], R[1], R[1], R[0]])

    # Three thick curved brass bands around lower front (y_side = 25, 30, 35)
    for y_side in (25, 30, 35):
        for x in range(6, 26):
            if x in (6, 7, 24, 25):
                dy = 0
            elif x in (8, 9, 10, 21, 22, 23):
                dy = 1
            else:
                dy = 2
            yb = y_side + dy
            if x in (6, 25):
                pset(img, x, yb, Y[0])
                pset(img, x, yb + 1, Y[0])
                pset(img, x, yb + 2, Y[0])
            else:
                pset(img, x, yb - 1, Y[0])
                if x <= 8:
                    c_top, c_bot = Y[3], Y[2]
                elif x <= 12:
                    c_top, c_bot = Y[5], Y[4]
                elif x <= 16:
                    c_top, c_bot = Y[4], Y[3]
                elif x <= 20:
                    c_top, c_bot = Y[3], Y[2]
                elif x <= 22:
                    c_top, c_bot = Y[2], Y[1]
                else:
                    c_top, c_bot = Y[1], Y[1]
                pset(img, x, yb, c_top)
                pset(img, x, yb + 1, c_bot)
                pset(img, x, yb + 2, Y[0])
        pset(img, 9, y_side + 1, Y[5])
        pset(img, 21, y_side + 1, Y[1])

    return img


def draw_folded_pigment_papers():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    Y = PAL["yellow"]
    B = PAL["brick"]
    S = PAL["asphalt"]

    # Contact shadow under fanned ochre paper packets
    hline(img, 3, 12, 13, S[1])
    hline(img, 20, 29, 13, S[1])
    hline(img, 5, 27, 14, S[1])
    hline(img, 7, 25, 14, S[0])
    hline(img, 13, 19, 15, S[1])
    hline(img, 14, 18, 15, S[0])

    # Left ochre packet in fan (x = 1..12, y = 3..13)
    hline(img, 6, 11, 3, Y[0])
    paint_row(img, 4, 5, [Y[0], Y[4], Y[4], Y[4], Y[4], Y[3], Y[3], Y[0]])
    paint_row(img, 5, 4, [Y[0], Y[4], Y[4], Y[4], Y[4], Y[3], Y[3], Y[3], Y[0]])
    paint_row(img, 6, 4, [Y[0], Y[4], Y[4], Y[4], Y[2], Y[3], Y[3], Y[3], Y[0]])
    paint_row(img, 7, 4, [Y[0], Y[3], Y[3], Y[3], Y[3], Y[2], Y[3], Y[3], Y[0]])
    paint_row(img, 8, 4, [Y[0], Y[3], Y[3], Y[3], Y[3], Y[3], Y[2], Y[2], Y[0]])
    paint_row(img, 9, 4, [Y[0], Y[3], Y[3], Y[3], Y[3], Y[2], Y[2], Y[0]])
    paint_row(img, 10, 4, [Y[0], Y[3], Y[3], Y[3], Y[2], Y[2], Y[2], Y[0]])
    paint_row(img, 11, 4, [Y[0], Y[2], Y[2], Y[2], Y[2], Y[2], Y[1], Y[0]])
    paint_row(img, 12, 4, [Y[0], Y[1], Y[1], Y[1], Y[1], Y[1], Y[0]])
    hline(img, 5, 10, 13, Y[0])

    # Left outward-folded triangular flap
    hline(img, 4, 5, 4, Y[0])
    paint_row(img, 5, 3, [Y[0], Y[5], Y[2]])
    paint_row(img, 6, 2, [Y[0], Y[5], Y[4], Y[2]])
    paint_row(img, 7, 1, [Y[0], Y[5], Y[4], Y[4], Y[2]])
    paint_row(img, 8, 2, [Y[0], Y[3], Y[2], Y[1]])
    paint_row(img, 9, 3, [Y[0], Y[1], Y[1]])
    hline(img, 4, 5, 10, Y[0])

    # Right ochre packet in fan (x = 19..30, y = 3..13)
    hline(img, 20, 25, 3, Y[0])
    paint_row(img, 4, 19, [Y[0], Y[4], Y[4], Y[4], Y[3], Y[3], Y[3], Y[0]])
    paint_row(img, 5, 19, [Y[0], Y[3], Y[3], Y[3], Y[3], Y[3], Y[3], Y[3], Y[0]])
    paint_row(img, 6, 19, [Y[0], Y[3], Y[3], Y[3], Y[2], Y[3], Y[2], Y[2], Y[0]])
    paint_row(img, 7, 19, [Y[0], Y[3], Y[3], Y[2], Y[3], Y[2], Y[2], Y[2], Y[0]])
    paint_row(img, 8, 19, [Y[0], Y[2], Y[2], Y[2], Y[2], Y[2], Y[2], Y[2], Y[0]])
    paint_row(img, 9, 20, [Y[0], Y[2], Y[2], Y[2], Y[2], Y[2], Y[2], Y[0]])
    paint_row(img, 10, 20, [Y[0], Y[2], Y[2], Y[2], Y[2], Y[2], Y[2], Y[0]])
    paint_row(img, 11, 20, [Y[0], Y[2], Y[1], Y[1], Y[1], Y[1], Y[1], Y[0]])
    paint_row(img, 12, 21, [Y[0], Y[1], Y[1], Y[1], Y[1], Y[1], Y[0]])
    hline(img, 21, 26, 13, Y[0])

    # Right outward-folded triangular flap
    hline(img, 26, 27, 4, Y[0])
    paint_row(img, 5, 26, [Y[1], Y[4], Y[0]])
    paint_row(img, 6, 26, [Y[1], Y[3], Y[4], Y[0]])
    paint_row(img, 7, 26, [Y[1], Y[3], Y[3], Y[2], Y[0]])
    paint_row(img, 8, 26, [Y[1], Y[2], Y[1], Y[0]])
    paint_row(img, 9, 26, [Y[1], Y[1], Y[0]])
    hline(img, 26, 27, 10, Y[0])

    # Overlap shadow under center packet edges
    vline(img, 9, 8, 10, Y[1])
    vline(img, 22, 8, 10, Y[1])

    # Center unfolded ochre packet with outward triangular flaps (x = 8..23, y = 1..14)
    hline(img, 15, 16, 1, Y[0])
    paint_row(img, 2, 14, [Y[0], Y[5], Y[4], Y[0]])
    paint_row(img, 3, 13, [Y[0], Y[5], Y[4], Y[4], Y[3], Y[0]])
    paint_row(img, 4, 12, [Y[0], Y[5], Y[4], Y[4], Y[4], Y[3], Y[3], Y[0]])
    paint_row(img, 5, 10, [
        Y[0], Y[5], Y[3], Y[3], Y[2], Y[2], Y[2], Y[2], Y[3], Y[3], Y[3], Y[0]
    ])
    paint_row(img, 6, 9, [
        Y[0], Y[5], Y[4], Y[2], Y[2], Y[2], Y[2], Y[2], Y[2], Y[2], Y[2], Y[3], Y[2], Y[0]
    ])
    paint_row(img, 7, 8, [
        Y[0], Y[5], Y[4], Y[4], Y[2], Y[2], Y[2], Y[2], Y[2], Y[2], Y[2], Y[2], Y[3], Y[3], Y[2], Y[0]
    ])
    paint_row(img, 8, 9, [
        Y[0], Y[3], Y[3], Y[2], Y[2], Y[2], Y[2], Y[2], Y[2], Y[2], Y[2], Y[2], Y[1], Y[0]
    ])
    paint_row(img, 9, 10, [
        Y[0], Y[2], Y[2], Y[2], Y[2], Y[2], Y[2], Y[2], Y[2], Y[2], Y[1], Y[0]
    ])
    paint_row(img, 10, 10, [
        Y[0], Y[4], Y[3], Y[3], Y[3], Y[3], Y[3], Y[2], Y[2], Y[2], Y[2], Y[0]
    ])
    paint_row(img, 11, 11, [
        Y[0], Y[3], Y[3], Y[3], Y[3], Y[2], Y[2], Y[2], Y[2], Y[0]
    ])
    paint_row(img, 12, 12, [
        Y[0], Y[3], Y[3], Y[3], Y[2], Y[2], Y[1], Y[0]
    ])
    paint_row(img, 13, 13, [
        Y[0], Y[2], Y[2], Y[1], Y[1], Y[0]
    ])
    hline(img, 14, 17, 14, Y[0])

    # Exposed heap of brick-red pigment in center (x = 11..20, y = 3..10)
    hline(img, 15, 16, 3, B[0])
    paint_row(img, 4, 14, [B[0], B[6], B[5], B[0]])
    paint_row(img, 5, 13, [B[0], B[6], B[5], B[4], B[3], B[0]])
    paint_row(img, 6, 12, [B[0], B[6], B[5], B[4], B[4], B[3], B[2], B[0]])
    paint_row(img, 7, 11, [B[0], B[5], B[5], B[4], B[3], B[4], B[3], B[2], B[1], B[0]])
    paint_row(img, 8, 11, [B[0], B[4], B[4], B[3], B[3], B[2], B[2], B[1], B[1], B[0]])
    paint_row(img, 9, 12, [B[0], B[3], B[2], B[2], B[1], B[1], B[1], B[0]])
    hline(img, 13, 18, 10, B[0])

    # Loose pigment flecks on surrounding flaps
    pset(img, 10, 7, B[3])
    pset(img, 13, 11, B[3])
    pset(img, 19, 10, B[2])

    return img


def draw_lemon_balm_bath_bundle():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    L = PAL["cream"]
    G = PAL["green"]
    F = PAL["foliage"]
    S = PAL["asphalt"]

    # Contact shadow under plump linen pillow and foliage
    hline(img, 4, 21, 13, S[1])
    hline(img, 3, 28, 14, S[1])
    hline(img, 5, 20, 14, S[0])
    hline(img, 22, 27, 15, S[1])
    hline(img, 23, 26, 15, S[0])

    # Plump linen bath pillow top plane (x = 1..21, y = 2..7)
    hline(img, 2, 3, 2, L[0])
    hline(img, 5, 19, 2, L[0])

    pset(img, 1, 3, L[0])
    hline(img, 2, 3, 3, L[6])
    pset(img, 4, 3, L[0])
    hline(img, 5, 17, 3, L[6])
    hline(img, 18, 19, 3, L[5])
    pset(img, 20, 3, L[0])

    pset(img, 1, 4, L[0])
    hline(img, 2, 16, 4, L[6])
    hline(img, 17, 18, 4, L[5])
    pset(img, 19, 4, L[6])
    hline(img, 20, 21, 4, L[0])

    pset(img, 2, 5, L[0])
    hline(img, 3, 15, 5, L[6])
    hline(img, 16, 19, 5, L[5])
    hline(img, 20, 21, 5, L[1])

    pset(img, 1, 6, L[0])
    hline(img, 2, 13, 6, L[6])
    hline(img, 14, 18, 6, L[5])
    pset(img, 19, 6, L[2])
    hline(img, 20, 21, 6, L[1])

    pset(img, 1, 7, L[0])
    hline(img, 2, 17, 7, L[5])
    pset(img, 18, 7, L[4])
    hline(img, 19, 21, 7, L[1])

    # Rounded front bolster face showing depth and linen seam (y = 8..13)
    pset(img, 1, 8, L[0])
    hline(img, 2, 7, 8, L[5])
    hline(img, 8, 18, 8, L[4])
    pset(img, 19, 8, L[0])
    hline(img, 20, 21, 8, L[1])

    pset(img, 1, 9, L[0])
    hline(img, 2, 8, 9, L[4])
    hline(img, 9, 18, 9, L[3])
    pset(img, 19, 9, L[0])
    hline(img, 20, 21, 9, L[1])

    pset(img, 1, 10, L[0])
    hline(img, 2, 5, 10, L[3])
    hline(img, 6, 18, 10, L[2])
    for sx in (7, 10, 13, 16):
        pset(img, sx, 10, L[3])
    pset(img, 19, 10, L[0])
    hline(img, 20, 21, 10, L[1])

    pset(img, 1, 11, L[0])
    hline(img, 2, 6, 11, L[2])
    hline(img, 7, 17, 11, L[1])
    pset(img, 18, 11, L[2])
    hline(img, 19, 20, 11, L[1])
    pset(img, 21, 11, L[0])

    pset(img, 1, 12, L[0])
    hline(img, 2, 3, 12, L[2])
    pset(img, 4, 12, L[0])
    hline(img, 5, 19, 12, L[1])
    pset(img, 20, 12, L[0])

    hline(img, 2, 3, 13, L[0])
    hline(img, 5, 19, 13, L[0])

    # Subtle flax weave texture on top surface
    for lx, ly, lcol in [(5, 4, L[5]), (4, 6, L[5]), (15, 4, L[5]), (16, 6, L[4])]:
        pset(img, lx, ly, lcol)

    # Foreshortened square green patch stitched on top plane (x = 7..13, y = 3..7)
    hline(img, 7, 13, 3, G[0])
    paint_row(img, 4, 7, [G[0], G[5], G[5], G[4], G[4], G[3], G[0]])
    paint_row(img, 5, 7, [G[0], G[4], G[3], G[3], G[3], G[2], G[0]])
    paint_row(img, 6, 7, [G[0], G[3], G[2], G[2], G[1], G[1], G[0]])
    hline(img, 7, 13, 7, G[0])
    for cx, cy in [(6, 3), (14, 3), (6, 7), (14, 7)]:
        pset(img, cx, cy, L[4])

    # Three broad serrated leaves poking out from right cuff
    # Upper serrated leaf (x = 19..28, y = 0..4)
    pset(img, 23, 0, F[0])
    pset(img, 25, 0, F[0])
    paint_row(img, 1, 21, [F[0], F[0], F[6], F[0], F[6], F[0], F[0]])
    paint_row(img, 2, 20, [F[0], F[5], F[5], F[5], F[5], F[5], F[6], F[5], F[0]])
    paint_row(img, 3, 19, [F[2], F[4], F[4], F[4], F[6], F[6], F[4], F[4], F[0]])
    paint_row(img, 4, 19, [F[2], F[2], F[6], F[6], F[3], F[3], F[3], F[0]])

    # Lower serrated leaf (x = 19..28, y = 10..14)
    paint_row(img, 10, 19, [F[1], F[1], F[4], F[4], F[4], F[4], F[3], F[0]])
    paint_row(img, 11, 19, [F[1], F[3], F[3], F[3], F[5], F[5], F[3], F[3], F[0]])
    paint_row(img, 12, 20, [F[0], F[3], F[3], F[3], F[3], F[5], F[5], F[2], F[0]])
    paint_row(img, 13, 21, [F[0], F[0], F[2], F[0], F[2], F[0], F[0]])
    pset(img, 23, 14, F[0])
    pset(img, 25, 14, F[0])

    # Central broad serrated leaf (x = 19..30, y = 4..10)
    for tx in (23, 25, 27):
        pset(img, tx, 4, F[0])
    paint_row(img, 5, 20, [
        F[0], F[0], F[0], F[6], F[0], F[6], F[0], F[5], F[0], F[0]
    ])
    paint_row(img, 6, 19, [
        F[1], F[3], F[5], F[5], F[5], F[6], F[5], F[6], F[5], F[5], F[4], F[0]
    ])
    paint_row(img, 7, 19, [
        F[2], F[4], F[6], F[6], F[6], F[6], F[6], F[6], F[6], F[6], F[5], F[0]
    ])
    paint_row(img, 8, 19, [
        F[1], F[2], F[4], F[4], F[4], F[5], F[4], F[5], F[3], F[3], F[3], F[0]
    ])
    paint_row(img, 9, 20, [
        F[0], F[0], F[0], F[3], F[0], F[3], F[0], F[2], F[0], F[0]
    ])
    for tx in (23, 25, 27):
        pset(img, tx, 10, F[0])

    # Overlapping linen pocket rim around emerging leaf stems
    pset(img, 19, 3, L[5])
    pset(img, 20, 3, L[0])
    pset(img, 19, 4, L[6])
    pset(img, 20, 4, L[0])
    pset(img, 19, 5, L[0])
    pset(img, 19, 11, L[0])
    pset(img, 19, 12, L[1])
    pset(img, 20, 12, L[0])

    return img


def check_sprite(img, expected_size, name):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: size must be {expected_size}, got {img.size}")
    w, h = expected_size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: invalid RGB {(r, g, b)} at ({x}, {y})")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Missing output path argument")

    target_folder = sys.argv[1]
    os.makedirs(target_folder, exist_ok=True)

    assets = [
        ("fa-cork-sleeved-measuring-tube", (32, 48), draw_measuring_tube()),
        ("fa-folded-pigment-papers", (32, 16), draw_folded_pigment_papers()),
        ("fa-lemon-balm-bath-bundle", (32, 16), draw_lemon_balm_bath_bundle()),
    ]

    for name, expected_size, sprite in assets:
        check_sprite(sprite, expected_size, name)
        dest = os.path.join(target_folder, f"{name}.png")
        sprite.save(dest, format="PNG")


if __name__ == "__main__":
    main()