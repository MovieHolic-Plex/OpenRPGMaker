import os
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


def parse_color(col):
    return (int(col[1:3], 16), int(col[3:5], 16), int(col[5:7], 16), 255)


RAMPS = {
    ramp_key: [parse_color(c) for c in PALETTE[ramp_key]] for ramp_key in PALETTE
}

ALLOWED_RGBS = {
    (rgba[0], rgba[1], rgba[2]) for ramp_key in RAMPS for rgba in RAMPS[ramp_key]
}


def px(draw, x, y, color):
    draw.point((x, y), fill=color)


def hline(draw, x0, x1, y, color):
    draw.line([(x0, y), (x1, y)], fill=color)


def vline(draw, x, y0, y1, color):
    draw.line([(x, y0), (x, y1)], fill=color)


def rect(draw, x0, y0, x1, y1, color):
    draw.rectangle([x0, y0, x1, y1], fill=color)


def draw_copper_slipper_bedpan():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    c0, c1, c2, c3, c4, c5 = RAMPS["orange"]
    i0 = RAMPS["brick"][0]
    s0, s1 = RAMPS["asphalt"][0], RAMPS["asphalt"][1]

    hline(draw, 5, 23, 14, s0)
    px(draw, 4, 14, s1)
    px(draw, 24, 14, s1)
    px(draw, 24, 13, s1)
    hline(draw, 26, 29, 12, s1)

    hline(draw, 6, 13, 1, c0)

    hline(draw, 4, 5, 2, c0)
    hline(draw, 6, 12, 2, c4)
    hline(draw, 8, 9, 2, c5)
    px(draw, 13, 2, c3)
    hline(draw, 14, 21, 2, c0)

    px(draw, 3, 3, c0)
    px(draw, 4, 3, c3)
    hline(draw, 5, 10, 3, c4)
    hline(draw, 6, 8, 3, c5)
    hline(draw, 11, 13, 3, c3)
    px(draw, 14, 3, c2)
    hline(draw, 15, 19, 3, c3)
    hline(draw, 20, 21, 3, c2)
    hline(draw, 22, 23, 3, c0)

    px(draw, 2, 4, c0)
    px(draw, 3, 4, c3)
    hline(draw, 4, 9, 4, c4)
    hline(draw, 5, 6, 4, c5)
    hline(draw, 10, 12, 4, c3)
    px(draw, 13, 4, c2)
    hline(draw, 14, 16, 4, i0)
    hline(draw, 17, 19, 4, c0)
    hline(draw, 20, 21, 4, c1)
    hline(draw, 22, 23, 4, c3)
    px(draw, 24, 4, c0)

    px(draw, 2, 5, c0)
    hline(draw, 3, 7, 5, c4)
    hline(draw, 8, 11, 5, c3)
    px(draw, 12, 5, c2)
    hline(draw, 13, 16, 5, i0)
    hline(draw, 17, 19, 5, c0)
    hline(draw, 20, 21, 5, c1)
    px(draw, 22, 5, c2)
    hline(draw, 23, 24, 5, c3)

    px(draw, 2, 6, c0)
    hline(draw, 3, 6, 6, c4)
    hline(draw, 7, 11, 6, c3)
    px(draw, 12, 6, c1)
    hline(draw, 13, 15, 6, i0)
    hline(draw, 16, 19, 6, c1)
    hline(draw, 20, 22, 6, c2)
    hline(draw, 23, 24, 6, c3)

    px(draw, 2, 7, c0)
    hline(draw, 3, 5, 7, c3)
    hline(draw, 6, 10, 7, c2)
    hline(draw, 11, 12, 7, c3)
    px(draw, 13, 7, c1)
    hline(draw, 14, 16, 7, c0)
    hline(draw, 17, 21, 7, c1)
    hline(draw, 22, 24, 7, c2)

    px(draw, 2, 8, c0)
    hline(draw, 3, 8, 8, c4)
    hline(draw, 9, 14, 8, c3)
    hline(draw, 15, 19, 8, c4)
    hline(draw, 20, 22, 8, c3)
    hline(draw, 23, 24, 8, c2)

    px(draw, 3, 9, c0)
    hline(draw, 4, 7, 9, c3)
    hline(draw, 8, 21, 9, c2)
    hline(draw, 22, 24, 9, c1)

    px(draw, 3, 10, c0)
    hline(draw, 4, 7, 10, c4)
    hline(draw, 8, 15, 10, c3)
    hline(draw, 16, 21, 10, c2)
    hline(draw, 22, 24, 10, c1)
    px(draw, 25, 10, c0)

    px(draw, 3, 11, c0)
    hline(draw, 4, 5, 11, c3)
    hline(draw, 6, 8, 11, c4)
    hline(draw, 9, 13, 11, c3)
    hline(draw, 14, 19, 11, c2)
    hline(draw, 20, 23, 11, c1)
    px(draw, 24, 11, c0)

    px(draw, 4, 12, c0)
    hline(draw, 5, 10, 12, c2)
    hline(draw, 11, 22, 12, c1)
    px(draw, 23, 12, c0)

    hline(draw, 5, 22, 13, c0)

    hline(draw, 25, 29, 5, c0)
    px(draw, 25, 6, c3)
    px(draw, 26, 6, c5)
    hline(draw, 27, 28, 6, c4)
    px(draw, 29, 6, c3)
    px(draw, 30, 6, c0)

    hline(draw, 25, 27, 7, c3)
    px(draw, 28, 7, c4)
    px(draw, 29, 7, i0)
    px(draw, 30, 7, c0)

    hline(draw, 25, 28, 8, c1)
    px(draw, 29, 8, i0)
    px(draw, 30, 8, c0)

    hline(draw, 25, 29, 9, c0)

    return img


def draw_giants_skate_key():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    b0, b1, b2, b3, b4, b5 = RAMPS["yellow"]
    k0 = RAMPS["darkwood"][0]
    k1 = RAMPS["wood"][0]
    s0, s1 = RAMPS["asphalt"][0], RAMPS["asphalt"][1]

    px(draw, 4, 15, s1)
    hline(draw, 5, 11, 15, s0)
    px(draw, 12, 15, s1)
    hline(draw, 13, 14, 13, s1)
    hline(draw, 15, 17, 14, s0)
    hline(draw, 18, 28, 13, s0)
    px(draw, 29, 13, s1)

    hline(draw, 5, 11, 1, b0)

    hline(draw, 3, 4, 2, b0)
    hline(draw, 5, 10, 2, b4)
    hline(draw, 6, 8, 2, b5)
    px(draw, 11, 2, b3)
    hline(draw, 12, 13, 2, b0)

    px(draw, 2, 3, b0)
    hline(draw, 3, 4, 3, b4)
    hline(draw, 5, 10, 3, b0)
    hline(draw, 11, 12, 3, b3)
    px(draw, 13, 3, b2)
    px(draw, 14, 3, b0)

    px(draw, 2, 4, b0)
    hline(draw, 3, 4, 4, b4)
    px(draw, 5, 4, b0)
    px(draw, 10, 4, b0)
    hline(draw, 11, 13, 4, b3)
    px(draw, 14, 4, b0)

    px(draw, 2, 5, b0)
    hline(draw, 3, 4, 5, b3)
    hline(draw, 5, 10, 5, b0)
    hline(draw, 11, 13, 5, b3)
    px(draw, 14, 5, b2)

    px(draw, 2, 6, b0)
    hline(draw, 3, 11, 6, b4)
    hline(draw, 12, 14, 6, b3)

    px(draw, 2, 7, b0)
    hline(draw, 3, 13, 7, b2)
    px(draw, 14, 7, b3)

    px(draw, 1, 8, b0)
    px(draw, 2, 8, b5)
    hline(draw, 3, 4, 8, b4)
    hline(draw, 5, 9, 8, b1)
    px(draw, 10, 8, b2)
    hline(draw, 11, 13, 8, b4)
    px(draw, 14, 8, b3)

    px(draw, 1, 9, b0)
    hline(draw, 2, 3, 9, b4)
    hline(draw, 4, 10, 9, b0)
    hline(draw, 11, 13, 9, b3)
    px(draw, 14, 9, b2)

    px(draw, 1, 10, b0)
    hline(draw, 2, 3, 10, b4)
    px(draw, 4, 10, b0)
    px(draw, 10, 10, b0)
    hline(draw, 11, 13, 10, b3)
    px(draw, 14, 10, b2)

    px(draw, 1, 11, b0)
    hline(draw, 2, 3, 11, b3)
    hline(draw, 4, 10, 11, b0)
    hline(draw, 11, 13, 11, b2)
    px(draw, 14, 11, b1)

    px(draw, 2, 12, b0)
    hline(draw, 3, 9, 12, b4)
    hline(draw, 10, 12, 12, b3)
    px(draw, 13, 12, b2)
    px(draw, 14, 12, b0)

    px(draw, 3, 13, b0)
    hline(draw, 4, 8, 13, b2)
    hline(draw, 9, 11, 13, b1)
    hline(draw, 12, 13, 13, b0)

    hline(draw, 4, 11, 14, b0)

    hline(draw, 15, 17, 2, b0)
    px(draw, 15, 3, b0)
    px(draw, 16, 3, b4)
    px(draw, 17, 3, b0)

    px(draw, 15, 4, b3)
    px(draw, 16, 4, b5)
    px(draw, 17, 4, b4)

    for y in (5, 6):
        px(draw, 15, y, b3)
        px(draw, 16, y, b4)
        px(draw, 17, y, b3)
    for y in (7, 8, 9):
        px(draw, 15, y, b2)
        px(draw, 16, y, b3)
        px(draw, 17, y, b2)
    for y in (10, 11):
        px(draw, 15, y, b1)
        px(draw, 16, y, b2)
        px(draw, 17, y, b1)

    px(draw, 15, 12, b0)
    px(draw, 16, 12, b1)
    px(draw, 17, 12, b0)
    hline(draw, 15, 17, 13, b0)

    hline(draw, 18, 23, 3, b0)
    hline(draw, 18, 22, 4, b4)
    px(draw, 23, 4, b2)
    hline(draw, 18, 21, 5, b5)
    px(draw, 22, 5, b4)
    px(draw, 23, 5, b3)
    hline(draw, 18, 23, 6, b4)
    hline(draw, 18, 22, 7, b3)
    px(draw, 23, 7, b4)
    hline(draw, 18, 23, 8, b3)
    hline(draw, 18, 22, 9, b2)
    px(draw, 23, 9, b3)
    hline(draw, 18, 23, 10, b2)
    hline(draw, 18, 23, 11, b1)
    hline(draw, 18, 23, 12, b0)

    hline(draw, 24, 28, 3, b0)
    hline(draw, 24, 28, 4, b3)
    px(draw, 29, 4, b0)

    px(draw, 24, 5, b3)
    hline(draw, 25, 28, 5, b0)
    px(draw, 29, 5, b2)
    px(draw, 30, 5, b0)

    for y in (6, 7, 8):
        px(draw, 24, y, b2)
        hline(draw, 25, 27, y, k0)
        px(draw, 28, y, k1)
        px(draw, 29, y, b3)
        px(draw, 30, y, b0)

    px(draw, 24, 9, b2)
    hline(draw, 25, 28, 9, k1)
    px(draw, 29, 9, b3)
    px(draw, 30, 9, b0)

    px(draw, 24, 10, b2)
    hline(draw, 25, 28, 10, b4)
    px(draw, 29, 10, b2)
    px(draw, 30, 10, b0)

    hline(draw, 24, 28, 11, b2)
    px(draw, 29, 11, b0)
    hline(draw, 24, 28, 12, b0)

    return img


def draw_stove_footstool():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ir0, ir1, ir2, ir3, ir4, ir5 = RAMPS["kuro"][:6]
    c0, c1, c2, c3, c4, c5 = RAMPS["orange"]
    s0, s1 = RAMPS["asphalt"][0], RAMPS["asphalt"][1]

    px(draw, 1, 20, s1)
    hline(draw, 2, 3, 20, s0)
    hline(draw, 28, 29, 20, s0)
    px(draw, 30, 20, s1)

    hline(draw, 2, 5, 29, s0)
    px(draw, 6, 29, s1)
    px(draw, 25, 29, s1)
    hline(draw, 26, 29, 29, s0)

    hline(draw, 11, 20, 29, s1)
    hline(draw, 13, 18, 29, s0)

    px(draw, 3, 14, ir0)
    px(draw, 2, 15, ir0)
    px(draw, 3, 15, ir3)
    px(draw, 2, 16, ir0)
    px(draw, 3, 16, ir3)
    px(draw, 1, 17, ir0)
    px(draw, 2, 17, ir4)
    px(draw, 3, 17, ir2)
    px(draw, 1, 18, ir0)
    px(draw, 2, 18, ir4)
    px(draw, 3, 18, ir2)
    hline(draw, 1, 3, 19, ir0)

    px(draw, 28, 14, ir0)
    px(draw, 28, 15, ir2)
    px(draw, 29, 15, ir0)
    px(draw, 28, 16, ir2)
    px(draw, 29, 16, ir0)
    px(draw, 28, 17, ir1)
    px(draw, 29, 17, ir3)
    px(draw, 30, 17, ir0)
    px(draw, 28, 18, ir1)
    px(draw, 29, 18, ir2)
    px(draw, 30, 18, ir0)
    hline(draw, 28, 30, 19, ir0)

    hline(draw, 6, 25, 4, ir0)

    px(draw, 5, 5, ir0)
    hline(draw, 6, 9, 5, ir5)
    hline(draw, 10, 18, 5, ir4)
    hline(draw, 19, 25, 5, ir3)
    px(draw, 26, 5, ir0)

    for y in range(6, 9):
        px(draw, 4, y, ir0)
        px(draw, 5, y, ir4)
        px(draw, 26, y, ir2)
        px(draw, 27, y, ir0)

    for y in range(9, 12):
        px(draw, 3, y, ir0)
        px(draw, 4, y, ir4)
        px(draw, 5, y, ir3)
        px(draw, 26, y, ir2)
        px(draw, 27, y, ir1)
        px(draw, 28, y, ir0)

    rect(draw, 6, 6, 25, 11, c0)
    vline(draw, 25, 6, 11, c1)

    rib_specs = [
        (7, 8, c4, c3, True),
        (10, 11, c4, c3, True),
        (13, 14, c4, c3, True),
        (16, 17, c4, c2, False),
        (19, 20, c3, c2, False),
        (22, 23, c3, c1, False),
    ]
    for x_left, x_right, col_l, col_r, has_gleam in rib_specs:
        vline(draw, x_left, 6, 10, col_l)
        vline(draw, x_right, 6, 10, col_r)
        if has_gleam:
            px(draw, x_left, 6, c5)
            px(draw, x_left, 7, c5)
        else:
            px(draw, x_left, 6, c4)
        px(draw, x_left, 11, c2)
        px(draw, x_right, 11, c1)

    px(draw, 3, 12, ir0)
    px(draw, 4, 12, ir4)
    hline(draw, 5, 10, 12, ir5)
    hline(draw, 11, 18, 12, ir4)
    hline(draw, 19, 27, 12, ir3)
    px(draw, 28, 12, ir0)

    px(draw, 3, 13, ir0)
    hline(draw, 4, 15, 13, ir2)
    hline(draw, 16, 27, 13, ir1)
    px(draw, 28, 13, ir0)

    px(draw, 4, 14, ir0)
    hline(draw, 5, 26, 14, ir1)
    px(draw, 27, 14, ir0)

    for y in range(15, 21):
        px(draw, 4, y, ir0)
        px(draw, 5, y, ir4 if y <= 18 else ir3)
        hline(draw, 6, 7, y, ir2)
        hline(draw, 8, 23, y, ir0)
        hline(draw, 24, 25, y, ir2 if y <= 17 else ir1)
        px(draw, 26, y, ir1)
        px(draw, 27, y, ir0)

    px(draw, 6, 16, ir4)
    px(draw, 25, 16, ir3)

    px(draw, 4, 21, ir0)
    px(draw, 5, 21, ir3)
    hline(draw, 6, 7, 21, ir2)

    px(draw, 4, 22, ir0)
    px(draw, 5, 22, ir4)
    px(draw, 6, 22, ir2)
    px(draw, 7, 22, ir0)

    px(draw, 3, 23, ir0)
    px(draw, 4, 23, ir4)
    px(draw, 5, 23, ir3)
    px(draw, 6, 23, ir1)
    px(draw, 7, 23, ir0)

    px(draw, 3, 24, ir0)
    px(draw, 4, 24, ir4)
    px(draw, 5, 24, ir2)
    px(draw, 6, 24, ir0)

    px(draw, 2, 25, ir0)
    px(draw, 3, 25, ir4)
    px(draw, 4, 25, ir3)
    px(draw, 5, 25, ir1)
    px(draw, 6, 25, ir0)

    px(draw, 1, 26, ir0)
    px(draw, 2, 26, ir5)
    hline(draw, 3, 4, 26, ir3)
    px(draw, 5, 26, ir1)
    px(draw, 6, 26, ir0)

    px(draw, 1, 27, ir0)
    hline(draw, 2, 3, 27, ir3)
    px(draw, 4, 27, ir2)
    px(draw, 5, 27, ir0)

    hline(draw, 2, 5, 28, ir0)

    hline(draw, 24, 25, 21, ir2)
    px(draw, 26, 21, ir1)
    px(draw, 27, 21, ir0)

    px(draw, 24, 22, ir0)
    px(draw, 25, 22, ir2)
    px(draw, 26, 22, ir1)
    px(draw, 27, 22, ir0)

    px(draw, 24, 23, ir0)
    px(draw, 25, 23, ir2)
    px(draw, 26, 23, ir3)
    px(draw, 27, 23, ir1)
    px(draw, 28, 23, ir0)

    px(draw, 25, 24, ir0)
    px(draw, 26, 24, ir2)
    px(draw, 27, 24, ir1)
    px(draw, 28, 24, ir0)

    px(draw, 25, 25, ir0)
    px(draw, 26, 25, ir1)
    px(draw, 27, 25, ir3)
    px(draw, 28, 25, ir2)
    px(draw, 29, 25, ir0)

    px(draw, 25, 26, ir0)
    px(draw, 26, 26, ir1)
    hline(draw, 27, 28, 26, ir3)
    px(draw, 29, 26, ir4)
    px(draw, 30, 26, ir0)

    px(draw, 26, 27, ir0)
    px(draw, 27, 27, ir1)
    hline(draw, 28, 29, 27, ir2)
    px(draw, 30, 27, ir0)

    hline(draw, 26, 29, 28, ir0)

    px(draw, 8, 16, ir0)
    px(draw, 9, 16, ir3)
    hline(draw, 10, 21, 16, ir0)
    px(draw, 22, 16, ir2)
    px(draw, 23, 16, ir0)

    px(draw, 8, 17, ir0)
    px(draw, 9, 17, ir4)
    px(draw, 10, 17, ir1)
    hline(draw, 11, 20, 17, c0)
    px(draw, 21, 17, ir1)
    px(draw, 22, 17, ir3)
    px(draw, 23, 17, ir0)

    px(draw, 8, 18, ir0)
    px(draw, 9, 18, ir4)
    px(draw, 10, 18, ir1)
    hline(draw, 11, 20, 18, c1)
    hline(draw, 12, 17, 18, c2)
    px(draw, 21, 18, ir1)
    px(draw, 22, 18, ir3)
    px(draw, 23, 18, ir0)

    px(draw, 7, 19, ir0)
    px(draw, 8, 19, ir4)
    hline(draw, 9, 13, 19, ir5)
    hline(draw, 14, 17, 19, ir4)
    hline(draw, 18, 23, 19, ir3)
    px(draw, 24, 19, ir0)

    for y in (20, 21, 22):
        px(draw, 7, y, ir0)
        px(draw, 8, y, ir3)
        hline(draw, 9, 18, y, ir2)
        hline(draw, 19, 23, y, ir1)
        px(draw, 24, y, ir0)

    hline(draw, 7, 24, 23, ir0)

    px(draw, 10, 21, ir0)
    px(draw, 11, 21, ir4)
    px(draw, 12, 21, ir3)
    px(draw, 13, 21, ir0)
    px(draw, 18, 21, ir0)
    px(draw, 19, 21, ir3)
    px(draw, 20, 21, ir2)
    px(draw, 21, 21, ir0)

    px(draw, 10, 22, ir0)
    px(draw, 11, 22, ir5)
    px(draw, 12, 22, ir3)
    px(draw, 13, 22, ir0)
    hline(draw, 14, 17, 22, ir1)
    px(draw, 18, 22, ir0)
    px(draw, 19, 22, ir4)
    px(draw, 20, 22, ir2)
    px(draw, 21, 22, ir0)

    px(draw, 10, 23, ir0)
    px(draw, 11, 23, ir5)
    px(draw, 12, 23, ir3)
    hline(draw, 13, 18, 23, ir0)
    px(draw, 19, 23, ir4)
    px(draw, 20, 23, ir2)
    px(draw, 21, 23, ir0)

    px(draw, 10, 24, ir0)
    px(draw, 11, 24, ir5)
    px(draw, 12, 24, ir3)
    px(draw, 13, 24, ir0)
    px(draw, 18, 24, ir0)
    px(draw, 19, 24, ir4)
    px(draw, 20, 24, ir2)
    px(draw, 21, 24, ir0)

    px(draw, 10, 25, ir0)
    px(draw, 11, 25, ir4)
    hline(draw, 12, 13, 25, ir5)
    hline(draw, 14, 17, 25, ir0)
    hline(draw, 18, 19, 25, ir4)
    px(draw, 20, 25, ir2)
    px(draw, 21, 25, ir0)

    px(draw, 11, 26, ir0)
    hline(draw, 12, 16, 26, ir5)
    hline(draw, 17, 19, 26, ir4)
    px(draw, 20, 26, ir0)

    hline(draw, 12, 19, 27, ir0)

    return img


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError
    if img.size != expected_size:
        raise ValueError

    width, height = img.size
    for y in range(height):
        for x in range(width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError


def main():
    random.seed(42)
    dest_folder = sys.argv[1]
    os.makedirs(dest_folder, exist_ok=True)

    sprites = [
        ("fa-copper-slipper-bedpan", (32, 16), draw_copper_slipper_bedpan()),
        ("fa-giants-skate-key", (32, 16), draw_giants_skate_key()),
        ("fa-stove-footstool", (32, 32), draw_stove_footstool()),
    ]

    for sprite_name, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        dest_target = f"{dest_folder}/{sprite_name}.png"
        img.save(dest_target)


if __name__ == "__main__":
    main()