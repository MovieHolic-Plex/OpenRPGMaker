import os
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
    valid_rgbs = set()
    for name, shades in PALETTE_HEX.items():
        rgba_list = []
        for h in shades:
            r = int(h[1:3], 16)
            g = int(h[3:5], 16)
            b = int(h[5:7], 16)
            rgba_list.append((r, g, b, 255))
            valid_rgbs.add((r, g, b))
        pal[name] = rgba_list
    return pal, valid_rgbs


def set_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        set_px(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        set_px(img, x, y, color)


def rect(img, x1, y1, x2, y2, color):
    if x1 > x2:
        x1, x2 = x2, x1
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            set_px(img, x, y, color)


def draw_row(img, x_start, y, colors):
    for i, c in enumerate(colors):
        if c is not None:
            set_px(img, x_start + i, y, c)


def draw_poppy_petal_press(pal):
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = pal["ink"]
    pav = pal["pavement"]
    dw = pal["darkwood"]
    cha = pal["cha"]
    wood = pal["wood"]
    red = pal["red"]

    # 1. Soft opaque contact shadow under the flat wooden base
    hline(img, 4, 29, 29, ink[0])
    set_px(img, 3, 29, pav[0])
    set_px(img, 30, 28, pav[0])
    set_px(img, 30, 29, pav[0])
    hline(img, 6, 28, 30, pav[0])
    hline(img, 9, 26, 30, ink[0])

    # 2. Flat wooden base (deep walnut darkwood ramp, x=2..29, y=18..28)
    hline(img, 4, 27, 18, dw[0])
    set_px(img, 3, 19, dw[0])
    set_px(img, 28, 19, dw[0])
    vline(img, 2, 20, 28, dw[0])
    vline(img, 29, 20, 28, dw[0])
    hline(img, 2, 29, 28, dw[0])

    # Top plane of flat wooden base (y=19..25)
    rect(img, 3, 20, 15, 25, dw[4])
    rect(img, 16, 20, 25, 25, dw[3])
    rect(img, 26, 20, 28, 25, dw[2])
    hline(img, 4, 15, 19, dw[4])
    hline(img, 16, 27, 19, dw[3])
    # Top-left catchlight on flat base rim
    vline(img, 3, 20, 25, dw[5])
    hline(img, 3, 12, 25, dw[5])
    # Cast shadow on base top plane from the pressing boards
    hline(img, 6, 27, 24, dw[1])
    vline(img, 27, 20, 24, dw[1])
    set_px(img, 28, 22, dw[1])
    set_px(img, 28, 23, dw[1])
    # Wood grain texture on base apron
    set_px(img, 8, 25, dw[4])
    set_px(img, 17, 25, dw[2])
    set_px(img, 22, 25, dw[2])

    # Front thickness of flat wooden base (y=26..27)
    hline(img, 3, 11, 26, dw[5])
    hline(img, 12, 20, 26, dw[4])
    hline(img, 21, 28, 26, dw[3])
    hline(img, 3, 12, 27, dw[3])
    hline(img, 13, 21, 27, dw[2])
    hline(img, 22, 28, 27, dw[1])
    set_px(img, 7, 27, dw[4])
    set_px(img, 16, 27, dw[3])
    set_px(img, 24, 26, dw[2])

    # Tiny stray scarlet petal resting on front-left of flat base
    set_px(img, 3, 23, red[4])
    set_px(img, 4, 23, red[3])
    set_px(img, 4, 24, red[0])

    # 3. Lower pressing board (warm golden cha wood, x=5..26, y=19..24)
    hline(img, 5, 26, 24, cha[0])
    vline(img, 5, 19, 24, cha[0])
    vline(img, 26, 19, 24, cha[0])
    # Visible front face of lower board (y=21..23)
    hline(img, 6, 15, 21, cha[3])
    hline(img, 16, 25, 21, cha[2])
    hline(img, 6, 13, 22, cha[5])
    hline(img, 14, 20, 22, cha[4])
    hline(img, 21, 25, 22, cha[3])
    hline(img, 6, 12, 23, cha[4])
    hline(img, 13, 20, 23, cha[3])
    hline(img, 21, 25, 23, cha[2])
    # Wood grain details on lower board
    set_px(img, 8, 23, cha[5])
    set_px(img, 15, 23, cha[2])
    set_px(img, 18, 22, cha[3])

    # 4. Squeezed red poppy petals (red ramp, bulging from sides and front gap)
    # Left side gap petals (x=3..5, y=15..20)
    set_px(img, 4, 15, red[0])
    vline(img, 3, 16, 19, red[0])
    set_px(img, 4, 20, red[0])
    set_px(img, 4, 16, red[5])
    set_px(img, 5, 16, red[4])
    set_px(img, 4, 17, red[4])
    set_px(img, 5, 17, red[3])
    set_px(img, 4, 18, red[3])
    set_px(img, 5, 18, red[2])
    set_px(img, 4, 19, red[2])
    set_px(img, 5, 19, red[1])

    # Right side gap petals (x=26..28, y=15..20)
    set_px(img, 27, 15, red[0])
    vline(img, 28, 16, 19, red[0])
    set_px(img, 27, 20, red[0])
    set_px(img, 26, 16, red[3])
    set_px(img, 27, 16, red[3])
    set_px(img, 26, 17, red[2])
    set_px(img, 27, 17, red[3])
    set_px(img, 26, 18, red[2])
    set_px(img, 27, 18, red[2])
    set_px(img, 26, 19, red[1])
    set_px(img, 27, 19, red[1])

    # Front squeezed ruffled poppy petal fringe (x=4..27, y=19..22)
    # Row 19: compressed upper petal roots right under upper board
    draw_row(
        img,
        4,
        19,
        [
            red[0], red[3], red[2], red[2], red[1],
            red[2], red[3], red[2], red[1],
            red[2], red[2], red[1],
            red[2], red[2], red[1], red[1],
            red[2], red[1], red[1], red[0],
            red[2], red[1], red[1], red[0],
        ],
    )
    # Row 20: plump lit scarlet petal bellies
    draw_row(
        img,
        4,
        20,
        [
            red[0], red[5], red[4], red[3], red[1],
            red[5], red[4], red[3], red[2],
            red[4], red[4], red[3], red[1],
            red[4], red[3], red[3], red[1],
            red[3], red[3], red[2],
            red[3], red[2], red[1], red[0],
        ],
    )
    # Row 21: lower scalloped petal rims (with two fuller lobes extending to y=22)
    draw_row(
        img,
        5,
        21,
        [
            red[0], red[0], red[0], cha[2],
            red[4], red[3], red[0],
            red[0], red[0], red[0], cha[2],
            red[0], red[3], red[2], red[0],
            red[0], red[0], red[0],
            red[0], red[0], red[0],
        ],
    )
    # Row 22: tips of the two lower-hanging poppy petals + subtle shadow on lower board
    set_px(img, 9, 22, red[0])
    set_px(img, 10, 22, red[0])
    set_px(img, 11, 22, cha[2])
    set_px(img, 17, 22, red[0])
    set_px(img, 18, 22, red[0])
    set_px(img, 19, 22, cha[2])

    # 5. Upper pressing board (matching cha wood, x=5..26, y=9..18)
    hline(img, 6, 25, 9, cha[0])
    vline(img, 5, 10, 18, cha[0])
    vline(img, 26, 10, 18, cha[0])
    hline(img, 5, 26, 18, cha[0])

    # 3/4 Top plane of upper board (y=10..15)
    rect(img, 6, 10, 25, 15, cha[5])
    rect(img, 6, 10, 15, 13, cha[6])
    rect(img, 20, 10, 25, 15, cha[4])
    # Top-left highlight rim
    hline(img, 6, 13, 10, cha[7])
    vline(img, 6, 10, 15, cha[7])
    # Horizontal plank join across center of upper board
    hline(img, 7, 19, 12, cha[4])
    hline(img, 20, 25, 12, cha[3])
    hline(img, 7, 11, 13, cha[6])
    # Wood grain details & corner guide dowel caps
    set_px(img, 9, 11, cha[5])
    set_px(img, 22, 11, cha[3])
    set_px(img, 10, 14, cha[6])
    # Guide dowel pins at left & right of board
    set_px(img, 8, 12, dw[3])
    set_px(img, 8, 13, dw[1])
    set_px(img, 23, 12, dw[2])
    set_px(img, 23, 13, dw[0])

    # Cast shadow from screw collar & post onto bottom-right of upper board
    hline(img, 19, 22, 13, cha[3])
    hline(img, 18, 23, 14, cha[3])
    hline(img, 19, 21, 14, cha[2])
    hline(img, 16, 21, 15, cha[3])

    # Front-top bevel & front face of upper board (y=16..17)
    hline(img, 6, 13, 16, cha[7])
    hline(img, 14, 20, 16, cha[6])
    hline(img, 21, 25, 16, cha[5])
    hline(img, 6, 13, 17, cha[4])
    hline(img, 14, 20, 17, cha[3])
    hline(img, 21, 25, 17, cha[2])
    set_px(img, 9, 17, cha[5])
    set_px(img, 18, 17, cha[2])

    # 6. Central wooden collar/bushing on upper board (wood ramp, x=11..20, y=11..14)
    hline(img, 12, 19, 11, wood[0])
    draw_row(
        img,
        11,
        12,
        [wood[0], wood[5], wood[4], wood[4], wood[3], wood[3], wood[3], wood[2], wood[2], wood[0]],
    )
    draw_row(
        img,
        11,
        13,
        [wood[0], wood[5], wood[6], wood[5], wood[4], wood[4], wood[3], wood[2], wood[1], wood[0]],
    )
    draw_row(
        img,
        12,
        14,
        [wood[0], wood[0], wood[1], wood[1], wood[1], wood[0], wood[0], wood[0]],
    )

    # 7. Threaded wooden screw post (wood ramp, x=13..18, y=5..12)
    vline(img, 13, 5, 12, wood[0])
    vline(img, 18, 5, 12, wood[0])
    # Helical screw threads sloping down-right
    draw_row(img, 14, 5, [wood[1], wood[1], wood[1], wood[0]])
    draw_row(img, 14, 6, [wood[5], wood[6], wood[2], wood[1]])
    draw_row(img, 14, 7, [wood[1], wood[2], wood[5], wood[3]])
    draw_row(img, 14, 8, [wood[5], wood[6], wood[2], wood[1]])
    draw_row(img, 14, 9, [wood[1], wood[2], wood[5], wood[3]])
    draw_row(img, 14, 10, [wood[5], wood[6], wood[2], wood[1]])
    draw_row(img, 14, 11, [wood[1], wood[2], wood[5], wood[3]])
    draw_row(img, 14, 12, [wood[4], wood[5], wood[3], wood[2]])

    # 8. Crossbar handle on top of screw post (wood ramp, x=6..25, y=1..5)
    # Horizontal bar shaft (x=9..22, y=2..5)
    hline(img, 9, 22, 2, wood[0])
    hline(img, 9, 12, 3, wood[6])
    hline(img, 19, 22, 3, wood[5])
    hline(img, 9, 12, 4, wood[3])
    hline(img, 19, 22, 4, wood[2])
    hline(img, 9, 22, 5, wood[0])

    # Turned left knob (x=6..8, y=1..5)
    set_px(img, 7, 1, wood[0])
    set_px(img, 8, 1, wood[0])
    vline(img, 6, 2, 4, wood[0])
    set_px(img, 7, 2, wood[6])
    set_px(img, 8, 2, wood[5])
    set_px(img, 7, 3, wood[5])
    set_px(img, 8, 3, wood[4])
    set_px(img, 7, 4, wood[3])
    set_px(img, 8, 4, wood[2])
    set_px(img, 7, 5, wood[0])
    set_px(img, 8, 5, wood[0])

    # Turned right knob (x=23..25, y=1..5)
    set_px(img, 23, 1, wood[0])
    set_px(img, 24, 1, wood[0])
    vline(img, 25, 2, 4, wood[0])
    set_px(img, 23, 2, wood[5])
    set_px(img, 24, 2, wood[4])
    set_px(img, 23, 3, wood[4])
    set_px(img, 24, 3, wood[3])
    set_px(img, 23, 4, wood[2])
    set_px(img, 24, 4, wood[1])
    set_px(img, 23, 5, wood[0])
    set_px(img, 24, 5, wood[0])

    # Central screw head hub (x=13..18, y=1..5)
    hline(img, 14, 17, 1, wood[0])
    draw_row(img, 13, 2, [wood[0], wood[6], wood[6], wood[5], wood[4], wood[0]])
    draw_row(img, 13, 3, [wood[5], wood[5], wood[4], wood[4], wood[3], wood[2]])
    draw_row(img, 13, 4, [wood[3], wood[3], wood[2], wood[2], wood[1], wood[1]])
    draw_row(img, 13, 5, [wood[0], wood[0], wood[1], wood[1], wood[0], wood[0]])

    return img


def draw_blue_powder_scoop_bin(pal):
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = pal["ink"]
    pav = pal["pavement"]
    wood = pal["wood"]
    cha = pal["cha"]
    blue = pal["blue"]
    yel = pal["yellow"]

    # 1. Soft opaque contact shadow under the wooden bin
    hline(img, 6, 25, 29, ink[0])
    set_px(img, 29, 28, pav[0])
    set_px(img, 29, 29, ink[0])
    hline(img, 6, 28, 30, ink[0])
    set_px(img, 4, 30, pav[0])
    set_px(img, 5, 30, pav[0])
    set_px(img, 29, 30, pav[0])

    # 2. Wooden bin front face (x=3..28, y=17..29)
    # Left sturdy corner post & foot (x=3..5, y=17..29)
    vline(img, 3, 17, 29, wood[0])
    hline(img, 3, 5, 29, wood[0])
    vline(img, 4, 18, 23, wood[5])
    vline(img, 4, 24, 28, wood[4])
    vline(img, 5, 18, 28, wood[2])
    set_px(img, 4, 17, wood[2])
    set_px(img, 5, 17, wood[1])

    # Right sturdy corner post & foot (x=26..28, y=17..29)
    vline(img, 28, 17, 29, wood[0])
    hline(img, 26, 28, 29, wood[0])
    vline(img, 26, 18, 28, wood[1])
    vline(img, 27, 18, 23, wood[3])
    vline(img, 27, 24, 28, wood[2])
    set_px(img, 26, 17, wood[1])
    set_px(img, 27, 17, wood[1])

    # Three horizontal front cedar planks (x=6..25, y=17..28, cha ramp)
    # Overhang shadow under protruding top rim
    hline(img, 6, 15, 17, cha[2])
    hline(img, 16, 25, 17, cha[1])

    # Top plank (y=18..20)
    hline(img, 6, 15, 18, cha[5])
    hline(img, 16, 21, 18, cha[4])
    hline(img, 22, 25, 18, cha[3])
    hline(img, 6, 14, 19, cha[4])
    hline(img, 15, 21, 19, cha[3])
    hline(img, 22, 25, 19, cha[2])
    set_px(img, 9, 19, cha[5])
    set_px(img, 10, 19, cha[5])
    set_px(img, 18, 18, cha[3])
    set_px(img, 7, 19, wood[1])
    set_px(img, 24, 19, wood[1])
    hline(img, 6, 16, 20, cha[1])
    hline(img, 17, 25, 20, cha[0])

    # Middle plank (y=21..24)
    hline(img, 6, 14, 21, cha[6])
    hline(img, 15, 21, 21, cha[5])
    hline(img, 22, 25, 21, cha[4])
    hline(img, 6, 13, 22, cha[5])
    hline(img, 14, 20, 22, cha[4])
    hline(img, 21, 25, 22, cha[3])
    hline(img, 6, 14, 23, cha[4])
    hline(img, 15, 21, 23, cha[3])
    hline(img, 22, 25, 23, cha[2])
    # Subtle wood grain knot & nails
    set_px(img, 16, 22, cha[3])
    set_px(img, 17, 22, cha[2])
    set_px(img, 12, 23, cha[5])
    set_px(img, 7, 22, wood[1])
    set_px(img, 24, 22, wood[1])
    hline(img, 6, 16, 24, cha[1])
    hline(img, 17, 25, 24, cha[0])

    # Bottom plank (y=25..28)
    hline(img, 6, 13, 25, cha[5])
    hline(img, 14, 20, 25, cha[4])
    hline(img, 21, 25, 25, cha[3])
    hline(img, 6, 12, 26, cha[4])
    hline(img, 13, 20, 26, cha[3])
    hline(img, 21, 25, 26, cha[2])
    hline(img, 6, 13, 27, cha[3])
    hline(img, 14, 21, 27, cha[2])
    hline(img, 22, 25, 27, cha[1])
    set_px(img, 10, 26, cha[5])
    set_px(img, 19, 26, cha[2])
    set_px(img, 7, 26, wood[1])
    set_px(img, 24, 26, wood[1])
    hline(img, 6, 25, 28, cha[0])

    # 3. Open top wooden rim seen from above (x=2..29, y=6..16)
    hline(img, 3, 28, 6, wood[0])
    vline(img, 2, 7, 15, wood[0])
    vline(img, 29, 7, 15, wood[0])
    hline(img, 3, 28, 16, wood[0])

    # Rim plank top surfaces
    # Back rim (y=7, x=5..26)
    hline(img, 5, 15, 7, cha[6])
    hline(img, 16, 26, 7, cha[5])
    hline(img, 5, 26, 8, wood[0])

    # Left rim (x=3..4, y=9..13)
    vline(img, 3, 9, 13, cha[7])
    vline(img, 4, 9, 13, cha[6])
    vline(img, 5, 8, 14, wood[0])

    # Right rim (x=27..28, y=9..13)
    vline(img, 27, 9, 13, cha[5])
    vline(img, 28, 9, 13, cha[4])
    vline(img, 26, 8, 14, wood[0])

    # Front rim (y=15, x=5..26)
    hline(img, 5, 13, 15, cha[7])
    hline(img, 14, 21, 15, cha[6])
    hline(img, 22, 26, 15, cha[5])

    # Four corner post end-grain caps on the rim
    # Top-left cap (3..4, 7..8)
    set_px(img, 3, 7, wood[6])
    set_px(img, 4, 7, wood[5])
    set_px(img, 3, 8, wood[5])
    set_px(img, 4, 8, wood[4])
    # Top-right cap (27..28, 7..8)
    set_px(img, 27, 7, wood[4])
    set_px(img, 28, 7, wood[3])
    set_px(img, 27, 8, wood[3])
    set_px(img, 28, 8, wood[2])
    # Bottom-left cap (3..4, 14..15)
    set_px(img, 3, 14, wood[6])
    set_px(img, 4, 14, wood[5])
    set_px(img, 3, 15, wood[5])
    set_px(img, 4, 15, wood[4])
    # Bottom-right cap (27..28, 14..15)
    set_px(img, 27, 14, wood[4])
    set_px(img, 28, 14, wood[3])
    set_px(img, 27, 15, wood[3])
    set_px(img, 28, 15, wood[2])

    # 4. Visible inner wooden back & side walls inside the open bin (x=6..25, y=9..11)
    hline(img, 6, 15, 9, cha[2])
    hline(img, 16, 24, 9, cha[1])
    hline(img, 18, 24, 10, cha[1])
    vline(img, 25, 9, 11, wood[1])

    # 5. Mound of fine blue pigment powder inside the open bin (x=6..25, y=7..14)
    # Asymmetric top contour: heaped high on the left, scooped lower on the right
    top_y = {
        6: 10,
        7: 9,
        8: 8,
        9: 7,
        10: 7,
        11: 7,
        12: 7,
        13: 7,
        14: 8,
        15: 8,
        16: 9,
        17: 9,
        18: 10,
        19: 10,
        20: 10,
        21: 10,
        22: 10,
        23: 10,
        24: 11,
        25: 11,
    }
    for x in range(6, 26):
        ty = top_y[x]
        set_px(img, x, ty, blue[0])
        for y in range(ty + 1, 14):
            set_px(img, x, y, blue[3])
        set_px(img, x, 14, blue[0])

    # Sculpt top-left lit powder peak, soft ridges, and right scooped depression
    # Bright powdery highlights on left mound
    hline(img, 9, 13, 8, blue[5])
    hline(img, 8, 12, 9, blue[5])
    set_px(img, 13, 9, blue[4])
    set_px(img, 14, 9, blue[4])
    hline(img, 7, 11, 10, blue[4])
    set_px(img, 9, 10, blue[5])
    set_px(img, 12, 10, blue[3])
    hline(img, 6, 11, 11, blue[3])
    set_px(img, 7, 11, blue[4])
    set_px(img, 10, 11, blue[4])
    # Secondary soft powder dune in front-left
    hline(img, 7, 11, 12, blue[4])
    set_px(img, 8, 12, blue[5])
    set_px(img, 6, 12, blue[2])
    hline(img, 6, 12, 13, blue[2])
    set_px(img, 8, 13, blue[3])
    set_px(img, 9, 13, blue[3])
    hline(img, 7, 12, 14, blue[1])

    # Deep concave scoop mark / pit in center-right where the brass scoop dug in
    set_px(img, 12, 11, blue[4])
    set_px(img, 12, 12, blue[4])
    rect(img, 13, 10, 17, 12, blue[1])
    set_px(img, 14, 11, blue[0])
    set_px(img, 15, 12, blue[0])
    hline(img, 13, 18, 13, blue[2])
    set_px(img, 16, 13, blue[3])

    # Shaded blue powder on the right & cast shadow under the brass scoop
    rect(img, 20, 11, 25, 13, blue[1])
    set_px(img, 23, 11, blue[0])
    set_px(img, 24, 11, blue[0])
    set_px(img, 22, 13, blue[2])
    set_px(img, 25, 12, blue[0])

    # Tiny pinch of spilled blue powder on the front wooden rim & top plank
    set_px(img, 9, 15, blue[4])
    set_px(img, 10, 15, blue[3])
    set_px(img, 11, 15, blue[2])
    set_px(img, 10, 16, blue[1])
    set_px(img, 10, 18, blue[3])

    # Cast shadow from the protruding brass scoop onto the back-right wooden rim
    set_px(img, 23, 7, cha[3])
    set_px(img, 24, 7, cha[3])
    set_px(img, 25, 7, cha[3])
    set_px(img, 26, 9, wood[0])
    set_px(img, 27, 9, cha[3])

    # 6. Brass scoop stuck diagonally into the blue powder (yellow ramp, x=14..29, y=1..12)
    # Turned brass handle jutting up and out past the top-right corner (x=22..29, y=1..6)
    set_px(img, 27, 1, yel[0])
    set_px(img, 28, 1, yel[0])
    draw_row(img, 26, 2, [yel[0], yel[5], yel[4], yel[0]])
    draw_row(img, 25, 3, [yel[0], yel[5], yel[4], yel[2], yel[0]])
    draw_row(img, 24, 4, [yel[0], yel[4], yel[3], yel[1], yel[0]])
    draw_row(img, 23, 5, [yel[0], yel[4], yel[3], yel[1], yel[0]])
    draw_row(img, 22, 6, [yel[0], yel[4], yel[2], yel[0]])

    # Flared curved brass scoop bowl / hood plunging down-left into powder (x=14..23, y=5..12)
    hline(img, 18, 21, 5, yel[0])
    draw_row(img, 17, 6, [yel[0], yel[5], yel[5], yel[4], yel[3], yel[2]])
    draw_row(img, 16, 7, [yel[0], yel[5], yel[5], yel[4], yel[4], yel[3], yel[2], yel[0]])
    draw_row(img, 15, 8, [yel[0], yel[4], yel[4], yel[3], yel[3], yel[2], yel[1], yel[0]])

    # Open trough mouth of the scoop half-buried in blue powder (y=9..12)
    # Row 9: upper-left rim, shaded concave inner brass wall, lower-right outer curve
    draw_row(img, 14, 9, [yel[0], yel[4], yel[1], yel[1], yel[2], yel[3], yel[2], yel[1], yel[0]])
    # Row 10: blue powder heaped inside the open scoop mouth + golden right lip
    draw_row(img, 14, 10, [blue[0], yel[0], blue[4], blue[3], yel[3], yel[3], yel[2], yel[0]])
    # Row 11: powder flowing into mouth + lower-right brass rim sinking into powder
    draw_row(img, 15, 11, [blue[3], blue[2], yel[3], yel[2], yel[1], yel[0]])
    # Row 12: buried front-bottom lip & displaced blue powder ridge beside it
    set_px(img, 16, 12, blue[0])
    set_px(img, 17, 12, yel[0])
    set_px(img, 18, 12, yel[0])
    set_px(img, 19, 12, blue[4])
    set_px(img, 20, 11, blue[3])

    return img


def verify_sprite(img, valid_rgbs, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: expected size (32, 32), got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in valid_rgbs:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    pal, valid_rgbs = build_palette()
    sprites = {
        "fa-poppy-petal-press": draw_poppy_petal_press(pal),
        "fa-blue-powder-scoop-bin": draw_blue_powder_scoop_bin(pal),
    }

    for sprite_id, img in sprites.items():
        verify_sprite(img, valid_rgbs, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()