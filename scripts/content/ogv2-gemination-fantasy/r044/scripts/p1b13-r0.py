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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def rgba(h: str) -> tuple[int, int, int, int]:
    r, g, b = hex_to_rgb(h)
    return (r, g, b, 255)


ALLOWED_RGB = {hex_to_rgb(c) for ramp in PALETTE.values() for c in ramp}


def px(img: Image.Image, x: int, y: int, color_hex: str) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba(color_hex))


def hline(draw: ImageDraw.ImageDraw, x1: int, x2: int, y: int, color_hex: str) -> None:
    if x1 > x2:
        x1, x2 = x2, x1
    draw.line([(x1, y), (x2, y)], fill=rgba(color_hex))


def vline(draw: ImageDraw.ImageDraw, x: int, y1: int, y2: int, color_hex: str) -> None:
    if y1 > y2:
        y1, y2 = y2, y1
    draw.line([(x, y1), (x, y2)], fill=rgba(color_hex))


def draw_iced_pumpkin() -> Image.Image:
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    O = PALETTE["orange"]
    W = PALETTE["wood"]
    S = PALETTE["coolwhite"]
    SW = PALETTE["white"][6]
    SH = PALETTE["pavement"][1]

    # Soft opaque contact shadow under flattened base
    hline(draw, 3, 12, 14, S[0])
    hline(draw, 5, 10, 14, SH)

    # Squat pumpkin silhouette & orange outline (O[0])
    draw.polygon(
        [(3, 4), (12, 4), (14, 6), (14, 11), (12, 13), (3, 13), (1, 11), (1, 6)],
        fill=rgba(O[3]),
        outline=rgba(O[0]),
    )
    hline(draw, 3, 12, 4, O[0])
    hline(draw, 3, 12, 13, O[0])
    px(img, 2, 5, O[0])
    px(img, 13, 5, O[0])
    px(img, 2, 12, O[0])
    px(img, 13, 12, O[0])
    vline(draw, 1, 6, 11, O[0])
    vline(draw, 14, 6, 11, O[0])

    # 3/4 top plane & ribbed front volume shading (light from top-left)
    # Row 5: top shoulder plane & recessed stem navel
    row5 = {3: O[5], 4: O[4], 5: O[3], 6: O[1], 7: O[1], 8: O[3]}
    for x, c in row5.items():
        px(img, x, 5, c)

    # Row 6: upper shoulder lobes & clear orange gap at x=8
    row6 = {2: O[4], 3: O[5], 4: O[4], 5: O[3], 6: O[4], 7: O[4], 8: O[3]}
    for x, c in row6.items():
        px(img, x, 6, c)

    # Row 7: transition from top plane into front vertical ribs
    row7 = {2: O[4], 3: O[4], 4: O[2], 5: O[4], 6: O[5], 7: O[4], 8: O[2]}
    for x, c in row7.items():
        px(img, x, 7, c)

    # Row 8..12: front face ribs + cast shadow under right-shoulder snow cap
    front_rows = {
        8: {2: O[3], 3: O[4], 4: O[2], 5: O[4], 6: O[4], 7: O[3], 8: O[2], 9: O[1]},
        9: {2: O[3], 3: O[3], 4: O[2], 5: O[3], 6: O[4], 7: O[3], 8: O[2], 9: O[2], 10: O[1]},
        10: {
            2: O[2], 3: O[3], 4: O[2], 5: O[3], 6: O[3], 7: O[3],
            8: O[1], 9: O[2], 10: O[2], 11: O[1], 12: O[1], 13: O[1],
        },
        11: {
            2: O[2], 3: O[2], 4: O[1], 5: O[3], 6: O[3], 7: O[2],
            8: O[1], 9: O[2], 10: O[2], 11: O[1], 12: O[2], 13: O[1],
        },
        12: {
            3: O[1], 4: O[1], 5: O[2], 6: O[2], 7: O[2],
            8: O[1], 9: O[1], 10: O[2], 11: O[1], 12: O[1],
        },
    }
    for y, cols in front_rows.items():
        for x, c in cols.items():
            px(img, x, y, c)

    # Snow cap draped over right shoulder (x=9..14, y=4..9), leaving x=8 clear orange
    snow_pixels = {
        4: {9: S[0], 10: S[0], 11: S[0], 12: S[0]},
        5: {9: S[0], 10: SW, 11: S[5], 12: S[4], 13: S[0]},
        6: {9: S[0], 10: SW, 11: SW, 12: S[5], 13: S[3], 14: S[0]},
        7: {9: S[0], 10: S[4], 11: S[5], 12: S[4], 13: S[2], 14: S[0]},
        8: {10: S[0], 11: S[2], 12: S[3], 13: S[1], 14: S[0]},
        9: {11: S[0], 12: S[0], 13: S[0]},
    }
    for y, cols in snow_pixels.items():
        for x, c in cols.items():
            px(img, x, y, c)

    # Dark hooked wood stem rising from navel (x=2..7, y=0..5), completely clear of white snow cap
    stem_pixels = {
        0: {4: W[0], 5: W[0], 6: W[0]},
        1: {3: W[0], 4: W[4], 5: W[3], 6: W[2], 7: W[0]},
        2: {2: W[0], 3: W[2], 4: W[0], 5: W[0], 6: W[3], 7: W[0]},
        3: {2: W[0], 3: W[0], 5: W[0], 6: W[2], 7: W[0]},
        4: {5: W[0], 6: W[2], 7: W[0]},
        5: {5: W[0], 6: W[1], 7: W[0]},
    }
    for y, cols in stem_pixels.items():
        for x, c in cols.items():
            px(img, x, y, c)

    return img


def draw_ski_tip_table() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    C = PALETTE["cedar"]
    B = PALETTE["blue"]
    S = PALETTE["coolwhite"]
    SW = PALETTE["white"][6]
    M = PALETTE["steel"]
    SH = PALETTE["pavement"][1]

    # 1. Ground snow base & soft contact shadow (y=25..30, x=1..30)
    hline(draw, 9, 22, 25, S[0])
    hline(draw, 6, 25, 26, S[0])
    hline(draw, 9, 22, 26, S[3])

    hline(draw, 2, 29, 27, S[0])
    hline(draw, 6, 25, 27, S[4])

    hline(draw, 1, 30, 28, S[0])
    hline(draw, 2, 29, 28, S[4])
    hline(draw, 2, 7, 28, SW)
    hline(draw, 24, 28, 28, S[5])

    hline(draw, 2, 29, 29, S[0])
    hline(draw, 3, 28, 29, S[2])
    hline(draw, 4, 8, 29, S[3])
    hline(draw, 23, 27, 29, S[2])

    hline(draw, 4, 27, 30, S[0])
    hline(draw, 9, 22, 30, SH)

    # Cast shadow on snow beneath table & hovering ski curls
    hline(draw, 10, 21, 26, S[2])
    hline(draw, 9, 22, 27, S[2])
    hline(draw, 11, 20, 27, S[1])
    hline(draw, 9, 22, 28, S[1])
    hline(draw, 10, 21, 29, S[1])
    for x in (3, 4):
        px(img, x, 28, S[2])
    px(img, 5, 28, S[1])
    px(img, 26, 28, S[1])
    for x in (27, 28):
        px(img, x, 28, S[2])

    # 2. Rear dark-shaded blue ski support struts for 3D depth (y=16..25)
    for y in range(16, 26):
        px(img, 10, y, B[0])
        px(img, 11, y, B[1])
        px(img, 12, y, B[0])
        px(img, 19, y, B[0])
        px(img, 20, y, B[1])
        px(img, 21, y, B[0])
    px(img, 11, 25, B[0])
    px(img, 20, 25, B[0])

    # 3. Crossed blue ski tips with upturned curled ends projecting beyond front corners (x<6, x>25) above snow
    # Ski A: upper-left under tabletop -> lower-right snow -> right upturned curled tip (x=26..30, y=20..26)
    ski_a_shaft = {
        16: (7, [B[0], B[1], B[1], B[1], B[0]]),
        17: (8, [B[0], B[2], B[2], B[1], B[0]]),
        18: (10, [B[0], B[3], B[3], B[2], B[0]]),
        19: (11, [B[0], B[4], B[3], B[2], B[0]]),
        20: (13, [B[0], B[4], B[3], B[2], B[0]]),
        21: (14, [B[0], B[4], B[3], B[2], B[0]]),
        22: (16, [B[0], B[4], B[3], B[2], B[0]]),
        23: (17, [B[0], B[4], B[3], B[2], B[0]]),
        24: (19, [B[0], B[4], B[3], B[2], B[0]]),
    }
    for y, (x0, cols) in ski_a_shaft.items():
        for i, c in enumerate(cols):
            px(img, x0 + i, y, c)

    ski_a_curl = {
        20: {29: B[0]},
        21: {28: B[0], 29: B[5], 30: B[0]},
        22: {27: B[0], 28: B[5], 29: B[4], 30: B[0]},
        23: {27: B[0], 28: B[4], 29: B[3], 30: B[0]},
        24: {26: B[0], 27: B[4], 28: B[3], 29: B[2], 30: B[0]},
        25: {20: B[0], 21: B[4], 22: B[3], 23: B[3], 24: B[0], 25: B[0], 26: B[4], 27: B[3], 28: B[2], 29: B[0]},
        26: {21: B[0], 22: B[2], 23: B[3], 24: B[3], 25: B[3], 26: B[3], 27: B[2], 28: B[0]},
        27: {22: B[0], 23: B[0], 24: B[0], 25: B[0], 26: B[0], 27: B[0]},
    }
    for y, cols in ski_a_curl.items():
        for x, c in cols.items():
            px(img, x, y, c)

    # Ski B (crosses in front): upper-right under tabletop -> lower-left snow -> left upturned curled tip (x=1..5, y=20..26)
    ski_b_shaft = {
        16: (20, [B[0], B[1], B[1], B[1], B[0]]),
        17: (19, [B[0], B[2], B[2], B[1], B[0]]),
        18: (17, [B[0], B[4], B[3], B[2], B[0]]),
        19: (16, [B[0], B[4], B[3], B[2], B[0]]),
        20: (14, [B[0], B[5], B[4], B[3], B[0]]),
        21: (13, [B[0], B[5], B[4], B[3], B[0]]),
        22: (11, [B[0], B[4], B[3], B[2], B[0]]),
        23: (10, [B[0], B[4], B[3], B[2], B[0]]),
        24: (8, [B[0], B[4], B[3], B[2], B[0]]),
    }
    for y, (x0, cols) in ski_b_shaft.items():
        for i, c in enumerate(cols):
            px(img, x0 + i, y, c)

    ski_b_curl = {
        20: {2: B[0]},
        21: {1: B[0], 2: B[5], 3: B[0]},
        22: {1: B[0], 2: B[5], 3: B[4], 4: B[0]},
        23: {1: B[0], 2: B[5], 3: B[4], 4: B[0]},
        24: {1: B[0], 2: B[5], 3: B[4], 4: B[3], 5: B[0]},
        25: {2: B[0], 3: B[4], 4: B[4], 5: B[3], 6: B[0], 7: B[0], 8: B[4], 9: B[3], 10: B[2], 11: B[0]},
        26: {3: B[0], 4: B[3], 5: B[4], 6: B[4], 7: B[3], 8: B[3], 9: B[2], 10: B[0]},
        27: {4: B[0], 5: B[0], 6: B[0], 7: B[0], 8: B[0], 9: B[0]},
    }
    for y, cols in ski_b_curl.items():
        for x, c in cols.items():
            px(img, x, y, c)

    # Steel pivot bolt at X-crossing
    px(img, 15, 20, M[6])
    px(img, 16, 20, M[4])
    px(img, 15, 21, M[3])
    px(img, 16, 21, M[1])

    # 4. Square pine tabletop in 3/4 top-down perspective (x=6..25, y=2..15)
    # Slight foreshortened taper: x=7..24 at back (y=2..5), x=6..25 toward front (y=6..15)
    draw.rectangle([7, 2, 24, 5], fill=rgba(C[5]), outline=rgba(C[0]))
    draw.rectangle([6, 6, 25, 15], fill=rgba(C[4]), outline=rgba(C[0]))

    # Plank 1 (y=3..4) & plank seam (y=5)
    hline(draw, 8, 17, 3, C[6])
    hline(draw, 18, 23, 3, C[5])
    hline(draw, 8, 14, 4, C[5])
    hline(draw, 15, 21, 4, C[4])
    hline(draw, 22, 23, 4, C[3])
    px(img, 11, 4, C[6])
    px(img, 19, 4, C[3])
    hline(draw, 8, 23, 5, C[3])
    px(img, 13, 5, C[2])
    px(img, 20, 5, C[2])

    # Plank 2 (y=6..7) & plank seam (y=8)
    px(img, 7, 6, C[6])
    hline(draw, 8, 16, 6, C[5])
    hline(draw, 17, 23, 6, C[4])
    px(img, 24, 6, C[3])
    hline(draw, 7, 14, 7, C[5])
    hline(draw, 15, 22, 7, C[4])
    hline(draw, 23, 24, 7, C[3])
    px(img, 16, 7, C[3])
    px(img, 17, 7, C[2])
    hline(draw, 7, 24, 8, C[3])
    px(img, 10, 8, C[2])
    px(img, 18, 8, C[2])

    # Plank 3 (y=9..11)
    px(img, 7, 9, C[6])
    hline(draw, 8, 15, 9, C[5])
    hline(draw, 16, 23, 9, C[4])
    px(img, 24, 9, C[3])
    hline(draw, 7, 13, 10, C[5])
    hline(draw, 14, 21, 10, C[4])
    hline(draw, 22, 24, 10, C[3])
    px(img, 12, 10, C[6])
    px(img, 20, 10, C[3])
    hline(draw, 7, 15, 11, C[5])
    hline(draw, 16, 24, 11, C[4])

    # Front slab edge bevel (y=12) & thick pine front face (y=13..14), bottom wood outline (y=15)
    hline(draw, 7, 15, 12, C[3])
    hline(draw, 16, 24, 12, C[2])

    hline(draw, 7, 12, 13, C[4])
    hline(draw, 13, 19, 13, C[3])
    hline(draw, 20, 24, 13, C[2])

    hline(draw, 7, 12, 14, C[3])
    hline(draw, 13, 19, 14, C[2])
    hline(draw, 20, 24, 14, C[1])

    # Subtle vertical plank end grain notches on front edge
    for x_seam in (12, 19):
        px(img, x_seam, 13, C[2])
        px(img, x_seam, 14, C[1])

    hline(draw, 6, 25, 15, C[0])

    return img


def draw_snow_buried_watering_can() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    R = PALETTE["red"]
    M = PALETTE["steel"]
    S = PALETTE["coolwhite"]
    SW = PALETTE["white"][6]
    SH = PALETTE["pavement"][1]

    # 1. Soft opaque ground contact shadow under the white drift (y=30)
    hline(draw, 4, 27, 30, S[0])
    hline(draw, 8, 23, 30, SH)

    # 2. Back snow drift shoulders cradling the half-buried watering can (y=16..19)
    hline(draw, 6, 9, 16, S[0])
    px(img, 5, 17, S[0])
    hline(draw, 6, 9, 17, S[4])
    hline(draw, 5, 9, 18, S[4])

    hline(draw, 21, 24, 16, S[0])
    px(img, 20, 17, S[0])
    px(img, 25, 17, S[0])
    hline(draw, 21, 24, 17, S[4])
    hline(draw, 20, 25, 18, S[4])

    # 3. Red loop handle rising on the left side of the drift (x=2..10, y=7..17)
    handle_pixels = {
        7: {4: R[0], 5: R[0], 6: R[0], 7: R[0]},
        8: {3: R[0], 4: R[5], 5: R[5], 6: R[4], 7: R[3], 8: R[0]},
        9: {2: R[0], 3: R[5], 4: R[4], 5: R[0], 6: R[0], 7: R[4], 8: R[3], 9: R[0]},
        10: {2: R[0], 3: R[5], 4: R[0], 7: R[0], 8: R[3], 9: R[2], 10: R[0]},
        11: {2: R[0], 3: R[4], 4: R[0], 8: R[0], 9: R[3]},
        12: {2: R[0], 3: R[4], 4: R[0]},
        13: {2: R[0], 3: R[3], 4: R[0]},
        14: {2: R[0], 3: R[3], 4: R[4], 5: R[0]},
        15: {3: R[0], 4: R[3], 5: R[3], 6: R[0], 7: R[0]},
        16: {4: R[0], 5: R[2], 6: R[2], 7: R[3], 8: R[0]},
        17: {5: R[0], 6: R[0], 7: R[0]},
    }
    for y, cols in handle_pixels.items():
        for x, c in cols.items():
            px(img, x, y, c)

    # 4. Tilted cylindrical red watering can body lying half-buried on its side (x=8..21, y=10..21)
    # Left oval top rim with half-moon splash shield and dark hollow opening
    can_top_oval = {
        10: {9: R[0], 10: R[0], 11: R[0]},
        11: {8: R[0], 9: R[4], 10: R[5], 11: R[4], 12: R[0]},
        12: {8: R[0], 9: R[4], 10: R[3], 11: R[4], 12: R[0]},
        13: {8: R[0], 9: R[3], 10: R[2], 11: R[3], 12: R[0]},
        14: {8: R[0], 9: R[1], 10: R[0], 11: R[2], 12: R[0]},
        15: {8: R[0], 9: R[0], 10: R[1], 11: R[2], 12: R[0]},
        16: {8: R[0], 9: R[1], 10: R[1], 11: R[2], 12: R[0]},
        17: {9: R[0], 10: R[2], 11: R[0]},
    }
    for y, cols in can_top_oval.items():
        for x, c in cols.items():
            px(img, x, y, c)

    # Cylindrical barrel sloping gently into the drift
    for x in range(12, 21):
        if x <= 13:
            yt = 10
        elif x <= 17:
            yt = 11
        else:
            yt = 12
        barrel_shades = [R[0], R[4], R[5], R[4], R[3], R[3], R[2], R[1], R[1]]
        for dy, shade in enumerate(barrel_shades):
            px(img, x, yt + dy, shade)
        # Raised metal rib seam around cylinder middle (x=16)
        if x == 16:
            px(img, x, yt + 1, R[5])
            px(img, x, yt + 3, R[3])
            px(img, x, yt + 4, R[2])

    vline(draw, 21, 13, 19, R[0])

    # 5. Red spout & broad perforated steel sprinkler head rising on the right side of the drift
    spout_pixels = {
        11: {23: R[0], 24: R[4], 25: R[0]},
        12: {22: R[0], 23: R[4], 24: R[3], 25: R[0]},
        13: {21: R[0], 22: R[4], 23: R[3], 24: R[2], 25: R[0]},
        14: {21: R[0], 22: R[5], 23: R[3], 24: R[0]},
        15: {20: R[0], 21: R[5], 22: R[3], 23: R[2], 24: R[0]},
        16: {20: R[0], 21: R[5], 22: R[3], 23: R[0]},
        17: {19: R[0], 20: R[4], 21: R[3], 22: R[1], 23: R[0]},
        18: {19: R[0], 20: R[3], 21: R[2], 22: R[0]},
    }
    for y, cols in spout_pixels.items():
        for x, c in cols.items():
            px(img, x, y, c)

    # Broad flared steel sprinkler rose (x=23..30, y=4..12) with 3/4 oval perforated face
    rose_pixels = {
        4: {25: M[0], 26: M[0], 27: M[0], 28: M[0]},
        5: {24: M[0], 25: M[6], 26: M[6], 27: M[5], 28: M[5], 29: M[0]},
        6: {23: M[0], 24: M[6], 25: M[5], 26: M[1], 27: M[5], 28: M[1], 29: M[4], 30: M[0]},
        7: {23: M[0], 24: M[6], 25: M[1], 26: M[5], 27: M[1], 28: M[5], 29: M[4], 30: M[0]},
        8: {23: M[0], 24: M[5], 25: M[5], 26: M[1], 27: M[5], 28: M[1], 29: M[4], 30: M[0]},
        9: {23: M[0], 24: M[4], 25: M[5], 26: M[1], 27: M[4], 28: M[4], 29: M[3], 30: M[0]},
        10: {23: M[0], 24: M[3], 25: M[4], 26: M[4], 27: M[4], 28: M[3], 29: M[0]},
        11: {23: M[0], 24: M[3], 25: M[2], 26: M[3], 27: M[3], 28: M[0]},
        12: {24: M[0], 25: M[0], 26: M[0], 27: M[0]},
    }
    for y, cols in rose_pixels.items():
        for x, c in cols.items():
            px(img, x, y, c)

    # 6. Foreground white snow drift overlapping & half-burying the watering can (x=2..28, y=16..29)
    y_top = {
        2: 24, 3: 22, 4: 20, 5: 19, 6: 18, 7: 18,
        8: 17, 9: 17, 10: 16, 11: 16, 12: 16, 13: 16, 14: 16,
        15: 17, 16: 17, 17: 17, 18: 17, 19: 18, 20: 18, 21: 18,
        22: 18, 23: 18, 24: 19, 25: 19, 26: 21, 27: 23, 28: 25,
    }
    y_bot = {
        2: 28, 3: 29, 4: 29, 5: 29, 6: 29, 7: 29,
        8: 29, 9: 29, 10: 29, 11: 29, 12: 29, 13: 29, 14: 29,
        15: 29, 16: 29, 17: 29, 18: 29, 19: 29, 20: 29, 21: 29,
        22: 29, 23: 29, 24: 29, 25: 29, 26: 29, 27: 28, 28: 27,
    }

    # Snapshot pre-drift alpha so snow uses S[0] against transparency and S[1] snow-pocket rim over red metal
    above_opaque = {
        x: (img.getpixel((x, y_top[x] - 1))[3] == 255)
        for x in range(2, 29)
    }

    for x in range(2, 29):
        yt = y_top[x]
        yb = y_bot[x]
        if x in (2, 28):
            vline(draw, x, yt, yb, S[0])
            continue

        for y in range(yt, yb + 1):
            dy = y - yt
            if y == yb:
                col = S[0]
            elif y == yt:
                col = S[1] if above_opaque[x] else S[0]
            elif dy <= 3 and x <= 16:
                col = SW
            elif dy <= 3:
                col = S[5]
            elif y <= 23:
                col = S[5] if x <= 13 else S[4]
            elif y <= 25:
                col = S[4] if x <= 14 else S[3]
            elif y <= 27:
                col = S[3] if x <= 10 else (S[2] if x <= 22 else S[1])
            else:
                col = S[2] if x <= 9 else S[1]
            px(img, x, y, col)

        # Close steep left/right outer outline steps cleanly in S[0]
        if yt < y_top[x - 1] and not above_opaque[x]:
            vline(draw, x, yt, y_top[x - 1] - 1, S[0])
        if yt < y_top[x + 1] and not above_opaque[x]:
            vline(draw, x, yt, y_top[x + 1] - 1, S[0])
        if yb > y_bot[x - 1]:
            vline(draw, x, y_bot[x - 1] + 1, yb, S[0])
        if yb > y_bot[x + 1]:
            vline(draw, x, y_bot[x + 1] + 1, yb, S[0])

    # Sculpted snow drift pillow contours & highlights across front drift plane
    hline(draw, 9, 15, 21, S[4])
    hline(draw, 14, 19, 22, S[3])
    hline(draw, 6, 12, 20, SW)
    hline(draw, 18, 22, 20, SW)

    return img


def validate_sprite(img: Image.Image, sprite_id: str, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-iced-pumpkin", (16, 16), draw_iced_pumpkin()),
        ("fa-ski-tip-table", (32, 32), draw_ski_tip_table()),
        ("fa-snow-buried-watering-can", (32, 32), draw_snow_buried_watering_can()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()