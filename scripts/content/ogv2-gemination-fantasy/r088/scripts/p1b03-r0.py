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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMP = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in RAMP.values() for c in cols}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def rect(img, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px(img, x, y, color)


def hline(img, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def draw_kettle_warmer_drawer():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = RAMP["ink"]
    pav = RAMP["pavement"]
    iron = RAMP["kuro"]
    cop = RAMP["orange"]
    brs = RAMP["yellow"]
    red = RAMP["red"]

    # Contact shadow under cabinet feet and pulled-forward drawer
    hline(img, 4, 27, 29, ink[0])
    px(img, 3, 28, pav[0])
    px(img, 28, 28, pav[0])
    hline(img, 7, 24, 30, ink[0])
    px(img, 6, 30, pav[0])
    px(img, 25, 30, pav[0])
    px(img, 26, 29, pav[0])

    # Short black iron cabinet: top plane (y=10..18, x=4..27)
    hline(img, 5, 26, 10, iron[0])
    rect(img, 4, 11, 27, 18, iron[0])
    rect(img, 5, 11, 26, 17, iron[2])
    rect(img, 5, 11, 16, 14, iron[3])
    hline(img, 5, 22, 11, iron[4])
    hline(img, 6, 12, 11, iron[5])
    vline(img, 5, 11, 17, iron[4])
    vline(img, 26, 12, 17, iron[1])
    # Cabinet front-top bevel edge (y=18)
    hline(img, 5, 14, 18, iron[4])
    hline(img, 15, 25, 18, iron[3])
    px(img, 26, 18, iron[1])
    # Warm upward fire bounce along center front lip above open ember drawer
    hline(img, 9, 13, 18, red[2])
    hline(img, 14, 19, 18, cop[1])

    # Cabinet front face & corner pillars (y=19..28, x=4..27)
    rect(img, 4, 19, 27, 27, iron[0])
    # Left iron pillar & foot
    rect(img, 4, 19, 7, 28, iron[0])
    vline(img, 5, 19, 27, iron[3])
    vline(img, 6, 19, 27, iron[2])
    px(img, 5, 21, iron[5])
    px(img, 5, 25, iron[5])
    hline(img, 5, 6, 28, iron[1])
    # Right iron pillar & foot
    rect(img, 24, 19, 27, 28, iron[0])
    vline(img, 24, 19, 27, iron[2])
    vline(img, 25, 19, 27, iron[1])
    vline(img, 26, 19, 27, iron[1])
    px(img, 25, 21, iron[4])
    px(img, 25, 25, iron[4])
    hline(img, 25, 26, 28, iron[1])

    # Round recess in cabinet top plane (x=9..25, y=11..17)
    for y in range(11, 18):
        for x in range(8, 26):
            dx = (x - 16.8) / 8.0
            dy = (y - 14.2) / 3.1
            d = dx * dx + dy * dy
            if d <= 1.05:
                if d > 0.78:
                    # Recess rim: top-left in shadow, bottom-right catches rim light
                    if dx + dy > 0.35:
                        px(img, x, y, iron[4])
                    else:
                        px(img, x, y, iron[0])
                else:
                    px(img, x, y, iron[0])

    # Subtle glowing ember light leaking inside the recess around kettle base
    for gx, gy, gc in [
        (10, 15, red[2]),
        (11, 16, cop[2]),
        (13, 16, red[3]),
        (16, 16, cop[2]),
        (20, 16, red[2]),
        (23, 15, red[2]),
    ]:
        px(img, gx, gy, gc)

    # Squat copper kettle seated inside the round recess (centered ~17, y=5..16)
    kettle_rows = [
        (6, 13, 21),
        (7, 12, 22),
        (8, 11, 23),
        (9, 10, 24),
        (10, 10, 24),
        (11, 10, 24),
        (12, 10, 24),
        (13, 10, 24),
        (14, 11, 23),
        (15, 12, 22),
    ]
    for y, x0, x1 in kettle_rows:
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 6 or y == 15:
                px(img, x, y, cop[0])
            else:
                # 3/4 top-left spherical copper shading
                nx = (x - 14.2) / 6.5
                ny = (y - 9.2) / 4.8
                dist = math.hypot(nx, ny)
                if dist < 0.36:
                    c = cop[5]
                elif dist < 0.72:
                    c = cop[4]
                elif dist < 1.15:
                    c = cop[3]
                elif dist < 1.52:
                    c = cop[2]
                else:
                    c = cop[1]
                px(img, x, y, c)

    # Decorative riveted seam band around the squat belly (y=11..12)
    hline(img, 11, 15, 11, cop[4])
    hline(img, 16, 20, 11, cop[2])
    hline(img, 21, 23, 11, cop[1])
    for rx in (12, 15, 18, 21):
        px(img, rx, 11, cop[5] if rx < 18 else cop[3])
        px(img, rx, 12, cop[1])
    # Warm ember under-glow along front lower kettle belly
    hline(img, 13, 18, 14, red[4])
    hline(img, 14, 17, 15, cop[0])

    # Kettle lid (elliptical 3/4 copper lid at y=5..8, x=12..22)
    hline(img, 14, 20, 5, cop[0])
    hline(img, 12, 22, 6, cop[0])
    hline(img, 13, 16, 6, cop[5])
    hline(img, 17, 19, 6, cop[4])
    hline(img, 20, 21, 6, cop[2])
    hline(img, 13, 15, 7, cop[4])
    hline(img, 16, 19, 7, cop[3])
    hline(img, 20, 21, 7, cop[1])
    hline(img, 13, 21, 8, cop[0])
    px(img, 12, 7, cop[0])
    px(img, 22, 7, cop[0])

    # Brass lid knob (x=16..18, y=4..5)
    px(img, 16, 4, brs[0])
    px(img, 17, 4, brs[5])
    px(img, 18, 4, brs[0])
    px(img, 16, 5, brs[4])
    px(img, 17, 5, brs[3])
    px(img, 18, 5, brs[1])

    # Thick arched black iron bail handle over the kettle (y=1..8)
    hline(img, 14, 20, 1, iron[0])
    hline(img, 14, 18, 2, iron[5])
    hline(img, 19, 20, 2, iron[4])
    hline(img, 14, 20, 3, iron[0])
    # Left handle arm
    px(img, 13, 2, iron[0])
    px(img, 13, 3, iron[4])
    px(img, 12, 3, iron[0])
    px(img, 12, 4, iron[4])
    px(img, 13, 4, iron[0])
    px(img, 11, 4, iron[0])
    px(img, 11, 5, iron[3])
    px(img, 12, 5, iron[0])
    px(img, 11, 6, iron[3])
    px(img, 10, 6, iron[0])
    px(img, 11, 7, iron[2])
    px(img, 10, 7, iron[0])
    px(img, 10, 8, iron[0])
    # Right handle arm
    px(img, 21, 2, iron[0])
    px(img, 21, 3, iron[3])
    px(img, 22, 3, iron[0])
    px(img, 22, 4, iron[2])
    px(img, 21, 4, iron[0])
    px(img, 23, 4, iron[0])
    px(img, 23, 5, iron[2])
    px(img, 22, 5, iron[0])
    px(img, 23, 6, iron[1])
    px(img, 24, 6, iron[0])
    px(img, 23, 7, iron[1])
    px(img, 24, 7, iron[0])
    px(img, 24, 8, iron[0])

    # Stout copper gooseneck spout overhanging front-left above the ember drawer (x=6..11, y=9..15)
    spout_pixels = [
        (7, 9, cop[0]),
        (6, 10, cop[0]), (7, 10, cop[5]), (8, 10, cop[0]),
        (6, 11, iron[0]), (7, 11, cop[4]), (8, 11, cop[5]), (9, 11, cop[0]),
        (6, 12, cop[0]), (7, 12, cop[2]), (8, 12, cop[4]), (9, 12, cop[5]), (10, 12, cop[4]),
        (7, 13, cop[0]), (8, 13, cop[2]), (9, 13, cop[3]), (10, 13, cop[4]), (11, 13, cop[3]),
        (8, 14, cop[0]), (9, 14, red[4]), (10, 14, cop[2]), (11, 14, cop[3]),
        (9, 15, cop[0]), (10, 15, cop[0]),
    ]
    for sx, sy, sc in spout_pixels:
        px(img, sx, sy, sc)

    # Thick ember drawer pulled forward beneath the spout (x=6..25, y=19..29)
    # Drawer open top plane (y=19..23): iron side walls + glowing ember bed
    rect(img, 6, 19, 25, 23, iron[0])
    vline(img, 7, 19, 23, iron[4])
    vline(img, 24, 19, 23, iron[3])
    # Ember bed fill (x=8..23, y=19..23)
    rect(img, 8, 19, 23, 23, red[2])
    ember_map = [
        "1234542134321321",
        "2456531245643432",
        "1356420235432541",
        "0234321343213420",
        "0123210122101210",
    ]
    ember_lut = {
        "0": iron[1],
        "1": red[1],
        "2": red[3],
        "3": cop[2],
        "4": cop[3],
        "5": cop[4],
        "6": brs[5],
    }
    for dy, row_s in enumerate(ember_map):
        for dx, ch in enumerate(row_s):
            px(img, 8 + dx, 19 + dy, ember_lut[ch])

    # Thick drawer front face (x=6..25, y=24..29)
    rect(img, 6, 24, 25, 29, iron[0])
    # Top bevel of thick iron drawer front
    hline(img, 7, 15, 24, iron[5])
    hline(img, 16, 23, 24, iron[4])
    px(img, 24, 24, iron[2])
    # Shaded front plate (y=25..28)
    rect(img, 7, 25, 24, 28, iron[2])
    rect(img, 7, 25, 14, 26, iron[3])
    vline(img, 7, 25, 28, iron[4])
    vline(img, 24, 25, 28, iron[1])
    hline(img, 8, 24, 28, iron[1])
    # Corner rivets on thick drawer front
    px(img, 8, 26, iron[5])
    px(img, 23, 26, iron[4])
    # Chunky brass drawer pull handle (x=12..19, y=26..28)
    rect(img, 12, 26, 19, 28, iron[0])
    px(img, 12, 26, brs[3])
    px(img, 12, 27, brs[1])
    px(img, 19, 26, brs[2])
    px(img, 19, 27, brs[1])
    hline(img, 13, 16, 26, brs[5])
    hline(img, 17, 18, 26, brs[4])
    hline(img, 13, 18, 27, brs[2])

    return img


def draw_copper_bread_bell():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = RAMP["ink"]
    pav = RAMP["pavement"]
    wood = RAMP["wood"]
    dwood = RAMP["darkwood"]
    cop = RAMP["orange"]
    brs = RAMP["yellow"]
    bread = RAMP["floorwood"]
    crumb = RAMP["cream"]

    # Contact shadow under square carrier and open front flap
    hline(img, 4, 27, 27, ink[0])
    px(img, 3, 26, pav[0])
    px(img, 28, 26, pav[0])
    hline(img, 7, 24, 30, ink[0])
    px(img, 6, 30, pav[0])
    px(img, 25, 30, pav[0])

    # Square bread carrier top plane (3/4 foreshortened square: x=4..27, y=12..19)
    rect(img, 4, 12, 27, 19, wood[0])
    # Copper outer deck rim on square top
    rect(img, 5, 13, 26, 18, cop[2])
    hline(img, 5, 25, 13, cop[4])
    vline(img, 5, 13, 18, cop[4])
    vline(img, 26, 13, 18, cop[1])
    # Recessed wooden deck center
    rect(img, 7, 14, 24, 17, wood[3])
    # Four shiny copper corner brackets visible outside the round bell dome
    for cx, cy in [(5, 13), (26, 13), (5, 18), (26, 18)]:
        px(img, cx, cy, cop[5] if cx < 16 else cop[3])
    # Front bevel lip of the square carrier top (y=19)
    hline(img, 5, 15, 19, cop[4])
    hline(img, 16, 25, 19, cop[3])
    px(img, 26, 19, cop[1])

    # Square bread carrier front body & open cavity (x=4..27, y=20..26)
    rect(img, 4, 20, 27, 26, wood[0])
    # Left copper-bound wooden post
    vline(img, 5, 20, 25, wood[4])
    vline(img, 6, 20, 25, wood[3])
    px(img, 5, 21, cop[4])
    px(img, 5, 24, cop[4])
    hline(img, 4, 6, 26, cop[0])
    px(img, 5, 26, cop[2])
    # Right copper-bound wooden post
    vline(img, 25, 20, 25, wood[2])
    vline(img, 26, 20, 25, wood[1])
    px(img, 26, 21, cop[3])
    px(img, 26, 24, cop[3])
    hline(img, 25, 27, 26, cop[0])
    px(img, 26, 26, cop[1])

    # Dark interior bread chamber revealed by the open front flap (x=8..23, y=20..25)
    rect(img, 8, 20, 23, 25, dwood[0])
    rect(img, 8, 21, 9, 24, dwood[1])
    rect(img, 22, 21, 23, 24, dwood[1])
    hline(img, 8, 23, 25, wood[1])

    # One golden loaf visible inside the open front cavity (x=10..21, y=20..25)
    loaf_rows = [
        (20, 12, 19),
        (21, 11, 20),
        (22, 10, 21),
        (23, 10, 21),
        (24, 10, 21),
        (25, 11, 20),
    ]
    for y, x0, x1 in loaf_rows:
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 25:
                px(img, x, y, bread[0])
            elif y == 20:
                px(img, x, y, bread[1])
            else:
                if y <= 22 and x <= 15:
                    px(img, x, y, bread[5])
                elif y <= 23 and x <= 18:
                    px(img, x, y, bread[4])
                elif x <= 19 and y <= 23:
                    px(img, x, y, bread[3])
                else:
                    px(img, x, y, bread[2])
    # Top-left golden bake sheen and two pale-crumb diagonal score slashes
    px(img, 12, 21, brs[4])
    px(img, 11, 22, brs[4])
    for sx, sy in [(13, 21), (14, 22), (16, 21), (17, 22)]:
        px(img, sx, sy, crumb[5])
    px(img, 13, 22, crumb[3])
    px(img, 16, 22, crumb[3])

    # Open front flap folded down forward toward viewer (x=7..24, y=26..29)
    rect(img, 7, 26, 24, 29, wood[0])
    # Copper frame & recessed inner wood liner on open flap top surface (y=26..28)
    hline(img, 8, 23, 26, cop[2])
    rect(img, 8, 27, 23, 28, wood[3])
    hline(img, 9, 17, 27, wood[4])
    vline(img, 8, 26, 28, cop[4])
    vline(img, 23, 26, 28, cop[2])
    # Brass hinge knuckles at left and right of flap crease
    hline(img, 8, 9, 26, brs[4])
    hline(img, 22, 23, 26, brs[3])
    # Brass latch tab protruding at center-front of open flap (x=15..16, y=28..30)
    px(img, 15, 28, brs[5])
    px(img, 16, 28, brs[4])
    px(img, 14, 29, brs[0])
    px(img, 15, 29, brs[4])
    px(img, 16, 29, brs[3])
    px(img, 17, 29, brs[0])
    px(img, 15, 30, brs[0])
    px(img, 16, 30, brs[0])

    # Broad brass bell forming a domed lid over the square carrier (x=5..26, y=6..18)
    bell_rows = [
        (6, 11, 20),
        (7, 9, 22),
        (8, 8, 23),
        (9, 7, 24),
        (10, 7, 24),
        (11, 7, 24),
        (12, 7, 24),
        (13, 6, 25),
        (14, 6, 25),
        (15, 5, 26),
        (16, 5, 26),
        (17, 7, 24),
        (18, 10, 21),
    ]
    for y, x0, x1 in bell_rows:
        for x in range(x0, x1 + 1):
            is_border = (
                x == x0
                or x == x1
                or y == 6
                or y == 18
                or (y == 17 and (x <= 9 or x >= 22))
                or (y == 16 and (x <= 6 or x >= 25))
            )
            if is_border:
                px(img, x, y, brs[0])
            else:
                nx = (x - 12.0) / 7.5
                ny = (y - 9.5) / 5.5
                d = math.hypot(nx, ny)
                if d < 0.38:
                    c = brs[5]
                elif d < 0.85:
                    c = brs[4]
                elif x < 19:
                    c = brs[3]
                elif x < 22:
                    c = brs[2]
                else:
                    c = brs[1]
                px(img, x, y, c)

    # Flared bell skirt specular rim & engraved dwarven fret band (y=13..16)
    hline(img, 7, 13, 15, brs[5])
    hline(img, 14, 18, 15, brs[4])
    hline(img, 19, 22, 15, brs[3])
    hline(img, 23, 24, 15, brs[2])
    hline(img, 8, 15, 16, brs[4])
    hline(img, 16, 21, 16, brs[3])
    hline(img, 8, 23, 13, brs[2])
    for fx in range(9, 23, 2):
        px(img, fx, 13, brs[4] if fx < 17 else brs[3])
        px(img, fx, 14, brs[1])

    # Thick brass crown loop above the bell dome (x=11..20, y=1..6)
    # Three crown points at y=1..2
    hline(img, 14, 17, 1, brs[0])
    px(img, 11, 2, brs[0])
    px(img, 12, 2, brs[0])
    px(img, 13, 2, brs[0])
    px(img, 14, 2, brs[5])
    px(img, 15, 2, brs[5])
    px(img, 16, 2, brs[4])
    px(img, 17, 2, brs[0])
    px(img, 18, 2, brs[0])
    px(img, 19, 2, brs[0])
    px(img, 20, 2, brs[0])
    # Thick crown upper band (y=3)
    px(img, 11, 3, brs[0])
    px(img, 12, 3, brs[5])
    px(img, 13, 3, brs[4])
    px(img, 14, 3, brs[4])
    px(img, 15, 3, brs[0])
    px(img, 16, 3, brs[0])
    px(img, 17, 3, brs[3])
    px(img, 18, 3, brs[3])
    px(img, 19, 3, brs[2])
    px(img, 20, 3, brs[0])
    # Thick left/right loop pillars with clear open hole at (15..16, 4)
    px(img, 11, 4, brs[0])
    px(img, 12, 4, brs[5])
    px(img, 13, 4, brs[4])
    px(img, 14, 4, brs[0])
    px(img, 15, 4, (0, 0, 0, 0))
    px(img, 16, 4, (0, 0, 0, 0))
    px(img, 17, 4, brs[0])
    px(img, 18, 4, brs[3])
    px(img, 19, 4, brs[1])
    px(img, 20, 4, brs[0])
    # Base collar joining crown loop to top of dome (y=5..6)
    px(img, 11, 5, brs[0])
    px(img, 12, 5, brs[4])
    px(img, 13, 5, brs[4])
    px(img, 14, 5, brs[0])
    px(img, 15, 5, brs[0])
    px(img, 16, 5, brs[0])
    px(img, 17, 5, brs[0])
    px(img, 18, 5, brs[2])
    px(img, 19, 5, brs[1])
    px(img, 20, 5, brs[0])
    hline(img, 13, 15, 6, brs[4])
    hline(img, 16, 18, 6, brs[3])

    return img


def draw_mountain_back_barber_chair():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    ink = RAMP["ink"]
    pav = RAMP["pavement"]
    slate = RAMP["kawara"]
    rust = RAMP["brick"]
    brs = RAMP["yellow"]

    # Contact shadows under pedestal base and broad extending footplate
    hline(img, 6, 25, 39, ink[0])
    px(img, 5, 39, pav[0])
    px(img, 26, 39, pav[0])
    hline(img, 5, 26, 46, ink[0])
    px(img, 4, 46, pav[0])
    px(img, 27, 46, pav[0])
    px(img, 28, 45, pav[0])

    # 1. Slate backrest with THREE STEPPED PEAKS cut into the top (x=6..25, y=2..23)
    # Profile across x=6..25: Left Peak at x=8..9 (y=5), Valley x=11 (y=9),
    # Center Peak at x=15..16 (y=2), Valley x=20 (y=9), Right Peak at x=22..23 (y=5)
    top_profile = {
        6: 9,
        7: 7,
        8: 5,
        9: 5,
        10: 7,
        11: 9,
        12: 7,
        13: 5,
        14: 3,
        15: 2,
        16: 2,
        17: 3,
        18: 5,
        19: 7,
        20: 9,
        21: 7,
        22: 5,
        23: 5,
        24: 7,
        25: 9,
    }

    for x in range(6, 26):
        ty = top_profile[x]
        # Fill slate column down to y=23
        for y in range(ty, 24):
            if x == 6 or x == 25 or y == ty:
                px(img, x, y, slate[0])
            elif y <= ty + 2:
                # 3/4 visible top thickness plane of each stepped slate peak
                px(img, x, y, slate[6] if x <= 16 else slate[5])
            elif y == ty + 3:
                # Front-top bevel of stepped slate slab
                px(img, x, y, slate[6] if x <= 14 else slate[4])
            else:
                # Front vertical face of slate back
                if x <= 11:
                    px(img, x, y, slate[3])
                elif x <= 19:
                    px(img, x, y, slate[2])
                else:
                    px(img, x, y, slate[1])

        # Reinforce crisp vertical step outlines where profile changes height
        if x > 6 and top_profile[x - 1] > ty:
            for sy in range(ty, top_profile[x - 1]):
                px(img, x, sy, slate[0])
                if x + 1 <= 24 and sy > ty:
                    px(img, x + 1, sy, slate[5])
        if x < 25 and top_profile[x + 1] > ty:
            for sy in range(ty, top_profile[x + 1]):
                px(img, x, sy, slate[0])

    # Carved dwarven mountain-chevron relief on center slate peak face (y=6..9)
    px(img, 15, 7, slate[5])
    px(img, 16, 7, slate[4])
    px(img, 14, 8, slate[5])
    px(img, 17, 8, slate[3])
    px(img, 13, 9, slate[4])
    px(img, 18, 9, slate[3])
    px(img, 15, 8, slate[1])
    px(img, 16, 8, slate[1])

    # 2. Rust-red barber headrest & tufted backrest cushion inset in slate frame
    # Headrest block (x=12..19, y=10..13) with visible 3/4 top plane
    rect(img, 12, 10, 19, 13, rust[0])
    hline(img, 13, 16, 11, rust[6])
    hline(img, 17, 18, 11, rust[5])
    hline(img, 13, 16, 12, rust[4])
    hline(img, 17, 18, 12, rust[3])
    # Main tufted backrest cushion (x=9..22, y=13..22)
    rect(img, 9, 13, 22, 22, rust[0])
    hline(img, 10, 16, 14, rust[5])
    hline(img, 17, 21, 14, rust[4])
    rect(img, 10, 15, 21, 21, rust[3])
    rect(img, 10, 15, 15, 19, rust[4])
    vline(img, 10, 15, 21, rust[5])
    vline(img, 21, 15, 21, rust[2])
    # Tufting buttons on backrest
    for tx, ty in [(13, 17), (18, 17), (13, 20), (18, 20)]:
        px(img, tx, ty, rust[1])
        px(img, tx + 1, ty + 1, rust[5] if tx < 16 else rust[4])

    # 3. Pedestal base under chair (x=6..25, y=33..38)
    # Seat apron (y=33..34, x=7..24)
    rect(img, 7, 33, 24, 34, slate[0])
    hline(img, 8, 16, 33, slate[3])
    hline(img, 17, 23, 33, slate[2])
    for sx in (10, 14, 17, 21):
        px(img, sx, 33, brs[4])
    # Central hydraulic brass & slate column + wide stepped slate base (y=35..38)
    rect(img, 12, 35, 19, 36, brs[0])
    hline(img, 13, 15, 35, brs[4])
    hline(img, 16, 18, 35, brs[2])
    rect(img, 6, 36, 25, 38, slate[0])
    hline(img, 7, 16, 36, slate[4])
    hline(img, 17, 24, 36, slate[3])
    hline(img, 7, 15, 37, slate[3])
    hline(img, 16, 24, 37, slate[1])

    # 4. Rust-red padded seat (3/4 top plane y=22..28, front bolster y=29..32, x=8..23)
    rect(img, 8, 22, 23, 32, rust[0])
    # Top plane of seat cushion (y=23..28)
    rect(img, 9, 23, 22, 28, rust[4])
    rect(img, 9, 23, 15, 26, rust[5])
    hline(img, 10, 14, 23, rust[6])
    vline(img, 22, 23, 28, rust[3])
    # Seat cushion button tufts
    px(img, 13, 25, rust[1])
    px(img, 13, 26, rust[6])
    px(img, 18, 25, rust[1])
    px(img, 18, 26, rust[5])
    # Plump front bolster bevel & vertical front face (y=28..31)
    hline(img, 9, 16, 28, rust[5])
    hline(img, 17, 21, 28, rust[4])
    hline(img, 9, 15, 29, rust[3])
    hline(img, 16, 22, 29, rust[2])
    hline(img, 9, 14, 30, rust[2])
    hline(img, 15, 22, 30, rust[1])
    hline(img, 9, 22, 31, rust[1])

    # 5. Blocky brass armrests (Left: x=3..8, Right: x=23..28, y=18..33)
    # Left blocky armrest: top plane y=18..25, front block face y=26..29, post y=30..33
    rect(img, 3, 18, 8, 29, brs[0])
    rect(img, 4, 19, 7, 24, brs[4])
    vline(img, 4, 19, 24, brs[5])
    hline(img, 4, 6, 19, brs[5])
    hline(img, 4, 7, 25, brs[5])
    rect(img, 4, 26, 7, 28, brs[3])
    vline(img, 7, 26, 28, brs[2])
    hline(img, 4, 7, 28, brs[2])
    px(img, 5, 27, brs[5])
    # Left support post
    rect(img, 4, 30, 7, 33, slate[0])
    vline(img, 5, 30, 32, slate[4])
    vline(img, 6, 30, 32, slate[3])
    hline(img, 5, 6, 32, brs[3])

    # Right blocky armrest: top plane y=18..25, front block face y=26..29, post y=30..33
    rect(img, 23, 18, 28, 29, brs[0])
    rect(img, 24, 19, 27, 24, brs[3])
    vline(img, 24, 19, 24, brs[4])
    hline(img, 24, 26, 19, brs[4])
    vline(img, 27, 21, 24, brs[2])
    hline(img, 24, 27, 25, brs[4])
    px(img, 27, 25, brs[3])
    rect(img, 24, 26, 27, 28, brs[2])
    vline(img, 27, 26, 28, brs[1])
    hline(img, 24, 27, 28, brs[1])
    px(img, 25, 27, brs[4])
    # Right support post
    rect(img, 24, 30, 27, 33, slate[0])
    vline(img, 25, 30, 32, slate[2])
    vline(img, 26, 30, 32, slate[1])
    hline(img, 25, 26, 32, brs[2])

    # 6. Support struts & broad footplate extending toward the viewer (y=34..45)
    # Left & right angled brass extension struts (y=34..38)
    rect(img, 8, 34, 10, 38, brs[0])
    vline(img, 9, 34, 38, brs[4])
    rect(img, 21, 34, 23, 38, brs[0])
    vline(img, 22, 34, 38, brs[2])

    # Broad footplate (x=5..26 at y=38..39 flaring to x=4..27 at y=40..45)
    rect(img, 5, 38, 26, 39, brs[0])
    rect(img, 4, 40, 27, 45, brs[0])
    # Brass perimeter rim on footplate top plane (y=39..43)
    hline(img, 6, 18, 39, brs[4])
    hline(img, 19, 25, 39, brs[3])
    vline(img, 5, 40, 43, brs[5])
    vline(img, 6, 40, 43, brs[4])
    vline(img, 25, 40, 43, brs[3])
    vline(img, 26, 40, 43, brs[2])
    hline(img, 5, 16, 43, brs[5])
    hline(img, 17, 26, 43, brs[4])
    # Inset ribbed slate tread on broad footplate top plane (x=7..24, y=40..42)
    rect(img, 7, 40, 24, 42, slate[3])
    hline(img, 7, 17, 40, slate[5])
    hline(img, 18, 24, 40, slate[4])
    hline(img, 7, 24, 41, slate[1])
    hline(img, 7, 17, 42, slate[5])
    hline(img, 18, 24, 42, slate[4])
    # Center vertical brass divider rib on footplate tread
    vline(img, 15, 40, 42, brs[3])
    vline(img, 16, 40, 42, brs[2])
    # Footplate thick front vertical edge facing viewer (y=44..45)
    hline(img, 5, 14, 44, brs[3])
    hline(img, 15, 21, 44, brs[2])
    hline(img, 22, 26, 44, brs[1])
    px(img, 4, 45, (0, 0, 0, 0))
    px(img, 27, 45, (0, 0, 0, 0))

    return img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarven-kettle-warmer-drawer", (32, 32), draw_kettle_warmer_drawer()),
        ("fa-dwarven-copper-bread-bell", (32, 32), draw_copper_bread_bell()),
        (
            "fa-dwarven-mountain-back-barber-chair",
            (32, 48),
            draw_mountain_back_barber_chair(),
        ),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()