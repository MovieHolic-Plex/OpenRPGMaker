import math
import os
from pathlib import Path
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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {
    ramp: [hex_to_rgba(c) for c in colors]
    for ramp, colors in PALETTE_HEX.items()
}

ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for colors in PAL.values()
    for rgba in colors
}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def plot_many(img, coords, color):
    for x, y in coords:
        px(img, x, y, color)


def draw_fallen_sunflower_head():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    Y = PAL["yellow"]
    O = PAL["orange"]
    F = PAL["foliage"]
    W = PAL["wood"]
    S = PAL["soil"]
    M = PAL["moss"]

    # 1. Ground contact shadow under flattened petals and bent stem tip
    hline(img, 5, 21, 14, S[0])
    hline(img, 3, 7, 13, S[0])
    hline(img, 18, 23, 13, S[0])
    hline(img, 2, 4, 11, S[0])
    hline(img, 22, 25, 11, S[1])
    hline(img, 25, 30, 11, S[0])
    plot_many(img, [(26, 12), (27, 12), (28, 12), (29, 12)], S[0])

    # 2. Base ring of flattened yellow petals splayed along the ground
    draw.polygon(
        [(3, 4), (8, 2), (18, 2), (23, 4), (24, 9), (22, 12), (18, 13), (7, 13), (3, 11), (2, 7)],
        fill=Y[3],
        outline=Y[0],
    )

    # Back-top petals peeking behind receptacle
    draw.polygon([(6, 2), (8, 1), (10, 2), (10, 4), (6, 4)], fill=Y[4], outline=Y[0])
    px(img, 8, 2, Y[5])
    px(img, 9, 2, Y[5])

    draw.polygon([(11, 2), (13, 1), (15, 2), (15, 4), (11, 4)], fill=Y[4], outline=Y[0])
    px(img, 13, 2, Y[5])

    draw.polygon([(16, 2), (18, 1), (20, 2), (20, 4), (16, 4)], fill=Y[3], outline=Y[0])
    px(img, 18, 2, Y[4])

    # Left flattened petals (bright top-left light)
    draw.polygon([(2, 4), (5, 3), (8, 4), (7, 6), (2, 6), (1, 5)], fill=Y[4], outline=Y[0])
    hline(img, 3, 6, 4, Y[5])
    hline(img, 2, 5, 5, Y[4])

    draw.polygon([(1, 8), (3, 7), (7, 7), (7, 9), (5, 10), (2, 10), (1, 9)], fill=Y[4], outline=Y[0])
    hline(img, 3, 5, 7, Y[5])
    px(img, 2, 8, Y[5])
    hline(img, 2, 5, 9, Y[3])
    px(img, 6, 9, O[3])

    # Right flattened petals (partially shaded under stem arch)
    draw.polygon([(19, 3), (22, 3), (24, 5), (23, 6), (19, 6)], fill=Y[3], outline=Y[0])
    hline(img, 20, 22, 4, Y[4])
    hline(img, 20, 22, 5, Y[2])

    draw.polygon([(19, 8), (24, 8), (25, 10), (23, 12), (19, 11)], fill=Y[2], outline=Y[0])
    hline(img, 20, 23, 9, Y[3])
    hline(img, 20, 23, 10, O[3])
    hline(img, 20, 22, 11, Y[1])

    # Front row of overlapping flattened petals showing 3/4 ground thickness
    # Front-left petal
    draw.polygon([(3, 11), (5, 10), (8, 10), (8, 12), (7, 13), (4, 13)], fill=Y[3], outline=Y[0])
    hline(img, 4, 7, 11, Y[4])
    px(img, 4, 11, Y[5])
    hline(img, 4, 7, 12, Y[2])

    # Front-center-left petal
    draw.polygon([(7, 11), (11, 10), (11, 13), (10, 14), (7, 14), (6, 12)], fill=Y[3], outline=Y[0])
    hline(img, 8, 10, 11, Y[4])
    hline(img, 7, 10, 12, Y[3])
    hline(img, 7, 10, 13, Y[2])
    px(img, 10, 13, O[2])

    # Front-center petal
    draw.polygon([(11, 11), (15, 11), (15, 13), (14, 14), (12, 14), (11, 13)], fill=Y[3], outline=Y[0])
    hline(img, 12, 14, 11, Y[4])
    hline(img, 12, 14, 12, Y[3])
    hline(img, 12, 14, 13, Y[2])

    # Front-center-right petal
    draw.polygon([(15, 11), (19, 10), (20, 12), (19, 13), (18, 14), (16, 14), (15, 13)], fill=Y[2], outline=Y[0])
    hline(img, 16, 18, 11, Y[3])
    hline(img, 16, 19, 12, O[3])
    hline(img, 16, 18, 13, Y[1])

    # Warm shadow ring around the flower head perimeter on top of petals
    hline(img, 7, 19, 10, O[2])
    px(img, 6, 9, O[2])
    px(img, 19, 9, O[2])

    # 3. Heavy face-down seed-disk rim (3/4 front face depth)
    draw.rectangle([6, 6, 19, 9], fill=W[1], outline=W[0])
    hline(img, 7, 18, 10, W[0])
    hline(img, 7, 18, 9, W[1])
    plot_many(img, [(8, 9), (11, 9), (15, 9), (17, 9)], W[2])

    # 4. Inverted green receptacle mound & star of 7 pointed green bracts
    draw.polygon([(7, 5), (10, 3), (16, 3), (19, 5), (18, 8), (8, 8)], fill=F[3], outline=F[0])
    hline(img, 9, 14, 4, F[4])
    hline(img, 9, 13, 5, F[5])
    hline(img, 14, 17, 6, F[2])

    # Bract 1: Top-left point
    plot_many(img, [(6, 3), (7, 2), (8, 2), (6, 4)], F[0])
    plot_many(img, [(7, 3), (8, 3), (8, 4)], F[6])
    plot_many(img, [(9, 3), (9, 4), (10, 4)], F[5])

    # Bract 2: Top-center point
    plot_many(img, [(13, 1), (12, 2), (14, 2)], F[0])
    plot_many(img, [(13, 2), (13, 3)], F[6])
    plot_many(img, [(12, 3), (14, 3), (13, 4)], F[5])
    px(img, 11, 3, F[1])
    px(img, 15, 3, F[1])

    # Bract 3: Top-right point
    plot_many(img, [(19, 3), (18, 2), (17, 2), (19, 4)], F[0])
    plot_many(img, [(18, 3), (17, 3), (17, 4)], F[4])
    px(img, 18, 4, F[3])

    # Bract 4: Far-left point
    plot_many(img, [(4, 6), (5, 5), (6, 5), (5, 7), (6, 7)], F[0])
    plot_many(img, [(5, 6), (6, 6), (7, 5)], F[6])
    plot_many(img, [(7, 6), (8, 6)], F[5])
    px(img, 7, 7, F[3])

    # Bract 5: Front-left draping pointed bract
    plot_many(img, [(8, 10), (7, 9), (7, 8), (9, 10), (10, 9)], F[0])
    plot_many(img, [(8, 7), (9, 7), (8, 8)], F[5])
    plot_many(img, [(9, 8), (8, 9)], F[4])
    px(img, 9, 9, F[3])
    px(img, 10, 8, F[1])

    # Bract 6: Front-center draping pointed bract
    plot_many(img, [(13, 11), (12, 10), (14, 10), (11, 9), (15, 9)], F[0])
    plot_many(img, [(12, 7), (13, 7), (12, 8), (13, 8)], F[4])
    plot_many(img, [(14, 8), (12, 9), (13, 9), (13, 10)], F[3])
    px(img, 14, 9, F[2])

    # Bract 7: Front-right draping pointed bract
    plot_many(img, [(18, 10), (17, 10), (19, 9), (19, 8), (16, 9)], F[0])
    plot_many(img, [(16, 7), (17, 7), (16, 8)], F[3])
    plot_many(img, [(17, 8), (17, 9), (18, 8)], F[2])
    px(img, 18, 9, F[1])

    # 5. Thick bent green stem jutting sideways to the right
    # Stem collar at crown center (13..16, 5..7)
    px(img, 12, 5, F[1])
    px(img, 12, 6, F[1])
    hline(img, 13, 21, 4, F[0])
    px(img, 22, 5, F[0])
    px(img, 23, 5, F[0])

    # Upper arched segment (x=13..23)
    hline(img, 13, 20, 5, F[6])
    px(img, 13, 5, F[5])
    px(img, 21, 5, F[5])
    hline(img, 13, 22, 6, F[4])
    px(img, 14, 6, F[5])
    px(img, 15, 6, F[5])
    hline(img, 14, 20, 7, F[2])
    hline(img, 16, 20, 8, F[0])

    # Sharp elbow bend (x=21..25) & sideways lower segment jutting to x=30
    plot_many(img, [(24, 6), (25, 6), (26, 7), (27, 7), (28, 8), (29, 8), (30, 8)], F[0])
    plot_many(img, [(23, 6), (24, 7), (25, 7), (26, 8), (27, 8)], F[5])
    plot_many(img, [(21, 7), (22, 7), (23, 7), (24, 8), (25, 8), (28, 9)], F[4])
    plot_many(img, [(22, 8), (23, 8), (25, 9), (26, 9), (27, 9)], F[3])
    plot_many(img, [(21, 8), (23, 9), (24, 9), (26, 10), (27, 10), (28, 10)], F[1])
    plot_many(img, [(21, 9), (22, 9), (23, 10), (24, 10), (25, 10), (26, 11), (27, 11), (28, 11), (29, 11)], F[0])

    # Cut stalk end at right tip (x=29..30, y=9..10)
    px(img, 29, 9, M[4])
    px(img, 29, 10, M[3])
    px(img, 30, 9, F[0])
    px(img, 30, 10, F[0])

    return img


def draw_wild_mullein_rosette():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    M = PAL["midori"]
    K = PAL["moss"]
    S = PAL["soil"]

    # 1. Ground contact shadow
    hline(img, 9, 22, 15, S[0])
    hline(img, 5, 26, 14, S[0])
    hline(img, 3, 6, 13, S[0])
    hline(img, 25, 28, 13, S[0])
    hline(img, 2, 4, 11, S[0])
    hline(img, 27, 29, 11, S[0])

    # 2. Dark lower fringe (scalloped shaded older basal leaves under the silver paddles)
    fringe_lobes = [
        [(2, 9), (5, 8), (6, 11), (3, 12), (2, 10)],
        [(4, 11), (9, 10), (9, 13), (6, 13), (4, 12)],
        [(9, 11), (13, 11), (13, 14), (10, 14), (9, 13)],
        [(13, 11), (18, 11), (18, 14), (14, 14)],
        [(18, 11), (22, 11), (22, 14), (19, 14)],
        [(22, 10), (27, 11), (27, 12), (25, 13), (22, 13)],
        [(25, 8), (29, 9), (29, 10), (28, 12), (25, 11)],
    ]
    for lobe in fringe_lobes:
        draw.polygon(lobe, fill=K[1], outline=M[0])

    # Add deep scalloped shadow texture to the dark lower fringe
    plot_many(
        img,
        [
            (3, 10), (4, 11), (6, 12), (7, 13), (10, 13), (11, 14),
            (14, 13), (15, 14), (17, 13), (20, 13), (21, 14),
            (24, 12), (25, 13), (27, 11), (28, 10),
        ],
        K[0],
    )
    plot_many(
        img,
        [(5, 11), (8, 12), (12, 13), (16, 13), (19, 13), (23, 12), (26, 11)],
        M[1],
    )
    plot_many(img, [(7, 12), (11, 13), (15, 13), (20, 12), (24, 11)], K[2])

    # 3. Six broad silver-green paddle leaves pressing flat with blunt overlapping tips
    # Leaf 1: Back-left broad paddle
    draw.polygon(
        [(5, 3), (7, 1), (12, 1), (15, 3), (15, 6), (7, 6), (5, 4)],
        fill=M[6],
        outline=M[0],
    )
    hline(img, 7, 11, 2, M[7])
    hline(img, 6, 10, 3, M[7])
    hline(img, 7, 11, 4, M[6])
    hline(img, 12, 14, 4, M[5])
    hline(img, 7, 13, 5, M[5])

    # Leaf 2: Back-right broad paddle (overlaps right edge of Leaf 1)
    draw.polygon(
        [(15, 3), (18, 1), (24, 1), (26, 3), (26, 4), (24, 6), (15, 6)],
        fill=M[5],
        outline=M[0],
    )
    vline(img, 15, 2, 5, M[1])
    hline(img, 18, 23, 2, M[6])
    hline(img, 17, 22, 3, M[6])
    hline(img, 19, 23, 4, M[6])
    hline(img, 22, 25, 4, M[4])
    hline(img, 17, 23, 5, M[4])

    # Leaf 3: Far-left broad horizontal paddle (blunt tip at x=1..3, overlaps Leaf 1)
    draw.polygon(
        [(1, 6), (2, 5), (4, 4), (11, 4), (14, 6), (13, 9), (8, 10), (3, 10), (1, 8)],
        fill=M[5],
        outline=M[0],
    )
    hline(img, 4, 10, 4, M[1])
    hline(img, 3, 9, 5, M[7])
    hline(img, 2, 7, 6, M[7])
    hline(img, 8, 12, 6, M[6])
    hline(img, 3, 11, 7, M[7])  # pale silver central midrib
    px(img, 2, 7, M[6])
    hline(img, 2, 8, 8, M[5])
    hline(img, 9, 11, 8, M[4])
    hline(img, 3, 8, 9, M[3])  # 3/4 blunt front paddle thickness

    # Leaf 4: Far-right broad horizontal paddle (blunt tip at x=28..30, overlaps Leaf 2)
    draw.polygon(
        [(18, 6), (20, 4), (27, 4), (29, 5), (30, 6), (30, 8), (28, 10), (23, 10), (18, 9)],
        fill=M[4],
        outline=M[0],
    )
    hline(img, 21, 27, 4, M[1])
    hline(img, 20, 27, 5, M[5])
    hline(img, 20, 26, 6, M[5])
    hline(img, 27, 29, 6, M[4])
    hline(img, 20, 28, 7, M[6])  # central midrib
    px(img, 29, 7, M[4])
    hline(img, 21, 29, 8, M[3])
    hline(img, 23, 28, 9, M[2])  # 3/4 shaded right-front paddle thickness

    # Leaf 5: Front-left broad paddle (overlaps Leaf 3 above dark lower fringe)
    draw.polygon(
        [(5, 10), (6, 8), (10, 7), (15, 7), (15, 11), (13, 13), (7, 13), (5, 11)],
        fill=M[5],
        outline=M[0],
    )
    hline(img, 7, 11, 7, M[1])
    px(img, 6, 8, M[1])
    hline(img, 7, 12, 8, M[6])
    hline(img, 7, 11, 9, M[6])
    plot_many(img, [(12, 8), (11, 9), (10, 10), (9, 11)], M[7])  # pale midrib
    hline(img, 6, 9, 10, M[6])
    hline(img, 11, 13, 10, M[5])
    hline(img, 6, 8, 11, M[4])
    hline(img, 10, 13, 11, M[4])
    hline(img, 7, 12, 12, M[2])  # thick 3/4 rolled front edge

    # Leaf 6: Front-right broad paddle (overlaps both Leaf 5 and Leaf 4)
    draw.polygon(
        [(14, 9), (16, 7), (21, 7), (24, 8), (25, 10), (25, 11), (23, 13), (16, 13), (14, 11)],
        fill=M[4],
        outline=M[0],
    )
    hline(img, 18, 22, 7, M[1])
    vline(img, 14, 9, 11, M[0])
    px(img, 15, 8, M[1])
    hline(img, 16, 21, 8, M[5])
    hline(img, 15, 22, 9, M[5])
    plot_many(img, [(18, 8), (19, 9), (20, 10), (21, 11)], M[6])  # midrib
    hline(img, 15, 19, 10, M[4])
    hline(img, 21, 24, 10, M[4])
    hline(img, 15, 20, 11, M[3])
    hline(img, 22, 24, 11, M[3])
    hline(img, 16, 23, 12, M[2])  # thick 3/4 front face above dark fringe

    # 4. Tight upright center rosette bud (x=12..19, y=3..8)
    # Deep shadow crease around base of upright crown
    plot_many(img, [(12, 6), (12, 7), (13, 8), (14, 8), (17, 8), (18, 7), (19, 6)], M[1])
    plot_many(img, [(15, 8), (16, 8)], M[0])

    # Back upright cup leaf
    draw.polygon([(14, 4), (15, 3), (17, 3), (18, 4), (17, 6), (14, 6)], fill=M[6], outline=M[0])
    px(img, 15, 4, M[7])
    px(img, 16, 4, M[7])
    px(img, 15, 5, M[2])
    px(img, 16, 5, M[1])

    # Left upright curled baby leaf
    plot_many(img, [(13, 4), (12, 5)], M[0])
    plot_many(img, [(13, 5), (14, 5)], M[7])
    plot_many(img, [(13, 6), (14, 6)], M[6])
    px(img, 13, 7, M[4])
    px(img, 14, 7, M[3])

    # Right & front upright cupped baby leaves
    plot_many(img, [(18, 4), (19, 5)], M[0])
    plot_many(img, [(17, 5), (18, 5)], M[6])
    plot_many(img, [(15, 6), (16, 6)], M[7])
    px(img, 17, 6, M[5])
    px(img, 18, 6, M[3])
    hline(img, 15, 17, 7, M[3])
    px(img, 15, 7, M[4])

    return img


def draw_cone_scale(img, x0, y0, w, h, top_col, mid_col, low_col, border_col):
    # Draws a chunky rounded-shield pinecone scale with 3/4 top umbo highlight and front depth
    hline(img, x0 + 1, x0 + w - 2, y0, border_col)
    for dy in range(1, h - 1):
        px(img, x0, y0 + dy, border_col)
        px(img, x0 + w - 1, y0 + dy, border_col)
    hline(img, x0 + 1, x0 + w - 2, y0 + h - 1, border_col)

    if h >= 4:
        hline(img, x0 + 1, x0 + w - 2, y0 + 1, top_col)
        for dy in range(2, h - 2):
            hline(img, x0 + 1, x0 + w - 2, y0 + dy, mid_col)
        hline(img, x0 + 1, x0 + w - 2, y0 + h - 2, low_col)
    elif h == 3:
        hline(img, x0 + 1, x0 + w - 2, y0 + 1, top_col)
        hline(img, x0 + 1, x0 + w - 2, y0 + 2, border_col)


def draw_split_pinecone_sapling():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    W = PAL["wood"]
    C = PAL["cedar"]
    DW = PAL["darkwood"]
    F = PAL["foliage"]
    G = PAL["green"]
    S = PAL["soil"]
    ST = PAL["straw"]

    # 1. Ground contact shadows under sapling root base and fallen open cone
    hline(img, 5, 11, 29, S[0])
    hline(img, 6, 10, 30, S[0])
    px(img, 4, 28, S[1])

    hline(img, 12, 29, 29, DW[0])
    hline(img, 13, 28, 30, S[0])
    hline(img, 11, 13, 28, S[0])
    plot_many(img, [(29, 28), (30, 27), (30, 28)], S[0])

    # 2. Fallen open / split pinecone (x=11..30, y=16..29)
    # Deep dark interior cavity of the open cone
    draw.polygon(
        [(12, 20), (15, 17), (26, 17), (29, 20), (30, 24), (28, 28), (13, 28), (11, 24)],
        fill=DW[0],
        outline=W[0],
    )

    # Back/top row of flaring open scales (split gap at x=19..20)
    draw_cone_scale(img, 12, 17, 5, 4, C[5], W[5], W[3], W[0])
    draw_cone_scale(img, 15, 16, 5, 5, C[6], C[4], W[4], W[0])
    px(img, 16, 17, C[6])
    px(img, 17, 17, C[5])

    # Right of split cleft: upper flaring scales
    draw_cone_scale(img, 21, 16, 5, 5, C[5], C[4], W[3], W[0])
    draw_cone_scale(img, 25, 17, 5, 5, C[4], W[4], W[3], W[0])

    # Central split cleft cavity (x=19..21, y=17..25) where cone cracked open
    vline(img, 19, 18, 24, DW[0])
    vline(img, 20, 17, 25, DW[0])
    px(img, 21, 19, DW[1])
    px(img, 19, 22, DW[1])
    # Tiny pale winged pine seed visible inside the split cone cleft
    px(img, 20, 21, C[6])
    px(img, 20, 22, C[4])

    # Middle row of broad 3/4 front-facing brown scales
    # Left basal rosette scale
    draw_cone_scale(img, 11, 20, 4, 5, C[5], W[5], W[2], W[0])
    # Prime front-left broad scale
    draw_cone_scale(img, 14, 20, 5, 5, C[6], W[5], W[3], W[0])
    px(img, 17, 21, C[4])
    px(img, 17, 22, W[4])

    # Prime front-right broad scale (right of split)
    draw_cone_scale(img, 21, 20, 5, 5, C[5], W[4], W[2], W[0])
    px(img, 22, 21, C[6])
    # Apex right scale
    draw_cone_scale(img, 25, 21, 6, 5, C[4], W[4], W[2], W[0])
    px(img, 29, 22, W[3])

    # Bottom row of shaded scales pressing into the ground
    draw_cone_scale(img, 12, 24, 5, 5, W[5], W[3], W[1], W[0])
    draw_cone_scale(img, 16, 24, 5, 5, C[4], W[3], W[1], W[0])
    draw_cone_scale(img, 21, 24, 5, 5, W[4], W[2], W[1], W[0])
    draw_cone_scale(img, 25, 25, 5, 4, W[3], W[2], W[1], W[0])

    # Re-carve dark split crevice notch at bottom-center so the split reads top-to-bottom
    px(img, 20, 24, DW[0])
    px(img, 20, 25, DW[0])

    # 3. Sapling woody stem rising beside the left end of the fallen cone
    # Root flare (y=27..29, x=5..10)
    plot_many(img, [(5, 29), (6, 28), (10, 28), (10, 29)], W[0])
    plot_many(img, [(6, 29), (7, 28), (7, 27)], C[3])
    plot_many(img, [(7, 29), (8, 29), (8, 28)], W[3])
    plot_many(img, [(9, 29), (9, 28)], W[2])

    # Lower shoot stem (y=18..27, x=7..10)
    for y in range(22, 28):
        px(img, 7, y, W[0])
        px(img, 8, y, C[4] if y % 2 == 0 else W[5])
        px(img, 9, y, W[3])
        px(img, 10, y, W[0])
    for y in range(18, 22):
        px(img, 8, y, W[0])
        px(img, 9, y, C[4] if y % 2 == 1 else W[5])
        px(img, 10, y, W[2])
        px(img, 11, y, W[0])

    # 4. Lower Tier of Green Needles (x=1..23, y=11..19), spreading above the cone's scales
    # Subtle shadow cast by overhanging needle tips onto top-left pinecone scales
    plot_many(img, [(13, 18), (16, 18), (17, 18), (21, 17)], W[2])

    # Solid dark foliage base of Lower Tier
    draw.polygon(
        [(2, 15), (4, 12), (10, 11), (17, 11), (22, 14), (21, 17), (15, 19), (6, 19), (2, 17)],
        fill=F[2],
        outline=F[0],
    )

    # Radiating outer spiky needle clusters (outlined in F[0])
    # Left spreading needle spikes
    plot_many(img, [(1, 14), (1, 16), (2, 13), (2, 18), (3, 12), (4, 19)], F[0])
    hline(img, 2, 8, 14, F[6])
    hline(img, 3, 9, 13, F[6])
    hline(img, 5, 11, 12, F[5])
    hline(img, 2, 7, 15, F[5])
    hline(img, 2, 6, 16, F[4])
    hline(img, 3, 6, 17, F[3])

    # Right spreading needle spikes reaching out ABOVE the pinecone's broad scales
    plot_many(img, [(20, 12), (22, 13), (23, 15), (22, 16), (20, 17), (18, 18)], F[0])
    hline(img, 12, 18, 12, F[4])
    hline(img, 13, 20, 13, F[5])
    px(img, 21, 13, F[4])
    hline(img, 12, 21, 14, F[4])
    px(img, 22, 14, F[0])
    hline(img, 13, 22, 15, F[3])
    hline(img, 14, 21, 16, F[2])
    hline(img, 15, 19, 17, F[1])

    # Top plane highlight tufts of Lower Tier
    plot_many(img, [(6, 12), (7, 12), (9, 12), (8, 13), (10, 13), (11, 13)], F[6])
    plot_many(img, [(12, 13), (14, 13), (15, 14), (7, 14)], G[4])

    # Front drooping needle tufts of Lower Tier (3/4 front depth & spiky silhouette)
    # Carve crisp dark notches between front drooping needle clusters
    plot_many(img, [(5, 18), (6, 19), (9, 19), (10, 18), (13, 19), (14, 18), (17, 18)], F[0])
    # Front-left tuft
    plot_many(img, [(4, 16), (5, 16), (6, 15)], F[4])
    plot_many(img, [(4, 17), (5, 17), (6, 17)], F[3])
    px(img, 4, 18, F[2])
    # Front-center-left tuft
    plot_many(img, [(7, 15), (8, 15), (9, 15)], F[5])
    plot_many(img, [(7, 16), (8, 16), (9, 16)], F[4])
    plot_many(img, [(7, 17), (8, 17), (8, 18)], F[3])
    plot_many(img, [(7, 18), (9, 17)], F[2])
    px(img, 8, 19, F[0])
    # Front-center-right tuft
    plot_many(img, [(11, 15), (12, 15), (13, 15)], F[4])
    plot_many(img, [(11, 16), (12, 16), (13, 16)], F[3])
    plot_many(img, [(11, 17), (12, 17), (12, 18)], F[2])
    px(img, 11, 18, F[1])
    px(img, 12, 19, F[0])
    # Front-right tuft overlapping above the cone's top-left scale
    plot_many(img, [(15, 15), (16, 15)], F[3])
    plot_many(img, [(15, 16), (16, 16), (17, 16)], F[2])
    plot_many(img, [(15, 17), (16, 17)], F[1])
    px(img, 16, 18, F[0])

    # 5. Visible woody mid-stem segment rising between Lower Tier and Upper Tier (y=8..13, x=9..12)
    px(img, 9, 13, F[1])
    px(img, 12, 13, F[1])
    for y in range(9, 13):
        px(img, 9, y, W[0])
        px(img, 10, y, C[4])
        px(img, 11, y, W[3])
        px(img, 12, y, W[0])
    # Shadow directly under Upper Tier collar
    px(img, 10, 9, W[3])
    px(img, 11, 9, W[1])

    # 6. Upper Tier of Green Needles (x=3..20, y=2..9)
    draw.polygon(
        [(3, 6), (5, 3), (9, 2), (14, 2), (18, 4), (20, 6), (18, 8), (14, 8), (8, 8), (4, 8)],
        fill=F[3],
        outline=F[0],
    )

    # Upper Tier outer needle spikes
    plot_many(img, [(3, 4), (2, 6), (3, 8), (6, 2), (15, 2), (19, 4), (20, 6), (19, 8)], F[0])

    # Bright sunlit top-left needle clusters on Upper Tier
    hline(img, 6, 10, 3, F[6])
    hline(img, 4, 10, 4, F[6])
    hline(img, 3, 9, 5, F[5])
    px(img, 5, 5, F[6])
    px(img, 6, 5, F[6])
    hline(img, 3, 8, 6, F[5])
    hline(img, 4, 7, 7, F[4])

    # Right-side spreading needles on Upper Tier (also spreading above the cone column)
    hline(img, 12, 15, 3, F[5])
    hline(img, 12, 18, 4, F[4])
    hline(img, 12, 18, 5, F[4])
    px(img, 14, 4, G[4])
    hline(img, 13, 19, 6, F[3])
    hline(img, 13, 18, 7, F[2])

    # Front needle tufts of Upper Tier (leaving x=9..12 at y=9..12 open so mid-stem shows clearly)
    # Front-left hanging tuft (x=5..8, y=7..9)
    plot_many(img, [(5, 9), (7, 9), (8, 9)], F[0])
    px(img, 6, 8, F[3])
    px(img, 7, 8, F[3])
    px(img, 6, 9, F[0])
    px(img, 5, 8, F[2])

    # Center front short needle collar at y=7..8 above stem
    plot_many(img, [(9, 6), (10, 6)], F[5])
    plot_many(img, [(11, 6), (12, 6)], F[4])
    plot_many(img, [(8, 7), (9, 7)], F[3])
    plot_many(img, [(10, 7), (11, 7), (12, 7)], F[2])
    hline(img, 9, 12, 8, F[0])

    # Front-right hanging tuft (x=13..17, y=7..9)
    plot_many(img, [(14, 8), (15, 8), (16, 8)], F[2])
    px(img, 17, 8, F[1])
    plot_many(img, [(13, 9), (14, 9), (15, 9), (16, 9), (17, 9)], F[0])
    px(img, 15, 8, F[2])

    # 7. Upright apical pine shoot bud ("candle") crowning the Upper Tier (x=9..12, y=1..5)
    plot_many(img, [(10, 1), (11, 1), (9, 2), (12, 2), (9, 3), (12, 3)], W[0])
    px(img, 10, 2, ST[5])
    px(img, 11, 2, C[5])
    px(img, 10, 3, C[6])
    px(img, 11, 3, C[4])
    px(img, 10, 4, C[5])
    px(img, 11, 4, W[4])
    px(img, 9, 4, F[5])
    px(img, 12, 4, F[2])
    px(img, 10, 5, F[6])
    px(img, 11, 5, F[4])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGB:
                x = idx % img.width
                y = idx // img.width
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in locked palette"
                )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite contains no opaque pixels")


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory in sys.argv[1]")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-fallen-sunflower-head", (32, 16), draw_fallen_sunflower_head()),
        ("fa-wild-mullein-rosette", (32, 16), draw_wild_mullein_rosette()),
        ("fa-split-pinecone-sapling", (32, 32), draw_split_pinecone_sapling()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()