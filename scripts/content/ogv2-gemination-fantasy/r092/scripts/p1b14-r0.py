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
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def px(draw, x, y, color):
    draw.point((x, y), fill=color)


def hline(draw, x0, x1, y, color):
    draw.line([(x0, y), (x1, y)], fill=color)


def vline(draw, x, y0, y1, color):
    draw.line([(x, y0), (x, y1)], fill=color)


def rect(draw, x0, y0, x1, y1, color):
    draw.rectangle([x0, y0, x1, y1], fill=color)


def poly(draw, pts, color):
    draw.polygon(pts, fill=color)


def row_pixels(draw, x0, y, colors):
    for i, c in enumerate(colors):
        if c is not None:
            draw.point((x0 + i, y), fill=c)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    pixels = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette RGB ({r}, {g}, {b}) at ({x}, {y})"
                )


def draw_lamp_lily_pad():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    C = PAL["cha"]
    Y = PAL["yellow"]
    O = PAL["orange"]
    SH0 = PAL["asphalt"][0]
    SH1 = PAL["pavement"][0]

    # Soft opaque ground contact shadow
    hline(d, 10, 21, 15, SH1)
    hline(d, 13, 18, 15, SH0)
    hline(d, 6, 25, 14, SH1)
    hline(d, 8, 23, 14, SH0)
    hline(d, 4, 7, 13, SH1)
    hline(d, 24, 27, 13, SH1)

    # Low round bronze foot (x=9..22, y=11..14)
    hline(d, 11, 20, 14, C[0])
    px(d, 9, 13, C[0])
    px(d, 10, 13, C[0])
    px(d, 21, 13, C[0])
    px(d, 22, 13, C[0])
    px(d, 9, 12, C[0])
    px(d, 22, 12, C[0])
    row_pixels(d, 11, 13, [C[3], C[5], C[6], C[5], C[4], C[3], C[3], C[2], C[1], C[1]])
    row_pixels(
        d, 10, 12, [C[2], C[4], C[5], C[4], C[3], C[2], C[2], C[2], C[1], C[1], C[1], C[1]]
    )

    # Back-center bronze lily pad (x=9..22, y=3..9) with upturned top-center notch
    hline(d, 13, 18, 3, C[0])
    row_pixels(d, 11, 4, [C[0], C[5], C[7], C[2], C[1], C[1], C[2], C[5], C[3], C[0]])
    row_pixels(
        d,
        9,
        5,
        [C[0], C[5], C[6], C[5], C[4], C[2], C[1], C[2], C[3], C[4], C[4], C[3], C[2], C[0]],
    )
    row_pixels(
        d,
        9,
        6,
        [C[0], C[5], C[6], C[5], C[4], C[3], C[2], C[2], C[3], C[4], C[4], C[3], C[2], C[0]],
    )
    row_pixels(
        d,
        9,
        7,
        [C[0], C[4], C[5], C[4], C[3], C[3], C[2], C[3], C[3], C[4], C[3], C[2], C[2], C[0]],
    )
    row_pixels(d, 10, 8, [C[0]] + [C[2]] * 10 + [C[0]])
    hline(d, 11, 20, 9, C[0])

    # Left overlapping bronze lily pad (x=1..14, y=5..12) with upturned left notch
    hline(d, 2, 4, 5, C[0])
    hline(d, 6, 11, 5, C[0])
    row_pixels(
        d, 1, 6, [C[0], C[6], C[7], C[2], C[1], C[5], C[6], C[6], C[5], C[5], C[4], C[0]]
    )
    row_pixels(
        d,
        1,
        7,
        [C[0], C[6], C[5], C[2], C[3], C[4], C[5], C[6], C[5], C[4], C[5], C[4], C[3], C[0]],
    )
    row_pixels(
        d,
        1,
        8,
        [C[0], C[5], C[4], C[2], C[1], C[2], C[3], C[4], C[5], C[3], C[4], C[4], C[3], C[0]],
    )
    row_pixels(
        d,
        2,
        9,
        [C[0], C[5], C[4], C[3], C[2], C[3], C[4], C[5], C[4], C[3], C[4], C[3], C[0]],
    )
    row_pixels(
        d,
        2,
        10,
        [C[0], C[4], C[6], C[6], C[5], C[5], C[6], C[5], C[4], C[4], C[3], C[2], C[0]],
    )
    row_pixels(
        d,
        2,
        11,
        [C[0], C[0], C[3], C[4], C[3], C[3], C[2], C[2], C[2], C[1], C[1], C[0], C[0]],
    )
    hline(d, 4, 12, 12, C[0])

    # Right overlapping bronze lily pad (x=15..30, y=5..12) with upturned right notch
    hline(d, 19, 25, 5, C[0])
    hline(d, 27, 29, 5, C[0])
    row_pixels(
        d,
        18,
        6,
        [C[0], C[5], C[5], C[4], C[4], C[5], C[4], C[3], C[1], C[2], C[6], C[5], C[0]],
    )
    row_pixels(
        d,
        16,
        7,
        [
            C[0],
            C[5],
            C[5],
            C[4],
            C[5],
            C[3],
            C[4],
            C[4],
            C[3],
            C[2],
            C[2],
            C[4],
            C[5],
            C[3],
            C[0],
        ],
    )
    row_pixels(
        d,
        15,
        8,
        [
            C[0],
            C[5],
            C[4],
            C[4],
            C[3],
            C[4],
            C[3],
            C[3],
            C[2],
            C[1],
            C[2],
            C[3],
            C[4],
            C[2],
            C[2],
            C[0],
        ],
    )
    row_pixels(
        d,
        15,
        9,
        [
            C[0],
            C[4],
            C[5],
            C[4],
            C[3],
            C[4],
            C[3],
            C[3],
            C[2],
            C[2],
            C[3],
            C[4],
            C[3],
            C[2],
            C[0],
        ],
    )
    row_pixels(
        d,
        16,
        10,
        [C[0], C[4], C[5], C[5], C[4], C[4], C[4], C[3], C[3], C[4], C[3], C[2], C[1], C[0]],
    )
    row_pixels(
        d,
        16,
        11,
        [C[0], C[0], C[2], C[3], C[2], C[2], C[2], C[1], C[1], C[1], C[1], C[1], C[0], C[0]],
    )
    hline(d, 18, 27, 12, C[0])

    # Warm oil reflections near the three wicks
    px(d, 6, 7, Y[2])
    px(d, 15, 6, Y[2])
    px(d, 25, 7, Y[2])

    # Stout golden Flame 1 (left upturned outer notch: x=2..6, y=1..6)
    px(d, 4, 1, Y[0])
    row_pixels(d, 3, 2, [Y[0], Y[4], Y[0]])
    row_pixels(d, 2, 3, [Y[0], Y[4], Y[5], Y[3], Y[0]])
    row_pixels(d, 2, 4, [Y[0], Y[4], Y[5], Y[4], Y[0]])
    row_pixels(d, 2, 5, [Y[0], Y[3], Y[5], O[3], Y[0]])
    row_pixels(d, 3, 6, [Y[0], O[3], Y[0]])

    # Stout golden Flame 2 (center upturned outer notch: x=13..18, y=0..5)
    hline(d, 15, 16, 0, Y[0])
    row_pixels(d, 14, 1, [Y[0], Y[4], Y[3], Y[0]])
    row_pixels(d, 13, 2, [Y[0], Y[4], Y[5], Y[4], Y[3], Y[0]])
    row_pixels(d, 13, 3, [Y[0], Y[4], Y[5], Y[5], Y[4], Y[0]])
    row_pixels(d, 13, 4, [Y[0], Y[3], Y[5], Y[4], O[3], Y[0]])
    row_pixels(d, 14, 5, [Y[0], O[3], O[2], Y[0]])

    # Stout golden Flame 3 (right upturned outer notch: x=25..29, y=1..6)
    px(d, 27, 1, Y[0])
    row_pixels(d, 26, 2, [Y[0], Y[4], Y[0]])
    row_pixels(d, 25, 3, [Y[0], Y[4], Y[5], Y[3], Y[0]])
    row_pixels(d, 25, 4, [Y[0], Y[4], Y[5], Y[4], Y[0]])
    row_pixels(d, 25, 5, [Y[0], Y[3], Y[5], O[3], Y[0]])
    row_pixels(d, 26, 6, [Y[0], O[3], Y[0]])

    return img


def draw_badger_statue():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    S = PAL["stone"]
    K = PAL["kuro"]
    I = PAL["ibushi"]
    M = PAL["moss"]
    W = PAL["wood"]
    SH0 = PAL["asphalt"][0]
    SH1 = PAL["pavement"][0]

    # Soft opaque ground contact shadow
    hline(d, 5, 27, 30, SH1)
    hline(d, 8, 25, 30, SH0)
    hline(d, 3, 29, 29, SH1)
    hline(d, 4, 28, 29, SH0)
    vline(d, 28, 24, 28, SH0)
    vline(d, 29, 25, 28, SH1)

    # Rectangular stone base (3/4 top plane y=19..24, front vertical face y=25..28)
    hline(d, 5, 25, 19, S[0])
    px(d, 4, 20, S[0])
    px(d, 26, 20, S[0])
    vline(d, 3, 21, 28, S[0])
    vline(d, 27, 21, 28, S[0])
    hline(d, 3, 27, 28, S[0])

    # Base top deck fill
    hline(d, 5, 12, 20, S[6])
    hline(d, 13, 20, 20, S[5])
    hline(d, 21, 25, 20, S[4])
    for y in range(21, 24):
        hline(d, 4, 11, y, S[5])
        hline(d, 12, 20, y, S[4])
        hline(d, 21, 26, y, S[3])
    px(d, 5, 21, S[6])
    px(d, 6, 21, S[6])

    # Cast shadow on stone deck around statue footprint
    rect(d, 7, 21, 24, 23, S[2])
    rect(d, 8, 22, 23, 23, S[1])

    # Base top-front horizontal bevel highlight
    hline(d, 4, 12, 24, S[6])
    hline(d, 13, 20, 24, S[5])
    hline(d, 21, 26, 24, S[4])

    # Base front vertical face with carved masonry lines
    hline(d, 4, 11, 25, S[4])
    hline(d, 12, 19, 25, S[3])
    hline(d, 20, 26, 25, S[2])

    hline(d, 4, 10, 26, S[3])
    hline(d, 11, 18, 26, S[2])
    hline(d, 19, 26, 26, S[1])

    hline(d, 4, 10, 27, S[3])
    hline(d, 11, 18, 27, S[2])
    hline(d, 19, 26, 27, S[1])
    px(d, 5, 27, S[4])
    px(d, 6, 27, S[4])
    vline(d, 9, 25, 27, S[2])
    vline(d, 20, 25, 27, S[1])

    # Blunt black-granite tail joined to right side of rectangular stone base (x=22..26, y=18..23)
    poly(d, [(22, 18), (24, 18), (26, 20), (26, 22), (25, 23), (22, 23)], K[0])
    row_pixels(d, 22, 19, [K[3], K[4], K[4]])
    row_pixels(d, 22, 20, [K[3], K[4], K[3], K[2]])
    row_pixels(d, 22, 21, [K[2], K[3], K[3], K[2]])
    row_pixels(d, 22, 22, [K[1], K[2], K[2], K[1]])
    px(d, 24, 24, S[3])
    px(d, 25, 24, S[2])

    # Broad seated haunches & torso silhouette (black granite)
    poly(
        d,
        [
            (8, 8),
            (21, 8),
            (22, 10),
            (22, 15),
            (23, 16),
            (23, 22),
            (22, 23),
            (7, 23),
            (6, 22),
            (6, 16),
            (7, 15),
            (7, 10),
        ],
        K[0],
    )

    # Left broad haunch shading (top-left lit)
    rect(d, 7, 16, 11, 22, K[2])
    rect(d, 7, 16, 10, 19, K[4])
    px(d, 8, 17, K[5])
    px(d, 9, 17, K[5])
    px(d, 8, 18, K[5])
    px(d, 7, 20, K[3])
    px(d, 8, 20, K[3])
    px(d, 9, 20, K[3])

    # Right broad haunch shading (darker right side)
    rect(d, 18, 16, 22, 22, K[1])
    rect(d, 19, 16, 21, 19, K[2])
    px(d, 20, 17, K[3])
    px(d, 21, 17, K[3])
    px(d, 20, 18, K[3])

    # Broad upper shoulders
    rect(d, 8, 9, 12, 14, K[4])
    px(d, 9, 9, K[5])
    px(d, 10, 9, K[5])
    px(d, 9, 10, K[6])
    px(d, 10, 10, K[5])
    px(d, 8, 10, K[5])

    rect(d, 17, 9, 21, 14, K[2])
    px(d, 19, 9, K[3])
    px(d, 20, 9, K[3])
    px(d, 20, 10, K[3])
    vline(d, 21, 11, 14, K[1])

    # Pale granite chest & belly joined down to stone base (x=11..19, y=10..22)
    rect(d, 12, 10, 18, 22, I[5])
    vline(d, 11, 13, 21, I[5])
    vline(d, 19, 13, 21, I[4])
    rect(d, 12, 10, 15, 20, I[6])
    px(d, 13, 11, I[7])
    px(d, 14, 11, I[7])
    px(d, 12, 12, I[7])
    px(d, 13, 12, I[7])
    rect(d, 17, 11, 18, 21, I[4])
    hline(d, 13, 17, 10, I[3])
    hline(d, 13, 17, 19, I[3])
    hline(d, 12, 18, 22, I[2])
    hline(d, 12, 18, 23, K[0])

    # Carved hind feet joined to rectangular stone base
    rect(d, 8, 21, 12, 23, K[0])
    row_pixels(d, 9, 21, [K[5], K[4], K[4]])
    row_pixels(d, 9, 22, [K[4], K[1], K[3]])

    rect(d, 18, 21, 22, 23, K[0])
    row_pixels(d, 19, 21, [K[3], K[3], K[2]])
    row_pixels(d, 19, 22, [K[2], K[1], K[2]])

    # Single pear hugged to pale chest (x=12..18, y=11..19)
    px(d, 15, 11, W[0])
    px(d, 16, 11, W[3])
    hline(d, 14, 16, 12, M[0])
    px(d, 15, 12, W[2])
    row_pixels(d, 13, 13, [M[0], M[5], M[4], M[3], M[0]])
    row_pixels(d, 13, 14, [M[0], M[5], M[4], M[3], M[0]])
    row_pixels(d, 12, 15, [M[0], M[4], M[5], M[4], M[3], M[2], M[0]])
    row_pixels(d, 12, 16, [M[0], M[4], M[5], M[4], M[3], M[2], M[0]])
    row_pixels(d, 12, 17, [M[0], M[3], M[4], M[3], M[2], M[1], M[0]])
    row_pixels(d, 13, 18, [M[0], M[2], M[2], M[1], M[0]])
    hline(d, 14, 16, 19, M[0])

    # Black-granite forearms & clawed paws wrapping inward to hug the pear
    # Left arm & paw
    poly(d, [(7, 12), (10, 12), (13, 14), (13, 16), (11, 17), (8, 17), (7, 15)], K[0])
    row_pixels(d, 8, 13, [K[5], K[5], K[4]])
    row_pixels(d, 8, 14, [K[4], K[5], K[4], K[4], K[3]])
    row_pixels(d, 8, 15, [K[3], K[4], K[4], K[5], K[4]])
    row_pixels(d, 8, 16, [K[2], K[3], K[2], K[1], K[3]])

    # Right arm & paw
    poly(
        d, [(19, 12), (22, 12), (22, 15), (21, 17), (18, 17), (17, 16), (17, 14)], K[0]
    )
    row_pixels(d, 19, 13, [K[3], K[3], K[2]])
    row_pixels(d, 18, 14, [K[3], K[3], K[3], K[2]])
    row_pixels(d, 18, 15, [K[4], K[3], K[2], K[2]])
    row_pixels(d, 18, 16, [K[3], K[1], K[2], K[1]])

    # 3/4 Top-down badger head (ears, domed top skull, striped face, blunt snout)
    # Left & right rounded badger ears
    rect(d, 9, 2, 11, 4, K[0])
    px(d, 10, 3, K[5])
    px(d, 10, 4, I[6])
    px(d, 11, 3, I[6])

    rect(d, 19, 2, 21, 4, K[0])
    px(d, 20, 3, K[3])
    px(d, 20, 4, I[5])
    px(d, 19, 3, I[5])

    # Head silhouette
    hline(d, 12, 18, 2, K[0])
    vline(d, 9, 4, 7, K[0])
    vline(d, 21, 4, 7, K[0])
    px(d, 10, 8, K[0])
    px(d, 20, 8, K[0])
    px(d, 11, 9, K[0])
    px(d, 12, 9, K[0])
    px(d, 18, 9, K[0])
    px(d, 19, 9, K[0])
    hline(d, 13, 17, 10, K[0])

    # Top skull & striped badger face fill
    row_pixels(d, 11, 3, [K[5], K[5], K[4], I[7], I[7], I[6], K[4], K[4], K[3]])
    row_pixels(d, 10, 4, [K[4], K[5], K[4], K[3], I[7], I[7], I[6], K[3], K[3], K[2], K[2]])
    row_pixels(d, 10, 5, [I[6], K[4], K[3], K[2], I[6], I[6], I[5], K[2], K[2], K[1], I[5]])
    row_pixels(d, 10, 6, [I[6], K[3], K[0], K[2], I[6], I[6], I[5], K[2], K[0], K[1], I[5]])
    row_pixels(d, 10, 7, [I[5], I[6], K[4], K[2], I[6], I[5], I[5], K[1], K[3], I[5], I[4]])
    row_pixels(d, 11, 8, [I[5], I[5], K[2], I[6], K[3], K[2], K[1], I[4], I[4]])
    row_pixels(d, 13, 9, [I[4], K[4], K[1], K[1], I[3]])

    return img


def draw_peaked_robe_rack():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    W = PAL["wood"]
    O = PAL["orange"]
    R = PAL["maple"]
    SH0 = PAL["asphalt"][0]
    SH1 = PAL["pavement"][0]

    # Soft opaque ground contact shadow under wooden feet & rack
    rect(d, 5, 44, 12, 46, SH1)
    rect(d, 6, 44, 11, 45, SH0)
    rect(d, 19, 44, 26, 46, SH1)
    rect(d, 20, 44, 25, 45, SH0)
    rect(d, 11, 42, 20, 43, SH1)
    hline(d, 13, 18, 42, SH0)

    # Lower wooden stretcher bar & central upright base
    vline(d, 14, 38, 40, W[0])
    vline(d, 17, 38, 40, W[0])
    px(d, 15, 38, W[2])
    px(d, 16, 38, W[1])
    px(d, 15, 39, W[3])
    px(d, 16, 39, W[2])

    hline(d, 11, 20, 39, W[0])
    hline(d, 11, 16, 40, W[4])
    hline(d, 17, 20, 40, W[3])
    hline(d, 11, 16, 41, W[2])
    hline(d, 17, 20, 41, W[1])
    hline(d, 11, 20, 42, W[0])

    # Two 3/4 projecting wooden trestle feet below the hem
    # Left wooden foot (x=6..11, y=38..45)
    vline(d, 6, 38, 44, W[0])
    vline(d, 11, 38, 44, W[0])
    hline(d, 6, 11, 45, W[0])
    row_pixels(d, 7, 38, [W[2], W[2], W[1], W[1]])
    row_pixels(d, 7, 39, [W[3], W[3], W[2], W[2]])
    row_pixels(d, 7, 40, [W[5], W[6], W[5], W[4]])
    row_pixels(d, 7, 41, [W[5], W[6], W[5], W[4]])
    row_pixels(d, 7, 42, [W[6], W[6], W[5], W[4]])
    row_pixels(d, 7, 43, [W[4], W[3], W[3], W[2]])
    row_pixels(d, 7, 44, [W[3], W[2], W[2], W[1]])

    # Right wooden foot (x=20..25, y=38..45)
    vline(d, 20, 38, 44, W[0])
    vline(d, 25, 38, 44, W[0])
    hline(d, 20, 25, 45, W[0])
    row_pixels(d, 21, 38, [W[1], W[1], W[1], W[1]])
    row_pixels(d, 21, 39, [W[2], W[2], W[1], W[1]])
    row_pixels(d, 21, 40, [W[4], W[5], W[4], W[3]])
    row_pixels(d, 21, 41, [W[4], W[5], W[4], W[3]])
    row_pixels(d, 21, 42, [W[5], W[5], W[4], W[3]])
    row_pixels(d, 21, 43, [W[3], W[2], W[2], W[1]])
    row_pixels(d, 21, 44, [W[2], W[2], W[1], W[1]])

    # Protruding horizontal T-shaped wooden crossbar ends
    # Left T-bar tip (x=1..3, y=6..10)
    hline(d, 1, 3, 6, W[0])
    hline(d, 1, 3, 10, W[0])
    vline(d, 1, 6, 10, W[0])
    row_pixels(d, 2, 7, [W[6], W[5]])
    row_pixels(d, 2, 8, [W[5], W[4]])
    row_pixels(d, 2, 9, [W[3], W[2]])

    # Right T-bar tip (x=28..30, y=6..10)
    hline(d, 28, 30, 6, W[0])
    hline(d, 28, 30, 10, W[0])
    vline(d, 30, 6, 10, W[0])
    row_pixels(d, 28, 7, [W[5], W[4]])
    row_pixels(d, 28, 8, [W[4], W[3]])
    row_pixels(d, 28, 9, [W[2], W[1]])

    # Peaked central T-rack finial & inner collar wooden post (x=12..19, y=1..11)
    hline(d, 15, 16, 1, W[0])
    row_pixels(d, 14, 2, [W[0], W[6], W[4], W[0]])
    row_pixels(d, 13, 3, [W[0], W[6], W[5], W[4], W[3], W[0]])
    row_pixels(d, 12, 4, [W[0], W[5], W[6], W[4], W[3], W[2], W[2], W[0]])
    row_pixels(d, 12, 5, [W[0], W[3], W[4], W[3], W[2], W[2], W[1], W[0]])
    row_pixels(d, 13, 6, [W[4], W[5], W[4], W[3], W[3], W[2]])
    row_pixels(d, 13, 7, [W[3], W[4], W[3], W[2], W[2], W[1]])
    for y in range(8, 12):
        row_pixels(d, 13, y, [O[1], W[3], W[4], W[2], W[1], O[1]])

    # Saffron temple robe: 3/4 top shoulder & square-sleeve drape deck (y=4..11)
    px(d, 11, 4, O[0])
    px(d, 20, 4, O[0])
    hline(d, 4, 10, 5, O[0])
    px(d, 11, 5, O[5])
    px(d, 20, 5, O[3])
    hline(d, 21, 27, 5, O[0])

    vline(d, 3, 6, 24, O[0])
    vline(d, 28, 6, 24, O[0])

    # Left shoulder/sleeve top plane (x=4..12, y=6..10)
    row_pixels(d, 4, 6, [O[4], O[5], O[5], O[5], O[5], O[5], O[5], O[5], O[4]])
    row_pixels(d, 4, 7, [O[5], O[5], O[5], O[4], O[5], O[5], O[5], O[5], O[4]])
    row_pixels(d, 4, 8, [O[5], O[5], O[5], O[4], O[5], O[5], O[5], O[5], O[4]])
    row_pixels(d, 4, 9, [O[5], O[5], O[4], O[4], O[5], O[5], O[4], O[5], O[5]])
    row_pixels(d, 4, 10, [O[4], O[4], O[4], O[3], O[4], O[4], O[4], O[4], O[5]])

    # Right shoulder/sleeve top plane (x=19..27, y=6..10)
    row_pixels(d, 19, 6, [O[4], O[4], O[3], O[3], O[3], O[3], O[3], O[3], O[2]])
    row_pixels(d, 19, 7, [O[4], O[4], O[4], O[4], O[4], O[3], O[4], O[3], O[3]])
    row_pixels(d, 19, 8, [O[4], O[4], O[4], O[4], O[4], O[3], O[4], O[3], O[3]])
    row_pixels(d, 19, 9, [O[4], O[4], O[3], O[4], O[3], O[3], O[3], O[3], O[2]])
    row_pixels(d, 19, 10, [O[4], O[3], O[3], O[3], O[3], O[2], O[3], O[2], O[2]])

    # Left spread square sleeve hanging face (x=4..9, y=11..25)
    for y in range(11, 23):
        row_pixels(d, 4, y, [O[5], O[4], O[3], O[4], O[3], O[2]])
    row_pixels(d, 4, 23, [O[4], O[3], O[2], O[3], O[2], O[1]])
    row_pixels(d, 4, 24, [O[3], O[2], O[2], O[2], O[1], O[1]])
    hline(d, 3, 9, 25, O[0])
    vline(d, 9, 17, 25, O[0])

    # Right spread square sleeve hanging face (x=22..27, y=11..25)
    for y in range(11, 23):
        row_pixels(d, 22, y, [O[2], O[3], O[2], O[3], O[2], O[1]])
    row_pixels(d, 22, 23, [O[2], O[3], O[2], O[2], O[1], O[1]])
    row_pixels(d, 22, 24, [O[1], O[2], O[1], O[2], O[1], O[1]])
    hline(d, 22, 28, 25, O[0])
    vline(d, 22, 17, 25, O[0])

    # Upper chest & overlapping 3D monastic collar lapels (x=10..21, y=11..20)
    for y in range(11, 21):
        row_pixels(
            d, 10, y, [O[4], O[4], O[4], O[4], O[4], O[3], O[3], O[3], O[3], O[2], O[2], O[2]]
        )
    vline(d, 10, 18, 20, O[0])
    vline(d, 21, 18, 20, O[0])

    # Right inner collar lapel folding under left lapel
    poly(d, [(18, 8), (20, 8), (17, 14), (15, 13)], O[3])
    draw_pts_r = [(18, 8), (17, 10), (16, 11), (15, 12)]
    for x_p, y_p in draw_pts_r:
        px(d, x_p, y_p, O[4])
        px(d, x_p + 1, y_p + 1, O[1])

    # Left outer collar lapel crossing over chest
    for i in range(9):
        lx = 12 + (i * 5) // 8
        ly = 8 + i
        px(d, lx, ly, O[4])
        px(d, lx + 1, ly, O[5])
        px(d, lx + 2, ly, O[1])

    # Lower saffron robe skirt (x=8..23, y=25..38) with rich vertical folds & 3D wavy hem
    for y in range(25, 37):
        if y < 30:
            px(d, 9, y, O[0])
            px(d, 22, y, O[0])
            c_hi = O[5] if y < 34 else O[4]
            row_pixels(
                d,
                10,
                y,
                [c_hi, c_hi, O[3], O[4], O[4], O[2], O[3], O[3], O[3], O[2], O[3], O[2]],
            )
        else:
            px(d, 8, y, O[0])
            px(d, 23, y, O[0])
            c_hi = O[5] if y < 34 else O[4]
            c_rf = O[3] if y < 35 else O[2]
            row_pixels(
                d,
                9,
                y,
                [O[4], c_hi, c_hi, O[3], O[4], O[4], O[2], O[3], O[3], O[3], O[2], O[2], c_rf, O[1]],
            )

    # Wavy 3D bottom hem (y=36..38)
    px(d, 13, 36, O[1])
    px(d, 18, 36, O[1])
    px(d, 19, 36, O[1])

    px(d, 8, 37, O[0])
    row_pixels(d, 9, 37, [O[3], O[4], O[3], O[2]])
    px(d, 13, 37, O[0])
    row_pixels(d, 14, 37, [O[3], O[2], O[2], O[2]])
    px(d, 18, 37, O[0])
    px(d, 19, 37, O[0])
    row_pixels(d, 20, 37, [O[2], O[2], O[1]])
    px(d, 23, 37, O[0])

    hline(d, 9, 12, 38, O[0])
    hline(d, 14, 17, 38, O[0])
    hline(d, 20, 22, 38, O[0])

    # Dark red sash crossing the front:
    # 1. Wraps over top-left shoulder plane (y=5..8) and crosses diagonally across chest (y=9..20)
    hline(d, 8, 10, 5, R[0])
    row_pixels(d, 7, 6, [R[0], R[4], R[5], R[4], R[0]])
    row_pixels(d, 7, 7, [R[0], R[4], R[5], R[4], R[0]])
    row_pixels(d, 8, 8, [R[0], R[4], R[5], R[3], R[0]])
    for y in range(9, 21):
        sx = 8 + int(round((y - 8) * 0.6))
        row_pixels(d, sx, y, [R[0], R[4], R[3], R[2], R[0]])
        if sx - 1 >= 10:
            px(d, sx - 1, y, O[2])

    # 2. Cinched horizontal dark red waist sash (x=9..22, y=20..25)
    hline(d, 10, 21, 20, R[0])
    row_pixels(
        d,
        9,
        21,
        [R[0], R[4], R[5], R[5], R[4], R[4], R[3], R[4], R[3], R[3], R[3], R[2], R[2], R[0]],
    )
    row_pixels(
        d,
        9,
        22,
        [R[0], R[3], R[4], R[3], R[3], R[2], R[3], R[4], R[3], R[2], R[2], R[1], R[1], R[0]],
    )
    row_pixels(
        d,
        9,
        23,
        [R[0], R[2], R[2], R[1], R[2], R[1], R[2], R[3], R[2], R[1], R[2], R[1], R[1], R[0]],
    )
    row_pixels(
        d,
        9,
        24,
        [R[0], R[3], R[3], R[2], R[2], R[2], R[3], R[3], R[2], R[2], R[1], R[1], R[1], R[0]],
    )
    hline(d, 10, 21, 25, R[0])
    hline(d, 10, 21, 26, O[2])

    # 3. Front sash knot & hanging dark red sash tail (x=15..19, y=21..33)
    vline(d, 15, 22, 24, R[1])
    vline(d, 19, 22, 24, R[0])
    row_pixels(d, 16, 22, [R[5], R[4], R[3]])
    row_pixels(d, 16, 23, [R[4], R[3], R[2]])
    row_pixels(d, 16, 24, [R[3], R[2], R[1]])

    for y in range(25, 32):
        row_pixels(d, 15, y, [R[0], R[4], R[3], R[2], R[0]])
        px(d, 20, y, O[1])
    row_pixels(d, 15, 32, [R[0], R[5], R[4], R[3], R[0]])
    px(d, 20, 32, O[1])
    hline(d, 15, 19, 33, R[0])
    hline(d, 16, 19, 34, O[1])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    random.seed(1337)
    _ = math.pi  # ensure math module ready if needed

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-temple-lamp-lily-pad", (32, 16), draw_lamp_lily_pad),
        ("fa-temple-badger-statue", (32, 32), draw_badger_statue),
        ("fa-temple-peaked-robe-rack", (32, 48), draw_peaked_robe_rack),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()